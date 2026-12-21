# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Gravity loads at the centre of the S1 attachment. Input: mujoco/poses.cjs JSON."""

import csv
import json
import sys
from pathlib import Path

import numpy as np

import mujoco as mj

HERE = Path(__file__).parent
data = json.loads(Path(sys.argv[1]).read_text())
mass = data["model"]
model = mj.MjModel.from_xml_path(str(HERE.parent / "mujoco/nano.xml"))
d = mj.MjData(model)
moving = model.body("s2").id
fixed = mass["s1"] + mass["j1"]
# Simulator X is opposite the front drawing. J1 sits at X=Y=0.
root = np.array([-0.146, 0])
s1 = np.array([mass["centers"][0][0] / 1000, 0])
assert np.isclose(model.body_mass[moving:].sum(), 2.867)
assert mass["load"] == 0.5 and mass["s1"] == 0.835
offset = np.array([data["mid"], 0, data["c2"]]) / 1000
rows = []
for case in data["cases"]:
    results = []
    for sample in case["samples"]:
        # Work relative to the chassis. Base displacement cancels in the lever arm.
        d.qpos[2:] = np.deg2rad(sample["angles"][:5])
        mj.mj_fwdPosition(model, d)
        head = d.body("s3")
        x, z = sample["point"]
        point = head.xpos + head.xmat.reshape(3, 3) @ (np.array([x, 0, z]) / 1000 - offset)
        load = 0.5 if sample["held"] else 0
        kg = fixed + model.body_mass[moving:].sum() + load
        moment = (
            model.body_mass[moving:] @ d.xipos[moving:, :2] + mass["s1"] * s1 + load * point[:2] - kg * root
        ) * 9.81
        # The J1 axis is parallel to X at Y=0, so its gravity torque checks Mx.
        assert abs(abs(moment[1]) - sample["gravity"][0]) < 1e-6
        results.append([kg * 9.81, abs(moment[1]), abs(moment[0]), np.linalg.norm(moment)])
    a = np.array(results)
    peak = case["samples"][a[:, 3].argmax()]["ms"]
    rows.append([case["label"], case["variant"], len(results), peak, *np.round(a.max(axis=0), 3)])
with (HERE / "charges.csv").open("w", encoding="utf-8-sig", newline="") as stream:
    writer = csv.writer(stream, delimiter=";", lineterminator="\n")
    writer.writerow(
        [
            "Scénario",
            "Variante",
            "Poses",
            "Pic résultant (ms)",
            "Poids max (N)",
            "|Mx| max (N·m)",
            "|My| max (N·m)",
            "Flexion résultante max (N·m)",
        ]
    )
    writer.writerows(rows)
print(sum(r[2] for r in rows), max(rows, key=lambda r: r[-1]))
