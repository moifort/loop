# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5", "scipy"]
# ///
"""First use of Nano in a room: it comes in without a map, explores with its own sensors and saves the map.

Usage: uv run robot/jumeau/setup_scan.py <scene.py> <folder of nano-scene.xml> <out.js> [seed]
Also writes the saved map next to <out.js>, as <name>-carte.json. With a seed, only prints the results.

MuJoCo moves the robot with the limited torques of its motors. The driver never reads the true place of Nano nor the
shapes of the room: it only gets odometry with a drift, the echoes of the C1 and the depth images of V01.
The truth is used at the end, to judge the map. The model has no rotation of the base: heading is not tested while driving.
"""
import base64
import heapq
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mujoco as mj
import numpy as np
from scipy.ndimage import binary_closing, binary_dilation, distance_transform_edt, label
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent / "mujoco"), str(Path.home() / "Code/room-scan/Scripts")]
from forward import GEARS, KD, KP, LIMIT, MAX_SPEED, STALL  # noqa: E402
from placement import Room, eye, rays, surface  # noqa: E402
from twin import load_scene  # noqa: E402

ARM = [-40, 130, 75]           # Clears the view of V01, from placement.py.
CUBE, LOW, HIGH = .05, .03, 1.60
LO, SHAPE = np.array([-1.6, -3.2, 0]), (92, 124, 32)
HALF, MARGIN = np.array([.135, .325]), .04     # Base across X and along Y of the room: Nano keeps one heading.
SPEED, ACCEL, TURN = .15, .25, math.radians(35)
ERROR_C1, ERROR_V01, DRIFT = .03, .005, np.array([1.015, .985])
FPS, DT = 10, .002
LOOKS = (-135, -90, -45, 45, 90, 135)
W, H = 112, 72


class Map:
    """What Nano knows. Everything is in the frame of its first position."""

    def __init__(self):
        self.sum = np.zeros((2, *SHAPE, 3))
        self.n = np.zeros((2, *SHAPE), int)
        self.last = np.full((2, *SHAPE), -1)
        self.when = np.full((2, *SHAPE), -1)       # Confirmed by a second reading.
        self.floor = np.full(SHAPE[:2], -1)
        self.open = np.zeros(SHAPE[:2], bool)       # The C1 went through.

    def cells(self, p, size=3):
        c = np.floor((p[:, :size] - LO[:size]) / CUBE).astype(int)
        return c, ((c >= 0) & (c < SHAPE[:size])).all(1)

    def add(self, sensor, p, k):
        flat = p[p[:, 2] < LOW]
        c, ok = self.cells(flat, 2)
        c = c[ok]
        new = self.floor[c[:, 0], c[:, 1]] < 0
        self.floor[c[new, 0], c[new, 1]] = k
        p = p[(p[:, 2] >= LOW) & (p[:, 2] < HIGH)]
        c, ok = self.cells(p)
        p, c = p[ok], c[ok]
        i = (np.full(len(c), sensor), *c.T)
        np.add.at(self.sum, i, p)
        np.add.at(self.n, i, 1)
        again = (self.last[i] >= 0) & (self.last[i] != k) & (self.when[i] < 0)
        self.when[tuple(a[again] for a in i)] = k
        self.last[i] = k

    def pierce(self, o, ends):
        """Cells crossed by the beam of the C1, short of the echo."""
        t = np.arange(0, 6, .035)
        d = ends - o
        l = np.linalg.norm(d, axis=1, keepdims=True)
        p = o + d[:, None] / l[:, None] * t[None, :, None]
        c, ok = self.cells(p[t[None] < l - .08], 2)
        self.open[c[ok, 0], c[ok, 1]] = True

    def points(self, sensor=None):
        ok = self.when >= 0
        if sensor is not None:
            ok = ok & (np.arange(2) == sensor)[:, None, None, None]
        return self.sum[ok] / self.n[ok][:, None]


class Driver:
    def __init__(self, scene, folder):
        self.m = mj.MjModel.from_xml_path(str(folder / "nano-scene.xml"))
        self.d = mj.MjData(self.m)
        m, d = self.m, self.d
        self.base = m.body("base").id
        self.mine = np.array([m.body_rootid[b] == self.base for b in m.geom_bodyid])
        self.sol = m.geom("sol").id
        q = m.body_quat[self.base]
        a = 2 * math.atan2(q[3], q[0])
        self.to_base = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        a += math.pi
        self.turn = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        self.home = m.body_pos[self.base][:2].copy()
        self.q = np.r_[0, 0, np.radians([0, 0, *ARM, 0, 0])]
        d.qpos[:9] = self.q
        mj.mj_forward(m, d)
        wheels = m.nu - 7
        drive = np.zeros((wheels, 2))
        for w in range(wheels):
            s = m.tendon_adr[w]
            for k in range(s, s + m.tendon_num[w]):
                drive[w, m.wrap_objid[k]] = m.wrap_prm[k]
        self.share = np.linalg.pinv(drive.T)
        self.rng = np.random.default_rng(12)
        self.est, self.seen = self.home.copy(), self.home.copy()   # Estimate, and true place at the last odometry.
        self.map, self.k, self.step = Map(), 0, 0
        self.poses, self.errors, self.path, self.states = [], [], [], []
        self.contacts, self.load, self.stage = {}, np.zeros(m.nu), []
        self.fence, self.door = scene.DOOR[0][1], np.mean(scene.DOOR, 0)
        self.reference = None
        self.deep = rays((90, 65), W, H, eye(135)[1])
        b = np.arange(500) * 2 * np.pi / 500
        deg = abs((np.degrees(b) + 180) % 360 - 180)
        b = b[~((deg < 3.366) | ((deg > 7.188) & (deg < 9.387)))]
        self.flat = np.stack([np.cos(b), np.sin(b), 0 * b], 1)
        self.groups = np.ones(6, np.uint8)
        self.tried = np.zeros(SHAPE[:2], int)
        self.trust = []

    # ------------------------------------------------ the body
    def true(self):
        return self.to_base.T @ self.d.qpos[:2] + self.home

    def drive(self, target, speed, pan=0., pan_speed=0.):
        """2 ms of motion towards a target in Nano's own estimate."""
        m, d = self.m, self.d
        mj.mj_step1(m, d)
        q, v = self.q.copy(), np.zeros(9)
        q[:2] = d.qpos[:2] + self.to_base @ (np.asarray(target) - self.est)
        v[:2] = self.to_base @ speed
        q[3], v[3] = pan, pan_speed
        want = KP * (q - d.qpos[:9]) + KD * (v - d.qvel[:9]) + d.qfrc_bias[:9]
        command = np.r_[self.share @ want[:2], want[2:]]
        rate = np.r_[d.actuator_velocity[:4], d.qvel[2:9] * GEARS] / MAX_SPEED
        d.ctrl[:] = np.clip(command, -np.clip(STALL * (1 + rate), 0, LIMIT), np.clip(STALL * (1 - rate), 0, LIMIT))
        mj.mj_step2(m, d)
        self.load = np.maximum(self.load, abs(d.ctrl) / LIMIT)
        s = self.step
        if s % 5 == 0:
            now = self.true()
            self.est += (now - self.seen) * DRIFT + self.rng.normal(0, 2e-5, 2)
            self.seen = now
            for i in range(d.ncon):
                a, b = d.contact[i].geom
                if self.mine[a] != self.mine[b] and self.sol not in (a, b):
                    n = m.body(m.geom_bodyid[b if self.mine[a] else a]).name
                    self.contacts[n] = self.contacts.get(n, 0) + 1
        if s % 50 == 0:
            self.laser()
            self.poses.append(np.hstack([d.xpos, d.xquat]).astype(np.float32))
            self.errors.append(self.est - self.true())
            self.states.append(d.qpos[:9].copy())
            self.path.append(self.est.copy())
            if self.k % 5 == 0:
                self.camera()
            self.k += 1
        self.step += 1

    # ------------------------------------------------ the sensors
    def cast(self, o, d, skip, far):
        ids, dist = np.empty(len(d), np.int32), np.empty(len(d))
        mj.mj_multiRay(self.m, self.d, np.asarray(o, float), np.ascontiguousarray(d).ravel(), self.groups, True, skip, ids, dist, None, len(d), far)
        ok = (ids >= 0) & (dist <= far)
        ok[ok] = ~self.mine[ids[ok]]
        return dist, ok

    def laser(self):
        at = self.true()
        o = self.turn @ [-.26, 0, .153] + [*at, 0]
        w = self.flat @ self.turn.T
        dist, ok = self.cast(o, w, self.base, 12)
        r = dist[ok] + self.rng.uniform(-ERROR_C1, ERROR_C1, ok.sum())
        p = r[:, None] * w[ok]                      # From the sensor.
        here = np.array([*self.est, 0]) + self.turn @ [-.26, 0, .153]
        if self.reference is not None:
            near, i = self.reference[0].query((p + here)[:, :2])
            use = near < .12
            n = self.reference[1][i[use]]
            e = ((self.reference[0].data[i[use]] - (p + here)[use, :2]) * n).sum(1)
            A = n.T @ n + np.eye(2) * 4             # Weak where the walls say nothing.
            fix = np.linalg.solve(A, n.T @ e)
            self.est = self.est + .25 * np.clip(fix, -.03, .03)
            here[:2] = self.est + (self.turn @ [-.26, 0, 0])[:2]
            self.trust.append(float(use.mean()))
        self.map.add(0, p + here, self.k)
        silent = ~ok
        ends = np.concatenate([(p + here)[:, :2], (here + 4 * w[silent])[:, :2]])
        self.map.pierce(here[:2], ends)
        if self.k % 10 == 5:
            c = self.map.points(0)[:, :2]
            tree = cKDTree(c)
            _, i = tree.query(c, k=min(7, len(c)))
            q = c[i] - c[i].mean(1, keepdims=True)
            _, v = np.linalg.eigh(np.einsum("nki,nkj->nij", q, q))
            self.reference = tree, v[:, :, 0]

    def camera(self):
        """Depth of V01, from the true pose of S3, placed with the estimate and the angle read at J2."""
        o, _ = eye(135)
        pan = self.d.qpos[3]
        c, s = math.cos(pan), math.sin(pan)
        r = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        axis = np.array([-.261, 0, 0])
        local = axis + r @ (np.array([o[0], 0, o[1]]) - axis)
        w = self.deep @ (self.turn @ r).T
        dist, ok = self.cast(self.turn @ local + [*self.true(), 0], w, self.m.body("s3").id, 5)
        ok &= dist > .1
        z = dist[ok] + self.rng.uniform(-ERROR_V01, ERROR_V01, ok.sum())
        self.map.add(1, z[:, None] * w[ok] + self.turn @ local + [*self.est, 0], self.k)

    # ------------------------------------------------ the decisions
    def grids(self):
        """Where Nano may stand: nothing within its footprint and margin, and every cell of floor seen."""
        g = self.map
        x = LO[0] + (np.arange(SHAPE[0]) + .5) * CUBE
        y = LO[1] + (np.arange(SHAPE[1]) + .5) * CUBE
        block = np.zeros(SHAPE[:2], bool)
        for p in np.unique(np.round(g.points()[:, :2], 2), axis=0):
            a = abs(x - p[0]) < HALF[0] + MARGIN
            b = abs(y - p[1]) < HALF[1] + MARGIN
            block[np.ix_(a, b)] = True
        floor = g.floor >= 0
        # The start is free: the person put Nano there. Just ahead, S1 hides 30 cm of floor from V01: the C1 answers for it.
        floor |= (abs(x - self.home[0]) < HALF[0] + .12)[:, None] & (abs(y - self.home[1]) < HALF[1] + .12)[None]
        floor |= g.open & ((x[:, None] - self.home[0]) ** 2 + (y[None] - self.home[1]) ** 2 < .8**2)
        floor = binary_closing(floor, np.ones((3, 3)))
        safe = ~block
        # A cell of floor never seen blocks every place whose footprint covers it.
        pad = np.zeros((SHAPE[0] + 1, SHAPE[1] + 1), int)
        pad[1:, 1:] = np.cumsum(np.cumsum(~floor, 0), 1)
        hx, hy = (int(HALF[0] / CUBE), int(HALF[1] / CUBE))
        a0, a1 = np.clip(np.arange(SHAPE[0]) - hx, 0, None), np.clip(np.arange(SHAPE[0]) + hx + 1, None, SHAPE[0])
        b0, b1 = np.clip(np.arange(SHAPE[1]) - hy, 0, None), np.clip(np.arange(SHAPE[1]) + hy + 1, None, SHAPE[1])
        count = pad[a1][:, b1] - pad[a0][:, b1] - pad[a1][:, b0] + pad[a0][:, b0]
        return safe & (count == 0), floor

    def center(self, c):
        return LO[:2] + (np.array(c) + .5) * CUBE

    def reach(self, free, at):
        start = tuple(np.floor((np.asarray(at) - LO[:2]) / CUBE).astype(int))
        if not free[start]:
            near = np.argwhere(free)
            start = tuple(near[np.linalg.norm(near - start, axis=1).argmin()])
        room = distance_transform_edt(free) * CUBE
        cost, back, queue = {start: 0.}, {}, [(0., start)]
        while queue:
            c, cell = heapq.heappop(queue)
            if c > cost[cell]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = cell[0] + dx, cell[1] + dy
                if not (0 <= n[0] < SHAPE[0] and 0 <= n[1] < SHAPE[1]) or not (free[n] and free[n[0], cell[1]] and free[cell[0], n[1]]):
                    continue
                v = c + math.hypot(dx, dy) * CUBE * (1 + .06 / room[n])
                if v < cost.get(n, math.inf):
                    cost[n], back[n] = v, cell
                    heapq.heappush(queue, (v, n))
        return cost, back

    def turnable(self, at, solid, known):
        """Angles S3 can reach there: nothing between 0.85 and 1.6 m in the sector it sweeps, all of it already seen."""
        axis = at + (self.turn @ [-.261, 0, 0])[:2]
        g = np.stack(np.meshgrid(*[np.arange(n) for n in SHAPE[:2]], indexing="ij"), -1)
        v = LO[:2] + (g + .5) * CUBE - axis
        rho = np.linalg.norm(v, axis=2)
        ahead = np.degrees(np.arctan2(*(v @ self.turn[:2, :2])[..., ::-1].transpose(2, 0, 1)))
        out = []
        for a in LOOKS:
            lo, hi = min(0, a) - 12, max(0, a) + 12
            zone = (rho < .66) & (ahead > lo) & (ahead < hi)
            if not (zone & solid).any() and known[zone].mean() > .93:
                out.append(a)
        return out

    def room(self):
        """Cells joined to the doorway without going back out of it: what shows through another opening is left out."""
        y = LO[1] + (np.arange(SHAPE[1]) + .5) * CUBE
        g = self.map
        parts, _ = label((g.open | (g.floor >= 0)) & (y > self.fence)[None] & ~self.walls())
        a, b = self.cells_of(self.door + [0, .3])
        return parts == parts[a, b] if parts[a, b] else np.zeros(SHAPE[:2], bool)

    def walls(self):
        """What stands higher than 50 cm and the outline of the C1."""
        g = self.map
        return binary_closing((g.when[1][:, :, 10:] >= 0).any(2) | (g.when[0] >= 0).any(2), np.ones((3, 3)))

    def cells_of(self, p):
        return np.floor((np.asarray(p) - LO[:2]) / CUBE).astype(int)

    def bare(self):
        """Outline found by the C1 where V01 has given no height yet."""
        near = binary_dilation((self.map.when[1] >= 0).any(2), np.ones((3, 3)))
        return (self.map.when[0] >= 0).any(2) & ~near & binary_dilation(self.room(), np.ones((3, 3))) & (self.tried < 2)

    def unseen(self, floor):
        """Floor the C1 found open inside the room, that V01 has not looked at yet."""
        low = (self.map.when >= 0).any((0, 3))
        return self.map.open & ~floor & ~low & self.room() & (self.tried < 3)

    def visible(self, at, cells, solid, z):
        """For each angle of S3, the cells that V01 should see from there."""
        if not len(cells):
            return {}
        o, look = eye(135)
        axis = np.array([-.261, 0, 0])
        goal = np.c_[LO[:2] + (cells + .5) * CUBE, z]
        out = {}
        for a in (0, *LOOKS):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            r = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
            e = self.turn @ (axis + r @ (np.array([o[0], 0, o[1]]) - axis)) + [*at, 0]
            v = (goal - e) @ (self.turn @ r)
            f = v @ [look[0], 0, look[1]]
            up = v @ [-look[1], 0, look[0]]
            ok = (f > .1) & (f < 3) & (abs(v[:, 1]) < .92 * f) & (abs(up) < .6 * f)
            i = np.nonzero(ok)[0]
            t = np.linspace(.08, .88, 34)[None, :, None]
            p = e + (goal[i, None] - e) * t
            c3 = np.floor((p - LO) / CUBE).astype(int).clip(0, np.array(SHAPE) - 1)
            out[a] = i[~solid[c3[..., 0], c3[..., 1], c3[..., 2]].any(1)]
        return out

    def choose(self):
        free, floor = self.grids()
        cost, back = self.reach(free, self.est)
        solid = (self.map.when >= 0).any(0)
        high, known = solid[:, :, 17:].any(2), floor | solid.any(2)
        bare = self.bare()
        cells = np.argwhere(self.unseen(floor) | bare)
        z = np.where(bare[tuple(cells.T)], .2, 0.)
        worth = np.where(z > 0, 3, 1)          # A piece of outline stands for a whole height of furniture.
        best = (0, None)
        for cell, far in cost.items():
            if (cell[0] + cell[1]) % 3 or cell[0] % 2:
                continue
            at = self.center(cell)
            if at[1] < self.fence - .45:
                continue
            seen = self.visible(at, cells, solid, z)
            if not seen or sum(worth[v].sum() for v in seen.values()) < 12:
                continue
            can, got, looks = self.turnable(at, high, known), set(seen[0]), []
            for a in sorted(can, key=lambda a: -worth[seen[a]].sum()):
                new = set(seen[a]) - got
                if worth[list(new)].sum() >= 8:
                    looks.append(a)
                    got |= new
            cost_s = far / SPEED + 4 + 4 * len(looks)
            gain = worth[list(got)].sum()
            if gain >= 12 and gain / cost_s > best[0]:
                i = np.array(list(got))
                best = (gain / cost_s, cell, sorted(looks), cells[i], (int((z[i] == 0).sum()), int((z[i] > 0).sum())))
        return best, back, len(cells)

    def lookout(self, done):
        """The place where S3 turns the most, away from those already used. Nano never saves a map without looking all around."""
        free, floor = self.grids()
        cost, back = self.reach(free, self.est)
        solid = (self.map.when >= 0).any(0)
        high, known, inside = solid[:, :, 17:].any(2), floor | solid.any(2), self.room()
        best = (0, None, [])
        for cell, far in cost.items():
            at = self.center(cell)
            if not inside[cell] or any(math.dist(at, p) < .7 for p in done):
                continue
            can = self.turnable(at, high, known)
            if len(can) - .15 * far > best[0]:
                best = (len(can) - .15 * far, cell, can)
        return best[1], best[2], back

    # ------------------------------------------------ the moves
    def go(self, points):
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        if s[-1] < .02:
            return 0.
        top = min(SPEED, math.sqrt(s[-1] * ACCEL))
        total = s[-1] / top + top / ACCEL
        t = np.arange(0, total + .3, DT)
        v = np.clip(np.minimum(t, total - t) * ACCEL / top, 0, 1) * top
        along = np.minimum(np.cumsum(v) * DT, s[-1])
        xy = np.stack([np.interp(along, s, points[:, i]) for i in (0, 1)], 1)
        for p, u in zip(xy, np.gradient(xy, DT, axis=0)):
            self.drive(p, u)
        return s[-1]

    def follow(self, cell, back):
        path = [cell]
        while path[-1] in back:
            path.append(back[path[-1]])
        p = np.array([self.center(c) for c in path[::-1]])
        for _ in range(12):
            p[1:-1] = .5 * p[1:-1] + .25 * (p[:-2] + p[2:])
        p = np.vstack([self.est, p])
        return self.go(p)

    def look(self, angles):
        at, now = self.est.copy(), 0.
        left, right = [a for a in angles if a < 0], [a for a in angles if a > 0]
        for a in [*sorted(right), 0, *sorted(left, reverse=True), 0] if angles else []:
            goal = math.radians(a)
            n = max(int(abs(goal - now) * 1.6 / TURN / DT), 1)
            for i in range(n):
                u = (i + 1) / n
                self.drive(at, [0, 0], now + (goal - now) * u * u * (3 - 2 * u), (goal - now) * 6 * u * (1 - u) / n / DT)
            now = goal
            for _ in range(550 if a else 50):
                self.drive(at, [0, 0], now)

    def wait(self, seconds):
        at = self.est.copy()
        for _ in range(int(seconds / DT)):
            self.drive(at, [0, 0])


CONTEXT = None


def locate(job):
    """Find Nano with one turn of the C1 anywhere in the room, heading unknown, on the saved map."""
    xml, at, yaw, seed, c = job
    room = Room(xml)
    rng = np.random.default_rng(seed)
    b = np.arange(500) * 2 * np.pi / 500
    d = np.stack([np.cos(b), np.sin(b), 0 * b], 1)
    r = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
    p = room.cast(at, (0, 0, .153), d @ r.T @ room.turn, 12)       # `cast` turns its rays to the heading of the model.
    w = np.linalg.norm(p - [0, 0, .153], axis=1)
    ok = np.isfinite(w)
    s = (d * (w + rng.uniform(-ERROR_C1, ERROR_C1, len(w)))[:, None])[ok, :2]
    # Distance to the nearest point of the map, on a 2.5 cm grid.
    lo, n = np.array([-1.6, -3.2]), (184, 248)
    img = np.ones(n, bool)
    i = np.floor((c - lo) / .025).astype(int)
    img[i[:, 0], i[:, 1]] = False
    far = np.minimum(distance_transform_edt(img) * .025, .25)
    def score(xy, a, pts):
        q = np.einsum("nij,kj->nki", np.stack([np.stack([np.cos(a), -np.sin(a)], -1), np.stack([np.sin(a), np.cos(a)], -1)], 1), pts) + xy[:, None]
        j = np.floor((q - lo) / .025).astype(int).clip(0, np.array(n) - 1)
        return far[j[..., 0], j[..., 1]].mean(1)
    few = s[::8]
    xs = np.stack(np.meshgrid(np.arange(-.8, 2.2, .1), np.arange(-1.1, 1.8, .1), indexing="ij"), -1).reshape(-1, 2)
    best = []
    for a in np.radians(np.arange(0, 360, 4)):
        v = score(xs, np.full(len(xs), a), few)
        best += [(v[k], *xs[k], a) for k in np.argsort(v)[:3]]
    top = np.array(sorted(best)[:60])
    size = np.array([.05, .05, math.radians(2)])
    for _ in range(7):
        g = np.stack(np.meshgrid(*[[-1, 0, 1]] * 3, indexing="ij"), -1).reshape(-1, 3) * size
        c4 = (top[:, None, 1:] + g).reshape(-1, 3)
        v = score(c4[:, :2], c4[:, 2], s[::2]).reshape(len(top), -1)
        k = v.argmin(1)
        top = np.c_[v.min(1), c4.reshape(len(top), -1, 3)[np.arange(len(top)), k]]
        size = size * .6
    # Among the best matches, drop those where the beam goes through something the map holds.
    turn = 2 * np.pi / 500
    full = np.full(500, 6.)
    full[ok] = w[ok]
    short = np.minimum.reduce([np.roll(full, k) for k in (-2, -1, 0, 1, 2)])
    def through(x, y, a):
        v = c - [x, y]
        i = np.round((np.arctan2(v[:, 1], v[:, 0]) - a) / turn).astype(int) % 500
        return float((np.linalg.norm(v, axis=1) < short[i] - .12).mean())
    final = sorted((t[0] + .5 * through(*t[1:]), *t[1:]) for t in top)
    _, x, y, a = final[0]
    # A second place almost as good: Nano says it does not know.
    rival = [t[0] for t in final if math.dist(t[1:3], (x, y)) > .2 or abs((math.degrees(t[3] - a) + 180) % 360 - 180) > 15]
    sure = final[0][0] < .035 and (not rival or rival[0] - final[0][0] > .012)
    return float(math.dist((x, y), at)), float(abs((math.degrees(a - yaw) + 180) % 360 - 180)), float(sure)


def main():
    if len(sys.argv) not in (4, 5):
        raise SystemExit(__doc__)
    scene_file, folder, out = map(Path, sys.argv[1:4])
    scene = load_scene(scene_file)
    n = Driver(scene, folder)
    if len(sys.argv) == 5:
        n.rng = np.random.default_rng(int(sys.argv[4]))
    stages, stops = [], []
    def stage(name, text):
        stages.append(dict(name=name, text=text, frame=n.k, seconds=round(n.step * DT, 1)))
        print(f"{n.step * DT:6.1f} s  {text}")
    stage("depart", "Nano est posé devant la porte. Il n’a aucune carte.")
    n.wait(2)
    travelled = 0.
    around = []
    for i in range(24):
        best, back, left = n.choose()
        if best[1] is None:
            if len(around) == 2:
                break
            cell, looks, back = n.lookout(around)
            if len(looks) < 2:
                break
            stage("tour", f"Point {i + 1} · Tour d’horizon : S3 passe par " + ", ".join(f"{a:+d}°" for a in looks).replace("-", "−") + ".")
            travelled += n.follow(cell, back)
            around.append(n.est.copy())
            stops.append(dict(x=round(float(n.est[0]), 3), y=round(float(n.est[1]), 3), frame=n.k, looks=[int(a) for a in looks]))
            n.look(looks)
            continue
        _, cell, looks, cells, gain = best
        aims = [f"{gain[0] * CUBE**2:.2f} m² de sol".replace(".", ",")] * (gain[0] > 7) + [f"{gain[1] * CUBE:.1f} m de contour sans hauteur".replace(".", ",")] * (gain[1] > 1)
        stage("explore", f"Point {i + 1} · Nano va voir " + " et ".join(aims or ["un dernier coin"]) + ".")
        travelled += n.follow(cell, back)
        n.wait(.6)
        stops.append(dict(x=round(float(n.est[0]), 3), y=round(float(n.est[1]), 3), frame=n.k, looks=[int(a) for a in looks]))
        if looks:
            stage("regarde", "Nano s’arrête et tourne S3 à " + ", ".join(f"{a:+d}°" for a in sorted(looks)).replace("-", "−") + ".")
            n.look(looks)
        n.tried[cells[:, 0], cells[:, 1]] += 1
    explored = n.step * DT
    stage("retour", "Plus rien à découvrir. Nano revient au seuil et recale sa position.")
    free, floor = n.grids()
    cost, back = n.reach(free, n.est)
    y = {c: n.center(c) for c in cost}
    door = min(cost, key=lambda c: math.dist(y[c], (np.mean([p[0] for p in scene.DOOR]), n.fence + .45)))
    travelled += n.follow(door, back)
    n.wait(1)
    stage("enregistre", "La carte est enregistrée.")
    n.wait(1.5)

    # ------------------------------------------------ what is saved
    g = n.map
    free, floor = n.grids()
    cost, _ = n.reach(free, n.est)
    rows = LO[1] + (np.arange(SHAPE[1]) + .5) * CUBE
    stand = np.zeros(SHAPE[:2], bool)
    for c in cost:
        stand[c] = True
    room_cells = n.room() | (g.when >= 0).any((0, 3)) & binary_dilation(n.room(), np.ones((3, 3)))
    stand &= n.room()
    solid = (g.when >= 0).any((0, 3))
    inside = n.room()

    # ------------------------------------------------ the judge, with the truth
    xml = str(folder / "nano-scene.xml")
    room = Room(xml)
    s, who = surface(room, .02)
    names = np.array([room.m.body(int(b)).name for b in who])
    tree = cKDTree(s)
    c1, v1 = g.points(0), g.points(1)
    gap = [tree.query(p)[0] * 1000 for p in (c1, v1)]
    up = (s[:, 2] > .03) & (s[:, 2] < 1.14) & ~np.isin(names, ["murs", "fenetre", "porte", "rideau", "world"])
    cover = float((cKDTree(np.concatenate([c1, v1])).query(s[up], distance_upper_bound=.05)[0] < .05).mean())
    m, d = n.m, mj.MjData(n.m)
    d.qpos[:9] = n.q
    def fits(margin):
        m.geom_margin[n.mine] = margin
        ok = np.zeros(SHAPE[:2], bool)
        for c in np.argwhere(np.ones(SHAPE[:2], bool) & (rows > n.fence - .2)[None]):
            p = n.center(c)
            if not (-1 < p[0] < 2.4 and p[1] < 2.2):
                continue
            d.qpos[:2] = n.to_base @ (p - n.home)
            mj.mj_kinematics(m, d); mj.mj_comPos(m, d); mj.mj_collision(m, d)
            ok[tuple(c)] = not any(n.mine[k.geom[0]] != n.mine[k.geom[1]] and n.sol not in k.geom for k in d.contact[:d.ncon])
        m.geom_margin[n.mine] = 0
        return ok
    touch, true = ~fits(0.), fits(.04)
    # Smallest gap kept along the run, on the true places.
    closest = 0
    for gap_mm in range(10, 90, 10):
        m.geom_margin[n.mine] = gap_mm / 1000
        clear = True
        for q in n.states[::5]:
            d.qpos[:9] = q
            mj.mj_kinematics(m, d); mj.mj_comPos(m, d); mj.mj_collision(m, d)
            clear &= not any(n.mine[k.geom[0]] != n.mine[k.geom[1]] and n.sol not in k.geom for k in d.contact[:d.ncon])
        if not clear:
            break
        closest = gap_mm
    m.geom_margin[n.mine] = 0
    connected = np.zeros_like(true)
    c, _ = n.reach(true, n.true())
    for k in c:
        connected[k] = rows[k[1]] > n.fence
    wrong = int((stand & touch).sum())
    rng = np.random.default_rng(3)
    cells = np.argwhere(stand & inside)
    jobs = [(xml, n.center(cells[k]), rng.uniform(0, 2 * math.pi), int(j), g.points(0)[:, :2]) for j, k in enumerate(rng.choice(len(cells), 40, replace=False))]
    with ProcessPoolExecutor(6) as pool:
        found = np.array(list(pool.map(locate, jobs)))
    right, sure = (found[:, 0] < .05) & (found[:, 1] < 3), found[:, 2] > 0
    good = right & sure
    err = np.linalg.norm(n.errors, axis=1) * 1000
    results = dict(
        seconds=round(n.step * DT, 1), explored=round(explored, 1), metres=round(travelled, 2), stops=len(stops), looks=sum(len(x["looks"]) for x in stops),
        closest=closest, contacts=n.contacts, wheels=round(float(n.load[:4].max()), 3), arm=round(float(n.load[4:].max()), 3),
        position=dict(median=round(float(np.median(err)), 1), max=round(float(err.max()), 1), odometry=round(float(travelled * 15), 0)),
        c1=dict(points=len(c1), median=round(float(np.median(gap[0])), 1), p95=round(float(np.percentile(gap[0], 95)), 1)),
        v01=dict(points=len(v1), median=round(float(np.median(gap[1])), 1), p95=round(float(np.percentile(gap[1], 95)), 1)),
        furniture=round(100 * cover, 1), floor=round(float((floor & inside).sum()) * CUBE**2, 2), unseen=round(float((g.open & ~floor & ~solid & inside).sum()) * CUBE**2, 2),
        stand=dict(found=int(stand.sum()), true=int(connected.sum()), both=int((stand & connected).sum()), wrong=wrong),
        locate=dict(tests=len(found), good=int(good.sum()), wrong=int((sure & ~right).sum()), unsure=int((~sure).sum()), right=int(right.sum()), median=round(float(np.median(found[good, 0])) * 1000, 1), degrees=round(float(np.median(found[good, 1])), 2)))
    print(json.dumps(results, ensure_ascii=False, indent=1))
    print("écarts de repérage", np.sort(found[:, 0]).round(3)[-8:])

    if len(sys.argv) == 5:
        return
    saved = dict(piece=scene.TITLE, version=1, format="nano-carte-1", unite="mm", repere="position de Nano au départ, X et Y de la pièce", seuil=[[round(1000 * v) for v in p] for p in scene.DOOR],
                 depart=[round(1000 * float(v)) for v in n.home], maille=round(CUBE * 1000), origine=[round(1000 * v) for v in LO[:2].tolist()],
                 contour=(c1 * 1000).round().astype(int)[:, :2].tolist(), hauteurs=(v1 * 1000).round().astype(int).tolist(),
                 praticable=["".join("1" if v else "0" for v in r) for r in stand], capteurs=dict(contour="V05 RPLIDAR C1, Z 153 mm", hauteurs="V01 Gemini 335"))
    out.with_name(out.stem.replace("-scan", "") + "-carte.json").write_text(json.dumps(saved, ensure_ascii=False, separators=(",", ":")))

    b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    poses = np.array(n.poses)
    moving = [b for b in range(1, m.nbody) if n.m.body_rootid[b] == n.base]
    track = poses[:, moving]
    ok = np.argwhere(g.when >= 0)
    order = np.argsort(g.when[tuple(ok.T)], kind="stable")
    ok = ok[order]
    i = tuple(ok.T)
    data = dict(
        fps=FPS, frames=len(poses), moving=moving, track=b64(np.concatenate([track[..., :3] * 5000, track[..., 3:] * 30000], -1).round().astype("<i2")),
        stages=stages, stops=stops, door=scene.DOOR,
        points=b64((g.sum[i] / g.n[i][:, None] * 5000).round().astype("<i2")), when=b64(g.when[i].astype("<u2")), sensor=b64(i[0].astype("u1")),
        grid=dict(lo=LO[:2].tolist(), cell=CUBE, shape=list(SHAPE[:2]), room=["".join("1" if v else "0" for v in r) for r in room_cells], floor=b64(np.where(g.floor < 0, 65535, g.floor).astype("<u2")),
                  stand=["".join("1" if v else "0" for v in r) for r in stand]),
        path=b64((np.array(n.path) * 5000).round().astype("<i2")), error=b64(np.minimum(err * 100, 65535).astype("<u2")), results=results)
    out.write_text("// Generated by robot/jumeau/setup_scan.py. First exploration of the room by Nano.\nconst SCAN = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    np.savez_compressed(folder / "setup.npz", stand=stand, true=connected, touch=touch, floor=floor, solid=solid, open=g.open)
    print(f"{out.stat().st_size / 1e6:.2f} Mo")


if __name__ == "__main__":
    main()
