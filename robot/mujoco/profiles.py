# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Paired experiments with different distal sections and wrist-to-contact distances."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from motion import (
    HERE,
    LIMIT,
    PIVOT,
    SECTIONS,
    Fusion,
    Hand,
    arm,
    cases,
    simulate,
    strategy,
)


def reshape(center, slope=0, inset=3.4):
    # Keep both roots up to x=100. Each pad is a superellipse with a broad face.
    pair = []
    for j, root in enumerate(SECTIONS):
        sign = 2 * j - 1
        st = root[:3].copy()
        for dx, width, half, extra in [
            (-15, 11, 5, 1.5),
            (-10, 9, 4, 0),
            (0, 9, 4, 0),
            (10, 9, 4, 0),
            (14, 7, 3, 1),
            (16, 3, 1.5, 2),
        ]:
            face = inset + extra - (slope * dx if j else 0)
            st.append(
                (
                    center + dx,
                    0,
                    sign * (face + half),
                    width,
                    half,
                    5 if abs(dx) <= 10 else 2.5,
                )
            )
        pair.append(st)
    return pair


PROFILES = [
    (145, SECTIONS),
    (145, reshape(145)),
    (123, reshape(123)),
    (123, reshape(123, 0.12, 1.8)),
    (123, reshape(123, 0.08)),
]


class Staged:
    """Only cap closure on bridge grasps. No mass or trial index as input."""

    def __init__(self, grip):
        self.position = grip.position
        self.after_lift = grip.after_lift
        self.limit = grip.closing_limit

    def closing_limit(self, t):
        return min(self.limit(t), 0.24 + max(0, t - 2.06) * 2)


class ProfileHand(Hand):
    def insert(self, m, d, anchor, x):
        return super().insert(m, d, anchor, x + 145 - self.center + self.dx)


def trial(job):
    index, profile, dx, dz, staged, *extra = job
    group, key, p, seed = list(cases())[index]
    if extra:
        # Keep the outline and change only payload and image noise.
        p = (*p[:5], extra[0], *p[6:])
        seed = 811
    mode, grip, p = strategy(group, p, {})
    if staged:
        assert mode == "bridge"
        grip = Staged(grip)
    obs = Fusion(group, p, seed, front=mode == "bridge")
    h = ProfileHand(group, p, 2 - dz, obs)
    h.center, h.sections = PROFILES[profile]
    h.contact_arm = (h.center - PIVOT[0]) * 0.001
    h.dx = dx
    r = simulate(group, key, p, seed, supervisor=obs, grip=grip, hand=h)
    frames = r["frames"]
    info = arm(h) if h.samples else {}
    rec = {
        "status": r["status"],
        "bad": info.get("bad", []),
        "peak": info.get("peak"),
        "decision": r.get("decision"),
        "alert": obs.alert,
        "hit": h.hit,
        "height": frames[10]["height"] if len(frames) > 10 else None,
        "move": frames[-1]["movement"] if frames else None,
    }
    if info:
        trace = info["trace"]
        rec["peakTime"] = max(trace, key=lambda f: abs(f[12]))[0]
        rec["at5"] = next((abs(f[12]) for f in trace if f[0] == 5000), None)
        rec["j5"] = [[f[0], f[12]] for f in trace]
        if r["status"] == "held":
            weight = h.p[2 if h.cloth else 5] * 0.00981
            actual = np.mean([w[2 if h.cloth else 1] for *_, w in h.samples[-10:]])
            assert abs(actual - weight) < 0.06, (job, actual, weight)
            assert abs(rec["move"] - 100) <= 5
    print(
        *job,
        rec["status"],
        rec["bad"],
        rec["height"],
        rec["move"],
        rec["decision"],
        rec["alert"],
        round(rec["peak"][4], 3) if info else None,
        rec.get("at5"),
        rec.get("peakTime"),
        rec["hit"],
        flush=True,
    )
    return rec


STRESS = [4, 1, 3, 8, 12, 13, 14, 15]
ERRORS = [(0, 0), (-2, 0), (2, 0), (0, -2), (0, 2)]


def jobs():
    for staged in [False, True]:
        for dx, dz in ERRORS:
            for index in range(36) if dx == dz == 0 else STRESS:
                g, _, p, _ = list(cases())[index]
                if staged and strategy(g, p, {})[0] != "bridge":
                    continue
                for profile in range(len(PROFILES)):
                    yield index, profile, dx, dz, staged


def crosscheck():
    # Held out from the single-axis trials, with no change to the controller.
    corners = [(0, 0), (-2, -2), (-2, 2), (2, -2), (2, 2)]
    batch = [
        (1, profile, x, z, True, mass)
        for profile in (2, 4)
        for mass in (400, 525, 650)
        for x, z in corners
    ]
    with ProcessPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(trial, batch))
    return [
        {"index": i, "profile": k, "dx": x, "dz": z, "staged": mode, "mass": mass, **r}
        for (i, k, x, z, mode, mass), r in zip(batch, results, strict=True)
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    batch = list(jobs())
    with ProcessPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(trial, batch))
    reference = json.loads(
        (HERE / "motion-data.js").read_text().split(" = ", 1)[1][:-2]
    )
    for i, rec in enumerate(results[: 36 * len(PROFILES) : len(PROFILES)]):
        prior = reference["rows"][i][1]
        assert rec["status"] == prior["status"] and rec["peak"] == prior.get("peak"), i
    records = [
        dict(index=i, profile=p, dx=dx, dz=dz, staged=staged, **r)
        for (i, p, dx, dz, staged), r in zip(batch, results, strict=True)
    ]
    assert len(records) == len(set(batch)) == 450
    assert all(r["status"] == "blocked" for r in records if r["index"] in (5, 11, 17))
    assert all(len(r["peak"]) == 6 for r in records if r["index"] not in (5, 11, 17))
    payload = {
        "records": records,
        "cross": crosscheck(),
        "labels": reference["labels"],
        "profiles": PROFILES,
        "pivot": PIVOT.tolist(),
        "limit": LIMIT[4:10].tolist(),
    }
    out = (
        "const profileData = "
        + json.dumps(payload, separators=(",", ":"), allow_nan=False)
        + ";\n"
    )
    dest = HERE / "profiles-data.js"
    if args.write:
        dest.write_text(out)
    else:
        assert out == dest.read_text()
