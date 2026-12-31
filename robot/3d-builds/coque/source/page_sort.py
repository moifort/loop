"""3D page of the shell: ../robot.bin from the file givre_sort.py writes. ./run.sh page_sort.py robot.npz
Head: uint32 length, JSON (parts, frames), then per part int16 positions (1/20 mm) and uint32 faces. All in the rest pose, moved by the matrices of its link."""
from formes import *
from givre_sort import HAUT, PLI
CLAIR = ('s1_', 's2_', 's3_', 'bras', 'avant_bras', 'couvercle', 'capot_j3', 'capot_j4', 'berceau_batterie', 'platine', 'support_', 'colliers', 'tiroir_g')      # the frame in clear filament, as in givre_rendu.py
TOL = dict(coque=.05, blanc=.05, orange=.05, cable=.25, roue=.3)
def part(b, n):                                                                            # way out of each part of the shell in the exploded view, same rule as vue.py
    l, c = b; s = np.sign
    if n.startswith('socle'): d = [0, s(c[1]) * 1.6, 0]
    elif 'joue' in n or 'disque' in n: d = [0, s(c[1]) * 1.3, 0]
    elif l == 'chassis': d = [c[0] / 261, 0, (c[2] - C1) / 261]
    elif l in ('s2_1', 's3_1'): d = [c[0] / 261, 0, (c[2] - C2) / 261]
    else: d = [.6, 0, .35] if n.removesuffix('_bague').endswith('_1') else [-.6, 0, -.35]
    d = np.array(d, float); return [round(float(x), 3) for x in (-d if 'ventre' in n or 'talon' in n else d)]
if __name__ == '__main__':
    A = np.load(sys.argv[1]); G = {}; S = {}
    for c in A.files:
        if not c.startswith('v|'): continue
        _, n, fam, l = c.split('|'); shell = fam in ('coque', 'blanc', 'orange')
        t = trimesh.Trimesh(A[c], A['f|' + c[2:]], process=False); t.merge_vertices(); k = man(t); k = k.simplify(TOL.get(fam, .12)) if k.num_tri() else None; t = tri(k) if k is not None and k.num_tri() else t
        if fam in ('corps', 'sombre') and n.startswith(CLAIR): fam = 'clair'
        if shell: S[n] = (l, t.bounds.mean(0))
        G.setdefault((n if shell else '', fam, l), []).append(t)
    P, B = [], b''
    for (n, fam, l), ts in G.items():
        t = trimesh.util.concatenate(ts); v = np.round(t.vertices * 20).astype(np.int16); f = t.faces.astype(np.uint32); v = np.vstack([v, np.zeros((len(v) % 2, 3), np.int16)]); m = n.removesuffix('_bague')
        P.append(dict(nom=n, mat=fam, lien=l, nv=len(v), nf=len(f), sens=part(S[m], n) if n else None)); B += v.tobytes() + f.tobytes()
    # J1 first, the arm still folded, then the arm: the order that touches nothing (plie.note, 8 steps each)
    F, L = [], sorted({p['lien'] for p in P}); q = dict(PLI); H = {k: HAUT[k] for k in PLI}
    for e in (['j1'], [j for j in PLI if j != 'j1']):
        d = dict(q)
        for t in np.linspace(0, 1, 25)[(1 if F else 0):]:
            q = {k: d[k] + (H[k] - d[k]) * t if k in e else q[k] for k in q}; Q = pose(dict(REST, **q)); F.append([np.round((Q[l] @ np.linalg.inv(Q0[l]) if l in Q and l in Q0 else np.eye(4))[:3].ravel(), 5).tolist() for l in L])
    h = json.dumps(dict(pieces=P, liens=L, poses=F), separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    open(os.path.join(ICI, '..', 'robot.bin'), 'wb').write(np.uint32(len(h)).tobytes() + h + B); r = {}
    for p in P: r[p['mat']] = r.get(p['mat'], 0) + p['nf']
    print(r, round((len(h) + len(B)) / 1e6, 1), 'Mo', len(P), 'pièces')
