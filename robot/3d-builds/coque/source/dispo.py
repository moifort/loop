"""What moves inside the base. First to bring its roof from 147.5 down to 126 mm, then to make it as narrow as the wheels: 242 mm instead of 270, with one rounded section all along.
A proposal: the prototype in robot/archives is not touched, the parts are moved here, when the shell reads them. Motors, wheels, LiDAR, red button, steel bar and receiver stay where they are.
The two brackets of the S, its pins and its lowest piece are redrawn in pied_dedans.py. The wires of the base are centre lines: fils() moves them, and the solids are drawn from them."""
import os, json, numpy as np, manifold3d as m3, pied_dedans as pd
import socle_forme as sf
N = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'archives', 'prototype-20261225')
bte = lambda x0, x1, y0, y1, z0, z1: m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
cylz = lambda x, y, r, z0, z1: m3.Manifold.cylinder(z1 - z0, r, r, 48).translate([x, y, z0])
som = lambda l: m3.Manifold.batch_boolean(list(l), m3.OpType.Add)
sm = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
DEDANS = sf.interieur(sf.E + .5)                                         # everything stays 0.5 mm away from the wall
YT = 117.6                                                               # half width of the aluminium plate, 130 before
DPI = (12.5, 12.5, -8.5)                                                    # computer, its two posts and its screws
BORD = 52.6                                                              # lower edge of its board
DBAT, DFUS, DCONV, DCART, DREL = -20., -9., 4., 3.6, -3.                 # across the robot: battery; fuse box; 5 V converter and the two terminals beside it; servo board; relay of the wheels
DB12, DB12B, DB12Y = -8., 4.5, 1.2                                       # the two 12 V terminals: they part along the robot for the plugs of the computer, and both come in a little
FX, FZ, FY = -82., 86.4, -2.5                                            # fuse holders laid flat: end on the wire side, underside, shift towards the middle
F2 = (100., 50.5)                                                         # the outer one goes forward, past the battery: the relay of the wheels still lifts out
VIS = {(148., 111.): (173., 108.), (-.7, -115.): (-.7, -109.)}           # two M6 come away from the edge of the plate
RAILS = (-148., 30., 130.)                                               # where the shell slides on the edge of the plate
XT, INT, ZPR, YP = 134.5, 117.5, 77., 113.7                              # charging socket, switch: their place along the side, their height, front of their panel
DXT, DINT = (XT - 162.3, -10.8, ZPR - 112.7), (INT - 175.9, -10.8, ZPR - 118.)
def brut(n):
    """a part as the prototype has it"""
    import formes; return formes._M(n, formes.Q0)
def zone(k, b, d, garde=None):
    """what lies in box b moves by d"""
    b = bte(*b); q = k ^ b; r = k - b; return r + (q.translate(list(d)) if garde is None else q.translate(list(d)) ^ garde)
def couche(k):
    """fuse holder turned a quarter round y: its lower end now looks to the back, its flat side lies on the shelf"""
    # x (-123..-96) -> height, z (77..137) -> x
    return k.transform(np.array([[0, 0, 1., FX - 77.], [0, 1, 0, FY], [-1., 0, 0, FZ - 96.]]))
def fusibles(k):
    return som(q.translate([*F2, 0]) if q.bounding_box()[1] < -104 else q for q in couche(k).decompose())
def tube(P, r=1.75, n=12):
    P = np.asarray(P, float); b = m3.Manifold.sphere(r, n); return som(m3.Manifold.batch_hull([b.translate(p.tolist()), b.translate(q.tolist())]) for p, q in zip(P, P[1:]))
def courbe(P, n=12):
    """Catmull-Rom through the points"""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return np.array(o + [P[-1]])
def chassis(k):
    k = k + som(cylz(*a, 6.6, 28, 32) for a in VIS); k = k ^ bte(-400, 400, -YT, YT, 0, 99)
    return k - som([cylz(*b, 3.3, 20, 40) for b in VIS.values()] + [m3.Manifold.cylinder(3.3, 6.3, 3., 48).translate([*b, 27.99]) for b in VIS.values()])
def lest(k):
    k = (k + som(cylz(*a, 4, 32, 49) for a in VIS)) ^ bte(-400, 400, -YT + .4, YT - .4, 0, 99)
    k = k - som(bte(c - 22, c + 22, *sorted((s * 112.3, s * 130)), 31, 43) for c in RAILS for s in (1, -1))      # the rails of the shell go in under the top sheet
    return k - som(cylz(*b, 3.3, 20, 60) for b in VIS.values()) + tole()
def tole():
    """what the narrower sheets lose comes back under the plate: 4 mm of steel, 0.7 kg, held by the four screws of the brackets, 4 mm longer"""
    return bte(45, 187, -80, 80, 24, 28) - som(cylz(x, y, 3.3, 20, 30) + m3.Manifold.cylinder(3.3, 6.3, 3., 48).translate([x, y, 23.99]) for x in (128, 176) for y in (72, -72))
def visserie(k):
    def d(q):
        b = q.bounding_box(); c = ((b[0] + b[3]) / 2, (b[1] + b[4]) / 2)
        for a, n in VIS.items():
            if abs(c[0] - a[0]) < 3 and abs(c[1] - a[1]) < 3: return [n[0] - a[0], n[1] - a[1], 0]
        return [0, 0, 0]
    return som(q.translate(d(q)) for q in k.decompose()) + som(cylz(x, y, 2.9, 24, 29) + m3.Manifold.cylinder(3., 6., 2.9, 48).translate([x, y, 24]) for x in (128, 176) for y in (72, -72))
def platine(k):
    """the fuse box and what carries it move to the middle; the wall that held the fuses stops at 82 and carries a shelf over the 5 V converter and the relay; the wires of the corridor go through it"""
    k = k - bte(-104, -80, -125, -56, 84, 125); tours = som(cylz(-152, y, 5.6, 53, 70) for y in (14, -18))
    k = (k - tours) - bte(-180.5, -125, 26, 31, 53, 70); k = zone(k, (-195, -108, -6, 125, 53, 105), (0, DFUS, 0)) - tours.scale([1, 1, 1]) + (platine.k0 ^ tours)
    k = zone(k, (-154, -130, -124, -86, 53, 70), (0, DCONV, 0)) - bte(-112, -91, -80, -57, 64.5, 82)
    e = bte(-96, -14, -111, -62.4, 84, 86) + bte(-96, -14, -111, -109.4, 86, 92) + bte(-15, 82, -69, -62.4, 84, 86) + bte(17, 82, -73.6, -53.2, 84, 86) + bte(17, 40, -53.6, -52, 84, 92) + bte(25.9, 28., -74, -70, 52, 86)      # the 5 V converter slides out under it, to the right
    for y in (-108, -98): e = e + m3.Manifold.hull_points(np.array([[x, y + d, z] for d in (0, 2) for x, z in ((-95, 84.5), (-95, 62), (-91, 62), (-79, 84.5))], float))
    e = e - bte(54, 61.5, -58, -50, 80, 90)                                 # the wire of the receiver
    c = brut('cassette_arriere') ^ bte(-250, -100, -130, 130, 50, 70)                                                 # free of the rear drawer, of the brake resistor and of its wires
    k = (k + e) ^ DEDANS; k = k - som(c.translate([x, y, z]) for x in (-.4, .4) for y in (-.4, .4) for z in (0, .4)) - bte(-178.3, -129, -9, 5.2, 52, 62.6) - bte(-186, -176, -12.5, 1, 52, 61.5) - bte(-106, -88, -97, -86.5, 55, 68.5)      # the last one: the cable of the rear wheels
    return max(k.decompose(), key=lambda q: q.volume())
def _platine(k): platine.k0 = k; return platine(k)
def berceau(k):
    k = zone(k, (24, 104, -130, -104, 52, 130), DPI, bte(0, 200, -200, 200, 49, 200))                                  # posts of the computer
    k = k - bte(-76, 36, -69.5, -64.8, 52, 90)                                                                      # the wall of the corridor: the wires now go over the servo board
    k = zone(k, (35.5, 53.5, -93, -69.2, 52, 64), (DB12, DB12Y, 0)); k = zone(k, (71, 91, -93, -69.2, 52, 64), (DB12B, DB12Y, 0)); k = zone(k, (-6, 27, -99, -70, 52, 70), (0, DREL, 0))
    k = zone(k, (-78, -12, -124, -119, 52, 90), (0, DCONV, 0)); k = k - bte(-79, -12, -105, -97.6, 52, 70) - bte(-79, -12, -125, -115, 56, 90) + bte(-72, -25, -99.6, -97.6, 52, 57) + bte(-32, -5, -101, -94.5, 49, 52)      # the 5 V converter slides out to the right, over a 2 mm lip
    for x in (-70.5, -31.5):                                                # the servo board on four posts, under four clips
        k = k + bte(x, x + 4, -97.4, -94.6, 49, 57) + bte(x, x + 4, -68.4, -64.2, 49, 57) + bte(x, x + 4, -64.2, -62.7, 49, 60.6) + bte(x, x + 4, -65.3, -62.7, 59, 60.6) + bte(x, x + 4, -99.4, -97.6, 52, 60.6) + bte(x, x + 4, -99.4, -96.5, 59, 60.6)
    k = zone(k, (-91.2, 8., 111.5, 119, 52, 90), (0, DBAT, 0)); k = zone(k, (-91.2, 8., -45.5, -39.6, 52, 90), (0, DBAT, 0)) - bte(-95, 12, -75, -62.2, 52, 90)
    for x in (33.5, 91.5):                                                  # the lower edge of the computer stands in two grooves: its lower screws would be behind the terminals
        x += DPI[0]; k = k + bte(x - 3, x + 3, -104, -96.1, 49, BORD - .2) + bte(x - 3, x + 3, -97.4, -96.1, 49, BORD + 1.8)
    k = k + bte(-91, -88, -60, -38, 49, 64) + bte(8, 10.3, -62, -40, 49, 72)
    k = k + bte(-8, 7, -116, -103, 49, 52) - cylz(-.7, -109, 3.3, 40, 70) - bte(99.5, 120, 110.5, 119, 52, 90)
    return (k ^ DEDANS) - bte(28.5, 99, -95, -88.7, 52, 64) - bte(91.5, 98, -89.5, -70, 52, 54) - bte(42, 74, 115.6, 120, 52, 90) - bte(61.5, 67.5, -70, -65, 56, 64)      # the last one: the wire of the receiver
def sangles(k):
    o = []
    for q in k.decompose():
        if q.bounding_box()[0] < 0: q = q.translate([0, DBAT, 0]) - bte(-99, 0, -99, -62.2, 0, 200)
        else: q = zone(q, (0, 99, 105, 130, 0, 81.8), (0, -1., 0))
        o.append(q ^ DEDANS)
    return som(o) + mousses()
MOUSSE = 6.                                                              # thickness of the foam, 0.6 mm below the roof
def mousses():
    """two strips of adhesive foam on top of the battery, one each side of its strap: the roof, pressed by a hand, rests on them before it reaches the buckle"""
    return som(bte(x0, x1, -45, 75, 117, 117 + MOUSSE) for x0, x1 in ((-86, -61), (-20.5, 4.5)))
def vis(k):
    def d(q):
        b = q.bounding_box()
        if b[0] > 28 and b[4] < -100: return list(DPI)
        if b[0] < -5 and b[0] > -10 or -5 < b[0] < 28: return [0, DREL, 0]
        return [0, DFUS, 0] if b[5] > 70 else [0, 0, 0]
    return som(q.translate(d(q)) for q in k.decompose() if not (q.bounding_box()[0] > 28 and q.bounding_box()[5] < 80))      # the two lower screws of the computer are behind its terminals: two grooves take their place
def support(k):
    """the two terminals keep their place; the panel of the socket and the switch is upright, in the flat part of the side"""
    k = k ^ bte(110, 172.5, 70, 104.4, 0, 63); x0, x1, z0, z1, _ = sf.FENETRE
    base = bte(112.4, 183, 84.9, 117.4, 49, 52) - bte(112, 172, 84, 104.4, 0, 52); y = YP; p = bte(x0 - 2, x1 + 2, y - 3, y, 53, z1 + 3) + bte(110.5, x1 + 2, y - 3, y, 49, 54)
    for x in (112.4, 127., 143.): p = p + m3.Manifold.hull_points(np.array([[x + d, a, z] for d in (0, 2) for a, z in ((y - 2, 49), (y - 9.5, 49), (y - 9.5, 52), (y - 2, 66))], float))
    p = p + bte(XT - 5.8, XT + 5.8, 98.5, y - 2, ZPR - 10, ZPR + 10)
    return (k + base + p) - bte(100, 107.9, 109, 111.4, 81, 98) - bte(XT - 4.2, XT + 4.2, 90, 130, ZPR - 8.3, ZPR + 8.3) - bte(INT - 6.45, INT + 6.45, 90, 130, ZPR - 9.9, ZPR + 9.9) - bte(INT - 7.7, INT + 7.7, 90, y - 3, ZPR - 11, ZPR + 11) - cylz(173, 108, 3.3, 40, 60)
def prise(k): return som(q.translate(list(DXT if q.bounding_box()[3] < 168 else DINT)) for q in k.decompose())
def cassette(k):
    """the two corner sensors come in with the sides"""
    for a in (1, -1):
        for s in (1, -1): k = zone(k, (*sorted((a * 296.5, a * 330)), *sorted((s * 94.6, s * 130)), 20, 100), (a * 2.5, -s * 9, 0))
    return k ^ sf.interieur(sf.E + 1.3)
def colliers(k):
    """the ties, drawn by range_fils.py round the wires"""
    import trimesh; t = trimesh.load(COLLIERS); t.merge_vertices(); k = m3.Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))); assert not k.is_empty(); return k
def bornes(k): return som(q.translate([0, DCONV, 0]) if q.bounding_box()[1] < -80 else q for q in k.decompose())
def borne_12v(k): return som(q.translate([DB12 if q.bounding_box()[0] < 60 else DB12B, DB12Y, 0]) for q in k.decompose())
# ---------------------------------------------------------------- wires
FILS = ('faisceau_batterie', 'faisceau_charge', 'faisceau_arret', 'faisceau_commande', 'faisceau_roues', 'faisceau_s', 'faisceau_usb', 'cable_usb_roues', 'cable_lidar', 'cable_alim_pi', 'cable_roues_avant', 'cable_roues_arriere')
# the corridor between the battery and the computer side is gone: its wires go in four columns over the servo board. Place of each one: y, z, and where it is in its place along x
A_, B_, C_, D_ = -64.2, -67.4, -70.6, -75.2
COULOIR = dict(C11a=(A_, 69.8), C13a=(A_, 73.), C11b=(A_, 76.2), C13b=(A_, 79.4), C3e=(B_, 69.8), C3f=(B_, 73.), C3i=(B_, 76.2), C4b=(B_, 79.4), C6a=(C_, 69.2), C9=(C_ - .4, 72.9), C17=(C_ - .4, 77.7), C8a=(D_, 70.5), C8b=(D_, 74.))
def f_lidar(v):
    v = v.copy(); m = (v[:, 2] > 108) & (v[:, 0] > -232); v[m, 2] = 108 + (v[m, 2] - 108) * .3; return v
def bout(p):
    """how far the part moves on which a wire ends"""
    x, y, z = p
    if -153 < x < -129 and y < -86 and z < 63: return (0, DCONV, 0)
    if abs(x - 50) < 13 and abs(y + 94) < 1: return DPI                   # pins of the computer
    if x > 120 and y < -91: return DPI                                   # its sockets
    if 38 < x < 93 and -90 < y < -70 and z < 61: return (DB12 if x < 58 else DB12B, DB12Y, 0)
    if -76 < x < -15 and -100 < y < -68 and z < 70: return (0, DCART, 0)
    if -7 < x < -1 and -92 < y < -76: return (0, DREL, 0)
    if x < -13 and x > -80 and y < -110: return (0, DCONV, 0)
    if abs(x + 92) < 2 and abs(z - 86) < 3: return (0, DBAT, 0)
    return (0, 0, 0)
def pas(p, d=3.):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, s[-1], max(3, int(s[-1] / d) + 1)); return np.c_[tuple(np.interp(q, s, p[:, i]) for i in range(3))]
def lisse(p, n=6):
    p = np.asarray(p, float).copy()
    for _ in range(n): p[1:-1] = .5 * p[1:-1] + .25 * (p[:-2] + p[2:])
    return p
def suit(n, p):
    """a wire after the moves: its two ends follow the parts they go to, its middle takes its place in the corridor"""
    if n == 'C7': return courbe([(-14, -108, 72), (-5, -106, 78), (5, -101, 90), (15, -94, 101), (28, -89.5, 109), (42, -90, 111.5), (48.5, -95, 110)])
    p = pas(f_lidar(p) if n == 'C23' else p, 1.5); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L = s[-1]; c = min(.55 * L, 50.); d0, d1 = np.array(bout(p[0])), np.array(bout(p[-1])); a, b = 1 - sm(0, c, s), 1 - sm(0, c, L - s)
    q = p + a[:, None] * d0 + b[:, None] * d1; q[:, 1] += DFUS * sm(-215, -198, p[:, 0]) * (1 - sm(-110, -94, p[:, 0])) * sm(-45, -22, p[:, 1]) * sm(62, 74, p[:, 2])      # round the fuse box
    if n in COULOIR:
        y, z = COULOIR[n]; w = sm(-120, -93, p[:, 0]) * (1 - sm(8, 29, p[:, 0])) * sm(20, 44, -p[:, 1]) * np.minimum(1, 1 - np.maximum(a * (d0.any() and abs(p[0, 0]) < 90), b * (d1.any() and abs(p[-1, 0]) < 90)) ** 2)
        q[:, 1] += w * (y - q[:, 1]); q[:, 2] += w * (z - q[:, 2])
    if n not in COULOIR: return q
    f = np.clip(np.linalg.norm(q - p, axis=1) / 1.5, 0, 1)[:, None]; return q + f * (lisse(q, 24) - q)      # rounded where it moved, untouched elsewhere
def raccord(*m):
    """pieces of a path end to end, rounded at the joints only"""
    p = pas(np.vstack(m), 1.5); d = np.min([np.linalg.norm(p - q[-1], axis=1) for q in m[:-1]], axis=0); f = np.clip((28 - d) / 14, 0, 1)[:, None]; return p + f * (lisse(p, 40) - p)
MONTE = dict(C3b=(-116., 0), C3a=(-106., 1), C3d=(-95., 0), C3c=(-85., 1), C1a=(-74., 0), C1b=(-64., 1))      # these six come down from the fuse holders laid on their shelf
_F = {}
RANGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fils_socle.json')
COLLIERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'colliers_socle.stl')
def fils():
    """{wire: (harness, radius, centre line)} of the base, as range_fils.py has laid them"""
    return {n: (f['h'], f['r'], np.array(f['p'])) for n, f in json.load(open(RANGES)).items()}
def depart():
    """the same before range_fils.py: each wire follows its two ends, but they cross"""
    if _F: return _F
    A, D = np.load(f'{N}/agents/08-mecanique/socle-v2/out/fils.npz'), json.load(open(f'{N}/integration/cache/faisceaux/fils.json'))
    for n in A.files:
        p = np.asarray(A[n], float)
        if n in MONTE:
            a, i = MONTE[n]; q = suit(n, p); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; bas = q[s > 9]; y = a + FY
            if n in ('C3a', 'C3b'): haut = [(FX + F2[0], a + FY + F2[1], 100), (FX + F2[0] - 4, a + FY + F2[1] - .5, 100), (12 - i, a + FY + F2[1] - 5, 100), (6 - 2 * i, -76 + 4 * i, 99), (-8 - 4.4 * i, -90 + 2 * i, 95), (-17 - 4.4 * i, -101, 91 + 2 * i), (-34, -106.2, 89 + 4.2 * i), (-80, -106.2, 89 + 4.2 * i), (-101, -106.5 + 2 * i, 90 + 2 * i), (-108, -108 + 4 * i, 82)]
            else: haut = [(FX, y, 100), (FX - 4, y, 100), (-101, y - 1, 98), (-111 - 3 * i, a + 1, 88)]
            p = lisse(pas(np.vstack([courbe(haut), bas])), 10)
        elif n == 'C3g': p = courbe([(129, 97, 57), (120, 95, 58), (114, 90, 64), (118, 87, 74), (127, 90, 81), (XT, 98, 81.5)])      # the charging socket, just above its terminals
        elif n == 'C3h': p = courbe([(162, 89, 57), (162, 80, 58), (157, 75.5, 65), (147, 79, 71), (138, 90, 72.5), (XT, 98, 72.5)])
        elif n == 'C3j': q = suit(n, p); p = raccord(*([courbe([(INT, 84, 83.5), (INT + 2, 76, 84), (128, 69, 84), (143, 62, 83.5), (149, 50, 83)]), q[(q[:, 1] < 36) & (np.cumsum(q[:, 1] < 36) > 0)]]))
        elif n == 'C3e': q = suit(n, p); p = raccord(*([q[:len(q) - np.argmax(q[::-1, 1] < 15)], courbe([(144, 30, 78), (146, 50, 76), (142, 62, 75.5), (127, 72, 76), (INT, 84, 76.5)])]))
        elif n == 'C2e': p = courbe([(-129, -2, 56), (-125, -8, 57), (-119, -15, 62), (-112, -18, 72), (-110.5, -17, 86), (-111, -11, 96), (-114, -2, 98)])
        elif n == 'C17': q = suit(n, p); p = raccord(*([courbe([(138.5, -81.5, 61.5), (142, -80, 66), (132, -73, 71), (114, -67, 71.5)]), q[np.argmax(q[:, 0] < 96):]]))
        elif n == 'C18': p = suit(n, p); p = p[:np.argmax(p[:, 2] > 146.5)]      # further up it is in cables_socle
        elif n == 'C5c': p = suit(n, p); k = np.linspace(1, 0, len(p))[:, None]; p = p + k * [0, 0, 2.54]      # its own pin, above the one of C5b
        elif n == 'C6b': q = suit(n, p); p = raccord(courbe([(-77.5, -109, 74), (-80, -106, 75.5), (-80, -97, 76.5), (-82, -88, 76), (-83, -78.4, 69.5), (-87, -70, 67)]), q[np.argmax(q[:, 1] > -60):])      # both supply wires of the computer go through the loop of C9
        elif n == 'C6a': q = suit(n, p); p = raccord(q[q[:, 0] > -58], courbe([(-70, -70, 66), (-77, -72.5, 65.5), (-80, -78.4, 68), (-80, -87, 75), (-79.5, -97, 73), (-79, -104, 66)]), q[-1:] + [[-.4, 1., .6], [0, 0, 0]])
        elif n == 'C3i': p = suit(n, p); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; p = p + np.c_[0 * s, 0 * s, 2.8 * sm(s[-1] - 40, s[-1] - 4, s)]      # its lug lies on the one of C2e
        elif n == 'C10': q = suit(n, p); x, y, z = q[0]; p = raccord([(x, y, z), (x - 10, y, z), (x - 22, y + 1, z - .5)], q[q[:, 0] < -108])      # straight to the back, under the loop of C9
        elif n in ('C8b', 'C8c', 'C8d', 'C9'):                            # side by side in their plugs, 2.6 mm apart, all coming straight from the back
            q = suit(n, p); q = q[::-1] if n == 'C9' else q; x, y, z = q[-1]; y = dict(C8b=-76.75, C8d=-74.15, C8c=-71.55).get(n, y); q = raccord(q[np.linalg.norm(q - q[-1], axis=1) > 16], [(x - 9, y, z + 1.5), (x - 5, y, z + .3), (x, y, z)]); p = q[::-1] if n == 'C9' else q
            if n in ('C9', 'C8b'):                                         # these two turn back towards the front: a half circle wide enough, upwards, leaning to the corridor for the thicker one
                R, d, e = (10.5, 8., .87) if n == 'C9' else (7.5, 3., 0.); a = np.linspace(0, np.pi, 16); c = R * (1 - np.cos(a)); b = np.vstack([[(x, y, z)], np.c_[x - d - R * np.sin(a), y + c * np.sin(e), z + c * np.cos(e)]]); m = q[q[:, 0] > -50]; p = np.vstack([pas(b, 1.5), raccord(b[-1:] + [[2, 0, 0], [6, 0, 0]], m[::-1])]); p = p if n == 'C9' else p[::-1]
        else: p = suit(n, p)
        _F[n] = (D[n][0], D[n][1] / 2, p)
    return _F
def faisceau(h): return lambda k: som(tube(pas(p, 5.), r) for g, r, p in fils().values() if g == h)
def recepteur(k):
    """the wire from the protection board to the pins of the computer"""
    def f(v):
        v = v.copy(); w = sm(40, 90, -v[:, 1]); v += w[:, None] * np.array(DPI); return v
    return som(q.refine_to_length(5.).warp_batch(f) if q.bounding_box()[1] < -60 else q for q in k.decompose())
def bas_du_s(k):
    """the two lower corners of the S are rounded like the foot: square, they came out through the shell"""
    k = pd.s1_4(k); coin = bte(0, 75, 40.5, 70, 150, 214) - cylz(75, 40.5, 15.2, 140, 220); return k - coin - coin.mirror([0, 1, 0])
rogne = lambda k: k ^ DEDANS
dy = lambda d: lambda k: k.translate([0, d, 0])
MODIF = {'chassis': chassis, 'lest': lest, 'visserie_socle': visserie, 'batterie': dy(DBAT), 'sangles': sangles, 'berceau_batterie': berceau, 'platine': _platine, 'vis_platine': vis, 'porte_fusibles': dy(DFUS), 'diode_frein': dy(DFUS),
         'fusible_f1': couche, 'fusibles_fils': fusibles, 'convertisseur_5v': dy(DCONV), 'cartes_servo': dy(DCART), 'relais_roues': dy(DREL), 'bornes': bornes, 'borne_12v': borne_12v, 'calculateur': lambda k: k.translate(list(DPI)),
         'support_avant_gauche': support, 'prise_charge': prise, 'cassette_avant': cassette, 'cassette_arriere': cassette, 'embase_lidar': lambda k: k ^ cylz(-260, 0, 36.9, 0, 200), 'support_arret': rogne, 'colliers_socle': colliers, 'cables_recepteur': recepteur,
         **{h: faisceau(h) for h in FILS},
         'equerre_gauche': lambda k: pd.equerre(1), 'equerre_droite': lambda k: pd.equerre(-1), 'axes_pied': lambda k: pd.broches(), 's1_4': bas_du_s}
# the page redraws these parts itself, at the place they had with the first shell: how far they have gone since, {component: move}
DEPLACE = {'batterie': (0, DBAT, 0), 'fb': (0, DFUS, 0), 'diode': (0, DFUS, 0), 'conv5': (0, DCONV, 0), 'cr': (0, DCART, 0), 'rm': (0, DREL, 0), 'pi': (DPI[0], DPI[1] - 3, DPI[2] + 5), 'prise': (DXT[0], DXT[1], DXT[2] + 12), 'interrupteur': (DINT[0], DINT[1], DINT[2] + 12)}
