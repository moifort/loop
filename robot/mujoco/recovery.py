# /// script
# requires-python = ">=3.11"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""One closed-loop set-down and regrasp in the same MuJoCo state."""

import argparse
import itertools
import json

import numpy as np
from domestic import HERE, jaw_step, ramp
from fused import Fusion, measure, render
from special import CASES, gate, sample, simulate

DEST = HERE / "recovery-data.js"


class Capture(Fusion):
    def observe(self, m, d, f):
        self.m, self.d = m, d
        super().observe(m, d, f)


class Recovery:
    def __init__(self, observer, first, seed, offset=0):
        self.m, self.d = observer.m, observer.d
        self.group, self.p = observer.group, observer.p
        self.textile = self.group == "cloth"
        self.sign = -1 if self.textile else 1
        self.anchor = self.p[6] if self.group == "handle" else 0
        self.trace = first["frames"]
        self.seed = seed
        self.origin = offset
        self.x = offset + self.sign * self.trace[-1]["travel"]
        self.y = self.trace[-1]["lift"] + self.anchor
        self.rng = np.random.default_rng(seed + 200)
        self.pixels = np.random.default_rng(seed + 300)
        self.signal = []
        self.opening = 0.0
        self.released = []
        self.retry = None
        self.ref = observer.ref
        self.phase = ""

    def move(self, phase, ms, x=None, y=None, opening=None, sense=None):
        x = self.x if x is None else x
        y = self.y if y is None else y
        opening = self.opening if opening is None else opening
        start = self.trace[-1]["t"]
        for i in range(1, ms + 1):
            u, v = ramp(i, ms, 1.0)
            px = self.x + (x - self.x) * u
            py = self.y + (y - self.y) * u
            self.d.qpos[:2] = px * 0.001, py * 0.001
            self.d.qvel[:2] = (x - self.x) * v, (y - self.y) * v
            aperture = self.opening + (opening - self.opening) * u
            reading = jaw_step(
                self.m, self.d, 1.6 * (1 - aperture), i, self.rng, self.signal
            )
            if i % 100:
                continue
            f = sample(
                self.m,
                self.d,
                self.group,
                self.p,
                self.pixels,
                reading,
                start + i * 0.001,
                (py - self.anchor) * 0.001,
                self.sign * (px - self.origin) * 0.001,
            )
            f.update(
                phase=phase,
                stable=bool(
                    np.linalg.norm(self.d.qvel[3:6]) < 0.01
                    and np.linalg.norm(self.d.qvel[6:9]) < 0.12
                ),
            )
            # Simulation-only interlock. Contacts are not extra hardware signals.
            f["x"] = round(float(px), 2)
            f["y"] = round(float(py), 2)
            f["supported"] = self.support(f)
            self.trace.append(f)
            if sense:
                sense.observe(self.m, self.d, f)
                if phase == "carry" and sense.interrupt():
                    self.x, self.y = px, py
                    return False
        self.x, self.y, self.opening = x, y, opening
        return True

    def support(self, f):
        if not (f["table"] and f["stable"]):
            return False
        if not self.textile:
            return f["angle"] < 3 and abs(f["height"]) < 2
        # Reject a dangling fold even when the tail touches the table.
        patches = {
            max(c.geom) for c in self.d.contact if min(c.geom) == 0 and max(c.geom) >= 3
        }
        return (
            len(patches) >= 2
            and abs(f["height"]) <= 3
            and f["angle"] < 45
            and min(self.d.geom_xpos[3:, 2]) >= -0.005
        )

    def place(self):
        # If the outer pad slips off a loop, lower vertically only.
        if not self.trace[-1]["held"] and not (
            self.group == "handle"
            and self.trace[-1]["table"]
            and self.trace[-1]["angle"] < 20
            and abs(self.x - self.origin) < 0.01
        ):
            return False
        if abs(self.x - self.origin) > 0.01:
            if self.textile:
                self.move("return", 1400, x=-25, y=26)
                self.move("return", 800, x=0, y=0)
            else:
                self.move("return", 1200, x=self.origin)
        self.move(
            "lower", max(800, round((self.y - self.anchor) / 10) * 100), y=self.anchor
        )
        self.move("settle", 500)
        rest = self.trace[-3:]
        if not all(f["supported"] for f in rest):
            return False
        self.released.append(len(self.trace) - 1)
        self.move("open", 1000, opening=1)
        self.move("rest", 300)
        return True

    def run(self, blind=False):
        if not self.place():
            return "unsafe"
        if blind:
            return "blind"
        if not all(f["supported"] and not f["held"] for f in self.trace[-3:]):
            return "unstable"
        # Shift inside the existing loop or move closer to the folded edge.
        dx, dy = 0, 0
        if self.group == "handle":
            if self.ref is not None:
                rgb, depth = render(self.m, self.d, self.group, self.p, self.pixels)
                point = measure(rgb, depth, self.group)
                if point is None or abs(point[0] - self.ref[0]) > 6:
                    return "unstable"
                dx = round(float(point[0] - self.ref[0]), 1)
            dy = self.p[1] / 2 - 11 if self.anchor == 0 else 0
        if self.textile:
            dx = -3
        self.move("align", 600, x=dx, y=dy)
        self.origin = dx
        self.anchor = dy
        self.move("close", 1200, opening=0)
        self.move("check", 400)
        base = self.trace[-1]
        if not base["contact"] or not base["supported"]:
            if all(f["supported"] for f in self.trace[-3:]):
                self.released.append(len(self.trace) - 1)
                self.move("open", 1000, opening=1)
            return "empty"
        observe = Fusion(self.group, self.p, self.seed + 400)
        observe.observe(self.m, self.d, base)
        self.retry = len(self.trace) - 1
        self.move("lift", 600, y=dy + 30, sense=observe)
        self.move("verify", 400, sense=observe)
        decision = observe.start(gate(self.group, observe.frames)[1])
        self.verdict = decision
        if decision != "confirm":
            return "declined" if self.place() else "unsafe"
        self.move(
            "carry",
            1800,
            x=dx + 100 * self.sign,
            y=dy + (self.p[-1] if self.textile else 30),
            sense=observe,
        )
        if not observe.alert:
            self.move("carry", 600, sense=observe)
        if observe.alert:
            self.move("stop", 400)
            return "again" if self.place() else "unsafe"
        fs = observe.frames
        if not all(
            f["held"]
            and abs(f["movement"] - base["movement"] - f["travel"] + base["travel"])
            <= 5
            and abs(f["height"] - base["height"] - f["lift"]) <= 3
            for f in fs[7:]
        ):
            return "failed"
        if not all(not f["table"] and f["clearance"] >= 5 for f in fs[-5:]):
            return "failed"
        if not self.textile and max(f["angle"] for f in fs) > 12:
            return "failed"
        return "rescued"


def run(group, key, p, seed=2304, fault=None, offset=0, persistent=False):
    observer = Capture(group, p, seed, fault)
    first = simulate(group, key, p, seed, supervisor=observer, offset_mm=offset)
    row = {
        "group": group,
        "key": key,
        "first": first["status"],
        "result": first["status"],
        "params": p,
        "fault": fault,
        "offset": offset,
        "persistent": persistent,
        "decision": first.get("decision"),
        "alert": observer.alert,
        "frames": [],
        "releases": [],
    }
    if first["status"] in ["held", "blocked"]:
        return row
    if first["decision"] == "confirm" and first["status"] != "stop":
        raise ValueError("The controller did not detect the failed attempt")
    rc = Recovery(observer, first, seed, offset)
    cut = len(rc.trace)
    for f in rc.trace:
        f["phase"] = (
            "first"
            if f["t"] <= 1
            else ("stop" if f["t"] >= first.get("stop", 99) else "initialTravel")
        )
        f["x"] = rc.sign * f["travel"] + offset
        f["y"] = f["lift"] + rc.anchor
    status = rc.run(persistent or (group == "glass" and observer.ref is None))
    row.update(
        result=status,
        cut=cut,
        releases=rc.released,
        retry=rc.retry,
        verdict=getattr(rc, "verdict", None),
    )
    for f in rc.trace:
        if (
            fault
            and f["t"] >= fault[1]
            and (
                persistent
                or not rc.released
                or f["t"] <= rc.trace[rc.released[0]]["t"] + 1.3
            )
        ):
            f["missing"] = fault[0]
            if fault[0] == "force":
                f.update(force=None, contact=False)
        row["frames"].append(
            {
                k: v
                for k, v in f.items()
                if k not in ("scene", "png", "pixel", "method", "stable")
            }
        )
    for index in rc.released:
        assert all(
            f["supported"] and f["table"] for f in rc.trace[index - 2 : index + 1]
        )
        assert rc.trace[index + 1]["phase"] == "open"
    assert len(rc.released) <= 2
    if rc.retry is not None:
        assert rc.released and rc.released[0] < rc.retry
    if status == "rescued":
        assert rc.verdict == "confirm"
        assert abs(rc.trace[-1]["movement"] - rc.trace[rc.retry]["movement"] - 100) <= 5
        assert rc.trace[-1]["held"] and not rc.trace[-1]["table"]
    print(key, offset, fault, persistent, row["first"], status, rc.released, flush=True)
    return row


def generate():
    data = []
    for group, cases in CASES.items():
        for key, p in cases.items():
            data.append(run(group, key, p))
    for group, key, field, values in [
        ("handle", "high", 5, [175, 225, 275, 325, 375, 425]),
        ("glass", "clear", 4, [0, 15, 28, 32, 36, 45]),
        ("cloth", "shirt", 2, [100, 150, 225, 250, 300, 350]),
    ]:
        for v in values:
            p = list(CASES[group][key])
            p[field] = v
            data.append(run(group, key, p, 104))
    for sensor, t in [
        ("scene", 0),
        ("wrist", 0.8),
        ("force", 0.8),
        ("scene", 1.3),
        ("wrist", 1.3),
        ("force", 1.3),
    ]:
        data.append(
            run("handle", "espresso", CASES["handle"]["espresso"], fault=(sensor, t))
        )
    for sensor in ("scene", "wrist", "force"):
        data.append(
            run(
                "handle",
                "espresso",
                CASES["handle"]["espresso"],
                fault=(sensor, 1.3),
                persistent=True,
            )
        )
    for x in [-10, -8, -6, -4, 4, 6, 7, 8, 9, 10, 12]:
        data.append(run("handle", "espresso", CASES["handle"]["espresso"], offset=x))
    baseline = json.loads((HERE / "fused-data.js").read_text().split(" = ", 1)[1][:-2])
    overrides = {r["id"]: r["status"] for r in baseline["strict"]}
    expected = [overrides.get(r["id"], r["status"]) for r in baseline["runs"]]
    expected.extend(r["strictStatus"] for r in baseline["sweep"])
    assert [r["first"] for r in data[:36]] == expected
    assert len(data) == 56
    assert all(r["result"] == "rescued" for r in data[36:42])
    assert all(r["result"] == "blind" and r["retry"] is None for r in data[42:45])
    assert [r["offset"] for r in data[45:] if r["result"] == "rescued"] == [9, 10, 12]
    for r in data:
        if not r["frames"]:
            assert r["first"] in ("held", "blocked")
            continue
        fs = r["frames"]
        assert all(abs(b["t"] - a["t"] - 0.1) < 1e-6 for a, b in itertools.pairwise(fs))
        assert sum(f["phase"] == "align" for f in fs) <= 6
        if r["result"] == "unsafe":
            assert not r["releases"]
        if r["result"] in ("declined", "empty", "blind"):
            assert fs[-1]["table"] and not fs[-1]["held"]
        if r["result"] == "rescued":
            assert all(
                f["rise"] is not None for f in fs[r["retry"] + 7 : r["retry"] + 11]
            )
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = generate()
    body = (
        "const recoveryData = "
        + json.dumps(data, allow_nan=False, separators=(",", ":"))
        + ";\n"
    )
    if args.write:
        DEST.write_text(body)
    else:
        assert body == DEST.read_text()
