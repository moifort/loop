"""The solver of prise.py applied to the head camera drawer."""
import numpy as np
from mains import *
from prise import *
from prise import Prise as PriseLibre, autour as autour_libre
from scene import lire, R as RL, O as OL
Z = np.load('zone.npz'); FIXE, TIROIR, CAMERA, VIS = (Z[k] for k in ('fixe', 'tiroir', 'camera', 'vis')); 
def pousse(F, t): k = int(round(t / 1.25)); G_ = np.full_like(F, 60.); G_[k:] = F[:-k] if k else F; return G_
FERME = np.minimum(np.minimum(FIXE, TIROIR), CAMERA); OUVERT = lambda t: np.minimum(FIXE, np.minimum(pousse(TIROIR, t), pousse(CAMERA, t)))
class Loin:                                   # coarse grid of the rest of the robot
    F, LO, N = np.load('loin.npz')['F'], np.array([-140., -260, -360]), np.array([140, 130, 170])
    def __call__(s, p): return lire(s.F, p, s.LO, 4., s.N)
class Champ:                                  # voxel field, moved by t
    def __init__(s, F, t=(0, 0, 0)): s.F = F; s.t = np.array(t, float)
    def __call__(s, p): return lire(s.F, p - s.t)
def _coude(e): X = (e @ RL + OL); return np.stack([np.maximum(90 - X[:, 0], 0), np.maximum(X[:, 2] - 1130, 0), np.maximum(700 - X[:, 2], 0)], -1) * .08
class Prise(PriseLibre):
    """same as prise.Prise, with the elbow in front of the camera and the rest of the robot as an obstacle unless coude=False"""
    def __init__(s, main, contacts, obstacles, objet=(), coude=True, **o): super().__init__(main, contacts, list(obstacles) + ([Loin()] if coude else []), objet, coude=_coude if coude else None, **o)
def autour(P, rng, n=16, essais=24, libre=None): return autour_libre(P, rng, n, essais, libre)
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
