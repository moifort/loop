# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "gymnasium==1.4.0", "torch==2.16.0"]
# ///
"""Verify the shipped weights with NumPy and replay all test goals in MuJoCo."""

import json
import re

import numpy as np
import reach as r
from gymnasium.utils.env_checker import check_env

import mujoco as mj


def inference(policy, goals):
    low, high = map(np.array, (policy["low"], policy["high"]))
    x = 2 * (goals - low) / (high - low) - 1
    for i, layer in enumerate(policy["layers"]):
        if i:
            x = np.tanh(x)
        x = x @ np.array(layer["weight"]).T + layer["bias"]
    return policy["mean"] + policy["scale"] * x


def main():
    env = r.Reach()
    check_env(env, skip_render_check=True)
    reference = re.search(r"const profiles=\{\s*reference:(.*),", r.fw.SITE.read_text())
    np.testing.assert_allclose(r.LIMITS, np.deg2rad(json.loads(reference[1])))
    report = json.loads(
        (r.HERE / "results.js").read_text().split(" = ", 1)[1].strip().removesuffix(";")
    )
    runs = report["runs"]
    goals = r.sample("test", len(runs))
    np.testing.assert_allclose([run["goal"] for run in runs], goals * 1000, atol=0.00001)
    assert report["seeds"] == r.SEEDS and len(set(r.SEEDS.values())) == 4
    policy = json.loads((r.HERE / "policy.json").read_text())
    angles = inference(policy, goals)
    assert report["history"][-1][1] < report["history"][0][1]
    # Check the teacher against MuJoCo independently of the learner.
    d = mj.MjData(env.model)
    for goal, q in zip(goals, r.expert(goals), strict=True):
        d.qpos[3:7] = q
        mj.mj_forward(env.model, d)
        np.testing.assert_allclose(d.site("tcp").xpos, goal, atol=1e-8)
    # This out-of-task pose deliberately intersects the tabletop.
    d.qpos[3:7] = r.expert([-0.58, 0.0, 0.735])
    mj.mj_forward(env.model, d)
    assert d.ncon > 0
    for goal, q, run in zip(goals, angles, runs, strict=True):
        env.reset(options={"goal": goal})
        _, reward, terminated, truncated, actual = env.step(q)
        expected = run["after"]
        assert terminated and not truncated and reward == float(expected["ok"])
        assert actual["flags"] == expected["flags"]
        for field in ("error", "peak", "margin", "trace"):
            np.testing.assert_allclose(actual[field], expected[field], atol=0.011, rtol=0)
        for key in ("before", "after"):
            frames = np.asarray(run[key]["trace"])
            np.testing.assert_allclose(frames[0, :2], 0)
            np.testing.assert_allclose(frames[0, 2:9], np.rad2deg(r.HOME[2:]), atol=0.0001)
            assert np.linalg.norm(frames[-1, 9:] - goal * 1000) <= run[key]["error"] + 0.001
    assert sum(run["after"]["ok"] for run in runs) >= 0.99 * len(runs)
    assert sum(run["before"]["ok"] for run in runs) < sum(run["after"]["ok"] for run in runs)
    print(len(runs), "test rollouts verified from exported weights")


if __name__ == "__main__":
    main()
