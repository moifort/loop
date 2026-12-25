"""Way out of a part that must tip while it comes out: search in the XZ plane, moves and turns around Y, then exact check.
from plan2d import plan; plan(E, mob, goal=lambda p: ..., centre=(x, z)) -> trajet for verifie.py ([('r', x, z, deg), ('t', [dx, 0, dz]), ...])"""
import heapq; from atelier import *
def plan(E, mob, sortie, pas=4., da=6., tol=.9, nmax=60000, demi=200):
    """sortie: unit vector of the way out; done when the part has moved 130 mm along it. Collision seen on a 2 mm field, tol in mm"""
    k = _solide(E, mob); p, _ = points(k, 2.2, 5000); c = np.array(k.bounding_box()).reshape(2, 3).mean(0); f = E.champ(c, np.full(3, demi), set(_noms(mob))); s0 = f(p); lim = np.minimum(-tol, s0 - .6); q = p - c; d = np.array(sortie, float); d /= np.linalg.norm(d); C = {}
    def libre(s):
        if s not in C: a = np.radians(s[2] * da); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); C[s] = bool((f(q @ R.T + c + [s[0] * pas, 0, s[1] * pas]) < lim).sum() <= 1)
        return C[s]
    h = lambda s: max(0, 130 - (s[0] * d[0] + s[1] * d[2]) * pas) / pas; S = (0, 0, 0); T = [(h(S), 0, S)]; G = {S: 0}; B = {}
    while T and len(G) < nmax:
        _, g, s = heapq.heappop(T)
        if h(s) == 0:
            L = [s]
            while L[-1] in B: L.append(B[L[-1]])
            return [(a * pas, b * pas, t * da) for a, b, t in L[::-1]], c
        if g > G[s]: continue
        for m in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (1, 1, 0), (1, -1, 0), (-1, 1, 0), (-1, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (s[0] + m[0], s[1] + m[1], s[2] + m[2]); w = g + (1.4 if m[0] and m[1] else 1)
            if abs(n[2] * da) <= 180 and w < G.get(n, 1e9) and libre(n): G[n] = w; B[n] = s; heapq.heappush(T, (w + h(n), w, n))
    return None, len(G)
from atelier import _solide, _noms
def exact(E, mob, L, c, fin=3):
    """largest overlap with each part along the poses, cut in `fin` between two of them"""
    S = [E.sol(n) for n in _noms(mob)]; T = {}; hors = set(_noms(mob))
    for A, B in zip(L, L[1:]):
        for t in np.linspace(0, 1, fin, endpoint=False) + 1 / fin:
            x, z, a = np.array(A) * (1 - t) + np.array(B) * t; R = Ro.from_euler('y', a, degrees=True).as_matrix(); M = np.c_[R, c + [x, 0, z] - R @ c]
            for k in S:
                for n, v in heurte(E, k.transform(M), hors, .3).items():
                    if v > T.get(n, (0,))[0]: T[n] = (round(v, 1), [round(float(q), 1) for q in (x, z, a)])
    return T
