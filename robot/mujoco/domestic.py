# /// script
# requires-python = ">=3.11"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Guarded contact and free-body household transport trials. Simulation only."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import mujoco as mj
import numpy as np
from control import (
    EYE,
    WINDOWS,
    H,
    W,
    contact_plant,
    decide,
    observe,
    path_data,
    png,
    rays,
    wipe,
)
from effort import HERE, LIMIT, SMALL, sensor
from grip_upgrade import LOOKBACK, align, track

OUTPUT = HERE / "domestic-data.js"
PANES = {
    key: WINDOWS[key]
    for key in [
        "overload",
        "heavy",
        "flat",
        "tilt",
        "recess",
        "soft",
        "hard",
        "bias",
        "late",
        "missing",
    ]
}
PANES.update(
    {
        "lighter": (3, 0, 1, 338, 2, False),
        "hardNear": (3, 0, 1.6, 338, 2, False),
        "early": (8, 0, 1.6, 338, 2, False),
        "dropout": WINDOWS["flat"],
    }
)
DT = 0.02
PAUSE = 260
START = 130
GO = START + PAUSE
END = 870 + PAUSE


def plan(data, mass):
    # Bound the planned motor demand for the assumed load and the upper
    # edge of the force band, considering both directions of sliding.
    (_, _, _, v, base, unit, _, reaction, _), _, _ = data
    load = base + unit * mass * 0.001 + np.tanh(v / 0.03) * [0.055, 0.035, 0.012]
    return float(
        max(
            np.max(np.abs((load - reaction @ np.array([n, f])) / LIMIT))
            for n, f in [(0, 0), (3.5, 0.7), (3.5, -0.7)]
        )
    )


def expand(data):
    g, q, load = data
    indices = np.insert(np.arange(len(q)), START, np.full(PAUSE, START))
    return (tuple(a[indices] for a in g), q[indices], load[indices])


def guarded(data, params, key):
    _, _, _, mass, delay, _ = params
    prediction = plan(data, mass)
    result = {
        "id": key,
        "mass": mass,
        "forecast": prediction,
        "status": "done",
        "event": None,
    }
    baseline = wipe(data, params, True)
    result.update(
        oldPeak=baseline["peak"],
        oldUsage=baseline["usage"],
        old=[[r[0], r[1], max(r[5:8])] for r in baseline["rows"][::2]],
    )
    if prediction > 0.95 or delay > 4:
        return {
            **result,
            "status": "load" if prediction > 0.95 else "delay",
            "rows": [],
        }
    motion = expand(data)
    step = contact_plant(motion, params)
    rows = []
    command = 0.0
    stable = 0
    missing = 0
    for i in range(len(motion[1])):
        now = i * DT
        gap = motion[0][1][i] * 1000
        # The controller receives delayed current readings, never reference forces.
        sample = rows[i - delay] if i >= delay else None
        force = sample[2] if sample else 0
        amps = sample[5] if sample else 0
        if result["event"] is None:
            reason = None
            if not np.isfinite(force) or not np.isfinite(amps):
                reason = "lost"
            elif amps > 0.95 or force > 4.2:
                reason = "limit"
            elif i < START and force > 0.55:
                reason = "early"
            if reason is None and START <= i < END:
                stable = stable + 1 if 2.6 <= force <= 3.4 else 0
                missing = (
                    missing + 1 if force < 0.3 and (command >= 3.45 or i >= GO) else 0
                )
                if missing >= 10:
                    reason = "absent"
                elif i == GO and stable < 15:
                    reason = "unstable"
            if reason:
                result.update(status=reason, event=round(now, 2))
                # Freeze the reference at the current pose before withdrawing.
                # This is an ideal path hold, not a model of emergency braking.
                for array in [*motion[0], motion[1], motion[2]]:
                    array[i:] = array[i]
        if result["event"] is not None:
            command = -15.0
            phase = 4
        elif i < START:
            # Finish 9 mm short of the nominal trajectory before probing.
            u = min(1.0, i / 115)
            command = -9 * u * u * (3 - 2 * u)
            phase = 0
        elif i < END:
            phase = 1 if i < GO else 2
            limit = 3.0 if i < GO else 8.0
            command = np.clip(
                command + DT * np.clip(4 * (3 - force), -limit, limit), -10, 3.5
            )
        else:
            phase = 3
            if gap >= 12:
                command = 0.0
        row = step(i, now, command, hold=phase == 4)
        ratio = float(np.max(np.abs(row[11:14]) / np.array([3.77, 3.77, 0.9])))
        # Fault injection upstream of the delayed observation queue.
        if key == "dropout" and now >= 6.16:
            row[2] = ratio = np.nan
        rows.append([now, row[1], row[2], row[3], max(row[5:8]), ratio, phase])
        if phase == 4 and now - result["event"] >= 3:
            break
    arr = np.array(rows)
    hold = arr[GO + 10 : END - 9, 1]
    result.update(
        rows=arr.round(5).tolist(),
        peak=float(arr[:, 1].max()),
        usage=float(arr[:, 4].max()),
        duty=float(np.mean(abs(hold - 3) <= 0.5))
        if result["status"] == "done"
        else None,
    )
    if result["status"] == "lost":
        for row in result["rows"]:
            if not np.isfinite(row[2]):
                row[2] = row[5] = None
    return result


# Approximate bounding solids, dimensions X,Y,Z (mm), assumed mass (g), friction, RGB.
ITEMS = {
    "sponge": ("box", (65, 95, 32), 35, 0.65, (240, 186, 52)),
    "soap": ("box", (50, 78, 26), 95, 0.28, (108, 177, 223)),
    "remote": ("box", (44, 155, 20), 120, 0.42, (55, 57, 59)),
    "carton": ("box", (48, 102, 40), 210, 0.42, (191, 68, 34)),
    "spice": ("cylinder", (41, 90, 41), 110, 0.42, (181, 91, 36)),
    "bottle": ("cylinder", (54, 150, 54), 300, 0.32, (88, 150, 186)),
    "cup": ("cylinder", (58, 62, 58), 150, 0.35, (220, 75, 63)),
    "mug": ("cylinder", (82, 100, 82), 400, 0.4, (63, 129, 103)),
}
VARIANTS = {"dry": (0, 1), "small": (4, 1), "offset": (8, 1), "slick": (0, 0.25)}
VECTORS = np.ascontiguousarray(rays.reshape(-1))


def image(m, d, rng):
    # All poses, rotations and occlusions come from the simulated geoms.
    ids = np.empty(W * H, dtype=np.int32)
    dist = np.empty(W * H)
    # The wrist camera follows the palm, including the roll used on handles.
    basis = d.body("palm").xmat.reshape(3, 3)
    directions = VECTORS
    if not np.array_equal(basis, np.eye(3)):
        directions = np.ascontiguousarray((VECTORS.reshape(-1, 3) @ basis.T).ravel())
    mj.mj_multiRay(
        m,
        d,
        d.body("palm").xpos + (basis @ EYE) * 0.001,
        directions,
        None,
        True,
        -1,
        ids,
        dist,
        None,
        W * H,
        0.35,
    )
    rgb = m.geom_rgba[ids, :3] * 255.0
    rgb[ids < 0] = 200
    rgb = rgb.reshape(H, W, 3) + rng.normal(0, 2, (H, W, 3))
    return np.clip(np.round(rgb / 4) * 4, 0, 255).astype("uint8")


def ramp(t, duration, length):
    u = np.clip(t / duration, 0, 1)
    return length * u * u * (3 - 2 * u), length * 6 * u * (1 - u) / duration


def outline(d, geom, kind, half, view="default"):
    """Orthographic outline from the simulated position and orientation."""
    if kind == "box":
        local = (
            np.array([[a, b, c] for a in [-1, 1] for b in [-1, 1] for c in [-1, 1]])
            * half
        )
    elif kind == "cylinder":
        local = np.array(
            [
                [np.cos(a) * half[0], np.sin(a) * half[0], z]
                for a in np.arange(32) * np.pi / 16
                for z in (-half[1], half[1])
            ]
        )
    else:
        local = (
            np.array(
                [
                    [np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)]
                    for a in np.linspace(0, np.pi, 10)
                    for b in np.arange(16) * np.pi / 8
                ]
            )
            * half[0]
        )
    points = local @ d.geom_xmat[geom].reshape(3, 3).T + d.geom_xpos[geom]
    x, y, z = points.T
    if view == "cloth":
        points = np.column_stack((x - 0.145, z))
    elif view == "handle":
        points = np.column_stack((0.44 * (x - 0.145) + 0.898 * z, y))
    else:
        points = np.column_stack(((x - 0.145) * 0.94 + z * 0.341, y))
    coords = sorted(set(map(tuple, np.round(points * 1000, 1))))

    def edge(seq):
        chain = []
        for p in seq:
            while len(chain) >= 2:
                a, b = chain[-2:]
                if (b[0] - a[0]) * (p[1] - a[1]) > (b[1] - a[1]) * (p[0] - a[0]):
                    break
                chain.pop()
            chain.append(p)
        return chain[:-1]

    return edge(coords) + edge(coords[::-1])


def palm_xml(lift_axis="0 1 0"):
    return f"""      <body name="palm">
        <joint type="slide" axis="1 0 0" armature="1000"/>
        <joint type="slide" axis="{lift_axis}" armature="1000"/>
        <geom name="fixed" type="box" size=".013 .010 .004" pos=".145 0 -.008"/>
        <body name="finger" pos=".0845 0 .02109">
          <inertial pos=".03 0 0" mass=".035" diaginertia=".0001 .0004 .0004"/>
          <joint type="hinge" axis="0 -1 0" range="0 1.048" damping=".025" solreflimit=".004 1"/>
          <geom name="moving" type="sphere" size=".004" pos=".0605 0 -.02109"/>
        </body>
      </body>
"""


def jaw_step(m, d, t, i, rng, signal, *, closing_limit=0.48, contact_arm=0.0605, motor_log=None):
    q, speed = d.qpos[2], d.qvel[2]
    motor = np.clip(
        8 * (np.pi / 3 * max(0, 1 - t / 1.6) - q) - 0.085 * speed, -closing_limit, 0.48
    )
    drag = 0.025 * np.tanh(speed / 0.04)
    if motor_log is not None:
        motor_log.append(float(motor))
    d.qfrc_applied[2] = motor - drag
    mj.mj_step(m, d)
    if i % 10:
        return None
    amps = sensor(motor / SMALL, "noise", rng)
    pivot = m.body("finger").pos[2]
    lever = contact_arm * np.cos(q) + pivot * np.sin(q)
    gap = 1000 * (contact_arm * np.sin(q) + pivot * (1 - np.cos(q)))
    signal.append((-amps * SMALL + 0.025 * speed + drag) / lever)
    force = max(0, np.mean(signal[-5:]))
    detected = bool(gap > 2 and abs(speed) < 0.15 and force >= 1)
    return force, detected


def transport(
    key,
    variant,
    *,
    center=False,
    pad=1.0,
    contours=False,
    seed=2304,
    setup=None,
    specimen=None,
    calibration=0,
):
    shape, (x, h, w), mass, friction, color = specimen or ITEMS[key]
    offset, factor = setup or VARIANTS[variant]
    mu = friction * factor
    opening = 1000 * (0.0605 * np.sin(np.pi / 3) + 0.02109 * (1 - np.cos(np.pi / 3)))
    result = {
        "id": key,
        "variant": variant,
        "shape": shape,
        "size": [x, h, w],
        "mass": mass,
        "mu": mu,
        "color": color,
        "opening": round(float(opening), 1),
    }
    if w + 2 > opening:
        return {**result, "status": "wide", "frames": []}
    geom = (
        f'type="box" size="{x / 2000} {h / 2000} {w / 2000}"'
        if shape == "box"
        else f'type="cylinder" size="{w / 2000} {h / 2000}" quat="1 -1 0 0"'
    )
    rgb = " ".join(str(v / 255) for v in color)
    # The palm is prescribed at each step. The item has all six degrees of freedom.
    m = mj.MjModel.from_xml_string(f"""
    <mujoco>
    <compiler angle="radian"/>
    <option timestep=".001" gravity="0 -9.81 0" integrator="implicitfast" cone="elliptic" impratio="10"/>
    <default><geom friction="{mu} .001 .001" solref=".005 1" condim="4" rgba=".3 .32 .34 1"/></default>
    <worldbody>
      <geom name="table" type="box" size=".4 .01 .4" pos=".2 {-h / 2000 - 0.01} 0" rgba=".72 .72 .72 1" friction=".4 .001 .001"/>
{palm_xml()}      <body name="item" pos="{0.145 + offset / 1000} 0 {w / 2000 - 0.004}">
        <freejoint/>
        <geom name="target" {geom} mass="{mass / 1000}" rgba="{rgb} 1"/>
      </body>
    </worldbody></mujoco>""")
    d = mj.MjData(m)
    d.qpos[2] = np.pi / 3
    rng = np.random.default_rng(3701)
    pixels = np.random.default_rng(seed)
    signal, frames = [], []
    decision = None
    obj = m.geom("target").id
    pads = {m.geom(k).id for k in ["fixed", "moving"]}
    correction = 0
    if pad != 1:
        # Keep the object/table pair and the original jaw clearance unchanged.
        for k in pads:
            m.geom_friction[k, 0] = min(1.0, mu * pad)
    if center and shape == "cylinder":
        # Observe before insertion. The transport model starts after alignment.
        preview = mj.MjData(m)
        preview.qpos[:] = d.qpos
        preview.qpos[0] = -LOOKBACK / 1000
        mj.mj_forward(m, preview)
        shot = image(m, preview, np.random.default_rng(seed + 11))
        estimate = align(shot, h, w + calibration)
        result["align"] = estimate
        result["preview"] = png(shot)
        if estimate is None:
            return {**result, "status": "uncertain", "frames": []}
        correction = estimate
    if center or contours or pad != 1:
        result.update(
            correction=correction, padMu=float(m.geom_friction[m.geom("fixed").id, 0])
        )
    anchor = 0.0
    if contours and shape == "box":
        preview = mj.MjData(m)
        preview.qpos[:] = d.qpos
        preview.qpos[0] = -LOOKBACK / 1000
        mj.mj_forward(m, preview)
        shot = image(m, preview, np.random.default_rng(seed + 11))
        if observe(shot) is None:
            anchor = max(0.0, h / 2 - 26)
            result["anchor"] = anchor
    for i in range(4601):
        t = i * 0.001
        lift, vy = ramp(t - 2, 0.6, 0.03)
        travel, vx = ramp(t - 3, 1, 0.10) if decision == "confirm" else (0.0, 0.0)
        d.qpos[:2] = travel + correction * 0.001, lift - anchor * 0.001
        d.qvel[:2] = vx, vy
        reading = jaw_step(m, d, t, i, rng, signal)
        if reading is None:
            continue
        force, detected = reading
        if i < 2000 or i % 100:
            continue
        target = d.body("item")
        rgb = image(m, d, pixels)
        point, method = track(rgb) if contours else (observe(rgb), "color")
        touched = set()
        for c in d.contact:
            if obj in c.geom:
                touched.update(c.geom)
        xyz = target.xpos * 1000
        angle = 2 * np.rad2deg(np.arccos(np.clip(abs(target.xquat[0]), 0, 1)))
        frames.append(
            {
                "t": round(t - 2, 2),
                "lift": round(float(lift * 1000), 2),
                "travel": round(float(travel * 1000), 2),
                "contact": detected,
                "force": round(float(force), 3),
                "height": round(float(xyz[1]), 2),
                "progress": round(float(xyz[0] - 145 - offset), 2),
                "rotation": round(float(angle), 2),
                "held": pads.issubset(touched),
                "outlines": [
                    outline(d, k, kind, m.geom_size[k])
                    for k, kind in (
                        (m.geom("fixed").id, "box"),
                        (obj, shape),
                        (m.geom("moving").id, "sphere"),
                    )
                ],
                "pixel": point.round(2).tolist() if point is not None else None,
                "png": png(rgb) if i in (2000, 2500, 3000, 3500, 4000, 4600) else None,
            }
        )
        if contours:
            frames[-1]["method"] = method
        if i == 3000:
            decision = decide(frames)
            if contours and len({f["method"] for f in frames}) > 1:
                decision = "unknown"
            if decision != "confirm":
                break
    lifted = all(f["height"] >= 27 and f["held"] for f in frames[7:11])
    delivered = decision == "confirm" and all(
        f["height"] >= 27 and f["held"] and abs(f["progress"] - f["travel"]) <= 5
        for f in frames[10:]
    )
    status = (
        "held"
        if delivered
        else "fall"
        if decision == "confirm"
        else "unknown"
        if lifted
        else "slip"
    )
    return {
        **result,
        "decision": decision,
        "lifted": lifted,
        "status": status,
        "frames": frames,
    }


def generate(poses):
    data = path_data(poses)
    panes = [guarded(data, p, key) for key, p in PANES.items()]
    for p in panes:
        print(p["id"], p["status"], p.get("peak"), p.get("usage"), flush=True)
        if p["status"] in ("load", "delay"):
            assert not p["rows"]
            continue
        assert p["usage"] < 0.95 and p["rows"][-1][1] == 0
        if p["status"] == "done":
            assert p["duty"] > 0.9 and p["peak"] < 3.6
            assert all(2.6 <= r[2] <= 3.4 for r in p["rows"][GO - 16 : GO - 1])
        else:
            assert p["event"] is not None and p["rows"][-1][6] == 4
            assert not any(row[6] == 2 for row in p["rows"])
    cases = {p["id"]: p for p in panes}
    assert cases["overload"]["oldUsage"] > 1 and cases["overload"]["status"] == "load"
    for k in ("flat", "tilt", "lighter", "hardNear", "bias", "soft", "hard", "recess"):
        assert cases[k]["status"] == "done"
    assert cases["late"]["status"] == "delay"
    assert cases["dropout"]["status"] == "lost"
    assert cases["early"]["status"] == "early"
    assert cases["missing"]["status"] == "absent"
    items = [transport(k, v) for k in ITEMS for v in VARIANTS]
    for r in items:
        print(r["id"], r["variant"], r["status"])
        if r["status"] == "wide":
            assert not r["frames"] and r["size"][2] + 2 > r["opening"]
            continue
        frames = r["frames"]
        assert len(frames) == (27 if r["decision"] == "confirm" else 11)
        assert not any(f["travel"] for f in frames[:11])
        if r["status"] == "held":
            assert r["lifted"] and frames[-1]["travel"] == 100
    by_id = {(r["id"], r["variant"]): r["status"] for r in items}
    assert by_id["cup", "dry"] == "held" and by_id["cup", "offset"] == "slip"
    assert by_id["remote", "dry"] == "unknown"
    assert by_id["mug", "dry"] == "wide"
    return {"panes": panes, "items": items}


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
        "const domesticData = "
        + json.dumps(data, separators=(",", ":"), allow_nan=False)
        + ";\n"
    )
    if args.write:
        OUTPUT.write_text(body)
    else:
        assert OUTPUT.read_text() == body, "Rebuild reference with --write"
