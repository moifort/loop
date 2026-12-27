"""3D heat model of Nano parked on its charging pad. Finite volumes on a graded grid, steady or transient.

Axes: mm, front +X, left +Y, floor at Z 0. Boxes follow the charging station (3d-builds/recharge/station) and the prototype base of 26 December 2026.
Open air is at room temperature and exchanges through a film; the thin air layers under the robot only conduct and radiate.
"""
import numpy as np, scipy.sparse as sp, pyamg

# conductivity (horizontal, vertical) W/mK, rho*cp J/m3K, film to open air W/m2K (convection + radiation at small gaps)
MAT = {
    "beton": (1.4, 1.4, 2.0e6, 8.), "parquet": (.15, .15, 1.0e6, 8.), "plastique": (.25, .25, 1.6e6, 8.),
    "bobine": (3., 1., 2.8e6, 8.), "plancher": (170., 170., 2.43e6, 3.5), "lest": (50., 50., 3.7e6, 4.),
    "joint": (.5, .5, 1e6, 4.), "batterie": (1., 1., 1.6e6, 8.), "barre": (50., 10., 3.7e6, 8.),
    "fond": (.09, .09, 5e5, 4.), "sous_carte": (.026, .064, 1.2e3, 5.), "interstice": (.036, .036, 1.2e3, 5.),
    "carte": (8., 8., 1.5e6, 9.), "boitier": (20., 20., 2.0e6, 8.), "petg": (.2, .2, 1.5e6, 8.),
    "piece": (60., 60., 3.6e6, 8.), "lame": (.026, .04, 1.2e3, 5.), "entrefer": (.026, .087, 1.2e3, 5.),
}


def axe(points, zones, gros):
    """grid lines through every point; `zones` = [(a, b, step)], elsewhere `gros`"""
    P = sorted(set(points)); out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        pas = min([p for u, v, p in zones if a < v and b > u] + [gros]); n = max(1, int(np.ceil((b - a) / pas - 1e-9)))
        out += list(a + (b - a) * np.arange(1, n + 1) / n)
    return np.array(out)


DX = 60                                   # the coil centre is the origin: it sits at X -60 on Nano


def boites(piece=None, encastre=False):
    """(name, material, x0, x1, y0, y1, z0, z1), painted in order. Nano's boxes are written in its own axes, then moved by DX.
    encastre: the coil sits in a window of the aluminium plate, on a 0.5 mm aluminium sheet, closed by a 3 mm skin"""
    N = [("lame", "lame", -325, 325, -135, 135, 0, 28)]
    # berceau floor: 3 mm of PETG, 70 % windows under the battery and the bar. Thin air under the receiver board and beside the battery: conduction and radiation only.
    # Beside the battery, aluminium tape on its flank cuts the radiation: emissivity 0.1 instead of 0.9, .036 W/mK in all instead of .064
    R = [("plancher", "plancher", -296, 296, -80, 80, 28, 32), ("plancher", "plancher", -190, 190, -130, 130, 28, 32),
         ("joint", "joint", -188, 188, -123, 119, 32, 33), ("lest", "lest", -188, 188, -123, 119, 33, 49),
         ("platine", "petg", -190, -91, -123, 119, 49, 52), ("fond", "petg", -91, 109, -123, -44, 49, 52), ("fond", "fond", -91, 109, -44, 119, 49, 52),
         ("batterie", "batterie", -87.5, 7.5, -39.5, 111.5, 52, 117), ("barre", "barre", 28, 88, -39, 111, 52, 82),
         ("support", "petg", 28.5, 107.5, -39.5, 111, 82, 84.5), ("sous_carte", "sous_carte", 15, 105, 14, 104, 84.5, 92), ("interstice", "interstice", 7.5, 15, 14, 104, 92, 108),
         ("recepteur", "carte", 15, 105, 14, 104, 92, 108), ("protection", "carte", 33, 101, -37, -9, 92, 95),
         ("calculateur", "boitier", 28, 118, -113, -94, 61, 117.5), ("convertisseur", "boitier", -77, -14, -120, -104, 54, 81),
         ("cartes_servo", "carte", -70, -28, -101, -68, 57, 67.6), ("relais", "boitier", -183.5, -155, -104.5, -48.5, 68, 96)]
    m = lambda L: [(n, k, a + DX, b + DX, *r) for n, k, a, b, *r in L]
    B = [("sol", "beton", -500, 500, -350, 350, -80, -14), ("sol", "parquet", -500, 500, -350, 350, -14, 0), *m(N), ("entrefer", "entrefer", -75, 75, -75, 75, 9, 25 if encastre else 21.5),
         ("plaque", "plastique", -75, 75, -75, 75, 0, 9), ("bobine_sol", "bobine", -60, 60, -60, 60, 1.5, 7),
         *([] if encastre else [("capot", "plastique", -76, 76, -76, 76, 21.5, 28), ("bobine", "bobine", -60, 60, -60, 60, 22.5, 28)]), *m(R)]
    if encastre: B += [("capot", "plastique", -80, 80, -80, 80, 25, 28), ("fenetre", "lame", -67, 67, -67, 67, 28, 32), ("plancher", "plancher", -65, 65, -65, 65, 31.5, 32), ("bobine", "bobine", -60, 60, -60, 60, 26, 31.5)]
    if piece:
        x, r, e = piece; B.append(("piece", "piece", x - r, x + r, -r, r, 9, 9 + e))
    return B


class Nano:
    def __init__(s, watts, ambiante=20., piece=None, housse=False, film=1., fin=1., sol="parquet", encastre=False):
        B = boites(piece, encastre); s.Ta = ambiante; s.watts = watts
        lim = lambda i: [v for b in B for v in b[2 + 2 * i:4 + 2 * i]]
        fx = [(-80, 170, 7.5 * fin)] + ([(piece[0] - 1.5 * piece[1], piece[0] + 1.5 * piece[1], 2.)] if piece else [])
        # X 7: a thin cell on the battery's hot face, or its hottest point is read too deep, 0.6 °C too low in the worst case
        x = axe(lim(0) + [-325 + DX, 325 + DX, 7 + DX], fx, 25 * fin); y = axe(lim(1) + [-135, 135], [(-80, 80, 7.5 * fin)] + ([(-1.5 * piece[1], 1.5 * piece[1], 2.)] if piece else []), 20 * fin)
        z = axe(lim(2) + [200], [(-14, 0, 5 * fin), (0, 33, 3 * fin), (33, 145, 9 * fin)], 30 * fin); s.x, s.y, s.z = x, y, z
        dx, dy, dz = (np.diff(v) * 1e-3 for v in (x, y, z)); X, Y, Z = np.meshgrid(*[(v[1:] + v[:-1]) / 2 for v in (x, y, z)], indexing="ij")
        n = X.shape; s.n = n; nom = np.full(n, -1); kh = np.zeros(n); kv = np.zeros(n); C = np.zeros(n); hf = np.zeros(n); s.noms = []
        for nm, m, x0, x1, y0, y1, z0, z1 in B:
            c = (X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (Z > z0) & (Z < z1); c &= (X > -500) & (X < 500) & (Y > -350) & (Y < 350)
            if nm not in s.noms: s.noms.append(nm)
            m = "tapis" if m == "parquet" and sol == "tapis" else m
            k = (.05, .05, 2e5, 8.) if m == "tapis" else MAT[m]
            nom[c] = s.noms.index(nm); kh[c], kv[c], C[c], hf[c] = k
        s.nom = nom; plein = nom >= 0; V = dx[:, None, None] * dy[None, :, None] * dz[None, None]
        s.id = np.full(n, -1); s.id[plein] = np.arange(plein.sum()); N = int(plein.sum())
        dedans = (abs(X - DX) < 325) & (abs(Y) < 135) & (Z > 28) & (Z < 150) & ~plein if housse else np.zeros(n, bool); air = N; N += housse
        q = np.zeros(N); s.C = np.r_[(C * V)[plein], [2e3] if housse else []]
        for nm, w in watts.items():
            c = (nom == s.noms.index(nm)) if nm in s.noms else None
            if c is not None and w: q[s.id[c]] += w * V[c] / V[c].sum()
        s.q = q; I, J, G = [], [], []; diag = np.zeros(N); s.ext = np.zeros(N)
        A = [dy[None, :, None] * dz[None, None], dx[:, None, None] * dz[None, None], dx[:, None, None] * dy[None, :, None]]; H = [dx[:, None, None], dy[None, :, None], dz[None, None]]
        for ax, k in enumerate((kh, kh, kv)):
            a = tuple(slice(None, -1) if i == ax else slice(None) for i in range(3)); b = tuple(slice(1, None) if i == ax else slice(None) for i in range(3))
            Ar = np.broadcast_to(A[ax], n)[a]; h = np.broadcast_to(H[ax], n)
            pa, pb = plein[a], plein[b]; ka, kb = np.maximum(k[a], 1e-9), np.maximum(k[b], 1e-9)
            g = Ar / (h[a] / 2 / ka + h[b] / 2 / kb); c = pa & pb; I.append(s.id[a][c]); J.append(s.id[b][c]); G.append(g[c])
            for u, v, ku, m in ((a, b, ka, pa & ~pb), (b, a, kb, pb & ~pa)):
                g = Ar / (h[u] / 2 / ku + 1 / np.maximum(hf[u] * film, 1e-9)); i = s.id[u][m]; d = dedans[v][m]
                np.add.at(s.ext, i[~d], g[m][~d])
                if housse: I.append(i[d]); J.append(np.full(d.sum(), air)); G.append(g[m][d])
        if housse:                                                       # linen or thin shell: 0.62 m2, film inside and outside in series
            s.ext[air] = .62 / (1 / 6 + 1 / 9)
        bas = s.id[:, :, 0][plein[:, :, 0]]; s.ext[bas] += (np.broadcast_to(A[2], n)[:, :, 0] * 1.4 / .1)[plein[:, :, 0]]   # slab below, room temperature
        I, J, G = map(np.concatenate, (I, J, G)); K = sp.coo_matrix((np.r_[-G, -G], (np.r_[I, J], np.r_[J, I])), (N, N)).tocsr()
        s.K = K + sp.diags(np.asarray(-K.sum(1)).ravel() + s.ext); s.N = N

    def resout(s, A, b, x0=None):
        if not hasattr(s, "_ml") or s._A is not A: s._ml = pyamg.smoothed_aggregation_solver(A.tocsr()); s._A = A
        return s._ml.solve(b, x0=x0, tol=1e-8, accel="cg", maxiter=200)

    def permanent(s):
        s.T = s.resout(s.K, s.q); s.bilan = float((s.ext * s.T).sum() / max(s.q.sum(), 1e-12) - 1); return s

    def montee(s, heures, pas):
        """implicit Euler from room temperature, temperatures of each part at every step"""
        A = (s.K + sp.diags(s.C / pas)).tocsr(); T = np.zeros(s.N); out = [(0., s.lire(T))]
        for i in range(int(round(heures * 3600 / pas))):
            T = s.resout(A, s.q + s.C / pas * T, T); out.append(((i + 1) * pas / 3600, s.lire(T)))
        s.T = T; return out

    def lire(s, T=None):
        T = s.T if T is None else T; r = {}
        for i, nm in enumerate(s.noms):
            t = T[s.id[s.nom == i]]; r[nm] = (s.Ta + float(t.max()), s.Ta + float(t.mean())) if len(t) else None
        z = (s.z[1:] + s.z[:-1]) / 2; haut = s.id[:, :, np.searchsorted(s.z, 9.) - 1][s.nom[:, :, np.searchsorted(s.z, 9.) - 1] == s.noms.index("plaque")]
        r["dessus_plaque"] = (s.Ta + float(T[haut].max()), s.Ta + float(T[haut].mean())); return r

    def point(s, x, y, z):
        """temperature at one point of Nano, in its own axes"""
        return s.Ta + float(s.T[s.id[tuple(np.searchsorted(g, v) - 1 for g, v in ((s.x, x + DX), (s.y, y), (s.z, z)))]])

    def coupe(s, y=0.):
        j = np.searchsorted(s.y, y) - 1; g = np.full((s.n[0], s.n[2]), np.nan); i = s.id[:, j]; g[i >= 0] = s.T[i[i >= 0]] + s.Ta; return s.x, s.z, g

    def dessus(s, z):
        k = np.searchsorted(s.z, z) - 1; g = np.full(s.n[:2], np.nan); i = s.id[:, :, k]; g[i >= 0] = s.T[i[i >= 0]] + s.Ta; return s.x, s.y, g


if __name__ == "__main__":
    import time
    W = dict(bobine_sol=.06, bobine=.06, plancher=.18, recepteur=2.8, batterie=.3)
    for f in (1.5, 1., .7):
        t = time.time(); m = Nano(W, fin=f).permanent(); r = m.lire(); print(f, m.N, "bilan %.1e" % m.bilan, {k: [round(x, 2) for x in v] for k, v in r.items() if k not in ("sol", "lame", "entrefer", "joint", "fond", "sous_carte", "interstice")}, round(time.time() - t, 1), "s")
