# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "gymnasium==1.4.0", "torch==2.16.0"]
# ///
"""Nano 02.1. Free chassis, four powered hubs and forty passive roller bearings."""

import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import drive as base
import numpy as np
import torch
from torch import nn

import mujoco as mj

HERE = Path(__file__).resolve().parent
WHEELS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
DT = 0.001
PERIOD = 0.05
RING = 0.039944
WIDTH = 0.041
M_ROLL = 0.008
M_HUB = 0.207 - 10 * M_ROLL
TERRAINS = {"flat": 0, "slick": 0, "rug": 0.004, "low": 0.005, "high": 0.012}
LIMIT = base.LIMIT
SPEED = base.RPM_LIMIT
STALL = float(base.fw.STALL[0])


def vec(v):
    return " ".join(f"{n:.12g}" for n in v)


def chassis():
    # Keep the folded arm inertias. Replace the lumped fixed mass by Nano's BOM
    # centroids and remove the four wheels before attaching separate bodies.
    model = mj.MjModel.from_xml_string(base.fw.model_xml(base.fw.X_DRIVE / base.R))
    d = mj.MjData(model)
    d.qpos[2:] = np.deg2rad(base.FOLDED)
    mj.mj_forward(model, d)
    pieces = []
    for i in range(2, model.nbody):
        rot = d.ximat[i].reshape(3, 3)
        pieces.append(
            (model.body_mass[i], d.xipos[i], rot @ np.diag(model.body_inertia[i]) @ rot.T)
        )

    def box(m, x, y, z, size):
        sq = np.square(size)
        pieces.append((m, np.array([x, y, z]), np.diag(m * (sq.sum() - sq) / 12)))

    box(8, 0, 0, 0.0405, [0.375, 0.16, 0.017])
    for y in (-0.117, 0.117):
        box(1.4, 0, y, 0.048, [0.3, 0.02, 0.03])
    box(3, 0, 0, 0.075, [0.65, 0.27, 0.15])
    box(2, 0, 0, 0.0695, [0.22, 0.14, 0.075])
    box(0.4, 0, 0, 0.043, [0.32, 0.1, 0.03])
    box(0.835, -0.1791814, 0, 0.482415, [0.31, 0.112, 0.55])
    box(0.48, 0, 0, 0.723, [0.08, 0.06, 0.05])
    for sx, sy in WHEELS:
        box(0.055, sx * 0.25, sy * 0.06, 0.048, [0.04, 0.04, 0.04])
    total = sum(m for m, _, _ in pieces)
    com = sum(m * p for m, p, _ in pieces) / total
    I = np.zeros((3, 3))
    for m, p, inertia in pieces:
        r = p - com
        I += inertia + m * ((r @ r) * np.eye(3) - np.outer(r, r))
    return total, com, I[np.triu_indices(3)][[0, 3, 5, 1, 2, 4]]


def profile():
    # Axial position and radius in mm, sampled from the 3606-0000-0096 STEP cover.
    half = [
        (0, 8.056),
        (2.29, 8.03),
        (4.61, 7.948),
        (6.9, 7.812),
        (9.19, 7.62),
        (11.49, 7.371),
        (13.82, 7.06),
        (16.24, 6.661),
        (18.42, 6.267),
        (20.32, 5.868),
        (20.5, 5.56),
    ]
    full = [(-z, r) for z, r in half[:0:-1]] + half
    return [(z * 0.001, r * 0.001) for z, r in full]


def scene(surface, dt=DT):
    root = ET.Element("mujoco", model="Nano 02.1")
    add = ET.SubElement
    add(root, "compiler", angle="radian", inertiafromgeom="false")
    add(
        root,
        "option",
        timestep=str(dt),
        integrator="implicitfast",
        cone="elliptic",
        iterations="18",
        tolerance="1e-8",
    )
    verts = [
        [r * math.cos(a), r * math.sin(a), z]
        for z, r in profile()
        for a in np.arange(32) * math.tau / 32
    ]
    add(add(root, "asset"), "mesh", name="barrel", vertex=vec(np.ravel(verts)))
    world = add(root, "worldbody")

    def ground(name, kind, pos, size, mu, soft):
        add(
            world,
            "geom",
            type=kind,
            name=name,
            pos=vec(pos),
            size=vec(size),
            priority="2",
            contype="1",
            conaffinity="2",
            friction=f"{mu} .001 .0001",
            solref=f"{soft} 1",
            solimp=".9 .99 .001",
        )

    ground(
        "floor", "plane", [0, 0, 0], [2.5, 2.5, 0.1], 0.18 if surface == "slick" else 0.85, 0.004
    )
    h = TERRAINS[surface]
    if h:
        rug = surface == "rug"
        ground(
            "strip",
            "box",
            [0, 0, h / 2],
            [0.24 if rug else 0.04, 2.5, h / 2],
            1.05 if rug else 0.78,
            0.009 if rug else 0.004,
        )
    body = add(world, "body", name="nano", pos="0 0 .0003")
    add(body, "freejoint")
    m, c, I = chassis()
    add(body, "inertial", mass=str(m), pos=vec(c), fullinertia=vec(I))
    collision = {"contype": "2", "conaffinity": "1"}
    add(body, "geom", name="shell", type="box", size=".325 .135 .072", pos="0 0 .096", **collision)
    # Simplified folded body for possible ground strikes.
    add(
        body,
        "geom",
        name="folded",
        type="box",
        size=".184 .055 .290",
        pos="-.08 0 .436",
        **collision,
    )
    actuators = add(root, "actuator")
    for i, (sx, sy) in enumerate(WHEELS):
        label = f"hub{i}"
        hub = add(body, "body", name=label, pos=vec([sx * 0.25, sy * 0.102, 0.048]))
        add(hub, "joint", name=label, axis="0 1 0", armature=".0027", damping=".001")
        add(hub, "inertial", mass=str(M_HUB), pos="0 0 0", diaginertia=".000067 .000115 .000067")
        add(hub, "geom", type="cylinder", size=".032 .014", zaxis="0 1 0", **collision)
        add(actuators, "motor", joint=label, ctrllimited="true", ctrlrange=vec([-LIMIT, LIMIT]))
        for j in range(10):
            a = math.tau * j / 10
            axis = [math.cos(a), -sx * sy, math.sin(a)]
            p = [RING * math.sin(a), 0, -RING * math.cos(a)]
            roller = add(hub, "body", name=f"r{i}_{j}", pos=vec(p), zaxis=vec(axis))
            add(roller, "joint", type="hinge", axis="0 0 1", damping=".000012")
            add(
                roller,
                "inertial",
                mass=str(M_ROLL),
                pos="0 0 0",
                diaginertia="1.1e-6 1.1e-6 2.4e-7",
            )
            add(roller, "geom", type="mesh", mesh="barrel", **collision)
    ET.indent(root)
    return ET.tostring(root, encoding="unicode")


def motor(w, ref):
    return np.clip(
        0.12 * (ref - w),
        -np.clip(STALL * (1 + w / SPEED), 0, LIMIT),
        np.clip(STALL * (1 - w / SPEED), 0, LIMIT),
    )


def state(d):
    w, x, y, z = d.qpos[3:7]
    yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (z * z + y * y))
    tilt = math.acos(min(1.0, max(-1.0, 1 - 2 * (x * x + y * y))))
    return np.array([d.qpos[0], d.qpos[1], yaw]), tilt


def features(obs, v):
    e = obs * [1, 1, base.L]
    return np.concatenate([e / math.sqrt(e @ e + 0.14**2), v / 0.19])


def expert(obs, v):
    e = obs * [1, 1, base.L]
    direction = base.J / [1, 1, base.L]
    ideal = direction @ e / base.R
    nominal = ideal / max(1.0, abs(ideal).max() / 3.65)
    # Compensate for slow rolling and brake earlier if already moving.
    return np.clip(nominal + 0.42 * (nominal - direction @ v / base.R), -4.0, 4.0)


def predict(x, weights):
    for w in weights[:-1]:
        x = np.tanh(w @ x)
    return 4 * np.clip(weights[-1] @ x, -1.0, 1.0)


def contact(m, d):
    loads = np.zeros(4)
    active = np.zeros(4, dtype=int)
    strongest = np.zeros(4)
    total = 0.0
    wrench = np.zeros(6)
    velocity = np.zeros(6)
    for i, c in enumerate(d.contact):
        g1, g2 = c.geom
        b = m.geom_bodyid[g1] or m.geom_bodyid[g2]
        if b < 2:
            continue
        wheel, idx = divmod(b - 2, 11)
        mj.mj_contactForce(m, d, i, wrench)
        force = abs((wrench[:3] @ c.frame.reshape(3, 3))[2])
        loads[wheel] += force
        if force > strongest[wheel]:
            active[wheel] = idx
            strongest[wheel] = force
        mj.mj_objectVelocity(m, d, mj.mjtObj.mjOBJ_BODY, b, velocity, 0)
        speed = velocity[3:] + np.cross(velocity[:3], c.pos - d.xipos[b])
        tangent = speed - c.frame[:3] * (speed @ c.frame[:3])
        total += force * np.linalg.norm(tangent)
    return loads, total / max(loads.sum(), 1), active


def run(model, start, goal, policy, brake=False, collect=None, phase=0.0, duration=17.0):
    threshold = mj.mj_name2id(model, mj.mjtObj.mjOBJ_GEOM, "strip")
    crossing = threshold >= 0 and np.isclose(model.geom_size[threshold, 0], 0.04)
    d = mj.MjData(model)
    d.qpos[:2] = start[:2]
    d.qpos[3:7] = [math.cos(start[2] / 2), 0, 0, math.sin(start[2] / 2)]
    d.qpos[7::11] = phase
    dt = model.opt.timestep
    n = round(PERIOD / dt)
    hubs = d.qvel[6::11]
    for _ in range(round(0.25 / dt)):
        d.ctrl[:] = motor(hubs, 0.0)
        mj.mj_step(model, d)
    frames = []
    hold = 0
    peak_tilt = peak_rpm = peak_torque = peak_slip = 0.0
    off = 0
    stop = None
    stop_dist = 0.0
    reason = "time"
    pos, tilt = state(d)
    push = 1.0
    for cycle in range(round(duration / PERIOD)):
        obs = base.observation(pos, goal)
        c, s = math.cos(pos[2]), math.sin(pos[2])
        vx, vy = d.qvel[:2]
        v = np.array([vx * c + vy * s, vy * c - vx * s, base.L * d.qvel[5]])
        if collect is not None:
            action = expert(obs, v)
            collect.append((features(obs, v), action / 4))
        elif policy[0].shape[1] == 3:
            action = base.predict(obs, policy)
        else:
            inputs = features(obs, v)
            action = predict(inputs, policy)
            # Static friction can stop the pivot before the requested heading.
            if math.hypot(*obs[:2]) < 0.12:
                action += (
                    np.array([-1, 1, -1, 1])
                    * inputs[2]
                    * 5.4
                    * math.exp(-(np.linalg.norm(inputs[:3]) ** 2) / 0.25)
                )
            # The positive-X crossing uses the known threshold location.
            # Keep approach torque, then slow the descending axle.
            limit = 4.0
            if crossing and any(0 < pos[0] + dx < 0.097 for dx in [-0.25, 0.25]):
                limit = 1.1
            action = np.clip(action, -limit, limit)
            # Wheels held by a step: raise the reference little by little, up to 1.6 times.
            stalled = np.abs(hubs).mean() < 0.35 * np.abs(action).mean() and np.abs(action).max() > 1
            push = min(1.6, push + 0.15) if crossing and stalled and limit > 2 else max(1.0, push - 0.3)
            action = action * push
        if brake and cycle * PERIOD >= 3.0:
            if stop is None:
                stop = pos.copy()
            action = np.zeros(4)
        if cycle == 0 and collect is None:
            loads, slip, active = contact(model, d)
            frames.append(frame(d, loads, slip, active))
        loads = np.zeros(4)
        slip = samples = 0
        for k in range(n):
            d.ctrl[:] = motor(hubs, action)
            mj.mj_step(model, d)
            pos, tilt = state(d)
            if collect is not None:
                continue
            if (k + 1) % round(0.005 / dt) == 0:
                f, skid, active = contact(model, d)
                loads += f
                slip += skid
                samples += 1
            peak_tilt = max(peak_tilt, tilt)
            peak_rpm = max(peak_rpm, max(abs(hubs)) * 30 / math.pi)
            peak_torque = max(peak_torque, max(abs(d.ctrl)))
            if stop is not None:
                stop_dist = max(stop_dist, math.hypot(*(pos[:2] - stop[:2])))
            dx, dy, a = base.observation(pos, goal)
            stable = math.hypot(*d.qvel[:2]) <= 0.01 and abs(d.qvel[5]) <= math.radians(2)
            reached = math.hypot(dx, dy) <= 0.05 and abs(a) <= math.radians(3)
            hold = hold + 1 if stable and ((not brake and reached) or stop is not None) else 0
            if tilt > math.pi / 4 or base.clearance(pos) <= 0:
                reason = "tilt" if tilt > math.pi / 4 else "wall"
                break
        if collect is not None:
            continue
        if reason in ("wall", "tilt"):
            break
        loads /= samples
        slip /= samples
        off += int(min(loads) < 1.0)
        peak_slip = max(peak_slip, slip)
        frames.append(frame(d, loads, slip, active))
        if hold >= round(0.5 / dt):
            reason = "ok"
            break
    if not np.isfinite(d.qpos).all() or any(w.number for w in d.warning):
        raise RuntimeError("Unstable integration")
    if collect is not None:
        return
    if peak_rpm > 45 and reason == "ok":
        reason = "speed"
    dx, dy, a = base.observation(pos, goal)
    return {
        "reason": reason,
        "seconds": (len(frames) - 1) * PERIOD,
        "mm": math.hypot(dx, dy) * 1000,
        "angle": abs(math.degrees(a)),
        "rpm": peak_rpm,
        "tilt": math.degrees(peak_tilt),
        "torque": peak_torque,
        "slip": peak_slip * 1000,
        "unloaded": off * PERIOD,
        "stop": stop_dist * 1000,
        "frames": frames,
    }


def frame(d, loads, slip, active):
    # XYZ mm, unit quaternion, four sets of hub and roller angles in radians,
    # wheel speeds, mean vertical loads, slip and dominant contacting roller.
    return (
        np.concatenate(
            [
                d.qpos[:3] * 1000,
                d.qpos[3:],
                d.qvel[6::11] * 30 / math.pi,
                loads,
                [slip * 1000],
                active,
            ]
        )
        .round(5)
        .tolist()
    )


def train(models):
    torch.manual_seed(211)
    torch.set_num_threads(1)
    rng = np.random.default_rng(212)
    samples = []
    for i in range(12):
        start = np.array([-0.57, rng.uniform(-0.25, 0.25), rng.uniform(-1, 1)])
        goal = np.array([0.48, rng.uniform(-0.25, 0.25), rng.uniform(-1, 1)])
        if i % 3 == 1:
            start[2] = goal[2] = math.pi / 2
        if i % 3 == 2:
            goal[0] = -0.55
        run(
            models[["flat", "rug", "slick", "low"][i // 3]],
            start,
            goal,
            None,
            collect=samples,
            phase=rng.uniform(0, math.pi / 5),
            duration=9.0,
        )
    n = len(samples)
    for _ in range(4096):
        obs = rng.normal(size=3) * math.exp(rng.uniform(-4.5, 0.4))
        v = rng.uniform(-0.14, 0.14, 3)
        samples.append((features(obs, v), expert(obs, v) / 4))
    x, y = [torch.Tensor(np.array(t)) for t in zip(*samples)]
    model = nn.Sequential(
        nn.Linear(6, 48, bias=False),
        nn.Tanh(),
        nn.Linear(48, 48, bias=False),
        nn.Tanh(),
        nn.Linear(48, 4, bias=False),
    )
    opt = torch.optim.Adam(model.parameters(), lr=0.004)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt, 100)
    for _ in range(100):
        for ids in torch.randperm(len(x)).split(128):
            loss = (model(x[ids]) - y[ids]).square().mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
        scheduler.step()
    return [l.weight.detach().numpy().astype(float) for l in model if isinstance(l, nn.Linear)], n


TESTS = [
    ("straight", "flat", [-0.62, 0, 0], [0.62, 0, 0]),
    ("side", "flat", [0, -0.38, 0], [0, 0.38, 0]),
    ("turn", "flat", [0, 0, 0], [0, 0, math.pi / 2]),
    ("diagonal", "slick", [-0.44, -0.33, 0], [0.44, 0.33, 0.32]),
    ("brake", "flat", [-0.62, 0, 0], [0.62, 0, 0]),
    ("rug", "rug", [-0.62, 0, 0], [0.62, 0, 0]),
    ("low", "low", [-0.62, 0, 0], [0.62, 0, 0]),
    ("high", "high", [-0.62, 0, 0], [0.62, 0, 0]),
]


def previous():
    data = json.loads((HERE / "drive-data.js").read_text().split(" = ", 1)[1].strip()[:-1])
    return list(map(np.array, data["after"]))


def refine(report):
    """Repeat the same cases with the physics timestep halved, not the policy period."""
    models = {k: mj.MjModel.from_xml_string(scene(k, DT / 2)) for k in TERRAINS}
    weights = list(map(np.array, report["weights"]))
    for case in report["tests"]:
        case["fine"] = {}
        for mode, policy in (("after", weights), ("before", previous())):
            result = run(
                models[case["surface"]],
                case["start"],
                case["goal"],
                policy,
                case["name"] == "brake",
                phase=0.126,
            )
            case["fine"][mode] = result
            print(case["name"], mode, "0.5 ms", result["reason"], result["rpm"], flush=True)


def main():
    models = {k: mj.MjModel.from_xml_string(scene(k)) for k in TERRAINS}
    weights, n = train(models)
    report = {
        "weights": [w.tolist() for w in weights],
        "n": n,
        "period": PERIOD,
        "folded": base.FOLDED,
        "profile": profile(),
        "tests": [],
    }
    print("Physical training samples", n, flush=True)
    for name, key, start, goal in TESTS:
        case = {"name": name, "surface": key, "start": start, "goal": goal, "height": TERRAINS[key]}
        for mode, policy in [("after", weights), ("before", previous())]:
            r = run(models[key], start, goal, policy, name == "brake", phase=0.126)
            case[mode] = r
            print(
                name,
                mode,
                r["reason"],
                *[round(r[k], 3) for k in ("seconds", "mm", "rpm", "tilt", "stop", "unloaded")],
                flush=True,
            )
        if key in ("low", "high"):
            case["variants"] = []
            for phase in [0.0, 0.26, 0.45]:
                variant = run(models[key], start, goal, weights, phase=phase)
                del variant["frames"]
                case["variants"].append(dict(phase=phase, **variant))
                print(name, "phase", phase, variant["reason"], variant["rpm"], flush=True)
        report["tests"].append(case)
    refine(report)
    (HERE / "rollers-data.js").write_text(
        "const rollerData = " + json.dumps(report, separators=(",", ":"), allow_nan=False) + ";\n"
    )
    (HERE / "rollers.xml").write_text(scene("low") + "\n")


if __name__ == "__main__":
    main()
