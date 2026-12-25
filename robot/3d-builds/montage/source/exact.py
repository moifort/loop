"""Independent check of the poses kept: exact solids of the hand and the tool against every part of the robot (not the distance grid).
exact.py -> volume shared, in mm3, outside the pads that press on purpose."""
import glob, os, sys; from gestes import *; from scene import LOC; from commun import M_, Q0, uses, bbx
import manifold3d as m3
A = {}
for n in uses:
    if not n.startswith(('coque', 'cables_j', 'gaine')): k = M_(n, Q0).transform(LOC); A[n] = k; 
A = {n: k for n, k in A.items() if not k.is_empty()}; B = {n: k.bounding_box() for n, k in A.items()}
def capsules(M, q, retrait=0.):
    J, _, _, pal, av = M.fk(q[None]); b = M.b; L = [(f'{d}{j}', J[d][0, j], J[d][0, j + 1], ra, rb) for d, j, ra, rb in M.cap] + [('paume', pal[0, 2 * i], pal[0, 2 * i + 1], c[2] * b, c[3] * b) for i, c in enumerate(M.paume)] + [('avant-bras', av[0, 2 * i], av[0, 2 * i + 1], c[2] * b, c[3] * b) for i, c in enumerate(M.bras)]
    return [(l, m3.Manifold.batch_hull([m3.Manifold.sphere(ra - retrait, 24).translate(a), m3.Manifold.sphere(rb - retrait, 24).translate(c)])) for l, a, c, ra, rb in L]
def croise(K, sortis=0., hors=()):
    R = {}
    for l, k in K:
        bb = k.bounding_box()
        for n, a in A.items():
            if n in hors: continue
            t = sortis if n in ('tiroir_gemini', 'camera_scene') else 0.
            if t: a = a.translate((t, 0, 0))
            if bbx(bb, a.bounding_box()):
                v = (k ^ a).volume()
                if v > 1: R[f'{l} / {n}'] = round(v)
    return R
if __name__ == '__main__':
    for f in sorted(glob.glob('out/*.pkl')):
        g, t = os.path.basename(f)[:-4].split('-'); r = pickle.load(open(f, 'rb'))
        if g == 'saisir' or 'q' not in r: continue
        M = Main(t); so = SORT if g in ('debrancher', 'languette') else 0.; ho = ('vis_tiroir',) if so else ()
        if g == 'tournevis':
            for k in sorted({min(r['arc']), 0, max(r['arc'])}): print(g, t, f'{10 * k}°', r['ok'], croise(capsules(M, r['arc'][k][0])) or 'rien touché')
            continue
        print(g, t, r['ok'], croise(capsules(M, r['q']), so, ho) or 'rien touché')
        if 'qg' in r: print('   main gauche', croise(capsules(Main(t, True), r['qg']), so, ho) or 'rien touché')
