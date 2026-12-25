"""Where the tool goes at every screw, for the film: out/film/outils.json, from the last full check (out/seq/sequence-*.json).
./run.sh film_outils.py"""
import glob, json, numpy as np, atelier as At, verifie as V, sequence as SQ
def cle(k, n):
    """the widest sector where the angled key turns freely (same test as acces), first and last angle"""
    e, _, _, _, apres = next(x for x in V.etats(SQ.ETAPES) if x[0]['id'] == k); F = At.Etat(['a^'], e.get('pose', 'deplie')); F.n = apres; v = next(v for v in At.vis_de(F, At.nu(n)) if v.nom == n); R = At.repere(v.d); out = -v.d; A = []
    for j in range(24): a = j * np.pi / 12; u = R[1] * np.cos(a) + R[2] * np.sin(a); A.append(not At.heurte(F, At.cyl(v.p + out * .5, out, 20, max(v.m * .75, 1.5) / 2 + .6) + At.cyl(v.p + out * 18, u, 65, 5.8), {n}, 3.))
    best = (0, 0)
    for i in range(24):
        m = 0
        while m < 24 and A[(i + m) % 24]: m += 1
        best = max(best, (m, -i))
    m, i = min(best[0], 11), -best[1]; return [round(i * np.pi / 12, 3), round((i + m - 1) * np.pi / 12, 3)]
R = {}
for f in sorted(glob.glob('out/seq/sequence-*.json'), key=lambda f: ('mains' in f, f)): R.update({e['id']: e for e in json.load(open(f))})
D = {k: {v['nom']: dict(outil=v['outil'], p=v['p'], **({'cle': cle(k, v['nom'])} if v['outil'] == 'cle_coudee' else {})) for v in e['vis']} for k, e in R.items() if e['vis']}
json.dump(D, open('out/film/outils.json', 'w')); print(sum(map(len, D.values())), 'vis,', len(D), 'étapes', [o['cle'] for e in D.values() for o in e.values() if 'cle' in o])
