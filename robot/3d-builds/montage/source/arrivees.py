"""The page and the film: does every part come in through free space? The steps with a computed way out are redone by verifie.py. Here, all the others:
the part, exact solid, goes back 40 mm along the direction drawn in ../schema.html and must not cut into what is already mounted.
./run.sh arrivees.py      one line per step, PB when it goes through a part (300 mm3 are left for a clip that bends)"""
import json, re, multiprocessing as mp
CLIP = 300; ECROU = {'1.8': 600}          # the nut that comes with each of the two panel connectors is drawn in one piece with it: it goes on afterwards, from behind
def un(a):
    import numpy as np, atelier as At, verifie as V, sequence as SQ
    k, sens = a; e, avant, mob, vis, apres = next(x for x in V.etats(SQ.ETAPES) if x[0]['id'] == k); E = At.Etat(['a^'], e.get('pose', 'deplie')); E.n = [n for n in apres if n not in vis]; G = {}
    for n in mob:
        d = sens.get(n, sens.get('*')); L = np.linalg.norm(d) if d[0] != 'r' else 0
        if L > 1 and not At.est_souple(n): G.setdefault(tuple(np.round(np.array(d) / L, 3)), []).append(n)
    if not avant and not any(n in sens for n in mob): return k, 0, {}          # one part on an empty table
    T = {}
    for d, L in G.items():
        q = At._solide(E, L); hors = set(L); v0 = At.heurte(E, q, hors, .5)
        for s in range(3, 43, 5):
            for n, v in At.heurte(E, q.translate(np.array(d) * s), hors, 3.).items():
                if v > v0.get(n, 0) + ECROU.get(k, CLIP): T[n] = max(T.get(n, 0), v)
    return k, sum(map(len, G.values())), T
if __name__ == '__main__':
    D = json.loads(re.search(r'<script id="d"[^>]*>(.*?)</script>', open('../schema.html').read(), re.S)[1]); N = D['noms']; L = [(e['i'], {'*': [0, 0, 70], **{N[int(n)]: w[0] for n, w in e.get('a', {}).items()}}) for e in D['etapes'] if 'w' not in e and (e['m'] or e.get('o'))]
    with mp.get_context('spawn').Pool(3) as P:
        for k, n, T in P.imap(un, L): print('PB ' + k + ' : dessinée à travers ' + ', '.join(f'{a} ({v:.0f} mm³)' for a, v in T.items()) if T else f'OK {k} {n}', flush=True)
