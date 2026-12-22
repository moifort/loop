# /// script
# requires-python = ">=3.13"
# dependencies = ["mujoco==3.17.0","numpy==2.5.5","trimesh","shapely","scipy","manifold3d","mapbox-earcut","networkx"]
# ///
"""A06 lift, transport and wrist visibility bench. Run with uv run a06.py [--write]."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
import sys
import xml.etree.ElementTree as ET

import mujoco as mj
import numpy as np
from scipy.ndimage import gaussian_filter
from motion import (
    Hand,
    arm_model,
    arm,
    metres,
    cases,
    strategy,
    simulate,
    Fusion,
    HERE,
    LIMIT,
)
from profiles import Staged
from control import W, H, U, V
from grip_upgrade import track
from special import optical_track

sys.path.append(str(HERE.parent))
import nano_arm as cad

MODEL = arm_model(cad.HINGE)
TARGET = np.array([cad.GRASP_X, 0.0, 0.0])
FWD = TARGET - cad.PALM_LENS
FWD /= np.linalg.norm(FWD)
RIGHT = np.cross(FWD, [0, 0, 1])
RIGHT /= np.linalg.norm(RIGHT)
UP = np.cross(RIGHT, FWD)
RAYS = (
    FWD
    + ((U + 0.5 - W / 2) * 2 / W * np.tan(np.deg2rad(50)))[..., None] * RIGHT
    - ((V + 0.5 - H / 2) * 2 / H * np.tan(np.deg2rad(34)))[..., None] * UP
)
RAYS = RAYS.reshape(-1, 3)
RAYS /= np.linalg.norm(RAYS, axis=1, keepdims=True)


PALM_INERTIA = {
    False: dict(
        mass="0.017",
        pos="0.094596745985 0.000153874758 -0.005709361642",
        diaginertia="1.512235884e-05 1.502317021e-05 3.04572341e-06",
        quat="0.473669774261 0.532550685678 0.51566508797 0.4755168022",
    ),
    True: dict(
        mass="0.020",
        pos="0.1016376651 0.0001307935 -0.0061262976",
        diaginertia="2.08007743e-5 2.06966615e-5 3.08624944e-6",
        quat="0.48026800 0.52415237 0.51798780 0.47570536",
    ),
}


@lru_cache
def meshes(tactile=False):
    # Keep concave areas between the housing, fingertips and cheeks open.
    # Each loft interval is its own convex collision geom.
    shell, housing, fixed = cad.palm_components(tactile)
    finger, web, left, right = cad.jaw_components()

    def slices(part):
        v = part.vertices
        xs = np.unique(v[:, 0])
        return [v[(v[:, 0] >= a) & (v[:, 0] <= b)] for a, b in zip(xs, xs[1:])]

    return {
        "palm": [
            ("fixed", slices(fixed)),
            ("shell", slices(shell)),
            ("case", [housing.vertices]),
            ("wrist", [cad.wrist().vertices]),
        ],
        "finger": [
            ("moving", slices(finger)),
            ("web", slices(web)),
            ("cheek", [left.vertices, right.vertices]),
        ],
    }


class A06(Hand):
    tactile = False  # Preserve the bare-tip benchmark.
    contact_arm = (cad.GRASP_X - cad.HINGE[0]) * 0.001

    def geometry(self, xml):
        root = ET.fromstring(xml)
        assets = ET.SubElement(root, "asset")
        for name, groups in meshes(self.tactile).items():
            node = root.find(f".//body[@name='{name}']")
            node.remove(node.find("geom"))
            if name == "palm":
                # Freeze the local contact rig at the properties compiled for the
                # first A06 drawing (20cbcbb). Otherwise every extra loft interval
                # adds a gram to this translating body, and shapes cannot be
                # compared. The inverse-dynamics arm keeps its own inertias.
                ET.SubElement(node, "inertial", **PALM_INERTIA[self.tactile])
            pivot = cad.HINGE if name == "finger" else np.zeros(3)
            node.set("pos", metres(pivot))
            for label, parts in groups:
                for i, v in enumerate(parts):
                    key = f"{label}{i}"
                    ET.SubElement(assets, "mesh", name=key, vertex=metres(v - pivot))
                    ET.SubElement(
                        node, "geom", type="mesh", mesh=key, name=key, mass=".001"
                    )
        return ET.tostring(root, encoding="unicode")

    def insert(self, m, d, anchor, x):
        self.views = []
        self.normal = []
        self.motor_log = []
        return super().insert(m, d, anchor, x + 145 - cad.GRASP_X + self.dx)

    def record(self, m, d, i, entry=False):
        super().record(m, d, i, entry)
        if entry:
            return
        if i % 100 == 0 and i >= 2000:
            force = 0
            wrench = np.zeros(6)
            for k, c in enumerate(d.contact):
                a, b = sorted(c.geom)
                if 0 < a < self.first <= b and m.geom_bodyid[a] == m.body("finger").id:
                    mj.mj_contactForce(m, d, k, wrench)
                    force += wrench[0]
            self.normal.append(round(float(force), 3))

    def camera(self, m, d, rng):
        # Optical pinhole, no access to the object's state in the RGB tracker.
        palm = d.body("palm")
        basis = palm.xmat.reshape(3, 3)
        eye = palm.xpos + basis @ (cad.PALM_LENS + [0.05, 0, 0]) * 0.001
        rays = np.ascontiguousarray(RAYS @ basis.T)
        ids = np.empty(W * H, dtype=np.int32)
        dist = np.empty(W * H)

        def cast(mask=None):
            mj.mj_multiRay(
                m, d, eye, rays.ravel(), mask, True, -1, ids, dist, None, W * H, 0.35
            )
            rgb = m.geom_rgba[ids, :3] * 255.0
            rgb[ids < 0] = 200
            return rgb

        rgb = cast()
        obj = ids >= self.first
        depths = dist[obj] * 1000 * (RAYS[obj] @ FWD)
        self.views.append(
            [
                int(obj.sum()),
                round(float(np.median(depths)), 1) if depths.size else None,
                *[int((depths >= near).sum()) for near in (20, 30, 50)],
            ]
        )
        if self.group == "glass":
            _, _, _, _, contrast, band = self.p
            hits = eye + dist[:, None] * rays
            rgb = cast(np.array([1, 0, 1, 1, 1, 1], np.uint8))
            rgb[obj] -= contrast
            if band:
                stripe = (
                    abs(
                        (hits - d.body("item").xpos)
                        @ d.body("item").xmat.reshape(3, 3)[:, 1]
                    )
                    < band * 0.0005
                )
                rgb[obj & stripe] = [173, 70, 30]
        rgb = (
            np.clip(np.round((rgb + rng.normal(0, 2, rgb.shape)) / 4) * 4, 0, 255)
            .astype("uint8")
            .reshape(H, W, 3)
        )
        detector = optical_track if self.group == "glass" else track
        point, how = detector(rgb)
        # Stress the same RGB detector without feeding depth or labels to it.
        blur = (
            gaussian_filter(rgb.astype(float), sigma=(2, 2, 0)).round().astype(np.uint8)
        )
        blurred, _ = detector(blur)
        self.views[-1].append(
            blurred.round(2).tolist() if blurred is not None else None
        )
        return rgb, point, how


class Gentle(Staged):
    """Fixed closing cap throughout the lift, irrespective of mass."""

    def closing_limit(self, t):
        return min(self.limit(t), 0.16)


def trial(job, *, tactile=False):
    index, dx, dz, mode_id, mass = job
    group, key, p, seed = list(cases())[index]
    if mass:
        p = (*p[:5], mass, *p[6:])
        seed = 811
    mode, grip, p = strategy(group, p, {})
    if mode_id:
        assert mode == "bridge"
        grip = (Staged if mode_id == 1 else Gentle)(grip)
    obs = Fusion(group, p, seed, front=mode == "bridge")
    hand = A06(group, p, 2 - dz, obs)
    hand.tactile = tactile
    hand.dx = dx
    r = simulate(group, key, p, seed, supervisor=obs, grip=grip, hand=hand)
    info = arm(hand, MODEL) if len(hand.samples) >= 3 else {}
    rec = dict(
        index=index,
        key=key,
        group=group,
        dx=dx,
        dz=dz,
        mode=mode_id,
        mass=p[{"handle": 5, "cloth": 2, "glass": 2}[group]],
        contrast=p[4] if group == "glass" else None,
        grid=bool(mass),
        status=r["status"],
        decision=r.get("decision"),
        alert=obs.alert,
        hit=hand.hit,
        peak=info.get("peak"),
        bad=info.get("bad", []),
        j7=round(-min(getattr(hand, "motor_log", []) or [0]), 5),
        frames=[],
    )
    for j, f in enumerate(r["frames"]):
        row = {
            k: f[k]
            for k in (
                "t",
                "force",
                "contact",
                "held",
                "lift",
                "height",
                "travel",
                "movement",
                "clearance",
                "pixel",
                "rise",
                "angle",
            )
        }
        row.update(normal=hand.normal[j], view=hand.views[j])
        if j in (0, 10, 26) and not mass:
            row["image"] = f["png"]
        rec["frames"].append(row)
    if r["status"] == "held":
        assert r["lifted"] and r["free"] and len(r["frames"]) == 27
        assert abs(r["frames"][-1]["movement"] - 100) <= 5
    print(
        job,
        rec["status"],
        rec["decision"],
        rec["bad"],
        hand.hit,
        rec["peak"] and rec["peak"][4],
        flush=True,
    )
    return rec


def jobs():
    for index, (group, key, p, seed) in enumerate(cases()):
        yield index, 0, 0, 0, None
        if strategy(group, p, {})[0] == "bridge":
            yield index, 0, 0, 1, None
            yield index, 0, 0, 2, None
    for mass in (400, 525, 650):
        for dx in (-2, 0, 2):
            for dz in (-2, 0, 2):
                for staged in (0, 1, 2):
                    yield 1, dx, dz, staged, mass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(trial, jobs()))
    assert len(rows) == 137 and len(set(jobs())) == len(rows)
    assert all(r["j7"] <= (0.16 if r["mode"] == 2 else 0.48) for r in rows)
    assert all(r["frames"] or r["status"] in ("collision", "blocked") for r in rows)
    data = dict(limit=LIMIT[4:11].tolist(), rows=rows)
    out = (
        "const a06Data = "
        + json.dumps(data, separators=(",", ":"), allow_nan=False)
        + ";\n"
    )
    dest = HERE / "a06-data.js"
    if args.write:
        dest.write_text(out)
    else:
        assert out == dest.read_text()
