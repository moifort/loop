"""Every part laid flat on the floor, squared up: two sheets, landscape and portrait. usage: python plat.py <folder of modele.py>"""
import sys, json, numpy as np, trimesh, rectpack
D = sys.argv[1]; J = json.load(open(f'{D}/brut.json')); G, B, L = J['geo'], J['corps'], J['liens']; raw = np.fromfile(f'{D}/brut.bin', np.uint8); o = 0
for g in G: g['v'] = raw[o:o + g['nv'] * 32].view(np.float32).reshape(-1, 8)[:, :3].astype(float); o += g['nv'] * 32 + g['nt'] * 12
cable = lambda f: f.startswith('cables_')
DESSUS = {**{k: (0, -1, 0) for k in 's1_1 s1_2 s1_3 s1_4 s2_1 s2_2 s3_1 s3_2'.split()}, **{k: (0, -1, 0) for k in 'bras bras_2 avant_bras avant_bras_2 poignet paume doigt couvercles_bras couvercles_avant_bras capot_j3 capot_j4 capot_j5'.split()}, **{k: (0, 0, 1) for k in 'chassis lest cassette_avant cassette_arriere berceau_batterie platine batterie porte_fusibles calculateur lidar embase_lidar'.split()}, 'camera_scene': (1, 0, -1), 'roue': (0, 1, 0), 'moteur_j1': None, 'palier_roue': (0, 1, 0), 'mecanisme_j1': (1, 0, 0), 'mecanisme_j2': (0, 0, -1)}
for g in G:                                                                   # resting face: chosen above, else the thin side of the tight box
    d = DESSUS.get(g['f'])
    if d is None: continue
    if g['f'] == 'calculateur': d = (0, -1, 0)
    z = np.array(d, float); z /= np.linalg.norm(z); x = np.cross(z, [0, 0, 1] if abs(z[2]) < .9 else [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(z, x); q = g['v'] @ np.column_stack([x, y])
    T, e = trimesh.bounds.oriented_bounds_2D(q); a = np.linalg.inv(T)[:2, :2]; ax = [a[0, 0] * x + a[1, 0] * y, a[0, 1] * x + a[1, 1] * y]
    if e[0] < e[1]: ax = [ax[1], -ax[0]]
    R = np.column_stack([ax[0], np.cross(z, ax[0]), z]); p = g['v'] @ R; g['e'] = np.ptp(p, 0).round(2).tolist(); g['R'] = R.round(5).ravel().tolist(); g['c'] = (R @ ((p.max(0) + p.min(0)) / 2)).round(3).tolist()
# the arm and body harness stays one S, laid on its side
W = []
def monde(l):
    c = L[l]
    if c['p'] < 0: return np.eye(4)
    f = lambda m: np.vstack([np.array(m).reshape(4, 3).T, [0, 0, 0, 1]]); REST = dict(j1=0, j2=0, j3=60, j4=-120, j5=0, j6=0, j7=26); a = np.radians(REST.get(c['j'], 0) * c['r']); r = np.eye(4); r[:2, :2] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
    return monde(c['p']) @ f(c['A']) @ r @ f(c['B'])
for b in B:
    if cable(b['f']): M = monde(b['l']) @ np.vstack([np.array(b['M']).reshape(4, 3).T, [0, 0, 0, 1]]); W.append(G[b['g']]['v'] @ M[:3, :3].T + M[:3, 3])
W = np.concatenate(W); lo, hi = W.min(0), W.max(0); print('harness', (hi - lo).round())
vis = lambda b: b['f'].startswith(('vis', 'axes_pied')) and max(G[b['g']]['e']) < 60 and G[b['g']]['e'][1] < 14
BL, seen = [], {}
for i, b in enumerate(B):
    if cable(b['f']): continue
    e = G[b['g']]['e']; petit = e[0] < 62
    k = ('vis', round(e[0] / 4), round(e[1] / 3)) if vis(b) else ('roue', int(e[1] > 30)) if b['f'] == 'roue' else (b['f'] if not b['f'].startswith('moteur_j') else 'moteur', round(e[0] / 3), round(e[1] / 3)) if petit else ('seul', i)
    seen.setdefault(k, []).append(i)
def bloc(k, ids, jeu):
    """a block of twins, as a small grid: size, then each one's place in it"""
    e = np.array([G[B[i]['g']]['e'][:2] for i in ids]); c = e.max(0) + jeu; n = len(ids); debout = k[0] == 'vis'
    if debout: c = c[::-1]
    cols = min(n, max(1, int(np.ceil(np.sqrt(n * (3.2 if n > 3 else 9) * c[1] / c[0]))))); rows = -(-n // cols); ids = sorted(ids, key=lambda i: -G[B[i]['g']]['e'][0])
    return (cols * c[0], rows * c[1]), [(i, (j % cols + .5) * c[0], (rows - 1 - j // cols + .5) * c[1], debout) for j, i in enumerate(ids)]
def feuille(ratio, jeu=13):
    R = [('S', (hi[0] - lo[0] + 30, hi[2] - lo[2] + 30), None)] + [(k, *bloc(k, v, jeu)) for k, v in seen.items()]; best = None
    for alg in (rectpack.MaxRectsBssf, rectpack.MaxRectsBl, rectpack.MaxRectsBaf, rectpack.MaxRectsBlsf):
        s = 1.0
        while s < 1.5:
            H = (2.35e6 / ratio) ** .5 * s; p = rectpack.newPacker(mode=rectpack.PackingMode.Offline, pack_algo=alg, rotation=True, sort_algo=rectpack.SORT_AREA)
            for n, (k, w, _) in enumerate(R): p.add_rect(int(np.ceil(w[0])), int(np.ceil(w[1])), n)
            p.add_bin(int(H * ratio), int(H)); p.pack(); r = p.rect_list()
            if len(r) == len(R): break
            s += .01
        if len(r) == len(R) and (best is None or H < best[0]): best = (H, r, alg.__name__)
    H, r, al = best; Wd = H * ratio; print('sheet', round(Wd), 'x', round(H), al, len(R), 'blocks'); out = {}; S = None
    for _, x, y, w, h, n in r:
        k, (bw, bh), pl = R[n]; t = abs(w - np.ceil(bw)) > 1 or abs(h - np.ceil(bh)) > 1; x0, y0 = x - Wd / 2, y - H / 2
        if pl is None: S = [round(x0 + w / 2, 1), round(y0 + h / 2, 1), int(t)]; continue
        for i, a, b, d in pl:
            X, Y = (x0 + (h if 0 else w) - b, y0 + a) if t else (x0 + a, y0 + b); out[i] = [round(float(X), 1), round(float(Y), 1), int(t) ^ int(d)]
    return dict(w=round(Wd), h=round(H), s=S, p=[out.get(i, 0) for i in range(len(B))])
J['plat'] = [feuille(2.06), feuille(.56)]; J['faisceau'] = dict(lo=lo.round(1).tolist(), hi=hi.round(1).tolist())
for g in G: del g['v']
json.dump(J, open(f'{D}/plat.json', 'w'))
