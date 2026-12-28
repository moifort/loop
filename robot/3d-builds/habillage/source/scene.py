"""Cycles studio in the look of the site. usage from other scripts: import scene"""
import bpy, numpy as np, math, os
from mathutils import Matrix, Vector
from rob import *
S = bpy.context.scene
def vide():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global S; S = bpy.context.scene
    S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; S.cycles.device = 'GPU'
    except Exception as e: print('cpu', e)
    S.cycles.use_denoising = True; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
MT = {}
def mat(nom, c, rough=.5, metal=0., **k):
    if nom in MT and MT[nom].name in bpy.data.materials: return MT[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; n = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    n.inputs['Base Color'].default_value = lin(c); n.inputs['Roughness'].default_value = rough; n.inputs['Metallic'].default_value = metal
    for a, v in k.items(): n.inputs[a.replace('_', ' ')].default_value = v
    MT[nom] = m; return m
def objet(nom, v, f, m, M=None, n=None, col=None):
    me = bpy.data.meshes.new(nom); me.vertices.add(len(v)); me.vertices.foreach_set('co', (np.asarray(v, float) * .001).ravel()); f = np.asarray(f, np.int32)
    me.loops.add(len(f) * 3); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, len(f) * 3, 3)); me.update(); me.validate()
    if n is not None and len(me.vertices) == len(n): me.normals_split_custom_set_from_vertices(np.asarray(n, float).tolist())
    o = bpy.data.objects.new(nom, me); me.materials.append(m); S.collection.objects.link(o)
    if M is not None: X = np.array(M); X[:3, 3] *= .001; o.matrix_world = Matrix(X.tolist())
    return o
def robot(q, cache=lambda b: False, teinte=lambda b: None):
    W = pose(q)
    for i, b in enumerate(D['corps']):
        if cache(b): continue
        g = D['geo'][b['g']]; v, f = geo(b['g']); n = N[g['v0']:g['v0'] + g['nv']]; M = W[b['l']] @ m43(b['M']); c = teinte(b) or b['c']
        if np.linalg.det(M[:3, :3]) < 0: v = v * [1, -1, 1]; n = n * [1, -1, 1]; f = f[:, ::-1]; M = M @ np.diag([1, -1, 1, 1.])
        k = {0: (.42, 0), 1: (.5, 0), 2: (.32, 1), 3: (.45, 0)}[b['mat']]
        objet(b['f'], v, f, mat(f"r{b['mat']}{c}", c, *k), M, n)
    return W
def studio(fond='#ffffff', sol=True):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); b.inputs[0].default_value = (1, 1, 1, 1); b.inputs[1].default_value = .62
    def aire(p, vers, t, e, ty=None):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = t; o = bpy.data.objects.new('a', l); S.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
    aire((-1.6, -2.2, 3.4), (0, 0, .5), 1.6, 62); aire((2.6, -1.2, 1.8), (0, 0, .6), 1.4, 16); aire((.4, 2.6, 2.4), (0, 0, .7), 1.6, 30)
    if sol:
        o = objet('sol', np.array([[-9000, -9000, 0], [9000, -9000, 0], [9000, 9000, 0], [-9000, 9000, 0]]), [[0, 1, 2], [0, 2, 3]], mat('sol', '#ffffff', .9)); o.is_shadow_catcher = True
    S.render.film_transparent = True
def camera(oeil, cible, fov=20, W=1200, HH=1200):
    c = bpy.data.cameras.new('c'); c.lens_unit = 'FOV'; c.angle = math.radians(fov); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = [x * .001 for x in oeil]
    o.rotation_euler = (Vector([x * .001 for x in cible]) - o.location).to_track_quat('-Z', 'Y').to_euler(); S.camera = o; S.render.resolution_x, S.render.resolution_y = W, HH; c.clip_start = .05; c.clip_end = 60
def rend(out, n=64, fond=(255, 255, 255)):
    from PIL import Image
    S.cycles.samples = n; S.render.filepath = out + '.tmp.png'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)
    i = Image.open(out + '.tmp.png'); b = Image.new('RGB', i.size, fond); b.paste(i, mask=i.split()[-1]); b.save(out); os.remove(out + '.tmp.png')
PLI = dict(j1=180, j2=0, j3=111.7, j4=-130, j5=-100, j6=-90, j7=0)
