"""Loop D60 textile design study. Render in an isolated bpy 4.5 process.

Usage: python gen_linen.py GALLERY_DIR CACHE_DIR
Dependencies: bpy, shapely, numpy. The interactive web meshes stay in the cache.
The two states are industrial design mockups, not a mechanical simulation.
"""

import math
import os
import random
import sys
from pathlib import Path

import bpy  # isort: split

import bmesh
import numpy as np
from mathutils import Vector as V
from shapely.affinity import rotate, translate
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run from an empty background process")
out, cache = [Path(p).resolve() for p in sys.argv[-2:]]
for p in (out, cache):
    p.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(712)
X, Y, Z = [V(v) for v in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]]
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians


def color(h):
    return [((x / 255 + 0.055) / 1.055) ** 2.4 for x in bytes.fromhex(h)] + [1]


def material(name, h, rough=0.44, metal=0, fabric=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    c = color(h)
    m.diffuse_color = c
    m.roughness = rough
    m.metallic = metal
    tree = m.node_tree
    bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = c
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if not fabric:
        return m
    bs.inputs["Sheen Weight"].default_value = 0.29
    bs.inputs["Sheen Roughness"].default_value = 0.68

    def node(t):
        return tree.nodes.new("ShaderNode" + t)

    link = tree.links.new
    pos = node("TexCoord").outputs["Object"]

    def binary(a, op, b):
        n = node("Math")
        n.operation = op
        for i, k in enumerate([a, b]):
            if isinstance(k, (int, float)):
                n.inputs[i].default_value = k
            else:
                link(k, n.inputs[i])
        return n.outputs[0]

    def noise(scale, v):
        n = node("TexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 2.7
        link(v, n.inputs[0])
        return n.outputs[0]

    def stretch(factors):
        n = node("VectorMath")
        n.operation = "MULTIPLY"
        link(pos, n.inputs[0])
        n.inputs[1].default_value = factors
        return n.outputs[0]

    # Two independent thread directions, with fine fuzz and low-frequency dye variation.
    grain = noise(1375, pos)
    warp = noise(930, stretch((1, 1, 0.058)))
    weft = noise(875, stretch((0.056, 0.056, 1)))
    spun = binary(
        binary(warp, "MULTIPLY", weft), "ADD", binary(grain, "MULTIPLY", 0.37)
    )
    dye = binary(
        binary(spun, "MULTIPLY", 1.14), "ADD", binary(noise(48, pos), "MULTIPLY", 0.19)
    )
    mix = node("MixRGB")
    link(dye, mix.inputs[0])
    for i, f in enumerate((0.14, 1.59), 1):
        mix.inputs[i].default_value = [x * f for x in c[:3]] + [1]
    link(mix.outputs[0], bs.inputs["Base Color"])
    bump = node("Bump")
    link(spun, bump.inputs["Height"])
    bump.inputs["Strength"].default_value = 0.65
    bump.inputs["Distance"].default_value = 0.00062
    link(bump.outputs[0], bs.inputs["Normal"])
    return m


linen = material("Lin naturel", "C6B89F", 0.76, 0, True)
band = material("Lin • flanc", "B9AA93", 0.71, 0, True)
sew = material("Fil écru", "B8A88D", 0.73)
welt = material("Passepoil • argile", "8E4128", 0.44, 0.05)
clay = material("Argile anodisée", "A35334", 0.32, 0.62)
chrome = material("Champagne satiné", "B6A082", 0.29, 0.82)
joint = material("Bronze sombre", "493A32", 0.38, 0.54)
tire = material("Galet", "302C29", 0.78)
iris = material("Verre fumé", "191C1A", 0.15, 0.42)
lightmat = material("Veille", "FFE4AE", 0.26)
shader = next(n for n in lightmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
shader.inputs["Emission Color"].default_value = color("FFDA97")
shader.inputs["Emission Strength"].default_value = 2.5
root = None


def put(name, data, mat=None):
    ob = bpy.data.objects.new(name, data)
    sc.collection.objects.link(ob)
    ob.parent = root
    if mat:
        data.materials.append(mat)
    return ob


def mesh(name, verts, faces, mat, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata((np.array(verts) * 0.001).tolist(), [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    for f in data.polygons:
        f.use_smooth = smooth and len(f.vertices) <= 4
    data.update()
    return put(name, data, mat)


def cube(name, center, dims, b, mat, rot=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = V([i * d * 0.001 for i, d in zip(v.co, dims)])
    if b:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=min(b, min(dims) * 0.49) * 0.001,
            segments=6 if b > 3 else 3,
            affect="EDGES",
        )
    data = bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.free()
    ob = put(name, data, mat)
    ob.location = V(center) * 0.001
    ob.rotation_euler.z = rad(rot)
    return ob


def tube(name, pts, r, mat, loop=False):
    path = bpy.data.curves.new(name, "CURVE")
    path.dimensions = "3D"
    path.bevel_depth = r * 0.001
    path.bevel_resolution = 2
    path.use_fill_caps = True
    sp = path.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts):
        p.co = (*[a * 0.001 for a in v], 1)
    sp.use_cyclic_u = loop
    return put(name, path, mat)


def cylinder(name, pos, axis, r, h, mat, edge=1):
    q = V(axis).normalized().to_track_quat("Z", "Y")
    k = 64
    b = min(h * 0.45, r * 0.4, edge)
    profile = [
        (-h / 2 + b - b * cos(t), r - b + b * sin(t)) for t in np.linspace(0, pi / 2, 5)
    ]
    profile += [(-d, r0) for d, r0 in reversed(profile)]
    verts = [
        V(pos) + q @ V((rho * cos(t * 2 * pi / k), rho * sin(t * 2 * pi / k), z))
        for z, rho in profile
        for t in range(k)
    ]
    faces = connect(k, len(profile))
    return mesh(name, verts, faces, mat)


def connect(k, n):
    faces = []
    for i in range(n - 1):
        for j in range(k):
            a = i * k + j
            b = i * k + (j + 1) % k
            faces.append((a, b, b + k, a + k))
    faces.extend([list(reversed(range(k))), list(range(k * (n - 1), k * n))])
    return faces


def rounded(poly, r):
    return poly.buffer(-r, quad_segs=20).buffer(r, quad_segs=20) if r else poly


def path_points(poly, k):
    outline = orient(poly, sign=1).exterior
    return np.array(
        [outline.interpolate(i / k, normalized=True).coords[0] for i in range(k)]
    )


def cushion(name, shape, depth, r, mat=linen, y=0, stitch=True, k=224):
    # Build matching concentric contours for a continuous upholstered edge.
    shape = orient(shape, sign=1)
    p = path_points(shape, k)
    tangents = np.roll(p, -1, axis=0) - np.roll(p, 1, axis=0)
    normals = np.stack([-tangents[:, 1], tangents[:, 0]], axis=1)
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    profile = [
        (r * (1 - sin(t)), depth / 2 - r * (1 - cos(t)))
        for t in np.linspace(0, pi / 2, 9)
    ]
    profile.extend(
        (0, d) for d in (depth * 0.24, 0, -depth * 0.24) if abs(d) < depth * 0.5 - r
    )
    profile += [(h, -d) for h, d in reversed(profile[:9])]
    vs = [(x, y + d, z) for h, d in profile for x, z in p + h * normals]
    obj = mesh(name, vs, connect(k, len(profile)), mat)
    if stitch:
        for s in (-1, 1):
            tube(
                "Couture",
                [
                    (x, y + s * (depth / 2 - 0.07), z)
                    for x, z in p + (r + 1.6) * normals
                ],
                0.65,
                sew,
                True,
            )
    return obj


def ellipse_arc(cx, cz, rx, rz, a, b, n=96):
    return [
        (cx + rx * cos(rad(t)), cz + rz * sin(rad(t))) for t in np.linspace(a, b, n)
    ]


def arc_panel(cx, cz, a, b, inner, trim=True):
    radius = 309
    outside = ellipse_arc(cx, cz, radius, radius, a, b, 170)
    shape = rounded(Polygon(outside + inner), 19)
    assert shape.is_valid
    cushion("Couronne", shape, 148, 14, k=520)
    # Piping sits just over the edge radius, with the centre seam on the inside.
    for side in (-1, 1):
        points = ellipse_arc(
            cx, cz, 303, 303, a + 3.8, b - (6.0 if b == 329 else 3.8), 150
        )
        tube(
            "Liseré",
            [
                (x, side * (71.6 - 4 * max(0, 1 - min(i, 149 - i) / 3) ** 2), z)
                for i, (x, z) in enumerate(points)
            ],
            2.65,
            welt,
        )
    if trim:
        tube("Reprise", [(x, 0, z) for x, z in inner[2:-2]], 1.15, sew)


def rotated(shape, angle, p):
    return translate(rotate(shape, angle, origin=(0, 0)), *p)


def direction(a):
    return np.array([cos(rad(a)), sin(rad(a))])


def link(name, p, a, length, w0, w1, d, side):
    profile = Polygon([(0, w0 / 2), (length, w1 / 2), (length, -w1 / 2), (0, -w0 / 2)])
    shape = rotated(rounded(profile, min(25, w1 * 0.43)), a, p)
    cushion(name, shape, d, 12, linen, side, k=244)


def collar(p, a, r=26, side=0):
    for offset, thick, radius, mat in [
        (0, 13, r, joint),
        (-4.3, 3, r + 1.3, chrome),
        (4.3, 2, r + 0.5, clay),
    ]:
        x, z = p + direction(a) * offset
        cylinder(
            "Bague",
            (x, side, z),
            (cos(rad(a)), 0, sin(rad(a))),
            radius,
            thick,
            mat,
            0.8,
        )


porcelain = material("Céramique • coquille", "E2D9C9", 0.31, 0.1)
pad = material("Silicone • sable", "796955", 0.69)


def gripper(p, a, side=0, closed=False):
    # Rounded parallel contact pads and two independently pivoted jaws.
    def local(q):
        return p + direction(a) * q[0] + direction(a + 90) * q[1]

    palm = rounded(
        Polygon(
            [
                (-2, -22),
                (13, -25),
                (26, -35),
                (43, -34),
                (49, -22),
                (49, 22),
                (43, 34),
                (26, 35),
                (13, 25),
                (-2, 22),
            ]
        ),
        8,
    )
    cushion("Pince • embase", rotated(palm, a, p), 48, 7.1, porcelain, side, False, 152)
    for sign in (-1, 1):
        pivot = (35, sign * 21)
        x, z = local(pivot)
        for f in (-1, 1):
            cylinder("Axe", (x, side + f * 24, z), Y, 8.7, 2.4, chrome, 1)
            cylinder("Médaillon", (x, side + f * 25, z), Y, 5.6, 1.3, clay, 0.5)

        def finger(q, sign=sign, pivot=pivot):
            u, v = q
            q = np.array([u, v * sign])
            if closed:
                angle = -sign * rad(16.7)
                v = q - pivot
                q = pivot + np.array(
                    [
                        cos(angle) * v[0] - sin(angle) * v[1],
                        sin(angle) * v[0] + cos(angle) * v[1],
                    ]
                )
            return local(q)

        outer = [
            (34, 13),
            (56, 21),
            (76, 37),
            (91, 39),
            (130, 36),
            (136, 42),
            (134, 51),
            (93, 58),
            (72, 56),
            (59, 48),
            (42, 33),
            (28, 27),
        ]
        shape = rounded(Polygon([finger(q) for q in outer]), 6.7)
        cushion("Mors", shape, 33, 5.3, porcelain, side, False, 188)
        shape = rounded(
            Polygon([finger(q) for q in [(88, 40), (89, 32), (130, 30), (132, 38)]]),
            3.2,
        )
        cushion("Patin", shape, 29, 2.5, pad, side, False, 106)
        for t in (92, 99, 106, 113, 120, 127):
            x, z = finger((t, 32 - (t - 89) * 0.05))
            cylinder("Strie", (x, side, z), Y, 1.16, 25, pad, 0.6)
        for f in (-1, 1):
            line = [
                finger(q) for q in [(49, 30), (62, 40), (76, 47), (90, 49), (123, 45)]
            ]
            tube("Insert", [(x, side + f * 16.36, z) for x, z in line], 0.78, clay)


def bearing(p, r, depth):
    x, z = p
    cylinder("Pivot", (x, 0, z), Y, r, depth, joint, 3)
    for s in (-1, 1):
        cylinder("Joint", (x, s * (depth / 2), z), Y, r - 2, 3.8, chrome, 1.5)
        cylinder("Cache", (x, s * (depth / 2 + 1.1), z), Y, r - 4, 5, linen, 2)


def arm(rest):
    if rest:
        link("Bras", (-43, 181), 90, 380, 55, 50, 59, -24)
        link("Avant-bras", (39, 541), -90, 207, 50, 46, 54, -24)
        cushion("Coude", rounded(box(-73, 521, 69, 586), 32), 67, 13, linen, -24)
        bearing_base = rounded(box(-73, 145, -9, 212), 28)
        cushion("Ancrage", bearing_base, 75, 13, linen, -18, True, 156)
        collar((39, 329), -90, 21, -24)
        gripper((39, 323), -90, -24, True)
    else:
        shoulder = np.array([-23.0, 1164.0])
        a = -114
        elbow = shoulder + 380 * direction(a)
        b = 127
        wrist = elbow + 340 * direction(b)
        link("Bras", shoulder + direction(a) * 4, a, 395, 55, 50, 59, 0)
        bearing(shoulder, 30, 66)
        link("Avant-bras", elbow + direction(b) * 17, b, 318, 50, 46, 54, 0)
        bearing(elbow, 29, 62)
        collar(wrist, b, 21)
        gripper(wrist + direction(b) * 8, b)


def build(rest):
    global root
    root = put("Repos" if rest else "Accueil", None)
    base = 385
    for side in (-1, 1):
        for x, r in [(-197, 39), (197, 39)]:
            cylinder("Galet", (x, side * 48, r), Y, r, 27, tire, 8)
            cylinder("Moyeu", (x, side * 62, r), Y, r * 0.62, 3, chrome, 1)
    plinth = rounded(box(-264, 24, 264, 137), 35)
    cushion("Socle", plinth, 132, 20, band, 0, True, 320)

    def inner(sign):
        return [(sign * x, z) for x, z in ellipse_arc(0, base, 203, 218, -89, 89, 145)]

    if rest:
        arc_panel(0, base, 90.68, 269.32, inner(-1))
        arc_panel(0, base, -89.32, 89.32, list(reversed(inner(1))))
    else:
        lip = ellipse_arc(0, base, 250, 218, -39, -89, 66)
        arc_panel(0, base, 90.68, 329, lip + inner(-1))
        # Opposing arcs share exactly the same inner/outer heights at the waist.
        top = base + 309 + 218
        waist = (base + top) / 2
        assert base + 218 == top - 309 and base + 309 == top - 218
        arc_panel(0, top, -89.32, -1, ellipse_arc(0, top, 203, 218, -1.3, -89, 88))
        arc_panel(0, top, 1, 89.32, ellipse_arc(0, top, 203, 218, 89, 1.3, 88))
        for z, h, r, m in [
            (top, 10, 42, joint),
            (top + 3.8, 3, 42, clay),
            (top - 3.8, 3, 42, clay),
        ]:
            cylinder("Rotation", (255, 0, z), Z, r, h, m, 1)
        for z in [top - 5.8, top + 5.8]:
            plate = cushion(
                "Jonction",
                rounded(box(210, -65, 300, 65), 17),
                5,
                1.9,
                welt,
                0,
                False,
                196,
            )
            plate.rotation_euler.x = pi / 2
            plate.location.z = z * 0.001
        cylinder("Bascule", (0, 0, waist), X, 32, 24, joint, 2)
        cylinder("Filet", (0, 0, waist), X, 33, 4, clay, 0.8)
        # Recess at the open end of the upper quarter.
        cushion(
            "Logement",
            rounded(box(-44, 1133, 27, 1198), 24),
            88,
            11,
            linen,
            0,
            True,
            128,
        )
        cube("Voyant", (46, -74.4, 1170), (19, 2.1, 3.4), 1, lightmat)
    arm(rest)
    ob = root
    root = None
    return ob


standing = build(False)
folded = build(True)


def show(o, visible):
    for item in [o, *o.children]:
        item.hide_render = not visible
        item.hide_viewport = not visible


for m in bpy.data.materials:
    m.use_nodes = False
for person, file in [(standing, "wave"), (folded, "rest")]:
    show(standing, person == standing)
    show(folded, person == folded)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(
        filepath=str(cache / (file + ".glb")),
        export_format="GLB",
        use_visible=True,
        export_animations=False,
        export_apply=True,
        export_texcoords=False,
        export_materials="EXPORT",
    )
for m in bpy.data.materials:
    m.use_nodes = True
sc.render.engine = "CYCLES"
sc.render.resolution_percentage = 100
sc.cycles.samples = int(os.getenv("SAMPLES", "36"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 3
sc.cycles.adaptive_threshold = 0.023
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
prefs = bpy.context.preferences.addons["cycles"].preferences
if sys.platform == "darwin" and prefs.get_devices_for_type("METAL"):
    prefs.compute_device_type = "METAL"
    for dev in prefs.get_devices_for_type("METAL"):
        dev.use = dev.type == "METAL"
    sc.cycles.device = "GPU"

sc.world = bpy.data.worlds.new("Sky")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.82, 0.88, 1, 1)
bg.inputs["Strength"].default_value = 0.20


def area(name, pos, target, w, h, power, tint):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size = w
    data.size_y = h
    data.energy = power
    data.color = tint
    ob = put(name, data)
    ob.location = V(pos)
    ob.rotation_euler = (V(target) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    return ob


def shot(name, position, target, lens, aspect, focus=0, fstop=5.6):
    if (
        name
        not in os.getenv(
            "SHOTS", "Salon Accueil Repos Texture Geste Ensemble Pince Face"
        ).split()
    ):
        return
    camera = put(name, bpy.data.cameras.new(name))
    camera.data.lens = lens
    camera.location = V(position)
    camera.rotation_euler = (
        (V(target) - V(position)).to_track_quat("-Z", "Y").to_euler()
    )
    if focus:
        camera.data.dof.use_dof = True
        camera.data.dof.focus_distance = focus
        camera.data.dof.aperture_fstop = fstop
    sc.camera = camera
    width = int(os.getenv("SIZE", "2400"))
    sc.render.resolution_x = int(width * min(1, aspect))
    sc.render.resolution_y = int(width / max(1, aspect))
    sc.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)


studio = put("Atelier", None)
root = studio
stone = material("Papier coquille", "E2DDD4", 0.83)
sweep = (
    [(-10000, 0)]
    + [(1000 + 1200 * sin(t), 1200 * (1 - cos(t))) for t in np.linspace(0, pi / 2, 80)]
    + [(2200, 8800)]
)
mesh(
    "Cyclorama",
    [(x, y, z) for y, z in sweep for x in (-10000, 10000)],
    [(i, i + 1, i + 3, i + 2) for i in range(0, len(sweep) * 2 - 2, 2)],
    stone,
)
area("Fenêtre", (-1.6, -0.52, 1.96), (0, 0, 0.62), 1.26, 1.96, 76, (1, 0.9, 0.77))
area("Réflecteur", (1.4, -1.7, 1.43), (0, 0, 0.64), 2, 2, 11, (1, 0.95, 0.9))
area("Contour", (0.48, 1.26, 2.1), (0, 0, 0.85), 1.18, 1.4, 102, (1, 0.94, 0.86))
root = None
show(standing, True)
show(folded, False)
shot("Accueil", (-1.21, -3.0, 1.075), (-0.082, 0, 0.615), 72, 0.8)
shot("Face", (0, -6.75, 0.61), (-0.069, 0, 0.61), 150, 0.8)
shot("Geste", (-1.24, -1.95, 1.24), (-0.134, 0, 0.982), 78, 1.36, 2.27, 8)
shot("Texture", (0.66, -0.81, 1.227), (0.237, 0, 0.918), 96, 1.38, 0.898, 9)
shot("Pince", (-0.78, -0.59, 1.217), (-0.389, 0, 1.134), 86, 1.28, 0.68, 9)
show(standing, False)
show(folded, True)
shot("Repos", (0.82, -2.23, 0.69), (0, 0, 0.34), 79, 1.15)
show(standing, True)
standing.location.x = -0.475
standing.rotation_euler.z = rad(19)
folded.location.x = 0.56
folded.rotation_euler.z = rad(-21)
shot("Ensemble", (0.07, -3.79, 0.922), (-0.051, 0, 0.616), 56, 1.61)
show(studio, False)


def oak(h):
    wood = material("Chêne", h, 0.38)
    nodes = wood.node_tree.nodes
    link = wood.node_tree.links.new
    bs = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    xyz = nodes.new("ShaderNodeTexCoord")
    obj = nodes.new("ShaderNodeObjectInfo")
    grain = nodes.new("ShaderNodeVectorMath")
    grain.operation = "MULTIPLY"
    grain.inputs[1].default_value = (2, 30, 4)
    link(xyz.outputs["Object"], grain.inputs[0])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 8.2
    noise.inputs["Detail"].default_value = 5
    noise.inputs["Distortion"].default_value = 0.65
    link(grain.outputs[0], noise.inputs["Vector"])
    link(obj.outputs["Random"], noise.inputs["W"])
    mix = nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = [x * 0.32 for x in color(h)[:3]] + [1]
    mix.inputs[2].default_value = [x * 1.52 for x in color(h)[:3]] + [1]
    link(noise.outputs[0], mix.inputs[0])
    link(mix.outputs[0], bs.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.00056
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], bs.inputs["Normal"])
    return wood


if "Salon" in os.getenv("SHOTS", "Salon").split():
    finishes = [
        oak(h) for h in ("AB7750", "BA845B", "AB7850", "B48155", "BE9067", "BF8C62")
    ]
    plaster = material("Plâtre", "E1D9CB", 0.88)
    paint = material("Boiserie", "EAE4D9", 0.48)
    mullion = material("Menuiserie", "E5DFD0", 0.38)
    brass = material("Laiton", "BE9A59", 0.32, 0.82)
    cube("Sous-plancher", (0, 0, -13), (9000, 9000, 8), 0, joint)
    w = 88
    n = 6
    for i in range(-32, 33):
        for j in range(-6, 7):
            for k, (dx, dy) in enumerate([(n / 2, 0.5), (n + 0.5, n / 2)]):
                px, py = (-i + n * j + dx) * w, (i + n * j + dy) * w
                x, y = px * 0.819 - py * 0.574, px * 0.574 + py * 0.819
                if -3450 < x < 3450 and -2800 < y < 1850:
                    cube(
                        "Parquet",
                        (x, y, -6),
                        (w * n - 0.75, w - 0.75, 12),
                        0.65,
                        random.choice(finishes),
                        35 + 90 * k,
                    )
    # Back wall with tall French casements and restrained mouldings.
    cube("Mur", (1480, 1360, 1460), (3610, 160, 3200), 1, plaster)
    cube("Mur", (-2245, 1360, 1460), (1230, 160, 3200), 1, plaster)
    cube("Allège", (-975, 1360, 156), (1300, 160, 312), 1, plaster)
    cube("Retour", (-2050, 0, 1470), (100, 4100, 3000), 1, plaster)
    for z, h, d in [(63, 126, 31), (130, 12, 39), (143, 12, 32), (153, 6, 20)]:
        cube("Plinthe", (520, 1281 - d / 2, z), (5140, d, h), 3.0, paint)
    for z, h, d in [(764, 50, 24), (791, 11, 30), (800, 9, 22), (730, 10, 19)]:
        cube("Cimaise", (1450, 1281 - d / 2, z), (3500, d, h), 2.6, paint)
    for col in range(3):
        left = -202 + col * 992
        for low, high in [(234, 650), (902, 2330)]:
            for offset, thick, d in [(0, 18, 14), (15, 6, 7)]:
                for x in [left + offset, left + 870 - offset]:
                    cube(
                        "Moulure",
                        (x, 1276, (low + high) / 2),
                        (thick, d, high - low - 2 * offset),
                        2,
                        paint,
                    )
                for z in [low + offset, high - offset]:
                    cube(
                        "Moulure",
                        (left + 435, 1276, z),
                        (870 + thick - 2 * offset, d, thick),
                        2,
                        paint,
                    )
    cube("Appui", (-975, 1310, 305), (1410, 321, 42), 6, paint)
    for x in [-1620, -975, -330]:
        cube("Dormant", (x, 1320, 1540), (74, 120, 2460), 4, mullion)
        for sign in (-1, 1):
            cube("Parclose", (x + 42 * sign, 1330, 1540), (18, 72, 2460), 3, mullion)
    for z in (359, 811, 1570, 2150):
        cube("Traverse", (-975, 1328, z), (1280, 82, 43), 3, mullion)
        cube("Parclose", (-975, 1309, z - 22), (1280, 55, 12), 3, mullion)
    for x in [-1288, -652]:
        cube("Petit bois", (x, 1330, 1530), (22, 50, 2380), 3, mullion)
    cylinder("Crémone", (-974, 1241, 1260), Y, 21, 48, brass, 4)
    cube("Poignée", (-974, 1207, 1209), (17, 21, 115), 8, brass)
    # Daylight from a large opening and a band of sun filtered by the mullions.
    sky = material("Jour", "F2F4FF")
    sh = next(n for n in sky.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    sh.inputs["Emission Color"].default_value = color("E3EBFF")
    sh.inputs["Emission Strength"].default_value = 2.8
    back = cube("Ciel", (-1500, 5400, 1650), (7000, 30, 5000), 0, sky)
    back.visible_shadow = False
    facade = material("Pierre", "E7D5B6", 0.81)
    for x in (-3310, -2350, -1390, -430, 530):
        cube("Façade", (x, 4650, 1350), (340, 320, 3600), 3, facade)
    for z in (-40, 124, 1650, 1700):
        cube("Corniche", (-1650, 4300, z), (4200, 680, 68), 6, paint)
    # Distant façade, deep reveals, tall window frames and wrought-iron rails.
    glass = material("Reflet du ciel", "9EAEB6", 0.18, 0.25)
    reflect = next(n for n in glass.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    reflect.inputs["Emission Color"].default_value = color("AABFCB")
    reflect.inputs["Emission Strength"].default_value = 1.65
    for x in (-2830, -1870, -910, 50):
        cube("Vitrage", (x, 4990, 910), (623, 32, 1750), 1, glass)
        for dx in (-292, 0, 292):
            cube("Châssis", (x + dx, 4860, 910), (45, 140, 1750), 2, paint)
        for z in (390, 910, 1380):
            cube("Bois", (x, 4840, z), (598, 94, 30), 1, paint)
        for z in (160, 210, 1770):
            cube("Bandeau", (x, 4350, z), (856, 554, 38), 3, paint)
    railing = material("Ferronnerie", "474B4D", 0.39, 0.33)
    for z in (435, 608, 638):
        cube("Lisse", (-987, 1670, z), (1330, 23, 17), 4, railing)
    for x in range(-1660, -290, 108):
        cube("Barreau", (x, 1670, 486), (13, 14, 269), 3, railing)
        tube(
            "Volute",
            [(a, 1670, b) for a, b in ellipse_arc(x + 54, 521, 42, 72, 0, 360, 46)],
            5.8,
            railing,
        )
    curtain = material("Voilage", "E6DDD0", 0.89, 0, True)
    for end, width in [(-1700, 312), (-266, 228)]:
        cloth = []
        for j in range(36):
            for i in range(121):
                t = i / 120
                cloth.append(
                    (
                        end + (t - 0.5) * width * (1 + 0.06 * cos(j * 0.24)) + 0.17 * j,
                        1080
                        + 44 * cos(9 * pi * t + 0.03 * j)
                        + 14 * sin(16 * pi * t)
                        + 13 * sin(j * 0.36),
                        6 + j * 73 + 6 * cos(9 * pi * t),
                    )
                )
        mesh(
            "Rideau",
            cloth,
            [
                (j * 121 + i, j * 121 + i + 1, (j + 1) * 121 + i + 1, (j + 1) * 121 + i)
                for j in range(35)
                for i in range(120)
            ],
            curtain,
        )
    bg.inputs["Strength"].default_value = 0.12
    area(
        "Jour", (-1.05, 1.59, 1.56), (-0.08, 0, 0.36), 1.19, 2.38, 154, (0.90, 0.94, 1)
    )
    area(
        "Hors champ",
        (-1.95, -0.61, 1.95),
        (0.15, 0, 0.52),
        1.28,
        1.96,
        86,
        (1, 0.89, 0.73),
    )
    area("Mur", (1.74, -1.4, 1.41), (0.2, 0, 0.61), 1.75, 2.7, 9, (1, 0.9, 0.76))
    for o in sc.objects:
        if o.location.y > 3.9:
            o.visible_shadow = False
    sun = put("Soleil", bpy.data.lights.new("Soleil", "SUN"))
    sun.data.energy = 3.75
    sun.data.angle = 0.047
    sun.data.color = (1, 0.79, 0.53)
    sun.rotation_euler = V((0.64, -1, -0.81)).to_track_quat("-Z", "Y").to_euler()
    standing.location = (-0.412, 0, 0)
    standing.rotation_euler.z = rad(32)
    folded.location = (0.515, -0.032, 0)
    folded.rotation_euler.z = rad(-29)
    shot("Salon", (0.155, -3.58, 0.894), (-0.053, 0.02, 0.62), 50, 16 / 9, 3.56, 4.2)
