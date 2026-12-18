# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "gymnasium==1.4.0", "torch==2.16.0"]
# ///
"""Train a reach policy by imitation and evaluate it in the Nano torque model."""

import json
import sys
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path

import gymnasium as gym
import numpy as np
import torch
from torch import nn

import mujoco as mj

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mujoco"))
import forward as fw

LOW = np.array([-0.705, -0.200, 0.830])
HIGH = np.array([-0.520, 0.200, 0.965])
LIMITS = np.deg2rad(
    [[-180, 180], [-110, 110], [-80, 120], [-140, 50], [-95, 95], [-180, 140], [0, 60]]
)
MOVE, DURATION, HOLD = 2.0, 2.5, 0.2
TOLERANCE = 0.005
SEEDS = {"train": 101, "validation": 102, "test": 103, "network": 104}
DRIVE = fw.X_DRIVE / 0.048
INVERSE = np.linalg.pinv(DRIVE.T)


def expert(xyz):
    """Elbow-down solution with a 44 degree downward tool pitch."""
    x, y, z = np.asarray(xyz).T
    pitch = np.deg2rad(44.0)
    pan = np.arctan2(-y, 0.261 - x)
    r = np.hypot(0.261 - x, y) - 0.261 - 0.145 * np.cos(pitch)
    h = 1.245 - z - 0.145 * np.sin(pitch)
    elbow = -np.arccos((r * r + h * h - 0.38**2 - 0.34**2) / (2 * 0.38 * 0.34))
    shoulder = np.arctan2(h, r) - np.arctan2(0.34 * np.sin(elbow), 0.38 + 0.34 * np.cos(elbow))
    q = np.stack([pan, shoulder, elbow, pitch - shoulder - elbow], axis=-1)
    assert np.all((q >= LIMITS[1:5, 0]) & (q <= LIMITS[1:5, 1]))
    return q


HOME = np.r_[0.0, 0.0, 0.0, expert([-0.47, 0.0, 1.04]), 0.0, np.deg2rad(8.0)]


def scene(props=()):
    # Keep the original inertias. Only the four arm capsules interact with the tabletop.
    root = ET.fromstring(fw.model_xml(DRIVE))
    for link in ("upper_arm", "lower_arm", "wrist", "finger"):
        root.find(f".//body[@name='{link}']/geom").set("contype", "1")
    ET.SubElement(
        root.find("worldbody"),
        "geom",
        name="table",
        type="box",
        pos="-.6875 0 .7275",
        size=".2875 .4 .0225",
        contype="0",
        conaffinity="1",
    )
    root.find("worldbody").extend(props)
    m = mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))
    assert m.nu == 11 and np.isclose(m.body_mass.sum(), 20.024)
    return m


class Reach(gym.Env):
    """One action per reach. The simulated servo loop runs at 500 Hz."""

    def __init__(self, props=(), home=HOME):
        self.home = np.array(home, copy=True)
        self.model = scene(props)
        self.data = mj.MjData(self.model)
        self.observation_space = gym.spaces.Box(LOW, HIGH, dtype=np.float64)
        self.action_space = gym.spaces.Box(*LIMITS[1:5].T, dtype=np.float64)
        self.tcp = self.data.site("tcp").xpos
        self.base = self.model.body("base").id
        self.steps = round(DURATION / fw.STEP)
        t = np.minimum(np.arange(self.steps + 1) * fw.STEP / MOVE, 1.0)
        self.blend = (t**3 * (10 - 15 * t + 6 * t * t))[:, None]
        self.rate = (30 * t**2 * (1 - t) ** 2 / MOVE)[:, None]

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.goal = (
            np.array(options["goal"], dtype=float)
            if options and "goal" in options
            else self.np_random.uniform(LOW, HIGH)
        )
        if not self.observation_space.contains(self.goal):
            raise ValueError("Target outside the exercise")
        mj.mj_resetData(self.model, self.data)
        self.data.qpos[:] = self.home
        return self.goal.copy(), {}

    def step(self, action):
        if not self.action_space.contains(action):
            raise ValueError("Invalid joint command")
        m, d = self.model, self.data
        delta = np.zeros(9)
        delta[3:7] = action - self.home[3:7]
        targets, velocities = self.home + self.blend * delta, self.rate * delta
        command, speed = np.empty(11), np.empty(11)
        trace, flags = [], set()
        max_error, peak, margin = 0.0, 0.0, np.inf
        for k in range(self.steps + 1):
            mj.mj_step1(m, d)
            limited = fw.drive_control(d, INVERSE, targets[k], velocities[k], command, speed)
            if np.any(limited):
                flags.add("torque")
            if np.any(np.abs(speed) > fw.MAX_SPEED):
                flags.add("speed")
            if np.any(d.qpos[2:] < LIMITS[:, 0]) or np.any(d.qpos[2:] > LIMITS[:, 1]):
                flags.add("limit")
            if d.ncon:
                flags.add("contact")
            x, y = d.subtree_com[self.base, :2] - d.qpos[:2]
            margin = min(margin, 0.250 - abs(x), 0.102 - abs(y))
            peak = max(peak, np.max(np.abs(d.ctrl) / fw.LIMIT))
            if k >= self.steps - round(HOLD / fw.STEP):
                max_error = max(max_error, np.linalg.norm(self.tcp - self.goal))
            if k % 25 == 0:
                trace.append(np.r_[d.qpos[:2] * 1000, np.rad2deg(d.qpos[2:]), self.tcp * 1000])
            if k < self.steps:
                mj.mj_step2(m, d)
        if margin <= 0:
            flags.add("balance")
        if any(w.number for w in d.warning) or not np.isfinite(trace).all():
            raise RuntimeError("Invalid MuJoCo rollout")
        ok = bool(max_error <= TOLERANCE and not flags)
        info = {
            "ok": ok,
            "flags": sorted(flags),
            "error": round(float(max_error * 1000), 4),
            "peak": round(float(peak * 100), 2),
            "margin": round(float(margin * 1000), 2),
            "trace": np.round(trace, 4).tolist(),
        }
        return self.goal.copy(), float(ok), True, False, info


def sample(key, n):
    return np.random.default_rng(SEEDS[key]).uniform(LOW, HIGH, size=(n, 3))


def train(x, val):
    torch.manual_seed(SEEDS["network"])
    torch.set_num_threads(1)
    y = expert(x)
    mean, scale = y.mean(0), y.std(0)

    def encode(points):
        return torch.tensor(2 * (points - LOW) / (HIGH - LOW) - 1, dtype=torch.float32)

    inputs, labels = encode(x), torch.tensor((y - mean) / scale, dtype=torch.float32)
    net = nn.Sequential(nn.Linear(3, 48), nn.Tanh(), nn.Linear(48, 48), nn.Tanh(), nn.Linear(48, 4))
    optimizer = torch.optim.Adam(net.parameters(), lr=0.004)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=120)

    @torch.no_grad()
    def predict(points, model=net):
        return mean + scale * model(encode(points)).numpy()

    initial = deepcopy(net)
    history = []
    for epoch in range(121):
        if epoch:
            for ids in torch.randperm(len(x)).split(128):
                loss = nn.functional.mse_loss(net(inputs[ids]), labels[ids])
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
            schedule.step()
        if epoch % 5 == 0:
            rmse = np.sqrt(np.mean(np.rad2deg(predict(val) - expert(val)) ** 2))
            history.append([epoch, round(float(rmse), 6)])
    weights = {
        "low": LOW.tolist(),
        "high": HIGH.tolist(),
        "mean": mean.tolist(),
        "scale": scale.tolist(),
        "layers": [
            {"weight": l.weight.tolist(), "bias": l.bias.tolist()}
            for l in net
            if isinstance(l, nn.Linear)
        ],
    }

    def evaluate(points):
        return predict(points, initial), predict(points)

    return weights, history, evaluate


def main():
    x, val = sample("train", 4096), sample("validation", 512)
    weights, history, evaluate = train(x, val)
    print("Validation RMSE (deg)", history[0], history[-1], flush=True)
    test = sample("test", 128)
    assert len(np.unique(np.vstack([x, val, test]), axis=0)) == len(x) + len(val) + len(test)
    env = Reach()
    runs = []
    for goal, initial, learned in zip(test, *evaluate(test), strict=True):
        pair = {}
        for label, action in (("before", initial), ("after", learned)):
            env.reset(options={"goal": goal})
            pair[label] = env.step(action)[-1]
        runs.append(dict(goal=(goal * 1000).round(5).tolist(), **pair))
    for key in ("before", "after"):
        print(
            key,
            sum(r[key]["ok"] for r in runs),
            "of",
            len(runs),
            "median/p95/max mm",
            np.percentile([r[key]["error"] for r in runs], [50, 95, 100]),
            "flags",
            sorted({f for r in runs for f in r[key]["flags"]}),
        )
    report = {
        "seeds": SEEDS,
        "examples": len(x),
        "validation": len(val),
        "history": history,
        "duration": DURATION,
        "hold": HOLD,
        "tolerance": TOLERANCE * 1000,
        "runs": runs,
    }
    (HERE / "policy.json").write_text(json.dumps(weights, separators=(",", ":")) + "\n")
    (HERE / "results.js").write_text(
        "const reachResults = " + json.dumps(report, separators=(",", ":")) + ";\n"
    )


if __name__ == "__main__":
    main()
