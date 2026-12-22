# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Sweep the drawing through insertion, then couple MuJoCo contacts to arm inverse dynamics."""

import argparse
import ast
import json
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

import mujoco as mj
import numpy as np
from adaptive import cases, strategy
from domestic import ramp, outline
from types import SimpleNamespace
from fused import Fusion
from special import simulate
from forward import GEARS, LIMIT, MAX_SPEED, STALL, HERE


def drawing():
    tree = ast.parse((HERE.parent / "gen_capteurs.py").read_text())
    fn = next(n for n in tree.body if getattr(n, "name", "") == "sculpted_finger")
    branch = next(n for n in fn.body if isinstance(n, ast.If))
    sections = [
        ast.literal_eval(block[0].value) for block in (branch.body, branch.orelse)
    ]
    pivot = next(
        ast.literal_eval(n.value.args[0])
        for n in ast.walk(fn)
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "hinge"
    )
    return sections, np.array(pivot)


SECTIONS, PIVOT = drawing()


def vertices(st):
    a = np.arange(52) * np.pi / 26
    c, s = np.cos(a), np.sin(a)
    return np.array(
        [
            np.stack(
                [
                    np.full_like(a, x),
                    y + ry * np.sign(c) * abs(c) ** (2 / e),
                    z + rz * np.sign(s) * abs(s) ** (2 / e),
                ],
                1,
            )
            for x, y, z, ry, rz, e in st
        ]
    )


def metres(v):
    return " ".join(f"{x * 0.001:.9g}" for x in v.flatten())


class Hand:
    sections = SECTIONS
    contact_arm = 0.0605

    def __init__(self, group, p, shift, obs):
        self.obs = obs
        self.group, self.p, self.shift = group, p, shift
        self.hit = None
        self.samples = []
        self.images = {}
        self.wrench = np.zeros(6)
        self.cloth = group == "cloth"

    def geometry(self, xml):
        root = ET.fromstring(xml)
        assets = ET.SubElement(root, "asset")
        for j, name in enumerate(["palm", "finger"]):
            node = root.find(f".//body[@name='{name}']")
            node.remove(node.find("geom"))
            rings = vertices(self.sections[j]) - j * PIVOT
            if j:
                node.set("pos", metres(PIVOT))
            for k in range(len(rings) - 1):
                key = f"{name}{k}"
                ET.SubElement(assets, "mesh", name=key, vertex=metres(rings[k : k + 2]))
                ET.SubElement(
                    node, "geom", type="mesh", mesh=key, name=key, mass=".001"
                )
        return ET.tostring(root, encoding="unicode")

    def insert(self, m, d, anchor, x):
        self.first = m.geom("patch0" if self.cloth else "vessel").id
        if self.cloth:
            anchor -= self.shift * 0.001
        else:
            m.body("palm").pos[2] -= self.shift * 0.001
        self.roll = (
            0
            if self.cloth
            else np.pi / 2 + 2 * np.arctan2(*m.body("palm").quat[[1, 0]])
        )
        self.distance = 566 if self.cloth else 585
        self.obs.camera = (
            self.distance,
            0 if self.cloth else 1000 * m.body("palm").pos[2],
        )
        for i in range(-2000, 1):
            if not self.cloth and i <= -1000:
                angle = ramp((i + 2000) * 0.001, 1, self.roll)[0] - np.pi / 2
                m.body("palm").quat[:] = [np.cos(angle / 2), np.sin(angle / 2), 0, 0]
                m.jnt_axis[1] = [0, np.cos(angle), -np.sin(angle)]
            delta, _ = ramp((i + 1000) * 0.001, 1, 0.09)
            d.qpos[:2] = (x * 0.001 - 0.09 + delta, anchor)
            mj.mj_forward(m, d)
            self.record(m, d, i, True)
            if self.hit:
                break
        return anchor, x

    def record(self, m, d, i, entry=False):
        palm = d.body("palm")
        for n, c in enumerate(d.contact):
            a, b = sorted(c.geom)
            if not (a == 0 and b < self.first or 0 < a < self.first <= b):
                continue
            if (entry or a == 0) and c.dist < -1e-8:
                self.hit = [
                    m.geom(b if a == 0 else a).name,
                    m.geom(a if a == 0 else b).name,
                    i,
                ]
                break
            if not entry:
                ft = np.zeros(6)
                mj.mj_contactForce(m, d, n, ft)
                # Positive on geom 2. Record the reaction required of the wrist.
                f, t = ft.reshape(2, 3) @ c.frame.reshape(3, 3)
                sign = 1 if c.geom[1] >= self.first else -1
                self.wrench[:3] += sign * f
                self.wrench[3:] += sign * (t + np.cross(c.pos - palm.xpos, f))
        if (i % 10 == 0 and not (entry and i == 0 and not self.hit)) or self.hit:
            if i % 100 == 0 or self.hit:
                # Project solids in the rotating palm frame. Depth overlaps are not contacts.
                axes = palm.xmat.reshape(3, 3)
                view = SimpleNamespace(
                    geom_xpos=(d.geom_xpos - palm.xpos) @ axes,
                    geom_xmat=axes.T @ d.geom_xmat.reshape(-1, 3, 3),
                )
                ids = list(range(self.first, m.ngeom))
                if self.cloth:
                    ids.append(0)
                self.images[i] = [
                    outline(
                        view,
                        k,
                        "cylinder"
                        if m.geom_type[k] == mj.mjtGeom.mjGEOM_CYLINDER
                        else "box",
                        m.geom_size[k],
                        "cloth",
                    )
                    for k in ids
                ]
            self.samples.append(
                (i, palm.xpos.copy(), d.qpos[2], self.wrench.copy() * 0.1)
            )
            self.wrench[:] = 0


def trial(index, shift=0):
    group, key, p, seed = list(cases())[index]
    mode, grip, p = strategy(group, p, {})
    obs = Fusion(group, p, seed, front=mode == "bridge")
    hand = Hand(group, p, shift, obs)
    r = simulate(group, key, p, seed, supervisor=obs, grip=grip, hand=hand)
    return hand, r


def arm_model(pivot=PIVOT):
    root = ET.parse(HERE / "nano-motors.xml").getroot()
    jaw = root.find(".//body[@name='finger']")
    jaw.set("pos", metres(pivot * [-1, -1, 1]))
    jaw.find("joint").set("axis", "0 1 0")
    jaw.find("inertial").attrib.update(
        mass=".035", pos="-.03 0 0", diaginertia=".0001 .0004 .0004"
    )
    root.find(".//body[@name='gripper']/inertial").set("mass", ".085")
    return mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))


ARM = arm_model()


def arm(h, model=ARM):
    # Table at 750 mm. Horizontal tool, stationary pedestal. Both scene bases are right-handed.
    basis = (
        np.diag([-1.0, -1.0, 1.0])
        if h.cloth
        else np.array([[-1.0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]])
    )
    origin = 750 + (4 if h.cloth else h.p[4 if h.group == "handle" else 1] / 2)
    positions = []
    torques = []
    times = []
    goals = []
    loads = []
    for i, xyz, jaw, wrench in h.samples:
        x = (h.distance - 145) * 0.001 + xyz[0]
        z = origin * 0.001 + basis[2] @ xyz
        drop = 1.245 - z
        elbow = -np.arccos(
            (x * x + drop * drop - 0.38**2 - 0.34**2) / (2 * 0.38 * 0.34)
        )
        shoulder = np.arctan2(drop, x) - np.arctan2(
            0.34 * np.sin(elbow), 0.38 + 0.34 * np.cos(elbow)
        )
        roll = ramp((i + 2000) * 0.001, 1, h.roll)[0]
        positions.append([0, 0, 0, 0, shoulder, elbow, -shoulder - elbow, roll, jaw])
        goals.append([-x, 0, z])
        times.append(i * 0.001)
        loads.append(wrench.reshape(2, 3) @ basis.T)
    q = np.array(positions)
    assert np.isfinite(q).all() and np.all(np.diff(times) > 0)
    v = np.gradient(q, times, axis=0)
    a = np.gradient(v, times, axis=0)
    d = mj.MjData(model)
    tip = model.body("gripper").id
    for j, (f, t) in enumerate(loads):
        d.qpos[:], d.qvel[:], d.qacc[:] = q[j], v[j], a[j]
        mj.mj_inverse(model, d)
        assert np.max(abs(d.xpos[tip] - goals[j])) < 1e-8
        effort = d.qfrc_inverse.copy()
        mj.mj_applyFT(model, d, f, t, d.xpos[tip], tip, effort)
        torques.append(effort[2:8])
    tau = np.array(torques)
    speed = v[:, 2:8] * GEARS[:6]
    capacity = np.minimum(
        LIMIT[4:10],
        STALL[4:10] * np.maximum(0, 1 - np.sign(tau) * speed / MAX_SPEED[4:10]),
    )
    deg = np.rad2deg(q[:, 2:8])
    out = (deg < [-180, -110, -80, -140, -95, -180]) | (
        deg > [180, 110, 120, 50, 95, 140]
    )
    failed = (abs(tau) > capacity) | (abs(speed) > MAX_SPEED[4:10]) | out
    assert np.isfinite(tau).all()
    # Keep peaks and the first motor violation even if they fall between display samples.
    keep = set(range(0, len(q), 10)) | {len(q) - 1} | set(abs(tau).argmax(axis=0))
    if failed.any():
        keep.add(np.where(failed)[0][0])
    trace = []
    for j in sorted(keep):
        trace.append(
            [
                round(times[j] * 1000) + 2000,
                *np.round(deg[j], 3),
                round(np.rad2deg(q[j, -1]), 2),
                *np.round(tau[j], 4),
                *np.round(speed[j] * 30 / np.pi, 2),
            ]
        )
    return dict(
        trace=trace,
        images=h.images,
        hold=round(abs(tau[-1, 4]), 4)
        if times[-1] >= 3 and abs(times[-1] - 3) < 0.001
        else None,
        peak=abs(tau).max(axis=0).round(5).tolist(),
        rpm=(abs(speed).max(axis=0) * 30 / np.pi).round(2).tolist(),
        bad=(np.where(failed.any(axis=0))[0] + 1).tolist(),
    )


def run(index):
    record = []
    for shift in (0, 2, 3):
        h, r = trial(index, shift)
        frames = r["frames"]
        info = arm(h) if h.samples else {}
        if r["status"] == "held":
            # Reaction force at rest must account for the entire freely suspended object.
            weight = h.p[2 if h.cloth else 5] * 0.00981
            actual = np.mean([w[2 if h.cloth else 1] for *_, w in h.samples[-10:]])
            assert abs(actual - weight) < 0.06, (index, actual, weight)
        row = dict(
            status=r["status"],
            decision=r.get("decision"),
            alert=h.obs.alert,
            hit=h.hit,
            height=frames[10]["height"] if len(frames) > 10 else None,
            move=frames[-1]["movement"] if frames else None,
            **info,
        )
        record.append(row)
        print(
            index,
            shift,
            row["status"],
            row["height"],
            h.hit,
            info.get("bad"),
            info.get("peak"),
            flush=True,
        )
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(run, range(36)))
    for row in rows:
        for r in row:
            if r["status"] == "blocked":
                continue
            assert len(r["peak"]) == 6 and r["trace"][0][0] == 0
            assert r["trace"][-1][0] - 2000 in r["images"]
            assert all(a[0] < b[0] for a, b in zip(r["trace"], r["trace"][1:]))
            if r["status"] == "held":
                assert abs(r["move"] - 100) <= 5
    assert sum(row[0]["status"] == "collision" for row in rows) == 23
    assert all(row[2]["status"] != "collision" for row in rows)
    assert rows[4][0]["bad"] == [5] and rows[4][0]["height"] < 27
    assert rows[13][2]["status"] == "held" and not rows[13][2]["bad"]
    assert rows[15][2]["alert"] == "lag"
    assert all(row[1]["status"] != "collision" for row in rows)
    for k in range(3):
        valid = [
            i
            for i, row in enumerate(rows)
            if row[k]["status"] == "held" and not row[k]["bad"]
        ]
        assert valid == [[], [12, 13], [13]][k]
        # Independent check at rest, including the hand's own moment.
        assert abs(rows[4][k]["hold"] - (0.65 * 0.145 + 0.12 * 0.1) * 9.81) < 0.02
    labels = [dict(group=g, key=k, p=p) for g, k, p, _ in cases()]
    body = (
        "const motionData = "
        + json.dumps(
            dict(
                rows=rows,
                labels=labels,
                sections=SECTIONS,
                pivot=PIVOT.tolist(),
                limit=LIMIT[4:10].tolist(),
            ),
            allow_nan=False,
            separators=(",", ":"),
        )
        + ";\n"
    )
    dest = HERE / "motion-data.js"
    if args.write:
        dest.write_text(body)
    else:
        assert dest.read_text() == body
