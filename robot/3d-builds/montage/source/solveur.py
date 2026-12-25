"""Puts a hand in a grasp: fingertip pads on given points, everything else clear of the robot, the tool and the hand itself.
Damped least squares on 29 joints, many random starts at once."""
import numpy as np
from mains import *
from scene import lire, R as RL, O as OL
Z = np.load('zone.npz'); FIXE, TIROIR, CAMERA, VIS = (Z[k] for k in ('fixe', 'tiroir', 'camera', 'vis')); 
def pousse(F, t): k = int(round(t / 1.25)); G_ = np.full_like(F, 60.); G_[k:] = F[:-k] if k else F; return G_
FERME = np.minimum(np.minimum(FIXE, TIROIR), CAMERA); OUVERT = lambda t: np.minimum(FIXE, np.minimum(pousse(TIROIR, t), pousse(CAMERA, t)))
class Cyl:                                    # free-standing cylinder, axis +x
    def __init__(s, x0, x1, r, y=0., z=22.5): s.c = np.array([(x0 + x1) / 2, y, z]); s.h = (x1 - x0) / 2; s.r = r
    def __call__(s, p): q = p - s.c; d = np.stack([np.hypot(q[..., 1], q[..., 2]) - s.r, abs(q[..., 0]) - s.h], -1); return np.minimum(d.max(-1), 0) + np.linalg.norm(np.maximum(d, 0), axis=-1)
class Bloc:                                   # box
    def __init__(s, *b): b = np.array(b, float).reshape(3, 2); s.c = b.mean(1); s.h = (b[:, 1] - b[:, 0]) / 2
    def __call__(s, p): d = abs(p - s.c) - s.h; return np.minimum(d.max(-1), 0) + np.linalg.norm(np.maximum(d, 0), axis=-1)
class Loin:                                   # coarse grid of the rest of the robot
    F, LO, N = np.load('loin.npz')['F'], np.array([-140., -260, -360]), np.array([140, 130, 170])
    def __call__(s, p): return lire(s.F, p, s.LO, 4., s.N)
class Champ:                                  # voxel field, moved by t
    def __init__(s, F, t=(0, 0, 0)): s.F = F; s.t = np.array(t, float)
    def __call__(s, p): return lire(s.F, p - s.t)
POIDS = np.r_[np.zeros(6), .8, .8, .5, .5, .5, .4, .4, np.tile([1.2, .25, .25, .25], 4)]
class Prise:
    """contacts: [(finger, point, outward normal of the surface touched)], obstacles: distance functions, objet: the ones the pads may press"""
    def __init__(s, main, contacts, obstacles, objet=(), jeu=2., ecrase=1.5, coude=True, repos=None, axe=None, dur=(), paume=None, coude0=None):
        contacts, obstacles = list(contacts), list(obstacles) + ([Loin()] if coude else []); s.axe, s.dur, s.paume, s.coude0 = axe, dur, paume, coude0; s.M, s.C, s.Ob, s.Obj, s.jeu, s.ec, s.coude = main, contacts, obstacles, objet, jeu, ecrase, coude; s.rep = REPOS if repos is None else repos
        _, s.r, s.lab, _, _ = main.spheres(REPOS); s.touch = np.isin(s.lab, [d + '2' for d, _, _ in contacts]); L = s.lab; s.pres = np.isin(L, [d + k for d, _, _ in contacts for k in '12']) if paume is None else np.array([l != 'avant-bras' for l in L])
        dig = np.array([l[:-1] if l[-1] in '012' else 'p' for l in L]); I, J = np.triu_indices(len(L), 1)
        dist = np.array([l[-1] in '12' for l in L]); k = (dig[I] != dig[J]) & dist[I] & (dist[J] | (dig[J] == 'p')) | (dig[I] != dig[J]) & dist[J] & (dig[I] == 'p'); k &= (np.arange(len(I)) % 2 == 0); s.I, s.J = I[k], J[k]
        s.un = np.arange(len(L)) % 2 == 0
        k = (dig[s.I] != 'p') | (dig[s.J] != 'p'); s.I, s.J = s.I[k], s.J[k]
    def jeux(s, q):
        c, r, L, Pad, Dir = s.M.spheres(q); a = np.stack([f(c) - r for f in s.Ob], -1).min(-1) if s.Ob else np.full(c.shape[:2], 99.); b = np.stack([f(c) - r for f in s.Obj], -1).min(-1) if s.Obj else np.full(c.shape[:2], 99.); return a, b, c, r, Pad, Dir
    def res(s, q):
        a, b, c, r, Pad, Dir = s.jeux(q); E = []
        for d, p, n in s.C: E += [(Pad[d] - (p + n * (s.M.rayon(d) - .8))) * 1.5, (Dir[d] + n) * 5]
        E += [np.maximum(np.where(s.touch, 0, s.jeu) - a, 0) * 1.5, np.maximum(np.where(s.touch, -s.ec, np.where(s.pres, -.5, s.jeu * .5)) - b, 0) * 1.5]
        E.append(np.maximum(s.r[s.I] + s.r[s.J] - 2.5 - np.linalg.norm(c[:, s.I] - c[:, s.J], axis=-1), 0) * .7)
        E.append((q - s.rep) * POIDS); f = q[:, 13:].reshape(-1, 4, 4); E.append(np.maximum(f[..., 2] - 1.4 * np.maximum(f[..., 1], 0) - .7, 0) * 4); E.append((f[..., 3] - .6 * f[..., 2]) * 5)
        if s.paume is not None: W = rot(q[:, 3:6]); E += [(q[:, :3] + W @ (np.array([64 * s.M.k, 2 * s.M.b, -15 * s.M.b]) * s.M.m) - s.paume[0]) * s.paume[1], (np.maximum(np.cos(r_(62)) - W[:, 0, 2] * 1., 0) * 25)[:, None]]
        if s.coude0 is not None: E.append(((c[:, -1] + c[:, -17]) / 2 - s.coude0) * .06)
        if s.axe is not None: E.append((rot(q[:, 3:6])[:, :, 0] - s.axe[0]) * s.axe[1])
        if len(s.dur): E.append(np.maximum(s.dur[1] + r[None, ::2, None] + 1 - np.linalg.norm(c[:, ::2, None] - s.dur[0][None, None], axis=-1), 0).max(-1))
        if s.coude: e = (c[:, -1] + c[:, -17]) / 2; X = (e @ RL + OL); E.append(np.stack([np.maximum(90 - X[:, 0], 0), np.maximum(X[:, 2] - 1130, 0), np.maximum(700 - X[:, 2], 0)], -1) * .08)
        return np.concatenate([e.reshape(len(q), -1) for e in E], 1)
    def resoudre(s, Q, n=60, eps=1e-3):
        Q = np.clip(np.atleast_2d(Q).copy(), BAS, HAU); B, D = Q.shape; lam = np.full(B, 1.); r = s.res(Q); f = (r * r).sum(1); st = np.r_[np.full(3, .05), np.full(D - 3, eps)]
        sc = np.r_[np.full(3, 10.), np.full(D - 3, .3)]
        for it in range(n):
            P = (Q[:, None] + np.eye(D) * st).reshape(-1, D); J = ((s.res(P).reshape(B, D, -1) - r[:, None]) / st[:, None]) * sc[:, None]
            A = J @ J.transpose(0, 2, 1); g = np.einsum('bdm,bm->bd', J, r); dg = np.einsum('bdd->bd', A)
            dq = -np.linalg.solve(A + (lam[:, None] * (dg + 1.))[:, :, None] * np.eye(D), g[..., None])[..., 0] * sc; N_ = np.clip(Q + dq, BAS, HAU); r2 = s.res(N_); f2 = (r2 * r2).sum(1); ok = f2 < f
            Q[ok], r[ok] = N_[ok], r2[ok]; gain = (f - f2)[ok].max() if ok.any() else 0; f = np.where(ok, f2, f); lam = np.where(ok, lam * .4, lam * 4).clip(1e-6, 1e6)
            if it > 15 and (gain < 1e-3 * f.min() or lam.min() > 1e5): break
        o = np.argsort(f); return Q[o], f[o]
    def bilan(s, q):
        """pad error, tilt, clearance outside the pads, penetration of the pads"""
        a, b, c, r, Pad, Dir = s.jeux(q[None]); e = {d: float(np.linalg.norm(Pad[d][0] - p - n * (s.M.rayon(d) - .8))) for d, p, n in s.C}; t = {d: float(np.degrees(np.arccos(np.clip(-Dir[d][0] @ n, -1, 1)))) for d, p, n in s.C}
        k = ~s.touch; bb = np.where(s.pres & (b[0] > -1.5), 99, b[0]); dd = np.linalg.norm(c[0, s.I] - c[0, s.J], axis=1) - s.r[s.I] - s.r[s.J]; i = np.argmin(np.where(k, np.minimum(a[0], bb), 99))
        return dict(ecart=max(e.values(), default=0), angle=max(t.values(), default=0), jeu=float(np.minimum(a[0], bb)[i]), ou=str(s.lab[i]), enfonce=float(-min(a[0][s.touch].min(), b[0][s.touch].min())) if s.touch.any() else 0., mains=float(dd.min()), cogne=float(-a[0][s.touch].min()) if s.touch.any() else 0.)
def bon(b): return b['ecart'] < 4 and b['angle'] < 60 and b['jeu'] > 0 and b['enfonce'] < 3.5 and b['mains'] > -5 and b['cogne'] < 1.5
def departs(rng, n, cible, vers=(-1, 0, 0), d=130, ouvert=.5):
    """random hands about d mm from the target, fingers roughly along 'vers'"""
    Q = np.tile(REPOS, (n, 1)); v = np.array(vers, float) + rng.normal(0, ouvert, (n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; u = rng.normal(size=(n, 3)); u -= v * (u * v).sum(1)[:, None]; u /= np.linalg.norm(u, axis=1)[:, None]
    from scipy.spatial.transform import Rotation as Ro
    Q[:, 3:6] = Ro.from_matrix(np.stack([v, u, np.cross(v, u)], 2)).as_rotvec(); Q[:, :3] = np.array(cible) - v * d - np.cross(v, u) * -35; return Q
def autour(P, rng, n=16, essais=24, libre=None):
    """starts: the grasp solved in free air, then turned round the thumb-finger axis"""
    from scipy.spatial.transform import Rotation as Ro
    c = np.mean([p for _, p, _ in P.C], 0); L = Prise(P.M, P.C, [], P.Obj, ecrase=P.ec, coude=False); q = libre if libre is not None else L.resoudre(departs(rng, essais, c, rng.normal(size=3), 120, 2.), 40)[0][0]; P.libre = q
    a = np.mean([p for d, p, _ in P.C if d != 'pouce'], 0) - P.C[0][1]; a = a / np.linalg.norm(a); o = np.tile(q, (n, 1)); T = Ro.from_rotvec(a[None] * (np.arange(n) * 2 * np.pi / n)[:, None])
    o[:, :3] = c + T.apply(q[:3] - c); o[:, 3:6] = (T * Ro.from_rotvec(q[3:6])).as_rotvec(); return o
if __name__ == '__main__':
    import time
    for t in TAILLES:
        M = Main(t); J, _, _, pal, _ = M.fk(np.zeros((1, 29))); print(t, 'straight length %.0f' % (J['majeur'][0, 3, 0] + RAY['majeur'][3] * M.b), 'breadth %.0f' % (J['index'][0, 0, 1] - J['auriculaire'][0, 0, 1] + (13.2 + 11.8) * M.b), 'measured', TAILLES[t])
    # sleeve length really guiding the drawer, above and below, and what surrounds the USB plug
    x = np.arange(-20, 12, .5)
    for y, z in ((0, -16.8), (30, -16.8), (30, 16.8), (49.2, 0), (-49.2, 0)): d = lire(FIXE, np.c_[x, np.full_like(x, y), np.full_like(x, z)]); k = x[d < .4]; print('sleeve next to y %g z %g: x from %s to %s' % (y, z, k.min() if len(k) else '-', k.max() if len(k) else '-'))
    # hand on a free screwdriver handle, no robot: does the solver work at all?
    M = Main(); T = time.time(); h = Cyl(85, 180, 12.5); th = 0.; C = [(d, np.array([112., 12.5 * np.cos(a), 22.5 + 12.5 * np.sin(a)]), np.array([0, np.cos(a), np.sin(a)])) for d, a in (('pouce', th), ('index', th + r_(150)), ('majeur', th + r_(210)))]
    P = Prise(M, C, [Champ(FIXE), Champ(TIROIR), Cyl(5, 85, 2.)], [h]); Q, f = P.resoudre(departs(np.random.default_rng(1), 24, (112, 0, 22.5))); print([round(v) for v in f[:6]], P.bilan(Q[0]), round(time.time() - T, 1), 's')
