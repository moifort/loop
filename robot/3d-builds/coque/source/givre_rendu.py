"""The shell in clear filament on the real robot, Cycles. givre_rendu.py in.npz out.png duo|haut|epaule|socle [samples] [scale] [cable colour]
uv run --no-project --python 3.13 --with bpy --with pillow python givre_rendu.py ...
A clear print is not glass: its layers scatter the light. What touches the wall stays sharp, what lies further back blurs."""
import bpy, sys, os, numpy as np
from mathutils import Matrix, Vector
E_, out, vue = sys.argv[1:4]; ech_n = int(sys.argv[4]) if len(sys.argv) > 4 else 64; ech = float(sys.argv[5]) if len(sys.argv) > 5 else 1; ORANGE = sys.argv[6] if len(sys.argv) > 6 else '#ff7000'
A = np.load(E_); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; S.cycles.device = 'GPU'
except Exception as e: print('cpu', e)
S.cycles.use_denoising = True; S.view_settings.view_transform = 'Standard'; S.cycles.max_bounces = 20; S.cycles.transmission_bounces = 16; S.cycles.diffuse_bounces = 6; S.cycles.sample_clamp_indirect = 6
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
def mat(n, c, r=.5, me=0., **k):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin(c); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m
MT = dict(corps=mat('corps', '#f4f3f1', .55), cable=mat('cable', ORANGE, .5), rouge=mat('rouge', '#e0301e', .4), noir=mat('noir', '#1d1d1f', .5), roue=mat('roue', '#55575b', .6), sombre=mat('sombre', '#4a4c51', .6), metal=mat('metal', '#a9adb3', .45, .3), blanc=mat('blanc', '#f3f2ef', .4), orange=mat('orange', '#ff6414', .45), gris=mat('gris', '#a4a6a9', .5))
def givre(nom, rug, melange):
    m = mat(nom, '#ffffff', rug, Transmission_Weight=1., IOR=1.45); t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); o = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL')
    tr = t.nodes.new('ShaderNodeBsdfTranslucent'); di = t.nodes.new('ShaderNodeBsdfDiffuse'); x = t.nodes.new('ShaderNodeMixShader'); y = t.nodes.new('ShaderNodeMixShader'); tr.inputs[0].default_value = di.inputs[0].default_value = (.96, .96, .97, 1); x.inputs[0].default_value = .4; y.inputs[0].default_value = melange
    for a, c in ((tr.outputs[0], x.inputs[1]), (di.outputs[0], x.inputs[2]), (b.outputs[0], y.inputs[1]), (x.outputs[0], y.inputs[2]), (y.outputs[0], o.inputs[0])): t.links.new(a, c)
    return m
MT['coque'] = givre('coque', .5, .24); MT['clair'] = givre('clair', .55, .3) if 'opaque' not in sys.argv else MT['corps']      # clair: the frame in the same filament, thicker and filled, so milkier
CLAIR = ('s1_', 's2_', 's3_', 'bras', 'avant_bras', 'couvercle', 'capot_j3', 'capot_j4', 'berceau_batterie', 'platine', 'support_', 'colliers', 'tiroir_g')
def pose(nom, dx):
    for c in A.files:
        if not c.startswith('v|'): continue
        _, n, fam, l = c.split('|')
        if 'nu' in sys.argv and fam in ('coque', 'blanc', 'orange', 'gris'): continue
        v, f = A[c].astype(float) * .001, A['f|' + c[2:]].astype(np.int32); me = bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(f) * 3); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, len(f) * 3, 3)); me.update(); me.validate(); me.shade_smooth(); me.set_sharp_from_angle(angle=np.radians(28)); me.materials.append(MT['clair' if fam in ('corps', 'sombre') and n.startswith(CLAIR) else fam])
        o = bpy.data.objects.new(n, me); S.collection.objects.link(o); M = A[f'M_{nom}_{l}'].copy(); M[:3, 3] *= .001; M[0, 3] += dx * .001; o.matrix_world = Matrix(M.tolist())
if vue == 'duo': pose('pli', -620); pose('haut', 400); cam = ((-900, -4700, 1350), (60, 0, 690), 28, 1536, 1024)
elif vue == 'haut': pose('haut', 0); cam = ((-900, -4200, 1250), (90, 0, 690), 22, 1000, 1250)
elif vue == 'epaule': pose('haut', 0); cam = ((-500, -1900, 1250), (0, 0, 1010), 24, 1200, 1000)
elif vue == 'socle': pose('haut', 0); cam = ((-700, -2100, 560), (20, 0, 190), 24, 1400, 900)
elif vue == 'pli': pose('pli', 0); cam = ((-900, -2600, 900), (0, 0, 380), 20, 1200, 1200)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); b.inputs[0].default_value = (1, 1, 1, 1); b.inputs[1].default_value = .62
for pos, vers, t, e in (((-1.6, -2.2, 3.4), (0, 0, .5), 1.6, 55), ((2.6, -1.2, 1.8), (0, 0, .6), 1.4, 16), ((.4, 2.6, 2.4), (0, 0, .7), 1.6, 62)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = t; o = bpy.data.objects.new('a', l); S.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(vers) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
me = bpy.data.meshes.new('sol'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); me.materials.append(mat('sol', '#ffffff', .9)); o = bpy.data.objects.new('sol', me); S.collection.objects.link(o); o.is_shadow_catcher = True; S.render.film_transparent = True
c = bpy.data.cameras.new('c'); c.lens_unit = 'FOV'; c.angle = np.radians(cam[2]); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = [x * .001 for x in cam[0]]; o.rotation_euler = (Vector([x * .001 for x in cam[1]]) - o.location).to_track_quat('-Z', 'Y').to_euler(); S.camera = o; S.render.resolution_x, S.render.resolution_y = int(cam[3] * ech), int(cam[4] * ech); c.clip_start = .05; c.clip_end = 60
S.cycles.samples = ech_n; S.render.filepath = out + '.tmp.png'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)
from PIL import Image
i = Image.open(out + '.tmp.png'); b = Image.new('RGB', i.size, (246, 246, 247)); b.paste(i, mask=i.split()[-1]); b.save(out, quality=90); os.remove(out + '.tmp.png')
