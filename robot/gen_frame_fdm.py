"""Generate D60 FDM prototype plates and assemble them in the D60 reference rig.

Python 3.11 with bpy 4.5.3, numpy 1.26, shapely, trimesh, mapbox-earcut, scipy.
Run gen_frame_fdm.py PATH/TO/D60.blend OUTPUT_DIR [CONTROL_DIR]. Dimensions in millimetres.
"""

import csv
import math
import os
import sys
from collections import Counter
from pathlib import Path

import bpy
import numpy as np
import trimesh
from shapely.affinity import rotate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

source = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
stls = out / "STL"
stls.mkdir(parents=True, exist_ok=True)
parts = {}
counts = Counter()
instances = []
hardware = []
M5 = 5.5
M4 = 4.5


def polar(r, a):
    a = math.radians(a)
    return r * math.cos(a), r * math.sin(a)


def arc(r, a, b):
    return [polar(r, v) for v in np.linspace(a, b, 49)]


def rib(points, width):
    return LineString(points).buffer(width / 2, quad_segs=12)


def disc(p, r):
    return Point(p).buffer(r, quad_segs=16)


def bore(shape, p, d):
    assert shape.contains(disc(p, d / 2 + 1.9)), (p, d)
    return shape.difference(disc(p, d / 2))


def web(outline, ribs, pads, radius=5):
    skeleton = unary_union([*ribs, *[disc(p, r) for p, r in pads]])
    # Fillet web roots before drilling, then trim the outside to its design datum.
    return (
        skeleton.buffer(radius, quad_segs=12)
        .buffer(-radius, quad_segs=12)
        .intersection(outline)
    )


def part(code, shape, t, holes, ref, angle=0):
    for p, d in holes:
        shape = bore(shape, p, d)
        ref = bore(ref, p, d)
    shape = shape.simplify(0.025, preserve_topology=True)
    assert shape.geom_type == "Polygon" and shape.is_valid, code
    assert len(shape.interiors) >= len(holes), code
    flat = rotate(shape, angle, origin=(0, 0))

    def extrude(poly):
        m = trimesh.creation.extrude_polygon(poly, t, engine="earcut")
        assert m.is_volume and m.body_count == 1 and m.is_winding_consistent, code
        assert abs(m.volume - poly.area * t) < 0.01, code
        return m

    if len(sys.argv) > 3:
        control_dir = Path(sys.argv[3]).resolve() / "STL"
        assert control_dir != stls
        control_dir.mkdir(exist_ok=True, parents=True)
        control = extrude(rotate(ref, angle, origin=(0, 0)))
        control.apply_translation(-control.bounds[0])
        control.export(control_dir / (code + ".stl"))
    m = extrude(flat)
    m.apply_translation(-m.bounds[0])
    assert max(m.extents[:2]) < 241, (code, m.extents)
    file = stls / (code + ".stl")
    m.export(file)
    restored = trimesh.load_mesh(file)
    assert (
        restored.is_volume
        and restored.body_count == 1
        and abs(restored.volume / m.volume - 1) < 0.0001
    ), code
    parts[code] = (extrude(shape), t, ref.area * t, m.extents)
    print(code, m.extents.round(1), round(m.volume / 1000, 1), len(shape.interiors))


def pair(code, parent, xy, rot, offset):
    mesh, thickness, _, _ = parts[code]
    a = math.radians(rot)
    for side in (-1, 1):
        m = mesh.copy()
        m.apply_transform(
            [
                [math.cos(a), -math.sin(a), 0, xy[0]],
                [0, 0, -1, side * offset + thickness / 2],
                [math.sin(a), math.cos(a), 0, xy[1]],
                [0, 0, 0, 1],
            ]
        )
        instances.append((parent, code, m))
        counts[code] += 1


def spacer(parent, p, y0, y1, r=5, metal="satin"):
    hardware.append((parent, p, y0, y1, r, metal))


def fastener(parent, p, y, r=5.0):
    for s in (-1, 1):
        spacer(parent, p, s * y, s * (y + 1), r + 1.6)
        spacer(parent, p, s * (y + 1), s * (y + 4), r, "graphite")
        spacer(parent, p, s * (y + 4), s * (y + 4.25), r * 0.48, "black")


# Inner and outer chords carry bending. The two diagonal webs meet at the outer tie.
def segment(name, span):
    a = span / 2
    outer = Polygon(arc(300, -a + 0.055, a - 0.055) + arc(180, a - 0.055, -a + 0.055))
    holes = [
        polar(r, s * ang)
        for s in (-1, 1)
        for r, ang in [(194, a - 3.5), (286, a - 3.5)]
    ]
    holes.append((286, 0))
    rails = [rib(arc(r, -a, a), w) for r, w in ((295, 10), (185, 10))]
    for s in (-1, 1):
        rails += [
            rib([polar(184, s * (a - 1.6)), polar(296, s * (a - 1.6))], 11),
            rib([polar(193, s * (a - 3.5)), (286, 0)], 7.8),
            rib([polar(194, s * (a - 3.5)), polar(286, s * (a - 3.5))], 8),
        ]
    p = web(outer, rails, [(h, 11) for h in holes], 6)
    part(name, p, 4.8, [(h, M5) for h in holes], outer)


segment("A43", 130 / 3)
segment("A45", 45)
corners = [polar(r, a) for r, a in [(194, -3.5), (286, -3.5), (286, 3.5), (194, 3.5)]]
outline = unary_union([disc(p, 10.5) for p in corners]).convex_hull
plate = web(
    outline,
    [rib([*corners, corners[0]], 8), rib([corners[0], corners[2]], 6)],
    [(p, 10.5) for p in corners],
    4,
)
part("E", plate, 5, [(p, M5) for p in corners], outline)

for parent, center, start, span, n in [
    ("D60", (0, 480), 90, 130 / 3, 3),
    ("J1", (0, 240), -90, 45, 2),
    ("J2", (-240, 0), 0, 45, 2),
]:
    for i in range(n):
        angle = start + span * (i + 0.5)
        for offset in (62.4, 117.6):
            pair("A43" if n == 3 else "A45", parent, center, angle, offset)
        if i:
            for offset in (67.3, 112.7):
                pair("E", parent, center, angle - span / 2, offset)
        for s in (-1, 1):
            joint = 0 < i + (s + 1) // 2 < n
            foot = parent == "D60" and i == n - 1 and s == 1
            for radius in (194, 286):
                p = np.add(center, polar(radius, angle + s * (span / 2 - 3.5)))
                for side in (-1, 1):
                    inside = 69.8 if joint else (72.8 if foot else 64.8)
                    spacer(parent, p, side * inside, side * (110.2 if joint else 115.2))
                fastener(parent, p, 120)
        p = np.add(center, polar(286, angle))
        for side in (-1, 1):
            spacer(parent, p, side * 64.8, side * 115.2)
        fastener(parent, p, 120)
        if (
            (parent == "D60" and i > 0)
            or (parent == "J1" and i == 0)
            or (parent == "J2" and i == 0)
        ):
            spacer(parent, p, -60, 60, 6)

# Feet overlap the last two bosses on the inside of the box section.
foot = [
    (-229, 180),
    (-149, 180),
    *[(x, 480 + z) for x, z in (polar(194, 216.5), polar(286, 216.5))],
]
base = box(-244, 166, -134, 194)
outline = unary_union([base, *[disc(p, 13) for p in foot]]).convex_hull
legs = [rib([*foot, foot[0]], 15), rib([foot[0], foot[2]], 11), base]
part(
    "P",
    web(outline, legs, [(p, 13) for p in foot], 8),
    8,
    [(p, M5) for p in foot],
    outline,
)
pair("P", "D60", (0, 0), 0, 68.8)
for p in foot[:2]:
    spacer("D60", p, -64.8, 64.8, 6)
    fastener("D60", p, 72.8)


# Unbroken long plates fit diagonally. All fasteners are parallel to the print Z axis.
def link(code, parent, x0, x1, h0, h1, t, offset, bays):
    def height(f):
        return h0 + (h1 - h0) * f

    def point(f, s):
        return (x0 + (x1 - x0) * f, s * height(f))

    points = [point(0, -1), point(1, -1), point(1, 1), point(0, 1)]
    boundary = Polygon(points).buffer(9, quad_segs=12)
    chords = [rib([point(0, s), point(1, s)], 11) for s in (-1, 1)]
    zig = [point(i / bays, (-1) ** i) for i in range(bays + 1)]
    inner = web(
        boundary,
        [*chords, rib(zig, 7.6), rib(points[1:3], 13), rib([points[0], points[3]], 13)],
        [(p, 10) for p in points],
        5,
    )
    part(
        code, inner, t, [(p, M5) for p in points], boundary, 45 if x1 - x0 > 215 else 0
    )
    pair(code, parent, (0, 0), 0, offset)
    for p in points:
        spacer(parent, p, -offset + t / 2, offset - t / 2)
        fastener(parent, p, offset + t / 2)


link("B", "J3", 72, 318, 22, 17, 6.4, 26, 6)
link("C", "J4", 62, 287, 19, 15, 6, 23, 6)
# Tool carrier, thumb pivot and two contact-pad fixing holes.
palm = [(53, -22), (130, -22), (130, 25), (59, 59), (53, 18)]
outline = unary_union([disc(p, 10) for p in palm]).convex_hull
shape = web(
    outline,
    [rib([*palm, palm[0]], 12), rib([palm[1], palm[4], palm[2]], 9)],
    [(p, 10) for p in palm],
    4,
)
part("M", shape, 6, [(p, M5) for p in palm], outline)
pair("M", "J5", (0, 0), 0, 30)
for p in palm:
    if p != palm[3]:
        spacer("J5", p, -27, 27)
    fastener("J5", p, 33)
tip = [(0, 0), (68, 0)]
outline = unary_union([disc(tip[0], 12), disc(tip[1], 9)]).convex_hull
shape = outline.difference(rib([(17, 0), (54, 0)], 9))
part("D", shape, 5, [(tip[0], M5), (tip[1], M4)], outline)
pair("D", "J6", (0, 0), 0, 23)
spacer("J6", tip[1], -20.5, 20.5, 4)
fastener("J6", tip[1], 25.5, 4)

# Fit gauge for the nominal drill and two compensation steps.
gauge = box(0, 0, 60, 24).buffer(3)
holes = [((x, 12), d) for x, d in zip([6, 22, 38, 54], [4.5, 5.3, 5.5, 5.7])]
part("T", gauge, 4.8, holes, gauge)

with (out / "Pieces.csv").open("w", encoding="utf-8-sig") as file:
    writer = csv.writer(file, delimiter=";")
    writer.writerow(
        [
            "Code",
            "Quantité",
            "X mm",
            "Y mm",
            "Épaisseur mm",
            "cm³ par pièce",
            "cm³ de référence par pièce",
            "Gain géométrique %",
        ]
    )
    for k, (m, t, ref, dims) in parts.items():
        writer.writerow(
            [
                k,
                counts[k],
                *dims.round(2),
                round(m.volume / 1000, 3),
                round(ref / 1000, 3),
                round(100 * (1 - m.volume / ref), 1),
            ]
        )
vol = sum(parts[k][0].volume * n for k, n in counts.items())
before = sum(parts[k][2] * n for k, n in counts.items())
print("Total", counts, vol / 1000, before / 1000, 1 - vol / before)

# Reuse only the rolling base, actuators, pivots, lights and pose keyframes.
if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a fresh bpy process")
bpy.ops.wm.open_mainfile(filepath=str(source))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.frame_set(1)
for obj in list(scene.objects):
    if (
        obj.type != "MESH"
        or not obj.parent
        or obj.parent.name not in {"D60", "J1", "J2", "J3", "J4", "J5", "J6"}
    ):
        continue
    base = obj.name.split(".")[0]
    if base in {"Socket heads", "Hex recesses"}:
        remove = obj.name[-3:] in {
            "006",
            "007",
            "010",
            "013",
            "015",
            "017",
            "019",
            "020",
        }
    else:
        remove = base.startswith(
            (
                "Bushes",
                "Cheek ties",
                "Fork |",
                "Outer ties",
                "Rail |",
                "Ribs",
                "Shear braces",
                "Warren braces",
                "Cross ties",
                "Diagonals",
                "End block",
                "Ferrules",
                "PLA |",
                "Thumb | bracket",
                "Thumb | links",
                "Thumb | return",
                "Palm |",
                "Thumb | contact",
                "Elbow | tenon",
                "Wrist | tenon",
            )
        )
    if remove:
        bpy.data.objects.remove(obj, do_unlink=True)


def finish(name, hexcolor, metal, rough):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    rgb = [((v / 255 + 0.055) / 1.055) ** 2.4 for v in bytes.fromhex(hexcolor)] + [1]
    mat.diffuse_color = rgb
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for key, value in [("Base Color", rgb), ("Metallic", metal), ("Roughness", rough)]:
        shader.inputs[key].default_value = value
    return mat


shell = finish("PETG HF | mineral", "DBD6C6", 0.018, 0.45)
rust = finish("PETG HF | terracotta", "C86339", 0.03, 0.44)
slate = finish("PETG HF | blue slate", "3D535D", 0.07, 0.42)
materials = {
    "satin": finish("6061 | spacers", "BEC9D0", 0.83, 0.29),
    "black": finish("Hex socket", "13171B", 0.2, 0.46),
    "graphite": finish("Black oxide", "36434D", 0.55, 0.29),
}
printed = bpy.data.collections.new("12   FDM • 54")
metal = bpy.data.collections.new("13   Hardware • indicative")
scene.collection.children.link(printed)
scene.collection.children.link(metal)


def add(parent, name, m, mat, collection, bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata((m.vertices * 0.001).tolist(), [], m.faces.tolist())
    data.materials.append(mat)
    data.update()
    child = bpy.data.objects.new(name, data)
    collection.objects.link(child)
    child.parent = bpy.data.objects[parent]
    if bevel:
        edge = child.modifiers.new("Visual edge finish", "BEVEL")
        edge.width = bevel / 1000
        edge.segments = 3
        edge.limit_method = "ANGLE"
        edge.angle_limit = 0.6
        edge.harden_normals = True
    return child


for parent, code, m in instances:
    mat = rust if code in ("E", "D") else slate if code in ("P", "M") else shell
    add(parent, "FDM_" + code, m, mat, printed, 0.36)

for parent in ("D60", "J1", "J2", "J3", "J4", "J5", "J6"):
    for color, mat in materials.items():
        small = []
        for joint, (x, z), lo, hi, r, label in hardware:
            if joint == parent and color == label:
                small.append(
                    trimesh.creation.cylinder(
                        radius=r,
                        segment=[[x, lo, z], [x, hi, z]],
                        sections=6 if color == "black" else 24,
                    )
                )
        if small:
            add(
                parent,
                "Tie_" + color,
                trimesh.util.concatenate(small),
                mat,
                metal,
                0.15,
            )


# Placeholders occupy the adapter envelope only. Production hole patterns need motor CAD.
def block(parent, pos, size, name="Interface", mat=None):
    part = trimesh.creation.box(extents=size)
    part.apply_translation(pos)
    add(parent, name, part, mat or materials["graphite"], metal, 1.3)


for parent, x, w, y, h in [
    ("J3", 63, 29, 45.6, 58),
    ("J3", 326, 27, 45.6, 49),
    ("J4", 55, 27, 40, 52),
    ("J4", 294, 30, 40, 44),
    ("J5", 45, 30, 54, 56),
]:
    block(parent, (x, 0, 0), (w, y, h))
block("J5", (104, 0, 35), (65, 53, 7), "Palm insert", materials["black"])
block("J6", (42, 0, -6), (59, 40, 8), "Thumb insert", materials["black"])
for side in [-1, 1]:
    block("D60", (-189, side * 54, 179), (110, 21, 26), "Base angle")
scene.camera = bpy.data.objects["01  Work"]
scene.camera.data.ortho_scale = 1.60
scene.render.resolution_percentage = 100
bpy.context.view_layer.update()
assert len(printed.objects) == 54
bpy.data.texts["Mode d’emploi"].write("""
FDM — prototype. Les 54 pièces de la collection 12 correspondent aux STL.
Interfaces métalliques indicatives. Positions et collisions à revalider avec les moteurs réels.
""")
bpy.ops.wm.save_as_mainfile(filepath=str(out / "D60-FDM.blend"), compress=True)
bpy.ops.export_scene.gltf(
    filepath=str(out / "D60-FDM.glb"),
    export_format="GLB",
    export_apply=False,
    export_animations=False,
    use_visible=True,
)
size = int(os.getenv("SIZE", "1600"))
scene.cycles.samples = int(os.getenv("SAMPLES", "28"))
prefs = bpy.context.preferences.addons["cycles"].preferences
if sys.platform == "darwin" and prefs.get_devices_for_type("METAL"):
    prefs.compute_device_type = "METAL"
    for dev in prefs.get_devices_for_type("METAL"):
        dev.use = dev.type == "METAL"
    scene.cycles.device = "GPU"

for cam, suffix, ratio in [
    ("01  Work", "Ossature", 0.8),
    ("04  Detail", "Bras", 1.25),
    ("03  Elevation", "Face", 0.8),
]:
    if size:
        scene.camera = bpy.data.objects[cam]
        scene.render.resolution_x = int(size * ratio)
        scene.render.resolution_y = size
        scene.render.filepath = str(out / (suffix + ".png"))
        bpy.ops.render.render(write_still=True)
