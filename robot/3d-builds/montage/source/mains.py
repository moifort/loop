"""Articulated right hand, sized on measured people. mm, radians.
Frame: origin at the wrist crease, x to the fingers, y to the thumb side, z out of the back of the hand.
Sizes: ANSUR II public files (4,082 men, 1,986 women). Bone lengths: Buryanov & Kotiuk 2010, table I, scaled on hand length.
Finger radii and joint limits are estimates."""
import numpy as np
TAILLES = {'petite': (165., 72.), 'moyenne': (193., 88.), 'grande': (210., 96.)}     # hand length, breadth: woman P5, man P50, man P95
OS = {'pouce': (46.22, 31.57, 21.67, 5.67), 'index': (68.12, 39.78, 22.38, 15.82, 3.84), 'majeur': (64.6, 44.63, 26.33, 17.4, 3.95), 'annulaire': (58., 41.37, 25.65, 17.3, 3.95), 'auriculaire': (53.69, 32.74, 18.11, 15.96, 3.73)}
RAY = {'pouce': (14, 12.5, 11.2, 9.6), 'index': (13.2, 10.6, 9.6, 8.), 'majeur': (13.4, 10.8, 9.8, 8.1), 'annulaire': (12.8, 10.2, 9.2, 7.6), 'auriculaire': (11.8, 8.9, 8., 6.8)}
MCP = {'index': (100., 30.5, 0), 'majeur': (100., 8.5, 2.), 'annulaire': (93.5, -11., 0), 'auriculaire': (85., -32., -4.)}
D4 = ['index', 'majeur', 'annulaire', 'auriculaire']; r_ = np.radians
# joints: 0-2 position, 3-5 rotation vector, 6 wrist flexion, 7 wrist deviation, 8-12 thumb (3 at the base, 2), then 4 per finger: spread, 3 flexions
NOMS = ['x', 'y', 'z', 'rx', 'ry', 'rz', 'pf', 'pd', 'po', 'pa', 'pr', 'pm', 'pi'] + [f'{d[:3]}{k}' for d in D4 for k in 'abcd']
BAS = np.array([-1e3] * 6 + [r_(-60), r_(-25), r_(-50), r_(-40), r_(-45), r_(-10), r_(-15)] + [r_(-18), r_(-20), 0, 0] * 4)
HAU = np.array([1e3] * 6 + [r_(60), r_(30), r_(50), r_(50), r_(45), r_(55), r_(75)] + [r_(18), r_(88), r_(105), r_(75)] * 4)
REPOS = np.array([0.] * 8 + [0, 0, 0, r_(15), r_(15)] + [0, r_(25), r_(30), r_(18)] * 4)
def rot(v):
    """rotation vectors (..., 3) -> matrices"""
    a = np.linalg.norm(v, axis=-1)[..., None, None] + 1e-12; k = v[..., None, :] / a; z = np.zeros(v.shape[:-1]); x, y, w = np.moveaxis(k[..., 0, :], -1, 0)
    K = np.stack([np.stack([z, -w, y], -1), np.stack([w, z, -x], -1), np.stack([-y, x, z], -1)], -2); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)
def ax(a, i): v = np.zeros(a.shape + (3,)); v[..., i] = a; return rot(v)
class Main:
    def __init__(s, taille='moyenne', gauche=False):
        L, B = TAILLES[taille]; s.k, s.b = L / 193., B / 88.; s.nom = taille; s.m = np.array([1, -1 if gauche else 1, 1.])
        # capsules: (name, start frame index, radii) ; spheres every 4 mm on their axis
        s.cap = []; k, b = s.k, s.b
        for d in D4: r = np.array(RAY[d]) * b; s.cap += [(d, 0, r[0], r[1]), (d, 1, r[1], r[2]), (d, 2, r[2], r[3])]
        r = np.array(RAY['pouce']) * b; s.cap += [('pouce', 0, r[0] * 1.1, r[1]), ('pouce', 1, r[1], r[2]), ('pouce', 2, r[2], r[3])]
        s.paume = [((8, 14, -2), (100, 30.5, -1), 16, 13.4), ((8, 5, -2), (100, 8.5, 0), 17, 13.6), ((8, -6, -2), (93.5, -11, -1), 17, 13), ((8, -13, -2), (85, -32, -4), 16, 12), ((18, -20, -9), (72, -27, -8), 13, 12.5)]
        s.bras = [((0, 11, 0), (-70, 13, 0), 19, 23), ((0, -11, 0), (-70, -13, 0), 19, 23), ((-70, 13, 0), (-230, 17, 0), 23, 33), ((-70, -13, 0), (-230, -17, 0), 23, 33)]
        s.T = [np.linspace(0, 1, n) for n in (9, 7, 6)]
    def fk(s, q):
        """q (B, 29) -> joints per digit (B, n, 3), pad centres and directions, palm and forearm ends"""
        q = np.atleast_2d(q); k, b = s.k, s.b; P = q[:, None, :3]; W = rot(q[:, 3:6]); m = s.m
        w = lambda p: P + np.einsum('bij,bnj->bni', W, p * m); J = {}; Pad = {}; Dir = {}
        B = len(q); e = lambda *v: np.broadcast_to(np.array(v, float), (B, 3))
        for i, d in enumerate(D4):
            a = q[:, 13 + 4 * i:17 + 4 * i]; p = np.array(MCP[d]) * [k, b, 1]; base = np.array([0, 0, r_({'index': 3, 'majeur': 0, 'annulaire': -3, 'auriculaire': -7}[d])])
            M = rot(np.broadcast_to(base, (B, 3))) @ ax(a[:, 0], 2); pts = [np.broadcast_to(p, (B, 3))]; L = np.array(OS[d][1:]) * k
            for j in range(3):
                M = M @ ax(a[:, 1 + j], 1); l = L[j] if j < 2 else L[2] + L[3] - RAY[d][3] * b; pts.append(pts[-1] + M[:, :, 0] * l)
            J[d] = w(np.stack(pts, 1)); Pad[d] = J[d][:, 3] - .22 * (J[d][:, 3] - J[d][:, 2]); Dir[d] = np.einsum('bij,bj->bi', W, -M[:, :, 2] * m)
        a = q[:, 8:13]; p = np.array([20 * k, 22 * b, -8]); x = np.array([.72, .55, -.42]); x /= np.linalg.norm(x); z = np.array([.25, .45, .86]); z -= x * (x @ z); z /= np.linalg.norm(z)
        M = np.stack([x, np.cross(z, x), z], 1)[None] @ rot(a[:, [2, 0, 1]]); pts = [np.broadcast_to(p, (B, 3))]; L = np.array(OS['pouce']) * k; R0 = M
        pts.append(pts[-1] + M[:, :, 0] * L[0] * .92)
        for j in (3, 4): M = M @ ax(-a[:, j], 2) ; pts.append(pts[-1] + M[:, :, 0] * (L[1] if j == 3 else L[2] + L[3] - RAY['pouce'][3] * b))
        J['pouce'] = w(np.stack(pts, 1)); Pad['pouce'] = J['pouce'][:, 3] - .25 * (J['pouce'][:, 3] - J['pouce'][:, 2]); Dir['pouce'] = np.einsum('bij,bj->bi', W, -M[:, :, 1] * m)
        pal = w(np.broadcast_to(np.array([p for c in s.paume for p in c[:2]]) * [k, b, b], (B, 2 * len(s.paume), 3)))
        F = ax(q[:, 6], 1) @ ax(q[:, 7], 2); av = w(np.einsum('bij,nj->bni', F, np.array([p for c in s.bras for p in c[:2]]) * [k, b, b])); return J, Pad, Dir, pal, av
    def spheres(s, q, avant=True):
        """centres (B, n, 3), radii (n), labels (n)"""
        J, Pad, Dir, pal, av = s.fk(q); C = []; R = []; E = []
        def seg(a, c, ra, rb, n, l): t = np.linspace(0, 1, n); C.append(a[:, None] * (1 - t)[:, None] + c[:, None] * t[:, None]); R.append(ra + (rb - ra) * t); E.extend([l] * n)
        for d, j, ra, rb in s.cap: seg(J[d][:, j], J[d][:, j + 1], ra, rb, (9, 6, 5)[j], f'{d}{j}')
        for i, c in enumerate(s.paume): seg(pal[:, 2 * i], pal[:, 2 * i + 1], c[2] * s.b, c[3] * s.b, 12, 'paume')
        if avant:
            for i, c in enumerate(s.bras): seg(av[:, 2 * i], av[:, 2 * i + 1], c[2] * s.b, c[3] * s.b, 9 if i < 2 else 16, 'avant-bras')
        return np.concatenate(C, 1), np.concatenate(R), np.array(E), Pad, Dir
    def rayon(s, d): return RAY[d][3] * s.b * .78 + RAY[d][2] * s.b * .22
def peau(M, q, h=2.2, avant=True, fond=5.):
    """skin mesh: smooth union of the capsules (vertices, faces) for pictures"""
    from skimage.measure import marching_cubes
    J, _, _, pal, av = M.fk(q); S = [(J[d][0, j], J[d][0, j + 1], a, b, d) for d, j, a, b in M.cap] + [(pal[0, 2 * i], pal[0, 2 * i + 1], c[2] * M.b, c[3] * M.b, 'p') for i, c in enumerate(M.paume)]
    if avant: S += [(av[0, 2 * i], av[0, 2 * i + 1], c[2] * M.b, c[3] * M.b, 'p') for i, c in enumerate(M.bras)]
    P = np.array([p for c in S for p in c[:2]]); lo = P.min(0) - 40; n = np.ceil((P.max(0) + 40 - lo) / h).astype(int)
    G = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype(np.float32); D = {}
    for a, c, ra, rb, l in S:
        r = max(ra, rb) + 3 * fond + 4; i0 = np.maximum(((np.minimum(a, c) - r - lo) / h).astype(int), 0); i1 = np.minimum(((np.maximum(a, c) + r - lo) / h).astype(int) + 1, n); sl = tuple(slice(i0[i], i1[i]) for i in range(3))
        g = G[sl]; u = c - a; t = np.clip((g - a) @ u / (u @ u), 0, 1); d = np.linalg.norm(g - a - t[..., None] * u, axis=-1) - ra - (rb - ra) * t; D.setdefault(l, np.full(n, 60., np.float32)); V = D[l]; o = V[sl]
        m = np.maximum(fond * .6 - abs(o - d), 0) / (fond * .6); V[sl] = np.minimum(o, d) - m * m * fond * .15
    pal_ = D.pop('p'); T = np.full(n, 60., np.float32)
    for V in D.values(): T = np.minimum(T, V)          # fingers do not melt into each other
    m = np.maximum(2 * fond - abs(T - pal_), 0) / (2 * fond); T = np.minimum(T, pal_) - m * m * fond * .5
    v, f, _, _ = marching_cubes(T, 0, spacing=(h,) * 3); return v + lo, f[:, ::-1]
if __name__ == '__main__':
    import pyvista as pv; pv.OFF_SCREEN = True; p = pv.Plotter(shape=(2, 3), window_size=(1500, 1000), off_screen=True)
    for i, t in enumerate(TAILLES):
        M = Main(t); q = REPOS.copy(); v, f = peau(M, q); print(t, 'length %.0f, breadth %.0f' % (v[:, 0].max(), np.ptp(v[abs(v[:, 0] - 92 * M.k) < 6][:, 1])), len(v))
        for j, d in enumerate(((0, 0, 1), (.3, .6, -.75))): p.subplot(j, i); p.background_color = 'white'; p.add_mesh(pv.PolyData(v, np.c_[np.full(len(f), 3), f].ravel()), color='#e3b495', smooth_shading=True); p.view_vector(d, (1, 0, 0)); p.add_text(t, font_size=9, color='black')
    p.screenshot('mains.png')
