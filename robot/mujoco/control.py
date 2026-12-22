# /// script
# requires-python = ">=3.11"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Virtual lift checks and causal glass tracking. No hardware commands."""

import argparse
import base64
import json
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path

import mujoco as mj
import numpy as np
from effort import GAIN, HERE, LIMIT, SMALL, derivatives, glass_geometry, sensor

OUTPUT = HERE / "control-data.js"
# IDs only. User-facing labels are in the viewer.
# width in mm, mass in g, friction, jam, background distractor, optical condition
GRIPS = {
    "medium": (35, 120, 0.5, False, False, "normal"),
    "small": (15, 80, 0.5, False, False, "normal"),
    "large": (55, 180, 0.5, False, False, "normal"),
    "empty": (0, 0, 0.5, False, False, "normal"),
    "jam": (0, 0, 0.5, True, False, "normal"),
    "decoy": (0, 0, 0.5, True, True, "normal"),
    "slip": (35, 230, 0.06, False, False, "normal"),
    "dim": (35, 120, 0.5, False, False, "low"),
    "blind": (35, 120, 0.5, False, False, "blind"),
    "blur": (35, 120, 0.5, False, False, "drop"),
}


def png(rgb):
    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data))
        )

    h, w, _ = rgb.shape
    raw = b"".join(b"\x00" + row.tobytes() for row in rgb)
    image = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )
    return base64.b64encode(image).decode()


# Pinhole in the J5 frame (mm). Y points up during the test lift.
H, W = 72, 128
V, U = np.indices((H, W))
forward = np.array([51.0, -5.0, 0.0]) / np.hypot(51, 5)
right = np.cross(forward, [0, 0, 1])
rays = forward + ((U + 0.5 - W / 2) * 2 / W * np.tan(np.deg2rad(50)))[..., None] * right
rays[:, :, 2] = -(V + 0.5 - H / 2) * 2 / H * np.tan(np.deg2rad(34))
EYE = np.array([94.0, 5.0, 0.0])


def box(center, half):
    near = (center - np.array(half) - EYE) / rays
    far = (center + np.array(half) - EYE) / rays
    start = np.minimum(near, far).max(axis=2)
    end = np.maximum(near, far).min(axis=2)
    return np.where((end > start) & (start > 0), start, np.inf)


LOWER = box([145, 0, -8], [13, 10, 4])


def camera(gap, tip_x, center, width, decoy, lift, optics, rng):
    # Ray cast simplified pad and target volumes, closest surface first.
    pads = np.minimum(LOWER, box([tip_x, 0, gap], [5, 10, 4]))
    img = np.full((H, W, 3), 200.0)
    img[np.isfinite(pads)] = [74, 79, 85]
    if width or decoy:
        dist = (
            box([195, -lift, 12], [10, 18, 16])
            if decoy
            else box(center, [10, 18, width / 2])
        )
        img[dist < pads] = [193, 194, 197] if optics == "low" else [46, 132, 147]
    if optics == "blind":
        img[:] = 18
    # Pixel noise and quantization precede detection and recording.
    return np.clip(
        np.round((img + rng.normal(0, 2, img.shape)) / 4) * 4, 0, 255
    ).astype("uint8")


def observe(image):
    if image is None or np.std(image) < 8:
        return None
    # Known empty background and grey pads. No access to depth, masks or object state.
    fg = image.max(axis=2) - image.min(axis=2) > 35
    if fg.sum() < 80:
        return None
    return np.array([U[fg].mean(), V[fg].mean()])


def decide(frames):
    # Four consecutive contact samples at the end of the lift and one anchor before.
    if not all(f["contact"] for f in frames[-4:]):
        return "no_load"
    if any(f["pixel"] is None for f in frames):
        return "unknown"
    if (
        max(np.linalg.norm(np.subtract(f["pixel"], frames[0]["pixel"])) for f in frames)
        > 4
    ):
        return "drift"
    return "confirm"


def grip(key, params):
    width, mass, mu, jam, decoy, optics = params
    obj = ""
    if width:
        obj = f"""
        <body name="item" pos=".145 0 {width / 2000 - 0.004}">
          <joint type="slide" axis="0 1 0"/><joint type="slide" axis="0 0 1"/>
          <geom type="box" size=".010 .018 {width / 2000}" mass="{mass / 1000}"/>
        </body>"""
    m = mj.MjModel.from_xml_string(f"""
    <mujoco>
      <compiler angle="radian"/>
      <option timestep=".001" gravity="0 -9.81 0" integrator="implicitfast" cone="elliptic" impratio="10"/>
      <default><geom friction="{mu} .001 .001" solref=".005 1" condim="3"/></default>
      <worldbody>
        <geom type="box" size=".013 .010 .004" pos=".145 0 -.008"/>
        <body name="finger" pos=".0845 0 .02109">
          <inertial pos=".03 0 0" mass=".035" diaginertia=".0001 .0004 .0004"/>
          <joint type="hinge" axis="0 -1 0" range="{np.deg2rad(32) if jam else 0} 1.048" damping=".025" solreflimit=".004 1"/>
          <geom type="sphere" size=".004" pos=".0605 0 -.02109"/>
        </body>
        <body mocap="true" pos=".145 -.023 0">
          <geom type="box" size=".05 .005 .1" friction=".05 .001 .001"/>
        </body>{obj}
      </worldbody>
    </mujoco>""")
    d = mj.MjData(m)
    d.qpos[0] = np.pi / 3
    rng = np.random.default_rng(3701)
    pixels = np.random.default_rng(2304)
    signal, frames = [], []
    for i in range(3001):
        t = i * 0.001
        u = np.clip((t - 2) / 0.6, 0, 1)
        lift = 0.030 * u * u * (3 - 2 * u)
        # Work in the translating gripper frame. Include the inertial force on the object.
        d.mocap_pos[0, 1] = -0.023 - lift
        m.opt.gravity[1] = -9.81 - (
            0.03 * 6 * (1 - 2 * u) / 0.6**2 if 2 < t < 2.6 else 0
        )
        q, speed = d.qpos[0], d.qvel[0]
        motor = np.clip(
            8 * (np.pi / 3 * max(0, 1 - t / 1.6) - q) - 0.085 * speed, -0.48, 0.48
        )
        drag = 0.025 * np.tanh(speed / 0.04)
        d.qfrc_applied[0] = motor - drag
        mj.mj_step(m, d)
        if i % 10:
            continue
        amps = sensor(motor / SMALL, "noise", rng)
        lever = 0.0605 * np.cos(q) + 0.02109 * np.sin(q)
        gap = 1000 * (0.0605 * np.sin(q) + 0.02109 * (1 - np.cos(q)))
        signal.append((-amps * SMALL + 0.025 * speed + drag) / lever)
        force = max(0, np.mean(signal[-5:]))
        detected = bool(gap > 2 and abs(speed) < 0.15 and force >= 1)
        if i < 2000 or i % 100:
            continue
        center = d.body("item").xpos * 1000 if width else None
        image = (
            None
            if optics == "drop" and i >= 2700
            else camera(
                gap,
                84.5 + lever * 1000,
                center,
                width,
                decoy,
                lift * 1000,
                optics,
                pixels,
            )
        )
        point = observe(image)
        frames.append(
            {
                "t": t,
                "lift": round(lift * 1000, 2),
                "force": round(float(force), 3),
                "contact": detected,
                "pixel": point.round(2).tolist() if point is not None else None,
                "png": png(image) if image is not None else None,
                "height": round(float(center[1] + lift * 1000), 2) if width else None,
            }
        )
    truth = bool(width and min(f["height"] for f in frames[-4:]) > 27)
    return {
        "id": key,
        "frames": frames,
        "truth": truth,
        "motor": all(f["contact"] for f in frames[-4:]),
        "decision": decide(frames),
    }


# Pane offset (positive toward the robot), elevation slope in mm/m, stiffness
# in N/mm, tool mass in g, measurement delay in samples, model error.
WINDOWS = {
    "flat": (0, 0, 1, 338, 2, False),
    "tilt": (0, 4, 1, 338, 2, False),
    "recess": (-2, 0, 1, 338, 2, False),
    "soft": (0, 0, 0.6, 338, 2, False),
    "hard": (0, 0, 1.6, 338, 2, False),
    "bias": (0, 4, 1, 338, 2, True),
    "heavy": (0, 4, 1, 500, 2, False),
    "overload": (3, 0, 1, 500, 2, False),
    "late": (0, 4, 1.6, 338, 12, False),
    "slower": (0, 4, 1.6, 338, 12, False),
    "missing": (-12, 0, 1, 338, 2, False),
}


def path_data(poses):
    geometry = glass_geometry(poses)
    samples = next(c["samples"] for c in poses["cases"] if c["id"] == 2)
    q = np.array(
        [
            [x / 1000 for x in s["base"]] + list(np.deg2rad(s["angles"][:5]))
            for s in samples
        ]
    )
    load = np.array([[s["point"][0], 0, s["point"][1]] for s in samples]) / 1000
    load[:, :2] += q[:, :2]
    return geometry, q, load


def corrected(q, shift):
    # Two-link IK. Keep the elbow branch, height and tool orientation unchanged.
    a, b = q[4:6]
    wrist = 0.38 * np.exp(1j * a) + 0.34 * np.exp(1j * (a + b)) + shift
    cosine = (abs(wrist) ** 2 - 0.38**2 - 0.34**2) / (2 * 0.38 * 0.34)
    if abs(cosine) > 1:
        raise ValueError("Unreachable wrist")
    elbow = -np.arccos(cosine)
    shoulder = np.angle(wrist) - np.angle(0.38 + 0.34 * np.exp(1j * elbow))
    return np.array([shoulder - a, elbow - b, a + b - shoulder - elbow])


def contact_plant(data, params):
    """Shared motor/contact model. Return one causal 20 ms integration step."""
    geometry, q, load = data
    _, gap, tip, _, _, _, _, _, path = geometry
    velocity, acc = derivatives(q)
    _, load_acc = derivatives(load)
    offset, slope, stiffness, mass, _, bias = params
    m = mj.MjModel.from_xml_path(str(HERE / "nano.xml"))
    d = mj.MjData(m)
    wrist = m.body("wrist").id
    rng = np.random.default_rng(4201)
    vz = np.gradient(tip[:, 2], 0.02)
    shift = rate = 0.0
    prev = np.zeros(3)
    prev_speed = np.zeros(3)
    raw = []

    def step(i, now, command, hold=False):
        nonlocal shift, rate, prev, prev_speed
        if hold:
            velocity[i] = acc[i] = load_acc[i] = vz[i] = 0
        # First order velocity servo with finite speed and acceleration.
        speed = np.clip((command - shift) / 0.055, -8, 8)
        prev_rate = rate
        rate += np.clip(speed - rate, -1.6, 1.6)
        shift += 0.02 * rate
        delta = corrected(q[i], shift * 0.001) if shift else np.zeros(3)
        delta_speed = (delta - prev) / 0.02
        d.qpos[:] = q[i]
        d.qpos[4:] += delta
        d.qvel[:] = velocity[i]
        d.qvel[4:] += delta_speed
        d.qacc[:] = acc[i]
        d.qacc[4:] += (delta_speed - prev_speed) / 0.02
        prev, prev_speed = delta, delta_speed
        mj.mj_inverse(m, d)
        moved = d.body("wrist").xpos[[0, 2]] * 1000 - path[i, 4:6]
        assert np.allclose(moved, [-shift, 0], atol=1e-6)
        translation = np.array([-shift * 0.001, 0, 0])
        point = tip[i] + translation

        def torque(at, force):
            result = np.zeros(m.nv)
            mj.mj_applyFT(m, d, force, np.zeros(3), at, wrist, result)
            return result[4:]

        unit = torque(
            load[i] + translation,
            load_acc[i] - m.opt.gravity + np.array([-(rate - prev_rate) * 0.05, 0, 0]),
        )
        drag = np.array([0.055, 0.035, 0.012]) * np.tanh(d.qvel[4:] / 0.03)
        compression = 3 - gap[i] * 1000 + offset + slope * (point[2] - 1.515) - moved[0]
        force = stiffness * max(0, compression)
        reaction = torque(
            point, np.array([force, 0, -0.2 * force * np.tanh(vz[i] / 0.02)])
        )
        baseline = d.qfrc_inverse[4:] + unit * mass * 0.001
        required = baseline + drag * (1.5 if bias else 1) - reaction
        amps = sensor(required / GAIN, "bias" if bias else "noise", rng)
        residual = baseline + drag + (unit * 0.05 if bias else 0) - amps * GAIN
        jac = np.empty((3, m.nv))
        mj.mj_jac(m, d, jac, None, point, wrist)
        raw.append(
            np.linalg.lstsq(
                jac[[0, 2], 4:].T / GAIN[:, None], residual / GAIN, rcond=None
            )[0][0]
        )
        return [
            now,
            force,
            max(0, np.mean(raw[-5:])),
            shift,
            command,
            *np.abs(required / LIMIT),
            *np.rad2deg(delta),
            *amps,
        ]

    return step


def wipe(data, params, closed, gain=4):
    t, gap = data[0][:2]
    delay = params[4]
    step = contact_plant(data, params)
    rows = []
    command = 0.0
    stopped = None
    missing = 0
    for i, now in enumerate(t):
        # Causal command. Only the delayed current-based measurement is available.
        if closed and 2.6 <= now < 17.4 and stopped is None:
            measured = rows[i - delay][2]
            missing = missing + 1 if measured < 0.3 and command >= 3.95 else 0
            if missing >= 10:
                stopped = now
            else:
                command = np.clip(
                    command + 0.02 * np.clip(gain * (3 - measured), -8, 8), -4, 4
                )
        # Do not unwind a negative correction while the pad is still loaded.
        if stopped is not None:
            command = -4
        if now >= 17.4 and gap[i] >= 0.012:
            command = 0.0
        rows.append(step(i, now, command))
    rows = np.array(rows)
    hold = (t >= 2.8) & (t <= 17.2)
    error = np.abs(rows[hold, 1] - 3)
    limits = rows[:, 5:8].max(axis=0)
    assert np.isfinite(rows).all()
    return {
        "mae": float(error.mean()),
        "duty": float(np.mean(error <= 0.5)),
        "peak": float(rows[:, 1].max()),
        "usage": float(limits.max()),
        "axis": int(limits.argmax() + 3),
        "stop": stopped,
        "rows": rows.round(5).tolist(),
    }


def generate(poses):
    grabs = [grip(k, p) for k, p in GRIPS.items()]
    for g in grabs:
        print(g["id"], g["truth"], g["motor"], g["decision"])
    data = path_data(poses)
    windows = []
    for key, p in WINDOWS.items():
        ref = wipe(data, p, False)
        loop = wipe(data, p, True, 2.4 if key == "slower" else 4)
        print(
            key,
            *(
                round(r[k], 3)
                for r in [ref, loop]
                for k in ["mae", "duty", "peak", "usage"]
            ),
            loop["stop"],
        )
        windows.append({"id": key, "ref": ref, "loop": loop})
    # Test the decisions against the simulator state, never fed into the classifier.
    by_id = {g["id"]: g for g in grabs}
    for key in ("medium", "small", "large"):
        assert by_id[key]["truth"] and by_id[key]["decision"] == "confirm"
    for key in ("jam", "decoy"):
        assert by_id[key]["motor"] and not by_id[key]["truth"]
    assert by_id["decoy"]["decision"] == "drift"
    assert not by_id["slip"]["truth"]
    for key in ("dim", "blind", "blur"):
        assert by_id[key]["truth"] and by_id[key]["decision"] == "unknown"
    assert not any(g["decision"] == "confirm" and not g["truth"] for g in grabs)
    cases = {w["id"]: w for w in windows}
    for key in ("tilt", "recess", "soft", "hard", "bias", "heavy"):
        w = cases[key]
        assert w["loop"]["mae"] < w["ref"]["mae"] and w["loop"]["duty"] > 0.9
    for w in windows:
        ref = np.array(w["ref"]["rows"])
        loop = np.array(w["loop"]["rows"])
        # The command never leaves ±4 mm. The servo may overshoot it by its own lag, 0.03 mm in the oscillating case.
        assert np.all(ref[:, 3] == 0) and np.max(np.abs(loop[:, 4])) <= 4
        assert np.max(np.abs(loop[:, 3])) <= 4.05
        assert np.max(np.abs(np.diff(loop[:, 3]))) <= 0.1601
        np.testing.assert_array_equal(ref[:130], loop[:130])
        if w["id"] != "missing":
            assert w["loop"]["stop"] is None
        assert abs(loop[-1, 3]) < 0.001 and loop[-1, 1] == 0
    assert max(r[1] for r in cases["tilt"]["loop"]["rows"][870:]) < 3.5
    assert cases["overload"]["loop"]["usage"] > 1
    assert cases["late"]["ref"] == cases["slower"]["ref"]
    assert cases["slower"]["loop"]["mae"] < cases["late"]["loop"]["mae"]
    assert cases["missing"]["loop"]["stop"] is not None
    assert cases["flat"]["loop"]["mae"] < 0.05
    return {"grabs": grabs, "windows": windows}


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
        "const controlData = "
        + json.dumps(data, separators=(",", ":"), allow_nan=False)
        + ";\n"
    )
    if args.write:
        OUTPUT.write_text(body)
    else:
        assert OUTPUT.read_text() == body, "Rebuild reference with --write"
