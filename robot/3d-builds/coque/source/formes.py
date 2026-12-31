"""Shared shapes of One's clip-on shell. Robot frame, mm, rest pose. Printed in clear filament, to look like skin 26 « Givre » of robot/3d-builds/habillage.
A section of the S is drawn in (u, y): u = distance to the arc's centre minus 261, y = across the robot."""
from commun import *
import json
from dispo import MODIF
_M, _D = M_, {}
def M_(n, Q):
    """a part of the robot, moved when dispo.py moves it (parts of the base only: they do not follow the joints)"""
    if n not in MODIF or 'dispo0' in sys.argv: return _M(n, Q)
    if n not in _D: _D[n] = MODIF[n](_M(n, Q0)); assert not _D[n].is_empty(), n
    return _D[n]
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity
ICI = os.path.dirname(os.path.abspath(__file__)); PIECES = os.environ.get('PIECES') or os.path.join(ICI, '..', 'pieces'); os.makedirs(PIECES, exist_ok=True)
R0, HR, HY, RC = 261., 50.5, 58.5, 18.          # teaser: radius of the S, half sections, corner
EP = .9                                         # wall: two lines of 0.45. Thin, the clear filament lets the orange cables through, and J1 carries less
ROND = 28.                                      # corners on the outside of the curve, away from the ends: the tube looks round. Inside the curve the clips need RC
ANNEAU = 4.5                                    # orange ring in the slots of J1 and J2: half of the 9 mm slot, the other half stays free
C1, C2 = 462., 984.                             # centres of the two arcs
COUPE = 40.5                                    # where the cradle stops and the back begins
JEU = .15
union = lambda l: m3.Manifold.batch_boolean(list(l), m3.OpType.Add)
def rr(a, b, r, n=14):
    """rounded rectangle, half sizes a (u) and b (y)"""
    r = max(min(r, a - .01, b - .01), .01); P = []
    for cx, cy, t in ((a - r, b - r, 0), (-a + r, b - r, 90), (-a + r, -b + r, 180), (a - r, -b + r, 270)):
        q = np.radians(np.linspace(t, t + 90, n)); P.append(np.c_[cx + r * np.cos(q), cy + r * np.sin(q)])
    return Polygon(np.vstack(P))
def cs(p):
    out = []
    for g in (p.geoms if hasattr(p, 'geoms') else [p]):
        if g.geom_type != 'Polygon' or g.area < 1e-3: continue
        out += [np.array(r.coords)[:-1][::1 if r.is_ccw == (k == 0) else -1] for k, r in enumerate([g.exterior, *g.interiors])]
    return m3.CrossSection(out)
def arrondi(q0, q1, d=14.):
    """corner radius against the angle: RC at both ends q0 and q1, ROND d degrees further in"""
    def r(a):
        t = np.clip(np.minimum(a - q0, q1 - a) / d, 0, 1); return RC + (ROND - RC) * t * t * (3 - 2 * t)
    return r
def arc(c, a0, a1, p, pas=1., rond=None):
    """section p swept from angle a0 to a1 (degrees) round (0, c). rond: radius of the two corners on the outside of the curve, against the angle"""
    n = max(1, int(np.ceil(abs(a1 - a0) / pas)))
    def f(v):
        if rond is not None:
            v = v.copy(); y = np.abs(v[:, 1]); du, dy = v[:, 0] - (HR - RC), y - (HY - RC); m = (du > -1e-4) & (dy > -1e-4); r1 = rond(a0 + (a1 - a0) * v[m, 2]); t = np.arctan2(np.maximum(dy[m], 0), np.maximum(du[m], 0)); e = r1 - RC + np.hypot(du[m], dy[m]); s = np.sign(v[m, 1]); v[m, 0] = HR - r1 + e * np.cos(t); v[m, 1] = s * (HY - r1 + e * np.sin(t))
        a = np.radians(a0 + (a1 - a0) * v[:, 2]); r = R0 + v[:, 0]; return np.c_[r * np.cos(a), v[:, 1], c + r * np.sin(a)]
    k = m3.Manifold.extrude(cs(p), 1., n - 1).warp_batch(f); assert k.volume() > 0, k.volume(); return k
def arc_us(c, a, p, y0, y1):
    """outline p in (u, s), s = mm along the arc from angle a, extruded from y0 to y1"""
    p = p.segmentize(3.)
    def f(v):
        t = np.radians(a) + v[:, 1] / R0; r = R0 + v[:, 0]; return np.c_[r * np.cos(t), y0 + (y1 - y0) * (1 - v[:, 2]), c + r * np.sin(t)]
    k = m3.Manifold.extrude(cs(p), 1.).warp_batch(f); assert k.volume() > 0; return k
sym = lambda p: unary_union([p, affinity.scale(p, 1, -1, origin=(0, 0))])
DEHORS, DEDANS = rr(HR, HY, RC), rr(HR - EP, HY - EP, RC - EP); PEAU = DEHORS - DEDANS
# the big half: one face and both sides. Its rim turns in, it clicks over the shoulders of the frame (112 mm wide, 110 between the rims)
REBORD = sym(Polygon([(36.6, 56.6), (37.6, 55.), (39.3, 55.), (COUPE - JEU / 2, 56.), (COUPE - JEU / 2, 60), (36.6, 60)])) & DEHORS
BERCEAU = unary_union([PEAU & box(-99, -99, COUPE - JEU / 2, 99), REBORD])
# the strip: the other face. Its legs go inside the rim and hook under it, 0.9 mm
BANDE = PEAU & box(COUPE + JEU / 2, -99, 99, 99)
PATTE = sym(Polygon([(44, 53.4), (35.2, 53.4), (35.2, 54.9), (36., 55.8), (36.5, 55.8), (37.4, 54.7), (44, 54.7)])) & rr(HR - .3, HY - .3, RC - .3)
miroir = lambda p: affinity.scale(p, -1, 1, origin=(0, 0))      # the big half goes on from the outside of the curve, so that its neighbours do not stop it; the strip is then inside
LP = 24.                                        # length of a leg along the arc
def pattes(c, a, m=1):
    """the two legs centred on angle a. Their ends slope at 45 degrees: printed standing, no support"""
    d = np.degrees(LP / 2 / R0); k = arc(c, a - d, a + d, PATTE if m > 0 else miroir(PATTE)); h = LP / 2
    return k ^ arc_us(c, a, Polygon([(m * x, y) for x, y in ((46, -h), (46, h), (42, h), (34.5, h - 7.5), (34.5, -h + 7.5), (42, -h))]), -70, 70)
CORPS = rr(48, 56, 25)                          # today's frame
def dilate(k, e):
    """k grown by about e, enough for a fit: union of small moves"""
    s = .7071 * e; return union([k] + [k.translate(t) for t in ((e, 0, 0), (-e, 0, 0), (0, e, 0), (0, -e, 0), (0, 0, e), (0, 0, -e), (s, 0, s), (-s, 0, s), (s, 0, -s), (-s, 0, -s))])
def lien(n):
    """link a part of the robot moves with"""
    while n in par and n not in ('s2_1', 's3_1', 'bras', 'avant_bras', 'poignet', 'paume', 'doigt') and not n.startswith(('cables_j', 'roue_')):
        n = par[n]
        if n == 'world': return 'chassis'
    return n
_G = {}
def robot(l, filtre=lambda n, b: True):
    """parts of link l in the rest pose: {name: solid}"""
    if l not in _G: _G[l] = {n: M_(n, Q0) for n in uses if lien(n) == l}
    return {n: k for n, k in _G[l].items() if filtre(n, k.bounding_box())}
def plus_gros(k):
    d = k.decompose(); return max(d, key=lambda q: q.volume()) if d else k
def ecrit(nom, k, l, **info):
    """STL in the robot frame, and its card"""
    k = k.simplify(.01); n = len([q for q in k.decompose() if q.volume() > 1]); t = tri(k); t.export(f'{PIECES}/{nom}.stl'); g = k.volume() * 1.27e-3
    json.dump(dict(lien=l, masse=round(g, 1), morceaux=n, boite=[round(x, 1) for x in k.bounding_box()], **info), open(f'{PIECES}/{nom}.json', 'w')); print(f'{nom:18s} {g:6.1f} g  {n} morceau(x)  {k.num_tri()} tri'); return k
def bague(c, a, sens, dos):
    """orange ring in a slot, set back 0.7 mm, one with the end of the shell at angle a. Printed first or last: one change of filament at that height"""
    d = np.degrees(ANNEAU / R0); p = (rr(HR - .7, HY - .7, RC - .7) - CORPS.buffer(.45)) & (box(-COUPE + JEU / 2, -99, 99, 99) if dos else box(-99, -99, -COUPE - JEU / 2, 99)); e = np.degrees(.05 / R0)
    return arc(c, *sorted((a - sens * e, a + sens * d)), p)
def coques():
    """{name: (link, solid)}, as written"""
    S = {}
    for f in sorted(os.listdir(PIECES)):
        if f.endswith('.json'):
            n = f[:-5]; t = trimesh.load(f'{PIECES}/{n}.stl'); t.merge_vertices(); S[n] = (json.load(open(f'{PIECES}/{f}'))['lien'], man(t))
    return S
