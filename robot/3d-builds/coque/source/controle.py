"""Checks of the shell. ./run.sh controle.py pose | course <j1|j2|j3|j3b|j4|j5> | retrait [name] | epaisseur   Nothing here is measured: solids only."""
from formes import *
from fais_bras import balayage, J3, J4
S = coques(); quoi = sys.argv[1]; v = lambda a, b: (a ^ b).volume()
def T(k, Q, l): return k.transform((Q[l] @ np.linalg.inv(Q0[l]))[:3])
def loin(a, b): a, b = np.array(a).reshape(2, 3), np.array(b).reshape(2, 3); return np.linalg.norm(np.maximum(0, np.maximum(a[0] - b[1], b[0] - a[1])))
R = {n: (lien(n), M_(n, Q0).simplify(.02)) for n in uses if not n.startswith('cables_j')}
MOU = ('cable', 'gaine', 'faisceau')
if quoi == 'pose':
    print('pièces', len(S), ' masse', round(sum(json.load(open(f'{PIECES}/{n}.json'))['masse'] for n in S)), 'g'); L = {}
    for n, (l, k) in S.items(): L[l] = L.get(l, 0) + json.load(open(f'{PIECES}/{n}.json'))['masse']
    print({l: round(m) for l, m in L.items()}); n_ = list(S)
    for a in S:
        d = [(b, round(v(S[a][1], k), 2)) for b, (l, k) in R.items() if loin(S[a][1].bounding_box(), k.bounding_box()) < 1]; d = [x for x in d if x[1] > .05]
        if d: print('CONTACT', a, d)
    for i, a in enumerate(n_):
        for b in n_[i + 1:]:
            x = v(S[a][1], S[b][1])
            if x > .05: print('CONTACT coque', a, b, round(x, 2), [round(q) for q in (S[a][1] ^ S[b][1]).bounding_box()])
if quoi == 'course':
    # moving links against everything they do not carry, over the whole travel
    ORD = ['chassis', 's2_1', 's3_1', 'bras', 'avant_bras', 'poignet', 'paume', 'doigt']; G = {l: [(n, k) for n, (q, k) in S.items() if q == l] for l in ORD}; B = {l: [(n, k) for n, (q, k) in R.items() if q == l and not n.startswith(MOU)] for l in ORD}
    def essai(q, seuil=.05, tout=False):
        Q = pose(dict(REST, **q)); o = []
        P = {l: ([(n, T(k, Q, l), 1) for n, k in G[l]], [(n, T(k, Q, l), 0) for n, k in B[l]]) for l in ORD}
        for i, l in enumerate(ORD):
            for m in ORD[i + 1:]:
                for x, X, cx in P[l][0] + P[l][1]:
                    bx = X.bounding_box()
                    for y, Y_, cy in P[m][0] + P[m][1]:
                        if cx + cy == 0 or loin(bx, Y_.bounding_box()) > 0: continue
                        w = v(X, Y_)
                        if w > seuil: o.append((round(w, 1), x, y))
        return sorted(o, reverse=True)
    part = sys.argv[2]; REST_ = dict(REST)
    J_ = {'j1': (range(-180, 181, 30), {}), 'j2': (range(-110, 111, 22), {}), 'j3': (range(-80, 114, 6), {'j4': -120}), 'j3b': (range(95, 114, 2), {'j4': -131}), 'j4': (range(-140, 51, 8), {'j3': 0}), 'j5': (range(-100, 96, 15), {'j3': 0, 'j4': 0})}[part]; dern = None
    for a in J_[0]:
        r = essai(dict(J_[1], **{part[:2]: a})); s = f'{a:5d} : ' + ('libre' if not r else str(r[:5])); print(part, s, flush=True)
if quoi == 'retrait':
    # each part goes away in a straight line, after those that cover it. Sides that only ride over the frame bend: "écart" is how far, in mm (thickness of the overlap across the robot)
    lot = sys.argv[2] if len(sys.argv) > 2 else ''; REST.update(j3=60, j4=0) if lot in ('avant', 'bras') else REST.update(j3=-20, j4=0); Q = pose(REST); PAS = (.5, 1, 2, 3, 4, 6, 9, 13, 20, 30, 45, 60, 80, 110, 150); K = {n: T(k, Q, l) for n, (l, k) in S.items()}; B = {n: T(k, Q, l) for n, (l, k) in R.items() if not n.startswith(MOU)}; F = {n: T(k, Q, l) for n, (l, k) in R.items() if n.startswith(MOU)}
    ray = lambda a: np.array([np.cos(np.radians(a)), 0, np.sin(np.radians(a))])
    def dirige(n):
        f = json.load(open(f'{PIECES}/{n}.json')); l = f['lien']
        if n.startswith(('socle', 'joue', 'disque')): return np.array([0, 1. if 'gauche' in n else -1., 0])
        if 'arc' in f:
            a, b = f['arc']; return ray((a + b) / 2)
        t = {'bras': (J4 - J3), 'avant_bras': np.array([170., 294.5])}[l]; t = t / np.linalg.norm(t); d = np.array([t[1], 0, -t[0]]) * (-1 if n.endswith('1') else 1); return (Q[l] @ np.linalg.inv(Q0[l]))[:3, :3] @ d
    PIVOT = {'s1_ventre_2': 0, 's1_ventre_1': 0, 's2_ventre_1': 1, 's2_ventre_2': 1, 's3_ventre_1': 0, 's3_ventre_2': 0, 's1_talon': 1}
    def bouge(n, k, d, p):
        # a strip and the heel turn first about one end, the other one lifts by 14 mm, then they leave
        if n not in PIVOT: return k.translate((d * p).tolist())
        f = json.load(open(f'{PIECES}/{n}.json')); a = f['arc'][PIVOT[n]]; b = f['arc'][1 - PIVOT[n]]; L = 2 * R0 * np.sin(np.radians(abs(b - a)) / 2); s = np.sign(b - a); t = -s * np.degrees(min(p, 14.) / L); c = f['centre']; x = (R0 - 50.5) * ray(a); k = balayage(k, (x[0], x[2] + c), [-t]); return k.translate((-ray(a) * max(0, p - 14)).tolist())
    ORDRE = ['socle_droite_1', 'socle_gauche_1', 'disque_gauche', 'disque_droite', 'joue_gauche', 'joue_droite', 's1_ventre_2', 's1_ventre_1', 's2_ventre_1', 's2_ventre_2', 's3_ventre_1', 's3_ventre_2', 's1_semelle', 's1_talon'] + [n for n in S if 'dos' in n] + ['avant_bras_2', 'bras_2', 'avant_bras_1', 'bras_1']; ote = set()
    for n in ORDRE:
        gr = [m for m in S if m.startswith(n[:-1])] if n.startswith('socle') else [n]; ote |= set(gr)
        if 'dos' in n: ote_ = ote - {m for m in S if 'dos' in m and m != n}                    # any back alone, the others still on
        else: ote_ = set(ote)
        if lot and not n.startswith(lot): continue
        k = union([K[m] for m in gr]); d = dirige(n); o = {}
        for p in PAS:
            if n == 's1_semelle' and p > 30: break                                               # out of its clips it leaves by the back
            q = bouge(n, k, d, p); b = q.bounding_box()
            for m, x in [(m, x) for m, x in list(K.items()) + list(B.items()) if m not in ote_] + list(F.items()):
                if loin(b, x.bounding_box()) > 0: continue
                w = q ^ x
                if w.volume() > .5:
                    ec = max(b_[4] - b_[1] for b_ in (z.bounding_box() for z in w.decompose() if z.volume() > .05)) if w.num_tri() else 0; o.setdefault(m, []).append((p, round(ec, 1)))
        print(f'{n:16s}', 'libre' if not o else {m: f'{x[0][0]}–{x[-1][0]} mm, écart {max(e for _, e in x)}' for m, x in o.items()}, flush=True)
if quoi == 'epaisseur':
    # printing: does each part fit a 256 mm bed in some position, and how much of it is thinner than two lines (0.84 mm)?
    from concurrent.futures import ProcessPoolExecutor
    for n in S:
        t = trimesh.load(f'{PIECES}/{n}.stl'); t.merge_vertices(); e = np.sort(t.bounding_box_oriented.primitive.extents); np.random.seed(1); p, f = trimesh.sample.sample_surface(t, 1500, seed=1); d = -t.face_normals[f]; q, r, _ = t.ray.intersects_location(p + d * .01, d, multiple_hits=False); h = np.full(len(p), 99.); h[r] = np.linalg.norm(q - p[r], axis=1)
        print(f'{n:16s} {np.round(e)} mm', 'TIENT' if e[-1] <= 252 else 'TROP GRAND' if e[-1] > 252 * 2 ** .5 or e[1] > 250 else 'en biais', f' moins de 0,84 mm : {100 * (h < .84).mean():.1f} %', flush=True)
