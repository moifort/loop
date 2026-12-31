"""3D of the presentation page: ../robot.bin (gzip). From robot/3d-builds/coque/source: ./run.sh ../../../../prototype/source/exporte.py
Every part in the robot frame (mm, z up, rest pose), moved by the matrices of its link. The electronics the page models in detail (js/composants.js)
only leave here their place: `lieux` (matrix of the part's own axes) and `bornes` (one oriented box per terminal). The wires of the base are centre lines.
File: uint32 head length, JSON head, then per part 3 streams of zigzag varints: x, y, z deltas (1/20 mm), then indices (high-water mark)."""
from formes import *
from givre_sort import HAUT, PLI
import gzip, csv
SORTIE = os.path.join(ICI, '../../../../prototype/robot.bin'); N = os.path.join(ICI, '../../../archives/prototype-20261225')
MODELES = ('batterie', 'porte_fusibles', 'relais', 'convertisseur_5v', 'calculateur', 'cartes_servo', 'relais_roues', 'bornes', 'borne_12v', 'bornes_charge', 'bornes_j1', 'bornes_j2', 'bornes_s3', 'resistance_frein', 'diode_frein',
           'prise_charge', 'arret_urgence', 'lidar', 'adaptateur_lidar', 'hub_usb', 'convertisseur_hub', 'carte_bras', 'camera_prise', 'prise_camera', 'circuit_recepteur', 'carte_protection', 'bobine_receptrice')
FILS = ('faisceau_batterie', 'faisceau_charge', 'faisceau_arret', 'faisceau_commande', 'faisceau_roues', 'faisceau_s', 'faisceau_usb', 'cable_usb_roues', 'cable_lidar', 'cable_alim_pi', 'cable_roues_avant', 'cable_roues_arriere')
CLAIR = ('s1_', 's2_', 's3_', 'bras', 'avant_bras', 'couvercle', 'capot_j3', 'capot_j4', 'berceau_batterie', 'platine', 'support_', 'tiroir_g')
ALU = ('chassis', 'equerre', 'mecanisme', 'embase_j3', 'disque_j4', 'ecran'); ACIER = ('lest', 'barre_acier'); INOX = ('vis', 'axes_pied', 'bride', 'butee', 'roulement', 'essieu')
NOIR = ('lien_', 'thermostat', 'fusible', 'sangles', 'gant', 'embase_lidar', 'camera_scene', 'cables_recepteur', 'passe_fil')
BLANC = ('poignet', 'capot_j5', 'paume', 'doigt', 'tiroir_camera', 'colliers', 'pivot', 'moyeu', 'bague', 'cassette', 'palier', 'bac_recepteur', 'cale')
COMP = {'fusible_f1': 'f1', 'fusibles_fils': 'f2f3', 'camera_scene': 'gemini', 'thermostat': 'recepteur', 'cables_recepteur': 'recepteur', **{f'moteur_j{i}': f'j{i}' for i in range(1, 8)}, **{f'moteur_{a}_{b}': 'roues' for a in ('avant', 'arriere') for b in ('gauche', 'droite')}}
def mat(n):
    for m, l in (('clair', CLAIR), ('alu', ALU), ('acier', ACIER), ('inox', INOX), ('noir', NOIR), ('blanc', BLANC)):
        if n.startswith(l): return m
    if n.startswith('plots'): return 'silicone'
    raise SystemExit(f'material of {n}?')
TOL = dict(clair=.13, blanc=.08, inox=.1, alu=.06, acier=.05, noir=.06)
P, G = [], []
def ajoute(nom, m, l, k, tol=.08, **o):
    k = k.simplify(tol) if tol else k; t = tri(k); t.merge_vertices(); f = t.faces.astype(np.int64); u, i = np.unique(f.ravel(), return_index=True); ordre = u[np.argsort(i)]; r = np.full(len(t.vertices), -1); r[ordre] = np.arange(len(ordre))
    G.append((np.round(t.vertices[ordre] * 20).astype(np.int64), r[f].ravel())); P.append(dict(n=nom, m=m, l=l, nv=len(ordre), nf=len(f), **{a: b for a, b in o.items() if b is not None}))
def varint(a):
    a = np.asarray(a, np.int64); a = np.where(a < 0, -2 * a - 1, 2 * a); out = np.zeros((len(a), 4), np.uint8); keep = np.zeros((len(a), 4), bool); v = a.copy()
    for j in range(4): keep[:, j] = (v > 0) | (j == 0); out[:, j] = v & 127; v >>= 7
    assert not v.any(); out[:, :3] |= np.where(keep[:, 1:], 128, 0).astype(np.uint8); return out[keep].tobytes()
def flux(v, f):
    d = np.diff(v, axis=0, prepend=0); m = np.maximum.accumulate(np.r_[-1, f])[:-1] + 1; return b''.join([*(varint(d[:, i]) for i in range(3)), varint(m - f)])
A4 = lambda M: np.round(np.asarray(M)[:3, :4], 5).ravel().tolist()
incline = lambda th: (lambda c, s: np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.]]))(np.cos(np.radians(th)), np.sin(np.radians(th)))
def borne(k):
    """oriented box of a WAGO terminal: x across the ways, y towards the wires, z towards the levers"""
    t = tri(k); O, e = trimesh.bounds.oriented_bounds(t); c = t.triangles_center; a = t.area_faces; n = t.face_normals; R = O[:3, :3]; p = trimesh.transform_points(t.vertices, O); h = int(np.argmin(e))
    def plein(i, s):                                                           # share of the box face really covered
        d = R[i] * s; m = (n @ d > .99) & (np.abs((trimesh.transform_points(c, O)[:, i]) * s - e[i] / 2) < .15); o = [j for j in range(3) if j != i]; return a[m].sum() / (e[o[0]] * e[o[1]])
    z = R[h] * min((1, -1), key=lambda s: plein(h, s)); y = min(((i, s) for i in range(3) if i != h for s in (1, -1)), key=lambda q: plein(*q)); L = e[[i for i in range(3) if i not in (h, y[0])][0]]; y = R[y[0]] * y[1]; x = np.cross(y, z); M = np.eye(4); M[:3, :3] = np.c_[x, y, z]; M[:3, 3] = trimesh.transform_points([[0, 0, 0]], np.linalg.inv(O))[0]
    v = min((2, 3, 5), key=lambda q: abs({2: 13.1, 3: 18.8, 5: 30. if e[h] < 9.8 else 36.7}[q] - L)); return dict(M=A4(M), t=[round(float(L), 1), round(float(sorted(e)[1] if v > 2 else max(e)), 1), round(float(e[h]), 1)], v=v)
def cale(a, b):
    """rigid move of solid a onto solid b, the same servo elsewhere"""
    A, B = tri(a), tri(b); Oa, ea = trimesh.bounds.oriented_bounds(A); Ob, eb = trimesh.bounds.oriented_bounds(B); best = None
    from itertools import permutations, product
    from scipy.spatial import cKDTree
    T = cKDTree(B.vertices)
    for p in permutations(range(3)):
        for s in product((1, -1), repeat=3):
            R = np.zeros((4, 4)); R[3, 3] = 1
            for i in range(3): R[i, p[i]] = s[i]
            if np.linalg.det(R[:3, :3]) < 0 or np.abs(np.asarray(ea)[list(p)] - eb).max() > 8: continue
            for g in product((-.5, 0, .5), repeat=3):                      # the shafts have not the same length: one end or the other agrees
                S = np.eye(4); S[:3, 3] = np.array(g) * (np.asarray(ea)[list(p)] - eb); M = np.linalg.inv(Ob) @ S @ R @ Oa; d = np.median(T.query(trimesh.transform_points(A.vertices, M))[0])
                if best is None or d < best[0]: best = (d, M)
    assert best and best[0] < .5, (ea, eb, best); return best[1]
box3 = lambda x0, x1, y0, y1, z0, z1: m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def lisse(p, n=6, fixe=1):
    p = np.asarray(p, float).copy()
    for _ in range(n): p[fixe:-fixe] = .5 * p[fixe:-fixe] + .25 * (p[fixe - 1:-fixe - 1] + p[fixe + 1:len(p) - fixe + 1])
    return p
def pas(p, d=5.):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, s[-1], max(3, int(s[-1] / d) + 1)); return np.c_[tuple(np.interp(q, s, p[:, i]) for i in range(3))]
R_, N_, B_, J_, O_, U_, V_ = 'rouge', 'noir', 'blanc', 'jaune', 'orange', 'bleu', 'vert'
COUL = dict(C1a=[R_], C1b=[R_], C1c=[N_], C2a=[R_], C2b=[R_], C2c=[R_], C2d=['etain'], C2e=['etain'], C3a=[R_], C3b=[R_], C3c=[R_], C3d=[R_], C3e=[J_], C3f=[R_], C3g=[R_], C3h=[N_], C3i=[N_], C3j=[J_], C4a=[O_], C4b=[O_], C4c=[N_], C5a=[R_, N_, B_], C5b=[U_], C5c=[V_], C5d=[U_], C5e=[N_],
            C6a=[R_], C6b=[N_], C7=['gaine'], C8a=[R_], C8b=[R_], C8c=[N_], C8d=[N_], C9=[N_, R_, B_], C10=[N_, R_, B_], C11a=[R_], C13a=[R_], C11b=[N_], C13b=[N_], C17=['gaine'], C18=['gaine'], C23=['gaine'])
def fils():
    A, D = np.load(f'{N}/agents/08-mecanique/socle-v2/out/fils.npz'), json.load(open(f'{N}/integration/cache/faisceaux/fils.json')); roles = {r['fil']: r['role'] for r in csv.DictReader(open(f'{N}/agents/08-mecanique/socle-v2/cables.csv'), delimiter=';')}; F = []
    import dispo
    monte = dict(C3b=(-116., 0), C3a=(-106., 1), C3d=(-95., 0), C3c=(-85., 1), C1a=(-74., 0), C1b=(-64., 1))      # these six now come down from the fuse holders laid on their shelf
    for n in A.files:
        p = A[n]; h = D[n][0]
        if h == 'faisceau_charge': p = dispo.f_charge(p)
        if h == 'cable_alim_pi': p = dispo.f_pi(p)
        if h == 'cable_lidar': p = dispo.f_lidar(p)
        if n in monte: a, i = monte[n]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; p = lisse(pas(np.vstack([[(dispo.FX, a + dispo.FY, 98), (dispo.FX - 4, a + dispo.FY, 98), (-101, a + 6, 96), (-111 - 3 * i, a + 2, 88), (-112 - 4 * i, a, 77)], p[s > 9]]), 3.), 14)
        F.append(dict(n=n, r=round(D[n][1] / 2, 2), c=COUL[n], role=roles.get(n, ''), p=np.round(pas(p), 1).ravel().tolist()))
    return F
def deux(k, axe):
    """red and black of a slice of cable round a joint, fused where they touch: two tubes side by side, told apart by radius and height"""
    t = tri(k.simplify(.04)); o, d = axe; c = t.triangles_center - o; y = c @ d; r = np.linalg.norm(c - np.outer(y, d), axis=1); q = np.c_[r, y]
    from scipy.cluster.vq import kmeans2
    m, i = kmeans2(q, np.array([[r.min(), y.min()], [r.max(), y.max()]]) if np.ptp(y) < 6 else np.array([[r.mean(), y.min()], [r.mean(), y.max()]]), minit='matrix'); return t, i
if __name__ == '__main__':
    Q = pose(dict(REST)); lieux, bornes = {}, []
    for n in uses:
        l = n if n.startswith('roue_') else lien(n); c = COMP.get(n)
        if n in FILS: continue
        if n in MODELES:
            if not np.allclose(Q0[n], np.eye(4)): lieux[n] = dict(l=l, M=A4(Q0[n]))
            if n.startswith('borne'): bornes += [dict(borne(k), l=l, p=n, i=i) for i, k in enumerate(M_(n, Q0).decompose())]
            continue
        if n.startswith(('cables_', 'gaine')) and n != 'cables_recepteur':
            if n.startswith('gaine'): ajoute(n, 'tresse', l, M_(n, Q0), .1); continue
            for f in sorted(os.listdir(os.environ['PROJ'])):
                g = re.fullmatch(re.escape(n) + r'_(puissance|gaine|bus|usb|autres|fiches|fusible|epissure)\.stl\.txt', f)
                if not g: continue
                k = solid(mesh([f[:-4]]))[0].transform(Q0[n][:3]); q = g.group(1); ajoute(n, dict(puissance='plus', gaine='moins', bus='signal', usb='usb', autres='usb', fiches='fiche', fusible='noir', epissure='noir')[q], l, k, .1, c='f4' if q == 'fusible' else None)
            continue
        k = M_(n, Q0)
        if n.startswith('moteur_j') and n[-1] in '123':
            D = sorted(k.decompose(), key=lambda q: -q.volume()); servo = max(D, key=lambda q: q.bounding_box()[5] - q.bounding_box()[2] if 0 else q.volume()); ref = M_('moteur_j4', Q0)
            servo = min(D[:6], key=lambda q: abs(q.volume() - ref.volume())); M = cale(ref, servo) @ Q0['moteur_j4']; lieux[n] = dict(l=l, M=A4(M)); ajoute(n, 'servo', l, servo, .05, c=c)
            for q in D:
                if q is servo: continue
                b = q.bounding_box(); g = max(b[i + 3] - b[i] for i in range(3)); ajoute(n, 'inox' if g < 26 else 'alu' if g < 56 else 'anneau', l, q, .05, c=c)
            continue
        if n.startswith('moteur'): lieux[n] = dict(l=l, M=A4(Q0[n])); [ajoute(n, 'servo' if i == 0 else 'fiche', l, q, .04, c=c) for i, q in enumerate(sorted(k.decompose(), key=lambda q: -q.volume()))]; continue
        if n.startswith('roue_'):
            for q in sorted(k.decompose(), key=lambda q: -q.volume()): ajoute(n, 'inox' if q.volume() > 9000 else 'galet', l, q, .12)
            continue
        if n == 'sangles': ajoute(n, 'sangle', l, k); continue
        m = mat(n); ajoute(n, m, l, k, .2 if n.startswith('essieu') else TOL.get(m, .08), c=c)
    from page_sort import part
    for n, (l, k) in coques().items():
        f = json.load(open(f'{PIECES}/{n}.json')); s = part((l, tri(k).bounds.mean(0)), n)
        if 'bague' in f: w = arc(f['centre'], *sorted(f['bague']), box(-60, -70, 60, 70)); ajoute(n, 'orange', l, k ^ w, .05, s=s); k = k - w
        ajoute(n, 'blancmat' if f.get('filament') == 'blanc' else 'coque', l, k, .07, s=s)
    Z = np.load(f'{ICI}/../../recharge/station/solides.npz')                              # the charging station, already in the robot frame, its colours by body
    ST = dict(plaque='gris', semelle='silicone', bobine_emettrice='ferrite', boitier_fond='gris', boitier_capot='gris', circuit_emetteur='pcb', carte_coupure='pcbbleu', vis_station='inox', cable_plaque='gaineplate', fils_boitier='noir', pieds='silicone', repere='repere', alimentation='bloc')
    for n, m in ST.items():
        k = man(trimesh.Trimesh(Z[n + '|v'], Z[n + '|f']))
        if n == 'alimentation': k = k - box3(-500, -318, 250, 360, 8, 400)                # no wall in the picture: the cord stays on the floor, its socket goes
        if n in ('plaque', 'boitier_capot', 'boitier_fond', 'semelle', 'vis_station', 'pieds'): ajoute(n, m, 'station', k, 0, c='station'); continue
        for i, q in enumerate(q for q in sorted(k.decompose(), key=lambda q: -q.volume()) if q.bounding_box()[2] < 100):  # the wall socket stays out
            ajoute(f'{n}_{i}', m, 'station', q, 0, c='station', b=[round(x, 1) for x in q.bounding_box()])
    F, L = [], sorted({p['l'] for p in P}); q = dict(PLI); H = {k: HAUT[k] for k in PLI}
    for e in (['j1'], [j for j in PLI if j != 'j1']):                                     # J1 first, the arm still folded: the order that touches nothing (plie.py)
        d = dict(q)
        for t in np.linspace(0, 1, 25)[(1 if F else 0):]: q = {k: d[k] + (H[k] - d[k]) * t if k in e else q[k] for k in q}; X = pose(dict(REST, **q)); F.append([A4(X[l] @ np.linalg.inv(Q0[l])) if l in X and l in Q0 else A4(np.eye(4)) for l in L])
    h = json.dumps(dict(pieces=P, liens=L, poses=F, lieux=lieux, bornes=bornes, fils=fils()), separators=(',', ':')).encode()
    B = [flux(*g) for g in G]; b = np.uint32(len(h)).tobytes() + h + b''.join(B); open(SORTIE, 'wb').write(gzip.compress(b, 9, mtime=0)); r = {}
    for p in P: r[p['m']] = r.get(p['m'], 0) + p['nf']
    print(r, sum(r.values()), 'triangles', len(P), 'pièces', round(os.path.getsize(SORTIE) / 1e6, 2), 'Mo'); print([(b['p'], b['i'], b['t'], b['v']) for b in bornes])
