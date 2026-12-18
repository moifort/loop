# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "gymnasium==1.4.0", "torch==2.16.0"]
# ///
"""Train a feedback policy for Nano and evaluate point-to-pose control in MuJoCo."""

import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import gymnasium as gym
import numpy as np
import torch
from torch import nn

import mujoco as mj

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mujoco"))
import forward as fw

FOLDED = [180, 0, 111.7, -126.35, -94, -90, 0]
SEEDS = {"training": 201, "validation": 202, "test": 203, "network": 204}
R = 0.048
L = 0.250 + 0.102
# Rows map local forward, left and yaw velocities to tangential speeds.
J = np.array([[1, -1, -L], [1, 1, L], [1, 1, -L], [1, -1, L]])
FLOORS = [(0.65, 230.0), (0.24, 65.0), (0.09, 22.0)]
DT = fw.STEP
SUBSTEPS = 25
INERTIA = 0.003
LIMIT = float(fw.LIMIT[0])
RPM_LIMIT = float(fw.MAX_SPEED[0])
MAX_COMMAND = 4.0
TIMEOUT = 65
HOLD = 0.5


def locked_base():
    m = mj.MjModel.from_xml_string(fw.model_xml(fw.X_DRIVE / R))
    d = mj.MjData(m)
    d.qpos[2:] = np.deg2rad(FOLDED)
    mj.mj_forward(m, d)
    # Approximate the folded assembly by a centred rigid body. Sum inertia around chassis Z.
    moment = 0.0
    for i in range(1, m.nbody):
        moment += np.sum(d.ximat[i].reshape(3, 3)[2] ** 2 * m.body_inertia[i])
        moment += m.body_mass[i] * np.sum(d.xipos[i, :2] ** 2)
    return float(m.body_mass.sum()), float(moment)


MASS, IZ = locked_base()


def scene():
    # The four independent rotor coordinates are coupled to the base by contact forces.
    root = ET.Element("mujoco", model="Nano 02")
    ET.SubElement(root, "option", timestep=str(DT), integrator="Euler", gravity="0 0 0")
    world = ET.SubElement(root, "worldbody")
    body = ET.SubElement(world, "body", name="nano")
    ET.SubElement(body, "inertial", mass=str(MASS), pos="0 0 0", diaginertia=f"{IZ} {IZ} {IZ}")
    for name, axis in [("X", "1 0 0"), ("Y", "0 1 0"), ("yaw", "0 0 1")]:
        ET.SubElement(
            body, "joint", name=name, type="hinge" if name == "yaw" else "slide", axis=axis
        )
    ET.SubElement(body, "geom", type="box", size=".325 .135 .072", contype="0", conaffinity="0")
    drives = ET.SubElement(root, "actuator")
    for label in ["FL", "FR", "RL", "RR"]:
        rotor = ET.SubElement(world, "body", name=label)
        ET.SubElement(rotor, "joint", name=label, type="hinge", axis="0 1 0")
        ET.SubElement(
            rotor, "inertial", mass=".1", pos="0 0 0", diaginertia=" ".join([str(INERTIA)] * 3)
        )
        ET.SubElement(
            drives, "motor", joint=label, ctrllimited="true", ctrlrange=f"{-LIMIT} {LIMIT}"
        )
    return mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))


def observation(q, target):
    dx, dy, a = target - q
    c, s = math.cos(q[2]), math.sin(q[2])
    return np.array([c * dx + s * dy, c * dy - s * dx, math.atan2(math.sin(a), math.cos(a))])


def clearance(q):
    c, s = abs(math.cos(q[2])), abs(math.sin(q[2]))
    return min(2.5 - abs(q[0]) - 0.325 * c - 0.135 * s, 2.5 - abs(q[1]) - 0.135 * c - 0.325 * s)


class Room(gym.Env):
    """One action sets four wheel-speed requests for the next 50 ms."""

    def __init__(self):
        self.model = scene()
        self.data = mj.MjData(self.model)
        self.action_space = gym.spaces.Box(-MAX_COMMAND, MAX_COMMAND, (4,), dtype=np.float64)
        self.observation_space = gym.spaces.Box(-8.0, 8.0, (3,), dtype=np.float64)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        case = options or cases(self.np_random, 1)[0]
        self.target = np.array(case["goal"])
        self.mu, self.stiffness = FLOORS[case["floor"]]
        mj.mj_resetData(self.model, self.data)
        self.data.qpos[:3] = case["start"]
        self.count = self.still = 0
        self.gap = clearance(self.data.qpos)
        self.peak = self.slip = self.rpm = 0.0
        return observation(self.data.qpos[:3], self.target), {}

    def step(self, action):
        if not self.action_space.contains(action):
            raise ValueError("Invalid wheel speeds")
        d = self.data
        cap = self.mu * MASS * 9.81 / 4 / math.sqrt(2)
        q, v = d.qpos, d.qvel
        failed = None
        for _ in range(SUBSTEPS):
            c, s = math.cos(q[2]), math.sin(q[2])
            local = [c * v[0] + s * v[1], c * v[1] - s * v[0], v[2]]
            slip = R * v[3:] - J @ local
            force = np.clip(0.5 * self.stiffness * slip, -cap, cap)
            # Equal and opposite reaction on each wheel shaft.
            fx, fy, moment = J.T @ force
            d.qfrc_applied[:3] = [
                c * fx - s * fy - 2 * v[0],
                s * fx + c * fy - 2 * v[1],
                moment - 0.08 * v[2],
            ]
            d.qfrc_applied[3:] = -R * force
            fraction = v[3:] / RPM_LIMIT
            torque = 0.12 * (action - v[3:])
            d.ctrl[:] = np.clip(
                torque,
                -np.clip(fw.STALL[:4] * (1 + fraction), 0, LIMIT),
                np.clip(fw.STALL[:4] * (1 - fraction), 0, LIMIT),
            )
            self.peak = max(self.peak, max(abs(d.ctrl)))
            self.slip = max(self.slip, max(abs(slip)) / math.sqrt(2))
            mj.mj_step(self.model, d)
            self.rpm = max(self.rpm, max(abs(v[3:])) * 30 / math.pi)
            self.gap = min(self.gap, clearance(q))
            obs = observation(q[:3], self.target)
            if self.gap <= 0 or self.rpm > 45:
                failed = "wall" if self.gap <= 0 else "speed"
                break
            settled = (
                math.hypot(*obs[:2]) <= 0.05
                and abs(obs[2]) <= math.radians(3)
                and math.hypot(*v[:2]) <= 0.01
                and abs(v[2]) <= math.radians(2)
            )
            self.still = self.still + 1 if settled else 0
        self.count += 1
        ok = self.still >= round(HOLD / DT) and not failed
        timeout = self.count * SUBSTEPS * DT >= TIMEOUT and not (ok or failed)
        info = {
            "ok": ok,
            "reason": failed or ("time" if timeout else ""),
            "time": round(d.time, 4),
            "error": math.hypot(*obs[:2]),
            "yaw": abs(obs[2]),
            "gap": self.gap,
            "torque": self.peak,
            "rpm": self.rpm,
            "slip": self.slip,
        }
        return obs, float(ok), bool(ok or failed), timeout, info


def examples(key, n):
    rng = np.random.default_rng(SEEDS[key])
    err = rng.normal(size=(n, 3))
    err *= np.exp(rng.uniform(-4, 1.4, (n, 1)))
    err[:, 2] = np.clip(err[:, 2], -math.pi, math.pi)
    err[:, 2] *= L
    norm = np.linalg.norm(err, axis=1, keepdims=True)
    inputs = err / np.sqrt(norm**2 + 0.15**2)
    wheel = err @ (J / [1, 1, L]).T / R
    targets = wheel / np.maximum(MAX_COMMAND, np.max(abs(wheel), axis=1, keepdims=True))
    return torch.Tensor(inputs), torch.Tensor(targets)


def train():
    torch.set_num_threads(1)
    torch.manual_seed(SEEDS["network"])
    x, y = examples("training", 8192)
    xv, yv = examples("validation", 1024)
    # Odd policy by construction: no motor request at zero error.
    model = nn.Sequential(
        nn.Linear(3, 32, bias=False),
        nn.Tanh(),
        nn.Linear(32, 32, bias=False),
        nn.Tanh(),
        nn.Linear(32, 4, bias=False),
    )
    optimizer = torch.optim.Adam(model.parameters(), lr=0.004)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, 100)

    def weights():
        return [layer.weight.detach().tolist() for layer in model if isinstance(layer, nn.Linear)]

    initial = weights()
    history = []
    for epoch in range(101):
        if epoch:
            for ids in torch.randperm(len(x)).split(256):
                loss = (model(x[ids]) - y[ids]).square().mean()
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
            schedule.step()
        if epoch % 5 == 0:
            with torch.no_grad():
                rmse = (model(xv) - yv).square().mean().sqrt().item() * MAX_COMMAND * 30 / math.pi
                history.append([epoch, round(rmse, 5)])
    return {"before": initial, "after": weights(), "history": history}


def predict(obs, weights):
    e = obs * [1, 1, L]
    z = e / math.sqrt(e @ e + 0.15**2)
    for layer in weights[:-1]:
        z = np.tanh(layer @ z)
    out = weights[-1] @ z
    return MAX_COMMAND * out / max(1.0, max(abs(out)))


def cases(rng, n):
    result = []
    while len(result) < n:
        a, b = rng.uniform([-2.0, -2.0, -math.pi], [2.0, 2.0, math.pi], (2, 3))
        if np.linalg.norm(a[:2] - b[:2]) > 0.5:
            result.append(
                {"start": a.tolist(), "goal": b.tolist(), "floor": len(result) % len(FLOORS)}
            )
    return result


def rollout(env, case, layers):
    obs, _ = env.reset(options=case)
    while True:
        obs, _, terminated, truncated, info = env.step(predict(obs, layers))
        if terminated or truncated:
            assert not any(w.number for w in env.data.warning)
            return info


def main():
    report = train()
    report.update(
        seeds=SEEDS,
        mass=MASS,
        iz=IZ,
        inertia=INERTIA,
        dt=DT,
        limit=LIMIT,
        stall=float(fw.STALL[0]),
        speed=RPM_LIMIT,
        command=MAX_COMMAND,
        steps=SUBSTEPS,
        floors=FLOORS,
        folded=FOLDED,
        timeout=TIMEOUT,
        hold=HOLD,
    )
    print("Validation RMSE (rpm)", report["history"][0], report["history"][-1], flush=True)
    tests = cases(np.random.default_rng(SEEDS["test"]), 48)
    env = Room()
    for key in ["after", "before"]:
        layers = list(map(np.array, report[key]))
        for case in tests:
            case[key] = rollout(env, case, layers)
        print(key, sum(c[key]["ok"] for c in tests), "/", len(tests), flush=True)
    report["cases"] = tests
    (HERE / "drive-data.js").write_text(
        "const driveData = " + json.dumps(report, separators=(",", ":"), allow_nan=False) + ";\n"
    )


if __name__ == "__main__":
    main()
