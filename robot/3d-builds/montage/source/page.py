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
M = lis('out/seq/sequence-*.json'); REP = lis('out/seq/reparations*.json')
CL = {1.5: 1.5, 2: 1.5, 2.5: 2, 3: 2.5, 4: 3, 6: 4}
def outil(o, e, n):
    q = e.get('quoi', ''); f = 'fraisée' in q; b = 'bombée' in q; m = o['M'] if 'M' in o else 4; t = o.get('outil', '')
    if 'crou' in q and m >= 6 and n.startswith('visserie_socle'): return 'douille de 10'
    c = {2: '1,5', 2.5: '2', 3: '2' if f else '2,5', 4: '2,5' if f or b else '3', 6: '4'}.get(m, '3')
    return ('clé coudée de ' if 'cle' in t or 'coud' in t else 'embout long de ' if 'long' in t else 'tournevis de ') + c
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
# difficulty, 1 to 5: points for what the check measured (screws, tools, weight, two people, turning way in, coiled wires, plugs, narrow place), then rounded
def compte_vis_q(q): return sum(int(m[1]) for m in (re.match(r'(\d+) ', x) for x in re.split(r', (?=\d+ )', q or '')) if m)
def outils_q(q): return {re.sub(r' × [\d,]+', '', x.split(' ', 1)[1]) for x in re.split(r', (?=\d+ )', q or '') if x}
TAMBOUR = ('bagues colorées', 'dérouler le')
def g_(kg): return f'{kg:.1f}'.replace('.', ',').replace(',0', '') + ' kg'
def points(nv, no, kg, deux, courbe, tambour, gaine, np_, juste):
    s = (0 if nv == 0 else .5 if nv <= 2 else 1. if nv <= 6 else 1.5) + (.5 if no > 1 else 0) + (0 if kg < 1 else .5 if kg < 2.5 else 1. if kg < 8 else 1.8)
    return s + (1. if deux else 0) + (.8 if courbe else 0) + (1. if tambour else .4 if gaine else 0) + (0 if np_ < 3 else .5) + (.5 if juste else 0)
def lit(e, r):
    """what makes a step hard, read in the step and in its check"""
    t = (e.get('titre', '') + ' ' + e.get('note', '')).lower(); X = e.get('trajet') or []; nv = compte_vis_q(e.get('quoi', '')); P = r.get('prises') or []
    return dict(nv=nv, no=len(outils_q(e.get('quoi', ''))), kg=e.get('kg', r.get('masse', 0) / 1000), deux=bool(e.get('deux_mains') or e.get('a_deux')), courbe=any(x[0] == 'r' for x in X) or 'manchon courbe' in t, tambour=any(w in t for w in TAMBOUR), gaine=bool(e.get('gaines')),
                np_=len(e.get('prises') or []), juste=bool((r.get('prise') or {}).get('juste') or any('juste' in str(p.get('par', '')) for p in P)))
def raisons(d): return [x for x in ('à deux' if d['deux'] else '', g_(d['kg']) if d['kg'] >= 1 else '', f"{d['nv']} vis" if d['nv'] else '', 'fils à enrouler' if d['tambour'] else '', 'trajet courbe' if d['courbe'] else '', 'gaine à coucher' if d['gaine'] and not d['tambour'] else '', f"{d['np_']} prises" if d['np_'] >= 3 else '', 'place juste' if d['juste'] else '') if x]
def note_montage(e, r): d = lit(e, r); return max(1, min(5, round(1 + points(**d)))), ' · '.join(raisons(d)[:3]) or 'à la main, sans outil'
def note_maint(L, X, E_):
    """a repair: all its operations together; the hardest one, plus their number"""
    D = [lit(e, r) for e, r in zip(E_, X)]; nv = sum(d['nv'] for d in D); pire = max(points(**d) for d in D); n = len(L); s = 1 + pire * .8 + (0 if n <= 1 else .3 if n <= 2 else .8 if n <= 4 else 1.4 if n <= 6 else 2.)
    ra = [f'{n} opérations' if n > 1 else '1 opération', f'{nv} vis' if nv else 'sans vis'] + (['à deux'] if any(d['deux'] for d in D) else []) + (['fils à enrouler'] if any(d['tambour'] for d in D) else []); return max(1, min(5, round(s))), ' · '.join(ra)
# how a part comes in when the step has no single checked way (posed on the table, or several parts at once): checked by arrivees.py
SGN = lambda n: sum(float(v[:, 1].sum()) for g_, v in zip(geo, VV) if g_[0] == I[n])
FIXE = [[0, 0, .01]]; ARRIVE = {
    '1.1': dict(chassis=0, visserie_socle=(0, 0, -60)),
    '1.2': {'*': ['r', 0, 30, 180]},
    '1.8': dict(support=0, prise=(0, 80, 0)),
    **{k: dict(cassette=0, moteur=(0, -110, 0)) for k in ('2.1', '2.4')},
    '2.6': dict(lidar=(0, 0, 70), adaptateur=(0, 80, 0)),
    '3.1': {'roue': 0, '*': (0, -120, 0)},
    '3.2': {'roue': 0, '*': (0, 120, 0)},
    '4.1': {'mur': 0, 'joint': 0, '*': (0, 80, 0)},
    '4.3': {'*': (0, -80, 0)},
    '4.4': {'*': (0, -80, 0)},
    '5.2': {'*': (0, 80, 0)},
    '5.6': {'*': 0},
    '6.1': dict(moteur=0, mecanisme=(60, 0, 0), prise=(0, -80, 0), cables=0),
    '6.3': dict(moteur=0, mecanisme=(0, 0, -60), prise=(-80, 0, 0), cables=0),
    '7.1': dict(s1_4=0, axes=(0, 150, 0), s1_3=['r', 0, 462, -14]),
    '7.6': {'*': (0, -80, 0)},
    '8.1': dict(s2_1=0, index=0, s2_2=['r', 0, 984, 14], mecanisme=(0, -60, 0)),
    '8.5': {'*': (0, -80, 0)},
    '9.1': {'paume': 0, '*': (0, 110, 0)},
    '9.3': {'poignet': 0, '*': (0, 110, 0)},
    '9.4': {'avant': 0, '*': (0, 110, 0)},
    '9.9': {'gant': (40, 0, 69), '*': (0, 80, 0)},
    '9.10': dict(bras=0, embase=(0, -80, 0)),
    '9.13': {'cables': 0, '*': (100, 0, 173)},
    '10.1': dict(s3_1=0, index=0, support=(60, 0, -60), hub=(60, 0, -60)),
    '10.6': dict(tiroir=0, camera=(60, 0, -60)),
    **{k: {'*': 0} for k in ('4.6', '7.3', '8.2')},
}
def arrive(k, L):
    if k not in ARRIVE: return None
    if ARRIVE[k] is None: return {I[n]: [[0, 80 if SGN(n) > 0 else -80, 0]] for n in L}
    R = {}
    for n in L:
        v = next((v for a, v in ARRIVE[k].items() if n.startswith(a)), ARRIVE[k].get('*')); R[I[n]] = None if v is None else FIXE if v == 0 else [list(v)]
    return {n: v for n, v in R.items() if v}
S = []; BANC = {}
for e in SQ.ETAPES:
    r = M[e['id']]; t, n = DEFAIRE[e['id']]; dm, dmr = note_montage(e, r)
    o = dict(i=e['id'], s=e['sachet'], t=e['titre'], d=t, m=[I[x] for x in TAB(e.get('mob', []))], v=visser(r, e), dm=dm, dmr=dmr, **commun(e, r)); n and o.update(nd=n)
    if e.get('banc'): o['b'] = 1 if e['banc'] is None else e['banc']
    if e.get('poser'): o['o'] = e['poser']
    T_ = BANC.setdefault(e.get('banc', 'robot') or 1, []); L_ = [*TAB(e.get('mob', [])), *BANC.get(e.get('poser'), [])]; T_ += [*L_, *[noms[v[0]] for v in o['v']]]
    if 'w' not in o and (a := arrive(e['id'], L_)): o['a'] = a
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
        dit = DEFAIRE[e['etape']]; propre_ = e.get('titre') != next(s['titre'] for s in SQ.ETAPES if s['id'] == e['etape'])
        q = commun({**e, 'note': e.get('note', '') if e.get('note') != next(s.get('note', '') for s in SQ.ETAPES if s['id'] == e['etape']) else dit[1]}, r)
        L.append(dict(t=e['titre'] if propre_ else dit[0], m=[I[x] for x in mob], r=[I[x] for x in reste if x in I], v=visser(r, e), **({'b': 1} if e.get('banc') else {}), **q))
    SRC = {s['id']: s for s in SQ.ETAPES}; dr, drr = note_maint(L, X, [{**t[0], 'deux_mains': t[0].get('deux_mains', SRC[t[0]['etape']].get('deux_mains')) if r.get('masse', 0) > 900 else False} for t, r in zip(T, X)])          # what takes two people to put on takes two to take off
    R.append(dict(nom=nom, ops=L, vis=compte([o.get('q', '') for o in L]), dr=dr, drr=drr))
sac = [[*SQ.SACHETS[k][:3], SQ.SACHETS[k][3], compte([e.get('quoi', '') for e in SQ.ETAPES if e['sachet'] == k]), max(s['dm'] for s in S if s['s'] == k)] for k in SQ.SACHETS]
# Unified per-piece assembly + maintenance difficulty table (every part of Nano)
S_BY = {s['i']: s for s in S}; R_BY = {r['nom']: (idx, r) for idx, r in enumerate(R)}
CATALOGUE = [          # name, zone, assembly steps, repair of reparations.py or None and a rating given by hand
    ('Plaque et lest en acier (5 + 12 mm)', 'Socle', ['1.1', '1.2', '1.3', '1.5'], None, (5, 'tout le robot à démonter')),
    ('Équerres du pied', 'Socle', ['1.6'], None, (5, 'déposer S1, le mur et les cassettes')),
    ('Prise de charge et interrupteur', 'Socle', ['1.8', '1.9'], None, (2, '1 vis · deux écrous')),
    ('Batterie', 'Socle', ['5.6', '5.7', '5.8'], 'Batterie', None),
    ('Fusible', 'Socle', ['4.6'], 'Fusible', None),
    ('Roue Mecanum (bloc)', 'Socle', ['3.1', '3.2', '3.5', '3.6'], 'Roue', None),
    ('Moteur de roue', 'Socle', ['2.1', '2.2', '2.4', '2.5'], 'Moteur de roue', None),
    ('LiDAR', 'Socle', ['2.6'], 'LiDAR', None),
    ('Arrêt d’urgence', 'Socle', ['2.3'], 'Arrêt d’urgence', None),
    ('Raspberry Pi 5', 'Mur', ['4.5'], 'Raspberry Pi 5', None),
    ('Carte Waveshare', 'Mur', ['4.3'], 'Carte Waveshare', None),
    ('Relais', 'Mur', ['4.3'], 'Relais', None),
    ('Convertisseurs 12 V et 5 V', 'Mur', ['4.1'], 'Convertisseurs', None),
    ('Fils du mur', 'Mur', ['4.6'], None, (3, 'un fil à la fois, mur déposé')),
    ('Section S1 (coque et axes)', 'Corps en S', ['7.1', '7.2', '7.3', '7.7', '7.8'], None, (4, 'à deux · S2 et le haut à déposer')),
    ('Moteur et cartouche J1', 'Corps en S', ['6.1', '6.2', '7.4', '7.5', '7.6'], 'Moteur J1', None),
    ('Poignée électrique J1', 'Corps en S', ['8.7'], 'Poignée J1', None),
    ('Section S2 (coque)', 'Corps en S', ['8.1', '8.2', '8.6'], None, (4, 'à deux · S3 et le bras à déposer')),
    ('Moteur et cartouche J2', 'Corps en S', ['6.3', '6.4', '8.3', '8.4', '8.5'], 'Moteur J2', None),
    ('Poignée électrique J2', 'Corps en S', ['10.9'], 'Poignée J2', None),
    ('Tête et bras, d’un bloc', 'Tête S3', ['10.8', '10.9'], 'Tête et bras', None),
    ('Section S3 (coque et couvercle)', 'Tête S3', ['10.1', '10.2', '10.4'], None, (5, 'bras, pivot et faisceau de J3 à déposer')),
    ('Caméra de tête (Gemini 335)', 'Tête S3', ['10.6', '10.7'], 'Caméra de tête', None),
    ('Hub USB', 'Tête S3', ['10.1'], 'Hub USB', None),
    ('Moteur J3 (épaule)', 'Bras et pince', ['9.12', '10.3', '10.5'], 'Moteur J3', None),
    ('Bras et avant-bras (coques)', 'Bras et pince', ['9.5', '9.10', '9.11', '9.14'], None, (4, 'faisceau continu à dérouler à J3, J4 et J5')),
    ('Moteur J4 (coude)', 'Bras et pince', ['9.12', '9.13', '9.14'], 'Moteur J4', None),
    ('Moteur J5 (poignet)', 'Bras et pince', ['9.4', '9.6', '9.7'], 'Moteur J5', None),
    ('Moteur J6 (roulis)', 'Bras et pince', ['9.3', '9.8'], 'Moteur J6', None),
    ('Moteur J7 et doigt mobile', 'Bras et pince', ['9.1', '9.2'], 'Moteur J7', None),
    ('Caméra de main', 'Bras et pince', ['9.9'], 'Caméra de main', None),
    ('Gants', 'Bras et pince', ['9.9'], 'Gants', None),
]
pieces = []
for nom, zone, ets, rep_nom, m_man in CATALOGUE:
    pire = max((S_BY[k] for k in ets), key=lambda x: x['dm'])
    if rep_nom:
        ri, rr = R_BY[rep_nom]; dr, drr = rr['dr'], rr['drr']
    else:
        ri, (dr, drr) = -1, m_man
    pieces.append(dict(nom=nom, zone=zone, dm=pire['dm'], dmr=f"étape {pire['i']} · {pire['dmr']}", dr=dr, drr=drr, ri=ri, et=ets[0]))
J = dict(noms=noms, geo=geo, pal=pal, etapes=S, sachets=sac, rep=R, pieces=pieces, outils={}, **json.load(open('schema-textes.json')))
t = open('schema.html').read().replace('/*DATA*/', json.dumps(J, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')).replace('/*GEO*/', g); open('../schema.html', 'w').write(t)
print('triangles', sum(x[2] for x in geo), 'sommets', len(V), '| géométrie', len(g) // 1024, 'Ko, données', len(json.dumps(J, ensure_ascii=False, separators=(',', ':')).encode()) // 1024, 'Ko, page', len(t.encode()) // 1024, 'Ko')
