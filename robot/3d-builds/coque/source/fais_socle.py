"""Shell of the base, wheels in view under round arches as in the teaser. The foot takes the end of the S in, down to its last centimetre: no heel, no sole. Two halves pulled apart sideways. They sit on the edge of the aluminium plate and hook to each other: no screw, no added bracket. ./run.sh fais_socle.py"""
from formes import *
sys.path.insert(0, ICI)
from fais_bras import cyl, hull
from skimage.measure import marching_cubes
sys.path.append(os.path.join(ICI, '..', '..', 'habillage', 'source')); import pied      # the foot is drawn once, for the skins and for this shell
X, Y, RP, ZB, H1 = 325., 132.8, 50., 20., 126.                           # plan, corner, bottom, roof
AB, BB = 5., 12.                                                         # how far the bottom edge rolls in, and over which height
SERRE, LARGE, PIEDZ = (32., 48., 2.), (54., 52., 2.), (14., 18., 2.)                            # the roof edge: how far it rolls in, over which height, exponent (2: ellipse). SERRE along the battery and the computer, LARGE at the two ends, PIEDZ beside the foot: the side goes straight up there, as in skin 26, and the charging socket keeps a flat wall
XS, DX = (-195., 195.), 70.                                                # where SERRE holds, and the length of the change
YJ, RJ, KJ = 132.6, 62., .9                                              # the swollen wings over the wheels: outside, radius, height squeezed by KJ
RA, LA = 51.5, 1.8                                                      # wheel arch: 3.5 mm round the wheel; thickness of its lip
E = 2.4; RP_, ZC = 18., 196.                                              # wall; corners of the foot; height where the top of the foot is glued on (it would not fit the printer)
def coins(x, y, a, b, r): p, q = np.abs(x) - a + r, np.abs(y) - b + r; return np.minimum(np.maximum(p, q), 0) + np.hypot(np.maximum(p, 0), np.maximum(q, 0)) - r
def dessus(d, z, r): a, b = d + r, z + r; return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - r
def fond2(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
PAS = 1.6; LO, HI = (-330.4, -142.4, -8.), (330.4, 142.4, 330.)
def base(x, y, z):
    """the teaser's base, outside: a soft bolster, wings swollen over the wheels"""
    w = np.clip(np.maximum(XS[0] - x, x - XS[1]) / DX, 0, 1); w = w * w * (3 - 2 * w); w2 = np.clip((120 - np.abs(x - 150)) / 80, 0, 1); w2 = w2 * w2 * (3 - 2 * w2); AX, BZ, N = (p + (q - p) * w + (r - p) * w2 * (1 - w) for p, q, r in zip(SERRE, LARGE, PIEDZ)); t = np.clip((z - (H1 - BZ)) / BZ, 0, 1); haut = AX * (1 - (1 - t ** N) ** (1 / N)); u = np.clip((ZB + BB - z) / BB, 0, 1); dess = AB * (1 - np.sqrt(1 - u * u))
    c = np.maximum(coins(x, y, X, Y, RP) + haut + dess, z - H1)
    for w in (-250, 250): c = fond2(c, dessus(np.hypot(x - w, (z - 48) * KJ) - RJ, np.abs(y) - YJ + dess, 9.), 9.)
    return c
class Corps:
    """the whole body as true distances on a grid: the wall is then the same everywhere, and the foot melts into the sides as well as into the roof"""
    def __init__(s, pas=PAS):
        import skfmm
        s.pas = pas; s.ax = [np.arange(a, b + pas, pas) for a, b in zip(LO, HI)]; x, y, z = np.meshgrid(*[q.astype(np.float32) for q in s.ax], indexing='ij', sparse=True); vrai = lambda f: np.asarray(skfmm.distance(f.astype(np.float64), dx=pas), np.float32)
        c = base(x, y, z).astype(np.float32); c = vrai(c)
        c = pied.conge(x, y, z, pied.fut(x, y, z, H1, HR, HY, RP_), c, H1, HY, RP_)
        for cx, R in ((258, 37.), (-260, 53.)): c = fond2(c, dessus(np.hypot(x - cx, y) - R, z - (H1 + 3), 5.), 12.)
        from scipy.ndimage import gaussian_filter; s.d = s.f = np.maximum(gaussian_filter(vrai(c), 1.6 / pas), np.abs(y) - 135.); s.z = z      # the small steps of the grid are rubbed out, and the base never gets wider than 270 mm
    def solide(s, e=0., bas=False):
        """all faces set back by e; bas: closed at the bottom, with the shadow line of the teaser, 0.9 deep"""
        g = s.d + e if e else s.f
        if bas: g = np.maximum(g + .9 * np.clip(1.5 - np.abs(s.z - 52) / .8, 0, 1), ZB - s.z)
        g = np.pad(g, 1, constant_values=1.); v, t, _, _ = marching_cubes(g, 0.); m = trimesh.Trimesh((v - 1) * s.pas + np.array(LO), t, process=False); m.merge_vertices(digits_vertex=4); return man(m)
bte = lambda x0, x1, y0, y1, z0, z1: m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def prisme_x(p, x0, x1):
    """outline p in (y, z), from x0 to x1"""
    return m3.Manifold.extrude(cs(p), x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
XR = (-148, 0, 150)                                                      # rails, on each side
def rail(x0, x1, s):
    """a groove that slides on the 4 mm edge of the plate (y 130, z 28 to 32)"""
    i = Y - 1.; p = unary_union([Polygon([(i, 20.), (i, 27.7), (124.8, 27.7), (124.8, 26.4), (127., 25.2)]), Polygon([(i, 37.5), (i, 32.3), (124.8, 32.3), (124.8, 33.4), (127., 34.6)])]); return prisme_x(affinity.scale(p, s, 1, origin=(0, 0)), x0, x1)
def crochets(quoi):
    """one hook across the joint of the two halves (plane y = 0), drawn in (y, depth under the skin). quoi: tongue of the left half or catch of the right one"""
    if quoi == 'langue': return Polygon([(16, -.4), (16, 3.6), (8, 3.6), (-9.8, 3.6), (-11.2, 2.4), (-9.4, .55), (-8.9, .55), (-7.2, 1.85), (7, 1.85), (10, -.4)])
    return Polygon([(-3.4, -.4), (-3.4, .4), (-4.4, 1.6), (-6.9, 1.6), (-8.3, -.4)])
PLACES = [('toit', -150, 14), ('toit', -52, 14), ('cou', 216, 14), ('nuque', 178, 14), ('avant', 42, 14), ('avant', 66, 14), ('arriere', 42, 14), ('arriere', 66, 14)]
def pose_c(p, ou, c, l):
    k = m3.Manifold.extrude(cs(p), l).translate([0, 0, -l / 2])                                # (y, depth, along)
    T = {'toit': [[0, 0, 1, c], [1, 0, 0, 0], [0, -1, 0, H1 - E]], 'avant': [[0, -1, 0, X - E], [1, 0, 0, 0], [0, 0, 1, c]], 'arriere': [[0, 1, 0, -X + E], [1, 0, 0, 0], [0, 0, -1, c]], 'cou': [[0, 1, 0, pied.XG + E], [1, 0, 0, 0], [0, 0, -1, c]], 'nuque': [[0, -1, 0, pied.XD - E], [1, 0, 0, 0], [0, 0, 1, c]]}[ou]; T = np.array(T, float); 
    if np.linalg.det(T[:, :3]) < 0: T[:, 2] *= -1
    return k.transform(T)
_V = {}
def volume_c(e):
    if e not in _V: _V[e] = CORPS_.solide(e)
    return _V[e]
def rails_autour(s, x): return union([bte(c - 20.5, c + 20.5, *sorted((s * 115, s * 140)), 20, 39) for c in XR])
if __name__ == '__main__':
    CORPS_ = Corps(); deh = CORPS_.solide(0, True); ded = volume_c(E); coq = deh - ded
    haut = m3.Manifold.cube([1000, 600, 900]).translate([-100, -300, -.08]).rotate([0, pied.JOINT, 0]).translate([0, 0, C1]); coq = coq - haut      # the foot ends on a plane across the S
    roue = lambda r: union([cyl((x, 48), r, *sorted((a * 80, a * 145)), 0) for x in (-250, 250) for a in (-1, 1)] + [bte(x - r, x + r, *sorted((a * 80, a * 145)), 0, 48) for x in (-250, 250) for a in (-1, 1)])
    # the arch is a barrel round the wheel. What the base would hit on its way out sideways is taken away
    cote = lambda a, y0, y1: bte(-400, 400, *sorted((a * y0, a * y1)), 0, 300); arche = roue(RA); levre = union([(roue(RA + LA) - arche) ^ cote(a, 82, 145) for a in (-1, 1)]) ^ CORPS_.solide(.4, True)
    cz = lambda x, r: m3.Manifold.cylinder(200, r, r, 128).translate([x, 0, 90])
    P = robot('chassis', lambda n, b: b[2] < 320); coq = coq - cz(-260, 37.6) - cz(258, 26.5)
    coq = coq - union([cyl((x, z), 5, 120, 145, 0, 32) for x in (152, 187) for z in (94, 119)]).hull()
    tout = union([k.simplify(.03) for n, k in P.items()]); gros = dilate(tout, .4); H = {}
    voisins = union([k for n, k in P.items() if k.bounding_box()[4] > 76 and k.bounding_box()[2] < 105 and not n.startswith(('lest', 'chassis'))]); print('  autour des roues', [n for n, k in P.items() if k.bounding_box()[4] > 76 and k.bounding_box()[2] < 105]); voisins = dilate(voisins.simplify(.05) ^ bte(-330, 330, -140, 140, 26, 112), .5); levre = levre - union([(voisins ^ cote(a, 70, 145)).translate([0, -a * d, 0]) for a in (-1, 1) for d in np.arange(0, 56, 1.4)])
    for nom, s in (('gauche', 1), ('droite', -1)):
        k = coq ^ bte(-400, 400, *sorted((s * .1, s * 200)), 0, 400); aj = [rail(x - 20, x + 20, s) for x in XR]
        aj += [bte(*sorted((a * 195.6, a * 199.6)), *sorted((s * 119, s * 133.8)), 28, 38) for a in (-1, 1)]                 # stops: the wide part of the plate cannot slide forward or back
        aj += [pose_c(crochets('langue' if s > 0 else 'cran'), *p) for p in PLACES]
        ch = ((union(aj) ^ deh) - roue(RA + LA)) + (levre ^ bte(-400, 400, *sorted((s * .1, s * 200)), 0, 400)); heurt = ch ^ tout
        heurt = heurt - haut
        if heurt.volume() > .01: print('  attaches rognées', nom, [(n, round((ch ^ q).volume(), 1)) for n, q in P.items() if (ch ^ q).volume() > .01])
        k = (k - arche - gros) + (ch - gros); H[nom] = plus_gros(k); print(nom, [(round(q.volume()), [round(x) for x in q.bounding_box()]) for q in k.decompose()][:8])
    CX = (-100., 97.)                                                                                # each half in three prints, glued on a lap
    for nom, k in H.items():
        s = 1 if nom == 'gauche' else -1; ps = []
        for i, (a, b) in enumerate(((-400, CX[0]), (CX[0], CX[1]), (CX[1], 400))):
            q = k ^ bte(a, b, -200, 200, 0, ZC)
            if i < 2:                                                                                # half-lap inside the wall, 8 mm long: no double thickness, which would draw a dark line through the clear plastic
                lame = (volume_c(E / 2 + .1) - volume_c(E)) ^ bte(b - .1, b + 8, *sorted((s * 6, s * 200)), ZB + 4, ZC); q = q + (lame - gros - rails_autour(s, b))
            if i: q = q - (volume_c(E / 2) ^ bte(a - 1, a + 8.2, *sorted((s * 5.8, s * 200)), ZB + 3.8, ZC))
            if i: q = q + (((volume_c(E / 2 + .1) - volume_c(E)) ^ bte(a + (9 if i == 2 else 0), b - (0 if i == 2 else 1), *sorted((s * 6, s * 200)), ZC - .1, ZC + 8)) - gros)      # the same lap under the top of the foot
            ecrit(f'socle_{nom}_{i + 1}', plus_gros(q), 'chassis')
        ecrit(f'socle_{nom}_4', plus_gros((k ^ bte(-400, 400, -200, 200, ZC, 400)) - (volume_c(E / 2) ^ bte(-400, 400, *sorted((s * 5.8, s * 200)), ZC - 1, ZC + 8.2))), 'chassis')
