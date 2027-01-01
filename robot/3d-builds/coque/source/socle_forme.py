"""Outside of the base, one section over its whole length: the rounded edge of the front runs along the sides and round the back. The sides stop flush with the wheels.
Read by fais_socle.py (the shell) and by dispo.py (what has to fit inside)."""
import numpy as np, manifold3d as m3
X, Y = 325., 121.                                                        # half length, half width: the wheels reach 120.8
RP = 36.                                                                 # corners in plan, at the sides; they open up towards the roof
ZB, H1 = 20., 126.                                                       # bottom, roof
AX, BZ = 46., 50.                                                        # the rounded edge: how far it rolls in, over which height (a quarter of ellipse)
AB, BB = 5., 12.                                                         # the same at the bottom
E = 2.4                                                                  # wall
FENETRE = (104., 145., 63., 91., 12.)                                    # window of the socket and the switch in the left side: x, z, corner
def retrait(z):
    """how far the side rolls in at height z"""
    t = np.clip((z - (H1 - BZ)) / BZ, 0, 1); u = np.clip((ZB + BB - z) / BB, 0, 1); return AX * (1 - np.sqrt(1 - t * t)), AB * (1 - np.sqrt(1 - u * u))
def interieur(e):
    """solid of the inside of the base (no foot), faces set back by e from the outside"""
    P = []; q = np.radians(np.arange(0, 360, 6)); c, s = np.cos(q), np.sin(q); sg = lambda v: np.where(np.abs(v) < 1e-9, 0, np.sign(v))
    def tour(a, z, r): P.append(np.c_[sg(c) * (X - a - r) + r * c, sg(s) * (Y - a - r) + r * s, np.full(len(q), z)])
    for t in np.radians(np.linspace(0, 90, 16)): a = AX - (AX - e) * np.cos(t); tour(a, H1 - BZ + (BZ - e) * np.sin(t), RP - e + .45 * (a - e))
    for z in (ZB, 24., 28., 32.): tour(e + float(retrait(np.array(z))[1]), z, RP - e)
    return m3.Manifold.hull_points(np.vstack(P))
