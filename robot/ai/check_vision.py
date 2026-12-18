# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "gymnasium==1.4.0", "torch==2.16.0", "pillow==13.0.0"]
# ///
"""Validate camera failure cases and reproduce the distributed RGB-D rollouts."""

import json

import numpy as np
import vision as v

r = v.r


def check():
    policy = json.loads((r.HERE / "policy.json").read_text())
    report = json.loads(
        (r.HERE / "vision-data.js").read_text().split(" = ", 1)[1].strip().removesuffix(";")
    )
    goals = r.sample("test", 128)
    goal = goals[0]
    home = r.HOME.copy()
    home[4:7] = np.deg2rad([0.0, -65.0, 80.0])
    env = r.Reach(v.fixture(goal), home)
    env.reset(options={"goal": goal})
    rgb, depth = v.capture(env, v.SEED)
    assert v.locate(rgb, np.zeros_like(depth))[0] is None
    assert v.locate(np.zeros_like(rgb), depth)[0] is None
    estimate, reason = v.locate(rgb, depth)
    assert reason is None and np.linalg.norm(estimate - goal) < 0.005
    # Change depth only. The estimate must follow the pixels, not the simulated target.
    moved, _ = v.locate(rgb, np.where(depth > 0, depth + 10, 0))
    assert moved is not None and np.linalg.norm(estimate - moved) > 0.009
    for name in ("front", "raised"):
        runs = report[name]
        for i, (goal, expected) in enumerate(zip(goals, runs, strict=True)):
            actual = v.trial(goal, v.SEED + i, policy, name == "raised")
            assert actual["reason"] == expected["reason"]
            assert actual["goal"] == expected["goal"]
            assert actual["rgb"] == expected["rgb"] and actual["depth"] == expected["depth"]
            if expected["reason"]:
                assert "motion" not in actual and "motion" not in expected
                continue
            np.testing.assert_allclose(actual["estimate"], expected["estimate"], atol=0.001)
            assert actual["motion"]["ok"] == expected["motion"]["ok"]
            assert actual["motion"]["flags"] == expected["motion"]["flags"]
            np.testing.assert_allclose(
                actual["motion"]["error"], expected["motion"]["error"], atol=0.001
            )
            np.testing.assert_allclose(
                actual["motion"]["trace"], expected["motion"]["trace"], atol=0.001
            )
        print(name, len(runs), "camera pairs, commands and rollouts verified", flush=True)
    assert report["front"][0]["reason"] == "missing" and report["raised"][0]["motion"]["ok"]


if __name__ == "__main__":
    check()
