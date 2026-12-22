# /// script
# requires-python = ">=3.11"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Offline V03/V04 sensitivity study. No commands or real servo telemetry."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import mujoco as mj
import numpy as np

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "effort-data.js"
# Nominal torque divided by nominal current is only a scale for synthetic signals.
SMALL = 0.980665 / 0.9
LARGE = 66.7 * 0.0980665 / 3.77
GAIN = np.array([LARGE * 2 * 0.9, LARGE, SMALL])
LIMIT = GAIN * [3.77, 3.77, 0.9]
MODES = ["ideal", "noise", "bias"]


def sensor(amps, mode, rng):
    if mode == "ideal":
        return amps
    if mode == "bias":
        amps = amps * 1.05
    return np.round((amps + rng.normal(0, 0.012, np.shape(amps))) / 0.005) * 0.005


def jaw(width, soft, jam, mode):
    # A single equivalent hinge. Positive q opens the jaw. The pad centre
    # follows the 145 mm reference tip around the 84.5 mm pivot.
    reach, offset = 0.0605, 0.02109
    lower = np.deg2rad(32) if jam else 0
    object_geom = ""
    if width:
        ref = ".022 1" if soft else ".005 1"
        object_geom = f'<geom type="plane" size=".1 .1 .01" pos="0 0 {width / 1000}" priority="1" solref="{ref}" solimp=".5 .5 .001" condim="1"/>'
    model = mj.MjModel.from_xml_string(f"""
    <mujoco>
      <compiler angle="radian"/>
      <option timestep=".001" gravity="0 0 0" integrator="implicitfast"/>
      <worldbody>{object_geom}
        <body pos="0 0 {offset + 0.004}">
          <inertial pos=".03 0 0" mass=".035" diaginertia=".0001 .0004 .0004"/>
          <joint type="hinge" axis="0 -1 0" range="{lower} 1.048" damping=".025" solreflimit=".004 1"/>
          <geom type="sphere" size=".004" pos="{reach} 0 {-offset}" condim="1"/>
        </body>
      </worldbody>
    </mujoco>""")
    d = mj.MjData(model)
    d.qpos[0] = np.pi / 3
    rng = np.random.default_rng(3701)
    contact = np.zeros(6)
    signal, rows = [], []
    for i in range(4001):
        t = i * 0.001
        target = np.pi / 3 * np.clip(max(1 - t / 1.6, (t - 2.3) / 1.6), 0, 1)
        q, speed = d.qpos[0], d.qvel[0]
        motor = np.clip(8 * (target - q) - 0.085 * speed, -0.48, 0.48)
        drag = (0.06 if mode == "bias" else 0.025) * np.tanh(speed / 0.04)
        d.qfrc_applied[0] = motor - drag
        mj.mj_step(model, d)
        force = 0.0
        for j in range(d.ncon):
            mj.mj_contactForce(model, d, j, contact)
            force += contact[0]
        if i % 10:
            continue
        amps = sensor(motor / SMALL, mode, rng)
        gap = reach * np.sin(q) + offset * (1 - np.cos(q))
        lever = reach * np.cos(q) + offset * np.sin(q)
        # Motor effort is only informative near steady clamping.
        torque = -amps * SMALL + 0.025 * speed + 0.025 * np.tanh(speed / 0.04)
        signal.append(torque / lever)
        estimate = max(0, np.mean(signal[-5:]))
        detected = gap > 0.002 and abs(speed) < 0.15 and np.round(estimate, 4) >= 1
        rows.append(
            [
                t,
                force,
                estimate if detected else 0.0,
                int(detected),
                amps,
                gap * 1000,
                np.rad2deg(q),
                np.rad2deg(speed),
                np.rad2deg(target),
            ]
        )
    a = np.array(rows)
    hold = (a[:, 0] >= 1.95) & (a[:, 0] <= 2.25)
    assert a[:, 1].max() > 0 if width else a[:, 1].max() == 0
    if width:
        # Opening the servo command does not immediately unload the pad.
        assert a[230, 1] > 1 and a[230, 3] == 1
        assert a[-1, 1] == 0 and a[-1, 3] == 0
    return report("v03", mode, {"width": width, "soft": soft, "jam": jam}, a, hold)


def derivatives(a):
    speed = np.gradient(a, 0.02, axis=0, edge_order=2)
    return speed, np.gradient(speed, 0.02, axis=0, edge_order=2)


def glass_geometry(poses):
    model = mj.MjModel.from_xml_path(str(HERE / "nano.xml"))
    d = mj.MjData(model)
    samples = next(r["samples"] for r in poses["cases"] if r["id"] == 2)
    t = np.array([s["ms"] for s in samples]) / 1000
    np.testing.assert_allclose(np.diff(t), 0.02)
    q = np.array(
        [
            [x / 1000 for x in s["base"]] + list(np.deg2rad(s["angles"][:5]))
            for s in samples
        ]
    )
    assert np.all(q[:, 2:4] == 0)
    v, acc = derivatives(q)
    tip = np.array([s["glass"]["tip"] for s in samples]) / 1000
    gap = tip[:, 0] - np.array([s["glass"]["plane"] for s in samples]) / 1000
    assert min(gap) > -1e-6 and np.isclose(gap.max(), 0.035)
    load = np.array([[s["point"][0], 0, s["point"][1]] for s in samples]) / 1000
    load[:, :2] += q[:, :2]
    _, load_acc = derivatives(load)
    wrist = model.body("wrist").id
    baseline, payload, jac, path = [], [], [], []
    reaction = []
    for i, sample in enumerate(samples):
        d.qpos[:] = q[i]
        d.qvel[:] = v[i]
        d.qacc[:] = acc[i]
        mj.mj_inverse(model, d)
        baseline.append(d.qfrc_inverse[4:].copy())

        def project(point, force):
            result = np.zeros(model.nv)
            mj.mj_applyFT(model, d, force, np.zeros(3), point, wrist, result)
            return result[4:]

        payload.append(project(load[i], load_acc[i] - model.opt.gravity))
        matrix = np.empty((3, model.nv))
        mj.mj_jac(model, d, matrix, None, tip[i], wrist)
        jac.append(matrix[[0, 2], 4:].T)
        reaction.append(
            np.column_stack([project(tip[i], f) for f in np.eye(3)[[0, 2]]])
        )
        np.testing.assert_allclose(jac[-1], reaction[-1], atol=1e-9)
        assert np.linalg.matrix_rank(jac[-1]) == 2
        path.append(
            [
                mm
                for b in ["upper_arm", "lower_arm", "wrist"]
                for mm in d.body(b).xpos[[0, 2]] * 1000
            ]
            + list(tip[i, [0, 2]] * 1000)
        )
        d.qvel[:] = 0
        d.qacc[:] = 0
        mj.mj_inverse(model, d)
        np.testing.assert_allclose(
            abs(d.qfrc_inverse[4:] + project(load[i], -model.opt.gravity * 0.5)),
            sample["gravity"][2:],
            atol=1e-7,
        )
    return (
        t,
        gap,
        tip,
        v[:, 4:],
        np.array(baseline),
        np.array(payload),
        np.array(jac),
        np.array(reaction),
        np.array(path),
    )


def glass(geometry, mass, pad, mode):
    t, gap, tip, v, base, unit, jac, reaction, path = geometry
    # Prescribed path and a linear pad. No closed-loop force controller.
    force = 1000 * np.maximum(0, pad * 0.001 - gap)
    slip = np.tanh(np.gradient(tip[:, 2], 0.02) / 0.02)
    applied = np.column_stack((force, -0.2 * force * slip))
    drag = np.array([0.055, 0.035, 0.012]) * np.tanh(v / 0.03)
    required = (
        base
        + unit * (mass / 1000)
        + drag * (1.5 if mode == "bias" else 1)
        - np.einsum("ijk,ik->ij", reaction, applied)
    )
    amps = sensor(required / GAIN, mode, np.random.default_rng(4201))
    # Estimate normal force and simultaneous vertical friction. The estimator
    # has no access to the actual pad thickness, force, or friction coefficient.
    expected = base + unit * ((mass + (50 if mode == "bias" else 0)) / 1000) + drag
    residual = expected - amps * GAIN
    estimate = np.einsum(
        "ijk,ik->ij", np.linalg.pinv(jac / GAIN[None, :, None]), residual / GAIN
    )[:, 0]
    smooth = np.convolve(
        np.pad(estimate, (4, 0), mode="edge"), np.ones(5) / 5, mode="valid"
    )
    est = np.maximum(0, smooth)
    usage = np.max(np.abs(required) / LIMIT, axis=1)
    a = np.column_stack(
        (t, force, est, np.round(est, 4) >= 1, amps, usage, tip[:, 2] * 1000)
    )
    hold = (t >= 2.8) & (t <= 17.2)
    axis = 3 + int(np.argmax(np.max(np.abs(required) / LIMIT, axis=0)))
    return report("v04", mode, {"mass": mass, "pad": pad, "axis": axis}, a, hold), path


def report(sensor_id, mode, params, a, hold):
    assert np.isfinite(a).all()
    target = a[:, 1] > 0.1
    found = a[:, 3] > 0
    first = lambda mask: float(a[mask, 0][0]) if mask.any() else None
    diff = np.abs(a[hold, 1] - a[hold, 2])
    return dict(
        sensor=sensor_id,
        mode=mode,
        **params,
        actual=float(a[hold, 1].mean()),
        estimated=float(a[hold, 2].mean()),
        mae=float(diff.mean()),
        peak=float(diff.max()),
        onset=first(target),
        alarm=first(found),
        duty=float(found[hold].mean()),
        detected=bool(found[hold].mean() >= 0.9),
        expected=bool(target[hold].mean() > 0.5),
        usage=float(a[:, 7].max()) if sensor_id == "v04" else None,
        rows=np.round(a, 4).tolist(),
    )


def generate(poses):
    geometry = glass_geometry(poses)
    runs = []
    for mode in MODES:
        for width, soft, jam in [(0, False, False), (0, False, True)] + [
            (w, s, False) for w in [15, 35, 55] for s in [False, True]
        ]:
            runs.append(jaw(width, soft, jam, mode))
        for mass in (200, 338, 500):
            for pad in (0, 1, 3, 6):
                result, path = glass(geometry, mass, pad, mode)
                runs.append(result)
    # Exact calibration and known loads must reconstruct steady contact.
    for r in runs:
        if r["mode"] == "ideal" and not r.get("jam"):
            assert r["mae"] < 0.001
        if r["sensor"] == "v03":
            assert r["detected"] == (r["width"] > 0 or r["jam"])
            if not r["width"] and not r["jam"]:
                assert r["alarm"] is None
        else:
            assert r["expected"] == bool(r["pad"])
            if r["pad"] >= 3:
                assert r["detected"]
            if r["pad"] == 0:
                assert not r["detected"]
            if r["mass"] == 500 and r["pad"] == 6:
                assert r["usage"] > 1
        print(
            r["sensor"],
            r["mode"],
            r.get("width", r.get("mass")),
            r.get("soft", r.get("pad")),
            *(
                round(r[k] or 0, 3)
                for k in ["actual", "estimated", "mae", "peak", "usage"]
            ),
            r["detected"],
        )
    return {"runs": runs, "path": np.round(path, 2).tolist()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--poses", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        file = args.poses or Path(tmp) / "poses.json"
        if not args.poses:
            subprocess.run(["node", str(HERE / "poses.cjs"), str(file)], check=True)
        data = generate(json.loads(file.read_text()))
    body = (
        "const effortData = "
        + json.dumps(data, separators=(",", ":"), allow_nan=False)
        + ";\n"
    )
    if args.write:
        OUTPUT.write_text(body)
    else:
        assert OUTPUT.read_text() == body, "Rebuild the reference runs with --write"
