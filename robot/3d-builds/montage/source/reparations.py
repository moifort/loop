"""Changing one part on the finished robot: what has to come off, in order, checked move by move like the assembly.
./run.sh reparations.py [name of a repair...] [--mains]       -> out/seq/reparations*.json
An operation: 'body' = undo the step of sequence.py that put it on; '@bench' = take a finished block off; '>bench' = go on at the table with that block; (op, dict) = same with changes (plus = bodies that leave with it)"""
import sys, json; from verifie import *; import sequence as SQ
Y, NY, X, NX, Z = [0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1]
HUB = [('t', [12, 0, -12]), ('t', [0, 0, -12]), ('r', -197.63, 1158.93, 54), ('t', [12, 0, -12]), ('t', [8, 0, 0]), ('r', -177.63, 1146.93, 6), ('t', [4, 0, 0]), ('t', [4, 0, -4]), ('r', -169.63, 1142.93, 6), ('t', [4, 0, 0]), ('r', -165.63, 1142.93, 6), ('t', [4, 0, -4]), ('t', [8, 0, 0]), ('t', [12, 0, -12]), ('t', [4, 0, 0]), ('t', [28, 0, -28])]          # found by plan2d.py: it tips by 72 degrees while it goes out
CLE = dict(sans_prise='une clé coudée dans un trou de vis'); PAL = dict(sans_prise='deux vis remises dans le palonnier, qui servent de poignée'); JOUES = ('@caméra', dict(sans_prise='par ses deux joues, du bout des doigts'))          # the cheeks were tried with three hands in gestes.py
HAUT = dict(plus=['@S3', 'prises_j2', 'poignee_j2', 'vis_j2s3'], deux_mains=True); AV = dict(plus=['couvercles_avant_bras#0', 'couvercles_avant_bras#1', 'vis_tambours_avant_bras#0', 'vis_tambours_avant_bras#1'])
bras = [('capot_j4', CLE), ('couvercles_bras#0', dict(mob=['couvercles_bras#0', 'couvercles_bras#1'], vis=['vis_tambours_bras#0', 'vis_tambours_bras#1'], quoi='2 M2 × 8')), ('cables_bras', dict(note='Débrancher J4 et la nappe, dérouler les cinq fils.')), ('@avant-bras', dict(AV, libre=False, titre='Sortir l’avant-bras de J4'))]
REP = {
 'Batterie': [('faisceau_energie', dict(gaines=[])), ('batterie', dict(deux_mains=False))],
 'Roue': ['@roue avant_gauche', '>roue avant_gauche', ('roue_avant_gauche', dict(mob=['roue_avant_gauche'], libre=False, chemin=[Y], titre='Dévisser la roue de son moyeu'))],
 'Moteur de roue': ['@roue avant_gauche', ('faisceau_cassette_avant#3', dict(mob=[], libre=True, titre='Débrancher le moteur gauche, par le dessus', prises=[SQ.f('moteur gauche, sur la carte', (231, -50.2, 84), Z, 9, 6.2, 6.5)])), ('moteur_avant_gauche', dict(mob=['moteur_avant_gauche', 'faisceau_cassette_avant#3'], libre=False, chemin=[Y], titre='Tirer le moteur par la gauche, avec son câble', prises=[], sans_prise='une vis M3 dans son arbre, qui sert de poignée'))],
 'Pi 5 et SSD': [('calculateur', dict(note='Débrancher d’abord l’USB du S.'))],
 'Carte mère': ['calculateur', ('carte_mere', dict(note='Débrancher les sept prises : les numéros sont sur les gaines.'))],
 'Carte de bord': [('carte_avant', dict(titre='Débrancher les huit prises et la grosse, déclipser la carte avant', prises=[], trajet=[('t', [0, 0, 12]), ('t', [200, 0, 0])], clip=5))],
 'LiDAR': ['lidar'], 'Arrêt d’urgence': ['arret_urgence'],
 'Poignée J1': ['poignee_j1'], 'Caméra de tête': [JOUES], 'Hub USB': [JOUES, ('support_hub', dict(titre='Dévisser le hub, le sortir par la fenêtre de la caméra', trajet=HUB, clip=5, sans_prise='tout seul : la fenêtre regarde vers le bas, il glisse dans la main'))],
 'Caméra de main': ['tiroir_camera'], 'Gants': ['gant_fixe'],
 'Moteur J1': ['poignee_j1', ('@S2', HAUT), 'prise_s1#2', 'couvercle_j1', '@J1'],
 'Moteur J2': ['poignee_j2', '@S3', 'prise_s2#1', 'couvercle_j2', '@J2'],
 'Moteur J3': ['poignee_j2', '@S3', '>S3', 'pivot_j3', 'capot_j3', 'couvercle_s3', ('cables_s3#0', dict(titre='Dérouler les cinq fils de J3', gaines=[], mob=[])), ('@haut', {}), '>haut', ('moteur_j3', dict(mob=['moteur_j3'], titre='Débrancher et sortir le moteur J3 par la gauche'))],
 'Moteur J4': bras + [('moteur_j4', dict(mob=['moteur_j4'], titre='Sortir le moteur J4 par la gauche', trajet=[('t', [0, 160, 0])]))],
 'Moteur J5': [('capot_j5', CLE), ('cables_avant_bras', dict(note='Dérouler les cinq fils, débrancher J5.')), ('@poignet', dict(plus=['@main', 'cables_poignet', 'cables_main', 'prise_camera', 'tiroir_camera', 'camera_prise', 'gant_fixe', 'gant_mobile', 'visserie_paume#3', 'visserie_paume#4', 'visserie_paume#5', 'visserie_paume#6'])), ('moteur_j5', dict(mob=['moteur_j5', 'visserie_poignet#2', 'visserie_poignet#3'], libre=False, titre='Dévisser et sortir le moteur J5', trajet=None, chemin=[Y, NY], **PAL))],
 'Moteur J6': ['tiroir_camera', 'prise_camera', ('@main', dict(plus=['gant_fixe', 'gant_mobile'], pose=dict(j7=60))), 'cables_poignet', ('capot_j5', CLE), ('@poignet', dict(plus=[])), '>poignet', ('moteur_j6', dict(mob=['moteur_j6'], libre=False, titre='Dévisser et sortir le moteur J6'))],
 'Moteur J7': [('doigt', dict(plus=['gant_mobile'], sans_prise='par le gant, entre le pouce et l’index')), ('moteur_j7', dict(mob=['moteur_j7', 'visserie_doigt#0', 'visserie_doigt#1'], libre=False, chemin=[Y], titre='Dévisser et sortir le moteur J7', **PAL))],
}
def groupes():
    G = {}
    for e in SQ.ETAPES:
        if e.get('banc'): G.setdefault(e['banc'], []).extend(TAB(e.get('mob', [])) + (G.get(e['poser'], []) if e.get('poser') else []) + TAB(e.get('vis', [])))
    return G
def deroule(ops):
    """the operations with what is there after each one"""
    G = groupes(); etat = list(TOUT); banc = None
    def grp(L): return sum((G[x[1:]] if x[0] == '@' else TAB(x) for x in L), [])
    for op in ops:
        op, c = op if isinstance(op, tuple) else (op, {}); c = dict(c)
        if op[0] == '>': etat = [n for n in G[op[1:]]]; banc = op[1:]; continue
        s = next(e for e in SQ.ETAPES if (e.get('poser') == op[1:] if op[0] == '@' else op in [y for x in TAB(e.get('mob', [])) for y in (x, nu(x))])); e = {**{k: v for k, v in s.items() if k not in ('banc', 'poser', 'deux_mains', 'tient')}, **c}; plus = grp(e.pop('plus', [])); vis = [n for n in TAB(e.get('vis', [])) if n in etat]
        mob = [n for n in dict.fromkeys((G[op[1:]] if op[0] == '@' else []) + TAB(e.get('mob', [])) + plus) if n in etat and n not in vis]; e = {k: v for k, v in e.items() if v is not None}; e.update(etape=s['id'], banc=banc); reste = [n for n in etat if n not in mob and n not in vis]; yield e, reste, mob, vis, list(etat); etat = reste
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')] or list(REP); mains = '--mains' in sys.argv; tb, cd = At.table, At.coude; T = {}
    for nom in a:
        R = T[nom] = []
        for i, (e, *x) in enumerate(deroule(REP[nom])):
            e['id'] = f'{i + 1}'; At.table, At.coude = (tb, cd) if not e.get('banc') else ((lambda p: np.full(p.shape[:-1], 99.)), (lambda R, o, **k: None)); r = verifie(e, *x, mains=mains); R.append({**propre(e), 'mob': x[1], 'vis_n': x[2], **propre(r)})
            print(f"{'OK ' if not r['pb'] else 'PB '}{nom[:16]:17s}{e['id']}. {e['titre'][:66]:66s} {r['masse']:6d} g  vis {len(r['vis'])}  " + (' puis '.join(f'{NOMD(np.array(d))} {t:.0f}' for d, t in r['sortie']['chemin']) if 'sortie' in r else 'suivi ' + str(r['trajet']) if 'trajet' in r else '-') + f"  {r['s']} s", *('      ' + p for p in r['pb']), sep='\n', flush=True)
    f = 'out/seq/reparations' + ('-mains' if mains else '') + (f'-{len(a)}-{abs(hash(a[0])) % 997}' if len(a) < len(REP) else '') + '.json'; json.dump(T, open(f, 'w'), indent=1, ensure_ascii=False)
