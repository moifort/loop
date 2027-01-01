"""Untangles the wires of the base. ./run.sh range_fils.py   writes ../fils_socle.json, read by dispo.fils().
Starts from dispo.depart(), where the wires follow the parts they end on but cross each other. All of them are then relaxed together: they push each other away, stay off every solid,
keep their bend radius, and stay as short as they can. Their ends, in the plugs and terminals, do not move."""
from formes import *
import dispo
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree
LO, HI, H = np.array([-322., -122., 22.]), np.array([290., 122., 172.]), 1.     # grid of the distances to the solids
PAS, JEU_F, JEU_M = 2., .25, .5                                                  # mm between two points of a wire; room between two wires, and between a wire and a solid
MOU = ('cable', 'faisceau', 'gaine', 'colliers_socle')
def solides():
    """what the wires go round: every part of the base and of the foot, the shell, and the sheath that goes up the S"""
    K = {n: M_(n, Q0) for n in uses if (lien(n) == 'chassis' or n.startswith('roue_')) and not n.startswith(MOU)}; K['cables_recepteur'] = M_('cables_recepteur', Q0)
    K.update({f'coque_{n}': k for n, (l, k) in coques().items() if l == 'chassis'})
    b = K['batterie'].bounding_box(); K['sortie_batterie'] = dispo.bte(b[0], b[3], b[1], b[4], b[5] - 1, 140) + dispo.bte(-84, 4, b[1] - 5.5, b[1], 66, 140); return K      # nothing over the battery: it lifts straight up. Beside it, room for the ties
def champ(K):
    """distance to the nearest solid, negative inside"""
    n = ((HI - LO) / H).astype(int); O = np.zeros(n, bool)
    for k in K.values():
        b = np.array(k.bounding_box()); i0 = np.clip(((b[:3] - LO) / H).astype(int) - 1, 0, n); i1 = np.clip(((b[3:] - LO) / H).astype(int) + 2, 0, n); w = i1 - i0
        if (w <= 0).any(): continue
        for z in range(i0[2], i1[2]):
            c = np.zeros((w[1], w[0] + 1), int)                                # even-odd at the middle of each cell: on a row, every edge turns over what lies after it
            for p in k.slice(LO[2] + (z + .5) * H).to_polygons():
                a = (p - LO[:2]) / H - .5 - i0[:2]; b_ = np.roll(a, -1, 0); bas, haut = np.minimum(a[:, 1], b_[:, 1]), np.maximum(a[:, 1], b_[:, 1]); r0, r1 = np.ceil(bas).astype(int), np.ceil(haut).astype(int); n_ = r1 - r0
                e = np.repeat(np.arange(len(a)), n_); l = r0[e] + np.arange(len(e)) - np.repeat(np.cumsum(n_) - n_, n_); x = a[e, 0] + (l - a[e, 1]) * (b_[e, 0] - a[e, 0]) / (b_[e, 1] - a[e, 1]); g = (l >= 0) & (l < w[1]); np.add.at(c, (l[g], np.clip(np.ceil(x[g]).astype(int), 0, w[0])), 1)
            m = np.cumsum(c, 1)[:, :-1] % 2 == 1
            O[i0[0]:i1[0], i0[1]:i1[1], z] |= m.T
    return (distance_transform_edt(~O) - distance_transform_edt(O) - np.where(O, -.5, .5)).astype(np.float32) * H
class Murs:
    def __init__(s, K): s.d = champ(K)
    def __call__(s, P): return map_coordinates(s.d, ((P - LO) / H - .5).T, order=1, mode='nearest')
    def pente(s, P, e=1.):
        g = np.stack([s(P + np.eye(3)[i] * e) - s(P - np.eye(3)[i] * e) for i in range(3)], 1); return g / np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]
def rayon(p, k=3):
    """bend radius at each point of an evenly spaced line"""
    R = np.full(len(p), 1e3)
    if len(p) <= 2 * k: return R
    a, b, c = p[k:-k] - p[:-2 * k], p[2 * k:] - p[k:-k], p[2 * k:] - p[:-2 * k]; A = np.linalg.norm(np.cross(a, c), axis=1); R[k:-k] = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) * np.linalg.norm(c, axis=1) / np.maximum(2 * A, 1e-6); return R
def courbure(d): return 3.3 * d                            # wanted; the rule is 2.35 D for one soft wire, 2.75 D for a sheath
def range_(F, murs, tours=1600, bavard=True):
    N = list(F); rng = np.random.default_rng(1); S = [dispo.pas(F[n][2], PAS) for n in N]; r_ = [F[n][1] for n in N]; fixe = []
    for p, r in zip(S, r_):                                                      # an end stays as it is as long as it is in its plug, and 2 mm more
        f = np.zeros(len(p), bool); d = murs(p) < r + .1
        for s in (1, -1):
            m = d[::s][:7]; k = (np.nonzero(m)[0].max() + 1 if m.any() else 0) + 1; f[::s][:k] = True
        fixe.append(f)
    L0 = [np.linalg.norm(np.diff(p, axis=0), axis=1).sum() for p in S]; st = np.cumsum([0] + [len(p) for p in S]); X = np.vstack(S); X += rng.normal(0, .02, X.shape) * ~np.concatenate(fixe)[:, None]
    R = np.repeat(r_, np.diff(st)); ID = np.repeat(np.arange(len(N)), np.diff(st)); IX = np.arange(len(X)); G = np.concatenate(fixe); W = (~G).astype(float); gonfle = np.zeros(len(X), bool); loin = np.concatenate([np.convolve(f, np.ones(11), 'same')[:len(f)] == 0 if len(f) > 24 else np.zeros(len(f), bool) for f in fixe])
    def paires(e):
        i, j = cKDTree(X).query_pairs(2 * max(r_) + e, output_type='ndarray').T; k = ((ID[i] != ID[j]) | (np.abs(IX[i] - IX[j]) > 8)) & ~(G[i] & G[j]); i, j = i[k], j[k]; v = X[i] - X[j]; d = np.linalg.norm(v, axis=1); g = R[i] + R[j] + e - d; k = g > 0; return i[k], j[k], v[k] / np.maximum(d[k], 1e-6)[:, None], g[k]
    for t in range(tours):
        fin = t > .55 * tours; tire = .02 if t < .4 * tours else .002; Y = X.copy()
        for a, b in zip(st, st[1:]):
            p = X[a:b]
            if b - a < 9: continue
            q = np.zeros_like(p); q[2:-2] = -(p[:-4] - 4 * p[1:-3] + 6 * p[2:-2] - 4 * p[3:-1] + p[4:]) / 16; Y[a:b] += W[a:b, None] * q
            if t % 10 == 0: gonfle[a:b] = (np.convolve(rayon(p) < .8 * courbure(2 * R[a]), np.ones(9), 'same')[:b - a] > 0) & loin[a:b] if b - a > 24 and t < .8 * tours else False
            Y[a + 1:b - 1] += W[a + 1:b - 1, None] * np.where(gonfle[a + 1:b - 1], -.05, tire)[:, None] * (.5 * (p[:-2] + p[2:]) - p[1:-1])      # a little tension; a loop too small grows instead
            for k in (2, 3, 4, 6):                                                 # too tight: the middle goes in, both sides go out
                if b - a < 2 * k + 3: continue
                m = .5 * (p[:-2 * k] + p[2 * k:]) - p[k:-k]; h = np.linalg.norm(m, axis=1); e = h - (k * PAS) ** 2 / (2 * courbure(2 * R[a])); o = e > 0; m[~o] = 0; m[o] *= (e[o] / h[o])[:, None] * .28
                Y[a + k:b - k] += W[a + k:b - k, None] * m; Y[a:b - 2 * k] -= .5 * W[a:b - 2 * k, None] * m; Y[a + 2 * k:b] -= .5 * W[a + 2 * k:b, None] * m
        X = Y
        for _ in range(3 if fin else 2):
            i, j, u, g = paires(JEU_F + (.1 if not fin else 0)); w = W[i] + W[j]; c = (.5 * g / w)[:, None] * u; D = np.zeros_like(X); np.add.at(D, i, c * W[i, None]); np.add.at(D, j, -c * W[j, None]); l = np.linalg.norm(D, axis=1); D *= np.minimum(1, 1. / np.maximum(l, 1e-6))[:, None]; X = X + D
            e = R + (JEU_M if fin else 2.7) - murs(X); k = (e > 0) & ~G; X[k] += np.minimum(e[k], .8)[:, None] * murs.pente(X[k])
        for a, b in zip(st, st[1:]):                                            # evenly spaced again, along the line only
            p = X[a:b]; v = p[2:] - p[:-2]; v /= np.maximum(np.linalg.norm(v, axis=1), 1e-6)[:, None]; e = .25 * (np.linalg.norm(p[2:] - p[1:-1], axis=1) - np.linalg.norm(p[1:-1] - p[:-2], axis=1)); X[a + 1:b - 1] += W[a + 1:b - 1, None] * e[:, None] * v
        if bavard and (t % 400 == 0 or t == tours - 1):
            i, j, u, g = paires(0); e = R - murs(X); e[G] = 0; print(t, 'fil-fil', len(g), round(float(g.max(initial=0)), 2), ' fil-pièce', int((e > .1).sum()), round(float(e.max()), 2), ' longueur', round(sum(np.linalg.norm(np.diff(X[a:b], axis=0), axis=1).sum() for a, b in zip(st, st[1:])) / sum(L0), 3), flush=True)
    return {n: (F[n][0], F[n][1], X[a:b]) for n, a, b in zip(N, st, st[1:])}
def bilan(F, murs):
    Q = {n: dispo.pas(F[n][2], 1.) for n in F}; N = list(F); o = []
    for i, a in enumerate(N):
        for b in N[i + 1:]:
            d, k = cKDTree(Q[b]).query(Q[a]); d = d - F[a][1] - F[b][1]; m = d.argmin()
            if d[m] < -.1: o.append((round(float(d[m]), 2), a, b, np.round(Q[a][m]).astype(int).tolist()))
    print('fils qui se touchent', len(o)); [print('  ', x) for x in sorted(o)]; c = []
    for n in N:
        p = dispo.pas(F[n][2], 2.); q = rayon(p); k = q.argmin(); D = 2 * F[n][1]; lim = 2.7 if D >= 5 else 2.35
        if q[k] < lim * D: c.append((round(float(q[k] / D), 2), n, np.round(p[k]).astype(int).tolist()))
    print('plis trop serrés (rayon / diamètre)', len(c)); [print('  ', x) for x in sorted(c)]; e = []
    for n in N:
        p = Q[n]; g = F[n][1] - murs(p); g[:14] = g[-14:] = 0; k = g.argmax()
        if g[k] > .3: e.append((round(float(g[k]), 2), n, np.round(p[k]).astype(int).tolist()))
    print('fils dans une pièce', len(e)); [print('  ', x) for x in sorted(e, reverse=True)]; return o, c, e
# ---------------------------------------------------------------- cable ties
LIENS = [('C11b', -80, -60), ('C11b', -38, -14), ('C11b', 6, 30), ('C11b', 56, 82), ('C11b', 98, 118), ('C11b', 130, 160), ('C3f', 36, 80), ('C3e', 134, 150), ('C4b', 168, 205), ('C11a', -180, -130)]      # the wire each tie is looked for along, between which x
def coupe(F, P, T, loin=24.):
    """where the wires cross the plane through P, normal T: {wire: (u, v, radius)}"""
    U = np.cross([0, 0, 1.], T); U = U / np.linalg.norm(U) if np.linalg.norm(U) > .1 else np.array([0, 1., 0]); V = np.cross(T, U); o = []
    for n, (h, r, p) in F.items():
        p = dispo.pas(p, 1.); d = (p - P) @ T; i = np.nonzero((d[:-1] < 0) != (d[1:] < 0))[0]
        for k in i:
            q = p[k] - P; c = abs((p[k + 1] - p[k]) @ T) / np.linalg.norm(p[k + 1] - p[k])
            if np.linalg.norm(q) < loin: o.append((n, q @ U, q @ V, r / max(c, .3), c, min(k, len(p) - k)))
    return U, V, o
def lien_(F, murs, n, x0, x1):
    """the best place: the most wires in the smallest loop, free of the parts and of the other wires"""
    from shapely.geometry import Point
    p = dispo.pas(F[n][2], 1.); T_ = np.gradient(p, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; best = None
    for k in range(8, len(p) - 8, 2):
        if not x0 <= p[k, 0] <= x1 or (n == 'C3e' and p[k, 1] < 10): continue
        U, V, o = coupe(F, p[k], T_[k])
        for saut in (1., 2., 3.5, 5.):
            G = [q for q in o if q[0] == n and np.hypot(q[1], q[2]) < 1.5][:1]
            while True:
                plus = [q for q in o if q not in G and q[4] > .8 and q[5] > 9 and any(np.hypot(q[1] - g[1], q[2] - g[2]) - q[3] - g[3] < saut for g in G)]
                if not plus: break
                G += plus
            if len(G) < 2: continue
            H_ = unary_union([Point(q[1], q[2]).buffer(q[3]) for q in G]).convex_hull; a, b = H_.buffer(.3), H_.buffer(1.4)
            if max(b.bounds[2] - b.bounds[0], b.bounds[3] - b.bounds[1]) > 34 or any(b.intersects(Point(q[1], q[2]).buffer(q[3] + .8)) for q in o if q not in G): continue
            m3d = lambda uv, e=0.: p[k] + np.outer(uv[:, 0], U) + np.outer(uv[:, 1], V) + e * T_[k]
            e = np.array([b.exterior.interpolate(s, True).coords[0] for s in np.linspace(0, 1, 60, endpoint=False)]); c = min(murs(m3d(e, w)).min() for w in (-1.3, 1.3))
            if c < .6: continue
            for s in np.linspace(0, 1, 48, endpoint=False):                     # the head of the tie, where there is room
                h = np.array(b.exterior.interpolate(s, True).coords[0]); g = np.array(b.exterior.interpolate((s + .005) % 1, True).coords[0]) - h; g /= np.linalg.norm(g); nn = np.array([g[1], -g[0]]); nn = nn if not b.contains(Point(h + .5 * nn)) else -nn
                coins = np.array([h + i * g + j * nn for i in (-2.5, 0, 2.5) for j in (-.3, 1.7, 3.7)]); tete = Polygon([h + i * g + j * nn for i, j in ((-2.5, -.6), (2.5, -.6), (2.5, 3.7), (-2.5, 3.7))]); d = min(murs(m3d(coins, w)).min() for w in (-2.2, 0, 2.2))
                if d < .6 or any(tete.distance(Point(q[1], q[2])) < q[3] + .2 for q in o) or tete.intersection(a).area > .05: continue
                note = len(G) - .004 * H_.area - .3 * abs(saut - 1) + .1 * min(d, 3)
                if best is None or note > best[0]: best = (note, k, p[k], T_[k], U, V, b - a, tete, [q[0] for q in G])
    return best
def colliers(F, murs):
    """the ties, drawn round the wires where they now are"""
    o = []
    for n, x0, x1 in LIENS:
        b = lien_(F, murs, n, x0, x1)
        if b is None: print('pas de place pour un collier', n, x0, x1); continue
        _, k, P, T, U, V, bande, tete, G = b; M = np.c_[U, V, T, P]; print('collier', n, np.round(P).astype(int).tolist(), len(G), G)
        for s, w in ((bande, 2.5), (tete, 4.4)): o.append((m3.Manifold.extrude(cs(s), w).translate([0, 0, -w / 2]).transform(M), n))
    return union([k for k, _ in o])
if __name__ == '__main__':
    import time; t = time.time(); cache = os.environ.get('CHAMP')
    murs = object.__new__(Murs)
    if cache and os.path.exists(cache): murs.d = np.load(cache)
    else:
        murs = Murs(solides())
        if cache: np.save(cache, murs.d)
    print('distances', round(time.time() - t), 's', flush=True); F = dispo.depart(); print('AVANT'); bilan(F, murs); G = range_(F, murs); print('APRÈS', round(time.time() - t), 's'); bilan(G, murs)
    k = colliers(G, murs); tri(k).export(dispo.COLLIERS)
    json.dump({n: dict(h=h, r=round(r, 2), p=np.round(p, 2).tolist()) for n, (h, r, p) in G.items()}, open(dispo.RANGES, 'w'), separators=(',', ':'))
