"""Arm, wrist and gripper of Nano drawn around their motors, for the 3D plan.

Same joints, reach and shell sizes as before: 380 and 340 mm between axes, 66 and 58 mm wide, tips at
166.5 mm from J5. The forks and housings follow the ST-3200 (J3, J4) and the ST-3215 (J5 to J7).
Each part is in the frame of its own joint: X along the part, Y along the pitch axes, in mm.
"""

import numpy as np
import trimesh
from shapely import LineString, box

from gen_capteurs import loft_superellipse, sculpted_finger

# J7 sits above V02, 9 mm further out than on the first gripper: the board and the motor no longer meet.
HINGE = np.array([93.5, 0.0, 15.5])
PALM_LENS = np.array([94.0, 5.0, -5.0])
J6_X = 36.0  # Middle of the J6 case, clear of the J5 motor when the wrist folds.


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


def fork(length, radius, inner, outer, x=0.0, z=0.0):
    """Two cheeks round an axis, bored for the motor flanges."""
    arm = LineString([(x, z), (x + length, z)]).buffer(radius, 24)
    return [plate(arm, *sorted((s * inner, s * outer))) for s in (-1, 1)]


def upper_arm():
    """Fork on the J3 motor, then the case of the J4 motor lying in the far end."""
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
    return join(shell, *fork(60, 19, 26.4, 33.5))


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
    shell = loft(
        (20, 4, 0, 25, 14, 3.4),
        (22.5, 4.2, 0, 29.4, 17.6, 3.4),
        (29, 4.4, 0, 30.6, 19, 3.6),
        (45, 4.2, 0, 30.4, 19, 3.6),
        (50.5, 2, 0, 27, 18.6, 3),
        (53.5, 0, 0, 21.4, 17.8, 2.4),
    )
    collar = loft(
        (53.4, 0, 0, 20.6, 17.4, 2.1),
        (54.8, 0, 0, 23.4, 19.4, 2.2),
        (59.0, 0, 0, 23.4, 19.4, 2.2),
        (60.2, 0, 0, 20.8, 17.6, 2.1),
    )
    return join(shell, collar, *fork(30, 14.5, 19.5, 26))


def palm():
    """Palm around V02 with the lower finger, and the J7 motor in a housing above the camera."""
    shell = loft(
        (60.5, 0, 0.5, 22.8, 19.4, 2.5),
        (64.0, 0, -0.6, 26.4, 22.4, 3.0),
        (74.0, 0, -1.4, 27.0, 22.6, 3.2),
        (86.0, 0, -2.4, 24.4, 20.6, 3.0),
        (91.5, 0, -3.4, 21.0, 17.4, 2.8),
        (94.0, 0, -4.2, 17.0, 14.0, 2.6),
    )
    # The housing widens to the palm at the back and leaves the pivot cheeks free in front.
    housing = plate(box(60.8, 1.8, 107.6, 29.6).buffer(-7).buffer(7, 16), -17.4, 17.4)
    finger = sculpted_finger(upper=False)
    finger.fix_normals()
    # Room for the pivots of the moving finger.
    pivot = LineString([(HINGE[0], HINGE[2]), (HINGE[0] + 24, HINGE[2] + 2)]).buffer(10.3, 24)
    return carve(join(shell, housing, finger), *(plate(pivot, *sorted((s * 18, s * 30))) for s in (-1, 1)))


def jaw():
    """Moving finger, closed, on a fork outside the J7 housing."""
    finger = loft(
        (110.5, 0, 15.6, 19.0, 5.2, 3.0),
        (113.0, 0, 15.4, 20.6, 5.8, 3.0),
        (122.0, 0, 13.6, 14.6, 5.4, 2.5),
        (132.0, 0, 11.4, 11.4, 4.6, 2.3),
        (148.0, 0, 7.9, 9.8, 3.8, 2.2),
        (159.0, 0, 5.6, 8.2, 3.0, 2.1),
        (164.5, 0, 4.5, 5.8, 2.1, 2.0),
        (166.5, 0, 4.0, 2.6, 1.2, 2.0),
    )
    cheeks = []
    for s in (-1, 1):
        lever = LineString([(HINGE[0], HINGE[2]), (HINGE[0] + 20, HINGE[2])]).buffer(5.6, 16)
        lever = lever.union(LineString([(HINGE[0], HINGE[2]), (HINGE[0] + 0.1, HINGE[2])]).buffer(9.5, 32))
        cheeks.append(plate(lever, *sorted((s * 18.5, s * 22.4))))
    return join(finger, *cheeks)


def shoulder_mount():
    """Bracket of the J3 motor between the cheeks of S3, about the J3 axis: back plate and two saddles."""
    back = trimesh.creation.box(bounds=[[-55, -41, -14], [-49.4, 41, 14]])
    saddles = [trimesh.creation.box(bounds=[[-50, -20, z - 1.5], [-22, 20, z + 1.5]]) for z in (-16.7, 16.7)]
    feet = [
        trimesh.creation.box(bounds=[[-55, s * 41 - 5 * (s > 0), -14], [-30, s * 41 + 5 * (s < 0), 14]])
        for s in (-1, 1)
    ]
    webs = [
        trimesh.creation.box(bounds=[[-55, -20, z - 1.5 - 0.6 * (z > 0)], [-49.4, 20, z + 1.5]])
        for z in (-15, 16.7)
    ]
    return join(back, *saddles, *feet, *webs)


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
