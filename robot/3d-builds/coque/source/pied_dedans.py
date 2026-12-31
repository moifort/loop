"""Brackets inside the S, so that the foot is no wider than the S. A proposal: the prototype in robot/archives is not touched, dispo.py calls these when the shell reads the robot.
The brackets keep their foot, their four bolts and the slot of the front drawer. Above the drawer they step 14 mm inwards and go up into the S through two slots. The S comes down over them, then two dowel pins are pushed in from the left side."""
import os, sys, numpy as np, manifold3d as m3
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import translate
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'habillage', 'source')); import pied
H1, T = 126., 4.                                                         # roof of the base; thickness of the brackets
Y0, Y1 = 57.2, 43.                                                       # inner face of the bracket: beside the drawer, then inside the S
ZP, PENTE = 124., 30.                                                    # where the step starts, and its angle
AXES = [(124., 204.3), (168., 230.5)]; DB = 12.                          # the two pins of the S, where the two M6 were; ISO 8735 dowel pins 12 x 100, M6 thread at one end
BOUT = 50.                                                               # half length of a pin
ZH = ZP + (Y0 - Y1) / np.tan(np.radians(PENTE))                           # end of the step
AILE = [(113, 49), (191, 49), (191, 110), (186, 232), (175, 244), (160, 244), (118, 222), (113, 214)]
JOUR = (138., 167., 63., 115.)                                           # window for the cables, below the step
G = .15; NERF = 8.                                                       # play on each side of the bracket in its groove; thickness of the rib on the inner side
def cs(p):
    out = []
    for g in (p.geoms if hasattr(p, 'geoms') else [p]):
        if g.geom_type == 'Polygon' and g.area > 1e-3: out += [np.array(r.coords)[:-1][::1 if r.is_ccw == (k == 0) else -1] for k, r in enumerate([g.exterior, *g.interiors])]
    return m3.CrossSection(out)
def en_y(p, a, b):
    """outline p in (x, z), from y = a to b"""
    return m3.Manifold.extrude(cs(p), b - a).transform(np.array([[1, 0, 0, 0], [0, 0, -1, b], [0, 1, 0, 0]], float))
def rond(p, r): return p.buffer(-r, quad_segs=24).buffer(r, quad_segs=24)
def silhouette(trous=True):
    p = rond(Polygon(AILE).buffer(0), 8.).union(box(113, 49, 191, 90)); x0, x1, z0, z1 = JOUR
    if trous: p = p - rond(box(x0, z0, x1, z1), 9.) - box(118., 63., 130.6, 67.4)
    return p
def profil():
    """thickness of the bracket in (y, z): foot, bend, wing, step, wing. Inner radius 4 at the foot, 6 at the step"""
    m = T / 2; P = [(84., 49 + m), (Y0 + m, 49 + m), (Y0 + m, ZP), (Y1 + m, ZH), (Y1 + m, 244.)]; R = [0, 4 + m, 6 + m, 6 + m, 0]; L = [P[0]]                # middle line, corners cut round
    for i in (1, 2, 3):
        p = np.array(P[i]); a, b = (np.array(P[j]) - p for j in (i - 1, i + 1)); a, b = a / np.hypot(*a), b / np.hypot(*b); t = np.arccos(np.clip(a @ b, -1, 1)); d = R[i] / np.tan(t / 2); c = p + (a + b) / np.hypot(*(a + b)) * R[i] / np.sin(t / 2); u, v = p + a * d - c, p + b * d - c
        t0 = np.arctan2(u[1], u[0]); dt = (np.arctan2(v[1], v[0]) - t0 + np.pi) % (2 * np.pi) - np.pi; L += [tuple(c + R[i] * np.array([np.cos(t0 + dt * k), np.sin(t0 + dt * k)])) for k in np.linspace(0, 1, 25)]
    return LineString(L + [P[-1]]).buffer(m, cap_style='flat')
def equerre(cote=1):
    k = m3.Manifold.extrude(cs(profil()), 100.).transform(np.array([[0, 0, 1, 100], [1, 0, 0, 0], [0, 1, 0, 0]], float)) ^ en_y(silhouette(), 0, 90)
    k = k - m3.Manifold.batch_boolean([m3.Manifold.cylinder(10, 3.3, 3.3, 48).translate([x, 72, 45]) for x in (128, 176)] + [en_y(Point(a).buffer(DB / 2, quad_segs=24), 30, 60) for a in AXES], m3.OpType.Add)
    return k if cote > 0 else k.mirror([0, 1, 0])
def broches():
    """the two pins, each held by an M6 screw and a washer sunk in the left side of the S"""
    return m3.Manifold.batch_boolean([en_y(Point(a).buffer(r, quad_segs=24), y0, y1) for a in AXES for r, y0, y1 in ((DB / 2, -BOUT, BOUT), (8., BOUT, BOUT + 1.6), (5.25, BOUT + 1.6, BOUT + 4.9))], m3.OpType.Add)
def tube(e0, e1):
    """ring of the S between two depths under its faces, in (x, z)"""
    c = Point(0, pied.C1); return c.buffer(pied.R0 + 48.5 - e0, quad_segs=256) - c.buffer(pied.R0 - 48.5 + e1, quad_segs=256)
def s1_4(k):
    k = k + m3.Manifold.batch_boolean([en_y(Point(a).buffer(6.6), -56., -49.) for a in AXES], m3.OpType.Add)           # on the right the holes no longer go through
    k = k ^ en_y(box(0, 0, 400, 400), -56.02, 56.02)                                                                     # the pads that rested on the outer brackets go
    creux = tube(3., 3.); sil = silhouette(False); zone = sil.buffer(9., quad_segs=12) & creux & box(0, 150, 400, 254)
    aj = []
    for s in (1, -1):
        d = lambda a, b: sorted((s * a, s * b))
        aj += [en_y(zone, *d(Y1 - G - NERF, 50.))]
    from formes import arc, CORPS                                                                       # nothing added comes out of the faces of the S
    k = k + (m3.Manifold.batch_boolean(aj, m3.OpType.Add) ^ arc(pied.C1, -80., -36., CORPS))
    b = sil.buffer(G, quad_segs=8); q = b
    for d in range(4, 90, 4): q = q.union(translate(b, 0, -d))                             # the S comes down over the brackets: what lies under them has to be open
    for s in (1, -1): k = k - en_y(q, *sorted((s * (Y1 - G), s * (Y1 + T + G))))
    trou = lambda r, y0, y1: [en_y(Point(a).buffer(r, quad_segs=24), y0, y1) for a in AXES]
    return k - m3.Manifold.batch_boolean(trou(DB / 2 + .1, -BOUT - .3, 60) + trou(9., BOUT - .05, 60), m3.OpType.Add)
