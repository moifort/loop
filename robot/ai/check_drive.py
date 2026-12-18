# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "gymnasium==1.4.0", "torch==2.16.0"]
# ///
"""Exercise independent wheel dynamics and reproduce held-out scores in MuJoCo."""

import json
import math

import drive
import numpy as np
from gymnasium.utils.env_checker import check_env


def main():
    report = json.loads(
        (drive.HERE / "drive-data.js").read_text().split(" = ", 1)[1].strip().removesuffix(";")
    )
    env = drive.Room()
    check_env(env, skip_render_check=True)
    assert env.model.nu == 4 and env.model.nq == 7
    assert np.isclose(drive.MASS, 20.024)
    assert np.isclose(report["iz"], drive.IZ)
    assert report["seeds"] == drive.SEEDS
    assert report["history"][-1][1] < report["history"][0][1]
    assert len(report["cases"]) == 48
    for target, signs, axis in [
        ([1, 0, 0], [1, 1, 1, 1], 0),
        ([0, 1, 0], [-1, 1, 1, -1], 1),
        ([0, 0, 1], [-1, 1, -1, 1], 2),
    ]:
        env.reset(options={"start": [0, 0, 0], "goal": target, "floor": 0})
        env.step(np.array(signs, dtype=float) * 3)
        assert env.data.qvel[axis] > 0
        np.testing.assert_allclose(np.delete(env.data.qvel[:3], axis), 0, atol=1e-10)
    env.reset(options={"start": [2.17499, 0, 0], "goal": [0, 0, 0], "floor": 0})
    _, reward, terminated, _, info = env.step(np.full(4, 3.0))
    assert terminated and not reward and info["reason"] == "wall"
    tests = drive.cases(np.random.default_rng(drive.SEEDS["test"]), 48)
    for mode in ["after", "before"]:
        weights = list(map(np.array, report[mode]))
        success = 0
        for test, case in zip(tests, report["cases"], strict=True):
            assert all(case[k] == v for k, v in test.items())
            result = drive.rollout(env, test, weights)
            for key, value in result.items():
                if isinstance(value, str):
                    assert case[mode][key] == value
                else:
                    assert math.isclose(value, case[mode][key], abs_tol=1e-7)
            success += result["ok"]
        print(mode, success, "of", len(tests), flush=True)
        if mode == "after":
            assert success == len(tests)


if __name__ == "__main__":
    main()
