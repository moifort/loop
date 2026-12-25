"""Modèle thermique 3D du socle, sans ventilateur.

Solides qui conduisent : tôles maillées en volumes finis (plaque, lest, équerres, flancs, coque, housse, sol).
Composants : un nœud chacun, posé sur une tôle par une interface (sec, pad, pate) ou laissé dans l'air (aucun).
Air intérieur : trois zones (AR X < -112, C, AV X > 112), chacune avec un nœud d'air et un nœud de rayonnement.
Convection naturelle (Churchill-Chu vertical, plaque chaude vers le haut, vers le bas), rayonnement en T^4, tirage par les ouvertures.

  run.sh modele.py --cas C --puissance 15 --ambiante 30
  run.sh modele.py --cas E --watts '{"calculateur":7,"convertisseur":3,"roues":4,"carte":2,"lidar":1.15}' --ambiante 35
  run.sh modele.py --cas C --json reglages.json --carte plaque.png
  run.sh modele.py --cas C --puissance 15 --pointe 60 --ambiante 30        (transitoire)
  run.sh modele.py --liste                                                (tous les réglages et leurs valeurs)
Unités : mm pour la géométrie d'entrée, W, °C, SI à l'intérieur.
"""
import argparse, copy, json, sys, time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

SIG = 5.670e-8; G0 = 9.81; K0 = 273.15

# conductivité W/mK, rho*cp J/m3K
MAT = {'alu6082': (170., 2.43e6), 'alu5083': (120., 2.39e6), 'alu5754': (135., 2.42e6), 'acier': (50., 3.85e6), 'alu1050': (222., 2.44e6),
       'petg': (0.20, 1.52e6), 'lin': (0.06, 0.6e6), 'cuivre': (390., 3.45e6),
       'caloducs': (5000., 3.45e6)}     # tôle fictive presque isotherme : borne haute de ce que des caloducs peuvent apporter
# émissivités usuelles (tables Incropera, valeurs arrondies)
EPS = {'alu_brut': 0.09, 'alu_anodise': 0.84, 'peint': 0.90, 'acier_brut': 0.30, 'petg': 0.90, 'lin': 0.90}
# interfaces : W/m2K, résistance surfacique inverse
INTERFACE = {'aucun': 0., 'sec': 2500., 'pad': 6000., 'pate': 30000., 'pate_top': 100000., 'petg6': 33.}

BASE = dict(
    pas=10.,                       # maille en mm
    ambiante=30.,
    watts=dict(calculateur=6.0, convertisseur=5.25, roues=2.25, carte=0.9, lidar=0.6, batterie=0., induction=0.),
    # composants : support, centre (x,y) sur une tôle horizontale ou (x,z) sur une verticale, empreinte, interface, surface d'air propre m2, hauteur m
    composants=dict(
        calculateur=dict(support=None, pos=(102, 98), empreinte=(85, 56), interface='aucun', aire=0.018, haut=0.056, zone='C'),
        convertisseur=dict(support=None, pos=(-150, 0), empreinte=(73, 94), interface='aucun', aire=0.0287, haut=0.045, zone='AR'),
        carte=dict(support=None, pos=(-49, 94), empreinte=(206, 60), interface='aucun', aire=0.025, haut=0.06, zone='C')),
    r_puce=2.7,                    # K/W entre la puce et la semelle du calculateur (empilage BCM2712 + pad 0,5 mm)
    part_puce=0.7,                 # part de la puissance du calculateur qui sort par la puce
    eps_plaque=EPS['alu_brut'], eps_lest=EPS['acier_brut'], eps_equerre=EPS['alu_brut'],
    contact_plaque_lest=500.,      # deux grandes tôles vissées en six points, à sec
    contact_equerre=2500.,
    lest=dict(ep=17., materiau='acier', remplissage=0.96),
    equerres=True,
    batterie_dessous=dict(ecart=2.0, k=0.026, rayonne=True),   # 2 mm d'air entre le lest et la batterie
    batterie_boite=dict(x=(-110, 110), y=(-70, 70), h=75, cp=2000.),        # emprise au sol, hauteur mm, capacité J/K
    flancs=None,                   # dict(ep=2, z=(32,145), x=(-190,190), eps=.84, materiau, contact, ailettes=None)
    enveloppe=None,                # dict(materiau, ep, eps, liee=False, ouies=0 cm2, contact)
    housse=None,                   # dict(ep=.8, ecart=5, eps=.9) posée sur une enveloppe
    dessous='libre',               # libre | jupe (housse jusqu'au sol) | bouche (station)
    h_station=1.0,                 # W/m2K sous la plaque quand le dessous est bouché
    sol='parquet',                 # parquet | carrelage | tapis | mobile (le robot roule : sol toujours frais)
    moteur=dict(aire=.0060, G=None),   # aire libre m2 par servo ; G W/K vers la plaque (None : palier PETG d'origine)
    mur=None,                      # dict(ep, x, z, eps_ext, eps_int, materiau, pattes=[(x0,x1,y0,y1)], contact, carte)
    garde=28., f_lame=0.7,         # lame d'air sous la plaque, part de la convection libre conservée
    f_conv=1.0,                    # facteur global sur toutes les convections (sensibilité)
    f_dedans=1.0,                  # facteur sur la convection des surfaces qui voient l'air intérieur ; 1 = plaque libre, prudent en coffret fermé (voir verifs.py)
    encombrement=0.8,              # part des surfaces du dessus réellement en contact avec l'air
    pos_induction=(0, 0), empreinte_induction=(160, 160),
    immersion_lidar=None,          # part du LiDAR baignée par l'air de la zone arrière
    limites=dict(puce=80., convertisseur=65., batterie=40., lidar=40., metal=51., plastique=60.),
)
REPARTITION = dict(calculateur=.40, convertisseur=.35, roues=.15, reste=.10)


def repartir(total, parts=None):
    p = parts or REPARTITION; r = p['reste'] * total; l = min(1.15, .5 * r)
    return dict(calculateur=p['calculateur'] * total, convertisseur=p['convertisseur'] * total, roues=p['roues'] * total,
                carte=r - l, lidar=l, batterie=0., induction=0.)


def fusion(a, b):
    a = copy.deepcopy(a)
    for k, v in (b or {}).items():
        a[k] = fusion(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) and k not in ('watts',) else copy.deepcopy(v)
    return a


# ---------------------------------------------------------------- corrélations
def air(Tf):
    """film en °C -> k, nu, alpha, Pr, beta"""
    T = Tf + K0
    return 0.0241 * (T / 273.15) ** 0.86, 1.33e-5 * (T / 273.15) ** 1.75, 1.88e-5 * (T / 273.15) ** 1.75, 0.71, 1 / T


def h_vert(dT, Tf, L):
    k, nu, al, Pr, b = air(Tf); Ra = G0 * b * abs(dT) * L ** 3 / (nu * al)
    return k / L * (0.68 + 0.670 * Ra ** .25 / (1 + (0.492 / Pr) ** (9 / 16)) ** (4 / 9))


def h_horiz(dT, Tf, L, haut=True):
    """L = aire / périmètre ; haut : face tournée vers le haut. Une face froide échange comme la face opposée chaude."""
    k, nu, al, Pr, b = air(Tf); Ra = max(G0 * b * abs(dT) * L ** 3 / (nu * al), 1.)
    if haut == (dT >= 0): Nu = 0.54 * Ra ** .25 if Ra < 1e7 else 0.15 * Ra ** (1 / 3)
    else: Nu = 0.52 * Ra ** .2
    return k / L * max(Nu, 1.)


def ailettes(dT, Tf, L, H, s, t, k=200.):
    """gain d'un réseau d'ailettes verticales : W/m2K de convection par m2 de base (Bar-Cohen et Rohsenow)"""
    ka, nu, al, Pr, b = air(Tf); El = max(G0 * b * abs(dT) * s ** 4 / (nu * al * L), 1e-6)
    h = ka / s * (576 / El ** 2 + 2.873 / El ** .5) ** -.5
    m = np.sqrt(2 * h / (k * t)); eta = np.tanh(m * H) / (m * H)
    return h * (2 * H * eta + s) / (s + t)


def eps_ailettes(eps, H, s, t):
    return 1 / (1 + (1 / eps - 1) * (s + t) / (2 * H + s + t))


# ---------------------------------------------------------------- réseau
class Reseau:
    def __init__(s): s.f_dedans = 1.; s.interieur = set(); s.n = 0; s.C = []; s.P = []; s.fixe = {}; s.lin = []; s.ex = []; s.noms = {}

    def noeuds(s, n, C, P=0.):
        i = np.arange(s.n, s.n + n); s.n += n
        s.C.append(np.broadcast_to(C, n).astype(float)); s.P.append(np.broadcast_to(P, n).astype(float)); return i

    def noeud(s, nom, C, P=0.): i = s.noeuds(1, C, P); s.noms[nom] = i[0]; return i[0]

    def impose(s, nom, T): i = s.noeud(nom, 1.); s.fixe[i] = T; return i

    def lien(s, i, j, G):
        i = np.atleast_1d(i); G = np.broadcast_to(G, np.broadcast(i, np.atleast_1d(j)).shape)
        s.lin.append((np.broadcast_to(i, G.shape), np.broadcast_to(j, G.shape), G.astype(float)))

    def conv(s, i, j, A, f, voie=''):
        """f(dT, Tfilm) -> h, calculé sur l'écart moyen de la surface"""
        i = np.atleast_1d(i); s.ex.append(('conv', i, np.broadcast_to(j, i.shape), np.broadcast_to(A, i.shape).astype(float), f, voie))

    def ray(s, i, j, A, eps, voie=''):
        i = np.atleast_1d(i); s.ex.append(('ray', i, np.broadcast_to(j, i.shape), np.broadcast_to(A, i.shape) * eps, None, voie))

    def tirage(s, i, j, f, voie=''):
        s.ex.append(('tir', np.array([i]), np.array([j]), np.array([1.]), f, voie))

    def fin(s):
        s.C = np.concatenate(s.C); s.P = np.concatenate(s.P)
        I = np.concatenate([a.ravel() for a, _, _ in s.lin]); J = np.concatenate([b.ravel() for _, b, _ in s.lin]); G = np.concatenate([g.ravel() for _, _, g in s.lin])
        s.LI, s.LJ, s.LG = I, J, G
        s.EI = np.concatenate([e[1] for e in s.ex]) if s.ex else np.zeros(0, int); s.EJ = np.concatenate([e[2] for e in s.ex]) if s.ex else np.zeros(0, int)
        s.libre = np.ones(s.n, bool)
        for i in s.fixe: s.libre[i] = False
        s.num = np.cumsum(s.libre) - 1

    def g_ech(s, T):
        out = []
        for typ, i, j, A, f, _ in s.ex:
            if typ == 'ray':
                a, b = T[i] + K0, T[j] + K0; out.append(A * SIG * (a * a + b * b) * (a + b))
            elif typ == 'conv':
                w = A.sum() or 1.; d = float((A * (T[i] - T[j])).sum() / w); tf = float((A * (T[i] + T[j])).sum() / w / 2)
                d = np.sign(d or 1) * max(abs(d), .05); out.append(A * f(d, tf) * (s.f_dedans if j[0] in s.interieur else 1.))
            else:
                out.append(np.array([f(max(abs(T[i[0]] - T[j[0]]), .05), T[j[0]])]))
        return np.concatenate(out) if out else np.zeros(0)

    def matrice(s, g):
        I = np.concatenate([s.LI, s.EI]); J = np.concatenate([s.LJ, s.EJ]); G = np.concatenate([s.LG, g])
        return sp.csr_matrix((np.r_[G, G, -G, -G], (np.r_[I, J, I, J], np.r_[I, J, J, I])), (s.n, s.n))

    def permanent(s, T0, tol=2e-3, itmax=60):
        T = np.full(s.n, float(T0) + 5.) if np.isscalar(T0) else T0.copy()
        for i, v in s.fixe.items(): T[i] = v
        L = s.libre; g = s.g_ech(T)
        for it in range(itmax):
            M = s.matrice(g); A = M[L][:, L].tocsc(); b = s.P[L] - M[L][:, ~L] @ T[~L]
            N = T.copy(); N[L] = spl.spsolve(A, b); d = np.abs(N - T).max(); T = N
            gn = s.g_ech(T); g = gn if it < 2 else .5 * (g + gn)
            if d < tol: break
        s.g = g; s.it = it + 1; return T

    def pas_temps(s, T, dt):
        L = s.libre; g = s.g_ech(T); M = s.matrice(g); D = sp.diags(s.C[L] / dt)
        N = T.copy(); N[L] = spl.spsolve((M[L][:, L] + D).tocsc(), s.P[L] + s.C[L] / dt * T[L] - M[L][:, ~L] @ T[~L]); s.g = g; return N

    def voies(s, T):
        """puissance qui sort vers les nœuds imposés, par voie"""
        out = {}; k = 0
        for typ, i, j, A, f, v in s.ex:
            q = s.g[k:k + len(i)] * (T[i] - T[j]); k += len(i); m = np.isin(j, list(s.fixe))
            if m.any(): out[v] = out.get(v, 0.) + float(q[m].sum())
        for a, b, G in s.lin:
            q = G * (T[a] - T[b]); m = np.isin(b, list(s.fixe))
            if m.any(): out['sol'] = out.get('sol', 0.) + float(q[m].sum())
        return out


def recouvre(c, d, a, b):
    """longueur commune de chaque maille (centres c, largeur d) avec [a,b]"""
    return np.clip(np.minimum(c + d / 2, b) - np.maximum(c - d / 2, a), 0, None)


class Tole:
    """tôle maillée : u, v dans le plan (mm), nc couches dans l'épaisseur ; frac = part pleine de chaque maille"""
    def __init__(s, R, nom, u, v, ep, mat, pas, nc=1, frac=None, plein=1.):
        s.nom = nom; nu = max(1, round((u[1] - u[0]) / pas)); nv = max(1, round((v[1] - v[0]) / pas))
        s.du, s.dv = (u[1] - u[0]) / nu, (v[1] - v[0]) / nv; s.u = u[0] + s.du * (np.arange(nu) + .5); s.v = v[0] + s.dv * (np.arange(nv) + .5)
        s.f = np.ones((nu, nv)) if frac is None else frac(s.u, s.v, s.du, s.dv); s.k, rc = MAT[mat]; s.k *= plein; s.ep = ep / 1e3; s.nc = nc; e = s.ep / nc
        s.f = np.where(s.f > .02, s.f, 0.); s.m = s.f > 0; s.id = np.full((nc, nu, nv), -1); dA = s.du * s.dv * 1e-6; s.A = s.f * dA
        for c in range(nc): s.id[c][s.m] = R.noeuds(int(s.m.sum()), (s.A * e * rc * plein)[s.m])
        for c in range(nc):
            i = s.id[c]
            for a, b, fa, fb, g in ((i[:-1], i[1:], s.f[:-1], s.f[1:], s.dv / s.du), (i[:, :-1], i[:, 1:], s.f[:, :-1], s.f[:, 1:], s.du / s.dv)):
                m = (a >= 0) & (b >= 0); R.lien(a[m], b[m], s.k * e * g * np.minimum(fa, fb)[m])
            if c: R.lien(s.id[c - 1][s.m], i[s.m], s.k / e * s.A[s.m])
        s.half = 2 * s.k / e       # W/m2K entre le centre de la couche et la face

    def rect(s, x, y):
        """aire de chaque maille couverte par un rectangle, m2"""
        return np.minimum(np.outer(recouvre(s.u, s.du, *x), recouvre(s.v, s.dv, *y)) * 1e-6, s.A)

    @property
    def bas(s): return s.id[0]
    @property
    def haut(s): return s.id[-1]


def f_plaque(u, v, du, dv):
    a = np.outer(recouvre(u, du, -195, 195), recouvre(v, dv, -130, 130)); b = np.outer(recouvre(u, du, -296, 296), recouvre(v, dv, -80, 80))
    c = np.outer(recouvre(u, du, -195, 195), recouvre(v, dv, -80, 80)); return (a + b - c) / (du * dv)


def f_lest(u, v, du, dv):
    """contour réel : couloir des nappes à droite (Y -107..-84), ouvert sauf entre X -45 et 5, et quatre coins"""
    r = lambda x0, x1, y0, y1: np.outer(recouvre(u, du, x0, x1), recouvre(v, dv, y0, y1))
    a = r(-188, 188, -123, 119) - r(-188, -45, -107, -84) - r(5, 188, -107, -84)
    for x in ((-188, -180), (180, 188)): a = a - r(*x, -123, -114) - r(*x, 114, 119)
    return np.clip(a / (du * dv), 0, 1)


def f_equerre(u, v, du, dv):
    from matplotlib.path import Path
    P = Path([[113, 49], [191, 49], [191, 110], [186, 232], [175, 244], [160, 244], [118, 222], [110, 208], [113, 150]]); n = 5
    o = (np.arange(n) + .5) / n - .5; U = (u[:, None] + o * du).ravel(); V = (v[:, None] + o * dv).ravel()
    q = np.array(np.meshgrid(U, V, indexing='ij')).reshape(2, -1).T; m = P.contains_points(q) & ~((abs(q[:, 0] - 152.5) < 14.5) & (abs(q[:, 1] - 104.5) < 47.5))
    return m.reshape(len(u), n, len(v), n).mean((1, 3))


SOL = {'parquet': .15, 'carrelage': 1.2, 'tapis': .10}
ZONES = {'AR': (-325, -112), 'C': (-112, 112), 'AV': (112, 325)}


class Socle:
    def __init__(s, reglages=None):
        c = s.c = fusion(BASE, reglages); R = s.R = Reseau(); p = c['pas']; fc = c['f_conv']; enc = c['encombrement']; W = c['watts']
        amb = s.amb = R.impose('ambiante', c['ambiante']); env = c['enveloppe']; s.touche = []
        # --- zones d'air et de rayonnement
        s.air = {z: R.noeud(f'air_{z}', 12.) for z in ZONES}; s.ray = {z: R.noeud(f'ray_{z}', 1.) for z in ZONES}; R.f_dedans = c['f_dedans']; R.interieur = set(s.air.values())
        # --- plaque et lest
        pl = s.pl = Tole(R, 'plaque', (-300, 300), (-130, 130), 4, 'alu6082', p, 1, f_plaque)
        le = s.le = Tole(R, 'lest', (-188, 188), (-123, 119), c['lest']['ep'], c['lest']['materiau'], p, 2, f_lest, c['lest']['remplissage']) if c['lest'] else None
        s.tole = {'plaque': pl}
        cache_pl = np.zeros_like(pl.A)
        if le:
            s.tole['lest'] = le
            hc = 1 / (1 / c['contact_plaque_lest'] + 1 / pl.half + 1 / le.half)
            for i, u in enumerate(pl.u):
                for j, v in enumerate(pl.v):
                    if pl.id[0][i, j] < 0: continue
                    q = le.rect((u - pl.du / 2, u + pl.du / 2), (v - pl.dv / 2, v + pl.dv / 2)); a, b = np.nonzero(q)
                    cache_pl[i, j] = min(q.sum(), pl.A[i, j])
                    if len(a): R.lien(np.full(len(a), pl.haut[i, j]), le.bas[a, b], hc * q[a, b])
        # --- équerres du pied, verticales
        s.eq = {}
        if c['equerres']:
            for n, y in (('equerre_g', 59), ('equerre_d', -59)):
                e = Tole(R, n, (110, 191), (49, 244), 4, 'alu5083', p, 1, f_equerre); s.eq[n] = e; s.tole[n] = e; sup = le or pl
                q = sup.rect((113, 191), (57, 84) if y > 0 else (-84, -57)); m = q > 0; lig = e.id[0][:, 0]; lig = lig[lig >= 0]
                g = c['contact_equerre'] * q[m]; pied = R.noeud(f'pied_{n}', 60.); R.lien(sup.haut[m], pied, g)
                R.lien(lig, pied, e.k * e.ep * e.du / (e.dv / 2 + 25))
        # --- flancs alu
        fl = c['flancs']; s.fl = {}
        if fl is not None:
            fl = {**dict(ep=2., z=(32, 145), x=(-190, 190), eps=EPS['alu_anodise'], eps_int=None, materiau='alu5754', contact=2500., aile=20., ailettes=None), **fl}
            for n, y in (('flanc_g', 1), ('flanc_d', -1)):
                t = Tole(R, n, fl['x'], fl['z'], fl['ep'], fl['materiau'], p); s.fl[n] = t; s.tole[n] = t
                s.bord(t, pl, y, fl['contact'] * fl['aile'] / 1e3)
        # --- enveloppe (coque ou housse seule) : dessus, deux côtés, avant, arrière
        s.env = {}
        if env is not None:
            env = {**dict(materiau='petg', ep=2.4, eps=.9, eps_int=None, liee=False, ouies=0., contact=2500., aile=20.), **env}
            for n, u, v in (('dessus', (-325, 325), (-135, 135)), ('cote_g', (-325, 325), (24, 147)), ('cote_d', (-325, 325), (24, 147)), ('avant', (-135, 135), (24, 147)), ('arriere', (-135, 135), (24, 147))):
                s.env[n] = Tole(R, 'env_' + n, u, v, env['ep'], env['materiau'], p); s.tole['env_' + n] = s.env[n]
            E = s.env; d = E['dessus']; ge = lambda a, b, w: a.k * a.ep * w / ((a.dv if a is not d else p) / 2 + p / 2)
            R.lien(d.id[0][:, -1], E['cote_g'].id[0][:, -1], ge(d, d, d.du)); R.lien(d.id[0][:, 0], E['cote_d'].id[0][:, -1], ge(d, d, d.du))
            R.lien(d.id[0][-1], E['avant'].id[0][:, -1], ge(d, d, d.dv)); R.lien(d.id[0][0], E['arriere'].id[0][:, -1], ge(d, d, d.dv))
            nz = E['cote_g'].id.shape[2]
            for a, k in ((E['avant'], -1), (E['arriere'], 0)):
                for b, m in ((E['cote_g'], -1), (E['cote_d'], 0)): R.lien(a.id[0][m], b.id[0][k], ge(d, d, a.dv) * np.ones(nz))
            if env['liee']:
                for n, y in (('cote_g', 1), ('cote_d', -1)): s.bord(E[n], pl, y, env['contact'] * env['aile'] / 1e3)
        s.envc = env; s.flc = fl
        mu = c['mur']; s.mur = None
        if mu:
            mu = s.murc = {**dict(ep=4., x=(-182, 116), z=(49, 126), eps_ext=.9, eps_int=.1, materiau='alu5754', contact=2500., pattes=[(-182, -154, -84, -58), (-43, 3, -123, -85), (48, 112, -123, -107)], rpli=.25), **mu}
            trous = mu.get('trous', ())      # openings (x0, x1, z0, z1) cut in the wall
            plein = lambda u, v, du, dv: np.clip(1 - sum(np.outer(recouvre(u, du, *q[:2]), recouvre(v, dv, *q[2:])) for q in trous) / (du * dv), 0, 1)
            t = s.mur = Tole(R, 'mur', mu['x'], mu['z'], mu['ep'], mu['materiau'], p, frac=plein if trous else None); s.tole['mur'] = t
            for x0, x1, y0, y1 in mu['pattes']:
                q = le.rect((x0, x1), (y0, y1)); m = q > 0; g = mu['contact'] * q[m]; pied = R.noeud(f'patte_{x0}', 60.); R.lien(le.haut[m], pied, g)
                w = recouvre(t.u, t.du, x0, x1); lig = t.id[0][:, 0]; k = w > 0; R.lien(lig[k], np.full(k.sum(), pied), t.k * t.ep * w[k] / (t.dv / 2 + 25))
        # --- composants
        s.comp = {}; cache = {k: np.zeros_like(t.A) for k, t in s.tole.items()}; libre_comp = {}
        for n, o in c['composants'].items():
            m = {'calculateur': 150., 'convertisseur': 250., 'carte': 230.}.get(n, 100.); i = s.comp[n] = R.noeud(n, m / 1e3 * 900, W.get(n, 0.)); h = INTERFACE[o['interface']]; aire = o['aire']
            if o['support'] and h:
                t = s.tole[o['support']]; (x, y), (a, b) = o['pos'], o['empreinte']; q = t.rect((x - a / 2, x + a / 2), (y - b / 2, y + b / 2)); k = q > 0
                couv = q.sum() / (a * b * 1e-6)
                if couv < .8: print(f"  ! {n} déborde de {o['support']} : {couv:.0%} de l'empreinte porte", file=sys.stderr)
                R.lien(t.haut[k], i, q[k] / (1 / h + 1 / t.half)); cache[o['support']] += q; aire = max(aire - a * b * 1e-6, .3 * aire)
            libre_comp[n] = aire
            z = o['zone'] if not o['support'] else next(z for z, (a, b) in ZONES.items() if a <= o['pos'][0] < b)
            z = s.zone_ext(z); L = o['haut']; R.conv(i, s.air[z], aire * enc, lambda d, f, L=L: fc * h_vert(d, f, L), 'composants'); R.ray(i, s.ray[z], aire * enc, .85, 'composants')
        s.mot = []
        for k, (x, y) in enumerate(((250, 37), (-250, 37), (250, -37), (-250, -37))):
            z = 'AV' if x > 0 else 'AR'; i = R.noeud(f'moteur_{k}', 55e-3 * 700, W.get('roues', 0.) / 4); s.mot.append(i)
            am = c['moteur']['aire']; R.conv(i, s.air[z], am, lambda d, f: fc * h_vert(d, f, .035)); R.ray(i, s.ray[z], am, .9)
            q = pl.rect((x - 22, x + 22), (y - 12, y + 12)); m = q > 0; R.lien(pl.haut[m], i, (40. * q[m]) if c['moteur']['G'] is None else c['moteur']['G'] * q[m] / q[m].sum())
        # --- batterie
        b = s.bat = R.noeud('batterie', c['batterie_boite']['cp'], W.get('batterie', 0.)); sup = le or pl; o_ = c['batterie_boite']; q = sup.rect(o_['x'], o_['y']); m = q > 0; lx, ly, lh = (o_['x'][1] - o_['x'][0]) / 1e3, (o_['y'][1] - o_['y'][0]) / 1e3, o_['h'] / 1e3; cote, dessus = 2 * (lx + ly) * lh, lx * ly; cache[sup.nom] += q; B = c['batterie_dessous']
        R.lien(sup.haut[m], b, B['k'] / (B['ecart'] / 1e3) * q[m])
        if B['rayonne']: R.ray(sup.haut[m], b, q[m], 1 / (1 / c['eps_lest'] + 1 / .9 - 1))
        R.conv(b, s.air['C'], cote, lambda d, f: fc * h_vert(d, f, lh)); R.conv(b, s.air['C'], dessus, lambda d, f: fc * h_horiz(d, f, .035)); R.ray(b, s.ray['C'], cote + dessus, .9)
        # --- dessus de la plaque et du lest, tranches
        for t, eps, vu in ((pl, c['eps_plaque'], cache_pl), (le, c['eps_lest'], 0.)):
            if t is None: continue
            A = np.clip(t.A - vu - cache[t.nom], 0, None) * enc
            for z, (a, d) in ZONES.items():
                m = (A > 0) & (t.u[:, None] >= a) & (t.u[:, None] < d)
                if not m.any(): continue
                ez = eps if z == 'C' else .5 * eps + .45          # le fond des cassettes PETG couvre la moitié du métal
                R.conv(t.haut[m], s.air[z], A[m], lambda d, f: fc * h_horiz(d, f, .05)); R.ray(t.haut[m], s.ray[z], A[m], ez)
            ep = t.ep
            for i, w in ((t.id[-1][:, 0], t.du), (t.id[-1][:, -1], t.du), (t.id[-1][0], t.dv), (t.id[-1][-1], t.dv)):
                i = i[i >= 0]; dedans = bool(env or fl); a = s.air['C'] if dedans else amb; r = s.ray['C'] if dedans else amb
                R.conv(i, a, ep * w / 1e3, lambda d, f, L=max(ep, .02): fc * h_vert(d, f, L), 'tranches'); R.ray(i, r, ep * w / 1e3, eps, 'tranches')
        # --- équerres : une face libre, l'autre à 30 % contre le S ; au-dessus de Z 147 elles sont dehors
        for t in s.eq.values():
            zz = np.broadcast_to(t.v, t.A.shape); hors = (zz > (147 if env else 126)) & t.m; ded = t.m & ~hors; cc = np.clip(t.A - cache[t.nom], 0, None) * 1.3 * enc
            for m, a, r in ((hors, amb, amb), (ded, s.air[s.zone_ext('AV')], s.ray[s.zone_ext('AV')])):
                R.conv(t.haut[m], a, cc[m], lambda d, f: fc * h_vert(d, f, .10), 'équerres'); R.ray(t.haut[m], r, cc[m], c['eps_equerre'], 'équerres')
        if s.mur is not None:
            t = s.mur; mu = s.murc; m = t.m; L = (mu['z'][1] - mu['z'][0]) / 1e3; aa = np.clip(t.A - cache['mur'], 0, None) * enc
            a, r_ = (s.air['C'], s.ray['C']) if env else (amb, amb)
            R.conv(t.haut[m], a, aa[m], lambda d, f: fc * h_vert(d, f, L), 'mur'); R.ray(t.haut[m], r_, aa[m], mu['eps_ext'], 'mur')
            R.conv(t.haut[m], s.air['C'], t.A[m] * enc, lambda d, f: fc * h_vert(d, f, L)); R.ray(t.haut[m], s.bat, t.A[m] * enc, 1 / (1 / mu['eps_int'] + 1 / .9 - 1))
        # --- flancs
        for t in s.fl.values():
            L = t.ep and (fl['z'][1] - fl['z'][0]) / 1e3; Ai = np.clip(t.A - cache[t.nom], 0, None); m = t.m; F = fl['ailettes']
            f = (lambda d, tf, L=L: fc * h_vert(d, tf, L)) if not F else (lambda d, tf, L=L: fc * ailettes(d, tf, L, F['h'] / 1e3, F['pas'] / 1e3 - F['ep'] / 1e3, F['ep'] / 1e3))
            ee = fl['eps'] if not F else eps_ailettes(fl['eps'], F['h'] / 1e3, (F['pas'] - F['ep']) / 1e3, F['ep'] / 1e3)
            if env:
                R.conv(t.haut[m], s.air['C'], t.A[m], f, 'flancs'); R.ray(t.haut[m], s.ray['C'], t.A[m], ee, 'flancs')
            else: R.conv(t.haut[m], amb, t.A[m], f, 'flancs dehors'); R.ray(t.haut[m], amb, t.A[m], ee, 'flancs dehors')
            R.conv(t.haut[m], s.air['C'], Ai[m] * enc, lambda d, tf, L=L: fc * h_vert(d, tf, L)); R.ray(t.haut[m], s.ray['C'], Ai[m] * enc, fl['eps_int'] or fl['eps'])
        # --- enveloppe et ouvertures
        ouv = lambda A, H: (lambda d, Ta: fc * 1.16 * 1007 * .6 * A * np.sqrt(2 * G0 * H * d / (Ta + K0)))
        if env:
            H = None if c['housse'] is None else {**dict(ep=.8, ecart=5., eps=.9), **c['housse']}; s.hou = {}
            for n, t in s.env.items():
                m = t.m; hz = n == 'dessus'; Ai = np.clip(t.A - cache[t.nom], 0, None)
                f = (lambda d, tf: fc * h_horiz(d, tf, .095)) if hz else (lambda d, tf: fc * h_vert(d, tf, .123))
                g = (lambda d, tf: fc * h_horiz(d, tf, .095, False)) if hz else f; o = t
                if H:       # housse posée sur la coque : lame d'air puis tissu
                    o = Tole(R, 'housse_' + n, (t.u[0] - t.du / 2, t.u[-1] + t.du / 2), (t.v[0] - t.dv / 2, t.v[-1] + t.dv / 2), H['ep'], 'lin', p); s.hou[n] = o; s.tole[o.nom] = o
                    R.lien(t.id[0].ravel(), o.id[0].ravel(), 1 / (H['ecart'] / 1e3 / .026 + H['ep'] / 1e3 / MAT['lin'][0]) * t.A.ravel()); R.ray(t.id[0].ravel(), o.id[0].ravel(), t.A.ravel(), 1 / (1 / env['eps'] + 1 / H['eps'] - 1))
                v = 'enveloppe dessus' if hz else 'enveloppe côtés'; R.conv(o.id[0].ravel(), amb, o.A.ravel(), f, v); R.ray(o.id[0].ravel(), amb, o.A.ravel(), H['eps'] if H else env['eps'], v)
                for z, (a, b) in ZONES.items():
                    if n in ('avant', 'arriere'):
                        if z != ('AV' if n == 'avant' else 'AR'): continue
                        k = m
                    else: k = m & (t.u[:, None] >= a) & (t.u[:, None] < b)
                    R.conv(t.id[0][k], s.air[z], Ai[k], g); R.ray(t.id[0][k], s.ray[z], Ai[k], env['eps_int'] or env['eps'])
            bas = 0.03 if c['dessous'] == 'libre' else .002                      # la plaque ne ferme pas les quatre coins
            for z, part in (('AR', .4), ('C', .2), ('AV', .4)):
                A = env['ouies'] * 1e-4 * part; ab = bas * part; Ae = (1 / (1 / A ** 2 + 1 / ab ** 2) ** .5) if A > 0 else 0.
                R.tirage(s.air[z], amb, ouv(Ae + 3e-4, .10), 'ouïes')
        else:
            cote = 0. if fl else .043; Aray = (cote + .054) * .8; R.ray(s.ray['C'], amb, Aray, 1., 'dedans, rayonnement'); R.tirage(s.air['C'], amb, ouv(.030 if not fl else .018, .10), 'dedans, air')
            for z in ('AR', 'AV'):      # cassettes PETG : paroi de 3 mm et passages de roue
                i = R.noeud(f'cassette_{z}', 300.); R.conv(i, s.air[z], .065, lambda d, f: fc * h_vert(d, f, .09)); R.ray(i, s.ray[z], .065, .9)
                R.conv(i, amb, .065, lambda d, f: fc * h_vert(d, f, .09), 'cassettes'); R.ray(i, amb, .065, .9, 'cassettes'); R.ray(s.ray[z], amb, .035, 1., 'dedans, rayonnement'); R.tirage(s.air[z], amb, ouv(.012, .08), 'dedans, air')
        porte = lambda d, Ta: fc * 1.16 * 1007 * .6 / 3 * .24 * .5 * np.sqrt(G0 * .09 ** 3 * d / (Ta + K0))
        R.tirage(s.air['AR'], s.air['C'], porte); R.tirage(s.air['AV'], s.air['C'], porte)
        for z in ('AR', 'AV'): R.ray(s.ray[z], s.ray['C'], .24 * .09 * .5, 1.)
        # --- dessous : lame d'air et sol, ou station
        m = pl.m; i = pl.bas[m]; A = pl.A[m]; S = pl.A.sum()
        if c['dessous'] == 'bouche': R.lien(i, amb, c['h_station'] * A)
        else:
            if c['sol'] == 'mobile': so = amb
            else:
                k = SOL[c['sol']]; so = R.noeuds(int(m.sum()), .02 * 1.2e6 * A); R.lien(so, amb, k * 4 * np.sqrt(S / np.pi) / S * A)
                if c['dessous'] == 'libre': R.conv(so, amb, A, lambda d, f: 2. * fc, 'sol')
            e = 1 / (1 / c['eps_plaque'] + 1 / .9 - 1); jupe = c['dessous'] == 'jupe'; R.ray(i, so, A * (1. if jupe else .9), e, 'dessous, rayonnement')
            if jupe: R.lien(i, so, .026 / (c['garde'] / 1e3) * A)
            else:
                R.ray(i, amb, A * .1, c['eps_plaque'], 'dessous, rayonnement'); R.conv(i, amb, A, lambda d, f: fc * c['f_lame'] * h_horiz(d, f, .078, False), 'dessous, air')
        if W.get('induction'):
            (x, y), (a, b) = c['pos_induction'], c['empreinte_induction']; q = pl.rect((x - a / 2, x + a / 2), (y - b / 2, y + b / 2)); s.q_ind = (pl.bas[q > 0], q[q > 0] / q.sum())
        R.fin()
        if W.get('induction'): np.add.at(R.P, s.q_ind[0], W['induction'] * s.q_ind[1])
        s.idx_lidar = W.get('lidar', 0.)
        if s.idx_lidar: R.P[s.air['AR']] += .4 * s.idx_lidar        # la base du LiDAR chauffe l'arrière, le reste part dehors
        s.hors_modele = .6 * s.idx_lidar

    def zone_ext(s, z): return z

    def bord(s, t, pl, y, g):
        """soude le bas d'une tôle verticale au bord de la plaque : g en W/mK"""
        R = s.R; j = (np.nonzero(pl.v < 130)[0][-1]) if y > 0 else 0
        for i, u in enumerate(t.u):
            w = recouvre(pl.u, pl.du, u - t.du / 2, u + t.du / 2); w = np.where((pl.id[0][:, j] >= 0) & (abs(pl.u) < 195), w, 0); k = w > 0
            if k.any(): R.lien(pl.id[0][k, j], np.full(k.sum(), t.id[0][i, 0]), 1 / (1 / g + 1 / (2 * t.k * t.ep / (t.dv / 1e3)) + 1 / (2 * pl.k * pl.ep / (pl.dv / 1e3))) * w[k] / 1e3)

    # ------------------------------------------------------------ résultats
    def lire(s, T):
        c = s.c; W = c['watts']; lim = c['limites']; amb = c['ambiante']; r = {}; mx = lambda t: float(T[t.id[t.id >= 0]].max())
        r['semelle'] = float(T[s.comp['calculateur']]); r['puce'] = r['semelle'] + c['r_puce'] * c['part_puce'] * W.get('calculateur', 0.)
        r['convertisseur'] = float(T[s.comp['convertisseur']]); r['batterie'] = float(T[s.bat]); r['moteur'] = float(max(T[s.mot]))
        env = s.envc; zone = float(T[s.air['AR']]); im = c['immersion_lidar']
        if env: d = s.hou.get('dessus') or s.env['dessus']; k = (abs(d.u + 260) < 40); surf = float(T[d.id[0][k]].mean()); im = .6 if im is None else im
        else: surf = float(T[s.R.noms['cassette_AR']]); im = .2 if im is None else im
        r['lidar'] = im * zone + (1 - im) * (amb + .3 * (surf - amb)); r['air_dedans'] = float(T[s.air['C']])
        r['mur'] = mx(s.mur) if s.mur else None; r['plaque'] = mx(s.pl); r['lest'] = mx(s.le) if s.le else None
        met = [('plaque', r['plaque'])]; pla = []
        if env:
            for t in (s.hou or s.env).values(): (pla if s.hou or env['materiau'] in ('petg', 'lin') else met).append((t.nom, mx(t)))
            met += [(n, float(T[t.id[0][:, t.v > 150]][t.m[:, t.v > 150]].max())) for n, t in s.eq.items()]
        else:
            met += [('lest', r['lest'])] if s.le else []; met += [(n, mx(t)) for n, t in {**s.fl, **s.eq, **({'mur': s.mur} if s.mur else {})}.items()]
            met += [('semelle du calculateur', r['semelle']), ('convertisseur', r['convertisseur'])]; pla += [('cassette ' + z, float(T[s.R.noms['cassette_' + z]])) for z in ('AR', 'AV')]
        a = max(met, key=lambda q: q[1]); b = max(pla, key=lambda q: q[1]) if pla else ('', -99)
        r['touche'], r['touche_ou'] = (a[1], a[0]) if a[1] - lim['metal'] > b[1] - lim['plastique'] else (b[1], b[0]); r['_m'], r['_p'] = a[1], b[1]
        r['marges'] = {'puce': lim['puce'] - r['puce'], 'convertisseur': lim['convertisseur'] - r['convertisseur'], 'batterie': lim['batterie'] - r['batterie'],
                       'lidar': lim['lidar'] - r['lidar'], 'toucher': min(lim['metal'] - a[1], lim['plastique'] - b[1])}
        return r

    def permanent(s, T0=None):
        T = s.R.permanent(s.c['ambiante'] if T0 is None else T0); s.T = T; r = s.lire(T); v = s.R.voies(T); r['voies'] = {k: round(x, 2) for k, x in sorted(v.items(), key=lambda q: -q[1]) if abs(x) > .005}
        r['entre'] = float(s.R.P.sum()); r['sort'] = sum(v.values()); r['bilan'] = abs(r['sort'] / r['entre'] - 1) if r['entre'] else 0.; r['noeuds'] = s.R.n; r['iterations'] = s.R.it; return r


# ---------------------------------------------------------------- cas du cahier des charges
def pose(calc=('lest', (-130, 78)), conv=('lest', (-150, 0)), interface='pad'):
    return dict(calculateur=dict(support=calc[0], pos=calc[1], interface=interface), convertisseur=dict(support=conv[0], pos=conv[1], interface=interface))


PEINT = dict(eps_plaque=EPS['alu_anodise'], eps_lest=EPS['peint'], eps_equerre=EPS['alu_anodise'])
CAS = {
    'A': {},
    'B_brut': dict(composants=pose()),
    'B': dict(composants=pose(), **PEINT),
    'C': dict(composants=pose(), flancs={}, **PEINT),
    'D': dict(composants=pose(), enveloppe=dict(materiau='petg', ep=2.4, eps=.9), **PEINT),
    'D_plateaux': dict(enveloppe=dict(materiau='petg', ep=2.4, eps=.9)),
    'D_ouies': dict(composants=pose(), enveloppe=dict(materiau='petg', ep=2.4, eps=.9, ouies=80.), **PEINT),
    'E': dict(composants=pose(), enveloppe=dict(materiau='alu5754', ep=1.5, eps=.9, liee=True), **PEINT),
    'E_brut': dict(composants=pose(), enveloppe=dict(materiau='alu5754', ep=1.5, eps=.09, liee=True)),
    'F_C': dict(composants=pose(), flancs={}, enveloppe=dict(materiau='lin', ep=.8, eps=.9), dessous='jupe', **PEINT),
    'F_C_libre': dict(composants=pose(), flancs={}, enveloppe=dict(materiau='lin', ep=.8, eps=.9), **PEINT),
    'F_E': dict(composants=pose(), enveloppe=dict(materiau='alu5754', ep=1.5, eps=.9, liee=True), housse={}, dessous='jupe', **PEINT),
    'F_E_libre': dict(composants=pose(), enveloppe=dict(materiau='alu5754', ep=1.5, eps=.9, liee=True), housse={}, **PEINT),
    'G_C': dict(composants=pose(), flancs={}, dessous='bouche', **PEINT),
    'G_E': dict(composants=pose(), enveloppe=dict(materiau='alu5754', ep=1.5, eps=.9, liee=True), dessous='bouche', **PEINT),
    'G_F': dict(composants=pose(), flancs={}, enveloppe=dict(materiau='lin', ep=.8, eps=.9), dessous='bouche', **PEINT),
}


def calcule(cas, total=None, ambiante=30., watts=None, **plus):
    o = fusion(fusion(CAS[cas], plus), dict(ambiante=ambiante)); o['watts'] = watts or repartir(total); s = Socle(o); r = s.permanent(); r['socle'] = s; return r


def pmax(cas, ambiante, points=(4, 10, 20, 35), parts=None, **plus):
    """puissance totale au moment où chaque limite est atteinte, par interpolation"""
    M = []
    for q in points: M.append(calcule(cas, None, ambiante, repartir(q, parts), **plus)['marges'])
    out = {}
    for k in M[0]:
        y = np.array([m[k] for m in M]); x = np.array(points, float); b = next((i for i in range(len(y)) if y[i] < 0), None)
        if b == 0: s0 = (y[1] - y[0]) / (x[1] - x[0]); out[k] = max(0., x[0] - y[0] / s0)
        elif b is None: s0 = (y[-1] - y[-2]) / (x[-1] - x[-2]); out[k] = x[-1] - y[-1] / s0 if s0 < 0 else 999.
        else: out[k] = x[b - 1] + (x[b] - x[b - 1]) * y[b - 1] / (y[b - 1] - y[b])
    return out


def pointe(cas, avant, pic, ambiante, duree=4 * 3600, dt=30., **plus):
    """régime établi à `avant` W (0 : froid), puis `pic` W ; rend l'instant où chaque limite tombe"""
    o = fusion(fusion(CAS[cas], plus), dict(ambiante=ambiante)); wa = avant if isinstance(avant, dict) else repartir(avant); wp = pic if isinstance(pic, dict) else repartir(pic)
    s = Socle(fusion(o, dict(watts=wa))); s.permanent(); T = s.T; b = Socle(fusion(o, dict(watts=wp))); temps = {}; tr = []; t = 0.
    while t < duree:
        r = b.lire(T); tr.append((t, r['puce'], r['convertisseur'], r['batterie'], r['lidar'], r['touche']))
        for k, m in r['marges'].items():
            if m < 0 and k not in temps: temps[k] = t
        if len(temps) == len(r['marges']): break
        T = b.R.pas_temps(T, dt); t += dt; dt = min(dt * 1.15, 120.)
    return temps, np.array(tr)


def carte(s, fichier, titre, echelle=None):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    T = s.T; pl = s.pl; Z = np.full(pl.A.shape, np.nan); Z[pl.m] = T[pl.haut[pl.m]]; f, ax = plt.subplots(figsize=(10, 5.2), dpi=100); X, Y = np.meshgrid(pl.u, pl.v, indexing='ij')
    if s.le:
        for i, u in enumerate(pl.u):
            for j, v in enumerate(pl.v):
                a, b = np.argmin(abs(s.le.u - u)), np.argmin(abs(s.le.v - v))
                if abs(u) < 188 and -123 < v < 119 and s.le.m[a, b]: Z[i, j] = T[s.le.haut[a, b]]
    im = ax.pcolormesh(X, Y, np.ma.masked_invalid(Z), cmap='inferno', shading='nearest', **(dict(vmin=echelle[0], vmax=echelle[1]) if echelle else {})); cb = f.colorbar(im, ax=ax, shrink=.75); cb.set_label('Température (°C)')
    def boite(x, y, a, b, t, k): ax.add_patch(Rectangle((x - a / 2, y - b / 2), a, b, fill=False, ec='#39c5e0', lw=1.6)); ax.text(x, y, f'{t}\n{k:.0f} °C', color='white', ha='center', va='center', fontsize=8.5, bbox=dict(fc='#000000a0', ec='none', pad=1.5))
    r = s.lire(T); boite(0, 0, 220, 140, 'Batterie', r['batterie'])
    for n, k in (('calculateur', r['puce']), ('convertisseur', r['convertisseur'])):
        o = s.c['composants'][n]
        if o['support'] in ('lest', 'plaque'): boite(*o['pos'], *o['empreinte'], {'calculateur': 'Calculateur (puce)', 'convertisseur': 'Convertisseur'}[n], k)
        elif not o['support']: x, y = (o['pos'][0], -99) if n == 'calculateur' else o['pos']; boite(x, y, o['empreinte'][0], 27 if n == 'calculateur' else o['empreinte'][1], {'calculateur': 'Calculateur dans l\'air (puce)', 'convertisseur': 'Convertisseur\ndans l\'air'}[n], k)
        else: y = {'flanc_g': 127, 'flanc_d': -127}.get(o['support'], 0); boite(o['pos'][0], y, o['empreinte'][0], 8, {'calculateur': 'Calculateur sur flanc (puce)', 'convertisseur': 'Convertisseur sur flanc'}[n], k)
    ax.text(-260, 0, f"LiDAR (air)\n{r['lidar']:.0f} °C", color='white', ha='center', va='center', fontsize=8.5, bbox=dict(fc='#000000a0', ec='none', pad=1.5))
    ax.set_aspect('equal'); ax.set_xlim(-330, 330); ax.set_ylim(-150, 150); ax.set_xlabel('X, vers l’avant (mm)'); ax.set_ylabel('Y, vers la gauche (mm)'); ax.set_title(titre, fontsize=11); f.tight_layout(); f.savefig(fichier); plt.close(f)


def affiche(r):
    s = r['socle']; m = r['marges']
    print(f"  calculateur : puce {r['puce']:.1f} °C, semelle {r['semelle']:.1f} | convertisseur {r['convertisseur']:.1f} | batterie {r['batterie']:.1f} | air au LiDAR {r['lidar']:.1f} | moteur de roue {r['moteur']:.1f}")
    print(f"  plaque {r['plaque']:.1f} | lest {r['lest'] or 0:.1f} | air dedans {r['air_dedans']:.1f} | plus chaud au toucher {r['touche']:.1f} ({r['touche_ou']})")
    print('  marges : ' + ', '.join(f'{k} {v:+.1f}' for k, v in m.items())); print('  sort par (W) : ' + ', '.join(f'{k} {v}' for k, v in r['voies'].items()))
    print(f"  bilan : entre {r['entre']:.2f} W, sort {r['sort']:.2f} W, écart {r['bilan']:.3%} | {r['noeuds']} nœuds, {r['iterations']} itérations")


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--cas', default='A', choices=list(CAS)); a.add_argument('--puissance', type=float, default=15.); a.add_argument('--watts', help='JSON : watts par composant (calculateur, convertisseur, roues, carte, lidar, batterie, induction)')
    a.add_argument('--ambiante', type=float, default=30.); a.add_argument('--json', help='fichier de réglages, mêmes clés que BASE'); a.add_argument('--reglage', help='JSON en ligne, mêmes clés que BASE'); a.add_argument('--pas', type=float, default=10.)
    a.add_argument('--carte', help='image PNG'); a.add_argument('--pmax', action='store_true'); a.add_argument('--pointe', type=float, help='W, transitoire depuis le régime établi'); a.add_argument('--liste', action='store_true'); a = a.parse_args()
    if a.liste: print(json.dumps(BASE, ensure_ascii=False, indent=1)); print('cas :', ', '.join(CAS)); sys.exit()
    plus = fusion(json.load(open(a.json)) if a.json else {}, json.loads(a.reglage) if a.reglage else {}); plus['pas'] = plus.get('pas', a.pas); amb = plus.pop('ambiante', a.ambiante); w = plus.pop('watts', None) or (json.loads(a.watts) if a.watts else repartir(a.puissance)); t = time.time()
    r = calcule(a.cas, None, amb, w, **plus); print(f"{a.cas} | {sum(w.values()):.1f} W | {amb:.0f} °C"); affiche(r)
    if a.pmax: p = pmax(a.cas, amb, **plus); print('  puissance totale à chaque limite : ' + ', '.join(f'{k} {v:.1f} W' for k, v in sorted(p.items(), key=lambda q: q[1])))
    if a.pointe: tt, _ = pointe(a.cas, w, repartir(a.pointe), amb, **plus); print(f'  pointe de {a.pointe:.0f} W : ' + (', '.join(f'{k} à {v / 60:.0f} min' for k, v in sorted(tt.items(), key=lambda q: q[1])) or 'aucune limite en 4 h'))
    if a.carte: carte(r['socle'], a.carte, f"Dessus de la plaque et du lest, cas {a.cas}, {sum(w.values()):.0f} W, {amb:.0f} °C ambiants")
    print(f'  {time.time() - t:.1f} s')
