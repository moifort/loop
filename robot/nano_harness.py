"""Joint hardware, power units and cables of Nano, for the 3D plan.

J1 and J2 share one kit, drawn about the joint: e1 along Y, e2 towards the outside of the arc, a along the
axis into the section that holds the motor, from the middle of the 8 mm gap. Angles run from e1 to e2.
Every cable is an axis: plan-3d.js draws the tubes, since those of the joints change with the pose.
Run by gen_plan_3d.py.
"""

import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from shapely import Point, Polygon, box

from nano_arm import HINGE, PALM_LENS, carve, join

sys.path.insert(0, str(Path(__file__).parent / "socle"))
from frame import box as block
from frame import hole

# e1, e2 and a in the axes of the drawing, then the middle of the joint.
J1 = ([[0, 1, 0], [0, 0, 1], [1, 0, 0]], [0, 0, 723])
J2 = ([[0, -1, 0], [-1, 0, 0], [0, 0, -1]], [-261, 0, 984])
# Power, USB of V01, USB of V02, then servo bus with the signals of the locks and index sensors.
CABLES = {"P": 3.0, "U1": 2.0, "U2": 1.7, "B": 1.8}
# A rolling loop round the reducer: one leg fixed in the section, one turning with the hub.
LOOP = {"r": 38.2, "phi": [240, 231, 222, 213], "fixed": [44, 38.7, 34.9, 31.0], "moving": [8, 13.2, 17, 20.9], "span": 94}
SEAMS = {"S1": (462, [91 + 41.25 * i for i in (1, 2, 3)]), "S2": (984, [-45]), "S3": (984, [34, 67])}


def prism(shape, a0, a1):
    """Extrude an (e1, e2) outline along a."""
    mesh = trimesh.creation.extrude_polygon(shape, a1 - a0, engine="earcut")
    mesh.apply_translation([0, 0, a0])
    return mesh


def sector(r0, r1, start, end):
    t = np.radians(np.linspace(start, end, 48))
    return Polygon([*zip(r1 * np.cos(t), r1 * np.sin(t)), *zip(r0 * np.cos(t[::-1]), r0 * np.sin(t[::-1]))])


def disc(r, x=0.0, y=0.0):
    return Point(x, y).buffer(r, 32)


def at_joint(mesh, joint):
    rows, at = joint
    out = mesh.copy()
    assert np.linalg.det(rows) > 0
    out.vertices = out.vertices @ np.array(rows, float) + at
    return out


# ---------------------------------------------------------------- joints of the S
CASE = box(-50.6, -16.5, 17.4, 16.5)


def joint_frame():
    """Two plates holding the drive unit in the section, clear of the cables."""
    bay = box(-45, -37, 45, 37).buffer(-20).buffer(20, 16)
    shift = lambda drop: trimesh.transformations.translation_matrix([0, -drop, 0])
    front = bay.difference(CASE).difference(sector(34.6, 80, 205, 460))
    rear = bay.buffer(-1).difference(CASE).difference(sector(19, 80, 203, 254))
    plates = []
    for shape, a, drop in ((front, 32.7, 1.5), (rear, 62, 7.5)):
        for piece in getattr(shape, "geoms", [shape]):
            plates.append(prism(piece, a, a + 4))
    plates[-1].apply_transform(shift(5))
    # Arm of the lock, under the motor.
    plates.append(trimesh.creation.box(bounds=[[-9, -22.5, 62], [9, -20, 108]]))
    plates.append(prism(box(-9, -22.5, 9, -4.5).difference(disc(2.3, 0, -11)), 87, 89))
    return trimesh.util.concatenate(plates)


def joint_lock():
    """Pin pushed by a spring into a drilled disc on the rear shaft: it holds the joint with the power off."""
    wheel = disc(14.5)
    for i in range(12):
        a = math.radians(30 * i - 90)
        wheel = wheel.difference(disc(2.3, 11 * math.cos(a), 11 * math.sin(a)))
    return trimesh.util.concatenate(
        [
            prism(wheel, 82, 86),
            prism(disc(3), 78, 87),
            prism(disc(2, 0, -11), 86.4, 92),
            prism(disc(7.5, 0, -11), 89, 108),
            prism(disc(5, 0, -11), 108, 110),
        ]
    )


def joint_stop():
    """End stop with a floating ring, for more than one turn between the two lugs."""
    ring = disc(34.3).difference(disc(31.4))
    return trimesh.util.concatenate(
        [
            prism(ring, 3.9, 6.1),
            prism(sector(31.4, 34.3, 118, 134), 1, 9),
            prism(sector(30.5, 34.3, 262, 278), 6.5, 9.8),
        ]
    ), prism(sector(30.5, 34.3, 82, 98), 0.6, 3.5)


def joint_index():
    """Hall sensor on the fixed face, facing a magnet on the turning one, outside the cables."""
    board = trimesh.creation.box(bounds=[[43.6, -7, 4], [50.4, 7, 6]])
    chip = trimesh.creation.box(bounds=[[45, -2, 2.6], [49, 2, 4]])
    return trimesh.util.concatenate([board, chip]), prism(disc(2.5, 47, 0), -6.5, -3)


def bay_tool(center, start, end, skin=4.5):
    """Inside of a section, a skin away from its outer faces, swept along the arc."""
    shape = box(-56 + skin, -48 + skin, 56 - skin, 48 - skin).buffer(-26).buffer(26, 12)
    loop = np.array(shape.exterior.coords)[:-1]
    n, turns = len(loop), np.radians(np.linspace(start, end, 40))
    points = np.concatenate(
        [np.column_stack((-(261 + loop[:, 1]) * math.cos(t), loop[:, 0], center + (261 + loop[:, 1]) * math.sin(t))) for t in turns]
    )
    faces = []
    for i in range(len(turns) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces += [[a, b, b + n], [a, b + n, a + n]]
    last = (len(turns) - 1) * n
    for j in range(1, n - 1):
        faces += [[0, j + 1, j], [last, last + j, last + j + 1]]
    mesh = trimesh.Trimesh(points, faces)
    mesh.fix_normals()
    return mesh


def pockets():
    """Volumes removed from S1, S2 and S3 for the drive units and the cables."""
    unit = join(
        prism(disc(42), 0, 49),
        prism(CASE, 30, 83),
        prism(box(-17, -24, 17, 17), 80, 112),
    )
    keep = lambda mesh, tool: trimesh.boolean.intersection([mesh, tool], engine="manifold")
    slot = prism(sector(33.5, 42.5, 204, 250), -26, 0)
    recess = trimesh.creation.box(bounds=[[43, -7.6, 0], [51, 7.6, 6.6]])
    end = lambda joint: keep(at_joint(unit, joint), bay_tool(462 if joint is J1 else 984, *((88, 122) if joint is J1 else (-34, 2))))
    # The mirrored basis of J2 would put the cables on the other side.
    mirror = lambda mesh: trimesh.Trimesh(mesh.vertices * [1, -1, 1], mesh.faces[:, ::-1])
    s1 = [end(J1), at_joint(recess, J1)]
    # Way down to the base, through the foot.
    s1.append(trimesh.creation.cylinder(radius=11, segment=[[146, 0, 150], [146, 0, 236]], sections=48))
    s2 = [mirror(end(J2)), mirror(at_joint(recess, J2)), at_joint(slot, J1)]
    # End wall of the bridge of S3, where the cables reach the fork.
    a = math.radians(64)
    gate = trimesh.creation.box(extents=[24, 30, 40])
    gate.apply_transform(trimesh.transformations.rotation_matrix(a, [0, 1, 0]))
    gate.apply_translation([-273 * math.cos(a), -22, 984 + 273 * math.sin(a)])
    s3 = [mirror(at_joint(slot, J2)), gate]
    return s1, s2, s3


def split(mesh, name):
    """Cut a section where it is printed in several pieces."""
    center, seams = SEAMS[name]
    first = -95 if name == "S2" else -5 if name == "S3" else 85
    last = 5 if name == "S2" else 105 if name == "S3" else 262
    edges = [first, *seams, last]
    return [
        trimesh.boolean.intersection([mesh, bay_tool(center, a, b, -6)], engine="manifold")
        for a, b in zip(edges, edges[1:])
    ]


def seam_screws(name):
    """Four M4 × 24 screws with their inserts across each cut, in the thickness of the wall."""
    center, seams = SEAMS[name]
    out = []
    for s in seams:
        t = math.radians(s)
        along = np.array([math.sin(t), 0, math.cos(t)])
        for r, y in ((261 + 42.5, 0), (261 - 42.5, 0), (261, -50.5), (261, 50.5)):
            if s == 67 and y == 0:  # The fork has no wall there.
                continue
            c = np.array([-r * math.cos(t), y, center + r * math.sin(t)])
            for a, b, w in ((-12, 9, 2), (-12, -8, 3.6), (2, 10, 2.9)):
                out.append(trimesh.creation.cylinder(radius=w, segment=[c + a * along, c + b * along], sections=20))
    return trimesh.util.concatenate(out)


# ---------------------------------------------------------------- arm
def across(shape, y0, y1, x=0.0, z=0.0):
    """Extrude an XZ outline along Y, about (x, z)."""
    mesh = trimesh.creation.extrude_polygon(shape, y1 - y0, engine="earcut")
    v = mesh.vertices
    out = trimesh.Trimesh(np.column_stack((x + v[:, 0], y0 + v[:, 2], z + v[:, 1])), mesh.faces)
    out.fix_normals()
    return out


def shoulder_kit():
    """J3: bearings in the cheeks, lock and stops. In S3 about (0, 1245), then on the arm."""
    fixed, z = [], 1245
    for s in (-1, 1):
        for r0, r1 in ((8, 9.4), (10.8, 12.4)):
            fixed.append(across(disc(r1).difference(disc(r0)), *sorted((s * 42, s * 47)), 0, z))
        for a in range(0, 360, 36):
            c = 10.1 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
            fixed.append(across(disc(1.2, *c), *sorted((s * 43.2, s * 45.8)), 0, z))
    lock = np.array([-19.5, 0])
    fixed.append(across(disc(6.4, *lock), 41, 54, 0, z))
    fixed.append(across(disc(1.9, *lock), 36.2, 41, 0, z))
    # Travel of the arm: 248 to 440° in the front view, 9° for the lugs on each side.
    for t in (236, 452):
        t = math.radians(t)
        fixed.append(across(disc(3, 29 * math.cos(t), 29 * math.sin(t)), 37.2, 44, 0, z))
    wheel = disc(23.5).difference(disc(8.2))
    for i in range(24):
        a = math.radians(15 * i)
        wheel = wheel.difference(disc(2.1, 19.5 * math.cos(a), 19.5 * math.sin(a)))
    moving = [across(wheel, 33.6, 35.8), across(disc(3, 29, 0), 33.5, 39.8)]
    return trimesh.util.concatenate(fixed), trimesh.util.concatenate(moving)


def elbow_kit():
    """J4: notched rim on the end of the arm, sprung pin in the forearm."""
    rim = sector(16.6, 20, -128, 30)
    for a in range(-120, 30, 15):
        t = math.radians(a)
        rim = rim.difference(disc(2.2, 20 * math.cos(t), 20 * math.sin(t)))
    lug = sector(18, 24.5, 16, 24)
    fixed = across(rim.union(lug), -5, 5, 380, 0)

    def rod(r, x0, x1):
        return trimesh.creation.cylinder(radius=r, segment=[[x0, 0, 0], [x1, 0, 0]], sections=36)

    guide = trimesh.creation.box(bounds=[[34, -6, -4.5], [47, 6, 4.5]])
    return fixed, trimesh.util.concatenate([rod(1.9, 24.8, 50), carve(guide, rod(2.2, 30, 50)), rod(6.5, 50, 72), rod(4, 72, 74)])


# ---------------------------------------------------------------- power, in the base
def round_box(x, y, z, a, b, h, r=2.5):
    return block(x, y, z, a, b, h).edges("|Z").fillet(r)


def terminals(x, y, z, n, pitch, along_x=True):
    return [
        o
        for i in range(n)
        for d in [(i - (n - 1) / 2) * pitch]
        for o in (hole(x + d if along_x else x, y if along_x else y + d, z, 2.1, 0.8),)
    ]


def power():
    """Shelf between the front wheels, regulators and fuses over the two rails, emergency stop on top."""
    objs = []
    # Shelf on one hollow column, as the LiDAR's.
    column = block(250, 0, 32, 40, 14, 36).cut(block(250, 0, 36, 28, 20, 24))
    shelf = round_box(248, 0, 68, 88, 76, 3, 5)
    objs += [column, shelf]
    # Contactor cut by the emergency stop, and main fuse.
    objs += [round_box(224, -19, 71, 36, 30, 34), block(224, -19, 105, 20, 30, 3), *terminals(224, -28, 105, 2, 24)]
    objs += [round_box(224, 19, 71, 36, 24, 20), round_box(224, 19, 91, 28, 10, 7, 1.5)]
    # End panel: charging socket and switch.
    panel = block(297, 0, 68, 3, 70, 48)
    objs.append(panel.cut(cq.Workplane("YZ", origin=(290, -16, 94)).circle(8).extrude(12)))
    objs.append(cq.Workplane("YZ", origin=(284, -16, 94)).circle(10).circle(6.5).extrude(19))
    objs.append(cq.Workplane("YZ", origin=(284, -16, 94)).circle(3).extrude(16))
    objs += [block(293, 16, 84, 18, 13, 20), block(303, 16, 88, 3, 9, 12)]
    # Emergency stop, through the cover at Z169, in the sector the saddle already hides from the LiDAR.
    objs += [block(258, 0, 71, 26, 26, 3), hole(258, 0, 74, 5, 56), hole(258, 0, 130, 15, 36), hole(258, 0, 166, 18, 3.5)]
    objs += [hole(258, 0, 169.5, 9, 6), hole(258, 0, 175.5, 20, 9).edges(">Z").fillet(5)]
    # 12 V regulator on +Y, fuses on -Y, 5 V converter behind the fuses. Plates bored for the rail nuts.
    for s, x0, x1 in ((1, -56, 62), (-1, -166, 62)):
        plate = block((x0 + x1) / 2, s * 95, 69, x1 - x0, 36, 2.5)
        for x in (-60, 54):
            plate = plate.cut(hole(x, s * 96, 68, 7.5, 5))
        objs += [plate, *(hole(x, s * 96, 62, 4, 7) for x in ((-40, 34) if s > 0 else (-140, -40, 34)))]
    case = round_box(-3, 95, 71.5, 98, 36, 30)
    for i in range(9):
        case = case.cut(block(-35 + 8 * i, 95, 98.5, 3.4, 30, 5))
    objs.append(case)
    objs += [round_box(-3, -95, 71.5, 98, 34, 18), *(block(-39 + 12 * i, -95, 89.5, 5, 18, 8) for i in range(7))]
    objs += [round_box(-118, -95, 71.5, 56, 32, 16), *(block(-134 + 8 * i, -95, 87.5, 3, 26, 2) for i in range(5))]
    return objs


def inertial():
    """V07 on the bridge of the base, beside the saddle."""
    objs = [block(150, 39, 121, 26, 20, 1.6).edges("|Z").fillet(2), block(150, 39, 122.6, 5, 5, 1.2), block(150, 46, 122.6, 14, 3, 3)]
    return objs + [hole(150 + i * 10, 39 + j * 7, 118, 2, 3) for i in (-1, 1) for j in (-1, 1)]


# ---------------------------------------------------------------- cables
def on_arc(center, spots):
    """Points at (sheet angle, radius, y) of an arc of the S."""
    return [
        [-r * math.cos(math.radians(b)), y, center + r * math.sin(math.radians(b))] for b, r, y in spots
    ]


def cables():
    """Axes of the cables: runs of points in a frame of plan-3d.js, and the loops it computes at the joints."""
    out = []

    def add(kind, radius, *path, base=False):
        out.append({"n": kind, "r": radius, "in": 0 if base else 1, "path": [
            s if isinstance(s[0], str) else [s[0], np.round(s[1], 1).tolist()] for s in path
        ]})

    phi = np.radians(LOOP["phi"])
    e1, e2 = LOOP["r"] * np.cos(phi), LOOP["r"] * np.sin(phi)
    lane = {"y1": (-15, -21, -26, -31), "r1": (241, 240, 243, 248)}
    foot = {0: (-3.6, 0), 1: (3.4, -3.4), 2: (4.2, 2.2), 3: (0, 5.4)}
    ways = {}
    for i, name in enumerate(CABLES):
        y1, r1 = lane["y1"][i], lane["r1"][i]
        fx, fy = foot[i]
        up = [[146 + fx, fy, z] for z in (112, 150, 190, 222)]
        s1 = up + on_arc(462, [(228, 252 + e2[i] / 9, fy - 3), (216, 249, y1 * 0.6), (200, r1, y1), (170, r1, y1), (140, r1, y1), (118, r1, y1)])
        s1 += [[LOOP["fixed"][i] + 22, e1[i], 723 + e2[i] - 4], [LOOP["fixed"][i] + 9, e1[i], 723 + e2[i] - 1]]
        s2 = [[-6, e1[i], 723 + e2[i]], [-24, e1[i], 723 + e2[i] + 2]]
        s2 += on_arc(984, [(-74, 281, y1), (-58, 268, y1), (-45, 258, y1), (-32, 246, y1), (-20, r1 - 2, y1)])
        s2 += [[-261 - e2[i] + 3, e1[i], 984 - LOOP["fixed"][i] - 20], [-261 - e2[i], e1[i], 984 - LOOP["fixed"][i] - 9]]
        s3 = [[-261 - e2[i], e1[i], 990], [-261 - e2[i] - 2, e1[i], 1008]] + on_arc(984, [(14, 252, y1), (26, 270, y1)])
        ways[name] = [[0, s1], ["loop", 0, i], [1, s2], ["loop", 1, i]], s3
    # V01 hangs in the inner wall at 45°: its cable comes from behind.
    head, s3 = ways["U1"]
    add("U1", CABLES["U1"], *head, [1, s3 + on_arc(984, [(36, 284, -12), (43.5, 284, -1), (45, 270, 0), (45, 255, 0)])])

    # The three others reach the shoulder, wind round it, then follow the arm to the hand.
    for i, name in ((0, "P"), (2, "U2"), (3, "B")):
        head, s3 = ways[name]
        j = {0: 0, 2: 1, 3: 2}[i]
        y, r = (-16, -23, -30)[j], CABLES[name]
        depth = (-37.4, -35.4, -39.0)[j]  # Between the arm and the cheek of S3.
        s3 = s3 + on_arc(984, [(40, 276, y), (54, 275, y), (66, 275, y - 1), (75, 279 + 2 * j, (y + depth) / 2)])
        s3 += [[-52, depth, 1270 + 3 * j], [-34, depth, 1275 - 2 * j]]
        slot = (6.5, -1.5, -7)[j]
        arm_run = [[56, depth, slot * 0.6], [72, -27, slot], [90, -14, slot], [180, -12, slot], [280, -14, slot], [304, -26, slot], [322, -34, slot], [345, -36.5, slot * 0.8], [366, -37, slot * 0.7]]
        fore = [[14, -37, slot * 0.7], [38, -36.5, slot * 0.8], [58, -31, slot], [78, -16, slot], [180, -10, slot], [262, -12, slot * 0.8], [286, -22, slot * 0.7], [306, -28.5, slot * 0.7], [326, -30, slot * 0.6]]
        hand = [[12, -30, slot * 0.6], [28, -29, slot * 0.6], [40, -28.5, slot * 0.6]]
        tail = {
            "P": [[74, -25, 9], [82, -20, 16], [84, -13, 18]],
            "U2": [[74, -24, -4], [77, -14, -9], [79, -3, -9.5]],
            "B": [[74, -25.5, 3], [80, -22, 11], [80, -14, 13]],
        }[name]
        thin = min(r, 2.2)
        add(name, r, *head, [1, s3], ["wrap", j], [2, arm_run[:3]])
        add(name, thin, [2, arm_run[1:]], [3, fore], [4, hand], ["roll", j], [5, tail])

    # Leads from the bus to each motor, lock and index sensor.
    lead = lambda frame, *points: add("B", 1.3, [frame, points])
    lead(0, on_arc(462, [(112, 248, -31)])[0], [74, -36, 690], [68, -34, 700], [62, -30, 708])
    lead(1, on_arc(984, [(-22, 246, -31)])[0], [-235, -36, 908], [-243, -34, 916], [-246, -30, 922])
    lead(0, on_arc(462, [(122, 248, -31)])[0], [122, -20, 688], [118, -6, 694], [110, 0, 710])
    lead(1, on_arc(984, [(-30, 246, -31)])[0], [-233, -20, 862], [-240, -6, 866], [-249, 0, 874])
    lead(0, [60, -30, 702], [48, 34, 696], [26, 46, 706], [8, 47, 722])
    lead(1, [-240, -30, 924], [-234, 34, 936], [-243, 40, 958], [-261, 47, 976])
    lead(1, [-52, -39, 1276], [-46, -24, 1268], [-38, -8, 1266], [-34, 0, 1260])
    lead(1, [-52, -39, 1276], [-58, 0, 1277], [-46, 38, 1270], [-24, 47, 1256])
    lead(2, [280, -14, -7], [306, -10, -12], [328, -4, -10], [334, 0, -6])
    lead(3, [120, -13, -7], [96, -8, -8], [82, -2, -5], [73, 0, 0])
    lead(3, [262, -12, -5], [288, -8, -7], [302, -4, -5], [309, 0, -3])
    lead(4, [28, -29, -4], [27, -20, -8], [30, -12, -9], [34, -6, -9])
    base_cables(lambda *a, **k: add(*a, base=True, **k), foot)
    return out


def base_cables(add, foot):
    line = lambda name, r, *points: add(name, r, [0, points])
    # Battery, contactor, regulator, fuses.
    line("P", 3, [109, 14, 96], [130, 14, 98], [180, 14, 99], [202, 6, 104], [214, -10, 112], [216, -26, 108])
    line("P", 3, [232, -26, 107], [240, -10, 112], [238, 8, 108], [230, 18, 99])
    line("P", 3, [207, 22, 82], [194, 28, 85], [184, 46, 92], [168, 66, 97], [130, 76, 97], [90, 88, 93], [58, 96, 90], [44, 96, 88])
    line("P", 3, [44, 88, 78], [74, 84, 80], [106, 78, 88], [116.5, 58, 92], [116.5, 0, 92], [116.5, -58, 92], [106, -78, 88], [74, -84, 84], [44, -92, 80])
    line("P", 3, [44, -84, 84], [78, -80, 94], [106, -76, 100], [122, -50, 101], [138, -14, 101], [146 + foot[0][0], foot[0][1], 112])
    line("P", 2.4, [268, -16, 94], [285, -16, 94])  # Socket.
    line("P", 2.4, [268, -16, 94], [252, -30, 92], [243, -24, 90])
    line("B", 1.3, [258, 0, 130], [246, 6, 122], [240, -10, 114], [232, -14, 108])  # Emergency stop.
    line("B", 1.3, [284, 16, 94], [270, 20, 90], [252, 22, 84], [242, 20, 82])
    # Traction, servo to servo.
    line("P", 2, [44, -100, 78], [110, -74, 100], [160, -62, 100], [197, -46, 84], [198, -28, 66], [210, -17, 58], [226, -16, 56], [238, -18, 50])
    line("P", 2, [238, -18, 44], [230, -12, 42], [226, 0, 42], [230, 12, 42], [238, 18, 44])
    line("P", 2, [-52, -86, 84], [-90, -76, 98], [-150, -70, 98], [-184, -60, 88], [-206, -34, 70], [-224, -18, 60], [-238, -18, 50])
    line("P", 2, [-238, -18, 44], [-224, -10, 42], [-220, 0, 42], [-224, 10, 42], [-238, 18, 44])
    line("P", 2, [-52, -98, 78], [-72, -98, 78], [-89, -96, 78])  # 5 V.
    line("P", 2, [-147, -92, 78], [-158, -78, 76], [-160, -60, 68], [-160, -47, 60])
    # USB from the calculator, along the pack, to the buses and up the S.
    for j, (name, r, start, end) in enumerate(
        (
            ("U1", 2, (-185, -20, 60), [[118, -58, 105], [128, -30, 104], [140, -12, 104], [146 + foot[1][0], foot[1][1], 112]]),
            ("U2", 1.7, (-185, -12, 60), [[117, -60, 107], [130, -26, 101], [142, -8, 100], [146 + foot[2][0], foot[2][1], 112]]),
            ("U3", 1.7, (-185, 12, 60), [[115, -60, 100], [116, -44, 80], [117, -36, 68], [122.5, -36, 60]]),
            ("U4", 1.7, (-185, 20, 60), [[114.5, -58, 100], [115, -24, 90], [116.5, 12, 76], [122.5, 26, 60]]),
        )
    ):
        x, y, z = start
        line(name, r, [x, y, z], [-197 - 2 * j, y, z + 6], [-194 - 2 * j, y - 16, 84 + 4 * j], [-160, -58, 101 + 4 * j], [-116, -73, 105 + 4.4 * j], [0, -73.5, 105 + 4.4 * j], [84, -74, 105 + 4.4 * j], [104, -75, 105 + 3 * j], *end)
    # Servo bus: up the S, then to the four wheels.
    line("B", 2, [186, -36, 64], [193, -30, 82], [176, -12, 100], [156, 2, 104], [146 + foot[3][0], foot[3][1], 112])
    line("B", 1.6, [186, 26, 64], [200, 24, 62], [218, 17, 60], [238, 18, 54])
    line("B", 1.6, [238, 17, 50], [222, 6, 48], [222, -6, 48], [238, -17, 52])
    line("B", 1.6, [186, 38, 64], [194, 46, 84], [170, 64, 92], [112, 73, 104], [0, 73, 106], [-110, 73, 100], [-180, 58, 84], [-212, 26, 64], [-238, 18, 54])
    line("B", 1.6, [-238, 17, 50], [-218, 8, 48], [-218, -8, 48], [-238, -17, 52])
    # LiDAR, inertial unit and proximity probes.
    line("V", 1.5, [-236, 8, 119], [-222, 14, 112], [-206, 20, 86], [-194, 26, 66], [-184, 27, 62])
    line("V", 1.3, [150, 46, 125], [132, 46, 126], [112, 48, 129], [100, 60, 129], [92, 74, 127], [80, 75, 119], [40, 74, 113], [0, 73, 112], [-100, 73, 107], [-146, 56, 86], [-150, 40, 63])
    for s in (-1, 1):
        run = [[300, 0, 70], [301, 3 * s, 80.5], [304, 12 * s, 80.5], [305, 60 * s, 80], [304, 108 * s, 77.5], [304, 116 * s, 70]]
        for i in (-1, 1):
            line("V", 1.2, *([i * x, y, z] for x, y, z in run))
        line("V", 1.2, [165, s * 128, 69], [165, s * 118, 72], [150, s * 112, 80], [145, s * 90, 96], [142, s * 78, 102], [128, s * 74, 103])
        line("V", 1.2, [-165, s * 128, 69], [-172, s * 119, 78], [-173, s * 100, 90], [-168, s * 78, 94], [-160, s * 60, 82], [-153, s * 44, 64])
    line("V", 1.5, [305, 10, 79], [303, 34, 80], [290, 46, 80], [262, 46, 82], [204, 46, 88], [172, 58, 98], [128, 66, 98], [104, 75, 106], [0, 73, 109], [-100, 73, 104], [-142, 54, 84], [-146, 40, 63])
    line("V", 1.5, [-305, 10, 79], [-292, 30, 88], [-250, 36, 100], [-212, 34, 88], [-192, 36, 68], [-172, 40, 62])
