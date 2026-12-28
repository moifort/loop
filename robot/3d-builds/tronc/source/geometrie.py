"""Simplified trunk-and-arms version of the middle of S1. S1's arc is centred on (0, 462), radius 261, in the robot frame, mm.
A section is drawn in (rho, y): rho = distance to the arc centre minus 261, y = across the robot (the cables run on the -y side)."""
import numpy as np, manifold3d as m3
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
R, C = 261., np.array([0., 462.])
A0, A1 = -34.75, 47.75                      # today's joints: the two middle pieces of S1 go, the heel and the motor piece stay
MIL = (A0 + A1) / 2
NOEUD, LEVRE = 2.4, 6.                      # full-section collar, then the lip that carries the edge of the cover, in degrees from the joint
APPUIS = np.linspace(A0 + LEVRE, A1 - LEVRE, 5)   # the two nodes and three sets of arms, 80 mm apart
H, W, RC = 48., 56., 20.                    # half sizes and corner radius of today's body
h, w, rc, t = 30., 35., 8., 6.              # trunk 60 x 70, 6 mm wall
DEC = 2.6                                   # mm the sleeve moves towards the trunk
P_T, P_P = 1.0, 1.4                         # fabric, printed plate
def rr(a, b, r, n=10):
    """rounded rectangle, always the same number of points in the same order"""
    q = np.radians(np.linspace(0, 90, n)); P = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        a_ = q + k * np.pi / 2; P.append(np.c_[sx * (a - r) + r * np.cos(a_), sy * (b - r) + r * np.sin(a_)])
    return np.vstack(P)
def pos(ang, P):
    a = np.radians(ang); r = R + P[:, 0]; return np.c_[r * np.cos(a), P[:, 1], C[1] + r * np.sin(a)]
def solide(V, F):
    m = m3.Manifold(m3.Mesh(np.asarray(V, np.float32), np.asarray(F, np.uint32)))
    if m.volume() < 0: m = m3.Manifold(m3.Mesh(np.asarray(V, np.float32), np.asarray(F, np.uint32)[:, ::-1]))
    assert m.status() == m3.Error.NoError and m.volume() > 0, m.status(); return m
def balaye(S):
    """closed solid through sections [(angle, points)], convex or not: caps are triangulated by manifold"""
    n = len(S[0][1]); V = np.vstack([pos(a, P) for a, P in S]); F = []
    for i in range(len(S) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F += [(a, b, a + n), (b, b + n, a + n)]
    T = m3.triangulate([S[0][1].astype(np.float64)]); k = (len(S) - 1) * n
    F += [(x[2], x[1], x[0]) for x in T.tolist()] + [(k + x[0], k + x[1], k + x[2]) for x in T.tolist()]; return solide(V, F)
def arc(a, b, P, pas=2.): return balaye([(q, P) for q in np.linspace(a, b, max(2, int(abs(b - a) / pas) + 1))])
def deux_d(p):
    p = p if p.geom_type == 'Polygon' else None; assert p is not None; return [np.array(r.coords)[:-1][:: 1 if r.is_ccw == (k == 0) else -1] for k, r in enumerate([p.exterior, *p.interiors])]
def plat(ang, poly, e):
    """flat part e mm thick, square to the arc at this angle"""
    s = m3.Manifold.extrude(m3.CrossSection(deux_d(poly)), e).translate([0, 0, -e / 2]); a = np.radians(ang); u = np.array([np.cos(a), 0, np.sin(a)]); y = np.array([0, 1., 0]); n = np.cross(u, y); o = np.array([R * u[0], 0, C[1] + R * u[2]]); return s.transform(np.c_[u, y, n, o])
env = Polygon(rr(H, W, RC, 24))
corps = lambda d: rr(H - d, W - d, max(RC - d, 1))
def tronc(voisins=()):
    """two printed halves, a collar at each end that takes over today's joints. voisins: the parts whose sleeves enter it"""
    plein = arc(A0, A1, rr(h, w, rc)); creux = arc(A0 - 1, A1 + 1, rr(h - t, w - t, 3.))
    def noeud(a, s):
        m = lambda k, d=0: rr(h + (H - 2 - h) * k - d, w + (W - 2 - w) * k - d, rc + (RC - 2 - rc) * k - d * .6); f = lambda x: x * x * (3 - 2 * x)
        col = arc(*sorted((a, a + s * NOEUD)), corps(0)) + arc(*sorted((a, a + s * LEVRE)), corps(2)) - arc(*sorted((a - s, a + s * (LEVRE + .01))), corps(6.5))
        cone = lambda d: balaye([(a + s * (LEVRE + 8 * k), m(1 - f(k), d)) for k in np.linspace(0, 1, 9)][::s])
        return col + (cone(0) - cone(4.5))
    passage = arc(A0 - 1, A1 + 1, rr(11.5, 15, 3) + [-17, -55]); T = plein + noeud(A0, 1) + noeud(A1, -1) - passage - creux
    for v in voisins: T = T - v
    d = np.radians(MIL); n = np.array([-np.sin(d), 0, np.cos(d)]); o = np.array([0, 0, C[1]]) @ n
    a, b = T.split_by_plane(n.tolist(), float(o)); return tuple(max(x.decompose(), key=lambda q: q.volume()) for x in (b, a))
def bras(ang):
    """four arms from the corners of the trunk, a pad at the end of each, an open clip for the sleeve on the cable side"""
    col = Polygon(rr(h + 3.5, w + 3.5, rc + 3.5)) - Polygon(rr(h + .15, w + .15, rc)); S = [col]; bord = env.buffer(-P_P - .3)
    patin = bord - env.buffer(-6.)
    for sx in (1, -1):
        for sy in (1, -1):
            S.append(LineString([(sx * 29, sy * 34.5), (sx * 41.5, sy * 49)]).buffer(4.5, cap_style='flat') & bord); S.append(patin & box(*sorted((sx * 26, sx * 60))[:1], *sorted((sy * 34, sy * 70))[:1], *sorted((sx * 26, sx * 60))[1:], *sorted((sy * 34, sy * 70))[1:]))
    S.append(box(-27, -53.5, -24.6, -36)); S.append(box(-9.4, -53.5, -7, -36)); S.append(box(-26, -41.6, -8, -36))
    S += [Point(-24.9, -52.6).buffer(1.2), Point(-9.1, -52.6).buffer(1.2)]
    s = unary_union(S).buffer(1.2).buffer(-2.4).buffer(1.2) - Polygon(rr(h + .15, w + .15, rc)); s = s & bord
    s = max(s.geoms, key=lambda q: q.area) if s.geom_type != 'Polygon' else s; return plat(ang, s, 10.) - m3.Manifold.batch_boolean(joncs(2.15), m3.OpType.Add)
def aimants():
    L = []
    for a in APPUIS[1:-1]:
        for sx in (1, -1):
            for sy in (1, -1): q = np.radians(a); L.append(m3.Manifold.cylinder(3, 4, 4, 24).transform(np.c_[[np.cos(q), 0, np.sin(q)], [-np.sin(q), 0, np.cos(q)], [0, sy, 0], pos(a, np.array([[sx * 29., sy * 51.45]]))[0]]) if sy < 0 else m3.Manifold.cylinder(3, 4, 4, 24).transform(np.c_[[-np.sin(q), 0, np.cos(q)], [np.cos(q), 0, np.sin(q)], [0, 1, 0], pos(a, np.array([[sx * 29., 51.45]]))[0]]))
    return L
def plaques():
    """half shells, left and right, two along the arc: the edges rest on the nodes, magnets on the arms"""
    e = 1.5 / R * 57.3; L = {}
    for k, (a, b) in enumerate(((A0 + NOEUD + .4, MIL - e / 2), (MIL + e / 2, A1 - NOEUD - .4))):
        p = arc(a, b, corps(0), 1.5) - arc(a - 1, b + 1, corps(P_P), 1.5)
        for s, nom in ((1, 'gauche'), (-1, 'droite')): L[f'plaque_{nom}_{k + 1}'] = p.trim_by_plane([0, s, 0], .6)
    return L
def joncs(r=2.):
    """four soft rods clipped in the corners of the arms: they keep the curve of the S under a fabric"""
    q = np.linspace(0, 2 * np.pi, 12, endpoint=False); k = RC - (RC - 3.8) * .7071; return [arc(A0 + LEVRE - 1.5, A1 - LEVRE + 1.5, np.c_[sx * (H - k) + r * np.cos(q), sy * (W - k) + r * np.sin(q)]) for sx in (1, -1) for sy in (1, -1)]
def tissu(jonc=True):
    """sleeve over the rods, a clean arc. Without them it is straight from one support to the next: it dips outside the arc and stands out inside it"""
    ap = np.linspace(A0 + NOEUD + .4, A1 - NOEUD - .4, 25) if jonc else np.r_[A0 + NOEUD + .4, APPUIS, A1 - NOEUD - .4]
    def peau(d):
        S = []
        for a, b in zip(ap[:-1], ap[1:]):
            m, dm = (a + b) / 2, np.radians((b - a) / 2)
            for q in np.linspace(a, b, 3 if jonc else 9)[: None if b == ap[-1] else -1]:
                P = corps(d).copy(); P[:, 0] = (R + P[:, 0]) * np.cos(dm) / np.cos(np.radians(q - m)) - R; S.append((q, P))
        return S
    s = peau(.5); i = peau(.5 + P_T); i[0] = (i[0][0] - .5, i[0][1]); i[-1] = (i[-1][0] + .5, i[-1][1]); T = balaye(s) - balaye(i)
    z = [(q, P) for q, P in s]; Z = []                                          # zip, on the inside of the curve, near the cables
    for q, P in z: r = P[:, 0].min(); Z.append((q, np.array([[r - .8, -2.6], [r + .4, -2.6], [r + .4, 2.6], [r - .8, 2.6]])))
    return T, balaye([(q, P[::-1]) for q, P in Z])
def ecarte(v):
    """today's sleeve and wires, moved up to DEC mm towards the trunk so that the cover closes over them"""
    v = np.array(v, float); a = (np.degrees(np.arctan2(v[:, 2] - C[1], v[:, 0])) + 180) % 360 - 180; r = np.hypot(v[:, 0], v[:, 2] - C[1])
    k = np.clip((a - A0) / 2.4, 0, 1) * np.clip((A1 - a) / 2.4, 0, 1); k = k * k * (3 - 2 * k) * (abs(r - R) < 48) * (v[:, 1] < -30); v[:, 1] += DEC * k; return v
