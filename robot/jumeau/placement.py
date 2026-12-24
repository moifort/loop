# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "scipy"]
# ///
"""Compare sensor positions on Nano inside a scanned room.

Usage: uv run robot/jumeau/placement.py <folder of nano-scene.xml and run.npz> <out.json>

Ideal rays against the shapes of the MuJoCo scene, no optical noise. Lengths in metres, X to the front of Nano.
A sensor sees an obstacle in time when its own reading along the way is at most 5 cm longer than the true gap.
"""
import base64
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mujoco as mj
import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
THETAS = (120, 135, 150, 165)
HEIGHTS = (.10, .135, .153)
WAYS = ("avant", "arrière", "gauche", "droite")
RUN = [100, -140, 40]          # Posture of the first run, MuJoCo angles of J3, J4 and J5 (down is positive).
COMPACT = [65, 120, -75]       # "Repli compact" of ai/discovery.js.
RADII = (.037, .033, .027)
rad = np.radians


def arm(q):
    """Joints J3, J4, J5 and tip in the plane of the S."""
    p, a = [np.array([0, 1.245])], 0
    for l, t in zip((.38, .34, .143), q):
        a -= rad(t)
        p.append(p[-1] + l * np.array([np.cos(a), np.sin(a)]))
    return np.array(p)


def beads(q, step=.015):
    p, out, r = arm(q), [], []
    for i in range(3):
        n = int(np.linalg.norm(p[i + 1] - p[i]) / step) + 1
        out.append(p[i] + np.linspace(0, 1, n)[:, None] * (p[i + 1] - p[i]))
        r += [RADII[i]] * n
    return np.concatenate(out), np.array(r)


def spine():
    a = rad(np.arange(90, 271, 3))
    top = np.stack([.261 * np.cos(a), .984 + .261 * np.sin(a)], 1)
    b = rad(np.arange(-90, 91, 3))
    return np.concatenate([top, np.stack([.261 * np.cos(b), .462 + .261 * np.sin(b)], 1)])


def eye(theta):
    """V01 on the inner arch of S3: place and direction in the plane of the S."""
    p = rad(180 - theta)
    look = np.array([np.cos(p), -np.sin(p)])
    return np.array([0, .984]) - .221 * look, look


def rays(fov, w, h, look):
    u = np.tan(rad(fov[0] / 2)) * ((np.arange(w) + .5) * 2 / w - 1)
    v = np.tan(rad(fov[1] / 2)) * (1 - (np.arange(h) + .5) * 2 / h)
    f, top = np.array([look[0], 0, look[1]]), np.array([-look[1], 0, look[0]])
    d = f + u[None, :, None] * np.array([0, -1, 0]) + v[:, None, None] * top
    d = d.reshape(-1, 3)
    return d / np.linalg.norm(d, axis=1, keepdims=True)


def hidden(theta, q, fov=(90, 65), w=56, h=36):
    """Rays of V01 stopped by the arm."""
    o, look = eye(theta)
    d = rays(fov, w, h, look)
    p, r = beads(q)
    v = np.stack([p[:, 0] - o[0], 0 * p[:, 0], p[:, 1] - o[1]], 1)
    t = d @ v.T
    return ((t > 0) & ((v**2).sum(1) - t**2 < r**2)).any(1)


def postures():
    """Arm postures inside the footprint of the base, clear of the S, that hide V01 least. For each angle of V01."""
    s, found = spine(), []
    for q in itertools.product(range(-80, 111, 10), range(-130, 131, 10), range(-120, 121, 15)):
        p, r = beads(q)
        if abs(p[:, 0]).max() > .325 or p[:, 1].max() > 1.75 or p[:, 1].min() < .30:
            continue
        far = p[9:]                    # The root of the arm sits in the fork of S3.
        gap = (np.linalg.norm(far[:, None] - s, axis=2).min(1) - .048 - r[9:]).min()
        # Forearm and hand against the upper arm.
        fold = np.linalg.norm(p[34:, None] - p[None, :18], axis=2).min() - .07
        if gap > .02 and fold > .01:
            found.append((q, gap, p[:, 1].max()))
    best = {}
    for t in THETAS:
        scored = sorted((hidden(t, q, w=20, h=13).mean(), top, -gap, q) for q, gap, top in found)
        best[t] = [dict(q=list(q), hidden=round(float(hidden(t, q).mean()), 3), gap=round(-g, 3), top=round(float(top), 3)) for m, top, g, q in scored[:3]]
    return len(found), best


class Room:
    def __init__(self, xml):
        self.m = mj.MjModel.from_xml_path(xml)
        self.d = mj.MjData(self.m)
        m, d = self.m, self.d
        b = m.body("base").id
        for g in range(m.ngeom):       # Only the room answers. Nano's own masks are added apart.
            if m.body_rootid[m.geom_bodyid[g]] == b:
                m.geom_group[g] = 5
        self.start = m.body_pos[b][:2].copy()
        q = m.body_quat[b]
        a = 2 * np.arctan2(q[3], q[0]) + np.pi       # The front of Nano is -X of its base.
        self.turn = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        mj.mj_forward(m, d)
        self.group = np.array([1, 1, 1, 1, 1, 0], np.uint8)

    def cast(self, at, o, d, far):
        """Points hit, in the frame of Nano standing at `at`, NaN when nothing answers."""
        o = np.asarray(o, float)
        w = (d @ self.turn.T)
        e = self.turn @ o + [*at, 0]
        ids, dist = np.empty(len(d), np.int32), np.empty(len(d))
        mj.mj_multiRay(self.m, self.d, e, w.ravel(), self.group, True, -1, ids, dist, None, len(d), far)
        dist[(ids < 0) | (dist > far)] = np.nan
        return o + dist[:, None] * d


def surface(room, step=.02):
    """Points on every shape of the room, with their body."""
    m, d, out, who = room.m, room.d, [], []
    rng = np.random.default_rng(1)
    sys.path.insert(0, str(Path.home() / "Code/room-scan/Scripts"))
    from twin_web import shape
    for g in range(m.ngeom):
        if m.geom_group[g] == 5 or m.geom_type[g] == mj.mjtGeom.mjGEOM_PLANE:
            continue
        v, f = shape(m, g)
        v = np.asarray(v) @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g]
        t = v[np.asarray(f)]
        n = np.ceil(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2 / step**2 * 2).astype(int)
        t = np.repeat(t, n, axis=0)
        a, b = rng.random((2, len(t), 1))
        over = a + b > 1
        a, b = np.where(over, 1 - a, a), np.where(over, 1 - b, b)
        out.append(t[:, 0] + a * (t[:, 1] - t[:, 0]) + b * (t[:, 2] - t[:, 0]))
        who.append(np.full(len(t), m.geom_bodyid[g]))
    return np.concatenate(out), np.concatenate(who)


def silhouette():
    """Farthest reach of Nano to the front, back and sides on a 2 cm grid, from the 3D plan."""
    s = (HERE.parent / "plan-3d-data.js").read_text()
    plan = json.loads(s[s.index("{"):].rstrip().rstrip(";"))
    pts = []
    def put(mesh, move=lambda v: v):
        v = np.frombuffer(base64.b64decode(mesh["v"]), "<i2").reshape(-1, 3) / plan["scale"] / 1000
        f = np.frombuffer(base64.b64decode(mesh["f"]), "<u2").reshape(-1, 3)
        t = move(v)[f]
        pts.extend([t.reshape(-1, 3), t.mean(1), (t[:, 0] + t[:, 1]) / 2, (t[:, 1] + t[:, 2]) / 2, (t[:, 0] + t[:, 2]) / 2])
    for x in plan["meshes"]:
        if x["frame"] < 2:
            put(x)
    for x in plan["corner"]:
        for i in (-1, 1):
            for j in (-1, 1):
                put(x, lambda v: (v + [.25, 0, 0]) * [i, j, 1])
    # Base cover, 650 × 270 mm up to 169 mm, and the folded arm as a slab.
    g = np.arange(-1, 1.001, .02)
    for hx, hy, z0, z1 in ((.325, .135, .03, .169), (.325, .04, .9, 1.35)):
        for z in np.arange(z0, z1, .01):
            pts += [np.stack([hx * s + 0 * g, hy * g, 0 * g + z], 1) for s in (-1, 1)] + [np.stack([hx * g, hy * s + 0 * g, 0 * g + z], 1) for s in (-1, 1)]
    p = np.concatenate(pts)
    out = []
    for axis, sign in ((0, 1), (0, -1), (1, 1), (1, -1)):
        grid = np.full((60, 80), -np.inf)
        a = np.floor(p[:, 1 - axis] / .02).astype(int) + 30
        z = np.floor(p[:, 2] / .02).astype(int)
        np.maximum.at(grid, (a.clip(0, 59), z.clip(0, 79)), sign * p[:, axis])
        out.append(grid)
    return out


SENSORS = ([(.325, 0, 0), (-.325, 0, 180)] + [(x, s * .135, s * 90) for x in (-.165, .165) for s in (1, -1)] + [(0, s * .135, s * 90) for s in (1, -1)])


def probe(room, at, x, y, heading, z=.069):
    d = rays((45, 45), 8, 8, np.array([1., 0.]))
    h = rad(heading)
    d = d @ np.array([[np.cos(h), np.sin(h), 0], [-np.sin(h), np.cos(h), 0], [0, 0, 1]])
    return room.cast(at, (x, y, z), d, .8)


def beam(room, at, z, x=-.26):
    a = np.arange(500) * 2 * np.pi / 500
    deg = np.degrees((a + np.pi) % (2 * np.pi) - np.pi)
    ok = ~((abs(deg) < 3.366) | ((abs(deg) > 7.188) & (abs(deg) < 9.387)))
    a = a[ok]
    return room.cast(at, (x, 0, z), np.stack([np.cos(a), np.sin(a), 0 * a], 1), 12)


def scene(room, at, theta, q, turn=0):
    """Depth of V01, S3 turned by `turn` degrees around J2, 26 cm behind the middle."""
    o, look = eye(theta)
    d = rays((90, 65), 56, 36, look)[~hidden(theta, q)]
    o = np.array([o[0], 0, o[1]])
    c, s = np.cos(rad(turn)), np.sin(rad(turn))
    r = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    axis = np.array([-.261, 0, 0])
    p = room.cast(at, axis + r @ (o - axis), d @ r.T, 5)
    return p


def reading(points, way):
    """Gap to the nearest reading in the lane swept by the cover."""
    axis, sign = ((0, 1), (0, -1), (1, 1), (1, -1))[way]
    half, reach = (.135, .325) if axis == 0 else (.325, .135)
    p = points[np.isfinite(points[:, 0])]
    p = p[(p[:, 2] > .03) & (abs(p[:, 1 - axis]) < half)]
    gap = sign * p[:, axis] - reach
    gap = gap[gap > -.02]
    return float(gap.min()) if len(gap) else np.inf


def stand(job):
    xml, at, best = job
    room = Room(xml)
    global CLOUD
    if "CLOUD" not in globals():
        CLOUD = (*surface(room), silhouette())
    pts, who, outline = CLOUD
    p = (pts - [*at, 0]) @ room.turn
    row = []
    seen = {f"V05 z{round(z * 1000)}": beam(room, at, z) for z in HEIGHTS}
    near = [probe(room, at, *s) for s in SENSORS]
    seen["V06 ×6"], seen["V06 ×8"] = np.concatenate(near[:6]), np.concatenate(near)
    seen["V06 ×6 z120"] = np.concatenate([probe(room, at, *s, z=.12) for s in SENSORS[:6]])
    for t in THETAS:
        seen[f"V01 {t}"] = scene(room, at, t, best[t])
    seen["V01 135 essai"] = scene(room, at, 135, RUN)
    for way in range(4):
        axis, sign = ((0, 1), (0, -1), (1, 1), (1, -1))[way]
        a, z = np.floor(p[:, 1 - axis] / .02).astype(int) + 30, np.floor(p[:, 2] / .02).astype(int)
        ok = (a >= 0) & (a < 60) & (z >= 1) & (z < 80)
        gap = np.full(len(p), np.inf)
        gap[ok] = sign * p[ok, axis] - outline[way][a[ok], z[ok]]
        gap[gap < -.05] = np.inf
        k = int(gap.argmin())
        if gap[k] > .5:
            continue
        row.append(dict(way=way, gap=float(gap[k]), z=float(p[k, 2]), body=room.m.body(int(who[k])).name,
                        read={n: reading(v, way) for n, v in seen.items()}))
    return row


def coverage(job):
    """Share of the furniture within 5 cm of a fused point, along the entry leg."""
    xml, stops, theta, q, z, sides = job
    room = Room(xml)
    cubes = {}
    def add(points, at, k, name):
        w = points[np.isfinite(points[:, 0])] @ room.turn.T + [*at, 0]
        w = w[w[:, 2] > .03]
        for c in {(name, *v) for v in np.floor(w / .05).astype(int).tolist()}:
            cubes.setdefault(c, set()).add(k)
        kept.append((name, w))
    kept = []
    for k, at in enumerate(stops):
        if z:
            add(beam(room, at, z), at, k, "C")
        if theta:
            add(scene(room, at, theta, q), at, k, "V")
    for j, at in enumerate(sides):
        for t in (-90, 90):
            for twice in (0, 1):
                add(scene(room, at, theta, q, t), at, 1000 + 4 * j + twice + t, "S")
    good = {c for c, s in cubes.items() if len(s) > 1}
    pts = np.concatenate([w[[(n, *v) in good for v in np.floor(w / .05).astype(int).tolist()]] for n, w in kept if len(w)])
    s, who = surface(room, .03)
    names = np.array([room.m.body(int(b)).name for b in who])
    up = (s[:, 2] > .03) & (s[:, 2] < 1.14) & ~np.isin(names, ["murs", "fenetre", "porte", "rideau", "world"])
    near = cKDTree(pts).query(s[up], distance_upper_bound=.05)[0] < .05
    return round(100 * float(near.mean()), 1)


def main():
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    xml = str(folder / "nano-scene.xml")
    run = np.load(folder / "run.npz")
    count, best = postures()
    pick = {t: best[t][0]["q"] for t in THETAS}
    masks = {f"{t} {n}": round(100 * float(hidden(t, q, fov).mean()), 1) for t in THETAS for n, q, fov in
             (("essai", RUN, (90, 65)), ("compact", COMPACT, (90, 65)), ("dégagé", pick[t], (90, 65)), ("dégagé couleur", pick[t], (86, 55)))}
    free, lo, cell = run["free"], run["lo"], float(run["cell"])
    cells = np.argwhere(free)
    rng = np.random.default_rng(7)
    places = [lo + c * cell for c in cells[rng.permutation(len(cells))[:240]]]
    room = Room(xml)
    base = room.m.body("base").id
    legs = json.loads(str(run["results"]))["legs"]
    trip = run["poses"][:legs[0]["frames"]:12, base, :2]
    # Stops of the trip where S3 and the folded arm can turn: 60 cm free around J2 between 0.9 and 1.8 m.
    s, _ = surface(room)
    high = cKDTree(s[(s[:, 2] > .85) & (s[:, 2] < 1.8)][:, :2])
    axis = [t + (room.turn @ [-.261, 0, 0])[:2] for t in trip]
    room_to_turn = [float(high.query(a)[0]) for a in axis]
    roomy = [t for t, g in zip(trip, room_to_turn) if g > .62]
    sides = roomy[::max(1, len(roomy) // 3)][:3]
    jobs = {"C1 seul 153": (None, None, .153, []), "C1 seul 135": (None, None, .135, []), "C1 + V01 135 essai": (135, RUN, .153, [])}
    for t in THETAS:
        jobs[f"C1 + V01 {t} dégagé"] = (t, pick[t], .153, [])
        jobs[f"C1 + V01 {t} dégagé + côtés"] = (t, pick[t], .153, sides)
    with ProcessPoolExecutor(5) as pool:
        cover = pool.map(coverage, [(xml, trip, *j) for j in jobs.values()])
        rows = [r for part in pool.map(stand, [(xml, p, pick) for p in places], chunksize=12) for r in part]
        cover = dict(zip(jobs, cover))
    table = {}
    for n in rows[0]["read"]:
        table[n] = {}
        for w, name in enumerate(WAYS):
            mine = [r for r in rows if r["way"] == w]
            table[n][name] = [sum(r["read"][n] <= r["gap"] + .05 for r in mine), len(mine)]
    combos = {"V05+V06+V01 essai": ("V05 z153", "V06 ×6", "V01 135 essai"), "V05+V06": ("V05 z153", "V06 ×6"), "V05+V06+V01": ("V05 z153", "V06 ×6", "V01 135"), "V05 135+V06+V01": ("V05 z135", "V06 ×6", "V01 135"),
              "V05+V06×8+V01": ("V05 z153", "V06 ×8", "V01 135"), "V05+V06+V01 150": ("V05 z153", "V06 ×6", "V01 150")}
    missed = {}
    for n, names in combos.items():
        table[n] = {}
        for w, name in enumerate(WAYS):
            mine = [r for r in rows if r["way"] == w]
            bad = [r for r in mine if min(r["read"][k] for k in names) > r["gap"] + .05]
            table[n][name] = [len(mine) - len(bad), len(mine)]
            for r in bad:
                k = (n, name, r["body"])
                missed.setdefault(k, []).append((r["z"], min(r["read"][x] for x in names) - r["gap"]))
    misses = [dict(set=k[0], way=k[1], body=k[2], count=len(v), z=round(float(np.median([a for a, _ in v])), 3), late=round(float(np.median([b for _, b in v])), 3)) for k, v in missed.items()]
    data = dict(places=len(places), postures=count, best=best, masks=masks, table=table, misses=misses, coverage=cover, turn=dict(best=max(room_to_turn), stops=len(roomy), used=len(sides)))
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    for k in ("postures", "best", "masks", "turn", "coverage"):
        print(k, json.dumps(data[k], ensure_ascii=False))
    for n, r in table.items():
        print(f"{n:22}", "  ".join(f"{w} {a}/{b} ({100 * a / b:.0f} %)" for w, (a, b) in r.items()))
    for x in sorted(misses, key=lambda x: -x["count"])[:30]:
        print(x)


if __name__ == "__main__":
    main()
