"""Changing one part on the finished robot: what has to come off, in order, checked move by move like the assembly.
./run.sh reparations.py [name of a repair...] [--mains]       -> out/seq/reparations*.json
An operation: 'body' = undo the step of sequence.py that put it on; '@bench' = take a finished block off; '>bench' = go on at the table with that block; (op, dict) = same with changes (plus = bodies that leave with it)"""
import sys, json; from verifie import *; import sequence as SQ
Y, NY, X, NX, Z = [0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1]
HUB = [('t', [12, 0, -12]), ('t', [0, 0, -12]), ('r', -197.63, 1158.93, 54), ('t', [12, 0, -12]), ('t', [8, 0, 0]), ('r', -177.63, 1146.93, 6), ('t', [4, 0, 0]), ('t', [4, 0, -4]), ('r', -169.63, 1142.93, 6), ('t', [4, 0, 0]), ('r', -165.63, 1142.93, 6), ('t', [4, 0, -4]), ('t', [8, 0, 0]), ('t', [12, 0, -12]), ('t', [4, 0, 0]), ('t', [28, 0, -28])]          # found by plan2d.py: it tips by 72 degrees while it goes out
ENC = dict(sans_prise='le tournevis de 2,5 dans l’encoche du capot')
PAL = dict(sans_prise='deux vis remises dans le palonnier, qui servent de poignée')
JOUES = ('@caméra', dict(sans_prise='par ses deux joues, du bout des doigts'))          # the cheeks were tried with three hands in gestes.py
HAUT = dict(plus=['@S3', 'prises_j2', 'poignee_j2', 'vis_j2s3'], deux_mains=True)
AV = dict(plus=['couvercles_avant_bras#0', 'couvercles_avant_bras#1', 'vis_tambours_avant_bras#0', 'vis_tambours_avant_bras#1'])      # its two covers leave with it, screwed
ROUE_AG = ['palier_avant_gauche', 'roue_avant_gauche', *[f'essieu_avant_gauche#{k}' for k in range(5)]]
TIRE_ROUE = ('visserie_socle#23', dict(mob=ROUE_AG + ['visserie_socle#23'], vis=['visserie_socle#11', 'visserie_socle#13'], quoi='2 M4 × 40', chemin=[Y], libre=False, titre='Desserrer la plaquette, tirer la roue avant gauche'))
bras = [
    ('capot_j4', dict(mob=['capot_j4'], vis=SQ.A(2, 3), quoi='2 M3 × 6', chemin=[NY], titre='Ouvrir le tambour J4', **ENC)),
    ('couvercles_bras#0', dict(mob=['couvercles_bras#0', 'couvercles_bras#1'], vis=SQ.B(0, 1), quoi='2 M2 × 8', chemin=[NY], titre='Dévisser les deux couvercles du bras')),
    ('cables_bras', dict(mob=['cables_bras'], vis=[], quoi='', libre=True, titre='Débrancher J4 et dérouler le faisceau')),
    ('@avant-bras', dict(AV, mob=[], vis=[], quoi='', libre=False, chemin=[tuple(SQ.UA)], titre='Sortir l’avant-bras de J4')),
]
REP = {
 'Batterie': [('@batterie', dict(mob=[], deux_mains=False, titre='Couper l’interrupteur, débrancher, ouvrir les sangles, tirer le ruban orange', prises=[SQ.f('batterie', (-103.7, 96, 102.2), Y, 12.8, 8.4, 18)]))],
 'Fusible': [('porte_fusibles', dict(mob=[], vis=[], quoi='', libre=True, titre='Tirer le fusible à la pince, sans rien démonter', note='12 V : bloc bleu, à droite. 24 V : tablette derrière la batterie. 25 A : sur la queue de la batterie.'))],
 'Roue': [TIRE_ROUE, '>roue avant_gauche', ('roue_avant_gauche', dict(mob=['roue_avant_gauche'], vis=[f'essieu_avant_gauche#{k}' for k in range(1, 5)], quoi='4 M4 × 16', libre=False, chemin=[Y], titre='Dévisser la roue de son moyeu'))],
 'Moteur de roue': [TIRE_ROUE,
                    ('moteur_avant_gauche', dict(mob=['moteur_avant_gauche'], libre=False, chemin=[Y], titre='Tirer le moteur par la gauche, débrancher son lien en main', prises=[], note='', sans_prise='une vis M3 dans son arbre, qui sert de poignée'))],
 'Raspberry Pi 5': [('calculateur', dict(mob=['calculateur'], titre='Débrancher ses quatre USB et son alimentation, le dévisser', chemin=[NY], note='La prise des capteurs se débranche le Pi en main. La carte microSD, elle, sort par l’arrière sans rien démonter.',
                     prises=[SQ.f('USB de la carte du bras', (142, -105.7, 98), X, 7.2, 14, 14, Y), SQ.f('USB du LiDAR', (126, -105.7, 79), X, 7.2, 14, 8, Y), SQ.f('USB du S', (126, -97.9, 98), X, 7.2, 14, 8, Y), SQ.f('USB de la carte des roues', (126, -97.9, 79), X, 7.2, 14, 8, Y), SQ.f('alimentation', (41.2, -108.5, 137), Z, 12.4, 10, 10)]))],
 'Carte Waveshare': [('cartes_servo#0', dict(mob=['cartes_servo#0'], libre=False, trajet=[('t', [0, -70, 0])], clip=60, sans_prise='par ses deux petits côtés, les crochets écartés', titre='Débrancher ses cinq prises, écarter ses deux crochets, la tirer droit', note='Remettre le cavalier sur B.'))],
 'Relais': [('relais', dict(mob=['relais'], libre=False, trajet=[('t', [0, -70, 0])], clip=60, sans_prise='par le relais, les crochets écartés', titre='Écarter ses deux crochets, sortir le relais et son embase, en changer', note='Quatre cosses, un fil à la fois.'))],
 'Convertisseurs': [('@batterie', dict(mob=[], trajet=None, libre=True, plus=[], deux_mains=False, titre='Débrancher la batterie', prises=[SQ.f('batterie', (-103.7, 96, 102.2), Y, 12.8, 8.4, 18)], reste=True)), 'prise_pied_mobile',
                    ('attaches_cables#0', dict(mob=['attaches_cables'], gaines=[], titre='Débrancher cinq prises, sortir les câbles et les attaches')), ('prise_pied_fixe', dict(titre='Déclipser la prise du pied et la tablette')),
                    ('@mur', dict(mob=[], deux_mains=False, titre='Lever le mur d’un bloc')), '>mur', ('convertisseur', dict(mob=['convertisseur', 'convertisseur_5v'], vis=['vis_mur#1', 'vis_mur#3', 'vis_mur#8', 'vis_mur#12'], quoi='2 M4 × 8, 2 M3 × 6', libre=False, chemin=[Y], titre='Dévisser le convertisseur, à l’établi'))],
 'LiDAR': [('lidar', dict(mob=['lidar'], vis=[], gaines=[], libre=True,
                          prises=[SQ.f('LiDAR', (-222, 8, 127), X, 10, 4.8, 5, Y, main=True)],
                          titre='Déclipser le LiDAR et le débrancher en main'))],
 'Arrêt d’urgence': [('arret_urgence', dict(mob=['arret_urgence', 'faisceau_arret'], titre='Déclipser l’arrêt d’urgence'))],
 'Poignée J1': ['poignee_j1'],
 'Poignée J2': [('poignee_j2', dict(titre='Tirer la poignée J2 (1 XT30 + USB-C)'))],
 'Tête et bras': [('poignee_j2', dict(titre='Tirer la poignée J2')), ('@S3', dict(titre='Soulever S3 et le bras d’un bloc, à deux'))],
 'Caméra de tête': [JOUES],
 'Hub USB': [JOUES, ('support_hub', dict(mob=['support_hub', 'hub_usb#0', 'hub_usb#1'], vis=['vis_hub'], quoi='2 M3 × 8', libre=False, titre='Dévisser le hub, le sortir par la fenêtre de la caméra', trajet=HUB, clip=5, sans_prise='tout seul : la fenêtre regarde vers le bas, il glisse dans la main'))],
 'Caméra de main': [('tiroir_camera', dict(mob=['tiroir_camera', 'camera_prise'], titre='Tirer le tiroir de la caméra de main'))],
 'Gants': [('gant_fixe', dict(mob=['gant_fixe', 'gant_mobile'], titre='Retirer les deux gants'))],
 'Moteur J1': ['poignee_j1', ('@S2', HAUT), ('prise_s1#2', dict(mob=['prise_s1#2'], vis=[], quoi='', libre=True, titre='Tirer la languette, débrancher le moteur J1')), ('couvercle_j1', dict(mob=['couvercle_j1'])), '@J1'],
 'Moteur J2': [('poignee_j2', dict(titre='Tirer la poignée J2')), '@S3', ('prise_s2#1', dict(mob=['prise_s2#1'], vis=[], quoi='', libre=True, titre='Déclipser et débrancher le moteur J2')), ('couvercle_j2', dict(mob=['couvercle_j2'])), '@J2'],
 'Moteur J3': [('poignee_j2', dict(titre='Tirer la poignée J2')), '@S3', '>S3',
               ('pivot_j3', dict(mob=['pivot_j3'], vis=SQ.B(4, 5, 6), quoi='3 M3 × 18', chemin=[NY], titre='Dévisser le pivot J3')),
               ('capot_j3', dict(mob=['capot_j3', 'roulement_j3', 'butee_j3'], vis=SQ.S3(2, 3, 4), quoi='3 M2 × 6', chemin=[NY], titre='Ôter le capot J3 et son roulement')),
               ('couvercle_s3', dict(mob=['couvercle_s3'], vis=SQ.S3(0, 1), quoi='2 M2 × 6', gaines=[], chemin=[(-1, 1, -1)], titre='Dévisser le couvercle de S3', note='Clé coudée de 1,5, par l’intérieur de la fourche.')),
               ('cables_s3#0', dict(titre='Dérouler le faisceau de J3', gaines=[], mob=[], vis=[], quoi='', libre=True)),
               ('@haut', {}), '>haut',
               ('moteur_j3', dict(mob=['moteur_j3'], vis=[], quoi='', trajet=[('t', [0, 160, 0])], titre='Débrancher et sortir le moteur J3 par la gauche'))],
 'Moteur J4': bras + [('moteur_j4', dict(mob=['moteur_j4'], vis=[], quoi='', titre='Sortir le moteur J4 par la gauche', trajet=[('t', [0, 160, 0])]))],
 'Moteur J5': [('capot_j5', dict(mob=['capot_j5'], vis=SQ.P(4, 5), quoi='2 M3 × 5', chemin=[NY], titre='Ouvrir le tambour J5', **ENC)),
               ('cables_avant_bras', dict(mob=['cables_avant_bras'], vis=[], quoi='', libre=True, titre='Dérouler le faisceau de J5, débrancher J5 et J6')),
               ('@poignet', dict(plus=['@main', 'cables_poignet', 'cables_main', 'prise_camera', 'tiroir_camera', 'camera_prise', 'gant_fixe', 'gant_mobile', 'visserie_paume#3', 'visserie_paume#4', 'visserie_paume#5', 'visserie_paume#6'])),
               ('moteur_j5', dict(mob=['moteur_j5', 'visserie_poignet#2', 'visserie_poignet#3'], vis=SQ.A(4, 5), quoi='2 M2 × 8 fraisées', libre=False, titre='Dévisser et sortir le moteur J5', trajet=None, chemin=[Y, NY], **PAL))],
 'Moteur J6': [('tiroir_camera', dict(mob=['tiroir_camera', 'camera_prise'], titre='Tirer le tiroir de la caméra de main')),
               ('prise_camera', dict(mob=['prise_camera'], titre='Débrancher J7, sortir la prise USB-C de la paume')),
               ('@main', dict(mob=[], plus=['gant_fixe', 'gant_mobile'], pose=dict(j7=60), titre='Dévisser la main, doigt ouvert (tournevis 2,5 × 125)')),
               ('cables_poignet', dict(mob=['cables_poignet', 'cables_main'], vis=[], quoi='', libre=True, titre='Dérouler le faisceau de J6')),
               ('capot_j5', dict(mob=['capot_j5'], vis=SQ.P(4, 5), quoi='2 M3 × 5', chemin=[NY], titre='Ouvrir le tambour J5', **ENC)),
               ('@poignet', dict(plus=[])), '>poignet',
               ('moteur_j6', dict(mob=['moteur_j6'], vis=SQ.P(0, 1), quoi='2 M2 × 6', libre=False, chemin=[Y], titre='Dévisser et sortir le moteur J6'))],
 'Moteur J7': [('doigt', dict(plus=['gant_mobile'], sans_prise='par le gant, entre le pouce et l’index')),
               ('moteur_j7', dict(mob=['moteur_j7', 'visserie_doigt#0', 'visserie_doigt#1'], vis=SQ.M(0, 1), quoi='2 M2 × 6', libre=False, chemin=[Y], titre='Dévisser et sortir le moteur J7', **PAL))],
}
def groupes():
    G = {'roue avant_gauche': list(ROUE_AG)}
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
        s = next(e for e in SQ.ETAPES if (e.get('poser') == op[1:] if op[0] == '@' else op in [y for x in TAB(e.get('mob', [])) for y in (x, nu(x))]))
        e = {**{k: v for k, v in s.items() if k not in ('banc', 'poser', 'deux_mains', 'tient')}, **c}
        plus = grp(e.pop('plus', [])); vis = [n for n in TAB(e.get('vis', [])) if n in etat]
        mob = [n for n in dict.fromkeys((G[op[1:]] if op[0] == '@' else []) + TAB(e.get('mob', [])) + plus) if n in etat and n not in vis]
        e = {k: v for k, v in e.items() if v is not None}; e.update(etape=s['id'], banc=banc); garde = e.pop('reste', False); mob, vis = ([], []) if garde else (mob, vis); reste = [n for n in etat if n not in mob and n not in vis]
        yield e, reste, mob, vis, list(etat); etat = reste
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')] or list(REP); mains = '--mains' in sys.argv; tb, cd = At.table, At.coude; T = {}
    for nom in a:
        R = T[nom] = []
        for i, (e, *x) in enumerate(deroule(REP[nom])):
            e['id'] = f'{i + 1}'; At.table, At.coude = (tb, cd) if not e.get('banc') else ((lambda p: np.full(p.shape[:-1], 99.)), (lambda R, o, **k: None)); r = verifie(e, *x, mains=mains); R.append({**propre(e), 'mob': x[1], 'vis_n': x[2], **propre(r)})
            print(f"{'OK ' if not r['pb'] else 'PB '}{nom[:16]:17s}{e['id']}. {e['titre'][:66]:66s} {r['masse']:6d} g  vis {len(r['vis'])}  " + (' puis '.join(f'{NOMD(np.array(d))} {t:.0f}' for d, t in r['sortie']['chemin']) if 'sortie' in r else 'suivi ' + str(r['trajet']) if 'trajet' in r else '-') + f"  {r['s']} s", *('      ' + p for p in r['pb']), sep='\n', flush=True)
    f = 'out/seq/reparations' + ('-mains' if mains else '') + (f'-{len(a)}-{abs(hash(a[0])) % 997}' if len(a) < len(REP) else '') + '.json'; json.dump(T, open(f, 'w'), indent=1, ensure_ascii=False)
