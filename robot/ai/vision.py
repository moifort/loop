# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "gymnasium==1.4.0", "torch==2.16.0", "pillow==13.0.0"]
# ///
"""Exercise 01B. Render a registered RGB-D pair, localize, then use the frozen reach policy."""

import base64
import csv
import io
import json
import sys
import xml.etree.ElementTree as ET

import numpy as np
import reach as r
from check import inference
from PIL import Image

import mujoco as mj

RECESSED = False
WIDTH, HEIGHT = 320, 240
FOV = 68
FOCAL = WIDTH / (2 * np.tan(np.deg2rad(FOV / 2)))
ORIGIN = np.array([-0.060, 0.110, 1.290])
OFFSET = 0.055
RADIUS = 0.026
SEED = 10102


def unit(v):
    return v / np.linalg.norm(v)


def camera():
    forward = unit(np.array([-0.610, 0, 0.850]) - ORIGIN)
    right = unit(np.cross(forward, [0, 0, 1]))
    down = np.cross(forward, right)
    return np.stack((right, down, forward))


ROT = camera()
V, U = np.indices((HEIGHT, WIDTH))
RAYS = (
    np.stack(
        ((U + 0.5 - WIDTH / 2) / FOCAL, (V + 0.5 - HEIGHT / 2) / FOCAL, np.ones_like(V)), axis=2
    )
    @ ROT
)


def fixture(goal):
    x, y, z = goal
    height = z - OFFSET - 0.750
    return [
        ET.Element(
            "geom",
            name="post",
            type="cylinder",
            pos=f"{x} {y} {0.750 + height / 2}",
            size=f"{RADIUS} {height / 2}",
            contype="0",
            conaffinity="1",
        ),
        ET.Element(
            "geom",
            name="bowl",
            type="cylinder",
            pos="-.86 .268 .771",
            size=".059 .021",
            contype="0",
            conaffinity="1",
        ),
    ]


def capture(env, seed):
    """Pinhole camera. Only the renderer has access to scene geometry."""
    rng = np.random.default_rng(seed)
    m, d = env.model, env.data
    mj.mj_forward(m, d)
    n = WIDTH * HEIGHT
    ids, dist = np.empty(n, np.int32), np.empty(n)
    normals = np.empty((n, 3))
    # Small extrinsic translation error. The decoder only knows the nominal calibration.
    origin = ORIGIN + rng.normal(0, 0.001, 3)
    lengths = np.linalg.norm(RAYS, axis=2)
    rays = (RAYS / lengths[:, :, None]).ravel()
    # For the recessed lens only, omit the uncut S3 capsules around the port.
    excluded = m.body("s3").id if RECESSED else -1
    mj.mj_multiRay(m, d, origin, rays, None, True, excluded, ids, dist, normals.ravel(), n, 3.0)
    # Flat materials. Red paint is restricted to the top face, never the cylinder wall.
    colors = np.full((n, 3), [235, 221, 192])
    colors[ids < 0] = [234, 236, 237]
    colors[ids == m.geom("table").id] = [202, 156, 111]
    colors[ids == m.geom("bowl").id] = [43, 105, 109]
    post = ids == m.geom("post").id
    colors[post] = [130, 143, 147]
    colors[post & (normals[:, 2] > 0.99)] = [218, 43, 35]
    light = rng.uniform(0.78, 1.05) * (0.79 + 0.21 * np.maximum(0, normals[:, 2]))
    light[ids < 0] = 1
    rgb = np.clip(colors * light[:, None], 0, 255).astype(np.uint8).reshape(HEIGHT, WIDTH, 3)
    # Axial depths, with frame bias, pixel noise, missing returns and 1 mm quantization.
    z = dist.reshape(HEIGHT, WIDTH) / lengths
    z += rng.normal(0, 0.0015) + rng.normal(0, 0.002, z.shape)
    z[(z < 0.20) | (z > 1.8) | (rng.random(z.shape) < 0.025)] = 0
    return rgb, np.rint(z * 1000).astype(np.uint16)


def locate(rgb, depth):
    """Infer a point from pixels alone. Return no command for an uncertain observation."""
    red, green, blue = rgb.astype(float).transpose(2, 0, 1)
    mask = (red > 120) & (red > 2 * green) & (red > 2 * blue)
    usable = mask & (depth > 0)
    if usable.sum() < 50 or usable.sum() < 0.7 * mask.sum():
        return None, "missing"
    points = ORIGIN + RAYS[usable] * depth[usable, None] * 0.001
    center = np.median(points, axis=0)
    # A full circular cap has similar spreads along both horizontal axes.
    radii = np.linalg.norm(points[:, :2] - center[:2], axis=1)
    spread = np.sqrt(np.linalg.eigvalsh(np.cov(points[:, :2].T)))
    if (
        spread.min() < 0.010
        or spread.max() > 0.016
        or np.percentile(radii, 98) > 0.031
        or np.std(points[:, 2]) > 0.004
    ):
        return None, "shape"
    # Perspective makes the near edge denser. Weight by represented surface area.
    center[:2] = np.average(points[:, :2], axis=0, weights=depth[usable].astype(float) ** 3)
    center[2] += OFFSET
    if np.any(center < r.LOW) or np.any(center > r.HIGH):
        return None, "outside"
    return center, None


def png(array):
    out = io.BytesIO()
    Image.fromarray(array).save(out, format="PNG", compress_level=6)
    return base64.b64encode(out.getvalue()).decode()


def trial(goal, seed, policy, raised):
    home = r.HOME.copy()
    if raised:
        home[4:7] = np.deg2rad([0.0, -65.0, 80.0])
    env = r.Reach(fixture(goal), home)
    env.reset(options={"goal": goal})
    rgb, depth = capture(env, seed)
    estimate, reason = locate(rgb, depth)
    start = (
        np.r_[env.data.qpos[:2] * 1000, np.rad2deg(env.data.qpos[2:]), env.tcp * 1000]
        .round(4)
        .tolist()
    )
    # Only the display copy is mapped to grayscale. Inference uses raw millimetres.
    gray = np.where(depth == 0, 0, np.clip((1.4 - depth * 0.001) * 200, 18, 255)).astype(np.uint8)
    result = {
        "start": start,
        "rgb": png(rgb),
        "depth": png(gray),
        "reason": reason,
        "goal": (goal * 1000).round(5).tolist(),
    }
    if estimate is None:
        return result
    command = inference(policy, estimate)
    result.update(
        estimate=(estimate * 1000).round(4).tolist(),
        perception=round(float(np.linalg.norm(estimate - goal) * 1000), 4),
        motion=env.step(command)[-1],
    )
    return result


def main():
    policy = json.loads((r.HERE / "policy.json").read_text())
    goals = r.sample("test", 128)
    report = {
        "offset": round(OFFSET * 1000),
        "fov": FOV,
        "seed": SEED,
        "duration": r.DURATION,
        "hold": r.HOLD,
        "tolerance": r.TOLERANCE * 1000,
    }
    for name in ("front", "raised"):
        runs = [trial(goal, SEED + i, policy, name == "raised") for i, goal in enumerate(goals)]
        report[name] = runs
        valid = [run for run in runs if run["reason"] is None]
        print(
            name,
            len(runs),
            "commands",
            len(valid),
            "success",
            sum(run["motion"]["ok"] for run in valid),
            flush=True,
        )
        for reason in ("outside", "shape", "missing"):
            print(reason, sum(run["reason"] == reason for run in runs))
        if valid:
            for values in (
                [run["perception"] for run in valid],
                [run["motion"]["error"] for run in valid],
            ):
                print("median, p95, max mm", np.percentile(values, [50, 95, 100]))
    (r.HERE / "vision-data.js").write_text(
        "const visionData = " + json.dumps(report, separators=(",", ":")) + ";\n"
    )


def placement(holdout=False):
    """Compare RGB-D scene mounts on the same held-out targets, without training."""
    global ORIGIN, RAYS, RECESSED
    policy = json.loads((r.HERE / "policy.json").read_text())
    out = csv.writer(sys.stdout, delimiter=";", lineterminator="\n")
    out.writerow(["Arc", "Bras", "Cibles", "Localisées", "Atteintes", "Erreur médiane vision (mm)"])
    goals = (np.random.default_rng(7462).uniform(r.LOW, r.HIGH, size=(128, 3))
             if holdout else r.sample("test", 128))
    seed = SEED + 128 if holdout else SEED
    angles = (135, 150) if holdout else (110, 120, 132, 134, 135, 136, 138, 140, 142, 150, 165)
    for theta in angles:
        # Both home poses keep J1 and J2 neutral. Simulate depth registered to RGB.
        angle = np.deg2rad(180-theta)
        direction = np.array([-np.cos(angle), 0, -np.sin(angle)])
        ORIGIN = np.array([0, 0, .984]) - .221 * direction
        right = unit(np.cross(direction, [0, 0, 1]))
        down = np.cross(direction, right)
        RAYS = (direction + ((U+.5)/WIDTH*2-1)[..., None]*np.tan(np.deg2rad(43))*right
                + ((V+.5)/HEIGHT*2-1)[..., None]*np.tan(np.deg2rad(27.5))*down)
        RECESSED = True
        for raised in (False, True):
            runs = [trial(goal, seed+i, policy, raised) for i, goal in enumerate(goals)]
            valid = [run for run in runs if run["reason"] is None]
            errors = [run["perception"] for run in valid]
            out.writerow([theta, "Relevé" if raised else "Devant", len(runs), len(valid),
                          sum(run["motion"]["ok"] for run in valid),
                          round(float(np.median(errors)), 2) if errors else ""])
            sys.stdout.flush()


if __name__ == "__main__":
    if sys.argv[1:] in (["--placement"], ["--holdout"]):
        placement(sys.argv[1] == "--holdout")
    elif len(sys.argv) == 1:
        main()
    else:
        sys.exit("Use --placement, --holdout or no arguments.")
