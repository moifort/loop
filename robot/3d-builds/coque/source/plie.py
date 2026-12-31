"""Folded pose with the shell on: looks for the joints that leave the most room. ./run.sh plie.py"""
from formes import *
from itertools import product
S = {} if 'nu' in sys.argv else coques(); MOU = ('cable', 'gaine', 'faisceau'); ORD = ['chassis', 's2_1', 's3_1', 'bras', 'avant_bras', 'poignet', 'paume', 'doigt']; A = {l: [] for l in ORD}
for n, (l, k) in S.items(): A[l].append(k.simplify(.15))
for n in uses:
    if not n.startswith(('cables_j',) + MOU): A[lien(n)] = A.get(lien(n), []) + [M_(n, Q0).simplify(.15)]
C = {l: union(k) for l, k in A.items() if l in ORD}; C = {l: k.simplify(.2) for l, k in C.items()}; print({l: k.num_tri() for l, k in C.items()})
IV = {l: np.linalg.inv(Q0[l]) for l in ORD}; PA = [('chassis', 'poignet'), ('chassis', 'paume'), ('chassis', 'doigt'), ('chassis', 'avant_bras'), ('chassis', 'bras'), ('chassis', 's3_1'), ('s3_1', 'paume'), ('s3_1', 'doigt'), ('s3_1', 'poignet'), ('s3_1', 'avant_bras'), ('s2_1', 'paume'), ('s2_1', 'doigt'), ('s2_1', 'avant_bras'), ('bras', 'paume'), ('bras', 'doigt'), ('bras', 'poignet')]      # s3-arm, arm-forearm and forearm-wrist are read in controle.py: they nest into each other
def note(q, court=True):
    Q = pose(dict(REST, **q)); K = {l: C[l].transform((Q[l] @ IV[l])[:3]) for l in ORD}; t = 0; d = []
    for a, b in PA:
        w = (K[a] ^ K[b]).volume(); t += w if w > 1 else 0
        if t > 60 and court: return t, None
        d.append((a, b, round(w, 1)))
    return t, d
if __name__ == '__main__' and 'fin' in sys.argv:                                            # fine search round the good pose, by the smallest gap
    r = []
    for j3, j4, j6 in product((112.5, 113), (-131.5, -132.5, -133.5), (-80, -65, 0, 15)):
        q = dict(j1=180, j2=0, j3=j3, j4=j4, j5=-100, j6=j6, j7=0)
        if note(q)[0] > 0: continue
        Q = pose(dict(REST, **q)); K = {l: C[l].transform((Q[l] @ IV[l])[:3]) for l in ORD}; r.append((round(min(K[a].min_gap(K[b], 4) for a, b in PA), 2), j3, j4, j6)); print(r[-1], flush=True)
    print('meilleure', max(r)); sys.exit()
if __name__ == '__main__':
    print('référence sans coque : voir pose « replie »', POSES['replie']); r = []
    for j3, j4, j5, j6 in product((111, 112, 113), (-136, -134, -132, -130), (-100, -96, -92), (-105, -90, -75, -45, 0, 45, 75, 90, 105)):
        t, d = note(dict(j1=180, j2=0, j3=j3, j4=j4, j5=j5, j6=j6, j7=0)); r.append((round(t, 1), j3, j4, j5, j6))
    r.sort(); print(r[:16])
    for t, *q in r[:10]:
        q = dict(zip(('j3', 'j4', 'j5', 'j6'), q), j1=180, j2=0, j7=0); t, d = note(q, False); Q = pose(dict(REST, **q)); K = {l: C[l].transform((Q[l] @ IV[l])[:3]) for l in ORD}; print(q, [x for x in d if x[2] > .1], 'jeu', sorted((round(K[a].min_gap(K[b], 8), 1), a, b) for a, b in PA if a == 'chassis')[:4])
