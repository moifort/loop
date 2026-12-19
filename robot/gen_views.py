"""Side profile and 3/4 view of Nano S, deployed, drawn with hidden lines removed.

The outlines come from the front projection of nano-bom.html (the reference drawing),
extruded across their real depth. A depth buffer decides which edges stay visible.
Writes the figure between the views markers of nano-bom.html.

Run from the robot folder: uv run --with numpy python gen_views.py
"""
import math, pathlib, re
import numpy as np

HERE = pathlib.Path(__file__).parent
PAGE = HERE / "nano-bom.html"
K = 0.398                     # drawing px per mm, same as the front projection
X0, GROUND = 228.0, 571.0     # J1 axis and ground line in the front projection

# Depth of each part across the S plane (mm, centred on the S).
DEPTH = {("B01", "white"): 135, ("B01", "#ededed"): 56, ("S01", "white"): 56, ("S02", "white"): 56,
         ("S03", "white"): 56, ("A01", "white"): 33, ("A02", "white"): 29, ("A06", "white"): 22,
         ("A06", "#ededed"): 14}
WHEEL_X, WHEEL_R, WHEEL_Y, WHEEL_W = 250, 48, 102, 38
HUBS = {"J03": (0, 1245, 24, 47), "J04": (357.1, 1115.0, 22, 40), "J05": (662.7, 966.0, 18, 31)}


def front_parts():
    html = PAGE.read_text()
    start = html.index('<section id="overall">')
    svg = html[html.index("<svg", start):html.index("</svg>", start)]
    parts = []
    for attrs in re.findall(r"<polygon ([^>]*)>", svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', attrs))
        pts = [tuple(map(float, p.split(","))) for p in a["points"].split()]
        if max(p[0] for p in pts) > 560:
            continue  # folded pose on the right half
        half = DEPTH[(a["data-id"], a["fill"])]
        mm = [((x - X0) / K, (GROUND - y) / K) for x, y in pts]
        parts.append((a["data-id"], mm, -half, half))
    circle = lambda cx, cz, r, n=72: [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            y = sy * WHEEL_Y
            parts.append(("R01", circle(sx * WHEEL_X, WHEEL_R, WHEEL_R), y - WHEEL_W / 2, y + WHEEL_W / 2))
    for jid, (x, z, r, half) in HUBS.items():
        parts.append((jid, circle(x, z, r, 48), -half, half))
    return parts


def dedupe(poly):
    out = []
    for p in poly:
        if not out or math.dist(p, out[-1]) > 1e-6:
            out.append(p)
    if math.dist(out[0], out[-1]) < 1e-6:
        out.pop()
    return out


class Camera:
    def __init__(self, yaw, pitch):
        y, p = math.radians(yaw), math.radians(pitch)
        self.e = np.array([math.cos(p) * math.sin(y), -math.cos(p) * math.cos(y), math.sin(p)])
        r = np.cross([0, 0, 1], self.e)
        self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.e, self.r)

    def project(self, P):
        P = np.asarray(P, float)
        return np.stack([P @ self.r, P @ self.u, -(P @ self.e)], axis=-1)  # screen x, screen up, depth


def faces_and_edges(parts):
    faces, loops, lines = [], [], []
    for pid, poly, y0, y1 in parts:
        poly = dedupe(poly)
        n = len(poly)
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        if area < 0:
            poly = poly[::-1]
        A = np.array([[x, y0, z] for x, z in poly])
        B = np.array([[x, y1, z] for x, z in poly])
        faces.append(("cap", A, np.array([0, -1.0, 0])))
        faces.append(("cap", B, np.array([0, 1.0, 0])))
        loops += [A, B]
        normals = []
        for i in range(n):
            (xa, za), (xb, zb) = poly[i], poly[(i + 1) % n]
            nx, nz = zb - za, -(xb - xa)  # outward for a counter-clockwise outline in (x, z)
            L = math.hypot(nx, nz) or 1
            normals.append(np.array([nx / L, 0, nz / L]))
            faces.append(("side", np.array([A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]]), normals[-1]))
        lines.append((A, B, normals))
    return faces, loops, lines


def render(parts, cam, px):
    """Return visible polylines in screen mm (x right, y up)."""
    faces, loops, lines = faces_and_edges(parts)
    allpts = np.vstack([cam.project(f[1]) for f in faces])
    lo, hi = allpts[:, :2].min(0) - 5, allpts[:, :2].max(0) + 5
    W, H = (np.ceil((hi - lo) * px)).astype(int) + 1
    zbuf = np.full((H, W), np.inf)
    to_pix = lambda S: np.stack([(S[:, 0] - lo[0]) * px, (hi[1] - S[:, 1]) * px], 1)
    for kind, P, nrm in faces:
        if abs(nrm @ cam.e) < 1e-3:
            continue  # edge-on
        S = cam.project(P)
        Q = to_pix(S)
        x0, y0 = np.floor(Q.min(0)).astype(int)
        x1, y1 = np.ceil(Q.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        inside = np.zeros(gx.shape, bool)
        qx, qy = Q[:, 0], Q[:, 1]
        jx, jy = np.roll(qx, 1), np.roll(qy, 1)
        for ax, ay, bx, by in zip(qx, qy, jx, jy):
            cond = (ay > gy) != (by > gy)
            with np.errstate(divide="ignore", invalid="ignore"):
                xs = (bx - ax) * (gy - ay) / (by - ay) + ax
            inside ^= cond & (gx < xs)
        if not inside.any():
            continue
        # Depth plane through the face: depth = a*u + b*v + c in pixel coordinates.
        M = np.c_[Q, np.ones(len(Q))]
        coef, *_ = np.linalg.lstsq(M, S[:, 2], rcond=None)
        d = coef[0] * gx + coef[1] * gy + coef[2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        np.minimum(sub, np.where(inside, d, np.inf), out=sub)

    pad = np.pad(zbuf, 1, constant_values=np.inf)
    zmax = np.max(np.stack([pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)]), 0)

    def visible_runs(P3, closed):
        if closed:
            P3 = np.vstack([P3, P3[:1]])
        out = []
        for a, b in zip(P3[:-1], P3[1:]):
            n = max(2, int(np.linalg.norm(b - a) * px / 0.7) + 1)
            seg = a + (b - a) * np.linspace(0, 1, n)[:, None]
            if out:
                seg = seg[1:]
            out.append(seg)
        P = np.vstack(out)
        S = cam.project(P)
        Q = to_pix(S)
        ix = np.clip(Q[:, 0].astype(int), 0, W - 1)
        iy = np.clip(Q[:, 1].astype(int), 0, H - 1)
        vis = S[:, 2] <= zmax[iy, ix] + 2.5
        runs, cur = [], []
        for ok, s in zip(vis, S):
            if ok:
                cur.append(s[:2])
            elif cur:
                runs.append(cur); cur = []
        if cur:
            runs.append(cur)
        return [np.array(r) for r in runs if len(r) > 1]

    polylines = []
    for L in loops:
        polylines += visible_runs(L, True)
    for A, B, normals in lines:
        n = len(normals)
        for i in range(n):
            na, nb = normals[i - 1], normals[i]
            crease = na @ nb < math.cos(math.radians(28))
            silhouette = (na @ cam.e > 1e-6) != (nb @ cam.e > 1e-6)
            if crease or silhouette:
                polylines += visible_runs(np.array([A[i], B[i]]), False)
    return polylines


def simplify(run, tol=0.25):
    """Drop collinear samples (tolerance in mm)."""
    keep = np.zeros(len(run), bool)
    keep[[0, -1]] = True
    stack = [(0, len(run) - 1)]
    while stack:  # Ramer-Douglas-Peucker
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, c = run[i], run[j]
        seg = run[i + 1:j] - a
        ac = c - a
        L = np.linalg.norm(ac)
        dist = np.abs(seg[:, 0] * ac[1] - seg[:, 1] * ac[0]) / L if L > 1e-9 else np.linalg.norm(seg, axis=1)
        k = int(dist.argmax())
        if dist[k] > tol:
            keep[i + 1 + k] = True
            stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return run[keep]


out = []
add = out.append
f2 = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


def draw(polylines, ox, oy, scale=K):
    d = []
    for run in polylines:
        run = simplify(run)
        pts = [(ox + p[0] * scale, oy - p[1] * scale) for p in run]
        d.append("M" + "L".join(f"{f2(x)} {f2(y)}" for x, y in pts))
    add(f'<path d="{"".join(d)}"/>')


def thin(x1, y1, x2, y2, color="#666", w=1, dash="none"):
    add(f'<path d="M{f2(x1)} {f2(y1)}L{f2(x2)} {f2(y2)}" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}"/>')


def tick(x, y):
    thin(x - 5, y + 5, x + 5, y - 5, "#666", 1.8)


def label(x, y, s, size=16, anchor="middle", rot=0, pid=None):
    extra = f' data-id="{pid}"' if pid else ""
    add(f'<text transform="translate({f2(x)} {f2(y)}) rotate({rot})" font-size="{size}" fill="#111" stroke="none" '
        f'font-weight="570" text-anchor="{anchor}"{extra}>{s}</text>')


def leader(x1, y1, x2, y2, s, pid, anchor):
    thin(x1, y1, x2, y2, "#151515", 1)
    label(x2 + (4 if anchor == "start" else -4), y2 - 4, s, 17, anchor, pid=pid)


parts = front_parts()

# ---- Side profile, seen from the right (arm side): screen x = Y, depth along X.
side = Camera(90, 0)
SX = 190
side_lines = render(parts, side, 4)
add('<g>')
draw(side_lines, SX, GROUND)
add('</g>')
thin(SX - 150, GROUND, SX + 150, GROUND, "#151515", 1.7)
thin(SX, 40, SX, GROUND + 4, "#666", 1, "7 5")
# 270 base width
yb = 610
for s in (-1, 1):
    thin(SX + s * 135 * K, GROUND - 40, SX + s * 135 * K, yb, "#999", .9)
    tick(SX + s * 135 * K, yb)
thin(SX - 135 * K, yb, SX + 135 * K, yb)
label(SX, 601, "270")
# 112 S depth
ys = GROUND - 880 * K
for s in (-1, 1):
    tick(SX + s * 56 * K, ys)
thin(SX - 56 * K, ys, SX + 56 * K + 34, ys)
label(SX + 56 * K + 38, ys + 5, "112", 16, "start")
# 1293 overall height
xh = SX - 135 * K - 26
thin(xh, GROUND - 1293 * K, xh, GROUND)
tick(xh, GROUND - 1293 * K); tick(xh, GROUND)
thin(xh - 6, GROUND - 1293 * K, SX - 20, GROUND - 1293 * K, "#999", .9)
label(xh - 9, GROUND - 1293 * K / 2, "1 293", 16, "middle", -90)
# 204 wheel track, between wheel centres
yt = 636
for s in (-1, 1):
    thin(SX + s * WHEEL_Y * K, GROUND + 4, SX + s * WHEEL_Y * K, yt + 6, "#999", .9)
    tick(SX + s * WHEEL_Y * K, yt)
thin(SX - WHEEL_Y * K, yt, SX + WHEEL_Y * K, yt)
label(SX + WHEEL_Y * K + 8, yt + 5, "204", 16, "start")
# Leaders
leader(SX + 56 * K, GROUND - 420 * K, SX + 108, GROUND - 470 * K, "S1", "S01", "start")
leader(SX + 33 * K, GROUND - 1245 * K, SX + 108, GROUND - 1290 * K, "J3", "J03", "start")
leader(SX + 135 * K, GROUND - 100 * K, SX + 108, GROUND - 160 * K, "Socle", "B01", "start")
label(SX, 668, "Profil", 16)

# ---- 3/4 view, from the front right, slightly above.
iso = Camera(38, 22)
IX = 640
iso_lines = render(parts, iso, 4)
draw(iso_lines, IX, GROUND - 10)
lab = lambda P: (IX + float(np.dot(P, iso.r)) * K, GROUND - 10 - float(np.dot(P, iso.u)) * K)
for jid, P, dx, dy, anchor in [("J01", (0, -56, 723), -60, 10, "end"), ("J02", (-261, -56, 984), -40, -18, "end"),
                               ("J03", (0, -47, 1245), -46, -22, "end"), ("J04", (357.1, -40, 1115), 30, -40, "start"),
                               ("J05", (662.7, -31, 966), 36, -28, "start")]:
    x, y = lab(P)
    add(f'<circle cx="{f2(x)}" cy="{f2(y)}" r="3" fill="#111" stroke="none"/>')
    leader(x, y, x + dx, y + dy, jid[0] + jid[2], jid, anchor)
for pid, P, dx, dy, anchor in [("S01", (250, -56, 420), 70, 0, "start"), ("S02", (-240, -56, 760), -50, 20, "end"),
                               ("S03", (-200, -56, 1130), -60, 0, "end"), ("R01", (250, -121, 6), 40, 24, "start"),
                               ("B01", (-325, -135, 100), -30, 30, "end")]:
    x, y = lab(P)
    leader(x, y, x + dx, y + dy, {"R01": "Roue", "B01": "Socle"}.get(pid, pid[0] + pid[2]), pid, anchor)
# Axis triad
tx, ty = 880, 520
for vec, name in [((60, 0, 0), "X"), ((0, 60, 0), "Y"), ((0, 0, 60), "Z")]:
    ex = tx + float(np.dot(vec, iso.r)) * .6
    ey = ty - float(np.dot(vec, iso.u)) * .6
    thin(tx, ty, ex, ey, "#151515", 1.2)
    label(ex + (ex - tx) * .35, ey + (ey - ty) * .35 + 5, name, 13)
label(IX, 668, "Vue 3/4", 16)

body = "\n".join(out)
svg = (f'<figure class="figure">\n<svg class="art" role="img" aria-label="Profil et vue 3/4 déployés" viewBox="0 0 960 690" '
       f'xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#151515" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">\n'
       f"{body}\n</svg>\n<figcaption class=\"cap\"><span>Profil et vue 3/4 · déployé · lignes cachées supprimées</span>"
       f"<button data-zoom>Agrandir</button></figcaption>\n</figure>")
html = PAGE.read_text()
block = f"<!-- views:start -->\n{svg}\n<!-- views:end -->"
if "<!-- views:start -->" in html:
    html = re.sub(r"<!-- views:start -->.*?<!-- views:end -->", lambda m: block, html, flags=re.S)
else:
    anchor = '<div class="overview-foot">'
    assert html.count(anchor) == 1
    html = html.replace(anchor, block + "\n" + anchor)
PAGE.write_text(html)
print(len(side_lines), "side runs,", len(iso_lines), "3/4 runs")
