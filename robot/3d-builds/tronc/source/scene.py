"""./run.sh scene.py : ../exemple.html, one file that turns in the hand. Robot of the last project, light, plus the example."""
import sys, json, zlib, base64, re, numpy as np, fast_simplification as fs
from commun import *; from geometrie import *
G, V_, I_ = [], [], []; pal = []; nv = 0
def leger(v, f, n, tol=.12):
    m = trimesh.Trimesh(v, f); m.merge_vertices(digits_vertex=3); v, f = np.asarray(m.vertices), np.asarray(m.faces)
    if len(f) <= n: return v, f
    if n > 3000: tol = .35                      # looked at from close: flat faces first, gently
    try:
        k = m3.Manifold(m3.Mesh(v.astype(np.float32), f.astype(np.uint32)))
        if k.status() == m3.Error.NoError and not k.is_empty(): g = k.simplify(tol).to_mesh(); v, f = np.array(g.vert_properties)[:, :3], np.array(g.tri_verts)
    except Exception: pass
    if len(f) <= n: return v, f
    a, b = fs.simplify(v.astype(np.float32), f.astype(np.int32), target_reduction=1 - n / len(f), agg=7); return np.asarray(a), np.asarray(b)
def marche(V, F):
    """triangles from neighbour to neighbour, vertices in order of first use: small deltas"""
    E = {}
    for i, t in enumerate(F.tolist()):
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault((min(t[a], t[b]), max(t[a], t[b])), []).append(i)
    vu = np.zeros(len(F), bool); O = []
    for g in range(len(F)):
        P = [g]
        while P:
            i = P.pop()
            if vu[i]: continue
            vu[i] = True; O.append(i); t = F[i]
            for a, b in ((0, 1), (1, 2), (2, 0)): P += [j for j in E[min(t[a], t[b]), max(t[a], t[b])] if not vu[j]]
    F = F[O]; u, k = np.unique(F.ravel(), return_index=True); o = u[np.argsort(k)]; m = np.zeros(len(V), int); m[o] = np.arange(len(o)); return V[o], m[F]
def ajoute(couche, coul, v, f, n):
    v, f = leger(np.asarray(v, float), np.asarray(f), n); v = np.round(v * 10).astype(np.int32); q, inv = np.unique(v, axis=0, return_inverse=True); f = inv.reshape(-1)[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    if not len(f): return
    v, f = marche(q, f); coul in pal or pal.append(coul); G.append([couche, len(v), len(f), pal.index(coul)]); V_.append(v); h = 0
    for x in f.ravel().tolist(): I_.append(h - x); h += x == h
def solide_(couche, coul, m, n=99999): g = m.to_mesh(); ajoute(couche, coul, np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), n)
def pieces(n):
    f, mir = uses[n]; M = Q0[n].copy(); M = M @ np.diag([1, -1, 1, 1.]) if mir else M; t = re.sub(r'(?m)^\s*//off.*\n', '', open(f'{PROJ}/{f}.txt').read()); C = dict(re.findall(r'\n  color (\w+) "(#\w+)"', t)); base = (re.search(r'\n  color "(#\w+)"', t) or [0, '#8f969e'])[1]; I = re.findall(r'(\w+) = import\("([^"]+\.stl)"\)', t)
    L = [(m, C.get(a, base)) for a, q in I for m in mesh([q])] if I else [(tri(K(n)), base)]
    for m, c in L: v = np.asarray(m.vertices) @ M[:3, :3].T + M[:3, 3]; F = np.asarray(m.faces); yield v, F[:, ::-1] if np.linalg.det(M[:3, :3]) < 0 else F, c, m.area
CORPS = '#e8e4da'; FILS = ('gaine_s1', 'cables_socle')
for n in uses:
    if n.startswith(('coque', 'vis', 'goupille', 'rondelle', 'bornes', 'plots')): continue
    for v, f, c, aire in pieces(n):
        if n in ('s1_2', 's1_3'): ajoute(1, c, v, f, 7000)
        elif n.startswith(FILS):
            k = 700 if n == 'gaine_s1' else 260; ajoute(1, c, v, f, k); ajoute(2, c, ecarte(v), f, k)
        else:
            pres = n in ('s1_1', 's1_4'); s = 4200 if pres else int(np.clip(aire ** .5 * (.95 if not n.startswith('cables') else .7), 12, 170))
            if aire > 900: ajoute(0, c, v, f, s)
for m in tronc([M_('s1_1', Q0), M_('s1_4', Q0)]): solide_(2, '#e8763a', m, 3600)
for a in APPUIS[1:-1]: solide_(2, '#4a5058', bras(a), 700)
for m in joncs(): solide_(3, '#4a5058', m)
(F, Z), (F2, Z2) = tissu(), tissu(False); solide_(4, '#d3c8b4', F); solide_(4, '#54504a', Z); solide_(5, '#d3c8b4', F2); solide_(5, '#54504a', Z2)
for m in aimants(): solide_(6, '#b9bec5', m, 60)
for nom, m in plaques().items(): solide_(7 if 'droite' in nom else 8, '#f6f4ef', m)
V = np.concatenate(V_); D = np.diff(V, axis=0, prepend=np.zeros((1, 3), int)); zz = ((D << 1) ^ (D >> 31)).astype(np.uint32); pl = lambda x: (x & 255).astype(np.uint8).tobytes() + (x >> 8 & 255).astype(np.uint8).tobytes()
brut = b''.join(pl(zz[:, k]) for k in range(3)) + pl(np.array(I_, np.uint32)); z = zlib.compressobj(9, zlib.DEFLATED, -15, 9); g = base64.b64encode(z.compress(brut) + z.flush()).decode()
import os; img = {k: 'data:image/webp;base64,' + base64.b64encode(open(f'../vues/{k}.webp', 'rb').read()).decode() for k in ('0', '1', '2', '2f', '3') if os.path.exists(f'../vues/{k}.webp')}
T = open('exemple.html').read().replace('/*DATA*/', json.dumps(dict(geo=G, pal=pal), separators=(',', ':'))).replace('/*GEO*/', g).replace('/*IMG*/', json.dumps(img)); open('../exemple.html', 'w').write(T)
par = {}
for c, _, k, _ in G: par[c] = par.get(c, 0) + k
print(len(G), 'corps', len(V), 'sommets', len(I_) // 3, 'triangles', par, len(T) // 1024, 'Ko')
