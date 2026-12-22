# /// script
# requires-python = ">=3.13"
# dependencies = ["mujoco==3.17.0","numpy==2.5.5","trimesh","shapely","scipy","manifold3d","mapbox-earcut","networkx"]
# ///
"""Tactile insert checks. Run with uv run --python 3.13 test_touch.py."""

from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import product
import json

import numpy as np
import trimesh
from a06 import HERE, trial, cad


def mug():
    ref = json.loads((HERE / "a06-data.js").read_text().split(" = ", 1)[1][:-2])
    cases = [r for r in ref["rows"] if r["grid"] and r["mode"] == 2]
    jobs = [(1, r["dx"], r["dz"], 2, r["mass"]) for r in cases]
    assert len(set(jobs)) == 27
    with ProcessPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(partial(trial, tactile=True), jobs))
    for mass in (400, 525, 650):
        rows = [r for r in results if r["mass"] == mass]
        print(
            mass,
            sum(r["status"] == "held" and not r["bad"] for r in rows),
            max(r["peak"][4] for r in rows),
        )
    for before, after in zip(cases, results, strict=True):
        assert after["status"] == "held" and not after["hit"]
        # The changed tip may change contact impulses. Require all previous
        # passes to remain within limits; report any change in motor flags.
        if after["bad"] != before["bad"]:
            print(
                "Motor flag change",
                after["mass"],
                after["dx"],
                after["dz"],
                before["bad"],
                after["bad"],
            )
        if not before["bad"]:
            assert not after["bad"], (after["mass"], after["dx"], after["dz"])


def retention():
    """Measure geometric interference, not pull-out force or rubber strain."""
    key, cap = cad.touch_tongue(), cad.touch_insert()
    assert key.is_volume and cap.is_volume
    core = cad.carve(cad.fixed_finger(), cap)
    assert np.isclose(core.volume + cap.volume, cad.fixed_finger().volume)
    assert np.allclose(core.bounds[1, 0], cad.TIP_X)
    assert np.isclose(trimesh.boolean.intersection([key, cap], engine="manifold").volume, 0, atol=1e-5)
    # Both ribs span the key width. Sweep the actual axial section in the
    # closing direction, comparing the plug height with the socket at each x.
    outline = np.array(cad.tongue_profile())
    x, h = outline[outline[:, 1] > 0].T
    assert np.all(np.diff(x) > 0)
    assert np.isclose(2 * h[x == cad.TOUCH_GROOVE_X].item(), 2.3)
    travel = np.linspace(0, cad.TIP_X - cad.TOUCH_SEAT, 81)
    lift = []
    for gap in travel:
        # Extrema of two piecewise linear profiles occur at vertices of either.
        stations = np.unique(np.r_[x, x + gap])
        overlap = stations[(stations >= x[0] + gap) & (stations <= x[-1])]
        delta = np.interp(overlap, x, h) - np.interp(overlap - gap, x, h)
        lift.append(max(0, delta.max()))
    assert lift[0] == lift[-1] == 0
    assert np.isclose(max(lift), cad.TOUCH_RIB)
    assert np.isclose(max(lift), 0.35)
    # Cross-check the 3D solids midway through extraction without flexure.
    shifted = cap.copy().apply_translation([1.5, 0, 0])
    assert trimesh.boolean.intersection([key, shifted], engine="manifold").volume > 0
    print(f"Snap fit: {len(travel)} positions, peak clearance needed per rib {max(lift):.2f} mm")


def press():
    # Normal approach with J7 closed. Check the entire stroke in a cylindrical
    # opening, bounding the tip by its largest radius over the engaged length.
    cap = cad.touch_insert()
    assert cap.is_volume
    tip = np.array([cad.TOUCH_X, 0, cad.TOUCH_Z])
    front = cap.vertices[np.isclose(cap.vertices[:, 0], tip[0])]
    assert np.isclose(np.linalg.norm(front - tip, axis=1).max(), cad.TOUCH_RADIUS)
    hard = max(cad.TIP_X, cad.jaw().bounds[1, 0])
    stroke, compression = 1.5, 0.5
    depth = stroke + compression
    assert tip[0] - depth > hard
    x = tip[0] - depth
    section = cap.section([1, 0, 0], [x, 0, 0])
    vertices = np.vstack([section.vertices, cap.vertices[cap.vertices[:, 0] >= x]])
    radius = np.linalg.norm(vertices[:, 1:] - tip[1:], axis=1).max()

    def fits(diameter, offset):
        return radius + np.linalg.norm(offset) < diameter / 2

    poses = list(product((-1, 0, 1), repeat=2))
    assert all(fits(12, o) for o in poses)
    assert np.isclose(radius, 4.25)
    assert 6 - radius - np.sqrt(2) >= 0.33
    assert np.isclose(x - hard, 2)
    assert np.isclose(cad.TOUCH_RADIUS, 4)
    assert not fits(10, (1, 1))
    print("Button Ø12: 9/9 fit. Minimum radial clearance", 6 - radius - np.sqrt(2))
    print("Hard parts to panel at full press:", x - hard, "mm")
    # A line from the palm camera to the centre of the face crosses the
    # silicone itself. Check for additional masking by the fixed finger.
    ray = trimesh.creation.cylinder(
        radius=0.05, segment=[cad.PALM_LENS + [0.1, 0, 0], tip]
    )
    assert (
        trimesh.boolean.intersection(
            [ray, cad.fixed_finger()], engine="manifold"
        ).volume
        > 0
    )
    print("V02: final contact occluded")
    # At zero roll, opening and tilt, check the swept support plane of
    # the rigid parts against a flat screen at 0.5 mm compression.
    for tilt in (-5, 0, 5):
        a = np.deg2rad(tilt)
        normal = np.array([np.cos(a), 0, np.sin(a)])
        support = max((cad.jaw().vertices - tip) @ normal)
        assert support < -compression
        print(
            "Screen tilt", tilt, "deg; clearance to mobile jaw", -support - compression
        )


if __name__ == "__main__":
    retention()
    press()
    mug()
