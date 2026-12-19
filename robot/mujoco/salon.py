# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Integrate the unloaded kitchen trip and embed the replay in the offline viewer."""
import argparse
import json
import re

import mujoco as mj
import numpy as np

from forward import LIMIT, MAX_SPEED, STEP, X_DRIVE, drive_control, model_xml, SITE

# Same dimensions for the renderer and the swept chassis check, in mm.
ROOM = [2400, 1900]
FURNITURE = {
    "kitchen": [1250, 1590, 2300, 620],
    "island": [880, -910, 900, 1480],
    "sofa": [-1140, 1410, 2180, 950],
    "table": [-1420, 230, 1180, 590],
    "chair": [-1920, -1410, 840, 840],
    "plant": [-610, -1610, 480, 480],
}
FOLDED = [180, 0, 111.7, -126.35, -94, -90, 0]
POINTS = np.array([[1850, 480], [545, 480], [-715, -535], [-1660, -535]]) / 1000
TIMES = [0, 8, 21, 26]
T = np.arange(round((TIMES[-1] + 2) / STEP) + 1) * STEP


def reference():
    # Blend adjacent straight segments with a one-second raised cosine ramp.
    def ramp(t):
        u = np.clip(t, 0, 1)
        return (u - np.sin(np.pi * u) / np.pi) / 2 + np.maximum(t - 1, 0)
    q = np.tile(np.r_[POINTS[0], np.deg2rad(FOLDED)], (len(T), 1))
    for delta, a, b in zip(np.diff(POINTS, axis=0), TIMES[:-1], TIMES[1:], strict=True):
        q[:, :2] += (ramp(T-a) - ramp(T-b))[:, None] * delta / (b-a)
    return q, np.gradient(q, STEP, axis=0)


def clearance(xy):
    half = np.array([325, 135])
    gaps = [np.min(ROOM - np.abs(xy) - half, axis=1)]
    for x, y, w, h in FURNITURE.values():
        delta = np.abs(xy - [x, y]) - half - np.array([w, h]) / 2
        gaps.append(np.linalg.norm(np.maximum(delta, 0), axis=1))
    return np.min(gaps, axis=0)


def run(resistance):
    drive = X_DRIVE / .048
    inv = np.linalg.pinv(drive.T)
    model = mj.MjModel.from_xml_string(model_xml(drive))
    # Reflect four independent rotor inertias through the fixed-heading map.
    model.dof_armature[:2] += .003 * np.sum(drive**2, axis=0)
    mass = float(model.body_mass.sum())
    d = mj.MjData(model)
    target, velocity = reference()
    d.qpos[:] = target[0]
    q = np.empty_like(target)
    torque, speed, demand = np.empty((3, len(T), 11))
    limited = np.zeros(11, dtype=int)
    for i in range(len(T)):
        mj.mj_step1(model, d)
        q[i] = d.qpos
        limited += drive_control(d, inv, target[i], velocity[i], demand[i], speed[i])
        torque[i] = d.ctrl
        # Smooth rolling resistance near rest. No static friction or wheel slip.
        v = d.qvel[:2]
        d.qfrc_applied[:2] = -resistance * mass * 9.81 * v / np.sqrt(v @ v + .005**2)
        if i < len(T)-1:
            mj.mj_step2(model, d)
    xy = q[:, :2] * 1000
    gap = clearance(xy)
    error = np.linalg.norm(xy[-1] - POINTS[-1]*1000)
    assert gap.min() > 0 and error < 2 and np.linalg.norm(d.qvel[:2]) < .001
    assert np.max(np.abs(q[:, 2:] - target[:, 2:])) < np.deg2rad(.1)
    watts = np.abs(torque[:, :4] * speed[:, :4])
    total = watts.sum(axis=1)
    peak = total.argmax()
    rpm = np.abs(speed[:, :4]) * 30/np.pi
    # The two diagonal pairs are identical in magnitude in this reduced model.
    for values in (rpm, watts, np.abs(torque[:, :4])):
        np.testing.assert_allclose(values, values[:, ::-1], atol=1e-8)
    distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    # Preserve the actual peak in addition to the 20 Hz replay samples.
    indices = np.unique(np.r_[np.arange(0, len(T), 25), peak])
    frames = np.column_stack((T*1000, xy, distance, gap, np.abs(torque[:, :2]),
                              rpm[:, :2], watts[:, :2]))
    return dict(resistance=resistance, mass=round(mass, 3), error=round(float(error), 3),
                minGap=round(float(gap.min()), 2), distance=round(float(distance[-1]), 1),
                peakMs=round(float(T[peak]*1000)), peak=round(float(total[peak]), 4),
                peakW=watts.max(axis=0).round(5).tolist(),
                peakTorque=np.abs(torque[:, :4]).max(axis=0).round(5).tolist(),
                rms=np.sqrt(np.mean(torque[:, :4]**2, axis=0)).round(5).tolist(),
                peakRPM=rpm.max(axis=0).round(3).tolist(),
                load=(np.abs(demand)/LIMIT).max(axis=0).round(5).tolist(),
                speed=(np.abs(speed)/MAX_SPEED).max(axis=0).round(5).tolist(),
                limitedMs=(limited*round(STEP*1000)).tolist(),
                frames=frames[indices].round(5).tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update the viewer replay")
    args = parser.parse_args()
    runs = [run(c) for c in (.02, .06)]
    for result in runs:
        print({k: v for k, v in result.items() if k != 'frames'})
    data = dict(room=ROOM, furniture=FURNITURE, folded=FOLDED, runs=runs)
    page = SITE.read_text()
    pattern = r'(<script id="tripData" type="application/json">).*?(</script>)'
    if args.write:
        encoded = json.dumps(data, separators=(',', ':'), allow_nan=False)
        updated, n = re.subn(pattern, lambda m: m[1]+encoded+m[2], page)
        assert n == 1
        SITE.write_text(updated)
    else:
        saved = re.search(pattern, page)[0].split('>', 1)[1].split('<')[0]
        assert json.loads(saved) == data, "Regenerate the replay with --write"
