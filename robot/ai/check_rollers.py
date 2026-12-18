# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "gymnasium==1.4.0", "torch==2.16.0"]
# ///
"""Check mechanical invariants, the published traces and the simulation step."""

import json

import numpy as np
import rollers as rig

import mujoco as mj


def main():
    report = json.loads((rig.HERE / "rollers-data.js").read_text().split(" = ", 1)[1].strip()[:-1])
    model = mj.MjModel.from_xml_path(str(rig.HERE / "rollers.xml"))
    assert (model.nq, model.nv, model.nu) == (51, 50, 4)
    assert np.isclose(model.body_mass.sum(), 20.024)
    assert (rig.HERE / "rollers.xml").read_text().strip() == rig.scene("low").strip()
    for i in range(4):
        assert np.isclose(model.body_subtreemass[model.body(f"hub{i}").id], 0.207)
        for j in range(10):
            b = model.body(f"r{i}_{j}")
            assert b.jntnum[0] == 1
            assert np.isclose(np.linalg.norm(b.pos), rig.RING)
    for sign in (-1, 1):
        for fraction in (0.0, 0.5, 0.9, 1.0):
            expected = sign * min(rig.LIMIT, rig.STALL * (1 - fraction))
            assert np.isclose(rig.motor(sign * rig.SPEED * fraction, sign * 100), expected)
    assert len(report["tests"]) == len(rig.TESTS)
    weights = list(map(np.array, report["weights"]))
    for test in report["tests"]:
        for key in ["before", "after"]:
            r = test[key]
            f = np.array(r["frames"])
            assert f.shape == (round(r["seconds"] / rig.PERIOD) + 1, 64)
            assert np.isfinite(f).all() and r["torque"] <= rig.LIMIT
            np.testing.assert_allclose(np.linalg.norm(f[:, 3:7], axis=1), 1, atol=0.00002)
            np.testing.assert_allclose(f[0, 55:59].sum(), 20.024 * 9.81, rtol=0.02)
            assert np.all((0 <= f[:, 60:64]) & (f[:, 60:64] <= 10))
            if r["reason"] == "ok":
                assert r["rpm"] <= 45
                if test["name"] == "brake":
                    assert 0 < r["stop"] < 100
                else:
                    assert r["mm"] <= 50 and r["angle"] <= 3
        if test["name"] == "side":
            q = f[:, 7:51].reshape(len(f), 4, 11)
            assert np.all(np.ptp(q[:, :, 1:], axis=0) > 1.0)
        if test["name"] not in ("turn", "low", "high", "brake"):
            continue
        for dt in [rig.DT, rig.DT / 2]:
            m = mj.MjModel.from_xml_string(rig.scene(test["surface"], dt))
            result = rig.run(
                m, test["start"], test["goal"], weights, test["name"] == "brake", phase=0.126
            )
            print(
                test["name"],
                dt,
                result["reason"],
                "rpm",
                round(result["rpm"], 2),
                "mm",
                round(result["stop" if test["name"] == "brake" else "mm"], 2),
                flush=True,
            )
            reference = (test if dt == rig.DT else test["fine"])["after"]
            assert result["reason"] == reference["reason"]
            np.testing.assert_allclose(result["frames"], reference["frames"], atol=1e-4)


if __name__ == "__main__":
    main()
