"""Assembly page: ../schema.html, one file, from schema.html (template), the checked sequence, the checked repairs and the light scene.
./run.sh scene_schema.py out/seq/scene.npz && ./run.sh page.py"""
import base64, glob, json, re, sys, zlib, numpy as np; from collections import Counter; import sequence as SQ, reparations as RP; from defaire import DEFAIRE
from atelier import TAB, masse; from pieces import ECROUS
Z = np.load('out/seq/scene.npz'); noms = list(dict.fromkeys(Z['noms'].tolist())); I = {n: i for i, n in enumerate(noms)}
def range_(V, F):
    """triangles in a walk from neighbour to neighbour, vertices in order of first use: small deltas"""
    E = {}
    for i, t in enumerate(F.tolist()):
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault((min(t[a], t[b]), max(t[a], t[b])), []).append(i)
    vu = np.zeros(len(F), bool); O = []
    for g in range(len(F)):
        if vu[g]: continue
        P = [g]
        while P:
            i = P.pop()
            if vu[i]: continue
            vu[i] = True; O.append(i); t = F[i]
            for a, b in ((0, 1), (1, 2), (2, 0)): P += [j for j in E[min(t[a], t[b]), max(t[a], t[b])] if not vu[j]]
    F = F[O]; u, k = np.unique(F.ravel(), return_index=True); o = u[np.argsort(k)]; m = np.zeros(len(V), int); m[o] = np.arange(len(o)); return V[o], m[F]
geo, VV, II = [], [], []; pal = []; a = b = 0
for n, c, nv, nf in zip(Z['noms'].tolist(), Z['coul'].tolist(), Z['nv'].tolist(), Z['I'].tolist()):
    v, f = range_(Z['V'][a:a + nv].astype(int), Z['F'][b:b + nf] - a); a += nv; b += nf; c in pal or pal.append(c)
    if len(f): geo.append([I[n], len(v), len(f), pal.index(c)]); VV.append(v); h = 0; d = [];
    for x in f.ravel().tolist() if len(f) else ():
        d.append(h - x); h += x == h
    if len(f): II += d
V = np.concatenate(VV); D = np.diff(V, axis=0, prepend=np.zeros((1, 3), int)); zz = ((D << 1) ^ (D >> 31)).astype(np.uint32); pl = lambda x: (x & 255).astype(np.uint8).tobytes() + (x >> 8 & 255).astype(np.uint8).tobytes()
brut = b''.join(pl(zz[:, k]) for k in range(3)) + pl(np.array(II, np.uint32)); z = zlib.compressobj(9, zlib.DEFLATED, -15, 9); g = base64.b64encode(z.compress(brut) + z.flush()).decode()
def lis(motif):
    R = {}
    for f in sorted(glob.glob(motif), key=lambda f: ('mains' in f, f)):
        J = json.load(open(f)); R.update({e['id']: e for e in J} if isinstance(J, list) else J)
    return R
M = lis('out/seq/sequence-*.json'); REP = lis('out/seq/reparations-*.json')
CL = {1.5: 1.5, 2: 1.5, 2.5: 2, 3: 2.5, 4: 3, 6: 4}
def outil(o, e, n):
    q = e.get('quoi', ''); f = 'fraisée' in q; b = 'bombée' in q; m = o['M'] if 'M' in o else 4; t = o.get('outil', '')
    if 'crou' in q and m >= 6 and n.startswith('visserie_socle'): return 'douille de 10'
    c = {2: '1,5 ou cruciforme' if False else '1,5', 2.5: '2', 3: '2' if f else '2,5', 4: '2,5' if f or b else '3', 6: '4'}.get(m, '3'); return ('clé coudée de ' if 'cle' in t or 'coud' in t else 'embout long de ' if 'long' in t else 'tournevis de ') + c
sens = {(0, 0, 1): 'vers le haut', (0, 0, -1): 'vers le bas', (1, 0, 0): 'vers l’avant', (-1, 0, 0): 'vers l’arrière', (0, 1, 0): 'par la gauche', (0, -1, 0): 'par la droite'}
def direction(e):
    if e.get('sans_prise'): return ('' if e['sans_prise'].startswith(('par', 'tout')) else 'avec ') + e['sans_prise']
    c = e.get('sortie', {}).get('chemin') or []
    if any(x[0] == 'r' for x in e.get('trajet') or []): return 'en tournant'
    if not c: return ''
    d = np.array(c[-1][0]); k = min(sens, key=lambda s: -np.dot(s, d)); return sens[k] if np.dot(k, d) > .95 else 'en biais'
def voie(e):
    if e.get('trajet'): return [['r', *[round(x, 1) for x in g[1:]]] if g[0] == 'r' else [round(x, 1) for x in g[1]] for g in e['trajet']]
    c = e.get('sortie', {}).get('chemin') or []; return [[round(x * t) for x in d] for d, t in c] or None
def commun(e, r):
    r = {**r, 'trajet': e.get('trajet'), 'sans_prise': e.get('sans_prise')}
    o = dict(n=e.get('note', ''), q=e.get('quoi', ''), h=e.get('tient', ''), w=voie(r), gr=r.get('masse', 0), sens=direction(r)); o['g2'] = 1 if r.get('deux_mains') and r.get('masse', 0) > 1200 else 0
    o['p'] = [[[round(x) for x in p['p']], [round(float(x), 2) for x in p['d']], p['nom']] for p in e.get('prises', [])]; return {k: v for k, v in o.items() if v not in ('', None, [], 0)}
def sort(v): return [0, 0, 1] if v['nom'] in ECROUS else [round(-x, 2) + 0. for x in v['d']]          # the way out, head first: against the driving direction, and always up for a nut
def visser(r, e): return [[I[v['nom']], sort(v), v['L'], outil(v, e, v['nom'])] for v in r.get('vis', []) if isinstance(v, dict)]
S = []
for e in SQ.ETAPES:
    r = M[e['id']]; t, n = DEFAIRE[e['id']]; o = dict(i=e['id'], s=e['sachet'], t=e['titre'], d=t, m=[I[x] for x in TAB(e.get('mob', []))], v=visser(r, e), **commun(e, r)); n and o.update(nd=n)
    if e.get('banc'): o['b'] = 1 if e['banc'] is None else e['banc']
    if e.get('poser'): o['o'] = e['poser']
    S.append(o)
def compte(L):
    C = Counter()
    for q in L:
        for x in re.split(r', (?=\d+ )', q):
            m = re.match(r'(\d+) (.+)', x)
            if m: C[m[2].replace(' fraisées', ' fraisée').replace(' bombées', ' bombée').replace('écrous', 'écrou')] += int(m[1])
    pl = lambda k: k.replace('fraisée', 'fraisées').replace('bombée', 'bombées').replace('écrou', 'écrous'); return ', '.join(f'{c}\u00a0{(pl(k) if c > 1 else k)}'.replace(' × ', '\u00a0×\u00a0') for k, c in C.items())
R = []
for nom, ops in RP.REP.items():
    if nom not in REP: print('sans résultat :', nom); continue
    L = []; X = REP[nom]; T = list(RP.deroule(ops)); assert len(T) == len(X), nom
    for (e, reste, mob, vis, etat), r in zip(T, X):
        dit = DEFAIRE[e['etape']]; propre_ = e.get('titre') != next(s['titre'] for s in SQ.ETAPES if s['id'] == e['etape']); q = commun({**e, 'note': e.get('note', '') if e.get('note') != next(s.get('note', '') for s in SQ.ETAPES if s['id'] == e['etape']) else dit[1]}, r); L.append(dict(t=e['titre'] if propre_ else dit[0], m=[I[x] for x in mob], r=[I[x] for x in reste if x in I], v=visser(r, e), **({'b': 1} if e.get('banc') else {}), **q))
    R.append(dict(nom=nom, ops=L, vis=compte([o.get('q', '') for o in L])))
sac = [[*SQ.SACHETS[k][:3], SQ.SACHETS[k][3], compte([e.get('quoi', '') for e in SQ.ETAPES if e['sachet'] == k])] for k in SQ.SACHETS]
J = dict(noms=noms, geo=geo, pal=pal, etapes=S, sachets=sac, rep=R, outils={}, **json.load(open('schema-textes.json')))
t = open('schema.html').read().replace('/*DATA*/', json.dumps(J, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')).replace('/*GEO*/', g); open('../schema.html', 'w').write(t)
print('triangles', sum(x[2] for x in geo), 'sommets', len(V), '| géométrie', len(g) // 1024, 'Ko, données', len(json.dumps(J, ensure_ascii=False, separators=(',', ':')).encode()) // 1024, 'Ko, page', len(t.encode()) // 1024, 'Ko')
