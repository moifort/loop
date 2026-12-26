"""The small technical drawings of the three sensors (« Une vision avancée »), drawn from the CAD: feature lines, hidden parts removed.
Rewrites what stands between <!-- schemas --> and <!-- /schemas --> in index.html. Needs numpy, trimesh, embreex. usage: python schemas.py"""
import base64, io, re
from pathlib import Path
import numpy as np, trimesh

ICI = Path(__file__).resolve().parent
P = ICI.parents[1] / 'robot/archives/prototype-20261225/neuf/project'


def piece(f):
    m = trimesh.load(io.BytesIO(base64.b64decode((P / f'{f}.stl.txt').read_text())), file_type='stl'); m.merge_vertices(); return m


def vue(m, d, u, angle=28, pas=.35):
    """segments seen from direction d (part to eye), u up, in mm around the middle of the view, y down"""
    d, u = (np.array(v, float) / np.linalg.norm(v) for v in (d, u)); r = np.cross(u, d)
    vif = m.face_adjacency_angles > np.radians(angle); n = m.face_normals[m.face_adjacency]
    bord = ((n[:, 0] @ d) * (n[:, 1] @ d) <= 1e-9) & (m.face_adjacency_angles > 1e-3)
    E = np.unique(np.sort(m.face_adjacency_edges[vif | bord], 1), axis=0); T = []
    for a, b in m.vertices[E]:
        k = max(2, int(np.linalg.norm(b - a) / pas) + 1); T.append((a, b, k, a + (b - a) * ((np.arange(k) + .5) / k)[:, None]))
    pts = np.vstack([t[3] for t in T]); D = np.tile(d, (len(pts), 1))
    cache = m.ray.intersects_any(pts + d * .06, D) & m.ray.intersects_any(pts + d * .06 + r * .05 + u * .05, D)
    S, i = [], 0
    for a, b, k, _ in T:
        voit = ~cache[i:i + k]; i += k; s = None
        for j in range(k + 1):
            if j < k and voit[j]: s = j if s is None else s
            elif s is not None:
                q = [((x @ r), -(x @ u)) for x in (a + (b - a) * s / k, a + (b - a) * j / k)]; s = None
                if np.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]) > .2: S.append(q)
    S = np.array(S); lo, hi = S.reshape(-1, 2).min(0), S.reshape(-1, 2).max(0); return S - (lo + hi) / 2, hi - lo


def trace(S, e, x, y):
    """joins the segments end to end, drops doubles, scale e, middle at x, y"""
    V = {}; vus = set()
    for a, b in S:
        A, B = (tuple(np.round(p * e, 1)) for p in (a, b))
        if A == B or (A, B) in vus or (B, A) in vus: continue
        vus.add((A, B)); V.setdefault(A, []).append(B); V.setdefault(B, []).append(A)
    f = lambda p: f'{p[0] + x:.1f} {p[1] + y:.1f}'.replace('.0', ''); out = []
    while V:
        p = next((k for k, v in V.items() if len(v) == 1), next(iter(V))); L = [p]
        while V.get(p):
            q = V[p].pop(); V[q].remove(p)
            if not V[p]: del V[p]
            if len(L) > 1:      # straight on: one single line
                u, w = np.subtract(L[-1], L[-2]), np.subtract(q, L[-1])
                if abs(u[0] * w[1] - u[1] * w[0]) < .02 * np.hypot(*u) * np.hypot(*w) and u @ w > 0: L.pop()
            L.append(q); p = q
        V.pop(p, None); out.append('M' + 'L'.join(map(f, L)))
    return ''.join(out)


def cote(x0, y0, x1, y1, texte, dx=0, dy=0, tourne=False):
    """a dimension line, ticks across its ends"""
    n = np.array([y1 - y0, x0 - x1], float); n *= 3 / np.hypot(*n); mx, my = (x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy
    t = f'<text x="{mx:g}" y="{my:g}"' + (f' transform="rotate(-90 {mx:g} {my:g})"' if tourne else '') + f'>{texte}</text>'
    return f'<path class="c" d="M{x0:g} {y0:g}L{x1:g} {y1:g}' + ''.join(f'M{x - n[0]:.1f} {y - n[1]:.1f}L{x + n[0]:.1f} {y + n[1]:.1f}' for x, y in ((x0, y0), (x1, y1))) + f'"/>{t}'


def carte(motif, de, lieu, nom, ref, w, h, corps):
    return (f'    <figure class="eti capteur" data-p="^{motif}@" data-de="{de}" data-fin="8.76" {lieu} aria-hidden="true"><figcaption><b>{nom}</b>{ref}</figcaption>'
            f'<svg viewBox="0 0 {w} {h}" style="--w: {w}">{corps}</svg></figure>\n')


R2 = .5 ** .5
# depth camera, from the front; the lens axes in chain lines
g, tg = vue(piece('camera_scene'), (R2, 0, -R2), (R2, 0, R2)); e = 1.3
sc = carte('camera_scene', 8.61, 'data-x="-92" data-y="-52" data-px="0" data-py="-34"', 'Caméra de profondeur', 'Orbbec Gemini 335', 158, 74,
           f'<path class="t" pathLength="1" d="{trace(g, e, 62, 24)}"/><path class="a" d="M0 24H124M62 1V47"/>' + cote(62 - tg[0] * e / 2, 58, 62 + tg[0] * e / 2, 58, '90 mm', 0, 14) + cote(134, 24 - 12.5 * e, 134, 24 + 12.5 * e, '25', 13, 4))
# LiDAR, from the side; the scan plane goes round
l, tl = vue(piece('lidar'), (0, -1, 0), (0, 0, 1)); e = 1.05; b = 26 + tl[1] * e / 2
li = carte('lidar', 8.63, 'data-x="-78" data-y="0" data-px="0" data-py="37"', 'LiDAR', 'RPLIDAR C1', 158, 73,
           f'<path class="t" pathLength="1" d="{trace(l, e, 62, 26)}"/><path class="a" d="M62 0V52M10 13H114"/><path class="c" d="M16 9L10 13L16 17M108 9L114 13L108 17"/>' + cote(62 - tl[0] * e / 2, 57, 62 + tl[0] * e / 2, 57, '55,6 mm', 0, 14) + cote(134, b - tl[1] * e, 134, b, '41,3', 13, 4, True))
# hand camera, from the front then from the side
m = piece('camera_prise_module'); d = np.array([-1, 0, 0.]); f1, t1 = vue(m, d, (0, 0, 1)); f2, t2 = vue(m, (0, -1, 0), (0, 0, 1)); e = 1.5
ma = carte('camera_prise', 8.65, 'data-x="0" data-y="-58" data-px="0" data-py="-34"', 'Caméra de la main', 'Module USB', 130, 80,
           f'<path class="t" pathLength="1" d="{trace(f1, e, 28, 28)}{trace(f2, e, 100, 28)}"/><path class="a" d="M0 28H128M28 0V56"/>' + cote(4, 64, 52, 64, '32 mm', 0, 14) + cote(100 - t2[0] * e / 2, 64, 100 + t2[0] * e / 2, 64, f'{t2[0]:.0f}', 0, 14))
H = ICI.parent / 'index.html'; s = H.read_text()
s, n = re.subn(r'(<!-- schemas -->\n).*?( *<!-- /schemas -->)', lambda k: k[1] + sc + li + ma + k[2], s, flags=re.S); assert n == 1
H.write_text(s); print([round(float(v), 1) for v in (*tg, *tl, *t1, *t2)], len(sc), len(li), len(ma))
