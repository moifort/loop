"""What moves inside the base to bring its roof from 147.5 down to 126 mm. A proposal: the prototype in robot/archives is not touched, the parts are moved here, when the shell reads them.
Battery, ballast, motors and plate stay where they are. The two brackets of the S, its pins and its lowest piece are redrawn in pied_dedans.py."""
import numpy as np, manifold3d as m3, pied_dedans as pd
bte = lambda x0, x1, y0, y1, z0, z1: m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
sm = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
DP, DPI = -12., (0., 3., -5.)                                            # charging socket and its panel; computer, its two posts and its screws
FX, FZ, FY = -82., 84.4, 8.                                              # fuse holders laid flat: end on the wire side, underside, shift towards the middle
def couche(k):
    """fuse holder turned a quarter round y: its lower end now looks to the back, its flat side lies on the shelf"""
    # x (-123..-96) -> height, z (77..137) -> x
    return k.transform(np.array([[0, 0, 1., FX - 77.], [0, 1, 0, FY], [-1., 0, 0, FZ - 96.]]))
def tube(P, r=1.75, n=12):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, 12, endpoint=False): o.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    o.append(P[-1]); b = m3.Manifold.sphere(r, n); return m3.Manifold.batch_boolean([m3.Manifold.batch_hull([b.translate(p.tolist()), b.translate(q.tolist())]) for p, q in zip(o, o[1:])], m3.OpType.Add)
def platine(k):
    """the wall that held the fuses stops at 84 and carries a shelf over the 5 V converter"""
    k = k - bte(-104, -80, -125, -56, 82, 125)
    e = bte(-96, -30, -115, -51, 82, 84); e = e + bte(-96, -30, -115, -113, 84, 92) + bte(-96, -30, -51, -49, 82, 92)
    for y in (-114, -84): e = e + m3.Manifold.hull_points(np.array([[x, y + d, z] for d in (0, 2) for x, z in ((-90, 82.5), (-90, 60), (-84, 60), (-79, 82.5))], float))
    return k + e
def support(k):
    h = bte(100, 200, 70, 135, 84, 140); p = k ^ h; b = k - h                                   # the panel comes down with its socket, the column under it is that much shorter
    return p.translate([0, 0, DP]) + (b ^ bte(100, 200, 70, 135, 0, 84 + DP + .2))
def berceau(k):
    z = bte(20, 120, -130, -92, 56, 130); return (k - z) + (k ^ z).translate(list(DPI))
def vis(k): return m3.Manifold.batch_boolean([q.translate(list(DPI)) if (lambda b: b[0] > 28 and b[4] < -100 and b[2] > 60)(q.bounding_box()) else q for q in k.decompose()], m3.OpType.Add)
def f_pi(v):
    v = v.copy(); w = sm(-20, 20, v[:, 0]) * sm(70, 90, v[:, 2]); v[:, 1] += 3 * w; v[:, 2] -= 5 * sm(75, 95, v[:, 2]) * sm(-20, 20, v[:, 0]); return v
def f_charge(v):
    v = v.copy(); v[:, 2] += DP * sm(60, 100, v[:, 2]) * (v[:, 0] > 60) * (v[:, 1] > 60); return v
def f_lidar(v):
    v = v.copy(); m = (v[:, 2] > 108) & (v[:, 0] > -232); v[m, 2] = 108 + (v[m, 2] - 108) * .3; return v
def charge(k):
    k = k.refine_to_length(6.).warp_batch(f_charge); y = [-116., -106., -95., -85., -74., -64.]   # the wires of the fuses go on from where they came up, over the end of the wall, to the holders
    return k + m3.Manifold.batch_boolean([tube([(-112 - 4 * (i % 2), a, 75), (-111 - 3 * (i % 2), a + 2, 88), (-101, a + 6, 96), (FX - 4, a + FY, 98)]) for i, a in enumerate(y)], m3.OpType.Add)
MODIF = {'fusible_f1': couche, 'fusibles_fils': couche, 'platine': platine, 'support_avant_gauche': support, 'prise_charge': lambda k: k.translate([0, 0, DP]), 'berceau_batterie': berceau, 'calculateur': lambda k: k.translate(list(DPI)), 'vis_platine': vis,
         'cable_alim_pi': lambda k: k.refine_to_length(5.).warp_batch(f_pi), 'faisceau_charge': charge, 'cable_lidar': lambda k: k.refine_to_length(5.).warp_batch(f_lidar),
         'equerre_gauche': lambda k: pd.equerre(1), 'equerre_droite': lambda k: pd.equerre(-1), 'axes_pied': lambda k: pd.broches(), 's1_4': pd.s1_4}
