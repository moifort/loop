"""Geometric checks of A06. Run with the dependencies in gen_capteurs.py."""

from itertools import product

import numpy as np
import trimesh
from scipy.spatial.transform import Rotation
from shapely import LineString

from nano_arm import GRASP_X, HINGE, PALM_LENS, TOUCH_X, TIP_X, jaw, palm, plate, wrist


def overlap(a, b):
    return abs(trimesh.boolean.intersection([a, b], engine="manifold").volume)


def swept_mug(clearance):
    # Match the 82 mm mug in mujoco/special.py. Sweep the entire 90 mm
    # insertion backwards past the tool. Bound the cylinder from outside.
    radius = (41 + clearance) / np.cos(np.pi / 256)
    body = plate(
        LineString([(145, -75), (235, -75)]).buffer(radius, 64),
        -50 - clearance,
        50 + clearance,
    )

    def block(y, z, height, depth):
        return trimesh.creation.box(
            extents=np.array([104, height, depth]) + 2 * clearance
        ).apply_translation([190, y, z])

    return [body, block(0, 2, 52, 12), block(-32, -15, 12, 46), block(32, -15, 12, 46)]


def check():
    fixed, mobile, cuff = palm(), jaw(), wrist()
    for part in (fixed, mobile, cuff):
        assert part.is_volume and part.body_count == 1
    assert np.isclose(fixed.bounds[1, 0], TOUCH_X) and np.isclose(
        mobile.bounds[1, 0], TIP_X
    )
    assert overlap(cuff, fixed) < 1e-5
    lens = trimesh.creation.cylinder(
        radius=0.1, segment=[PALM_LENS + [0.1, 0, 0], [GRASP_X, 0, 0]]
    )
    assert overlap(fixed, lens) < 1e-5
    for angle in range(61):
        moving = mobile.copy()
        moving.vertices = HINGE + Rotation.from_euler("y", -angle, degrees=True).apply(
            mobile.vertices - HINGE
        )
        assert overlap(fixed, moving) < 1e-5, angle
        assert overlap(lens, moving) < 1e-5, angle
    print("J7: 61 positions clear, V02 centre ray clear")
    # Same registration as Grip.position in adaptive.py, then a 2 mm entry offset.
    s = np.sqrt(3) / 2
    y = 26 - (5 + 4 * s) + 8 * s - 1
    z = -4 - (10 * s + 2) + 4 - 4 - 2
    # Inflate the body and all three handle boxes on every side. This tests
    # a lower bound for clearance, not the exact minimum distance.
    clearance = 1.9
    envelopes = swept_mug(clearance)
    for dx, dz in product((-2, 0, 2), repeat=2):
        for part in (fixed, moving, cuff):
            active = part.copy()
            active.vertices = Rotation.from_euler("x", -60, degrees=True).apply(
                part.vertices
            ) + [145 - GRASP_X + dx, y, z + dz]
            assert active.bounds[0, 1] > -50 + clearance
            for i, solid in enumerate(envelopes):
                volume = overlap(active, solid)
                assert volume < 1e-5, (dx, dz, i, volume)
    print(f"A06: 9 insertions clear with {clearance} mm allowance, including +2/-2 mm")


if __name__ == "__main__":
    check()
