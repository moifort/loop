"""Dimensioned face, profile and 3/4 views of Nano S, deployed and folded, hidden lines removed.

The part outlines come from the reference front projection nano-front.svg (deployed on the left,
folded on the right). Each outline is extruded across its modelled depth, the base is rounded in plan,
and the joints get their hubs. A depth buffer keeps only the visible edges.
Writes the #ensemble section of nano-bom.html between the views markers.

Run from the robot folder: uv run --with shapely --with numpy python gen_views.py
"""

import math
import pathlib
import re
from itertools import pairwise

import numpy as np
from shapely import Polygon, union_all
from shapely.affinity import affine_transform, translate

from gen_blueprints import outline, paint, place, servo, truss

HERE = pathlib.Path(__file__).parent
PAGE = HERE / "nano-bom.html"
SOURCE = HERE / "nano-front.svg"
PX = 0.398  # px per mm in nano-front.svg
GROUND_PX = 571.0
K = 0.36  # px per mm in the generated sheets

# Half depth of each part across the S plane (mm).
DEPTH = {
    ("S01", "white"): 56,
    ("S02", "white"): 56,
    ("S03", "white"): 56,
    ("B01", "#ededed"): 56,
    ("A01", "white"): 33,
    ("A02", "white"): 29,
    ("A06", "white"): 22,
    ("A06", "#ededed"): 14,
}
BASE_HALF, BASE_CORNER = 135, 42
WHEEL_R, WHEEL_Y, WHEEL_W = 48, 102, 38
HUB_R = 25
HUB_HALF = {"J01": 62, "J02": 62, "J03": 47, "J04": 40, "J05": 31}


# ---------------------------------------------------------------- geometry
class Mesh:
    def __init__(self):
        self.v, self.f, self.tag = [], [], []
        self.parts = {}  # pid -> list of (x, z) outlines in mm

    def add(self, pts):
        i = len(self.v)
        self.v += [tuple(map(float, p)) for p in pts]
        return list(range(i, i + len(pts)))

    def face(self, idx, tag):
        self.f.append(list(idx))
        self.tag.append(tag)


def ccw(poly):
    poly = [p for i, p in enumerate(poly) if i == 0 or math.dist(p, poly[i - 1]) > 1e-6]
    if math.dist(poly[0], poly[-1]) < 1e-6:
        poly.pop()
    area = sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    )
    return poly if area > 0 else poly[::-1]


def loft(mesh, poly, slices, tag):
    """Sweep a counter-clockwise (x, z) outline along Y. slices: [(y, scale_x, centre_x)]."""
    poly = ccw(poly)
    n = len(poly)
    rings = [mesh.add([(cx + (x - cx) * s, y, z) for x, z in poly]) for y, s, cx in slices]
    mesh.face(rings[0], tag)
    mesh.face(rings[-1][::-1], tag)
    for a, b in pairwise(rings):
        for i in range(n):
            j = (i + 1) % n
            mesh.face([a[i], b[i], b[j], a[j]], tag)


def prism(mesh, poly, y0, y1, tag):
    loft(mesh, poly, [(y0, 1, 0), (y1, 1, 0)], tag)


def circle(cx, cz, r, n=64):
    return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def build(half):
    """Mesh of one pose from nano-front.svg. half: 'deployed' (left) or 'folded' (right)."""
    svg = SOURCE.read_text()
    x0 = 228.0 if half == "deployed" else 754.0
    keep = (lambda x: x < 560) if half == "deployed" else (lambda x: x > 560)
    to_mm = lambda x, y: ((x - x0) / PX, (GROUND_PX - y) / PX)
    mesh, joints = Mesh(), {}
    for attrs in re.findall(r"<polygon ([^>]*)>", svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', attrs))
        pts = [tuple(map(float, p.split(","))) for p in a["points"].split()]
        if not keep(sum(p[0] for p in pts) / len(pts)):
            continue
        mm = [to_mm(*p) for p in pts]
        pid, fill = a["data-id"], a["fill"]
        if fill == "white":
            mesh.parts.setdefault(pid, []).append(mm)
        if (pid, fill) == ("B01", "white"):
            # Shell rounded in plan: shrink the outline towards the centre near the four corners.
            cx = (min(p[0] for p in mm) + max(p[0] for p in mm)) / 2
            hx = (max(p[0] for p in mm) - min(p[0] for p in mm)) / 2
            slices = []
            for k in range(9):
                t = -math.pi / 2 + math.pi / 2 * k / 8
                y = -(BASE_HALF - BASE_CORNER) + BASE_CORNER * math.sin(t)
                slices.append((y, (hx - BASE_CORNER + BASE_CORNER * math.cos(t)) / hx, cx))
            slices += [(-s[0], s[1], s[2]) for s in reversed(slices)]
            loft(mesh, mm, slices, pid)
        else:
            h = DEPTH[(pid, fill)]
            prism(mesh, mm, -h, h, pid)
    for attrs in re.findall(r"<circle ([^>]*)>", svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', attrs))
        cx, cy, r, pid = float(a["cx"]), float(a["cy"]), float(a["r"]), a.get("data-id")
        if not keep(cx):
            continue
        x, z = to_mm(cx, cy)
        if pid == "R01":
            for sy in (-1, 1):
                y = sy * WHEEL_Y
                prism(mesh, circle(x, z, WHEEL_R), y - WHEEL_W / 2, y + WHEEL_W / 2, "R01")
                prism(mesh, circle(x, z, 18, 32), y + sy * WHEEL_W / 2, y + sy * (WHEEL_W / 2 + 4), "R01")
        elif pid in HUB_HALF and r > 5:
            h = HUB_HALF[pid]
            prism(mesh, circle(x, z, HUB_R, 48), -h, h, pid)
            joints[pid] = (x, z)
    return mesh, joints


# ---------------------------------------------------------------- hidden lines
class Camera:
    def __init__(self, yaw, pitch):
        y, p = math.radians(yaw), math.radians(pitch)
        self.e = np.array([math.cos(p) * math.sin(y), -math.cos(p) * math.cos(y), math.sin(p)])
        r = np.cross([0, 0, 1], self.e)
        self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.e, self.r)

    def project(self, P):
        P = np.asarray(P, float)
        return np.stack([P @ self.r, P @ self.u, -(P @ self.e)], axis=-1)

    def xy(self, P):
        return float(np.dot(P, self.r)), float(np.dot(P, self.u))


def newell(P):
    n = np.zeros(3)
    for a, b in zip(P, np.roll(P, -1, 0)):
        n += [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])]
    L = np.linalg.norm(n)
    return n / L if L > 1e-12 else n


def render(mesh, cam, px=3.0):
    V = np.array(mesh.v)
    S = cam.project(V)
    normals = [newell(V[f]) for f in mesh.f]
    facing = [n @ cam.e for n in normals]
    front = [d > 1e-6 for d in facing]
    seen = [d > -1e-6 for d in facing]  # edge-on faces still bound the outline
    edge_on = [abs(d) <= 1e-6 for d in facing]
    lo, hi = S[:, :2].min(0) - 4, S[:, :2].max(0) + 4
    W, H = (np.ceil((hi - lo) * px)).astype(int) + 1
    zbuf = np.full((H, W), np.inf)
    Q = np.stack([(S[:, 0] - lo[0]) * px, (hi[1] - S[:, 1]) * px], 1)
    for f, ok in zip(mesh.f, front):
        if not ok:
            continue
        q, d = Q[f], S[f, 2]
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int), [W - 1, H - 1])
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        inside = np.zeros(gx.shape, bool)
        for (ax, ay), (bx, by) in zip(q, np.roll(q, 1, 0)):
            cond = (ay > gy) != (by > gy)
            with np.errstate(divide="ignore", invalid="ignore"):
                xs = (bx - ax) * (gy - ay) / (by - ay) + ax
            inside ^= cond & (gx < xs)
        if not inside.any():
            continue
        coef, *_ = np.linalg.lstsq(np.c_[q, np.ones(len(q))], d, rcond=None)
        sub = zbuf[y0 : y1 + 1, x0 : x1 + 1]
        np.minimum(sub, np.where(inside, coef[0] * gx + coef[1] * gy + coef[2], np.inf), out=sub)
    pad = np.pad(zbuf, 1, constant_values=np.inf)
    zmax = np.max(
        np.stack([pad[1 + dy : H + 1 + dy, 1 + dx : W + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)]), 0
    )

    edges = {}
    for fi, f in enumerate(mesh.f):
        for a, b in zip(f, f[1:] + f[:1]):
            edges.setdefault((min(a, b), max(a, b)), []).append(fi)
    runs = []
    for (a, b), fs in edges.items():
        if not any(seen[i] for i in fs):
            continue
        if len(fs) == 2:
            na, nb = normals[fs[0]], normals[fs[1]]
            if not (
                na @ nb < math.cos(math.radians(30))
                or seen[fs[0]] != seen[fs[1]]
                or edge_on[fs[0]] != edge_on[fs[1]]
            ):
                continue
        n = max(2, int(np.linalg.norm(S[b, :2] - S[a, :2]) * px / 0.6) + 1)
        t = np.linspace(0, 1, n)[:, None]
        P = S[a] + (S[b] - S[a]) * t
        ix = np.clip(((P[:, 0] - lo[0]) * px).astype(int), 0, W - 1)
        iy = np.clip(((hi[1] - P[:, 1]) * px).astype(int), 0, H - 1)
        vis = P[:, 2] <= zmax[iy, ix] + 2.5
        cur = []
        for ok, p in zip(vis, P):
            if ok:
                cur.append(p[:2])
            elif len(cur) > 1:
                runs.append(cur)
                cur = []
            else:
                cur = []
        if len(cur) > 1:
            runs.append(cur)
    lines = chain(runs)
    # A tangent edge can land between depth samples. Restore the exact
    # silhouette from the union of projected facets, including concavities.
    faces = [Polygon(S[f, :2]) for f, ok in zip(mesh.f, front) if ok]
    outline = union_all([p.buffer(0) for p in faces], grid_size=0.02)
    for poly in getattr(outline, "geoms", [outline]):
        lines += [np.array(r.coords) for r in [poly.exterior, *poly.interiors]]
    return lines


def chain(runs):
    """Join runs sharing endpoints into longer polylines."""
    key = lambda p: (round(p[0], 2), round(p[1], 2))
    uniq = {}
    for r in runs:
        r = list(map(tuple, r))
        k = tuple(sorted([key(r[0]), key(r[-1])])) + (len(r),)
        uniq.setdefault(k, r)
    runs = list(uniq.values())
    starts = {}
    for i, r in enumerate(runs):
        starts.setdefault(key(r[0]), []).append(i)
        starts.setdefault(key(r[-1]), []).append(i)
    used, out = set(), []
    for i in range(len(runs)):
        if i in used:
            continue
        used.add(i)
        line = runs[i][:]
        for end in (True, False):
            while True:
                p = line[-1] if end else line[0]
                nxt = next((j for j in starts.get(key(p), []) if j not in used), None)
                if nxt is None:
                    break
                used.add(nxt)
                r = runs[nxt]
                if key(r[0]) != key(p):
                    r = r[::-1]
                line = line + r[1:] if end else r[::-1][:-1] + line
        out.append(np.array(line))
    return out


def simplify(run, tol=0.3):
    keep = np.zeros(len(run), bool)
    keep[[0, -1]] = True
    stack = [(0, len(run) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, c = run[i], run[j]
        seg, ac = run[i + 1 : j] - a, c - a
        L = np.linalg.norm(ac)
        if L > 1e-9:
            seg = seg - np.clip(seg @ ac / L**2, 0, 1)[:, None] * ac
        dist = np.linalg.norm(seg, axis=1)
        k = int(dist.argmax())
        if dist[k] > tol:
            keep[i + 1 + k] = True
            stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return run[keep]


# ---------------------------------------------------------------- drawing
f2 = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
fr = lambda v: f"{v:,.1f}".replace(",", " ").replace(".", ",").removesuffix(",0")


class Sheet:
    def __init__(self):
        self.out = []

    def add(self, s):
        self.out.append(s)

    def line(self, a, b, color="#666", w=1, dash="none"):
        self.add(
            f'<path d="M{f2(a[0])} {f2(a[1])}L{f2(b[0])} {f2(b[1])}" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
        )

    def text(self, p, s, size=15, anchor="middle", rot=0, pid=None):
        extra = f' data-id="{pid}"' if pid else ""
        self.add(
            f'<text transform="translate({f2(p[0])} {f2(p[1])}) rotate({f2(rot)})" font-size="{size}" fill="#111" '
            f'stroke="none" font-weight="570" text-anchor="{anchor}"{extra}>{s}</text>'
        )


class View:
    """One projected view placed on a sheet: world mm -> sheet px."""

    def __init__(self, sheet, cam, ox, oy):
        self.s, self.cam, self.ox, self.oy = sheet, cam, ox, oy

    def p(self, P):
        x, y = self.cam.xy(P)
        return (self.ox + x * K, self.oy - y * K)

    def edges(self, runs):
        d = []
        for run in runs:
            run = simplify(run)
            if np.ptp(run, axis=0).max() < 0.5:
                continue
            d.append("M" + "L".join(f"{f2(self.ox + x * K)} {f2(self.oy - y * K)}" for x, y in run))
        self.s.add(f'<path d="{"".join(d)}"/>')

    def dim(self, A, B, off, value=None, text_side=1):
        """Aligned dimension between world points A and B, offset by the world vector off."""
        A, B, off = (np.array(v, float) for v in (A, B, off))
        a, b = self.p(A), self.p(B)
        a2, b2 = self.p(A + off), self.p(B + off)
        L = math.dist(a2, b2)
        if L < 1:
            return
        u = ((b2[0] - a2[0]) / L, (b2[1] - a2[1]) / L)
        o = (a2[0] - a[0], a2[1] - a[1])
        ol = math.hypot(*o) or 1
        on = (o[0] / ol, o[1] / ol)
        for p, q in ((a, a2), (b, b2)):
            gap = (p[0] + on[0] * 4, p[1] + on[1] * 4)
            self.s.line(gap, (q[0] + on[0] * 6, q[1] + on[1] * 6), "#999", 0.9)
            self.s.line(
                (q[0] - 5 * (u[0] - u[1]), q[1] - 5 * (u[1] + u[0])),
                (q[0] + 5 * (u[0] - u[1]), q[1] + 5 * (u[1] + u[0])),
                "#666",
                1.8,
            )
        self.s.line(a2, b2)
        ang = math.degrees(math.atan2(u[1], u[0]))
        if ang > 90.1:
            ang -= 180
        elif ang < -89.9:
            ang += 180
        m = ((a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2)
        nrm = (math.sin(math.radians(ang)), -math.cos(math.radians(ang)))
        L3 = float(np.linalg.norm(B - A))
        value = value if value is not None else fr(round(L3) if abs(L3 - round(L3)) < 0.2 else L3)
        self.s.text(
            (
                m[0] + nrm[0] * 6 * text_side - (0 if text_side > 0 else nrm[0] * 12),
                m[1] + nrm[1] * 6 * text_side + (0 if text_side > 0 else -nrm[1] * 12),
            ),
            value,
            15,
            "middle",
            ang,
        )

    def label(self, P, dx, dy, s, pid):
        x, y = self.p(P)
        self.s.add(f'<circle cx="{f2(x)}" cy="{f2(y)}" r="2.6" fill="#111" stroke="none"/>')
        self.s.line((x, y), (x + dx, y + dy), "#151515", 1)
        anchor = "start" if dx >= 0 else "end"
        self.s.text((x + dx + (4 if dx >= 0 else -4), y + dy + (5 if dy >= 0 else -3)), s, 16, anchor, pid=pid)

    def centre(self, P, size=34):
        x, y = self.p(P)
        self.s.line((x - size / 2, y), (x + size / 2, y), "#777", 0.8, "10 3 2 3")
        self.s.line((x, y - size / 2), (x, y + size / 2), "#777", 0.8, "10 3 2 3")

    def axis(self, A, B):
        self.s.line(self.p(A), self.p(B), "#777", 0.8, "14 4 2 4")


FACE, SIDE, ISO = Camera(0, 0), Camera(90, 0), Camera(38, 22)


def extent(mesh, cam):
    S = cam.project(np.array(mesh.v))
    return S[:, 0].min(), S[:, 0].max(), S[:, 1].min(), S[:, 1].max()


def openings(view, pose):
    # Intersect the two ends of each through-opening along the line of sight.
    # The near edge is flush with the front cheek at Y = -56.
    o = np.array(view.p((0, -56, 0)))
    ex, ez = np.array(view.p((1, -56, 0))) - o, np.array(view.p((0, -56, 1))) - o
    shift = np.array(view.p((0, 56, 0))) - o
    for part, z, a, b, count in [("S01", 462, -76, 89, 4), ("S02", 984, -179, -91, 2)]:
        plate = truss(outline(part), z, a, b, count)
        for ring in plate.interiors:
            hole = Polygon(ring)
            if pose == "folded" and part == "S02":
                hole = affine_transform(hole, [1, 0, 0, -1, 0, 1446])
            near = affine_transform(hole, [ex[0], ez[0], ex[1], ez[1], *o])
            if view.cam is ISO:
                view.s.add(paint(near, "#fff", "#111", 0.95))
                clear = near.intersection(translate(near, *shift))
                if not clear.is_empty:
                    view.s.add(paint(clear, "white", "#111", 0.7))
            else:
                view.s.add(paint(near, "#fff", "#111", 1.1))


def components(view, J):
    for j, prev in [("J04", "J03"), ("J05", "J04")]:
        if j not in J:
            continue
        x, z = J[j]
        angle = math.degrees(math.atan2(J[prev][1] - z, x - J[prev][0]))
        view.s.add(place(servo(j == "J04"), *view.p((x, 0, z)), K, angle))
    for sign in (-1, 1):
        if view.cam is FACE:
            x, y = view.p((sign * 250, 0, 48))
            wheel = 0
        else:
            x, y = view.p((0, sign * 102, 48))
            wheel = 1
        view.s.add(
            f'<use href="#mecanum-{wheel}" data-id="R01" transform="translate({f2(x)} {f2(y)}) scale({sign * K} {K})" stroke-width="1" stroke="#111"/>'
        )


SECTIONS = {"S01": "S1", "S02": "S2", "S03": "S3", "B01": "B1"}


def anchor(mesh, pid, side):
    """Point just inside the outer edge of a part, half way up, on the given side (-1 left, +1 right)."""
    from shapely import LineString

    poly = union_all([Polygon(o).buffer(0) for o in mesh.parts[pid]])
    x0, z0, x1, z1 = poly.bounds
    z = (z0 + z1) / 2
    cut = poly.intersection(LineString([(x0 - 1, z), (x1 + 1, z)]))
    xs = [c[0] for c in np.array(cut.coords if cut.geom_type == "LineString" else [p for g in cut.geoms for p in g.coords])]
    return (max(xs) - 10 if side > 0 else min(xs) + 10), z


def sheet(pose):
    mesh, J = build(pose)
    V = np.array(mesh.v)
    zmax = V[:, 2].max()
    top_pt = V[V[:, 2].argmax()]
    xmin, xmax = V[:, 0].min(), V[:, 0].max()
    sh = Sheet()
    ix0, ix1, iy0, iy1 = extent(mesh, ISO)
    ground = 88 + max(zmax, iy1 - iy0 - 20) * K
    gap = 85

    # Face
    fx0, fx1, _, _ = extent(mesh, FACE)
    face = View(sh, FACE, 110 - fx0 * K, ground)
    face.edges(render(mesh, FACE))
    openings(face, pose)
    components(face, J)
    sh.line((face.ox + (fx0 - 130) * K, ground), (face.ox + (fx1 + 40) * K, ground), "#151515", 1.6)
    face.axis((0, 0, -20), (0, 0, zmax + 30))
    for jid, (x, z) in J.items():
        face.centre((x, 0, z))
    face.dim((-325, 0, 0), (325, 0, 0), (0, 0, -75))
    face.dim((-250, 0, 48), (250, 0, 48), (0, 0, -48 - 150))
    xl = min(xmin, -325)
    face.dim((xl, 0, 0), (xl, 0, zmax), (-160, 0, 0))
    sh.line(face.p((xl - 74, 0, zmax)), face.p(top_pt), "#999", 0.9)
    if pose == "deployed":
        face.dim((-325, 0, zmax), (xmax, 0, zmax), (0, 0, 132))
        face.dim((J["J03"][0], 0, J["J03"][1]), (J["J04"][0], 0, J["J04"][1]), (40, 0, 95))
        face.dim((J["J04"][0], 0, J["J04"][1]), (J["J05"][0], 0, J["J05"][1]), (60, 0, 115))
        face.dim((xmax + 60, 0, 0), (xmax + 60, 0, J["J01"][1]), (0, 0, 0))
        face.dim((xmax + 140, 0, 0), (xmax + 140, 0, J["J03"][1]), (0, 0, 0))
        face.label((J["J01"][0] + 18, -62, J["J01"][1] + 18), 60, -40, "J1", "J01")
        face.label((J["J02"][0] - 18, -62, J["J02"][1] + 18), 48, -22, "J2", "J02")
        face.label((J["J03"][0] - 18, -47, J["J03"][1] + 18), -70, 4, "J3", "J03")
        face.label((J["J04"][0] + 14, -40, J["J04"][1] - 20), 28, 40, "J4", "J04")
        face.label((J["J05"][0] + 14, -31, J["J05"][1] - 20), 30, 36, "J5", "J05")
        face.label((690, -14, 850), -60, 60, "J6 / J7", "J06")
        face_s = {"S01": (1, 40, 30), "S02": (-1, -30, 30), "S03": (-1, -30, -30), "B01": (-1, -40, -40)}
    else:
        face.dim((xmax + 200, 0, 0), (xmax + 200, 0, J["J01"][1]), (0, 0, 0))
        face.label((J["J01"][0] + 18, -62, J["J01"][1] + 18), 60, -30, "J1", "J01")
        face.label((J["J02"][0] - 18, -62, J["J02"][1] + 18), -22, -35, "J2", "J02")
        face.label((J["J03"][0] + 18, -47, J["J03"][1] - 18), 70, 20, "J3", "J03")
        face.label((J["J04"][0] - 16, -40, J["J04"][1] + 16), -16, -84, "J4", "J04")
        face.label((J["J05"][0] + 16, -31, J["J05"][1] + 16), 50, -30, "J5", "J05")
        face_s = {"S01": (1, 34, 30), "S02": (-1, -30, -30), "S03": (-1, -30, -30), "B01": (-1, -50, 15)}
        # Outer diameter of the closed ring, drawn across it at 45 degrees.
        x0, z0, x1, z1 = union_all([Polygon(o).buffer(0) for k in ("S01", "S02", "S03") for o in mesh.parts[k]]).bounds
        r, cx, cz = (x1 - x0 + z1 - z0) / 4, (x0 + x1) / 2, (z0 + z1) / 2
        c45 = math.cos(math.radians(45))
        a, b = face.p((cx - r * c45, 0, cz - r * c45)), face.p((cx + r * c45, 0, cz + r * c45))
        sh.line(a, b, "#151515", 1)
        for q in (a, b):
            sh.line((q[0] - 6, q[1]), (q[0] + 6, q[1]), "#666", 1.8)
        t = face.p((cx + r * c45 * 0.45, 0, cz + r * c45 * 0.45))
        sh.text((t[0] - 5, t[1] - 5), f"Ø {fr(round(2 * r))}", 15, "middle", -45)
    for pid, (side, dx, dy) in face_s.items():
        x, z = anchor(mesh, pid, side) if pid != "B01" else (-200, 110)
        face.label((x, -BASE_HALF if pid == "B01" else -56, z), dx, dy, SECTIONS[pid], pid)
    face_right = face.ox + (fx1 + (230 if pose == "deployed" else 260)) * K
    sh.text(((face.ox + (fx0 + fx1) / 2 * K), ground + 200 * K + 40), "Face", 16)

    # Profile, seen from the right
    sx0, sx1, _, _ = extent(mesh, SIDE)
    side = View(sh, SIDE, face_right + gap - sx0 * K, ground)
    side.edges(render(mesh, SIDE))
    components(side, {})
    sh.line((side.ox + (sx0 - 60) * K, ground), (side.ox + (sx1 + 60) * K, ground), "#151515", 1.6)
    side.axis((0, 0, -20), (0, 0, zmax + 30))
    for jid, (x, z) in J.items():
        h = HUB_HALF[jid]
        side.axis((0, -h - 14, z), (0, h + 14, z))
    side.dim((0, -BASE_HALF, 0), (0, BASE_HALF, 0), (0, 0, -75))
    side.dim((0, -WHEEL_Y, 0), (0, WHEEL_Y, 0), (0, 0, -140))
    side.dim((0, -BASE_HALF, 0), (0, -BASE_HALF, zmax), (0, -60, 0))
    zS = 300 if pose == "deployed" else 330
    side.dim((0, -56, zS), (0, 56, zS), (0, 0, 0), text_side=1)
    # Leaders on the right, spread so labels never overlap.
    marks = [(side.p((0, HUB_HALF[j], J[j][1])), j) for j in J]
    marks += [(side.p((0, 56, anchor(mesh, pid, 1)[1])), pid) for pid in ("S01", "S02", "S03")]
    marks.append((side.p((0, BASE_HALF - 10, 110)), "B01"))
    marks.sort(key=lambda m: -m[0][1])
    ys = [m[0][1] for m in marks]
    for _ in range(50):
        for i in range(1, len(ys)):
            if ys[i - 1] - ys[i] < 24:
                mid = (ys[i - 1] + ys[i]) / 2
                ys[i - 1], ys[i] = mid + 12, mid - 12
    lx = side.ox + (BASE_HALF + 70) * K
    for ((x, y), j), ly in zip(marks, ys):
        sh.add(f'<circle cx="{f2(x)}" cy="{f2(y)}" r="2.6" fill="#111" stroke="none"/>')
        sh.line((x, y), (lx - 14, ly), "#151515", 1)
        sh.line((lx - 14, ly), (lx, ly), "#151515", 1)
        sh.text((lx + 4, ly + 5), SECTIONS.get(j, "J" + j[2]), 16, "start", pid=j)
    sh.text((side.ox + (sx0 + sx1) / 2 * K, ground + 200 * K + 40), "Profil", 16)
    side_right = side.ox + (sx1 + 260) * K

    # 3/4 view
    iso = View(sh, ISO, side_right + gap - ix0 * K + 40, ground - 20 + iy0 * K)
    iso.edges(render(mesh, ISO))
    openings(iso, pose)
    iso.dim((-325, -BASE_HALF, 0), (325, -BASE_HALF, 0), (0, -110, 0))
    iso.dim((325, -BASE_HALF, 0), (325, BASE_HALF, 0), (110, 0, 0))
    iso.dim((-325, -BASE_HALF, 0), (-325, -BASE_HALF, zmax), (-165, 0, 0))
    iso.s.line(iso.p((-325, -BASE_HALF, zmax)), iso.p(top_pt), "#999", 0.9)
    labels = {
        "deployed": {"J01": (-52, 23), "J02": (48, -12), "J03": (-40, -36), "J04": (36, -40), "J05": (40, -30)},
        "folded": {"J01": (55, -34), "J02": (-31, 53), "J03": (77, 26), "J04": (-42, -94), "J05": (55, -65)},
    }[pose]
    for jid, (dx, dy) in labels.items():
        x, z = J[jid]
        iso.label((x, -HUB_HALF[jid], z), dx, dy, "J" + jid[2], jid)
    iso_s = {
        "deployed": {"S01": (1, 50, 20), "S02": (-1, -50, 10), "S03": (-1, -50, -10), "B01": (-1, -20, -50)},
        "folded": {"S01": (1, 50, 20), "S02": (-1, -50, -10), "S03": (-1, -40, 35), "B01": (-1, -50, 10)},
    }[pose]
    for pid, (side_, dx, dy) in iso_s.items():
        x, z = anchor(mesh, pid, side_) if pid != "B01" else (-150, 110)
        iso.label((x, -BASE_HALF if pid == "B01" else -56, z), dx, dy, SECTIONS[pid], pid)
    sh.text((iso.ox + (ix0 + ix1) / 2 * K, ground + 200 * K + 40), "Trois quarts", 16)
    width = iso.ox + ix1 * K + 60
    height = ground + 200 * K + 60
    return sh, width, height


def figure(pose, title):
    sh, w, h = sheet(pose)
    body = "\n".join(sh.out)
    return (
        f'<figure class="figure inline-zoom">\n<div class="zoombar" role="group" aria-label="Zoom · {title}">'
        f'<button type="button" data-step="1" aria-label="Zoomer">+</button>'
        f'<button type="button" data-step="-1" aria-label="Dézoomer">−</button>'
        f'<button type="button" data-step="0" aria-label="Revenir au plan entier" title="Plan entier">'
        f'<svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.6">'
        f'<path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4"/></svg></button></div>\n<div class="viewport">'
        f'<svg class="art" role="img" aria-label="{title} · face, profil et 3/4 cotés" '
        f'viewBox="0 0 {f2(w)} {f2(h)}" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#151515" '
        f'stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">\n{body}\n</svg></div>\n</figure>'
    )


section = (
    '<section id="ensemble">\n<div class="bar"><h2>Plans d’ensemble</h2><span>Cotes en mm · roues vues à travers le capot</span></div>\n'
    + figure("deployed", "Déployé")
    + "\n"
    + figure("folded", "Replié")
    + "\n<p>Les contours du socle et du bras sont ceux de la maquette. La pince, les moyeux et les interfaces mécaniques sont schématiques.</p></section>"
)
html = PAGE.read_text()
block = f"<!-- views:start -->\n{section}\n<!-- views:end -->"
html, n = re.subn(r"<!-- views:start -->.*?<!-- views:end -->", lambda m: block, html, flags=re.DOTALL)
assert n == 1
PAGE.write_text(html)
print("views written")
