"""Generate the Loop D60 open frame in an isolated Python 3.11 process.

uv run --python 3.11 --with bpy==4.5.3 --with 'numpy<2' gen_frame.py OUTPUT
Use SAMPLES=32 SIZE=1800 to override the Cycles still settings.
The coordinate system is X forward, Y transverse, Z up. Draw in mm, store in m.
"""

import itertools
import math
import os
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy  # isort: split

import bmesh
from mathutils import Matrix
from mathutils import Vector as V

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run as a standalone bpy script in an empty process")
out = Path(sys.argv[-1]).resolve()
out.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "Loop D60"
sc.unit_settings.system = "METRIC"
sc.unit_settings.length_unit = "MILLIMETERS"
bpy.context.preferences.filepaths.save_version = 0
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
origin = V((0, 0, 0))


def material(name, hexcolor, metal, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    c = [
        (x / 255 / 12.92 if x < 11 else ((x / 255 + 0.055) / 1.055) ** 2.4)
        for x in bytes.fromhex(hexcolor)
    ] + [1]
    m.diffuse_color = c
    m.metallic = metal
    m.roughness = rough
    shader = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for k, v in (("Base Color", c), ("Metallic", metal), ("Roughness", rough)):
        shader.inputs[k].default_value = v
    return m


alu = material("6061 | satin aluminium", "C4CDD4", 0.87, 0.265)
steel = material("Stainless | machined", "9BA6B3", 0.91, 0.215)
pla = material("PLA | bone", "E5D9C3", 0, 0.43)
web = material("PLA | flax", "C4B499", 0, 0.47)
body = material("Motor | graphite", "303942", 0.55, 0.29)
trim = material("Anodized | clay", "D06938", 0.6, 0.27)
dark = material("Gasket | carbon", "10151C", 0.16, 0.41)
tyre = material("Elastomer | tread", "22262B", 0, 0.64)
poly = material("Glass nylon | slate", "475460", 0.18, 0.37)
pcb = material("Controller | solder mask", "23554E", 0.22, 0.42)
brass = material("Contacts | brass", "CDA060", 0.78, 0.24)
cell = material("LFP | olive", "576B5D", 0.17, 0.4)
glass = material("Lens | coated", "15334D", 0.58, 0.12)
group = None


def section(name):
    global group
    group = bpy.data.collections.new(name)
    sc.collection.children.link(group)


def obj(name, data, parent=None, p=origin):
    o = bpy.data.objects.new(name, data)
    group.objects.link(o)
    o.parent = parent
    o.location = V(p) * 0.001
    return o


def joint(name, parent, p, axis):
    o = obj(name, None, parent, p)
    o.empty_display_type = "CIRCLE"
    o.empty_display_size = 0.039
    o.lock_location = (True,) * 3
    o.lock_scale = (True,) * 3
    o.lock_rotation = tuple(i != axis for i in range(3))
    return o


# Batch fittings by assembly and finish. Keep each mesh in its pivot's local frame.
batches = {}


def mesh(name, mat, verts, faces, smooth=False):
    key = (name, mat)
    v, f, s = batches.setdefault(key, ([], [], []))
    n = len(v)
    v.extend(tuple(V(p) * 0.001) for p in verts)
    f.extend(tuple(n + i for i in face) for face in faces)
    s.extend([smooth] * len(faces) if isinstance(smooth, bool) else smooth)


def finish(parent):
    for (name, mat), (v, f, s) in batches.items():
        data = bpy.data.meshes.new(name)
        data.from_pydata(v, [], f)
        data.materials.append(mat)
        data.polygons.foreach_set("use_smooth", s)
        data.update()
        obj(name, data, parent)
    batches.clear()


def basis(n):
    n = V(n).normalized()
    u = n.cross(Z if abs(n.z) < 0.9 else Y).normalized()
    return u, n.cross(u)


def profile(name, mat, c, n, rings, count=40, closed=False):
    # Lathe an axial profile. Outline goes from the negative end to the positive end.
    c = V(c)
    n = V(n).normalized()
    u, v = basis(n)
    rays = [
        u * cos(2 * pi * i / count) + v * sin(2 * pi * i / count) for i in range(count)
    ]
    vs = [c + n * t + r * d for t, r in rings for d in rays]
    fs = []
    shading = []
    for i in range(len(rings) - int(not closed)):
        j = (i + 1) % len(rings)
        for k in range(count):
            h = (k + 1) % count
            fs.append((i * count + k, i * count + h, j * count + h, j * count + k))
            shading.append(count > 8 and abs(rings[i][0] - rings[j][0]) > 0.0001)
    if not closed:
        fs.extend(
            [tuple(reversed(range(count))), tuple(range(len(vs) - count, len(vs)))]
        )
        shading.extend([False, False])
    mesh(name, mat, vs, fs, shading)


def disk(name, mat, c, n, r, h, b=0.0, k=40):
    a = h / 2
    b = min(b, a * 0.86, r * 0.45)
    rings = (
        [(-a, r - b), (-a + b, r), (a - b, r), (a, r - b)] if b else [(-a, r), (a, r)]
    )
    profile(name, mat, c, n, rings, k)


def rod(name, mat, a, b, r, k=16):
    a, b = V(a), V(b)
    disk(name, mat, (a + b) * 0.5, b - a, r, (a - b).length, 0, k)


def bolt(c, n, r=3):
    n = V(n)
    c = V(c)
    disk("Socket heads", steel, c + n * r * 0.26, n, r, r * 0.57, r * 0.12, 12)
    disk("Hex recesses", dark, c + n * r * 0.55, n, r * 0.51, r * 0.04, 0, 6)


def bolt_circle(c, n, r, num, size):
    u, v = basis(n)
    for i in range(num):
        a = 2 * pi * (i + 0.5) / num
        bolt(c + r * (u * cos(a) + v * sin(a)), n, size)


def box(name, mat, c, d, b=1, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for vert in bm.verts:
        vert.co = V([v * size for v, size in zip(vert.co, d)])
    if b:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=min(min(d) * 0.46, b),
            segments=3,
            affect="EDGES",
        )
    bm.verts.index_update()
    mesh(
        name,
        mat,
        [V(c) + (rot @ v.co if rot else v.co) for v in bm.verts],
        [[v.index for v in face.verts] for face in bm.faces],
    )
    bm.free()


def actuator(name, c, n, r, length):
    # Cylindrical gearbox, twin retaining rings and bolted output flanges.
    c, n = V(c), V(n)
    a = length * 0.5
    disk(name + " | stator", body, c, n, r - 1, length - 8, 2, 64)
    for i in range(-3, 4):
        disk(name + " | fins", poly, c + n * i * 4.4, n, r, 2.4, 0.48, 56)
    for s in (-1, 1):
        m = n * s
        for offset, rad, h, mat in [
            (a - 12, r, 3, trim),
            (a - 7, r, 6, steel),
            (a - 3, r * 0.95, 5, body),
            (a - 1, r * 0.78, 2, trim),
            (a + 0.3, r * 0.53, 1.8, dark),
            (a + 1.6, r * 0.41, 2, alu),
            (a + 2.7, r * 0.22, 1.5, body),
        ]:
            disk(name + " | output", mat, c + m * offset, n, rad, h, 0.65, 56)
        bolt_circle(c + m * a, m, r * 0.663, 10, 2.9)
        bolt_circle(c + m * (a + 2.6), m, r * 0.313, 6, 2)
        disk(name + " | encoder", trim, c + m * (a + 3.6), n, r * 0.115, 1, 0.25, 32)


def wheel(parent, x, y, r, w):
    drive = r == 75
    p = joint("J0_Drive" if drive else "Caster", parent, (x, y, r), 1)
    s = 1 if y > 0 else -1
    n = Y * s
    a = w / 2
    profile(
        "Tyre",
        tyre,
        origin,
        n,
        [
            (-a, r * 0.68),
            (-a, r - 7),
            (-a + 3, r - 2),
            (-a + 5, r - 1),
            (a - 5, r - 1),
            (a - 3, r - 2),
            (a, r - 7),
            (a, r * 0.68),
        ],
        72,
        True,
    )
    count = 48 if drive else 32
    for i in range(count):
        q = Matrix.Rotation(2 * pi * i / count, 3, "Y")
        box(
            "Tread blocks",
            tyre,
            q @ (Z * (r - 1.6)),
            (r * 4.7 / count, w - 11, 3),
            0.55,
            q,
        )
    disk("Rim", alu, origin, n, r * 0.706, w - 3, 2, 64)
    disk("Recess", body, n * (a - 1), n, r * 0.618, 3, 1, 56)
    for i in range(8):
        q = Matrix.Rotation(pi * i / 4, 3, "Y")
        box(
            "Wheel spokes",
            poly,
            n * (a + 0.2) + q @ (Z * r * 0.44),
            (r * 0.14, 3, r * 0.39),
            1.2,
            q,
        )
    disk("Hub", steel, n * a, n, r * 0.389, 5, 1.5)
    disk("Bearing", trim, n * (a + 2.5), n, r * 0.269, 3, 0.6)
    disk("Axle", dark, n * (a + 4), n, r * 0.146, 3, 0.6)
    bolt_circle(n * (a + 2.5), n, r * 0.325, 6, 2.6 if drive else 1.8)
    bolt(n * (a + 5.5), n, 4)
    finish(p)
    return p


section("01   Chassis • J0")
root = joint("D60", None, origin, 2)
for s in (-1, 1):
    wheel(root, 220, s * 100, 75, 40)
    wheel(root, -240, s * 100, 40, 32)
for s in (-1, 1):
    for z in (30, 150):
        rod("Cross tubes", alu, (s * 300, -120, z), (s * 300, 120, z), 13, 28)
    rod("Upper sill", alu, (-300, s * 120, 150), (300, s * 120, 150), 13, 28)
    # Leave wheel openings in the bottom rails.
    rod("Lower sill", alu, (-194, s * 120, 30), (148, s * 120, 30), 13, 28)
    for x in (-300, 300, -120, 120):
        r = 13 if abs(x) == 300 else 10
        rod("Posts", alu, (x, s * 120, 30), (x, s * 120, 150), r, 24)
        for z in (30, 150):
            box("Frame nodes", poly, (x, s * 120, z), (2 * r, 2 * r, 2 * r), 4)
            bolt((x, s * (120 + r), z), s * Y, 3.8)
    for x in (-193, 146):
        rod("Wheel stops", poly, (x, s * 120, 30), (x, s * 120, 150), 7)
    for x, r in ((220, 75), (-240, 40)):
        rod("Axle", steel, (x, s * 46, r), (x, s * 84, r), 11)
        box("Bearing seat", body, (x, s * 68, r + 16), (36, 17, 52), 4)
    disk("Traction motor", body, (220, s * 43, 75), Y, 35, 65, 3)
    disk("Reducer", alu, (220, s * 67, 75), Y, 36, 13, 1)
    rod("Transoms", poly, (s * 120, -120, 150), (s * 120, 120, 150), 10)
for x0, x1, y in [(-300, -194, 80), (-194, 143, 120), (143, 300, 78)]:
    box("Floor | 8 mm", poly, ((x0 + x1) / 2, 0, 34), (x1 - x0, y * 2, 8), 1.5)
finish(root)

section("02   Power • controller")
power = obj("Power", None, root)
box("Ballast", steel, (-255, 0, 64), (70, 160, 52), 4)
box("LFP | 260 x 160 x 92", cell, (-80, 0, 84), (260, 160, 92), 6)
box("LFP | lid", body, (-80, 0, 124), (261, 161, 10), 2)
for x in (-173, 12):
    box("Battery strap", dark, (x, 0, 86), (16, 166, 96), 3)
    for s in (-1, 1):
        box("Strap anchor", steel, (x, s * 87, 45), (21, 16, 10), 1)
        bolt((x, s * 88, 50), Z, 3)
for y in (-40, 40):
    disk("Terminal", trim if y < 0 else dark, (32, y, 132), Z, 8, 6, 1)
    bolt((32, y, 135), Z, 4)
    pts = [
        (32, y, 136),
        (32, y, 141),
        (49, y, 141),
        (60, y, 126),
        (60, y, 87),
        (75, y, 87),
    ]
    for a, b in itertools.pairwise(pts):
        rod("Power loom", trim if y < 0 else dark, a, b, 2.8)
box("Control unit", body, (115, 0, 56), (110, 120, 36), 4)
box("Driver PCB", pcb, (115, 0, 78), (105, 116, 3), 1)
for x in range(85, 150, 6):
    box("Heat sink", alu, (x, 0, 95), (2.6, 58, 30), 0.8)
for y in (-43, 43):
    for x in (80, 98, 116, 134, 152):
        disk("Capacitors", dark, (x, y, 89), Z, 6, 20, 1, 16)
        disk("Vents", alu, (x, y, 99), Z, 5, 1, 0, 16)
finish(power)


def rail(c, a, b, r, y, t, mat):
    # Sweep a round tube along the actual radius, independent of the bay count.
    k = 24
    count = math.ceil(b - a)
    verts = []
    faces = []
    for i in range(count + 1):
        alpha = radians(a + (b - a) * i / count)
        u = X * cos(alpha) + Z * sin(alpha)
        for j in range(k):
            q = 2 * pi * j / k
            verts.append(c + u * (r + t * cos(q)) + Y * (y + t * sin(q)))
            if i < count:
                v = i * k + j
                w = i * k + (j + 1) % k
                faces.append((v, w, w + k, v + k))
    faces.extend([tuple(reversed(range(k))), tuple(range(count * k, count * k + k))])
    mesh(
        "Rail | %g mm" % (2 * t),
        mat,
        verts,
        faces,
        [True] * (len(faces) - 2) + [False, False],
    )


def ring(parent, c, a, b, count, top=False):
    for s in (-1, 1):
        for r in (193, 287):
            rail(c, a, b, r, s * 107, 13 if r == 287 else 11, alu if r == 287 else pla)
            rail(c, a, b, r, s * 70, 11, pla)

    def pt(i, r, y):
        angle = radians(a + i * (b - a) / count)
        return c + V((r * cos(angle), y, r * sin(angle)))

    for i in range(count + 1):
        end = i in (0, count)
        for s in (-1, 1):
            for r in (193, 287):
                rod("Cheek ties", web, pt(i, r, s * 70), pt(i, r, s * 107), 9)
                p = pt(i, r, s * 107)
                disk("Bushes", body if end else poly, p + Y * s * 10, Y, 10.6, 5, 1, 20)
                bolt(p + Y * s * 12.5, Y * s, 4)
            for y in (70, 107):
                rod(
                    "Ribs",
                    pla,
                    pt(i, 193, s * y),
                    pt(i, 287, s * y),
                    9 if not end else 11,
                )
            if i < count:
                j, k = (i, i + 1) if i % 2 == 0 else (i + 1, i)
                rod("Warren braces", web, pt(j, 287, s * 107), pt(k, 193, s * 107), 7)
        # Keep the shoulder exit clear where the working arm crosses the top arc.
        if not (top and i >= 3):
            rod("Outer ties", pla, pt(i, 287, 70), pt(i, 287, -70), 9)
        if i < count and not (top and i >= 2):
            rod("Shear braces", web, pt(j, 287, 107), pt(k, 287, -107), 7)
    finish(parent)


section("03   Fixed C • 130°")
box("Plinth", poly, (-189, 0, 158), (110, 200, 16), 4)
for s in (-1, 1):
    y = s * 85
    for x, z in [(-230, 301), (-150, 356)]:
        box("Fork | upright", pla, (x, y, (162 + z) / 2), (24, 30, z - 162), 5)
        box("Fork | socket", body, (x, y, 179), (28, 30, 30), 3)
        bolt((x, 100 * s, 179), s * Y, 4.2)
    rod("Fork | diagonal", web, (-230, y, 180), (-150, y, 326), 10)
    rod("Fork | saddle", poly, (-230, y, 292), (-150, y, 357), 14, 24)
    for x in (-219, -159):
        bolt((x, s * 52, 166), Z, 5)
for z in (204, 275):
    rod("Fork | bridge", pla, (-230, -85, z), (-230, 85, z), 10)
finish(root)
ring(root, V((0, 0, 480)), 90, 220, 10)
actuator("J1", (-72.5, 0, 720), X, 40, 115)
for s in (-1, 1):
    box("J1 | yoke", body, (-36, s * 49, 720), (22, 49, 71), 5)
finish(root)

section("04   Lower quadrant • J1")
j1 = joint("J1", root, (0, 0, 720), 0)
disk("J1 | pivot", trim, (-1.5, 0, 0), X, 55, 27, 3, 72)
disk("J1 | rotor", body, (12, 0, 0), X, 47, 5, 1)
bolt_circle(X * 14.5, X, 39, 12, 3.8)
for s in (-1, 1):
    box("J1 | clamp", body, (17, s * 58, 0), (24, 38, 72), 4)
finish(j1)
ring(j1, V((0, 0, 240)), -90, 0, 6)
actuator("J2", (240, 0, 180), Z, 40, 120)
for s in (-1, 1):
    box("J2 | cradle", body, (240, s * 51, 212), (65, 45, 24), 4)
finish(j1)

section("05   Upper quadrant • J2")
j2 = joint("J2", j1, (240, 0, 240), 2)
disk("J2 | pivot", trim, (0, 0, 10), Z, 50, 20, 2, 64)
disk("J2 | rotor", body, (0, 0, 20), Z, 44, 5, 1)
bolt_circle(Z * 22.5, Z, 36, 10, 3.8)
for s in (-1, 1):
    box("J2 | clamp", body, (0, s * 55, 19), (60, 42, 19), 3)
finish(j2)
ring(j2, V((-240, 0, 0)), 0, 90, 6, True)
shoulder = V((-260, 0, 240))
for s in (-1, 1):
    box("Shoulder | gussets", poly, shoulder + V((23, s * 61, 0)), (46, 16, 94), 6)
    disk("Shoulder | bosses", steel, shoulder + s * Y * 55, Y, 23, 10, 1)
finish(j2)

# Keep the reference camera as a removable module. It overlaps the arm in elevation.
section("06   Sensor • reference")
camera_module = obj("Sensor", None, j2)
hc = V((-240 + 315 * cos(radians(52)), 0, 315 * sin(radians(52)) + 5))
box("Stereo | body", body, hc, (80, 100, 70), 7)
for s in (-1, 1):
    p = hc + V((40, s * 26, 0))
    disk("Lens | mount", steel, p, X, 15, 7, 1)
    disk("Lens | hood", dark, p + 5 * X, X, 13, 6, 1)
    disk("Lens | optic", glass, p + 8 * X, X, 10, 2, 0.8)
finish(camera_module)
group.hide_render = True
group.hide_viewport = True


def beam(parent, start, end, h, bays):
    corners = [(h, h), (-h, h), (-h, -h), (h, -h)]

    def corner(i, k):
        y, z = corners[k % 4]
        return V((start + (end - start) * i / bays, y, z))

    for k in range(4):
        rod("PLA | 18 mm", pla, corner(0, k), corner(bays, k), 9, 24)
        for i in range(bays + 1):
            p = corner(i, k)
            rod("Cross ties", web, p, corner(i, k + 1), 5.5)
            if i < bays:
                m = (k + i) % 2
                rod("Diagonals", web, corner(i, k + m), corner(i + 1, k + 1 - m), 4.8)
            if i in (0, bays):
                disk(
                    "Ferrules", steel, p + (6 if i == 0 else -6) * X, X, 10.3, 12, 1, 20
                )
    for x in (start, end):
        box("End block", poly, (x, 0, 0), (12, 2 * h + 9, 2 * h + 9), 4)
        for s in (-1, 1):
            for sign in (-1, 1):
                bolt((x, s * (h + 4.5), sign * h * 0.54), Y * s, 2.7)
    finish(parent)


section("07   Upper arm • J3")
j3 = joint("J3", j2, shoulder, 1)
actuator("J3", origin, Y, 60, 92)
finish(j3)
rod("Elbow | tenon", body, (304, 0, 0), (336, 0, 0), 16, 32)
beam(j3, 55, 312, 22, 4)
section("08   Forearm • J4")
j4 = joint("J4", j3, (380, 0, 0), 1)
actuator("J4", origin, Y, 50, 84)
finish(j4)
rod("Elbow | tenon", body, (43, 0, 0), (75, 0, 0), 16, 32)
rod("Wrist | tenon", body, (278, 0, 0), (309, 0, 0), 13, 32)
beam(j4, 68, 284, 19, 3)
section("09   Wrist • J5")
j5 = joint("J5", j4, (340, 0, 0), 1)
actuator("J5", origin, Y, 40, 76)
finish(j5)
rod("Wrist | tenon", body, (31, 0, 0), (69, 0, 0), 15, 32)
beam(j5, 62, 140, 34, 2)
box("Palm | pad", tyre, (99, 0, 42), (79, 45, 8), 3)
for i in range(5):
    box("Palm | grip", dark, (71 + 14 * i, 0, 46), (7, 44, 2), 0.9)
for s in (-1, 1):
    box("Thumb | bracket", poly, (61, s * 27, 48), (18, 7, 31), 2)
    bolt((59, s * 30.5, 59), s * Y, 3)
finish(j5)
section("10   Thumb • J6")
j6 = joint("J6", j5, (59, 0, 59), 1)
actuator("J6", origin, Y, 13, 38)
for y in (-12, 12):
    rod("Thumb | links", pla, (0, y, 0), (75, y, 0), 7)
disk("Thumb | return", poly, (75, 0, 0), Y, 9, 38, 1)
box("Thumb | contact", tyre, (49, 0, -5), (54, 35, 8), 3)
finish(j6)

# Values are the twin's angles. D60 folds about X, yaw is around Z.
poses = [
    ("Travail", (180, 0, 10, -70, -30, 29)),
    ("Repli du plan", (0, 0, -80, -175, -180, 8)),
    ("Rangement alternatif", (0, 0, -66, -120, -113, 10)),
    ("Bras à plat", (180, 0, 0, 0, 0, 8)),
]


def set_pose(values, update=True):
    for o, axis, v in zip(
        [j1, j2, j3, j4, j5, j6],
        [0, 2, 1, 1, 1, 1],
        [values[0] - 180, values[1], *[-v for v in values[2:]]],
    ):
        o.rotation_euler[axis] = radians(v)
    if update:
        bpy.context.view_layer.update()


def position(o):
    return o.matrix_world.translation * 1000


def check(i):
    set_pose(poses[i][1])
    points = [position(j) for j in (j1, j2, j3, j4, j5)]
    tip = j5.matrix_world @ V((0.140, 0, 0)) * 1000
    print(poses[i][0], *[tuple(round(x, 2) for x in p) for p in points + [tip]])
    assert abs((points[2] - points[3]).length - 380) < 0.01
    assert abs((points[4] - points[3]).length - 340) < 0.01
    assert abs((tip - points[4]).length - 140) < 0.01
    assert abs(points[2].z - (240 if i in (1, 2) else 1200)) < 0.01
    if i == 0:
        assert abs(points[3].z + 50 - 1316) < 0.1
    if i == 1:
        assert 50 < (points[2] - points[4]).length < 52
    if i == 2:
        assert (points[2] - points[4]).length > 100
    if i == 3:
        assert abs((tip - points[2]).length - 860) < 0.01


for i in range(4):
    check(i)
for i, suffix in [(1, "Repli"), (0, "Travail")]:
    set_pose(poses[i][1])
    bpy.ops.export_scene.gltf(
        filepath=str(out / f"D60-{suffix}.glb"),
        export_format="GLB",
        export_animations=False,
        use_visible=True,
        export_extras=True,
    )

section("11   Studio")
studio = group
floor = material("Studio | pearl", "CFD4D8", 0, 0.79)
sweep = (
    [(-10000, 0)]
    + [
        (1700 + 1350 * sin(i * pi / 64), 1350 * (1 - cos(i * pi / 64)))
        for i in range(33)
    ]
    + [(3050, 8500)]
)
mesh(
    "Cyclorama",
    floor,
    [(x, y, z) for y, z in sweep for x in (-10000, 10000)],
    [(i, i + 1, i + 3, i + 2) for i in range(0, len(sweep) * 2 - 2, 2)],
    True,
)
finish(None)
sc.world = bpy.data.worlds.new("Softbox")
sc.world.use_nodes = True
background = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
background.inputs["Color"].default_value = (0.51, 0.59, 0.72, 1)
background.inputs["Strength"].default_value = 0.48


def light(name, loc, watts, width, height, color):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size = width
    data.size_y = height
    data.energy = watts
    data.color = color
    o = obj(name, data, None, loc)
    o.rotation_euler = (
        (V((0, 0, 0.68)) - o.location).to_track_quat("-Z", "Y").to_euler()
    )


light("Key", (-1300, -1700, 2370), 85, 1.8, 1.65, (1, 0.91, 0.80))
light("Strip", (1450, -480, 1660), 48, 0.38, 1.9, (0.82, 0.9, 1))
light("Rim", (-170, 1100, 1960), 105, 1.3, 1.3, (1, 0.97, 0.94))
light("Bounce", (-950, 250, 830), 22, 0.4, 1.6, (0.78, 0.9, 1))


def camera(name, target, az, el, span):
    cam = obj(name, bpy.data.cameras.new(name))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = span
    a, e = radians(az), radians(el)
    v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))
    cam.location = V(target) + v * 4
    cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    return cam


main = camera("01  Work", (0.116, 0, 0.654), 24, 12, 1.60)
fold = camera("02  Fold", (0, 0, 0.381), 32, 20, 1.09)
front = camera("03  Elevation", (0.13, 0, 0.657), 0, 0, 1.55)
close = camera("04  Detail", (0.22, 0, 1.085), -34, 24, 0.82)

sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.getenv("SAMPLES", "32"))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 3
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.027
sc.render.image_settings.file_format = "PNG"
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.frame_start = 1
sc.frame_end = len(poses)
for i, (label, angles) in enumerate(poses, 1):
    sc.timeline_markers.new(label, frame=i)
    set_pose(angles, False)
    for o in (j1, j2, j3, j4, j5, j6):
        o.keyframe_insert(data_path="rotation_euler", frame=i)
        for curve in o.animation_data.action.fcurves:
            for pt in curve.keyframe_points:
                pt.interpolation = "CONSTANT"
for i in range(len(poses)):
    sc.frame_set(i + 1)
    assert abs(position(j3).z - (240 if i in (1, 2) else 1200)) < 0.01
    assert abs(position(j5).x - [524.23, -42.01, -203.58, 700][i]) < 0.02
sc.frame_set(1)
sc.camera = main
sc.render.resolution_x = 1440
sc.render.resolution_y = 1800
studio.hide_viewport = True
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.overlay.show_overlays = False
        space.shading.color_type = "MATERIAL"
        space.shading.show_cavity = True
        space.shading.cavity_type = "BOTH"
        space.region_3d.view_distance = 1.94
        space.region_3d.view_location = (0.11, 0, 0.68)
        space.region_3d.view_rotation = main.rotation_euler.to_quaternion()
        space.region_3d.view_perspective = "ORTHO"
bpy.data.texts.new("Mode d’emploi").write("""D60   /   Ossature, échelle réelle
Images fixes sur la chronologie
1   Travail, vue A
2   Repli du dessin, avec chevauchement de J3 et J5
3   Variante de rangement, proposée pour séparer ces axes
4   Bras à plat, vue D
Les objets J1 à J6 portent les rotations locales. Le pouce pivote autour de J6.
Les positions sont indépendantes. Les trajectoires ne sont pas validées.
La caméra de tête du plan est masquée dans la collection 06.
Les tubes du socle dépassent de 13 mm par côté les cotes sur axes.
""")
bpy.ops.wm.save_as_mainfile(filepath=str(out / "D60.blend"), compress=True)
prefs = bpy.context.preferences.addons["cycles"].preferences
if sys.platform == "darwin" and prefs.get_devices_for_type("METAL"):
    prefs.compute_device_type = "METAL"
    for device in prefs.get_devices_for_type("METAL"):
        device.use = device.type == "METAL"
    sc.cycles.device = "GPU"
size = int(os.getenv("SIZE", "1800"))
if not size:
    sys.exit(0)
for i, cam, ratio, suffix in [
    (1, main, 0.8, "Travail"),
    (2, fold, 1, "Repli"),
    (3, fold, 1, "Variante"),
    (1, close, 1.25, "Detail"),
    (1, front, 0.8, "Face"),
]:
    sc.frame_set(i)
    sc.camera = cam
    sc.render.resolution_x = int(size * ratio)
    sc.render.resolution_y = size
    sc.render.filepath = str(out / f"D60-{suffix}.png")
    bpy.ops.render.render(write_still=True)
