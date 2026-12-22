# /// script
# requires-python = ">=3.11"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Object-specific pre-grasp poses. Same J7, contact solver, gates and transport judge."""

import argparse
import ast
import json
from pathlib import Path

import mujoco as mj
import numpy as np
from fused import Fusion
from special import CASES, simulate

HERE = Path(__file__).parent
OUTPUT = HERE / "adaptive-data.js"


def pose(m, roll, z):
    # Positive rotation is about the hand's local +X. Both slides stay in world axes.
    q = np.deg2rad(roll)
    rot = np.array([[1.0, 0, 0], [0, np.cos(q), -np.sin(q)], [0, np.sin(q), np.cos(q)]])
    m.body("palm").quat[:] = [np.cos(q / 2), np.sin(q / 2), 0, 0]
    m.body("palm").pos[2] = z / 1000
    m.jnt_axis[1] = rot[1]


def fixed_skin():
    # Read the stations directly from the drawing without loading the drawing engine.
    tree = ast.parse((HERE.parent / "gen_capteurs.py").read_text())
    finger = next(n for n in tree.body if getattr(n, "name", "") == "sculpted_finger")
    stations = ast.literal_eval(
        next(n for n in finger.body if isinstance(n, ast.If)).body[0].value
    )
    a = np.arange(52) * np.pi / 26
    c, s = np.cos(a), np.sin(a)
    rings = np.array(
        [
            np.stack(
                [
                    np.full_like(a, x),
                    ry * np.sign(c) * abs(c) ** (2 / e),
                    z + rz * np.sign(s) * abs(s) ** (2 / e),
                ],
                1,
            )
            for x, _, z, ry, rz, e in stations
        ]
    )
    u = np.linspace(0, 1, 16)[:, None, None, None]
    return ((1 - u) * rings[:-1] + u * rings[1:]).reshape(-1, 3)


SKIN = fixed_skin()


class Grip:
    def __init__(self, group, p, *, angle=-60, gap=4, clearance=1, edge=-9):
        self.group = group
        self.p = p
        self.angle = angle
        self.gap = gap
        self.clearance = clearance
        self.edge = edge
        self.info = {}
        self.ease = False

    def after_lift(self, frames):
        # Only the independent camera is used to detect upward creep.
        if (
            self.group == "handle"
            and np.median([f["rise"] for f in frames[-4:]]) > 30.5
        ):
            self.ease = True
            self.info["ease"] = True

    def closing_limit(self, t):
        return 0.48 - 0.2 * min(1, max(0, (t - 3) / 0.25)) if self.ease else 0.48

    def position(self, m, d, anchor, x):
        if self.group == "handle":
            a = np.deg2rad(self.angle)
            # Fixed pad spans +/-10 in Y and +/-4 in Z, centred at Z=-8.
            y = (
                self.p[1] / 2
                - (10 * abs(np.cos(a)) + 4 * abs(np.sin(a)))
                - 8 * np.sin(a)
                - self.clearance
            )
            z = (
                -4
                - (10 * abs(np.sin(a)) + 4 * abs(np.cos(a)))
                + 8 * np.cos(a)
                - self.gap
            )
            pose(m, self.angle, z)
            anchor = y / 1000
        if self.group == "cloth":
            x += self.edge
        d.qpos[:2] = x / 1000, anchor
        mj.mj_forward(m, d)
        palm = d.body("palm")
        skin = SKIN @ palm.xmat.reshape(3, 3).T + palm.xpos * 1000
        if self.group == "handle":
            sx, sy, sz = skin.T
            radius = self.p[3] / 2
            wall = np.hypot(sx - 145, sz + 4 + self.p[0] + radius) - radius
            within = abs(sx - 145) <= 7
            margin = min(
                wall.min(), self.p[1] / 2 - abs(sy[within]).max(), -4 - sz[within].max()
            )
        else:
            margin = 135 + self.p[4] - skin[:, 0].max()
        self.info = {
            "x": round(float(x), 2),
            "y": round(float(anchor * 1000), 2),
            "z": round(float(palm.xpos[2] * 1000), 2),
            "roll": self.angle if self.group == "handle" else 0,
            "margin": round(float(margin), 2),
        }
        # Check both table/pad and object/pad collisions before closing.
        if margin <= 0 or any(
            (1 in c.geom or 2 in c.geom) and c.dist < -1e-8 for c in d.contact
        ):
            return None, x
        return anchor, x


def strategy(group, p, changes):
    # Class and dimensions are supplied. Never choose by trial ID, mass or friction.
    if group == "handle" and p[0] >= 28 and p[1] >= 44:
        return "bridge", Grip(group, p, **changes), p
    if group == "cloth" and p[4] >= 24:
        # Keep the trailing end clear of the horizontal plane on long strips.
        target = max(p[-1], p[0] - 20)
        return "hem", Grip(group, p, **changes), (*p[:-1], target)
    return "standard", None, p


def evaluate(group, key, p, seed, *, adapt=False, front=True, error=0, **changes):
    mode, grip, params = strategy(group, p, changes) if adapt else ("standard", None, p)
    observer = Fusion(group, params, seed, front=front and mode == "bridge")
    trial = simulate(
        group, key, params, seed, supervisor=observer, offset_mm=error, grip=grip
    )
    frames = trial["frames"]
    rec = {
        "status": trial["status"],
        "mode": mode,
        "pose": grip.info if grip else {},
        "decision": trial.get("decision"),
        "alert": observer.alert,
        "frames": [],
    }
    if not frames:
        return rec
    for f in frames:
        rec["frames"].append(
            {k: v for k, v in f.items() if k not in ("scene", "png", "pixel", "method")}
        )
    tail = frames[10:]
    rec.update(
        lag=max((abs(f["lag"]) for f in tail if f["lag"] is not None), default=None),
        slip=round(max(abs(f["travel"] - f["movement"]) for f in tail), 2),
        low=min(f["clearance"] for f in frames[-5:]),
        error=round(max(abs(f["height"] - f["lift"]) for f in tail), 2),
    )
    if trial["status"] == "held":
        assert frames[-1]["travel"] == 100 and trial["lifted"] and trial["free"]
        assert rec["error"] <= 3 and rec["slip"] <= 5 and rec["low"] >= 5
    return rec


def cases():
    for group, items in CASES.items():
        for key, p in items.items():
            yield group, key, p, 2304
    for group, key, field, values in [
        ("handle", "high", 5, [175, 225, 275, 325, 375, 425]),
        ("glass", "clear", 4, [0, 15, 28, 32, 36, 45]),
        ("cloth", "shirt", 2, [100, 150, 225, 250, 300, 350]),
    ]:
        for v in values:
            p = list(CASES[group][key])
            p[field] = v
            yield group, key, p, 104


def compare():
    refs = json.loads((HERE / "recovery-data.js").read_text().split(" = ", 1)[1][:-2])
    rows = []
    for i, (group, key, p, seed) in enumerate(cases()):
        before = evaluate(group, key, p, seed)
        assert before["status"] == refs[i]["first"]
        if strategy(group, p, {})[1]:
            after = evaluate(group, key, p, seed, adapt=True)
            print(
                i,
                key,
                before["status"],
                after["status"],
                after.get("error"),
                after.get("low"),
                flush=True,
            )
        else:
            after = None
        rows.append(
            {"group": group, "key": key, "params": p, "before": before, "after": after}
        )
    return rows


def sensitivity():
    trials = []
    for group, key in [
        ("handle", "mug"),
        ("handle", "full"),
        ("cloth", "towel"),
        ("cloth", "damp"),
    ]:
        variants = [("error", -2), ("error", 2)]
        if group == "handle":
            variants.extend(
                [("angle", -63), ("angle", -57), ("clearance", 0.5), ("clearance", 2)]
            )
        else:
            variants.extend(
                [("edge", -8), ("edge", -10), ("overhang", 23), ("overhang", 26)]
            )
        for field, v in variants:
            p = list(CASES[group][key])
            if field == "overhang":
                p[4] = v
            r = evaluate(
                group,
                key,
                p,
                811,
                adapt=True,
                **({} if field == "overhang" else {field: v}),
            )
            print(key, field, v, r["status"], flush=True)
            trials.append(
                {
                    "key": key,
                    "field": field,
                    "value": v,
                    "status": r["status"],
                    "pose": r["pose"],
                    "decision": r["decision"],
                }
            )
    for mass in (150, 165, 185, 200, 500, 575):
        p = list(CASES["handle"]["high"])
        p[5] = mass
        r = evaluate("handle", "high", p, 811, adapt=True)
        print("extra", mass, r["status"], r["pose"].get("ease"), flush=True)
        trials.append(
            {
                "key": "high",
                "field": "mass",
                "value": mass,
                "status": r["status"],
                "pose": r["pose"],
                "decision": r["decision"],
            }
        )
    return trials


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    rows = compare()
    median = evaluate(
        "handle", "mug", CASES["handle"]["mug"], 2304, adapt=True, front=False
    )
    stress = sensitivity()
    assert len(rows) == 36 and len(stress) == 30
    assert sum(r["before"]["status"] == "held" for r in rows) == 10
    assert not any(
        r["before"]["status"] == "held"
        and r["after"]
        and r["after"]["status"] != "held"
        for r in rows
    )
    assert rows[18]["after"]["pose"]["ease"]
    assert median["status"] == "stop" and rows[1]["after"]["status"] == "held"
    assert all(rows[i]["after"]["status"] == "held" for i in [3, 4, 15, 18, 35])
    assert rows[16]["after"]["decision"] == "drift"
    assert all(
        r["status"] == "blocked"
        for r in stress
        if r["field"] == "error" and r["key"] in ("towel", "damp") and r["value"] == 2
    )
    body = (
        "const adaptiveData = "
        + json.dumps(
            {"rows": rows, "median": median, "stress": stress},
            separators=(",", ":"),
            allow_nan=False,
        )
        + ";\n"
    )
    if args.write:
        OUTPUT.write_text(body)
    else:
        assert OUTPUT.read_text() == body
