"""Light 3D scene of the whole robot for the assembly page: every loose body, its colour, few triangles.
./run.sh scene_schema.py out/seq/scene.npz      (vertices in 0.1 mm, robot frame, unfolded)
FIN=8 ./run.sh scene_schema.py out/film/scene.npz      8 times more triangles, for the film"""
import sys; from atelier import *; from atelier import _Q; import fast_simplification as fs
def couleurs(n):
    """[(mesh, colour)] of a part, in its own axes"""
    t = re.sub(r'(?m)^\s*//off.*\n', '', (C0.P / f'{C0.uses[n][0]}.txt').read_text()); base = (re.search(r'\n  color "(#\w+)"', t) or [0, '#8f969e'])[1]; C = dict(re.findall(r'\n  color (\w+) "(#\w+)"', t)); f = re.findall(r'(\w+) = import\("([^"]+)"\)', t)
    if not f: return None, base
    return [(m, C.get(a, base)) for a, q in f for m in C0.mesh([q])], base
def leger(v, f, n):
    if len(f) <= n: return v, f
    try:                                                                                 # flat faces first, exact to 0.15 mm, then whatever is still too many
        k = m3.Manifold(m3.Mesh(v.astype(np.float32), f.astype(np.uint32)))
        if k.status() == m3.Error.NoError and not k.is_empty(): g = k.simplify(.15 if FIN == 1 else .04).to_mesh(); v, f = np.array(g.vert_properties)[:, :3], np.array(g.tri_verts)
    except Exception: pass
    if len(f) <= n: return v, f
    a, b = fs.simplify(v.astype(np.float32), f.astype(np.int32), target_reduction=1 - n / len(f), agg=7); return np.asarray(a), np.asarray(b)
FIN = int(os.environ.get('FIN', 1))
def cible(aire, etroit, nom): return FIN * cible1(aire, nom) * (4 if FIN > 1 and nom.startswith(('roue', 'mecanisme')) else 1)          # rollers and clutch teeth crumple first
def cible1(aire, nom):
    if est_vis(nom) or nom.startswith('visserie'): return 40
    if est_souple(nom): return int(np.clip(aire ** .5 * 4, 30, 620))
    return int(np.clip(aire ** .5 * (5 if nom.startswith('roue') else 3.1), 20, 1300))
if __name__ == '__main__':
    k = pose_('deplie'); V, F, I, noms, coul = [], [], [], [], []; nv = 0
    for n in C0.uses:
        if n.startswith(IGNORE): continue
        L, base = couleurs(n); corps = [m for m in TOUT if nu(m) == n]; M = _Q[k][n].copy(); M = M @ np.diag([1, -1, 1, 1.]) if C0.uses[n][1] else M
        bb = [np.array(morceaux(n)[int(m.split('#')[1])].bounding_box() if '#' in m else C0.K(n).bounding_box()).reshape(2, 3) for m in corps]
        tm = lambda q: (lambda g: trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts)))(q.to_mesh())
        P = [(tm(q), base) for q in (morceaux(n) if len(corps) > 1 else [C0.K(n)])] if L is None else [(p, c) for m, c in L for p in (m.split(only_watertight=False) if len(corps) > 1 and m.body_count > 1 else [m])]
        for m, c in P:
            b = m.bounds; e = [np.abs(b - q).sum() if len(P) == len(corps) else max((q[0] - b[0]).max(), (b[1] - q[1]).max(), 0) * 1e3 + np.linalg.norm(q[1] - q[0]) for q in bb]; j = int(np.argmin(e)); nom = corps[j]
            v = np.asarray(m.vertices); f = np.asarray(m.faces); f = f[:, ::-1] if np.linalg.det(M[:3, :3]) < 0 else f; m2 = trimesh.Trimesh(v, f); m2.merge_vertices(digits_vertex=3)
            v, f = leger(m2.vertices, m2.faces, cible(m2.area, 0, nom)); v = np.round((v @ M[:3, :3].T + M[:3, 3]) * 10).astype(np.int32); q, inv = np.unique(v, axis=0, return_inverse=True); f = inv.reshape(-1)[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
            V.append(q); F.append(f + nv); nv += len(q); noms.append(nom); coul.append(c); I.append(len(f))
    np.savez_compressed(sys.argv[1], V=np.concatenate(V).astype(np.int16), F=np.concatenate(F).astype(np.int32), I=np.array(I), nv=np.array([len(v) for v in V]), noms=np.array(noms), coul=np.array(coul))
    print(len(noms), 'morceaux colorés,', len(set(noms)), 'pièces sur', len(TOUT), ';', nv, 'sommets', sum(I), 'triangles ; absents :', sorted(set(TOUT) - set(noms))[:20]); T = {}
    for n, i in zip(noms, I): T[nu(n)] = T.get(nu(n), 0) + i
    print(sorted(T.items(), key=lambda t: -t[1])[:25])
