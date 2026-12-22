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
from scipy.optimize import minimize
from shapely import Point, Polygon, box

from nano_arm import HINGE, PALM_LENS, carve, join

sys.path.insert(0, str(Path(__file__).parent / "socle"))
from frame import box as block
from frame import hole

# e1, e2 and a in the axes of the drawing, then the middle of the joint.
J1 = ([[0, 1, 0], [0, 0, 1], [1, 0, 0]], [0, 0, 723])
J2 = ([[0, -1, 0], [-1, 0, 0], [0, 0, -1]], [-261, 0, 984])
# What climbs the S: each strand with its radius, then its place at J1 and J2: radius round the reducer, angle where it
# enters, radius of its rolling U-turn. The power runs in four thin wires and the bus in two, two deep against the reducer.
WIRE = 1.15  # AWG 16 in thin silicone, Ø 2.3.
STRANDS = [
    ("U1", 2.0, 37.3, 237, 19.0),
    ("U2", 1.7, 38.2, 229, 14.95),
    ("P", WIRE, 36.7, 222, 11.75),  # The first pair stops at J3, the second goes on to the hand.
    ("P", WIRE, 39.6, 222, 11.75),
    ("P", WIRE, 36.7, 216, 9.1),
    ("P", WIRE, 39.6, 216, 9.1),
    ("B", WIRE, 36.7, 210, 6.45),
    ("B", WIRE, 39.6, 210, 6.45),
]
# A rolling loop round the reducer: one leg fixed in the section, one turning with the hub, both entered by a wide bend.
LOOP = {
    "r": [s[2] for s in STRANDS],
    "phi": [s[3] for s in STRANDS],
    "fixed": [26 + s[4] for s in STRANDS],
    "moving": [26 - s[4] for s in STRANDS],
    "span": 108,
    "bend": 11,
}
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
    front = bay.difference(CASE).difference(sector(34.6, 80, 205, 472))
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
    """J3: screws of the drive unit in the +Y cheek, bearing, lock and stops on the -Y side, inside the cable loop.

    In S3 about (0, 1245), then on the arm.
    """
    fixed, z = [], 1245
    for r0, r1 in ((8, 9.4), (10.8, 12.4)):
        fixed.append(across(disc(r1).difference(disc(r0)), -47, -42, 0, z))
    for a in range(0, 360, 36):
        c = 10.1 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        fixed.append(across(disc(1.2, *c), -45.8, -43.2, 0, z))
    # Six M4 screws through the cheek into the planet carrier, between its pins.
    for a in range(20, 380, 60):
        c = 13 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        fixed.append(across(disc(2, *c), 33.5, 51, 0, z))
        fixed.append(across(disc(3.5, *c), 51, 54.5, 0, z))
    lock = np.array([-19.5, 0])
    fixed.append(across(disc(6.4, *lock), -54, -41, 0, z))
    fixed.append(across(disc(1.9, *lock), -41, -36.2, 0, z))
    # Travel of the arm: 248 to 440° in the front view, 9° for the lugs on each side.
    for t in (236, 452):
        t = math.radians(t)
        fixed.append(across(disc(3, 29 * math.cos(t), 29 * math.sin(t)), -44, -37.2, 0, z))
    wheel = disc(23.5).difference(disc(8.2))
    for i in range(24):
        a = math.radians(15 * i)
        wheel = wheel.difference(disc(2.1, 19.5 * math.cos(a), 19.5 * math.sin(a)))
    moving = [across(wheel, -35.8, -33.6), across(disc(3, 29, 0), -39.8, -33.5)]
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


def slack():
    """Free cable at J3, between its clamps on S3 and on the arm: constant length, least bending, clear of the hub.

    Points about J3 in the front view, for every 8° of the arm from its folded to its raised position.
    """
    n, length, hub = 44, 200, 39
    h, start, heading = length / n, np.array([-64.0, 17.0]), math.radians(25)

    def points(q):
        return np.vstack([start, start + np.cumsum(h * np.column_stack([np.cos(q), np.sin(q)]), 0)])

    def settle(arm, q):
        last = math.radians(arm - 360)
        end = 56 * np.array([math.cos(last), math.sin(last)])

        def cost(q):
            turn = np.diff(np.r_[heading, q, last])
            p = points(q)
            r = np.maximum(np.hypot(*p.T), 1e-6)
            short = np.clip(hub - r, 0, None)
            pull = np.cumsum(((-0.6 * short / r)[:, None] * p)[::-1], 0)[::-1][1:]
            slope = 40 * (turn[:-1] - turn[1:]) / h + h * (np.cos(q) * pull[:, 1] - np.sin(q) * pull[:, 0])
            return 20 * turn @ turn / h + 0.3 * short @ short, slope

        meet = {
            "type": "eq",
            "fun": lambda q: points(q)[-1] - end,
            "jac": lambda q: h * np.vstack([-np.sin(q), np.cos(q)]),
        }
        found = minimize(cost, q, jac=True, constraints=meet, method="SLSQP", options={"maxiter": 500, "ftol": 1e-9})
        assert found.success, arm
        return found.x

    arms = list(range(248, 441, 8))
    middle = settle(320, np.linspace(heading, math.radians(-40), n))
    lines = {}
    for side in (arms[9:], arms[8::-1]):
        q = middle
        for arm in side:
            q = settle(arm, q)
            lines[arm] = np.round(points(q)[::2], 1).tolist()
    return {"from": arms[0], "step": 8, "lines": [lines[a] for a in arms]}


def cables():
    """Axes of the cables: runs of points in a frame of plan-3d.js, and the loops it computes at the joints."""
    out = []

    def add(kind, radius, *path, base=False):
        out.append({"n": kind, "r": radius, "in": 0 if base else 1, "path": [
            s if isinstance(s[0], str) else [s[0], np.round(s[1], 1).tolist()] for s in path
        ]})

    feet = []
    wide = LOOP["bend"]
    for i, (name, r, ring, angle, _) in enumerate(STRANDS):
        e1, e2 = ring * math.cos(math.radians(angle)), ring * math.sin(math.radians(angle))
        fixed, moving = LOOP["fixed"][i], LOOP["moving"][i]
        # Lane in the sections: depth, and radius about 240.
        y, d = -15 + (e1 + 18.5) * 1.1, 0.8 * (e2 + 33.4)
        fx, fy = d - 4, (y + 23) * 0.76
        feet.append((name, fx, fy))
        s1 = [[146 + fx, fy, z] for z in (112, 150, 190, 222)]
        s1 += on_arc(462, [(228, 250 + fx, fy + (y - fy) * 0.25), (216, 247 + fx, fy + (y - fy) * 0.65)])
        s1 += on_arc(462, [(b, 240 + d, y) for b in (200, 170, 140, 118)])
        s1 += [[fixed + wide + 14, e1, 723 + e2 - 1]]
        s2 = [[moving - wide - 6, e1, 723 + e2], [moving - wide - 20, e1, 723 + e2 + 2]]
        # Side by side in S2: the strands reach J2 in the reverse order of depth.
        row = (-13, -17, -20.3, -22.9, -25.5, -28.1, -30.7, -33.3)[i]
        s2 += on_arc(984, [(-72, 280 - d * 0.6, row), (-58, 266, row), (-45, 256, row), (-32, 246 + d * 0.4, row), (-20, 238 + d, (row + e1) / 2)])
        s2 += [[-261 - e2, e1, 984 - fixed - wide - 14]]
        head = [[0, s1], ["loop", 0, i], [1, s2], ["loop", 1, i]]
        s3 = [[-261 - e2, e1, 984 - moving + wide + 6], [-261 - e2, e1, 1003]]
        if name == "U1":
            # V01 hangs in the inner wall at 45°: its cable comes from behind.
            s3 += on_arc(984, [(12, 246, y), (24, 268, y + 1), (35, 284, -10), (43.5, 284, -1), (45, 270, 0), (45, 255, 0)])
            add(name, r, *head, [1, s3])
            continue
        lift = {"U2": 5, "B": 0, "P": -5}[name] + (-3 if i in (2, 3) else 0)
        s3 += on_arc(984, [(12, 246 + d, y + (name == "U2")), (24, 264 + d * 0.6 + lift * 0.4, y), (38, 273 + lift, y), (52, 274 + lift, y)])
        pair = (1.55, -1.55)[i % 2] if name != "U2" else 0
        # All cross the gap between the arm and the cheek of S3 in a free loop, then follow the arm to the hand.
        aside = 7.6 if i in (2, 3) else {"U2": 4.2, "B": 0, "P": -4.0}[name]
        depth = -37.5 + pair
        c, s = math.cos(math.radians(25)), math.sin(math.radians(25))
        s3 += on_arc(984, [(63, 274.5 + aside, (y * 2 + depth) / 3)])
        s3 += [[-64 - aside * s - 24 * c, y * 0.2 + depth * 0.8, 1262 + aside * c - 24 * s]]
        if i in (2, 3):
            # First pair of power wires: into the motor of J3, in the root of the arm.
            add(name, r, *head, [1, s3], ["slack", aside, depth], [2, [[67, depth + 2.5, -aside * 0.6], [76, -26 + pair, -5], [66, -10 + pair, -6], [50, -4 + pair, -6]]])
            continue
        slot = {"P": 6.5, "B": 0, "U2": -6.5}[name]
        arm = [[67, depth + 2.5, -aside * 0.6 + slot * 0.4], [81, -27 + pair, slot], [97, -15.5 + pair, slot]]
        arm += [[x, w + pair, slot * k] for x, w, k in ((180, -12, 1), (280, -14, 1), (304, -26, 1), (322, -33.5, 1), (345, -36, 0.8), (366, -36.5, 0.7))]
        fore = [[x, w + pair, slot * k] for x, w, k in ((14, -36.5, 0.7), (38, -36, 0.8), (58, -30.5, 1), (78, -16, 1), (180, -10, 1), (262, -12, 0.8), (286, -22, 0.7), (306, -28.5, 0.7), (326, -29.5, 0.6))]
        hand = [[x, w + pair, slot * 0.6] for x, w in ((12, -29.5), (28, -29), (40, -28.5))]
        tail = {
            "P": [[74, -25, 9], [82, -20, 16], [84, -13, 18]],
            "B": [[74, -25.5, 3], [80, -22, 11], [80, -14, 13]],
            "U2": [[74, -24, -4], [77, -14, -9], [79, -3, -9.5]],
        }[name]
        tail = [[x - pair, w + pair * (j == 0), z] for j, (x, w, z) in enumerate(tail)]
        add(name, r, *head, [1, s3], ["slack", aside, depth], [2, arm], [3, fore], [4, hand], ["roll", {"P": 164, "B": 177, "U2": 190}[name], 27.5 - pair], [5, tail])

    # Leads from the bus to each motor, lock and index sensor.
    lead = lambda frame, *points: add("B", 1.3, [frame, points])
    lead(0, on_arc(462, [(112, 248, -31)])[0], [75, -37, 689], [69, -37, 699], [62, -30, 708])
    lead(1, on_arc(984, [(-22, 246, -31)])[0], [-236, -39, 907], [-243, -37, 915], [-246, -30, 922])
    lead(0, on_arc(462, [(122, 248, -31)])[0], [122, -20, 688], [118, -6, 694], [110, 0, 710])
    lead(1, on_arc(984, [(-30, 246, -31)])[0], [-233, -20, 862], [-240, -6, 866], [-249, 0, 874])
    lead(0, [60, -30, 702], [48, 34, 696], [26, 46, 706], [8, 47, 722])
    lead(1, [-240, -30, 924], [-234, 34, 936], [-243, 40, 958], [-261, 47, 976])
    lead(2, [97, -15.5, 0], [82, -8, 4], [66, -3, 6], [50, -2, 5])
    lead(1, [-66, -34, 1262], [-56, -43, 1266], [-40, -48, 1262], [-26, -48, 1250])
    lead(2, [280, -13, 0], [306, -6, -8], [328, -4, -10], [334, 0, -6])
    lead(3, [120, -12, 0], [100, -4, -3], [82, -2, -5], [73, 0, 0])
    lead(3, [262, -11, 0], [284, -4, -4], [302, -4, -5], [309, 0, -3])
    lead(4, [28, -27, 0], [27, -18, -4], [30, -12, -9], [34, -6, -9])
    base_cables(lambda *a, **k: add(*a, base=True, **k), feet)
    return out


def base_cables(add, feet):
    line = lambda name, r, *points: add(name, r, [0, points])
    # Battery, contactor, regulator, fuses.
    line("P", 3, [109, 14, 96], [130, 14, 98], [180, 14, 99], [202, 6, 104], [214, -10, 112], [216, -26, 108])
    line("P", 3, [232, -26, 107], [241, -14, 112], [240, 7, 108], [230, 18, 99])
    line("P", 3, [207, 22, 82], [194, 28, 85], [184, 46, 92], [168, 66, 97], [130, 76, 97], [90, 88, 93], [58, 96, 90], [44, 96, 88])
    line("P", 3, [44, 88, 78], [74, 84, 80], [106, 78, 88], [116.5, 58, 92], [116.5, 0, 92], [116.5, -58, 92], [106, -78, 88], [74, -84, 84], [44, -92, 80])
    foot = {name: [146 + x, y, 112] for name, x, y in feet}
    for i, (_, x, y) in enumerate(f for f in feet if f[0] == "P"):
        a, b = (-1.5, 1.5)[i // 2], (-1.4, 1.4)[i % 2]
        run = [([44, -84, 84], 0.1, -1), ([78, -80, 94], 0.1, -1), ([106, -76, 99], 0.4, -0.9), ([122, -50, 98.5], 0.9, -0.5), ([138, -16, 99], 0.9, -0.4)]
        line("P", WIRE, *([p + a * u, q + a * v, z + b] for (p, q, z), u, v in run), [146 + x, y, 112])
    line("P", 2.4, [268, -16, 94], [285, -16, 94])  # Socket.
    line("P", 2.4, [268, -16, 94], [252, -30, 92], [243, -24, 90])
    line("B", 1.3, [258, 0, 130], [247, 2, 124], [235, -4, 118], [231, -13, 108])  # Emergency stop.
    line("B", 1.3, [284, 16, 94], [270, 20, 90], [252, 22, 84], [242, 20, 82])
    # Traction, servo to servo.
    line("P", 2, [44, -100, 78], [78, -90, 87], [108, -80, 93.5], [130, -71, 95], [160, -62, 98], [197, -46, 84], [198, -28, 66], [210, -17, 58], [226, -16, 56], [238, -18, 50])
    line("P", 2, [238, -18, 44], [230, -12, 42], [226, 0, 42], [230, 12, 42], [238, 18, 44])
    line("P", 2, [-52, -86, 84], [-90, -76, 98], [-150, -70, 98], [-184, -60, 88], [-206, -34, 70], [-224, -18, 60], [-238, -18, 50])
    line("P", 2, [-238, -18, 44], [-224, -10, 42], [-220, 0, 42], [-224, 10, 42], [-238, 18, 44])
    line("P", 2, [-52, -98, 78], [-72, -98, 78], [-89, -96, 78])  # 5 V.
    line("P", 2, [-147, -92, 78], [-158, -78, 76], [-160, -60, 68], [-160, -47, 60])
    # USB from the calculator, along the pack, to the buses and up the S.
    for j, (name, r, start, end) in enumerate(
        (
            ("U1", 2, (-185, -20, 60), [[120, -58, 105], [131, -30, 104.8], [138, -8, 105.5], foot["U1"]]),
            ("U2", 1.7, (-185, -12, 60), [[125, -61, 106.5], [136, -34, 105], [141.5, -12, 107], foot["U2"]]),
            ("U4", 1.7, (-185, 20, 60), [[112, -66, 108.8], [114, -46, 103.5], [115, -24, 100], [120.5, 0, 98], [123.5, 16, 86], [123.5, 25, 70], [122.5, 26, 60]]),
            ("U3", 1.7, (-185, 12, 60), [[112, -67, 112.2], [114, -46, 108], [119, -31, 103], [124, -28, 88], [123.5, -34, 72], [122.5, -36, 60]]),
        )
    ):
        x, y, z = start
        line(name, r, [x, y, z], [-197 - 2 * j, y, z + 6], [-194 - 2 * j, y - 16, 84 + 4 * j], [-160, -58, 101 + 4 * j], [-116, -73, 105 + 4.4 * j], [0, -73.5, 105 + 4.4 * j], [84, -74, 105 + 4.4 * j], [103, -75, 105 + 3.9 * j], *end)
    # Servo bus: up the S, then to the four wheels.
    for i, (_, x, y) in enumerate(f for f in feet if f[0] == "B"):
        b = (-1.3, 1.3)[i]
        line("B", WIRE, [186, -36 + b, 64], [193, -30 + b, 82], [176, -12 + b, 100], [158, -4 + b, 104], [146 + x, y, 112])
    line("B", 1.6, [186, 26, 64], [200, 24, 62], [218, 17, 60], [238, 18, 54])
    line("B", 1.6, [238, 17, 50], [222, 6, 48], [222, -6, 48], [238, -17, 52])
    line("B", 1.6, [186, 38, 64], [191, 44, 92], [170, 58, 102], [130, 69, 104.5], [112, 72, 105], [0, 73, 106], [-110, 73, 100], [-180, 58, 84], [-212, 26, 64], [-238, 18, 54])
    line("B", 1.6, [-238, 17, 50], [-218, 8, 48], [-218, -8, 48], [-238, -17, 52])
    # LiDAR, inertial unit and proximity probes.
    line("V", 1.5, [-236, 8, 119], [-222, 14, 112], [-206, 20, 86], [-194, 26, 66], [-184, 27, 62])
    line("V", 1.3, [150, 46, 125], [132, 46, 126], [112, 48, 129], [100, 60, 129], [92, 74, 127], [80, 75, 119], [40, 74, 113], [0, 73, 112.6], [-100, 73, 108], [-146, 56, 86], [-150, 40, 63])
    for s in (-1, 1):
        run = [[300, 0, 70], [301, 3 * s, 80.5], [304, 12 * s, 80.5], [305, 60 * s, 80], [304, 108 * s, 77.5], [304, 116 * s, 70]]
        for i in (-1, 1):
            line("V", 1.2, *([i * x, y, z] for x, y, z in run))
        line("V", 1.2, [165, s * 128, 69], [165, s * 118, 72], [150, s * 112, 80], [145, s * 90, 96], [142, s * 78, 102], [128, s * 74, 103])
        line("V", 1.2, [-165, s * 128, 69], [-172, s * 119, 78], [-173, s * 100, 90], [-168, s * 78, 94], [-160, s * 60, 82], [-153, s * 44, 64])
    line("V", 1.5, [305, 10, 79], [304.5, 20, 85], [303.5, 33, 85], [290, 46, 82], [262, 46, 82], [206, 44, 94], [186, 44, 101], [168, 49, 105.5], [128, 62, 106.5], [110, 72, 109.3], [0, 73, 109.4], [-100, 73, 104.8], [-142, 54, 84], [-146, 40, 63])
    line("V", 1.5, [-305, 10, 79], [-292, 30, 88], [-250, 36, 100], [-212, 34, 88], [-192, 36, 68], [-172, 40, 62])
