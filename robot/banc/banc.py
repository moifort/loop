# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Compare Nano variants on the same poses: weight, tipping, wheel loads, joint torques.

uv run banc/banc.py "Lest -2 kg: lest-=2" "Bras +3 cm: bras+=30"
uv run banc/banc.py --balayer lest=4:12:1
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import sys

import mujoco as mj
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mujoco"))
from compute import CAP, build, pace  # noqa: E402

JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex"]
G = 9.81
# Reserves of the published sizing study, in mm: top 10 % heavier, standing and braking at 0.5 m/s².
RESERVE, RESERVE_BRAKING, HEAVY = 20, 10, 1.1
# French setting -> (key in the viewer's model, unit). Lengths follow the plans.
SETTINGS = {
    "lest": ("ballast", "kg"), "socle": ("chassis", "kg"), "batterie": ("battery", "kg"),
    "roues": ("wheels", "kg"), "moteurs_roues": ("drive", "kg"), "electronique": ("boards", "kg"),
    "s1": ("s1", "kg"), "s2": ("s2", "kg"), "s3": ("s3", "kg"),
    "j1": ("j1", "kg"), "j2": ("j2", "kg"), "j3": ("j3", "kg"), "j4": ("elbow", "kg"),
    "j5": ("wrist", "kg"), "masse_bras": ("upper", "kg"), "masse_avant_bras": ("fore", "kg"),
    "pince": ("grip", "kg"), "charge": ("load", "kg"),
    "bras": ("upperLength", "mm"), "avant_bras": ("foreLength", "mm"),
    "empattement": ("wheelbase", "mm"), "voie": ("track", "mm"), "hauteur_lest": ("ballastHeight", "mm"),
    **{f"couple_j{i + 1}": (f"cap{i}", "N·m") for i in range(5)},
}
FIXED = ["ballast", "chassis", "battery", "wheels", "drive", "boards", "s1", "j1"]


def load_reference():
    data = json.loads(gzip.decompress((HERE / "poses.json.gz").read_bytes()))
    page = (HERE.parent / "nano-s.html").read_text(encoding="utf-8")
    script = page[page.index("<script>\n"):]
    if hashlib.sha256(script.encode()).hexdigest() != data["source"]:
        print("Attention : nano-s.html a changé depuis l'extraction des poses. "
              "Relancer banc/extraire.cjs.", file=sys.stderr)
    return data


def defaults(data):
    p = {k: v for k, v in data["model"].items() if k not in ("centers", "cup", "pickup")}
    p.update(upperLength=data["upperLength"], foreLength=data["foreLength"],
             wheelbase=2 * data["wx"], track=2 * data["wy"], ballastHeight=data["ballastHeight"])
    p.update({f"cap{i}": float(c) for i, c in enumerate(CAP)})
    return p


def parse_variant(text, base):
    """'Name: lest-=2, bras+=30' -> (name, settings). Printed arm tubes gain mass with length."""
    name, sep, changes = text.rpartition(":")
    p, touched = dict(base), set()
    for change in filter(None, (c.strip() for c in changes.split(","))):
        m = re.fullmatch(r"(\w+)\s*([-+*]?=)\s*(-?\d+(?:\.\d+)?)", change)
        if not m or m[1] not in SETTINGS:
            raise ValueError(f"Réglage inconnu : « {change} ». Réglages : {', '.join(SETTINGS)}")
        key, value = SETTINGS[m[1]][0], float(m[3])
        p[key] = {"=": value, "+=": p[key] + value, "-=": p[key] - value, "*=": p[key] * value}[m[2]]
        touched.add(key)
        if p[key] < 0 or (p[key] == 0 and (key.endswith("Length") or key in ("wheelbase", "track")
                                           or key.startswith("cap"))):
            raise ValueError(f"Valeur impossible : « {change} »")
    for mass, length in [("upper", "upperLength"), ("fore", "foreLength")]:
        if length in touched and mass not in touched:
            p[mass] *= p[length] / base[length]
    return (name.strip() if sep else changes.strip()), p


def replay(data, p, model, case):
    """Return moving first moments, payload points and unit torques for each pose of a scenario."""
    rows = np.array(case["rows"], float)
    t, xy, deg = rows[:, 0], rows[:, 1:3] / 1000, rows[:, 3:8]
    held, point = rows[:, 8] > 0, rows[:, 9:11].copy()
    # Same joint angles: a longer link carries the payload with the wrist.
    a, b = np.deg2rad(deg[:, 2] - 180), np.deg2rad(deg[:, 2] + deg[:, 3] - 180)
    for angle, key in [(a, "upperLength"), (b, "foreLength")]:
        point += (p[key] - data[key]) * np.column_stack((np.cos(angle), np.sin(angle)))
    q = np.column_stack((xy, np.deg2rad(deg)))
    v = acc = np.zeros_like(q)
    # Release markers sit 1 ms before a change of state and are not differentiation knots.
    knots = t % 20 == 0
    moving = knots.sum() > 2

    def second(x):
        velocity = np.gradient(x[knots], .02, axis=0, edge_order=2)
        accel = np.gradient(velocity, .02, axis=0, edge_order=2)
        return [np.column_stack([np.interp(t, t[knots], c) for c in u.T]) for u in (velocity, accel)]
    if moving:
        v, acc = second(q)
    d = mj.MjData(model)
    s3 = model.body("s3").id
    top = model.body("s2").id
    joints = slice(2, 7)
    n = len(rows)
    gravity, dynamic = np.empty((n, 5)), np.empty((n, 5))
    com, load = np.empty((n, 3)), np.empty((n, 3))
    axes, anchors = np.empty((n, 5, 3)), np.empty((n, 5, 3))
    for i in range(n):
        d.qpos[:], d.qvel[:], d.qacc[:] = q[i], 0, 0
        mj.mj_inverse(model, d)
        gravity[i] = d.qfrc_inverse[joints]
        com[i] = d.subtree_com[top]
        x, z = point[i]
        load[i] = d.xpos[s3] + d.xmat[s3].reshape(3, 3) @ (np.array([x - data["mid"], 0, z - data["c2"]]) / 1000)
        axes[i], anchors[i] = d.xaxis[joints], d.xanchor[joints]
        d.qvel[:], d.qacc[:] = v[i], acc[i]
        mj.mj_inverse(model, d)
        dynamic[i] = d.qfrc_inverse[joints] - gravity[i]
    load_acc = second(load)[1] if moving else np.zeros_like(load)

    def torque(force):
        return np.einsum("ijk,ijk->ij", axes, np.cross(load[:, None] - anchors, force[:, None]))
    com[:, :2] -= xy
    relative = load - np.column_stack((xy, np.zeros(n)))
    # The payload torque is linear in its mass, so keep it per kilogram.
    return dict(held=held, com=com, load=relative, gravity=gravity, dynamic=dynamic,
                load_gravity=torque(np.tile([0, 0, G], (n, 1))), load_dynamic=torque(load_acc))


def balance(data, p, moving_mass, r, kg, heavy, ballast=None):
    """Total mass, centre of mass and static / braking margins to the wheel rectangle (mm)."""
    ballast = p["ballast"] if ballast is None else ballast
    s1 = data["model"]["centers"][0]
    m = moving_mass * heavy
    parts = [(p["s1"], s1[0], s1[1]), (p["j1"], 0, data["axis"]), (p["chassis"], 0, 75),
             (p["battery"], 0, 69.5), (p["boards"], 0, 43), (p["wheels"] + p["drive"], 0, data["wheelR"]),
             (ballast, 0, p["ballastHeight"])]
    load = r["held"] * kg
    total = m + load + sum(k for k, _, _ in parts)
    moment = r["com"] * 1000 * m + r["load"] * 1000 * load[:, None]
    moment[:, 0] += sum(k * x for k, x, _ in parts)
    moment[:, 2] += sum(k * z for k, _, z in parts)
    c = moment / total[:, None]
    # Contact line at half the wheelbase and half the track.
    room = np.minimum(p["wheelbase"] / 2 - abs(c[:, 0]), p["track"] / 2 - abs(c[:, 1]))
    return total, c, room, room - data["braking"] * c[:, 2]


def stable(margins):
    return margins[2].min() >= RESERVE and margins[3].min() >= RESERVE_BRAKING


def evaluate(job):
    name, p = job
    data = load_reference_quiet()
    masses = {**data["model"], **{k: p[k] for k in p if k in data["model"]}}
    xml = build({**data, "model": masses, "upperLength": p["upperLength"], "foreLength": p["foreLength"]}, JOINTS)
    model = mj.MjModel.from_xml_string(xml)
    moving = model.body_subtreemass[model.body("s2").id]
    cap = np.array([p[f"cap{i}"] for i in range(5)])
    kg, scenarios, replays = p["load"], [], []
    for case in data["cases"]:
        r = replay(data, p, model, case)
        replays.append(r)
        nominal, heavy = balance(data, p, moving, r, kg, 1), balance(data, p, moving, r, kg, HEAVY)
        load = r["load_gravity"] * (r["held"] * kg)[:, None]
        still = abs(r["gravity"] * HEAVY + load)
        slow = pace(case["id"]) ** 2
        motion = abs((r["gravity"] + r["dynamic"] / slow) * HEAVY + load
                     + r["load_dynamic"] * (r["held"] * kg)[:, None] / slow)
        w, c = heavy[0] * G, heavy[1]
        # Four equal wheel stiffnesses on a flat floor.
        wheels = np.column_stack([w / 4 * (1 + sx * c[:, 0] / (p["wheelbase"] / 2) + sy * c[:, 1] / (p["track"] / 2))
                                  for sx in (-1, 1) for sy in (-1, 1)])
        scenarios.append(dict(
            label=case["label"], margins=[nominal[2].min(), heavy[2].min(), heavy[3].min()],
            stress=still.max(0), motion=motion.max(0), wheel=[wheels.min(), wheels.max()]))

    def ballast_ok(b):
        return all(stable(balance(data, p, moving, r, kg, HEAVY, b)) for r in replays)
    lest = None
    if ballast_ok(40):
        lo, hi = 0., 40.
        if ballast_ok(0):
            hi = 0.
        while hi - lo > .005:
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if ballast_ok(mid) else (mid, hi)
        lest = hi

    def reach(twist):
        # Unfolded S, straight horizontal arm. Largest payload keeping reserves and motor limits.
        x0 = -(data["upperLength"] + data["foreLength"] + data["loadReach"])
        case = dict(rows=[[0, 0, 0, 0, twist, 0, 0, 0, 1, x0, data["c2"] + data["mid"]]])
        r = replay(data, p, model, case)
        assert np.isclose(r["load"][0, 2] * 1000, data["c2"] + data["mid"])
        best = None
        for load in np.arange(0, 5.001, .01):
            torque = abs(r["gravity"] * HEAVY + r["load_gravity"] * load)
            if not stable(balance(data, p, moving, r, load, HEAVY)) or (torque > cap).any():
                break
            best = float(load)
        return best
    margins = np.array([s["margins"] for s in scenarios])
    stress = np.array([s["stress"] for s in scenarios])
    motion = np.array([s["motion"] for s in scenarios])
    problems = []
    if margins[:, 2].min() < 0 or margins[:, 1].min() < 0:
        problems.append("bascule")
    elif margins[:, 1].min() < RESERVE or margins[:, 2].min() < RESERVE_BRAKING:
        problems.append("réserve d'équilibre insuffisante")
    problems += [f"J{i + 1} dépasse son couple" for i in range(5) if max(stress[:, i].max(), motion[:, i].max()) > cap[i]]
    labels = [s["label"] for s in scenarios]
    return dict(
        name=name, settings=p, scenarios=scenarios, problems=problems, lest=lest,
        empty=float(moving + sum(p[k] for k in FIXED)), margins=margins.min(0),
        worst=[labels[i] for i in margins.argmin(0)],
        use=stress.max(0) / cap, use_motion=motion.max(0) / cap, worst_joint=[labels[i] for i in stress.argmax(0)],
        wheel=[min(s["wheel"][0] for s in scenarios) / G, max(s["wheel"][1] for s in scenarios) / G],
        front=reach(0), side=min((reach(90), reach(-90)), key=lambda x: -1 if x is None else x))


_reference = None


def load_reference_quiet():
    global _reference
    if _reference is None:
        _reference = json.loads(gzip.decompress((HERE / "poses.json.gz").read_bytes()))
    return _reference


def run(jobs):
    workers = min(len(jobs), max(1, (os.cpu_count() or 2) // 2))
    if workers == 1:
        return [evaluate(j) for j in jobs]
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(evaluate, jobs))


def fr(value, digits=1):
    return f"{round(value, digits) + 0.0:.{digits}f}".replace(".", ",")


def table(results):
    def payload(x):
        return "aucune" if x is None else ("≥ 5 kg" if x >= 4.995 else fr(x, 2) + " kg")
    lines = [
        ("Masse à vide", lambda r: fr(r["empty"], 2) + " kg"),
        ("Marge à l'arrêt (≥ 20 mm)", lambda r: fr(r["margins"][1]) + " mm"),
        ("Marge au freinage (≥ 10 mm)", lambda r: fr(r["margins"][2]) + " mm"),
        ("Geste le plus instable", lambda r: r["worst"][2]),
        ("Lest minimum", lambda r: "impossible" if r["lest"] is None else fr(r["lest"]) + " kg"),
        ("Charge par roue", lambda r: ("une roue décolle" if r["wheel"][0] < 0
                                     else f"{fr(r['wheel'][0])} à {fr(r['wheel'][1])} kg")),
        *[(f"Moteur J{i + 1}, tenue / geste", lambda r, i=i: f"{100 * r['use'][i]:.0f} / {100 * r['use_motion'][i]:.0f} %")
          for i in range(5)],
        ("Charge max, bras tendu devant", lambda r: payload(r["front"])),
        ("Charge max, bras tendu de côté", lambda r: payload(r["side"])),
        ("**Verdict**", lambda r: "**" + ("OK" if not r["problems"] else ", ".join(r["problems"])) + "**"),
    ]
    out = ["| | " + " | ".join(r["name"] for r in results) + " |", "|---" * (len(results) + 1) + "|"]
    return "\n".join(out + [f"| {label} | " + " | ".join(f(r) for r in results) + " |" for label, f in lines])


def write_csv(path, results):
    with open(path, "w", encoding="utf-8-sig", newline="") as stream:
        w = csv.writer(stream, delimiter=";", lineterminator="\n")
        w.writerow(["Variante", "Scénario", "Marge nominale (mm)", "Marge haut +10 % (mm)", "Marge freinage (mm)",
                    *[f"J{i} tenue (N·m)" for i in range(1, 6)], *[f"J{i} geste (N·m)" for i in range(1, 6)],
                    "Roue min (kg)", "Roue max (kg)"])
        for r in results:
            for s in r["scenarios"]:
                w.writerow([r["name"], s["label"], *[fr(x, 3) for x in [*s["margins"], *s["stress"], *s["motion"],
                                                                      *np.array(s["wheel"]) / G]]])


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("variantes", nargs="*", help='"Nom: réglage+=valeur, réglage=valeur"')
    cli.add_argument("--balayer", help="réglage=début:fin:pas")
    cli.add_argument("--csv", help="détail par scénario")
    cli.add_argument("--reglages", action="store_true", help="liste des réglages et valeurs actuelles")
    args = cli.parse_args()
    base = defaults(load_reference())
    if args.reglages:
        for name, (key, unit) in SETTINGS.items():
            print(f"{name:18} {base[key]:g} {unit}")
        return
    try:
        jobs = [("Nano actuel", base)] + [parse_variant(v, base) for v in args.variantes]
        if args.balayer:
            m = re.fullmatch(r"(\w+)=([\d.]+):([\d.]+):([\d.]+)", args.balayer)
            if not m or float(m[4]) <= 0 or float(m[3]) < float(m[2]):
                raise ValueError("Balayage attendu : réglage=début:fin:pas")
            count = int((float(m[3]) - float(m[2])) / float(m[4]) + 1e-9) + 1
            if count > 60:
                raise ValueError("60 valeurs au plus par balayage")
            jobs += [parse_variant(f"{m[1]} {x:g}: {m[1]}={x:.6f}", base)
                     for x in float(m[2]) + float(m[4]) * np.arange(count)]
    except ValueError as error:
        cli.error(str(error))
    results = run(jobs)
    print(table(results))
    if args.csv:
        write_csv(args.csv, results)


if __name__ == "__main__":
    main()
