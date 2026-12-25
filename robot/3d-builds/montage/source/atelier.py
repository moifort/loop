"""Workshop: what is on the robot at a given step, and whether a person can add or remove the next thing.
Robot frame, mm, z up, floor or table at z = 0. from atelier import *

E = Etat(presents, pose)            parts on the robot (names of main.asm, regular expressions allowed) and joint angles (dict, or 'deplie', 'replie')
chemin(E, ['batterie'])             ways out by straight moves, one or two in a row, rigid parts only; says what blocks
vis_de('vis_s1')                    the screws of a part: head, axis, length, sizes
acces(E, v)                         which screwdriver or key reaches this screw, and what is in the way
geste_vis(E, v, outil, taille)      a real hand on that screwdriver: turning arc of the wrist
saisir(E, mob, d, taille)           a thumb and finger pinch on a part (or on a solid, for a plug) that can pull it along d
goulotte(E, solid)                  a sheath in its channel: where it is open, where a finger pushes it in, where it must be threaded
image(E, 'x.png', ...)              picture
Flexible parts (sheaths, wires, straps) never block a rigid part: they are listed apart."""
import os, sys, re, json, pickle, hashlib, itertools, numpy as np, manifold3d as m3, trimesh
import commun as C0; from prise import *; from scipy.ndimage import distance_transform_edt as edt; from scipy.spatial.transform import Rotation as Ro
ICI = os.path.dirname(os.path.abspath(__file__)); CACHE = os.environ.get('CACHE', C0.PROJ.rstrip('/') + '/../cache'); os.makedirs(CACHE, exist_ok=True); H = 2.
SOUPLE = ('cables', 'cable_', 'lien_', 'faisceau', 'nappe', 'gaine', 'usb_pied', 'sangles', 'joint_mur'); est_souple = lambda n: n.startswith(SOUPLE); est_vis = lambda n: n.startswith(('vis', 'axes_pied'))
IGNORE = ('coque', 'cables_j', 'gaine_s1'); nu = lambda n: n.split('#')[0]; _N = {}
ECLATE = ('vis', 'axes_pied', 'boutons_pied', 'plots_moteurs', 'sangles', 'attaches_cables', 'pads_mur', 'cartes_servo', 'cable_lidar', 'moyeu_j', 'essieu', 'couvercles', 'prises_j', 'prise_s', 'faisceau_', 'cables_', 'hub_usb', 'index_j', 'mecanisme')          # drawn as one part, handled piece by piece: name#0, name#1...
_ORDRE = json.load(open(f'{C0.PROJ}/../ordre.json')) if os.path.exists(f'{C0.PROJ}/../ordre.json') else {}
def morceaux(n):
    """the loose bodies of a part, in a fixed order"""
    if n not in _N:
        _N[n] = sorted((k for k in C0.K(n).decompose() if k.volume() > 3), key=lambda k: tuple(round(x) for x in k.bounding_box()))
        if n in _ORDRE:                                                             # corrected part: same numbers as before, new bodies last
            L, R = _N[n], []
            for c in _ORDRE[n]: i = min(range(len(L)), key=lambda i: np.linalg.norm(np.array(L[i].bounding_box()).reshape(2, 3).mean(0) - c)); R.append(L.pop(i))
            _N[n] = R + L
    return _N[n]
TOUT = [m for n in C0.uses if not n.startswith(IGNORE) for m in ([f'{n}#{i}' for i in range(len(morceaux(n)))] if n.startswith(ECLATE) and len(morceaux(n)) > 1 else [n])]
POSE = dict(deplie=C0.REST, replie=dict(C0.POSES['replie'], j4=-131)); TAB = lambda s: [n for n in TOUT if any(re.fullmatch(p, n) or re.fullmatch(p, nu(n)) for p in ([s] if isinstance(s, str) else s))]
PESE = dict(lidar=110.)  # the project file says 1 g for want of a figure: RPLIDAR C1 datasheet
def masse(n):
    if n in PESE: return PESE[n]
    if '#' in n: return masse(nu(n)) * morceaux(nu(n))[int(n.split('#')[1])].volume() / sum(k.volume() for k in morceaux(nu(n)))
    t = (C0.P / f'{C0.uses[nu(n)][0]}.txt').read_text(); m = re.search(r'\n  mass ([\d.]+) (k?g)', t); d = re.search(r'density: ([\d.]+) g/mm3', t); return float(m[1]) * (1000 if m[2] == 'kg' else 1) if m else C0.K(n).volume() * (float(d[1]) if d else 1.27e-3)
titre = lambda n: re.search(r'part "([^"]+)"', (C0.P / f'{C0.uses[nu(n)][0]}.txt').read_text())[1]
_S = {}; _Q = {}
def pose_(p): p = POSE[p] if isinstance(p, str) else {**C0.REST, **p}; k = tuple(sorted(p.items())); _Q.setdefault(k, C0.pose(p)); return k
def _mat(n, k): M = _Q[k][n].copy(); return (M @ np.diag([1, -1, 1, 1.]) if C0.uses[n][1] else M)[:3]
def place(n, k):
    if (n, k) not in _S:
        if '#' in n: _S[n, k] = morceaux(nu(n))[int(n.split('#')[1])].transform(_mat(nu(n), k))
        else: _S[n, k] = C0.M_(n, _Q[k])
    return _S[n, k]
def points(k, pas=4., nmax=4000):
    g = k.to_mesh(); t = trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=False); n = int(np.clip(t.area / pas ** 2, 200, nmax)); p, f = trimesh.sample.sample_surface(t, n, seed=1); return np.asarray(p), t.face_normals[f]
def _occ(k):
    """occupied cells of a placed solid on the common 2 mm grid"""
    from PIL import Image, ImageDraw
    b = np.array(k.bounding_box()).reshape(2, 3); i0 = np.floor(b[0] / H).astype(int) - 1; n = np.ceil(b[1] / H).astype(int) + 2 - i0; g = k.to_mesh(); h = hashlib.md5(np.round(np.array(g.vert_properties)[:, :3], 3).tobytes() + np.array(g.tri_verts).tobytes()).hexdigest(); f = f'{CACHE}/{h}.npz'
    if os.path.exists(f):
        try: d = np.load(f); return d['i0'], np.unpackbits(d['v'])[:np.prod(d['n'])].reshape(d['n']).astype(bool)
        except Exception: pass
    V = np.zeros((n[2], n[1], n[0]), bool); Z = 3
    for i in range(n[2]):
        P = [p for p in k.slice((i0[2] + i) * H + 1e-3).to_polygons() if len(p) > 2]
        if not P: continue
        im = Image.new('L', (int(n[0]) * Z, int(n[1]) * Z), 0); d = ImageDraw.Draw(im); A = [(.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)), p) for p in P]
        for a, p in sorted(A, key=lambda t: -abs(t[0])): d.polygon([tuple(q) for q in ((p / H - i0[:2]) + .5) * Z - .5], fill=int(a > 0))
        V[i] = np.array(im).reshape(n[1], Z, n[0], Z).mean((1, 3)) >= .5
    V = V.transpose(2, 1, 0); t = f'{f}.{os.getpid()}.npz'; np.savez(t, i0=i0, n=np.array(V.shape), v=np.packbits(V)); os.replace(t, f); return i0, V
class Champ2:                                  # distance field in the robot frame
    def __init__(s, V, lo): s.F = ((edt(~V) - .5) * ~V - (edt(V) - .5) * V).astype(np.float32) * H if V.any() else np.full(V.shape, 60., np.float32); s.lo = lo * H; s.N = np.array(V.shape)
    def __call__(s, p):
        q = (p - s.lo) / H; c = np.clip(q, 0, s.N - 1.001); i = c.astype(int); f = c - i; r = 0
        for a, b, d in itertools.product((0, 1), repeat=3): r = r + s.F[i[..., 0] + a, i[..., 1] + b, i[..., 2] + d] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if d else 1 - f[..., 2])
        return r + np.linalg.norm(q - c, axis=-1) * H
def table(p): return p[..., 2]
class Etat:
    def __init__(s, presents='.*', pose='deplie'): s.n = TAB(presents); s.k = pose_(pose); s.b = {}; s._c = {}
    def sol(s, n): return place(n, s.k)
    def bb(s, n):
        if n not in s.b: s.b[n] = np.array(s.sol(n).bounding_box()).reshape(2, 3)
        return s.b[n]
    def moins(s, l): E = Etat.__new__(Etat); l = set(TAB(l)); E.n = [n for n in s.n if n not in l]; E.k = s.k; E.b = s.b; E._c = {}; return E
    def union(s, l): return m3.Manifold.batch_boolean([s.sol(n) for n in TAB(l)], m3.OpType.Add)
    def champ(s, centre, demi=150, sans=(), souple=False):
        lo = np.floor((np.array(centre) - demi) / H).astype(int); hi = np.ceil((np.array(centre) + demi) / H).astype(int); sans = set(sans); L = tuple(n for n in s.n if n not in sans and (souple or not est_souple(n)) and np.all(s.bb(n)[0] < hi * H) and np.all(s.bb(n)[1] > lo * H)); c = (tuple(lo), tuple(hi), L)
        if c not in s._c:
            V = np.zeros(hi - lo, bool)
            for n in L:
                i0, v = _occ(s.sol(n)); a = np.maximum(i0, lo); b = np.minimum(i0 + v.shape, hi)
                if np.all(a < b): V[tuple(slice(*t) for t in zip(a - lo, b - lo))] |= v[tuple(slice(*t) for t in zip(a - i0, b - i0))]
            if len(s._c) > 6: s._c.clear()
            s._c[c] = Champ2(V, lo)
        return s._c[c]
def _solide(E, mob): return mob if isinstance(mob, m3.Manifold) else E.union(mob)
def _noms(mob): return [] if isinstance(mob, m3.Manifold) else TAB(mob)
def heurte(E, k, hors=(), seuil=2., souple=False):
    """{part: shared mm3} between a solid and the state"""
    b = np.array(k.bounding_box()).reshape(2, 3); R = {}
    for n in E.n:
        if n in hors or est_souple(n) != souple: continue
        c = E.bb(n)
        if np.all(b[0] < c[1]) and np.all(c[0] < b[1]):
            v = (k ^ E.sol(n)).volume()
            if v > seuil: R[n] = round(v, 1)
    return R
DIR26 = [np.array(d, float) / np.linalg.norm(d) for d in itertools.product((0, 1, -1), repeat=3) if any(d)]; DIR26.sort(key=lambda d: (np.count_nonzero(d), -d[2]))
NOMD = lambda d: ' '.join(f'{"+" if v > 0 else "-"}{a}{abs(v):.2f}'.replace('1.00', '') for a, v in zip('XYZ', d) if abs(v) > .02)
def chemin(E, mob, sans=(), dirs=None, plus=(), L=260, deux=True, tol=1.2, exact=True):
    """sans: parts taken off before. Returns ok, chemin = [(direction, mm), ...], and the first obstacle of every direction tried"""
    noms = set(_noms(mob)); k = _solide(E, mob); p, _ = points(k); b = np.array(k.bounding_box()).reshape(2, 3); c = b.mean(0); demi = np.minimum((b[1] - b[0]) / 2 + 130, 420); hors = noms | set(TAB(sans)); f = E.champ(c, demi, hors); s0 = f(p); lim = np.minimum(-tol, s0 - .8)
    pas = np.r_[np.arange(2, 40, 3), np.arange(40, L + 1, 10)]; D = [np.array(d, float) / np.linalg.norm(d) for d in (dirs if dirs is not None else list(plus) + DIR26)]
    def libre(d, base=np.zeros(3)):
        for i, t in enumerate(pas):
            if (f(p + base + d * t) < lim).sum() > 2: return pas[i - 1] if i else 0
        return L
    sol = lambda base, d, t: base[2] * 0 + (p[:, 2] + base[2] + d[2] * t).min() > -.5          # not through the table
    R = {}; un = []
    for d in D: R[NOMD(d)] = t = libre(d); un.append((t, d))
    cand = [[(d, L)] for t, d in un if t >= L and sol(np.zeros(3), d, L)]
    if not cand and deux:
        for t, d in sorted(un, key=lambda u: -u[0])[:10]:
            for a in [x for x in (5, 11, 20, 32, 50, 80, 120) if x <= t]:
                for e in D:
                    if abs(e @ d) > .98: continue
                    if libre(e, d * a) >= L and sol(d * a, e, L): cand.append([(d, a), (e, L)])
            if len(cand) > 12: break
    v0 = heurte(E, k, hors, .5); ok = None; touche = {}
    for ch in cand[:14] if exact else []:
        base = np.zeros(3); T = {}
        for d, t in ch:
            for s in np.r_[np.arange(3, min(t, 60) + 1, 6), np.arange(70, t + 1, 25)]:
                for n, v in heurte(E, k.translate(base + d * s), hors, 3.).items():
                    if v > v0.get(n, 0) * 1.4 + 6: T[n] = max(T.get(n, 0), v)
            base = base + d * t
        if not T: ok = ch; break
        touche[' puis '.join(f'{NOMD(d)} {t:.0f}' for d, t in ch)] = T
    r = dict(ok=ok is not None if exact else bool(cand), chemin=[(d.round(3).tolist(), float(t)) for d, t in (ok or (cand[0] if cand else []))], libre={a: float(t) for a, t in sorted(R.items(), key=lambda u: -u[1])[:8]}, masse=round(sum(masse(n) for n in noms)), presque=touche)
    if not r['ok']:
        bl = {}
        for t, d in sorted(un, key=lambda u: -u[0])[:6]: bl[NOMD(d)] = (float(t), heurte(E, k.translate(d * (t + 6)), hors, 3.))
        r['bloque'] = bl
    fl = heurte(E, m3.Manifold.batch_boolean([k.translate(np.array(d) * s) for d, t in r['chemin'][:1] for s in (0, 20, 40, 80) if s <= t] or [k], m3.OpType.Add), hors, 8., True); r['cables'] = fl; return r
# ---------------------------------------------------------------- screws
class Vis:
    def __init__(s, **o): s.__dict__.update(o)
    def __repr__(s): return f'{s.nom} M{s.m} L{s.L:.0f} tête Ø{s.tete:.1f} en {s.p.round(0).astype(int).tolist()} vers {s.d.round(2).tolist()}'
def vis_de(E, n):
    """head point p (outer face), d = driving direction, m = nominal size, tete = head diameter, ecrou = nut at the far end"""
    R = []
    for q_ in [x for x in TOUT if x == n or nu(x) == n]:
        i = int(q_.split('#')[1]) if '#' in q_ else 0; k = E.sol(q_)
        g = k.to_mesh(); t = trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=False); w, e = np.linalg.eigh(t.moment_inertia); ax = e[:, 0]; best = None
        for a in (e[:, 0], e[:, 1], e[:, 2]):
            q = t.vertices - t.center_mass; r = np.linalg.norm(np.cross(q, a), axis=1); s_ = (np.ptp(q @ a), -r.max())
            if best is None or r.max() < best[0]: best = (r.max(), a)
        a = best[1]; q, _ = points(k, .6, 6000); q = q - t.center_mass; h = q @ a; r = np.linalg.norm(np.cross(q, a), axis=1); L = np.ptp(h); z = (h - h.min()); prof = np.array([np.percentile(r[(z >= j) & (z < j + 1)], 95) if ((z >= j) & (z < j + 1)).any() else 0 for j in range(int(L) + 1)]); tige = np.percentile(prof[prof > 0], 25); large = prof > tige * 1.25
        a0, b0 = large[:2].any(), large[-2:].any()
        if b0 and not a0: a = -a; prof = prof[::-1]; large = large[::-1]
        elif a0 and b0 and prof[-2:].max() < prof[:2].max() and False: pass
        if q_ in pieces.RETOURNEES and a @ np.sign(t.center_mass * [0, 1, 0]) > 0: a = -a; prof = prof[::-1]; large = large[::-1]          # nut taken for the head
        p = t.center_mass + a * ((t.vertices - t.center_mass) @ a).min(); j = 0
        while j < len(large) and large[j]: j += 1
        if q_.startswith(('vis_s1', 'vis_s2', 'vis_s3')): k = k ^ (C0.cylindre(p, a, L, tige + .15) + C0.cylindre(p, a, 4.2, prof[:max(j, 1)].max() + .3))          # the nut stays
        R.append(Vis(nom=q_, i=i, p=p, d=a, L=L, m=min((1.6, 2, 2.5, 3, 4, 5, 6), key=lambda x: abs(x - 2 * tige)), tige=2 * tige, tete=2 * prof[:max(j, 1)].max(), ecrou=bool(large[j + 1:].any()), k=k))
    return R
OUTILS = dict(tournevis=(80, 95, 12.), tournevis_125=(125, 95, 12.), long=(150, 95, 12.), tres_long=(250, 95, 12.))
def repere(d):
    """rotation whose x is the way out of the screw"""
    x = -np.array(d, float) / np.linalg.norm(d); y = np.cross([0, 0, 1.], x); y = np.array([0, 1., 0]) if np.linalg.norm(y) < .1 else y / np.linalg.norm(y); return np.stack([x, y, np.cross(x, y)])
def cyl(p, d, L, r, n=24): return C0.cylindre(p, d, L, r, n)
def acces(E, v, hors=(), recul=True):
    """tries the ordinary screwdriver, longer ones, then an angled key; hors: parts already off"""
    if v.nom in pieces.ECROUS:                                                  # nut: socket from above, hollow, 15 mm outside
        b = np.array(v.k.bounding_box()).reshape(2, 3); p = np.array([*b.mean(0)[:2], b[1][2]]); u = np.array([0, 0, 1.]); x = None
        for L, o in ((80, 'douille_10'), (200, 'douille_10_longue')):              # then on a 200 mm extension
            k = cyl(p - u * 5, u, L + 5, 7.5) - cyl(p - u * 6, u, 60, 5.9) + cyl(p + u * L, u, 95, 12); x = heurte(E, k, {v.nom} | set(TAB(hors)), 3.)
            if not x: break
        return dict(ok=not x, outil=o if not x else None, vis_sort=not heurte(E, v.k.translate(u * 40), {v.nom} | set(TAB(hors)), 3.), gene=x, cables=heurte(E, k, {v.nom}, 3., True))
    out = -v.d; h = {v.nom} | set(TAB(hors)); lame = max(v.m * .75, 1.5) / 2 + .6; pb = {}
    film = heurte(E, cyl(v.p + out * .02, out, max(v.L, 8), v.tete / 2 - .15, 32), h, .3)                    # material right in front of the head, however thin
    if film: return dict(ok=False, outil=None, arc=0, gene=dict(tete_bouchee=film))
    ordre = ('tournevis_125', 'tournevis', 'long', 'tres_long') if v.m == 3 else ('tournevis', 'long', 'tres_long')
    for o in ordre:
        L, m, r = OUTILS[o]
        k = cyl(v.p + out * .02, out, L, lame) + cyl(v.p + out * L, out, m, r); x = heurte(E, k, h, 3.)
        if not x: return dict(ok=True, outil=o, vis_sort=not heurte(E, v.k.translate(out * (v.L + 4)), h, 3.) if recul else None, cables=heurte(E, k, h, 3., True))
        pb[o] = x
    R = repere(v.d); A = []                                                     # angled key: 20 mm stem, 65 mm arm swept by 15 degrees
    for j in range(24): a = j * np.pi / 12; u = R[1] * np.cos(a) + R[2] * np.sin(a); k = cyl(v.p + out * .5, out, 20, lame) + cyl(v.p + out * 18, u, 65, 1.8 + 4); A.append(not heurte(E, k, h, 3.))
    best = max((len(l) for g, l in ((g, list(l)) for g, l in itertools.groupby(A + A)) if g), default=0); return dict(ok=best >= 5, outil='cle_coudee' if best >= 5 else None, arc=15 * min(best, 24), gene=pb)
def coude(R, o, bas=60., haut=1450.):
    def f(e): X = e @ R + o; return np.stack([np.maximum(X[:, 2] - haut, 0), np.maximum(bas - X[:, 2], 0)], -1) * .08
    return f
MANCHE = REPOS.copy(); MANCHE[13:] = r_(np.array([0, 40, 45, 25, 0, 55, 60, 35, 0, 62, 70, 40, 0, 65, 72, 42]))
def _tourne(q, th): q = q.copy(); T = Ro.from_rotvec([th, 0, 0]); q[:3] = T.apply(q[:3]); q[3:6] = (T * Ro.from_rotvec(q[3:6])).as_rotvec(); return q
def _prise_manche(M, L, m, r):
    f = f'{CACHE}/manche-{M.nom}-{M.m[1]:.0f}-{L}-{m}-{r}.npy'
    if os.path.exists(f): return np.load(f)
    P = Prise(M, _doigts(L, r, 0), [Cyl(0, L, 2.5, 0, 0)], [Cyl(L, L + m, r, 0, 0)], repos=MANCHE, paume=(np.array([L + m - 2., 0, 0]), .25), coude=None); dep = departs(np.random.default_rng(7), 40, (L + 20, 0, 0), (-1, 0, 0), 130, .5); dep[:, 13:] = MANCHE[13:]; Q, _ = P.resoudre(dep, 45); np.save(f, Q[:2]); return Q[:2]
def _doigts(L, r, th, sg=1): return [(d, np.array([L + x, r * np.cos(th + a), r * np.sin(th + a)]), np.array([0, np.cos(th + a), np.sin(th + a)])) for d, x, a in (('pouce', 20, 0), ('index', 15, r_(-145) * sg), ('majeur', 33, r_(-195) * sg))]
def geste_vis(E, v, outil='tournevis', taille='moyenne', hors=(), gauche=False):
    """hand, screwdriver and robot: starts at 8 angles, then turns by steps of 15 degrees, elbow still"""
    L, m, r = OUTILS[outil]; R = repere(v.d); o = v.p; M = Main(taille, gauche); ch = E.champ(o - v.d * (L + 90), 230, {v.nom} | set(TAB(hors))); rob = lambda p: ch(p @ R + o); tb = lambda p: (p @ R + o)[..., 2]; cd = coude(R, o); sg = -1 if gauche else 1
    mk = lambda th, **k: Prise(M, _doigts(L, r, th, sg), [rob, tb, Cyl(0, L, 2.5, 0, 0)], [Cyl(L, L + m, r, 0, 0)], repos=MANCHE, paume=(np.array([L + m - 2., 0, 0]), .25), coude=cd, **k); Q0 = _prise_manche(M, L, m, r); T = []
    for th in np.arange(0, 2 * np.pi, np.pi / 4): Q, f = mk(th).resoudre(np.array([_tourne(q, th) for q in Q0]), 25); b = mk(th).bilan(Q[0]); T.append((not bon(b), f[0], th, Q[0], b))
    T.sort(key=lambda t: t[:2]); no, f, th0, q0, b0 = T[0]; arc = {0: q0}
    if not no:
        c, *_ = M.spheres(q0[None]); e0 = (c[0, -1] + c[0, -17]) / 2
        for s in (1, -1):
            q = q0
            for j in range(1, 6):
                P = mk(th0 + s * j * r_(15), coude0=e0); Q, _ = P.resoudre(np.array([q, _tourne(q, s * r_(15))]), 22)
                if not bon(P.bilan(Q[0])): break
                q = Q[0]; arc[s * j] = q
    return dict(ok=not no and len(arc) >= 4, arc=15 * (len(arc) - 1), bilan=b0, q=q0, arcs=arc, R=R, o=o, outil=outil, taille=taille, gauche=gauche, th0=th0)
import pieces; pieces.decoupe(sys.modules[__name__])
# ---------------------------------------------------------------- hands on parts
def saisir(E, mob, d, taille='moyenne', hors=(), n=6, mu=.5, gauche=False, large=105, rng=None):
    """pairs of facing spots a thumb and a finger can reach, able to pull along d; the hand must also fit. d: way out"""
    k = _solide(E, mob); hors = set(_noms(mob)) | set(TAB(hors)); M = Main(taille, gauche); d = np.array(d, float) / np.linalg.norm(d); p, nn = points(k, 2.5, 6000); c = np.array(k.bounding_box()).reshape(2, 3); C = c.mean(0); f = E.champ(C, np.minimum((c[1] - c[0]) / 2 + 160, 300), hors)
    r = M.rayon('index'); ok = (f(p + nn * (r + .3)) > r - .8) & ((p + nn * r)[:, 2] > r) & (nn @ d < np.sin(np.arctan(mu)))
    g = k.to_mesh(); t = trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=False); T_ = Etat.__new__(Etat)
    i0, V = _occ(k); lo = i0 - 12; W = np.zeros(np.array(V.shape) + 24, bool); W[12:-12, 12:-12, 12:-12] = V; me = Champ2(W, lo); ok &= me(p + nn * (r + .3)) > r - 1.5
    I = np.where(ok)[0]; res = dict(ok=False, surface=round(ok.mean() * t.area), essais=0)
    if len(I) < 2: return res
    rng = rng or np.random.default_rng(2); I = rng.permutation(I)[:700]; a, b = p[I], nn[I]; u = a[None] - a[:, None]; l = np.linalg.norm(u, axis=-1) + 1e-9; u = u / l[..., None]; cone = np.cos(np.arctan(mu + .15)); S = (np.einsum('id,ijd->ij', b, u) < -cone) & (np.einsum('jd,ijd->ij', b, u) > cone) & (l > 1.) & (l < large)
    J = np.argwhere(S)
    if not len(J): return res
    mil = (a[J[:, 0]] + a[J[:, 1]]) / 2; bras = np.linalg.norm(np.cross(mil - np.array(t.center_mass if t.is_volume else C), d), axis=1); sc = bras + .25 * abs(l[J[:, 0], J[:, 1]] - 35) + rng.random(len(J)) * 6 + 20 * abs((b[J[:, 0]] @ d)); o = np.argsort(sc); choix = []
    for j in o:
        if all(np.linalg.norm(mil[j] - mil[x]) > 12 or abs(u[J[j][0], J[j][1]] @ u[J[x][0], J[x][1]]) < .7 for x in choix): choix.append(j)
        if len(choix) >= n: break
    best = None; cd = coude(np.eye(3), np.zeros(3))
    for j in choix:
        for x, y in (J[j], J[j][::-1]):
            P = Prise(M, [('pouce', a[x], b[x]), ('index' if l[x, y] < 60 else 'majeur', a[y], b[y])], [f, table, lambda q: f(q + d * 12)], [me], jeu=1., coude=cd); Q, F = P.resoudre(autour(P, rng, 10, 16), 30); res['essais'] += 1
            for q in Q[:3]:
                bl = P.bilan(q)
                if best is None or (not bon(bl), F[0]) < best[:2]: best = (not bon(bl), F[0], q, bl, a[x], a[y])
                if bon(bl): break
            if not best[0]: break
        if not best[0]: break
    return {**res, 'ok': not best[0], 'q': best[2], 'bilan': best[3], 'pouce': best[4], 'doigt': best[5], 'ecart': float(np.linalg.norm(best[4] - best[5])), 'R': np.eye(3), 'o': np.zeros(3), 'taille': taille, 'gauche': gauche}
def deux_mains(E, mob, d, hors=(), course=160):
    """big or heavy part: room for a flat hand (85 x 28 x 60 mm under the edge) on two opposite sides, all along the way out"""
    k = _solide(E, mob); h = set(_noms(mob)) | set(TAB(hors)); b = np.array(k.bounding_box()).reshape(2, 3); c = b.mean(0); d = np.array(d, float); R = {}
    for ax in (0, 1):
        if abs(d[ax]) > .7: continue
        o = 1 - ax if abs(d[2]) > .7 else 2
        for sg in (0, 1):
            best = None
            for u in np.linspace(b[0][o] + 42, b[1][o] - 42, 5) if b[1][o] - b[0][o] > 95 else [c[o]]:
                s = np.zeros(3); s[ax] = 28; s[o] = 85; w = 3 - ax - o; s[w] = min(b[1][w] - b[0][w], 60) if w != 2 else 45; p = c.copy(); p[ax] = b[sg][ax] + (14 if sg else -14); p[o] = u; p[2] = max(b[0][2] + 22, 24) if w == 2 else p[2]; q = m3.Manifold.cube(list(s), True).translate(p); H_ = {}
                for t in (0, 15, 40, 90, course):
                    for n, v in heurte(E, q.translate(d * t), h, 8.).items(): H_[n] = max(H_.get(n, 0), v)
                if best is None or sum(H_.values()) < sum(best.values()): best = H_
                if not H_: break
            R['XY'[ax] + '-+'[sg]] = best
    ok = [a for a in 'XY' if R.get(a + '-') == {} and R.get(a + '+') == {}]; return dict(ok=bool(ok), faces=ok, gene=R)
_TR = None
def traces():
    """centre lines of the base sheaths: {name: (points, diameter)}"""
    global _TR
    if _TR is None: _TR = pickle.load(open(os.path.join(C0.PROJ.rstrip('/'), '..', 'geo.pkl'), 'rb'))['TR']
    return _TR
# ---------------------------------------------------------------- sheaths in channels
def axe_gaine(k, pas=4.):
    """centre line of a tube given as a solid: levels of distance along its surface"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
    g = k.to_mesh(); t = trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=False); e = t.edges_unique; w = t.edges_unique_length; n = len(t.vertices); G = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); a = np.nanargmax(np.where(np.isfinite(x := dijkstra(G, indices=0)), x, -1)); x = dijkstra(G, indices=a); x[~np.isfinite(x)] = -1
    P = np.array([t.vertices[(x >= s) & (x < s + pas)].mean(0) for s in np.arange(0, x.max() - pas / 2, pas) if ((x >= s) & (x < s + pas)).sum() > 3]); d = np.array([np.linalg.norm(t.vertices[(x >= s) & (x < s + pas)] - t.vertices[(x >= s) & (x < s + pas)].mean(0), axis=1).max() for s in np.arange(0, x.max() - pas / 2, pas) if ((x >= s) & (x < s + pas)).sum() > 3]); return P, float(2 * np.median(d) if len(d) else 0)
def fiche(p, d, large=10., epais=6., long=14., travers=None):
    """a plug body as a solid to grasp: p centre of its outer end, d way out, 'travers' direction of its width"""
    d = np.array(d, float) / np.linalg.norm(d); t = np.array(travers if travers is not None else ([0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]), float); t = t - d * (t @ d); t /= np.linalg.norm(t); return m3.Manifold.cube([large, epais, long], True).transform(np.c_[t, np.cross(d, t), d, np.array(p, float) - d * long / 2])
def goulotte(E, k, hors=(), doigt=8.5, L=70, axe=None):
    """k: solid of one sheath. For every 4 mm: is there a side by which it drops in, and room for a fingertip behind it"""
    P, D = axe if axe is not None else axe_gaine(k); R = []; r = D / 2
    if axe is not None: l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, l[-1], max(int(l[-1] / 4), 2) + 1); P = np.stack([np.interp(u, l, P[:, j]) for j in range(3)], 1)
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t) + 1e-9; f = E.champ(np.round(P.mean(0), 0), np.ptp(P, 0) / 2 + 110, hors); y = np.cross(t, [0, 0, 1.] if abs(t[2]) < .9 else [1., 0, 0]); y /= np.linalg.norm(y); z = np.cross(t, y); a = np.arange(16) * np.pi / 8; U = np.cos(a)[:, None] * y + np.sin(a)[:, None] * z
        s0 = float(f(p[None])[0]); s = np.arange(4, L + 1, 4.); Q = p + U[:, None] * s[None, :, None]; ouvert = (f(Q) > min(r - .7, s0 - .3)).all(1); pousse_ = ouvert & (f(p + U * (r + doigt)) > doigt - 1.5) & (f(p + U * (r + doigt + 25)) > doigt - 1.); R.append((p, s0, U[ouvert], U[pousse_]))
    o = np.array([len(x[2]) > 0 for x in R]); q = np.array([len(x[3]) > 0 for x in R]); pas = np.linalg.norm(np.diff(P, axis=0), axis=1).mean() if len(P) > 1 else 0
    tun = [(int(l[0]), int(l[-1])) for g, l in ((g, list(l)) for g, l in itertools.groupby(range(len(o)), key=lambda i: o[i])) if not g]; return dict(longueur=round(pas * len(P)), diametre=round(D, 1), ouvert=round(100 * o.mean()), doigt=round(100 * q.mean()), tunnels=[(round((b - a + 1) * pas), P[a].round().astype(int).tolist(), P[b].round().astype(int).tolist()) for a, b in tun], axe=P, o=o, q=q, serre=float(min(x[1] for x in R) - r))
# ---------------------------------------------------------------- pictures
AL = ['#e8c07d', '#9ec5e8', '#b7dba1', '#e6a4a4', '#c7b3e5', '#8fd3c8', '#f0d48a', '#d8b4a0']
def _pv(k): import pyvista as pv; g = k.to_mesh(); f = np.array(g.tri_verts); return pv.PolyData(np.array(g.vert_properties)[:, :3].astype(float), np.c_[np.full(len(f), 3), f].ravel())
def outil_solide(v, outil): L, m, r = OUTILS[outil]; return cyl(v.p, -v.d, L, 2), cyl(v.p - v.d * L, -v.d, m, r, 8)
def image(E, fichier, mob=(), ecart=(0, 0, 0), vis=(), outil=None, mains=(), vue=(1, -1, .6), centre=None, zoom=None, hors=(), taille=(900, 700), fond=1., fleche=None):
    """mob drawn in orange, moved by ecart; vis in red; mains: results of geste_vis or saisir"""
    import pyvista as pv; pv.OFF_SCREEN = True; p = pv.Plotter(window_size=taille, off_screen=True); p.background_color = 'white'; noms = set(_noms(mob)); hors = set(TAB(hors))
    for i, n in enumerate(E.n):
        if n in noms or n in hors: continue
        t = (C0.P / f'{C0.uses[nu(n)][0]}.txt').read_text(); c = '#c81e1e' if est_vis(n) else '#2450c0' if est_souple(n) else AL[i % 8] if '"PETG"' in t else '#8a9099'; p.add_mesh(_pv(E.sol(n)), color=c, opacity=fond, ambient=.2)
    if isinstance(mob, m3.Manifold): p.add_mesh(_pv(mob.translate(ecart)), color='#f2700c')
    else: [p.add_mesh(_pv(E.sol(n).translate(ecart)), color='#f2700c', ambient=.2) for n in noms]
    for v in vis:
        p.add_mesh(_pv(v.k), color='#e00000')
        if outil: a, b = outil_solide(v, outil); p.add_mesh(_pv(a), color='#8a9099'); p.add_mesh(_pv(b), color='#1f6fd6')
    for g in mains: v_, f_ = peau(Main(g['taille'], g['gauche']), g['q'], 2.6); f_ = np.asarray(f_); p.add_mesh(pv.PolyData(v_ @ g['R'] + g['o'], np.c_[np.full(len(f_), 3), f_].ravel()), color='#e3b495', smooth_shading=True)
    if fleche is not None: a, b = np.array(fleche[0], float), np.array(fleche[1], float); p.add_mesh(pv.Arrow(a, b - a, scale=float(np.linalg.norm(b - a)), tip_radius=.08, shaft_radius=.03), color='#2b8a3e')
    d = np.array(vue, float); d /= np.linalg.norm(d); c = np.array(centre if centre is not None else np.mean(p.bounds.reshape(3, 2) if hasattr(p.bounds, 'reshape') else np.array(p.bounds).reshape(3, 2), 1), float); p.camera.focal_point = c; p.camera.position = c + d * 3000; p.camera.up = (0, 0, 1) if abs(d[2]) < .98 else (1, 0, 0); p.enable_parallel_projection()
    if zoom: p.camera.parallel_scale = zoom
    else: p.reset_camera(); p.camera.zoom(1.2)
    p.screenshot(fichier); p.close()
