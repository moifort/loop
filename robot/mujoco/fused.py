# /// script
# requires-python = ">=3.11"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Closed-loop J7 trials with an independent, fixed RGB-D observer in S3."""

import argparse
import json

import mujoco as mj
import numpy as np
from control import png
from special import CASES, HERE, OUTPUT, simulate

DEST = HERE / "fused-data.js"
# gen_capteurs.working_view: table height 750 mm, target 645.81 mm.
# Uncalibrated pinhole approximation. Only sample a crop of the common workspace.
FOCAL = 450
U, V = np.meshgrid(np.arange(-105, 87) + 0.5, np.arange(-286, -46) + 0.5)
RGB_FOV = abs(V / FOCAL) <= np.tan(np.deg2rad(55 / 2))
# V increases down the frame. Camera faces along +X, pitched down by 45 degrees.
FORWARD = (1 - V / FOCAL) / np.sqrt(2)
UP = (-1 - V / FOCAL) / np.sqrt(2)
DIR = np.stack([FORWARD, UP, U / FOCAL], axis=2)
RAYS = {
    False: np.ascontiguousarray(DIR.ravel()),
    True: np.ascontiguousarray(DIR[:, :, [0, 2, 1]].ravel()),
}


def render(m, d, group, params, rng, missing=False, camera=None):
    """Sensor boundary. Geom IDs and poses are private to the renderer."""
    cloth = group == "cloth"
    offset = (213 + 8) / np.sqrt(2)
    height = 4 if cloth else params[4 if group == "handle" else 1] / 2
    distance = (566 if cloth else 645.81) + offset
    origin = np.array([145 - distance, 984 + offset - 750 - height, 0])
    if camera is not None:
        origin[0], origin[2] = 145 - camera[0] - offset, camera[1]
    ids = np.empty(U.size, np.int32)
    depth = np.empty(U.size)
    eye = origin[[0, 2, 1]] if cloth else origin
    mj.mj_multiRay(
        m, d, eye * 0.001, RAYS[cloth], None, True, -1, ids, depth, None, U.size, 1.6
    )
    ids = ids.reshape(U.shape)
    depth = 1000 * depth.reshape(U.shape)
    rgb = (m.geom_rgba[ids, :3] * 255).astype(np.uint8)
    rgb[ids < 0] = 202
    if group == "glass":
        visible = ids == m.geom("vessel").id
        hit = origin + depth[..., None] * DIR
        axis = d.body("item").xmat.reshape(3, 3)[:, 1]
        stripe = visible & (
            abs((hit - d.body("item").xpos * 1000) @ axis) < params[5] / 2
        )
        rgb[visible] = 190 - params[4]
        rgb[stripe] = [173, 70, 30]
        depth[visible & ~stripe] = -1
    rgb[~RGB_FOV] = 100
    depth[depth <= 0] = np.nan
    # Noise in millimetres and independent depth dropouts. No catalogue geometry
    # or segmentation mask is passed from this renderer to the tracker.
    depth = np.round(depth + rng.normal(0, 1.5, depth.shape))
    depth[rng.random(depth.shape) < 0.08] = np.nan
    if missing:
        rgb[:] = 100
        depth[:] = np.nan
    return rgb, depth


def measure(rgb, depth, group, *, front=False):
    r, g, b = rgb.astype(float).transpose(2, 0, 1)
    if group == "handle":
        mask = (g - r > 50) & (b - r > 50)
    else:
        mask = r - g > 60
    if group == "cloth":
        # The depth FoV extends above RGB. Follow the sides of the raised hem
        # beyond the tips, outside the central 28 mm occupied by the jaws.
        lateral = abs(depth * DIR[:, :, 2])
        mask = (
            (mask | (~RGB_FOV & (depth * UP > -330))) & (lateral > 14) & (lateral < 35)
        )
    valid = mask & np.isfinite(depth)
    if valid.sum() < 40:
        return None
    x, y, z = (DIR[valid] * depth[valid, None]).T
    if group == "handle":
        # The lower edge of the body, excluding the handle itself.
        left = z < np.min(z) + 0.7 * np.ptp(z)
        if left.sum() < 30:
            return None
        # The front surface is less sensitive to a changing fraction of visible lid.
        along = np.percentile(x[left], 5) if front else np.median(x[left])
        return np.array([along, np.percentile(y[left], 2)])
    if group == "cloth":
        top = y > np.percentile(y, 98) - 19
        x, y = x[top], y[top]
        # Near edge of the overhanging strip, rather than its trailing tail.
        edge = x < np.percentile(x, 5) + 2
        return np.array([np.percentile(x, 2), np.median(y[edge])])
    return np.array([np.median(x), np.median(y)])


class Fusion:
    def __init__(self, group, p, seed=2304, loss=None, *, fallback=False, front=False, camera=None):
        self.camera = camera
        self.group = group
        self.p = p
        self.rng = np.random.default_rng(seed + 501)
        self.loss = loss
        self.fallback = fallback
        self.front = front
        self.frames = []
        self.ref = None
        self.alert = None

    def observe(self, m, d, f):
        fault = self.loss[0] if self.loss and f["t"] >= self.loss[1] else None
        if fault == "wrist":
            f.update(pixel=None, method="none")
        if fault == "force":
            f.update(contact=False, force=0.0)
        rgb, depth = render(m, d, self.group, self.p, self.rng, fault == "scene", self.camera)
        point = measure(rgb, depth, self.group, front=self.front)
        if not self.frames:
            self.ref = point
        f["scene"] = png(rgb[::2, ::2].copy())
        f["rise"] = f["lag"] = None
        if point is not None and self.ref is not None:
            dx, dy = point - self.ref
            f["rise"] = round(float(dy), 2)
            f["lag"] = round(
                float(f["travel"] - (dx if self.group != "cloth" else -dx)), 2
            )
        self.frames.append(f)

    def start(self, duo):
        # V01 can veto departure. It can never override V02 or V03.
        samples = [row["rise"] for row in self.frames[-4:]]
        self.mode = "trio"
        if (
            self.fallback
            and self.group == "glass"
            and self.p[-1] == 0
            and self.ref is None
        ):
            self.mode = "duo"
            return duo
        if None in samples:
            self.mode = "blind"
            return "blind" if duo == "confirm" else duo
        if duo == "confirm" and np.median(samples) < 27:
            return "low"
        return duo

    def interrupt(self):
        # Use the last two observations only. A single missing sample is tolerated.
        last = self.frames[-2:]
        if all(not f["contact"] for f in last):
            self.alert = "force"
        elif all(f["pixel"] is None for f in last):
            self.alert = "wrist"
        elif self.mode == "trio":
            if all(f["lag"] is None for f in last):
                self.alert = "blind"
            elif all(f["lag"] is not None and abs(f["lag"]) >= 4 for f in last):
                self.alert = "lag"
        return self.alert is not None


def run_case(group, key, p, seed=2304, fault=None, *, fallback=False):
    observer = Fusion(group, p, seed, fault, fallback=fallback)
    r = simulate(group, key, p, seed, supervisor=observer)
    r.update(mode=getattr(observer, "mode", "blocked"), alert=observer.alert)
    if r["frames"]:
        sample = r["frames"][10]
        print(
            key,
            r["status"],
            r["decision"],
            r["mode"],
            "V01",
            sample["rise"],
            r.get("stop"),
            r["alert"],
            r["frames"][-1]["travel"],
            flush=True,
        )
    return r


def compact(r, original):
    # Reuse the identical prefix from special-data.js until the first stop command.
    for i, f in enumerate(r["frames"]):
        if i < len(original["frames"]) and ("stop" not in r or f["t"] <= r["stop"]):
            assert (
                json.loads(json.dumps({k: f[k] for k in original["frames"][i]}))
                == original["frames"][i]
            )
            r["frames"][i] = {k: f[k] for k in ("scene", "rise", "lag")}
    return r


def generate():
    before = json.loads(OUTPUT.read_text().split(" = ", 1)[1][:-2])
    runs = []
    strict = []
    for base in before["runs"]:
        r = run_case(base["group"], base["id"], base["params"], fallback=True)
        if r["mode"] == "duo":
            guard = run_case(base["group"], base["id"], base["params"])
            assert guard["decision"] != "confirm"
            strict.append(compact(guard, base))
        if r["frames"]:
            assert r["duo"] == base["decision"]
        runs.append(compact(r, base))
    sweep = []
    example = None
    spec = {"handle": ("high", 5), "glass": ("clear", 4), "cloth": ("shirt", 2)}
    for base in before["sweep"]:
        group = base["group"]
        key, field = spec[group]
        p = list(CASES[group][key])
        p[field] = base["value"]
        r = run_case(group, key, p, 104, fallback=True)
        guard = run_case(group, key, p, 104) if r["mode"] == "duo" else r
        if group == "handle" and base["value"] == 175:
            example = r
            assert (
                r["decision"] == "low"
                and r["duo"] == "confirm"
                and all(f["travel"] == 0 for f in r["frames"])
            )
        assert base["decision"] == r["duo"]
        assert base["height"] == r["frames"][10]["height"]
        sweep.append(
            {
                **base,
                "mode": r["mode"],
                "strict": guard["decision"],
                "strictStatus": guard["status"],
                "decision": r["decision"],
                "duo": r["duo"],
                "status": r["status"],
                "rise": r["frames"][10]["rise"],
                "stop": r.get("stop"),
                "alert": r["alert"],
                "movement": r["frames"][-1]["movement"],
            }
        )
    faults = []
    for sensor, t in [
        ("scene", 0),
        ("scene", 1.3),
        ("wrist", 0.8),
        ("wrist", 1.3),
        ("force", 0.8),
        ("force", 1.3),
    ]:
        r = run_case(
            "handle", "espresso", CASES["handle"]["espresso"], fault=(sensor, t)
        )
        faults.append(
            {
                "sensor": sensor,
                "time": t,
                "decision": r["decision"],
                "alert": r["alert"],
                "stop": r.get("stop"),
                "travel": r["frames"][-1]["travel"],
            }
        )
        if t < 1:
            assert r["decision"] != "confirm" and not any(
                f["travel"] for f in r["frames"]
            )
        else:
            assert r["stop"] == 1.4 and r["alert"] == (
                "blind" if sensor == "scene" else sensor
            )
            assert all(
                f["travel"] == r["frames"][-1]["travel"] for f in r["frames"][-7:]
            )
    assert all(r["decision"] != "confirm" for r in strict)
    assert {r["id"] for r in strict} == {"clear", "small", "rim"}
    for rows, ref in [(runs, before["runs"]), (sweep, before["sweep"])]:
        for r, base in zip(rows, ref, strict=True):
            if base["status"] == "held":
                assert r["status"] == "held"
            if base["status"] == "fall":
                assert r["status"] == "stop" and r["alert"] == "lag" and r["stop"] < 2
            if r["status"] == "stop" and "frames" in r:
                last = r["frames"][-6:]
                assert all(f["travel"] == last[0]["travel"] < 100 for f in last)
                print(
                    "After stop",
                    r["id"],
                    last[-1]["held"],
                    last[-1]["movement"],
                    last[-1]["clearance"],
                )
    return {
        "runs": runs,
        "sweep": sweep,
        "faults": faults,
        "strict": strict,
        "example": example,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    body = (
        "const fusedData = "
        + json.dumps(generate(), allow_nan=False, separators=(",", ":"))
        + ";\n"
    )
    if args.write:
        DEST.write_text(body)
    else:
        assert body == DEST.read_text()
