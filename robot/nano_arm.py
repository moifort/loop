"""Arm, wrist and gripper of Nano drawn around their motors, for the 3D plan.

Arm links: 380 and 340 mm between axes, 66 and 58 mm wide. Bare tips at 139 mm from J5, tactile insert at 143 mm. The forks and housings follow the ST-3200 (J3, J4) and the ST-3215 (J5 to J7).
Each part is in the frame of its own joint: X along the part, Y along the pitch axes, in mm.
"""

import math

import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator
from shapely import LineString, Point, Polygon, box, unary_union
from shapely.affinity import rotate

# J7 sits above V02, 9 mm further out than on the first gripper: the board and the motor no longer meet.
HINGE = np.array([93.5, 0.0, 15.5])
PALM_LENS = np.array([94.0, 5.0, -5.0])
J6_X = 36.0  # Middle of the J6 case, clear of the J5 motor when the wrist folds.


def loft_superellipse(stations, n_ring=56):
    """Build a watertight smooth lofted 3D mesh from stations = [(x, cy, cz, ry, rz, power), ...]."""
    angles = np.linspace(0, 2 * math.pi, n_ring, endpoint=False)
    ca, sa = np.cos(angles), np.sin(angles)
    rings = []
    for x, cy, cz, ry, rz, p in stations:
        exp = 2.0 / p
        y = cy + ry * np.sign(ca) * (np.abs(ca) ** exp)
        z = cz + rz * np.sign(sa) * (np.abs(sa) ** exp)
        rings.append(np.column_stack([np.full(n_ring, x), y, z]))
    verts = np.vstack(rings)
    c0 = np.array([[stations[0][0], stations[0][1], stations[0][2]]])
    c1 = np.array([[stations[-1][0], stations[-1][1], stations[-1][2]]])
    i_c0, i_c1 = len(verts), len(verts) + 1
    verts = np.vstack([verts, c0, c1])
    faces = []
    for s in range(len(stations) - 1):
        b0, b1 = s * n_ring, (s + 1) * n_ring
        for j in range(n_ring):
            jn = (j + 1) % n_ring
            faces.append([b0 + j, b1 + j, b1 + jn])
            faces.append([b0 + j, b1 + jn, b0 + jn])
    for j in range(n_ring):
        jn = (j + 1) % n_ring
        faces.append([i_c0, jn, j])
    last = (len(stations) - 1) * n_ring
    for j in range(n_ring):
        jn = (j + 1) % n_ring
        faces.append([i_c1, last + j, last + jn])
    return trimesh.Trimesh(verts, np.array(faces), process=False)


def join(*meshes):
    return trimesh.boolean.union(meshes, engine="manifold")


def carve(mesh, *tools):
    return trimesh.boolean.difference([mesh, *tools], engine="manifold")


def plate(shape, y0, y1):
    """Extrude an XZ outline along Y."""
    mesh = trimesh.creation.extrude_polygon(shape, y1 - y0, engine="earcut")
    v = mesh.vertices
    out = trimesh.Trimesh(np.column_stack((v[:, 0], y0 + v[:, 2], v[:, 1])), mesh.faces)
    out.fix_normals()
    return out


def loft(*stations):
    mesh = loft_superellipse(stations, 72)
    mesh.fix_normals()
    return mesh


def ease(*stations, step=2.0):
    """Add sections between the given ones, with a continuous slope."""
    rows = np.array(stations, float)
    x = np.unique(np.concatenate([
        np.linspace(a, b, max(1, math.ceil((b - a) / step)) + 1) for a, b in zip(rows[:-1, 0], rows[1:, 0])
    ]))
    return np.column_stack([x, PchipInterpolator(rows[:, 0], rows[:, 1:])(x)])


def sleek(*stations, step=2.0):
    return loft(*ease(*stations, step=step))


def pebble(shape, y0, y1, radius=1.4, steps=6):
    """Convex XZ outline extruded along Y, its outer edge rounded. Y1 is the outer side."""
    side, rings = math.copysign(1, y1 - y0), [(y0, 0.0)]
    for angle in np.linspace(0, math.pi / 2, steps):
        rings.append((y1 - side * radius * (1 - math.sin(angle)), radius * (1 - math.cos(angle))))
    points = []
    for y, inset in rings:
        ring = np.array(shape.buffer(-inset, 32).exterior.coords)
        points.append(np.column_stack((ring[:, 0], np.full(len(ring), y), ring[:, 1])))
    return trimesh.Trimesh(np.vstack(points)).convex_hull


def fork(length, radius, inner, outer, x=0.0, z=0.0):
    """Two cheeks round an axis, bored for the motor flanges."""
    arm = LineString([(x, z), (x + length, z)]).buffer(radius, 24)
    return [plate(arm, *sorted((s * inner, s * outer))) for s in (-1, 1)]


def upper_arm():
    """Collar round the J3 drive unit, its motor lying in the root, then the case of the J4 motor in the far end.

    The unit turns with the arm: its output is screwed to the +Y cheek of S3, the other side pivots in the -Y cheek.
    """
    shell = loft(
        (28, 0, 0, 27, 14, 3.4),
        (32, 0, 0, 31.5, 19, 3.4),
        (44, 0, 0, 33.5, 22.5, 3.4),
        (66, 0, 0, 33.5, 24, 3.2),
        (290, 0, 0, 33.5, 24, 3.2),
        (318, 0, 0, 32.5, 23, 3.6),
        (342, 0, 0, 26.2, 19, 6),
        (392, 0, 0, 26.2, 18, 8),
        (397.5, 0, 0, 25.8, 16.4, 8),
    )
    stage = Point(0, 0).buffer(37.4, 48)
    collar = pebble(stage, 16.5, 40.4, 2.2)
    neck = pebble(stage.union(box(70, -22, 88, 22)).convex_hull, 12, 33.5, 5)
    pivot = plate(LineString([(0, 0), (60, 0)]).buffer(19, 24), -33.5, -30)
    # Bore of the stage, seat of the motor and way out of its rear shaft.
    bore = plate(Point(0, 0).buffer(34.4, 48), 18.3, 41)
    case = trimesh.creation.box(bounds=[[-17, -29.8, -15.4], [49.6, 18.6, 15.4]])
    return carve(join(shell, collar, neck, pivot), bore, case, plate(Point(0, 0).buffer(4.4), -34, -29))


def forearm():
    """Fork on the J4 motor, then the J5 motor in the far end."""
    shell = loft(
        (45, 0, 0, 27, 12, 3.4),
        (49, 0, 0, 32, 17, 3.4),
        (60, 0, 0, 33, 20, 3.2),
        (92, 0, 0, 29, 21.5, 3),
        (200, 0, 0, 28, 20.5, 3),
        (276, 0, 0, 26, 18.5, 3.2),
        (302, 0, 0, 19.2, 15.4, 6),
        (338, 0, 0, 19.2, 14.8, 8),
        (343, 0, 0, 18.8, 13.6, 8),
    )
    return join(shell, *fork(66, 17, 26.5, 33))


def wrist():
    """Fork on the J5 motor, then the J6 motor across the wrist, its long side towards +Y."""
    shell = sleek(
        (20, 4, 0, 25, 14, 3.4),
        (22.5, 4.2, 0, 29.4, 17.6, 3.4),
        (29, 4.4, 0, 30.6, 19, 3.6),
        (45, 4.2, 0, 30.4, 19, 3.6),
        (50.5, 2, 0, 27.4, 18.8, 3),
        (55, 0.4, 0, 24.6, 18.5, 2.6),
        (59.2, 0, 0, 23.6, 18.3, 2.6),
        (60.2, 0, 0, 22.6, 17.4, 2.6),
    )
    cheeks = [
        pebble(LineString([(0, 0), (30, 0)]).buffer(14.5, 32), s * 19.5, s * 26, 2.4) for s in (-1, 1)
    ]
    return join(shell, *cheeks)


GRASP_X = 123.0
TIP_X = GRASP_X + 16
PAD_SLOPE = 0.08


def contact_sections(upper):
    """20 mm of working surface followed by an elliptical end, in the closed pose."""
    sign = 1 if upper else -1
    profile = [(dx, 9, 4, 0, 5) for dx in (-10, 0, 10)]
    for angle in np.linspace(0, math.pi / 2, 8)[1:]:
        c = math.cos(angle)
        profile.append((10 + 6 * math.sin(angle), 3 + 6 * c, 1.5 + 2.5 * c, 2 * (1 - c), 2.5 + 2.5 * c))
    return [
        (GRASP_X + dx, 0, sign * (3.4 + relief + radius - (PAD_SLOPE * dx if upper else 0)),
         half_width, radius, exponent)
        for dx, half_width, radius, relief, exponent in profile
    ]


TOUCH_X = TIP_X + 4
TOUCH_Z = -8.2
TOUCH_RADIUS = 4.0
TOUCH_SEAT = TIP_X - 4


# Sweep a single shoulder from the end of the gripping flat to the round pad.
# The two materials meet partway along the same curve, with no external lip.
TOUCH_NECK = 4.25
TOUCH_ROUND_X = TOUCH_X - 2.25


def touch_shoulder(x):
    start, _, cz, ry, rz, power = contact_sections(False)[2]
    u = min(1.0, (x - start) / (TOUCH_ROUND_X - start))
    t = u * u * (3 - 2 * u)
    return (x, 0, cz + (TOUCH_Z - cz) * t, ry + (TOUCH_NECK - ry) * t,
            rz + (TOUCH_NECK - rz) * t, power + (2 - power) * t)


def touch_sections():
    """Flush silicone continuation, circular over the full engaged stroke."""
    profile = [touch_shoulder(x) for x in np.linspace(TOUCH_SEAT, TOUCH_ROUND_X, 12)]
    fillet = TOUCH_NECK - TOUCH_RADIUS
    for theta in np.linspace(0, math.pi / 2, 6):
        x = TOUCH_X - fillet * (1 - math.sin(theta))
        r = TOUCH_RADIUS + fillet * math.cos(theta)
        profile.append((x, 0, TOUCH_Z, r, r, 2))
    return profile


# Nominal slip-on boot. The two silicone ribs flex over the rounded nose
# and seat in the opposing grooves. No material or tolerance model here.
TOUCH_RIB = 0.35
TOUCH_GROOVE_X = TOUCH_SEAT + 1.6
TOUCH_GROOVE_HALF = 0.9
TOUCH_NOSE = 0.6
TOUCH_HALF = 1.5


def tongue_profile():
    """Axial outline, from the top of the shoulder around to its underside."""
    top = [(TOUCH_SEAT, TOUCH_HALF)]
    for phase in np.linspace(-1, 1, 25):
        x = TOUCH_GROOVE_X + phase * TOUCH_GROOVE_HALF
        top.append((x, TOUCH_HALF - TOUCH_RIB * (1 + math.cos(math.pi * phase)) / 2))
    for angle in np.linspace(0, math.pi / 2, 13):
        top.append((TIP_X - TOUCH_NOSE * (1 - math.sin(angle)),
                    TOUCH_HALF - TOUCH_NOSE * (1 - math.cos(angle))))
    return top + [(x, -h) for x, h in reversed(top)]


def touch_tongue():
    """Rigid rectangular key, with 1 mm of overlap inside the finger."""
    outline = [(TOUCH_SEAT - 1, TOUCH_HALF), *tongue_profile(),
               (TOUCH_SEAT - 1, -TOUCH_HALF)]
    return plate(Polygon([(x, TOUCH_Z + h) for x, h in outline]), -3, 3)


def touch_insert():
    """Matching socket in a replaceable conductive silicone boot."""
    return carve(loft(*touch_sections()), touch_tongue())


def fixed_sections(tactile=True):
    """Last part of the grip, including the rigid shoulder of the boot."""
    if not tactile:
        return contact_sections(False)
    transition = [touch_shoulder(x) for x in (133.5, 134, 134.5)]
    return contact_sections(False)[:3] + transition + touch_sections()


def fixed_finger(tactile=True):
    # Narrow the root under V02 before it reaches the near wall of the mug.
    root = ease(
        (74, 0, -14.2, 18, 8.2, 3),
        (85, 0, -15.8, 14.2, 7.1, 2.8),
        (94, 0, -15.8, 11.4, 5.1, 2.6),
        (100, 0, -13.2, 10.1, 4.8, 2.6),
        (106, 0, -10.1, 9.4, 4.3, 3),
        *contact_sections(False)[:2],
    )
    root = root[root[:, 0] < GRASP_X - 10]
    return loft(*root, *fixed_sections(tactile))


def palm_components(tactile=True):
    """One pod round V02 and the J7 motor, narrowing to the pivot, with the lower finger."""
    shell = sleek(
        (60.5, 0, 3.0, 22.0, 23.4, 3.2),
        (61.2, 0, 3.3, 24.0, 25.4, 3.4),
        (63.0, 0, 3.5, 25.6, 27.0, 3.6),
        (67.0, 0, 3.7, 26.6, 28.0, 3.8),
        (74.0, 0, 3.8, 26.4, 27.9, 3.8),
        (81.0, 0, 4.7, 24.0, 26.7, 4.4),
        (88.0, 0, 6.2, 20.6, 24.5, 5.2),
        (93.0, 0, 7.4, 18.5, 22.9, 6.4),
        (94.0, 0, 7.5, 17.7, 22.1, 6.4),
        step=1.5,
    )
    # The case of J7 runs on over the camera and stops as a rounded brow between the pivot cheeks.
    case = box(60.8, 1.8, 107.6, 29.6).buffer(-7).buffer(7, 24)
    housing = join(*(pebble(case, 0, s * 17.8, 1.6) for s in (-1, 1)))
    return shell, housing, fixed_finger(tactile)


# The lever turns up from 0 to 60°. Its pocket in the pod leaves 0.8 mm all round.
LEVER = LineString([(HINGE[0], HINGE[2]), (HINGE[0] + 0.1, HINGE[2])]).buffer(9.5, 48).union(
    LineString([(HINGE[0] + 17, HINGE[2] - 1), (HINGE[0] + 17.1, HINGE[2] - 1)]).buffer(5.2, 32)
).convex_hull


def palm(tactile=True):
    shell, housing, finger = palm_components(tactile)
    pocket = unary_union([rotate(LEVER, a, origin=(HINGE[0], HINGE[2])) for a in range(0, 61, 5)]).buffer(0.8, 32)
    pockets = [plate(pocket, *sorted((s * 17.8, s * 32))) for s in (-1, 1)]
    return carve(join(shell, housing, finger), *pockets)


def jaw_components():
    """Moving finger, closed: two levers flush with the pod that sweep into one finger."""
    # The web stays above the closing face and in front of the brow of J7.
    web = sleek(
        (112.2, 0, 15.5, 22.0, 4.5, 3.2),
        (114.4, 0, 15.4, 20.6, 5.2, 2.9),
        (117.0, 0, 13.9, 15.4, 4.9, 2.5),
        (120.0, 0, 12.2, 10.8, 4.4, 2.5),
        (124.0, 0, 10.0, 9.2, 3.4, 2.5),
        (129.0, 0, 8.5, 8.4, 2.6, 2.6),
        (135.0, 0, 7.6, 6.5, 2.0, 2.6),
        step=1.5,
    )
    finger = loft((112, 0, 11.2, 8.7, 4.5, 3), *contact_sections(True))
    cheeks = [pebble(LEVER, s * 18.5, s * 22.4, 2.4) for s in (-1, 1)]
    return finger, web, *cheeks


def jaw():
    # A shallow ring round each pivot screw.
    hx, _, hz = HINGE
    ring = Point(hx, hz).buffer(5.4, 48).difference(Point(hx, hz).buffer(4.6, 48))
    return carve(join(*jaw_components()), *(plate(ring, *sorted((s * 21.9, s * 24))) for s in (-1, 1)))


def scene_bezel():
    """Rim of the V01 opening in S3, in the frame of the camera: lenses at X0, skin of S3 at X8."""
    rim = trimesh.creation.extrude_polygon(
        LineString([(-31, 0), (31, 0)])
        .buffer(15.5, 24)
        .difference(LineString([(-31, 0), (31, 0)]).buffer(12.5, 24)),
        9,
        engine="earcut",
    )
    v = rim.vertices
    return trimesh.Trimesh(np.column_stack((v[:, 2], v[:, 0], v[:, 1])), rim.faces)
