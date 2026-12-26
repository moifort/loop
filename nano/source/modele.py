"""Nano's CAD project -> loose bodies with crease normals and baked ambient light, for the website.
usage: python modele.py <project folder> <out folder>     then: node alleger.mjs <out folder> ../nano.bin ../nano.json
Reads the 3D Builds project (*.part.txt, main.asm.txt, *.stl.txt); plates drawn in Partdown come from <project>/../pd/*.stl."""
import sys, os, time; PROJ, OUT = sys.argv[1], sys.argv[2]; sys.argv = ['x', PROJ]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
os.makedirs(OUT, exist_ok=True); T0 = time.time(); Q0 = pose(REST)

# ---- names shown on the site, and what each part is made like
def fiche(f):
    t = re.sub(r'(?m)^\s*//off.*\n', '', (P / f'{f}.txt').read_text()); g = lambda r: (re.search(r, t) or [0, None])[1]
    m = re.search(r'\n\s*mass ([\d.]+) (k?g)', t); C = dict(re.findall(r'\n  color (\w+) "(#\w+)"', t))
    return dict(titre=g(r'part "([^"]+)"'), matiere=g(r'material "([^"]+)"'), masse=round(float(m[1]) * (1000 if m[2] == 'kg' else 1), 1) if m else None, achat='\n  bought' in t, coul=g(r'\n  color "(#\w+)"') or '#8f969e', couls=C, imp=re.findall(r'(\w+) = import\("([^"]+)"', t))
FI = {f: fiche(f) for f in MF}

# ---- materials of the site: 0 porcelain plastic, 1 dark plastic and rubber, 2 metal, 3 wire
PORC, GRIS, GRAPH, NOIR, ALU, ACIER, FIL, ROUGE, VERT = '#f3f2ef', '#c6cad0', '#2a2c31', '#17181b', '#c4c8ce', '#868c95', '#ff5a1f', '#e2231a', '#1d4a39'
def habit(u, f, i, m, c, n):
    """(material, colour) of body i of use u"""
    b = f[:-5]; e = m.extents; mat = FI[f]['matiere'] or ''
    if b.startswith(('cable', 'faisceau')): return 3, FIL
    if b.startswith('bornes') or b == 'borne_12v': return 0, FIL
    if b == 'arret_urgence': return 0, ROUGE
    if b in ('calculateur', 'carte_bras', 'cartes_servo', 'adaptateur_lidar', 'relais_roues'): return 1, VERT
    if b == 'sangles': return 1, '#4a4e56'
    if b == 'roue': return (2, ALU) if i == 0 else (1, GRAPH)
    if b.startswith('moteur_j'):                                             # reducer: ring and carrier in steel, planets and sun bright, motor black
        if i == 0: return 1, NOIR
        return 2, (ALU if max(e) < 22 else ACIER)
    if b.startswith('servo'): return 1, NOIR
    if b in ('lidar', 'camera_scene', 'camera_prise', 'batterie', 'porte_fusibles', 'relais', 'convertisseur_5v', 'convertisseur_hub', 'fusibles_fils', 'diode_frein', 'fusible_f1', 'gant_fixe', 'gant_mobile', 'lien_avant', 'lien_arriere', 'prise_camera', 'prise_charge'): return 1, (NOIR if b in ('lidar', 'camera_scene', 'camera_prise') else GRAPH)
    if b == 'plots_moteurs': return 0, GRIS
    if b in ('hub_usb', 'resistance_frein'): return 0, '#e9eaec'
    if mat.startswith(('6', '5754', 'Alu')): return 2, ALU
    if 'steel' in mat or 'stainless' in mat or 'Steel' in mat: return 2, ACIER
    if FI[f]['coul'] in ('#f0b429', '#e0a030'): return 0, GRIS                # inner brackets, yellow in the CAD
    return 0, PORC

def groupe(m, mini):
    """components at least `mini` long are bodies, the rest joins the nearest one"""
    m = m.copy(); m.merge_vertices(digits_vertex=3); s = sorted(m.split(only_watertight=False), key=lambda q: -np.prod(q.extents + .1)); G = [[q] for q in s if q.extents.max() >= mini] or [[s[0]]]
    B = [g[0].bounds for g in G]
    for q in s:
        if any(q is g[0] for g in G): continue
        c = q.bounds.mean(0); d = [np.linalg.norm(np.maximum(np.maximum(b[0] - c, c - b[1]), 0)) + 1e-4 * np.linalg.norm(b[1] - b[0]) for b in B]; G[int(np.argmin(d))].append(q)
    return [trimesh.util.concatenate(g) if len(g) > 1 else g[0] for g in G]
def contenu(m):
    """bodies = components, a component inside the box of a bigger one joins it (screws and their threads)"""
    m = m.copy(); m.merge_vertices(digits_vertex=3); G = []
    for q in sorted(m.split(only_watertight=False), key=lambda q: -np.prod(q.extents + .1)):
        c = q.bounds.mean(0); h = next((g for g in G if (c > g[0][0] - .2).all() and (c < g[0][1] + .2).all()), None)
        if h: h[1].append(q)
        else: G.append([q.bounds, [q]])
    return [trimesh.util.concatenate(g[1]) if len(g[1]) > 1 else g[1][0] for g in G]
def roue(m):
    """hub first, then its rollers: a barrel at the rim takes what sits on its own axis"""
    m = m.copy(); m.merge_vertices(digits_vertex=3); s = list(m.split(only_watertight=False)); ax = m.bounds.mean(0); G = []
    for q in s:
        c = q.bounds.mean(0); r = np.hypot(c[0] - ax[0], c[2] - ax[2])
        if r < 30 or abs(c[1] - ax[1]) > 3 or q.extents.max() < 20: continue
        u, sv, w = np.linalg.svd(q.vertices - q.vertices.mean(0), full_matrices=False); d = [g for g in G if np.linalg.norm(g['c'] - c) < 12]
        if d: d[0]['l'].append(q); (d[0].update(c=c, a=w[0], v=q.extents.prod()) if q.extents.prod() > d[0]['v'] else None)
        else: G.append(dict(c=c, a=w[0], v=q.extents.prod(), l=[q]))
    pris = {id(q) for g in G for q in g['l']}; moyeu = []
    for q in s:
        if id(q) in pris: continue
        c = q.bounds.mean(0); h = None
        if q.extents.max() < 14:
            for g in G:
                x = c - g['c']; t = x @ g['a']
                if np.linalg.norm(x - t * g['a']) < 7 and abs(t) < 24: h = g
        (h['l'] if h else moyeu).append(q)
    print('wheel:', len(G), 'rollers,', len(moyeu), 'hub shells'); return [trimesh.util.concatenate(moyeu)] + [trimesh.util.concatenate(g['l']) for g in G]
def corps(f):
    b = f[:-5]; I = FI[f]['imp']
    M = [(trimesh.load(f'{PROJ}/../pd/{b}.stl'), None)] if not I else [(m, a) for a, q in I for m in mesh([q])]
    if b.startswith(('cable', 'faisceau')) or b.startswith('servo'): return [trimesh.util.concatenate([m for m, _ in M])]
    if b.startswith('moteur_j'): return groupe(M[0][0], 5.5)
    if b == 'roue': return roue(M[0][0])
    if b == 'camera_scene': return groupe(M[0][0], 50)
    if b.startswith('vis_moyeu'): return groupe(M[0][0], 10)
    if b.startswith(('vis', 'couvercles_', 'bornes', 'borne_')) or b in ('lest', 'mecanisme_j3', 'sangles', 'axes_pied', 'fusibles_fils', 'plots_moteurs', 'camera_prise', 'prise_charge'): return [q for m, _ in M for q in contenu(m)]
    return [trimesh.util.concatenate([m for m, _ in M]) if len(M) > 1 else M[0][0]]

# ---- shading: vertices split at creases, each with the mean normal of its smooth side
def lisse(m, angle=34, arete=14.):
    m = trimesh.Trimesh(m.vertices, m.faces, process=False); m.merge_vertices(digits_vertex=3); m.update_faces(m.nondegenerate_faces()); v, f = np.asarray(m.vertices), np.asarray(m.faces)
    if arete and len(f) < 60000:
        try: v, f = trimesh.remesh.subdivide_to_size(v, f, arete, max_iter=9); q = trimesh.Trimesh(v, f, process=False); q.merge_vertices(digits_vertex=3); q.update_faces(q.nondegenerate_faces()); v, f = np.asarray(q.vertices), np.asarray(q.faces)
        except ValueError: pass
    t = v[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(n, axis=1, keepdims=True); n = n / np.maximum(a, 1e-12)
    w = np.empty(f.shape)
    for k in range(3):
        x = t[:, (k + 1) % 3] - t[:, k]; y = t[:, (k + 2) % 3] - t[:, k]; w[:, k] = np.arccos(np.clip((x * y).sum(1) / np.maximum(np.linalg.norm(x, axis=1) * np.linalg.norm(y, axis=1), 1e-12), -1, 1))
    c = f.ravel(); cs = np.cos(np.radians(angle)); q = trimesh.Trimesh(v, f, process=False); adj, ed = q.face_adjacency, q.face_adjacency_edges; ok = (n[adj[:, 0]] * n[adj[:, 1]]).sum(1) > cs; adj, ed = adj[ok], ed[ok]   # corners joined across every smooth edge share one normal
    co = lambda fa, x: fa * 3 + (f[fa] == x[:, None]).argmax(1)
    i = np.concatenate([co(adj[:, 0], ed[:, 0]), co(adj[:, 0], ed[:, 1])]); j = np.concatenate([co(adj[:, 1], ed[:, 0]), co(adj[:, 1], ed[:, 1])])
    b = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(len(c),) * 2), directed=False)[1]; k_ = b.max() + 1; fn = np.repeat(n, 3, 0) * w.ravel()[:, None]
    R = np.column_stack([np.bincount(b, fn[:, k], minlength=k_) for k in range(3)]); R /= np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-12); a = np.zeros(k_, int); a[b] = np.arange(len(c))
    return v[c[a]].astype(np.float32), R.astype(np.float32), b.reshape(-1, 3).astype(np.int32)

GEO, CORPS = [], []; vu = {}
racine = {}
for name, kind, a, fa, b, fb, rest in J: racine[b] = (a, kind, name, fa, fb, rest)
def lien(u):
    while racine[u][1] == 'fixed' and racine[u][0] != 'world': u = racine[u][0]
    return u
for u, (f, mir) in uses.items():
    if f not in vu:
        vu[f] = []
        for i, m in enumerate(corps(f)):
            v, n, t = lisse(m, arete=0 if f.startswith(('cable', 'faisceau')) or f[:-5] == 'essieu_roue' else 14.); vu[f].append(len(GEO)); GEO.append(dict(v=v, n=n, t=t, f=f, i=i, m=m, u=u))
    M = Q0[u] @ (np.diag([1, -1, 1, 1.]) if mir else np.eye(4)); L = lien(u); loc = np.linalg.inv(Q0[L]) @ M
    for g in vu[f]:
        mt, c = habit(u, f, GEO[g]['i'], GEO[g]['m'], None, len(vu[f])); CORPS.append(dict(u=u, g=g, l=L, mat=mt, c=c, M=np.round(loc, 6)))
        GEO[g].setdefault('W', M)
print(len(GEO), 'shapes,', len(CORPS), 'bodies,', sum(len(g['t']) for g in GEO), 'triangles,', sum(len(g['v']) for g in GEO), 'vertices', round(time.time() - T0, 1), 's')

# ---- ambient light, baked twice: the part alone, and the part in the unfolded robot
def scene(tris): s = rs.EmbreeScene(); TriangleMesh(s, tris.astype(np.float32)); return s
def lumiere(s, p, n, portee, R=40):
    k = np.arange(R) + .5; r = np.sqrt(k / R); th = np.pi * (1 + 5 ** .5) * k; h = np.column_stack([r * np.cos(th), r * np.sin(th), np.sqrt(1 - k / R)]); out = np.empty(len(p))
    for a in range(0, len(p), 60000):
        q, m = p[a:a + 60000], n[a:a + 60000]; x = np.cross(m, np.where(np.abs(m[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]])); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(m, x)
        d = (h[None, :, :1] * x[:, None] + h[None, :, 1:2] * y[:, None] + h[None, :, 2:] * m[:, None]).reshape(-1, 3).astype(np.float32); o = np.repeat(q + m * .12, R, 0).astype(np.float32)
        t = s.run(o, d, np.full(len(o), portee, np.float32), query='DISTANCE'); t = np.where(t > portee * .999, 1., (t / portee) ** .5 * .55); out[a:a + 60000] = t.reshape(-1, R).mean(1)
    return out
TR = []
for b in CORPS:
    g = GEO[b['g']]
    if uses[b['u']][0].startswith(('cable', 'faisceau')): continue
    M = Q0[b['l']] @ b['M']; TR.append((g['v'][g['t']] @ M[:3, :3].T + M[:3, 3]))
tout = scene(np.concatenate(TR)); t1 = time.time()
for g in GEO:
    if len(g['v']) == 0: continue
    seul = lumiere(scene(g['v'][g['t']]), g['v'], g['n'], 90.); M = g['W']; s = np.sign(np.linalg.det(M[:3, :3])); ens = lumiere(tout, g['v'] @ M[:3, :3].T + M[:3, 3], g['n'] @ M[:3, :3].T, 220.)
    g['a'] = np.column_stack([seul, ens]).clip(0, 1).astype(np.float32)
print('light', round(time.time() - t1, 1), 's')

# ---- links: parent, joint and the two frames, so the page can fold the robot
LI = {}; ordre = []
for b in CORPS:
    u = b['l']
    if u in LI: continue
    ch = [u]
    while racine[ch[-1]][0] != 'world': ch.append(lien(racine[ch[-1]][0]))
    for x in reversed(ch):
        if x in LI: continue
        a, kind, name, fa, fb, rest = racine[x]
        if a == 'world': LI[x] = dict(p=-1, i=0); ordre.append(x); continue
        p = lien(a); A = np.linalg.inv(Q0[p]) @ Q0[a] @ FR[a][0][fa]; B = np.linalg.inv(FR[x][0][fb]); fo = re.search(r'follows: (\w+), ratio: ([-\d.]+)', rest)
        LI[x] = dict(p=ordre.index(p), j=fo[1] if fo else name, r=float(fo[2]) if fo else 1., A=A[:3].round(6).T.ravel().tolist(), B=B[:3].round(6).T.ravel().tolist()); ordre.append(x)
os.makedirs(OUT, exist_ok=True); L = []; off = 0; fh = open(f'{OUT}/brut.bin', 'wb')
for g in GEO:
    p = np.column_stack([g['v'], g['n'], g['a']]).astype(np.float32); fh.write(p.tobytes()); fh.write(g['t'].astype(np.uint32).tobytes()); L.append(dict(f=g['f'][:-5], nv=len(p), nt=len(g['t']))); off += 1
fh.close()
def bo(g):                                                                    # tight box: rotation (columns = long, middle, thin axis) and size
    T, e = trimesh.bounds.oriented_bounds(g['m'], angle_digits=1); R = np.linalg.inv(T); o = np.argsort(-np.array(e)); A = R[:3, :3][:, o]
    if np.linalg.det(A) < 0: A[:, 2] *= -1
    return dict(e=np.array(e)[o].round(2).tolist(), R=A.round(5).ravel().tolist(), c=R[:3, 3].round(3).tolist())
for g, l in zip(GEO, L): l.update(bo(g))
P_ = {f: {k: v for k, v in FI[f].items() if k in ('titre', 'matiere', 'masse', 'achat')} for f in MF}
json.dump(dict(geo=L, corps=[dict(u=b['u'], f=uses[b['u']][0][:-5], g=b['g'], l=ordre.index(b['l']), mat=b['mat'], c=b['c'], M=b['M'][:3].T.ravel().tolist()) for b in CORPS], liens=[dict(n=x, **LI[x]) for x in ordre], pieces={k[:-5]: v for k, v in P_.items()}), open(f'{OUT}/brut.json', 'w'))
print('done', round(time.time() - T0, 1), 's')
