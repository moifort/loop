# /// script
# requires-python = ">=3.11"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Offline J7 pickup tests for handles, transparent cylinders and flexible hems."""

import argparse
import json

import mujoco as mj
import numpy as np
from control import EYE, H, W, decide, png, rays
from domestic import HERE, VECTORS, image, jaw_step, outline, palm_xml, ramp
from grip_upgrade import track

OUTPUT = HERE / "special-data.js"
# Handle free depth, clear height, bar width, vessel diameter, vessel height,
# total mass, gripper shift towards the upper bridge, pad friction.
HANDLES = {
    "espresso": (24, 36, 10, 58, 62, 150, 0, 0.8),
    "mug": (30, 52, 12, 82, 100, 400, 0, 0.8),
    "high": (30, 52, 12, 82, 100, 400, 15, 0.8),
    "wet": (30, 52, 12, 82, 100, 400, 15, 0.16),
    "full": (30, 52, 12, 82, 100, 650, 15, 0.8),
    "tight": (9, 22, 10, 82, 100, 400, 0, 0.8),
}
# Diameter, height, mass, pad friction, image contrast, band width.
GLASS = {
    "clear": (54, 150, 300, 0.64, 7, 0),
    "rim": (54, 150, 300, 0.64, 58, 0),
    "label": (54, 150, 300, 0.64, 7, 22),
    "slippery": (54, 150, 300, 0.16, 7, 22),
    "small": (45, 76, 145, 0.65, 58, 0),
    "wide": (72, 110, 250, 0.64, 58, 0),
}
# Folded length, thickness, mass, effective hinge stiffness,
# free overhang, pad friction, final lift.
CLOTH = {
    "sock": (100, 14, 50, 0.003, 24, 0.8, 150),
    "cloth": (140, 8, 50, 0.001, 24, 0.75, 180),
    "shirt": (180, 10, 200, 0.002, 24, 0.8, 210),
    "towel": (240, 16, 500, 0.004, 24, 0.8, 210),
    "damp": (140, 8, 250, 0.001, 24, 0.18, 180),
    "flat": (140, 8, 50, 0.001, 0, 0.75, 180),
}
CASES = {"handle": HANDLES, "glass": GLASS, "cloth": CLOTH}
COLORS = {"handle": ".11 .53 .55", "glass": ".57 .71 .76", "cloth": ".78 .36 .15"}


def build(group, params, hand=None):
    textile = group == "cloth"
    tilt = 0.0
    if textile:
        length, width, mass, stiffness, edge, mu, _rise = params
        start = 0.135
        table = f'<geom name="table" type="box" size=".25 .3 .01" pos="{start + edge * 0.001 + 0.25} 0 -.014" friction=".4 .001 .001"/>'
        n = length // 20
        parts = []
        # A strip of blocks linked at the folds. No adhesion or attachment to the jaws.
        for j in range(n):
            pos = f".135 0 {width * 0.0005 - 0.004}" if j == 0 else ".020 0 0"
            joint = (
                "<freejoint/>"
                if j == 0
                else f'<joint type="hinge" axis="0 1 0" damping=".0002" stiffness="{stiffness}" range="-1.5 1.5"/>'
            )
            parts.append(
                f'<body name="part{j}" pos="{pos}">{joint}<geom name="patch{j}" type="box" pos=".01 0 0" size=".01 .036 {width * 0.0005}" mass="{mass * 0.001 / n}"/>'
            )
        item = "".join(parts) + "</body>" * n
    else:
        if group == "handle":
            depth, clear, width, dia, h, mass, tilt, mu = params
            zbody = -4 - depth - dia / 2
            # Handle loop in the YZ plane. Fixed jaw inside, moving jaw outside.
            arm = (depth + width + 4) / 2
            link = "".join(
                f'<geom name="link{j}" type="box" pos="0 {sign * (clear + width) * 0.0005} {(width - 4 - arm) * 0.001}" size=".007 {width * 0.0005} {arm * 0.001}" mass="{mass * 0.000025}"/>'
                for j, sign in enumerate([-1, 1])
            )
            handle = (
                f'<geom name="bar" type="box" pos="0 0 {(width / 2 - 4) * 0.001}" size=".007 {clear * 0.0005} {width * 0.0005}" mass="{mass * 0.00005}"/>'
                + link
            )
        else:
            dia, h, mass, mu, _, _ = params
            zbody = dia / 2 - 4
            handle = ""
        table = f'<geom name="table" type="box" size=".4 .01 .4" pos=".2 {-h * 0.0005 - 0.01} 0" friction=".4 .001 .001"/>'
        item = f"""<body name="item" pos=".145 0 0"><freejoint/>
            <geom name="vessel" type="cylinder" quat="1 -1 0 0" pos="0 0 {zbody * 0.001}" size="{dia * 0.0005} {h * 0.0005}" mass="{mass * (0.0009 if handle else 0.001)}" group="1"/>
            {handle}</body>"""
    axis = "0 0 1" if textile else "0 1 0"
    grav = "0 0 -9.81" if textile else "0 -9.81 0"
    xml = f"""
    <mujoco>
    <compiler angle="radian"/>
    <option timestep=".001" gravity="{grav}" integrator="implicitfast" cone="elliptic" impratio="10"/>
    <default><geom friction="{mu / 2} .001 .001" solref=".005 1" condim="4" rgba=".3 .32 .34 1"/></default>
    <worldbody>{table}{palm_xml(axis)}{item}</worldbody>
    </mujoco>"""
    m = mj.MjModel.from_xml_string(hand.geometry(xml) if hand else xml)
    m.geom_rgba[0, :3] = 0.72
    first = m.geom("patch0" if textile else "vessel").id
    m.geom_friction[1:first, 0] = mu
    m.geom_rgba[first:, :3] = np.fromstring(COLORS[group], sep=" ")
    d = mj.MjData(m)
    d.qpos[2] = np.pi / 3
    return m, d, tilt * 0.001


def optical(m, d, params, rng):
    # Synthetic transmission. Render the background separately from the vessel.
    _, _, _, _, contrast, band = params
    eye = d.body("palm").xpos + EYE * 0.001

    def cast(groups):
        ids = np.empty(W * H, dtype=np.int32)
        dist = np.empty(W * H)
        mj.mj_multiRay(
            m, d, eye, VECTORS, groups, True, -1, ids, dist, None, W * H, 0.35
        )
        return ids.reshape(H, W), dist.reshape(H, W)

    ids, dist = cast(None)
    behind, _ = cast(np.array([1, 0, 1, 1, 1, 1], dtype=np.uint8))
    bg = m.geom_rgba[behind, :3] * 255.0
    bg[behind < 0] = 200
    view = bg.astype(float)
    visible = ids == m.geom("vessel").id
    view[visible] -= contrast
    if band:
        hit = eye + dist[..., None] * rays
        axis = d.body("item").xmat.reshape(3, 3)[:, 1]
        stripe = abs((hit - d.body("item").xpos) @ axis) < band * 0.0005
        view[visible & stripe] = [173, 70, 30]
    return np.clip(
        np.round((view + rng.normal(0, 2, view.shape)) / 4) * 4, 0, 255
    ).astype("uint8")


def optical_track(rgb):
    point, how = track(rgb)
    if point is not None:
        return point, how
    # Look for a consistent intensity step in the side regions, clear of the jaws.
    gray = rgb.mean(axis=2)
    cols = np.r_[7:44, 84:121]
    slope = gray[4:, cols] - gray[:-4, cols]
    index = slope.argmax(axis=0)
    valid = (slope.max(axis=0) > 32) & (index > 25) & (index < 53)
    if valid.mean() < 0.65:
        return None, "none"
    return np.array([cols[valid].mean(), np.median(index[valid]) + 2]), "rim"


def sample(m, d, group, params, pixels, reading, t, lift, travel, camera=None):
    textile = group == "cloth"
    force, contact = reading
    first = m.geom("patch0" if textile else "vessel").id
    touched = set()
    table = False
    for c in d.contact:
        a, b = sorted(c.geom)
        if b >= first and 0 < a < first:
            touched.add(m.geom_bodyid[a])
        if a == 0 and b >= first:
            table = True
    if camera is not None:
        rgb, point, how = camera(m, d, pixels)
    elif group == "glass":
        rgb = optical(m, d, params, pixels)
        point, how = optical_track(rgb)
    else:
        rgb = image(m, d, pixels)
        point, how = track(rgb)
    if textile:
        height = (d.geom_xpos[first, 2] + 0.004 - params[1] * 0.0005) * 1000
        movement = 145 - d.geom_xpos[first, 0] * 1000
        low = min(
            (
                d.geom_xpos[k, 2]
                + 0.004
                - np.abs(d.geom_xmat[k].reshape(3, 3)[2]) @ m.geom_size[k]
            )
            * 1000
            for k in range(first, m.ngeom)
        )
        angle = max(abs(d.qpos[10:])) * 180 / np.pi
    else:
        axis = d.geom_xmat[first].reshape(3, 3)[:, 2]
        height = d.geom_xpos[first, 1] * 1000
        movement = d.geom_xpos[first, 0] * 1000 - 145
        angle = np.degrees(np.arccos(np.clip(axis[1], -1, 1)))
        radius, half = m.geom_size[first, :2]
        low = height + 1000 * (
            half - half * abs(axis[1]) - radius * np.hypot(axis[0], axis[2])
        )
    shapes = [
        outline(
            d,
            k,
            {
                mj.mjtGeom.mjGEOM_SPHERE: "sphere",
                mj.mjtGeom.mjGEOM_CYLINDER: "cylinder",
                mj.mjtGeom.mjGEOM_BOX: "box",
            }[mj.mjtGeom(m.geom_type[k])],
            m.geom_size[k],
            group,
        )
        for k in range(1, m.ngeom) if k >= first or first == 3
    ]
    return {
        "outlines": shapes,
        "t": round(t, 2),
        "lift": round(float(lift * 1000), 2),
        "travel": round(float(travel * 1000), 2),
        "force": round(float(force), 3),
        "contact": contact,
        "held": len(touched) == 2,
        "table": table,
        "height": round(float(height), 2),
        "movement": round(float(movement), 2),
        "clearance": round(float(low), 2),
        "angle": round(float(angle), 2),
        "method": how,
        "pixel": point.round(2).tolist() if point is not None else None,
        "png": png(rgb),
    }


def gate(group, frames):
    decision = decide(frames)
    if len({f["method"] for f in frames}) != 1:
        decision = "unknown"
    baseline = decision
    # Exploratory, post-hoc threshold for off-centre loads only.
    if (
        decision == "confirm"
        and group == "handle"
        and any(
            np.linalg.norm(np.subtract(f["pixel"], frames[0]["pixel"])) > 2
            for f in frames
        )
    ):
        decision = "drift"
    return baseline, decision


def simulate(group, key, params, seed=2304, *, supervisor=None, offset_mm=0, grip=None, hand=None):
    result = {"group": group, "id": key, "params": params, "frames": []}
    textile = group == "cloth"
    if (
        group == "handle"
        and (params[0] < 10 or params[1] - 2 * abs(params[6]) < 22)
        or group == "glass"
        and params[0] + 2 > 62.9
        or textile
        and params[4] < 24
    ):
        return {**result, "status": "blocked"}
    m, d, anchor = build(group, params, hand)
    if grip:
        anchor, offset_mm = grip.position(m, d, anchor, offset_mm)
        if anchor is None:
            return {**result, "status": "blocked"}
    if hand:
        anchor, offset_mm = hand.insert(m, d, anchor, offset_mm)
        if hand.hit:
            return {**result, "status": "collision"}
    rng = np.random.default_rng(3701)
    pixels = np.random.default_rng(seed)
    frames = result["frames"]
    signal = []
    decision = None
    stop = None
    for i in range(4601):
        t = i * 0.001
        lift, vy = ramp(t - 2, 0.6, 0.03)
        travel, vx = 0.0, 0.0
        if decision == "confirm":
            travel, vx = ramp(t - 3, 1, 0.10)
            if textile:
                extra, speed = ramp(t - 3, 1, params[-1] * 0.001 - 0.03)
                lift += extra
                vy += speed
        direction = -1 if textile else 1
        if stop:
            lift, travel, _ = stop
            vx = vy = 0.0
        d.qpos[:2] = offset_mm / 1000 + direction * travel, lift + anchor
        d.qvel[:2] = direction * vx, vy
        limit = grip.closing_limit(t) if grip else 0.48
        reading = jaw_step(
            m, d, t, i, rng, signal, closing_limit=limit,
            contact_arm=hand.contact_arm if hand else 0.0605,
            motor_log=getattr(hand, "motor_log", None),
        )
        if hand:
            hand.record(m, d, i)
            if hand.hit:
                return {**result, "status": "collision"}
        if i < 2000 or i % 100:
            continue
        frames.append(sample(m, d, group, params, pixels, reading, t - 2, lift, travel,
                             getattr(hand, "camera", None)))
        if supervisor:
            supervisor.observe(m, d, frames[-1])
        if i == 3000:
            result["baseline"], decision = gate(group, frames)
            if supervisor:
                result["duo"] = decision
                decision = supervisor.start(decision)
            if decision != "confirm":
                break
            if grip and supervisor:
                grip.after_lift(frames)
        if supervisor and i > 3000 and not stop and supervisor.interrupt():
            stop = (lift, travel, i)
            result["stop"] = frames[-1]["t"]
        if stop and i >= stop[2] + 600:
            break
    check = frames[7:11]
    lifted = all(f["height"] >= 27 and f["held"] for f in check)
    carried = all(
        f["held"]
        and abs(f["movement"] - f["travel"]) <= 5
        and abs(f["height"] - f["lift"]) <= 3
        for f in frames[10:]
    )
    free = all(f["clearance"] >= 5 and not f["table"] for f in frames[-5:])
    peak = max(f["angle"] for f in frames)
    if stop:
        status = "stop"
    elif not lifted:
        status = "lost"
    elif decision != "confirm":
        status = "doubt"
    elif not carried:
        status = "fall"
    elif not free:
        status = "drag"
    elif not textile and peak > 12:
        status = "tilt"
    else:
        status = "held"
    return {
        **result,
        "status": status,
        "decision": decision,
        "lifted": lifted,
        "peak": peak,
        "free": free,
    }


def generate():
    data = []
    for group, cases in CASES.items():
        for key, p in cases.items():
            r = simulate(group, key, p)
            print(key, r["status"], r.get("decision"), flush=True)
            data.append(r)
    by_id = {r["id"]: r for r in data}
    assert (
        by_id["high"]["baseline"] == "confirm" and by_id["high"]["decision"] == "drift"
    )
    assert by_id["clear"]["lifted"] and by_id["clear"]["decision"] == "unknown"
    assert (
        by_id["clear"]["frames"][10]["height"] == by_id["label"]["frames"][10]["height"]
    )
    assert all(
        by_id[k]["status"] == "held"
        for k in ("espresso", "rim", "label", "small", "sock", "cloth", "shirt")
    )
    assert all(
        by_id[k]["status"] == "fall" and by_id[k]["frames"][-1]["held"]
        for k in ("towel", "damp")
    )
    for r in data:
        if r["status"] == "blocked":
            assert not r["frames"] and r["id"] in ("tight", "flat", "wide")
            continue
        fs = r["frames"]
        assert len(fs) == (27 if r["decision"] == "confirm" else 11)
        assert not any(f["travel"] for f in fs[:11])
        assert r["decision"] != "confirm" or r["lifted"]
        if r["status"] == "held":
            assert fs[-1]["travel"] == 100 and r["free"] and r["decision"] == "confirm"
            if r["group"] == "cloth":
                assert fs[10]["table"] and r["peak"] > 15
    return {"runs": data, "sweep": sensitivity()}


def sensitivity():
    # Keep a separate series with a different camera noise seed.
    rows = []
    for group, key, field, values in [
        ("handle", "high", 5, [175, 225, 275, 325, 375, 425]),
        ("glass", "clear", 4, [0, 15, 28, 32, 36, 45]),
        ("cloth", "shirt", 2, [100, 150, 225, 250, 300, 350]),
    ]:
        for v in values:
            p = list(CASES[group][key])
            p[field] = v
            r = simulate(group, key, p, 104)
            rows.append(
                {
                    "group": group,
                    "value": v,
                    "status": r["status"],
                    "baseline": r["baseline"],
                    "decision": r["decision"],
                    "height": r["frames"][10]["height"],
                    "movement": r["frames"][-1]["movement"],
                }
            )
    # Preserve the counterexample. A stricter pixel gate still accepts the light mug.
    assert rows[0]["decision"] == "confirm" and rows[0]["height"] < 27
    assert sum(r["decision"] == "confirm" for r in rows[:6]) == 1
    assert rows[6]["decision"] == "unknown"
    assert rows[-1]["movement"] < 95
    return rows


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--write", action="store_true")
    write = args.parse_args().write
    text = (
        "const specialData = "
        + json.dumps(generate(), allow_nan=False, separators=(",", ":"))
        + ";\n"
    )
    if write:
        OUTPUT.write_text(text)
    else:
        assert OUTPUT.read_text() == text
