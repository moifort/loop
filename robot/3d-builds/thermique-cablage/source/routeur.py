"""Cable router: finds a sheath path between two oriented ends, away from every solid, with a minimum bend radius.
Occupancy grid (1.5 mm) from slices of the solids -> distance field -> A* on 3 mm -> smoothing under constraints (gap, radius)."""
import hashlib, heapq, pathlib, pickle, numpy as np
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.optimize import minimize
from matplotlib.path import Path as MP

CACHE = pathlib.Path(__file__).parent / '.cache'

class Grille:
    def __init__(s, solides, lo=(-322, -136, 26), hi=(322, 136, 168), h=1.5):
        s.lo, s.h = np.array(lo, float), h; s.n = np.ceil((np.array(hi) - s.lo) / h).astype(int); s.occ = np.zeros(s.n, bool); s.ajoute(solides)
    def ajoute(s, solides):
        for k in solides:
            if k.is_empty(): continue
            b = np.array(k.bounding_box()); i0 = np.maximum(((b[:3] - s.lo) / s.h).astype(int) - 1, 0); i1 = np.minimum(((b[3:] - s.lo) / s.h).astype(int) + 2, s.n)
            if (i1 <= i0).any(): continue
            xs = s.lo[0] + (np.arange(i0[0], i1[0]) + .5) * s.h; ys = s.lo[1] + (np.arange(i0[1], i1[1]) + .5) * s.h
            q = np.stack(np.meshgrid(xs, ys, indexing='ij'), -1).reshape(-1, 2)
            for iz in range(i0[2], i1[2]):
                m = np.zeros(len(q), bool)
                for p in k.slice(s.lo[2] + (iz + .5) * s.h).to_polygons():
                    if len(p) < 3: continue
                    a, c = p.min(0), p.max(0); w = ((q >= a) & (q <= c)).all(1)
                    if w.any(): m[np.nonzero(w)[0]] ^= MP(p).contains_points(q[w])
                if m.any(): s.occ[i0[0]:i1[0], i0[1]:i1[1], iz] |= m.reshape(len(xs), len(ys))
        s.d = None
    def champ(s):
        if s.d is None: s.d = ((distance_transform_edt(~s.occ) - .5) * s.h).astype(np.float32); s.d[s.occ] = -((distance_transform_edt(s.occ) - .5) * s.h)[s.occ]
        return s.d
    def morceau(s, pts, m=42):
        """same grid, cut around the ends: the distance field is recomputed on the piece only"""
        p = np.array(pts, float); i0 = np.maximum(((p.min(0) - m - s.lo) / s.h).astype(int), 0); i1 = np.minimum(((p.max(0) + m - s.lo) / s.h).astype(int), s.n)
        g = object.__new__(Grille); g.h = s.h; g.lo = s.lo + i0 * s.h; g.n = i1 - i0; g.occ = s.occ[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]; g.d = None; return g
    def dist(s, P):
        return map_coordinates(s.champ(), ((np.asarray(P) - s.lo) / s.h - .5).T, order=1, mode='nearest')
    def grad(s, P, e=1.):
        return np.stack([(s.dist(P + np.eye(3)[i] * e) - s.dist(P - np.eye(3)[i] * e)) / (2 * e) for i in range(3)], 1)

def astar(g, a, b, r, pref=4.):
    """coarse path, 3 mm cells, prefers `pref` mm more room than the strict radius r"""
    k = 2; d = g.champ()[k // 2::k, k // 2::k, k // 2::k]; H = g.h * k; ij = lambda p: tuple(np.clip(((np.array(p) - g.lo) / H).astype(int), 0, np.array(d.shape) - 1)); A, B = ij(a), ij(b)
    V = [(i, j, l) for i in (-1, 0, 1) for j in (-1, 0, 1) for l in (-1, 0, 1) if (i, j, l) != (0, 0, 0)]; L = {v: np.linalg.norm(v) for v in V}
    best = {A: 0.}; par = {}; Q = [(0., A)]; vu = set(); tol = 14 / H
    while Q:
        _, u = heapq.heappop(Q)
        if u == B: break
        if u in vu: continue
        vu.add(u)
        for v in V:
            w = (u[0] + v[0], u[1] + v[1], u[2] + v[2])
            if min(w) < 0 or any(w[i] >= d.shape[i] for i in range(3)) or w in vu: continue
            m = d[w] - r; pres = min(np.linalg.norm(np.subtract(w, A)), np.linalg.norm(np.subtract(w, B)))
            if m < 0 and pres > tol: continue
            c = best[u] + L[v] * (1 + (max(0, pref - m) / pref) ** 2 * 3)
            if c < best.get(w, 1e9): best[w] = c; par[w] = u; heapq.heappush(Q, (c + np.linalg.norm(np.subtract(w, B)), w))
    else: return None
    P = [B]
    while P[-1] != A: P.append(par[P[-1]])
    return g.lo + (np.array(P[::-1]) + .5) * H

def reech(P, pas):
    P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(6, int(round(l[-1] / pas))); return np.stack([np.interp(np.linspace(0, l[-1], n + 1), l, P[:, i]) for i in range(3)], 1)

def rayon(P):
    a, b, c = P[:-2], P[1:-1], P[2:]; u, v, w = (np.linalg.norm(x, axis=1) for x in (b - a, c - b, c - a)); return u * v * w / np.maximum(2 * np.linalg.norm(np.cross(b - a, c - b), axis=1), 1e-9)

def trace(g, a, da, b, db, D, jeu=1.5, R=None, via=(), bout=(8, 8), pas=2.5, libre=(9, 9), nom='', vise=1.):
    """vise: the smoothing aims at vise x R, the path is accepted at R
    several straight lengths out of the plugs, the first path that keeps gap and radius wins, else the best one"""
    R = R or 3 * D; best = None; g = g.morceau([a, b, *via])
    cle = CACHE / (hashlib.sha1(repr([np.round(np.array(x, float), 3).tolist() for x in (a, da, b, db, *via, g.lo)] + [D, jeu, R, bout, pas, libre] + ([vise] if vise != 1 else [])).encode() + g.occ.tobytes()).hexdigest() + '.pkl')      # same ends, same solids around: same path
    if cle.exists(): best = pickle.loads(cle.read_bytes())
    else:
      for u, v in ((1, 1), (1.7, 1.7), (.6, .6), (1.7, .6), (.6, 1.7), (2.4, 1), (1, 2.4), (2.4, 2.4)):
          c = _trace(g, a, da, b, db, D, jeu, R, via, (bout[0] * u, bout[1] * v), pas, libre, nom, vise)
          if best is None or c[0] > best[0]: best = c
          if best[0] >= 0: break
      CACHE.mkdir(exist_ok=True); cle.write_bytes(pickle.dumps(best))
    _, P, ga, ra = best; trace.ok = ga > jeu - .8 and ra > R * .97; L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); print(f"{'ok ' if trace.ok else '!! '}{nom:26s} Ø{D:<4} L {L:5.0f} mm  rayon {ra:5.1f} / {R:.0f}  jeu {ga:4.1f}" + ('' if trace.ok else f"  serré en {P[1:-1][rayon(P).argmin()].round().astype(int).tolist()}, près de {P[4:-4][(g.dist(P[4:-4])).argmin()].round().astype(int).tolist()}"), flush=True); return P

def _trace(g, a, da, b, db, D, jeu, R, via, bout, pas, libre, nom, vise=1.):
    """a, b : ends ; da : direction leaving a ; db : direction arriving in b ; D : sheath diameter ; R : minimum bend radius (3 D)
    libre : length at each end where the gap is not asked (the plug itself)"""
    a, b, da, db = (np.array(x, float) for x in (a, b, da, db)); da /= np.linalg.norm(da); db /= np.linalg.norm(db); r = D / 2 + jeu
    pts = [a + da * bout[0]] + [np.array(v, float) for v in via] + [b - db * bout[1]]; C = [a]
    for p, q in zip(pts, pts[1:]):
        s = astar(g, p, q, r)
        if s is None: print('  !! pas de chemin', nom, p.round(), q.round()); s = np.array([p, q])
        C += [p] + list(s[1:-1])
    C += [pts[-1], b]; P = reech(C, pas); best = None
    for tour in range(5):
        n = len(P); h = np.linalg.norm(np.diff(P, axis=0), axis=1).mean(); fix = np.zeros(n, bool); fix[[0, 1, -2, -1]] = True
        P[1] = a + da * h; P[-2] = b - db * h; F = P.copy(); lib = np.arange(n) * h; w = ((lib > libre[0]) & (lib[::-1] > libre[1])).astype(float); lim = h * h / (R * 1.12 * vise); kd = 4. * 2 ** tour
        def E(x):
            Q = F.copy(); Q[~fix] = x.reshape(-1, 3); G = np.zeros_like(Q); d1 = np.diff(Q, axis=0); L = np.linalg.norm(d1, axis=1); e = 0.
            e += .3 * ((L - h) ** 2).sum() ; t = .6 * ((L - h) / L)[:, None] * d1; G[1:] += t; G[:-1] -= t
            e += .02 * L.sum(); t = .02 * d1 / L[:, None]; G[1:] += t; G[:-1] -= t
            c = Q[2:] - 2 * Q[1:-1] + Q[:-2]; m = np.linalg.norm(c, axis=1) + 1e-9; e += 2. * (m ** 2).sum(); t = 4. * c; o = np.maximum(m - lim, 0); e += 400 * (o ** 2).sum(); t += (800 * o / m)[:, None] * c
            G[2:] += t; G[1:-1] -= 2 * t; G[:-2] += t
            z = np.maximum(r + .5 - g.dist(Q), 0) * w; e += kd * (z ** 2).sum(); G -= (2 * kd * z)[:, None] * g.grad(Q); return e, G[~fix].ravel()
        s = minimize(E, P[~fix].ravel(), jac=True, method='L-BFGS-B', options=dict(maxiter=500, maxcor=20)); P = F.copy(); P[~fix] = s.x.reshape(-1, 3); P = reech(P, pas)
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = (l > libre[0]) & (l[-1] - l > libre[1]); ga = (g.dist(P[m]) - D / 2).min() if m.any() else 99.; ra = rayon(P).min(); sc = min(ga - jeu + .6, 0) + min(ra / R - 1, 0) * 5
        if best is None or sc > best[0]: best = (sc, P.copy(), ga, ra)
        if sc >= 0: break
    return best
