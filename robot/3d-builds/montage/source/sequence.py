"""Nano, from the bare parts to the finished robot, in 14 bags. Bottom to top, arm last; taking it apart is the same list read backwards.
./run.sh verifie.py sequence.py [first last] [--mains]      the format of a step is in verifie.py; `quoi` = screws as bought (count, size), checked against the screws drawn"""
import math, numpy as np
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); NX, NY, NZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
def f(nom, p, d, large, epais, long, travers=X, **k): return dict(nom=nom, p=p, d=d, large=large, epais=epais, long=long, travers=travers, **k)
UA, UB = np.array([.5, 0, .8660254]), np.array([.5, 0, -.8660254])
SACHETS = {1: ('Le plateau', 'La plaque, le lest et les équerres du pied, sur deux cales', 'Secouer : rien ne bouge.', 2),
           2: ('La cassette avant', 'Un bloc câblé : deux moteurs, trois sondes, centrale, arrêt d’urgence', 'Au PC : deux moteurs, trois sondes et la centrale répondent.', 1),
           3: ('La cassette arrière', 'Un bloc câblé : deux moteurs, trois sondes, LiDAR', 'Au PC : deux moteurs et trois sondes répondent, le LiDAR tourne.', 1),
           4: ('Les quatre roues', 'Quatre blocs prêts à glisser : palier, axe, roue', 'Tourner chaque roue à la main. Vus de dessus, les galets dessinent un X.', 1),
           5: ('Le socle roulant', 'Cassettes, roues et sondes de côté sur le plateau', 'Chaque roue tourne sans toucher un fil.', 1),
           6: ('Le mur froid', 'La carte mère et le Pi vissés sur leur radiateur', 'Alimentation limitée à 1 A : le Pi démarre.', 1),
           7: ('Le socle câblé', 'Mur posé, prises branchées, socle au sol, batterie dedans', 'Roues sur cales : elles tournent, l’arrêt d’urgence les coupe. Puis débrancher la batterie et coiffer la prise.', 2),
           8: ('Les cartouches J1 et J2', 'Deux moteurs avec leur verrou, leur moyeu et leur butée', 'Sans courant le verrou tient, avec courant il s’ouvre.', 1),
           9: ('S1 debout', 'La première section, sur ses deux axes', 'Aucun jeu au pied. J1 répond.', 2),
           10: ('S2 sur S1', 'Le S à mi-hauteur', 'Petit mouvement de J1, puis verrou fermé.', 2),
           11: ('La main et le poignet', 'La pince et son moteur, le poignet et le sien', 'Ouvrir et fermer J7, tourner J6.', 1),
           12: ('L’avant-bras', 'Avant-bras complet, main montée, fils enroulés à J5 et J6', 'J5 et J6 de butée à butée : les fils restent libres.', 1),
           13: ('S3 et le bras, à plat', 'Tout le haut assemblé sur la table', 'Cinq moteurs lus, deux images, J3 et J4 sur toute leur course.', 2),
           14: ('Le haut sur le S', 'Nano entier', 'Bras tenu : chaque axe, puis l’arrêt d’urgence.', 2)}
def cassette(k, nom, s, N):
    """bags 2 and 3; N = numbers of the bodies of the harness: right motor, left motor, corner left, centre, corner right, side left, side right"""
    q, C, c = ('avant', 'cassette_avant', 'cassette avant') if s > 0 else ('arriere', 'cassette_arriere', 'cassette arrière'); F = lambda *i: [f'faisceau_{C}#{N[j]}' for j in i]; e = dict(avant='avant', arriere='arrière')[q]; S = (9, 8, 7) if s > 0 else (2, 1, 0); T = lambda *j: [f'{C}.{TR[q][i]}' for i in j]
    L = [dict(id=f'{k}.1', banc=f'moteur {e} droit', titre=f'Brancher le câble court sur le moteur {e} droit', mob=[f'moteur_{q}_droite', *F('md')], libre=True, prises=[f('moteur droit', (s * 238, -13, 46.5), Y, 6, 4, 5, main=True)], note='Moteur en main, son numéro déjà réglé et collé.'),
         dict(id=f'{k}.2', banc=f'moteur {e} gauche', titre=f'Brancher le câble long sur le moteur {e} gauche', mob=[f'moteur_{q}_gauche', *F('mg')], libre=True, prises=[f('moteur gauche', (s * 238, 13, 53.5), NY, 6, 4, 5, main=True)]),
         dict(id=f'{k}.3', banc=c, titre=f'Poser la {c}, passer le câble de la sonde de côté gauche', mob=[C, *F('lg')], libre=True, gaines=T('lg'), note='Il passe sous le tablier, de la carte vers la gauche.'),
         dict(id=f'{k}.4', banc=c, titre='Glisser le moteur droit par la droite', poser=f'moteur {e} droit', chemin=[NY], note='Aucune vis : la poche le tient, puis le bloc de roue.'),
         dict(id=f'{k}.5', banc=c, titre='Glisser le moteur gauche par la gauche', poser=f'moteur {e} gauche', chemin=[Y], note='Son câble ressort au-dessus de la cassette.')]
    son = [dict(id=f'{k}.6', banc=c, titre='Descendre les trois sondes, déjà branchées', mob=[f'sondes#{i}' for i in S] + F('cg', 'c', 'cd'), trajet=[('t', [0, 0, 80])], clip=3.5, sans_prise='une clé de 2,5 dans l’encoche, sous la sonde', gaines=T('cg', 'c', 'cd'), note='Brancher chaque sonde en main, puis la descendre dans sa rainure jusqu’au cran.', prises=[f('sonde centre', (s * 297, 0, 69), (-s, 0, 0), 4.4, 4.4, 4.5, Z, main=True)])]
    haut = [dict(id=f'{k}.7', banc=c, titre='Brancher la centrale en main, puis la poser', mob=['imu', *F('app')], libre=True, gaines=T('app'), prises=[f('centrale', (182.5, 35, 63.2), X, 8, 3.6, 8.5, Y, main=True)])] if s > 0 else [dict(id=f'{k}.7', banc=c, titre='Clipser le LiDAR sur sa colonne et le brancher', mob=['lidar', *F('app')], libre=True, gaines=T('app'), prises=[f('LiDAR', (-222, 8, 127), X, 10, 4.8, 5, Y)])]
    n0 = 0 if s > 0 else 10; fin = [dict(id=f'{k}.8', banc=c, titre=f'Brancher les sept prises de bord, clipser la carte {e}', mob=[f'carte_{q}', *F('ld')], chemin=[Z], gaines=T('ld'), note=f'Carte tenue au-dessus de la cassette. Numéros {n0 + 1} à {n0 + 7}, les mêmes sur les gaines et sur la carte. Une fois clipsée, les doigts ne passent plus.'),
         dict(id=f'{k}.9', banc=c, titre='Brancher le moteur gauche, par le dessus', prises=[f('moteur gauche, sur la carte', (s * 231, -50.2, 84), Z, 9, 6.2, 6.5, X)], libre=True, note=f'Prise {n0 + 8}, debout au milieu de la carte.')]
    if s > 0: fin.append(dict(id=f'{k}.10', banc=c, titre='Clipser l’arrêt d’urgence et sa gaine orange', mob=['arret_urgence', 'faisceau_arret'], libre=True, note='Sous les crochets, puis basculer. Laisser pendre la prise vers l’arrière.'))
    return L + son + haut + fin
TR = dict(avant=dict(mg=10, md=11, c=12, cg=13, cd=14, lg=15, ld=16, app=24), arriere=dict(mg=17, md=18, c=19, cg=20, cd=21, lg=22, ld=23, app=25))
def roues():
    L = []
    for i, (q, c) in enumerate((q, c) for q in ('avant', 'arriere') for c in ('gauche', 'droite')):
        n = f'{q}_{c}'; e = f"{dict(avant='avant', arriere='arrière')[q]} {c}"
        L.append(dict(id=f'4.{i + 1}', banc='roue ' + n, titre=f'Monter le bloc de roue {e}', mob=[f'palier_{n}', f'essieu_{n}#0', f'roue_{n}'], vis=[f'essieu_{n}#{k}' for k in range(1, 5)], quoi='4 M4 × 14', libre=True, note='Axe et moyeu dans le palier, rondelle 8 × 12 × 1, manchon serré par sa M3 sans tête, puis la roue.' + (' Galets : regarder le repère X.' if not i else '')))
    return L
PL = dict(arriere_droite=20, arriere_gauche=21, avant_droite=22, avant_gauche=23); VR = dict(arriere_droite=(0, 2), arriere_gauche=(1, 3), avant_droite=(10, 12), avant_gauche=(11, 13))
def pose_roues(k0):
    return [dict(id=f'5.{k0 + i}', titre=f"Glisser la roue {dict(avant='avant', arriere='arrière')[n.split('_')[0]]} {n.split('_')[1]}, serrer sa plaquette", poser='roue ' + n, mob=[f'visserie_socle#{PL[n]}'], vis=[f'visserie_socle#{k}' for k in VR[n]], quoi='2 M4 × 40', chemin=[Y if n.endswith('gauche') else NY], tient='l’axe dans le moteur', note='Tourner la roue en poussant : les cannelures du moteur entrent dans le manchon. Serrer à la main, le filet est dans l’aluminium.' if not i else '')
            for i, n in enumerate(('avant_gauche', 'avant_droite', 'arriere_gauche', 'arriere_droite'))]
def cartouche(k, j, dep, ax):
    m = f'mecanisme_{j}'; J = j.upper(); hall, disque, plaque, vis, anneau, butee, aim = dict(j1=(1, 8, 3, (4, 5, 6, 7), 0, 2, 1), j2=(5, 4, 0, (2, 3, 6, 7), 1, 8, 0))[j]; ar = ax; av = [-t for t in ax]; ps, cb = ('prise_s1', ['cables_socle#1', 'cables_socle#2']) if j == 'j1' else ('prise_s2', ['cables_s2#0', 'cables_s2#1']); pc = f'{ps}#1' if j == 'j1' else f'{ps}#0'
    return [dict(id=f'8.{k}', banc=J, titre=f'Moteur {J} : enfiler le disque du verrou sur l’arbre arrière', mob=[f'moteur_{j}', f'{m}#{disque}'], libre=True, note='Vis centrale fournie avec le servo.'),
            dict(id=f'8.{k + 1}', banc=J, titre='Enfiler la platine par l’arrière', mob=[f'{m}#{plaque}'], vis=[f'{m}#{i}' for i in vis], quoi='4 M3 × 6', chemin=[ar], tient='la bride du moteur'),
            dict(id=f'8.{k + 2}', banc=J, titre='Brancher le moteur et le verrou', mob=[pc, *cb], libre=True, note='Maintenant : une fois dans la section, la prise est cachée.'),
            dict(id=f'8.{k + 3}', banc=J, titre='Visser la butée dans la couronne du réducteur', mob=[f'{m}#{butee}'], vis=[f'{m}#9', f'{m}#10'], quoi='2 M3 × 8 fraisées', chemin=[av]),
            dict(id=f'8.{k + 4}', banc=J, titre='Poser le moyeu sur ses deux goupilles et le visser', mob=[f'moyeu_{j}', f'{m}#{anneau}', f'index_{j}#{aim}', f'vis_moyeu_{j}#4', f'vis_moyeu_{j}#5'], vis=[f'vis_moyeu_{j}#{i}' for i in range(4)], quoi='4 M4 × 16', chemin=[av], tient='les deux goupilles', note='Enfiler d’abord l’anneau de butée sur le moyeu. Clé longue, par l’intérieur du mât. Trou de la vis à coin vers le haut, verrou fermé.')]
P, M, D = (lambda *i: [f'visserie_poignet#{k}' for k in i]), (lambda *i: [f'visserie_paume#{k}' for k in i]), (lambda *i: [f'visserie_doigt#{k}' for k in i]); B, A, S3 = (lambda *i: [f'vis_tambours_bras#{k}' for k in i]), (lambda *i: [f'vis_tambours_avant_bras#{k}' for k in i]), (lambda *i: [f'vis_tambours_s3#{k}' for k in i])
MANCHON = 'Manchon courbe : tourner autour du centre de l’arc en poussant. Écrous pressés avant.'
ETAPES = [
 # 1 ---------------------------------------------------------------- plate, ballast, foot
 dict(id='1.1', banc='plaque', titre='Plaque à l’envers : poser les six vis M6, un ruban sur chaque tête', mob=['chassis', *[f'visserie_socle#{k}' for k in range(4, 10)]], quoi='6 M6 × 35 fraisées', libre=True, note='Graisser le filet, jamais le cône.'),
 dict(id='1.2', titre='Retourner la plaque sur deux cales', poser='plaque', deux_mains=True, note='Deux cales de 150 × 60 × 35 mm, sous les têtes des vis. Rien ne se retourne ensuite.'),
 dict(id='1.3', titre='Poser la tôle de lest de 5 mm', mob=['lest#0'], chemin=[Z], sans_prise='un aimant de levage : la tôle est en acier', tient='les six vis servent de guides', note='2,9 kg. La présenter sur les six vis et la lâcher à un doigt du fond.'),
 dict(id='1.4', titre='Poser les deux sangles, brins vers le haut', mob=['sangles'], libre=True, note='Maintenant : après, il faut les enfiler dans un tunnel.'),
 dict(id='1.5', titre='Descendre la tôle de 12 mm par les sangles', mob=['lest#1'], chemin=[Z], deux_mains=True, tient='les six vis', note='7,7 kg, à deux. Les sangles servent d’élingue : aucun doigt dessous.'),
 dict(id='1.6', titre='Poser les deux équerres du pied', mob=['equerre_gauche', 'equerre_droite'], chemin=[Z], vis=[f'visserie_socle#{k}' for k in range(16, 20)], quoi='4 écrous M6', tient='les vis M6'),
 dict(id='1.7', titre='Serrer l’écrou arrière gauche', vis=['visserie_socle#15'], quoi='1 écrou M6', libre=True, note='Le sixième, à l’arrière droit, attend le mur froid.'),
 dict(id='1.8', titre='Coller les quatre tampons thermiques des moteurs', mob=['plots_moteurs'], libre=True),
 dict(id='1.9', titre='Pousser les deux peignes dans la rainure du lest', mob=['attaches_cables#0', 'attaches_cables#2'], libre=True, note='Fentes vers le haut.'),
 dict(id='1.10', titre='Coucher les deux gaines avant dans la rainure', mob=['faisceau_avant'], gaines=['avant.6', 'avant.7'], libre=True, note='Rouge dehors, bleu dedans. Les prises restent libres aux deux bouts.'),
 dict(id='1.11', titre='Visser trois supports', mob=['support_arriere_droite', 'support_arriere_gauche', 'support_avant_droite'], vis=['vis_carrosserie#0', 'vis_carrosserie#1', 'vis_carrosserie#2'], quoi='3 M4 × 12', chemin=[Z]),
 dict(id='1.12', banc='charge', titre='Monter la prise de charge et l’interrupteur dans le quatrième support', mob=['support_avant_gauche', 'prise_charge'], libre=True, note='Fixation à dessiner.'),
 dict(id='1.13', titre='Visser ce support à l’avant gauche', poser='charge', vis=['vis_carrosserie#3'], quoi='1 M4 × 12', chemin=[Z]),
 # 2, 3 ---------------------------------------------------------------- cassettes
 *cassette(2, 'avant', 1, dict(md=4, mg=3, cg=7, c=6, cd=5, lg=1, ld=0, app=2)), *cassette(3, 'arriere', -1, dict(md=3, mg=5, cg=1, c=2, cd=0, lg=4, ld=7, app=6)),
 # 4, 5 ---------------------------------------------------------------- wheels
 *roues(),
 dict(id='5.1', titre='Glisser la cassette avant par l’avant, puis la poser : clic', poser='cassette avant', trajet=[('t', [0, 0, 4]), ('t', [80, 0, 0]), ('t', [0, 0, 120])], clip=80, tient='deux ergots souples dans les équerres', note='À 4 mm au-dessus de la plaque, reculer de 80 mm, poser. Une main sous chaque joue.'),
 dict(id='5.2', titre='Brancher la grosse prise de la carte avant', prises=[f('faisceau avant, carte avant', (204.5, -52.25, 76.1), NX, 14.3, 9, 9, Y)], libre=True, note='Retenir la carte de l’autre main.'),
 dict(id='5.3', titre='Descendre la cassette arrière', poser='cassette arrière', chemin=[Z]),
 *pose_roues(4),
 dict(id='5.8', banc='sondes de côté', titre='Brancher les quatre sondes de côté, en main', mob=['sondes#3', 'sondes#4', 'sondes#5', 'sondes#6'], libre=True, prises=[f('sonde de côté', (165, 115, 70), NY, 4.4, 4.4, 4.5, Z, main=True)], note='Le câble sort par le trou du support. Prévoir 20 mm de mou.'),
 dict(id='5.9', titre='Plaquer les sondes de côté sur leurs supports', poser='sondes de côté', chemin=[Y, NY], libre=True, note='Fixation à dessiner. Aujourd’hui : adhésif.'),
 # 6 ---------------------------------------------------------------- cold wall
 dict(id='6.1', banc='mur', titre='Mur à plat : enfiler le joint, coller les pads', mob=['mur_froid', 'joint_mur', 'pads_mur'], libre=True),
 dict(id='6.2', banc='mur', titre='Visser la carte mère', mob=['carte_mere'], vis=['vis_mur#0', 'vis_mur#1'], quoi='2 M3 × 8', chemin=[NY]),
 dict(id='6.3', banc='mur', titre='Enficher le Pi et son SSD sur la carte', mob=['calculateur'], vis=['vis_mur#3', 'vis_mur#4', 'vis_mur#6', 'vis_mur#7'], quoi='4 M2,5 × 25', chemin=[NY], note='Un pad entre la puce et le bloc d’aluminium.'),
 dict(id='6.4', banc='mur', titre='Serrer le bloc de la puce, par derrière le mur', vis=['vis_mur#5'], quoi='1 M3 × 8', libre=True),
 # 7 ---------------------------------------------------------------- wall on the base, cables, battery
 dict(id='7.1', titre='Poser le mur équipé, d’un seul geste', poser='mur', vis=['vis_mur#2', 'visserie_socle#14'], quoi='1 M4 × 12, 1 écrou M6', chemin=[Z], tient='la vis M6 arrière', note='Écarter les fils de l’avant. L’écrou M6 à la douille longue, puis la M4 avec sa rondelle.'),
 dict(id='7.2', titre='Brancher les gaines avant et arrière', mob=['faisceau_arriere'], gaines=['arriere.8', 'arriere.9'], libre=True, note='Avant : en face de la carte. Arrière : au bout de la carte, puis sur la carte arrière.',
      prises=[f('avant, sur la carte mère', (11.95, -119.7, 75), NY, 14.3, 9.2, 9.8), f('arrière, sur la carte mère', (-121.8, -104.9, 85), NX, 17.3, 9.2, 9.8, Z), f('arrière, sur la carte arrière', (-204.5, -51.25, 76.1), X, 17.3, 9, 9, Y)]),
 dict(id='7.3', titre='Passer la gaine orange par la fenêtre droite, la brancher', gaines=['arret.4'], libre=True, prises=[f('arrêt d’urgence', (18.2, -93.8, 100), Z, 8, 9, 9.7)]),
 dict(id='7.4', titre='Passer la gaine violette par les deux fenêtres, la brancher', mob=['faisceau_charge'], gaines=['charge.3'], libre=True, prises=[f('charge', (-36.5, -93.8, 100), Z, 17, 9, 9.7)], note='Prise mâle sur la carte : elle n’entre pas dans celles du S.'),
 dict(id='7.5', titre='Cliquer la prise du pied dans son équerre, brancher ses trois câbles', mob=['prise_pied_fixe', 'faisceau_s', 'faisceau_usb'], gaines=['s_tronc.1', 's_tronc.2', 'usb.5'], libre=True, note='S-A et S-B : même marque sur la gaine et sur la carte.',
      prises=[f('S-A', (-16.5, -93.8, 100), Z, 17, 9, 9.7), f('S-B', (3.5, -93.8, 100), Z, 17, 9, 9.7), f('USB du S', (124, -102.9, 98), X, 14, 13, 9.6, Y)]),
 dict(id='7.6', titre='Poser l’attache du mur et y pousser les deux gaines', mob=['attaches_cables#1'], libre=True, note='Charge en dedans, S au-dessus.'),
 dict(id='7.7', titre='Descendre le socle au sol, à deux, et caler les roues', libre=True, note='15 kg sans la batterie.'),
 dict(id='7.8', titre='Glisser la batterie par la gauche, fermer les sangles', mob=['batterie', 'ruban_batterie'], chemin=[Y], deux_mains=False, sans_prise='le ruban orange, qui reste dehors', tient='les deux sangles', note='2 kg. La pousser par sa face gauche. Le ruban orange reste dehors : on tire dessus pour la sortir.'),
 dict(id='7.9', titre='Brancher la batterie, interrupteur coupé', mob=['faisceau_energie'], gaines=['energie.0'], libre=True, prises=[f('batterie', (-56, 85, 111), Z, 16, 16, 13.5), f('batterie, sur la carte mère', (-56, -93.8, 101), Z, 16, 9, 10.7)], note='Pour l’essai seulement, puis la débrancher jusqu’à la fin.'),
 # 8 ---------------------------------------------------------------- cartridges
 *cartouche(1, 'j1', Z, [1, 0, 0]), *cartouche(6, 'j2', NX, [0, 0, -1]),
 # 9 ---------------------------------------------------------------- S1
 dict(id='9.1', banc='S1', titre='Coucher le pied, y glisser les deux entretoises', mob=['s1_4', 'axes_pied#2', 'axes_pied#5'], libre=True, note='Un point de colle : elles tombent quand on relève S1.'),
 dict(id='9.2', banc='S1', titre='Emboîter la deuxième pièce', mob=['s1_3'], vis=['vis_s1#5', 'vis_s1#6'], quoi='2 M4 × 10 bombées', trajet=[('r', 0, 462, -14)], note=MANCHON),
 dict(id='9.3', banc='S1', titre='Emboîter la troisième pièce', mob=['s1_2'], vis=['vis_s1#7', 'vis_s1#8'], quoi='2 M4 × 10 bombées', trajet=[('r', 0, 462, -14)]),
 dict(id='9.4', banc='S1', titre='Emboîter la quatrième pièce, coller le capteur Hall', mob=['s1_1', 'mecanisme_j1#1'], vis=['vis_s1#3', 'vis_s1#4'], quoi='2 M4 × 10 bombées', trajet=[('r', 0, 462, -14)]),
 dict(id='9.5', banc='S1', titre='Coucher la gaine de S1 dans sa goulotte', mob=['cables_socle#0', 'prise_s1#0', 'prise_s1#3', 'prise_s1#4', 'prise_s1#5'], gaines=['cables_socle#0'], libre=True, note='Avant la cartouche. La demi-poignée J1 sort par la fenêtre, la poignée du pied par-dessous, entre les entretoises.'),
 dict(id='9.6', banc='S1', titre='Descendre la cartouche J1', poser='J1', chemin=[Z], note='Sortir d’abord la queue du moteur par la fenêtre.'),
 dict(id='9.7', banc='S1', titre='Refermer avec le couvercle J1', mob=['couvercle_j1'], vis=['vis_s1#0', 'vis_s1#1', 'vis_s1#2'], quoi='2 M4 × 40, 1 M4 × 25', chemin=[Z], tient='sept dents'),
 dict(id='9.8', banc='S1', titre='Brancher le moteur J1, clipser la prise', mob=['prise_s1#2'], libre=True, note='La languette reste dehors.'),
 dict(id='9.9', titre='Descendre S1 entre les équerres', poser='S1', chemin=[Z], deux_mains=True, tient='une personne tient, l’autre pousse les axes', note='1,9 kg. Poignée du pied sortie par l’avant, puis ramenée à droite.'),
 dict(id='9.10', titre='Pousser les deux axes par la gauche', mob=['boutons_pied#1', 'axes_pied#1', 'boutons_pied#3', 'axes_pied#4'], chemin=[Y]),
 dict(id='9.11', titre='Visser les deux boutons à droite, à la main', mob=['boutons_pied#0', 'axes_pied#0', 'boutons_pied#2', 'axes_pied#3'], chemin=[NY]),
 dict(id='9.12', titre='Brancher la poignée du pied', mob=['prise_pied_mobile'], chemin=[X], prises=[f('poignée du pied', (177, -72.7, 121), X, 43, 19.3, 11.8, Z)]),
 # 10 ---------------------------------------------------------------- S2
 dict(id='10.0', banc='S2', titre='Coucher la première pièce de S2', mob=['s2_1', 'index_j1#0']),
 dict(id='10.1', banc='S2', titre='Emboîter la seconde pièce de S2', mob=['s2_2', 'mecanisme_j2#5'], vis=['vis_s2#3', 'vis_s2#4'], quoi='2 M4 × 10 bombées', trajet=[('r', 0, 984, 14)], note='Aimant et capteur Hall collés avant.'),
 dict(id='10.2', banc='S2', titre='Coucher la gaine de S2 dans sa goulotte', mob=['cables_s2#2', 'prise_s2#2', 'prise_s2#3', 'prise_s2#4', 'prise_s2#5'], gaines=['cables_s2#2'], libre=True, note='Avant la cartouche. La gaine porte « haut » et « bas ».'),
 dict(id='10.3', banc='S2', titre='Pousser la cartouche J2 par le dos', poser='J2', chemin=[NX]),
 dict(id='10.4', banc='S2', titre='Refermer avec le couvercle J2', mob=['couvercle_j2'], vis=['vis_s2#0', 'vis_s2#1', 'vis_s2#2'], quoi='2 M4 × 40, 1 M4 × 25', chemin=[NX], tient='sept dents'),
 dict(id='10.5', banc='S2', titre='Brancher le moteur J2', mob=['prise_s2#1'], libre=True, note='Rien ne tient encore la prise : griffes à dessiner.'),
 dict(id='10.6', titre='Enfiler S2 sur le mât de J1, serrer la vis à coin', poser='S2', vis=['vis_j1s2'], quoi='1 M4 × 25', chemin=[NX], deux_mains=True, tient='le mât, sur 60 mm ; une personne tient S2', note='Verrou fermé, goupille de montage dans J1.'),
 dict(id='10.7', titre='Brancher la poignée J1', mob=['prises_j1', 'poignee_j1'], chemin=[NY], note='Les deux moitiés se joignent dehors, puis se poussent dans la baie.'),
 # 11 ---------------------------------------------------------------- hand and wrist
 dict(id='11.1', banc='main', titre='Glisser le moteur J7 dans la paume', mob=['paume', 'moteur_j7', *D(0, 1)], vis=M(0, 1), quoi='2 M2 × 6', chemin=[Y], libre=True, note='Moteur au zéro avant de poser ses deux palonniers, une vis centrale chacun.'),
 dict(id='11.2', banc='main', titre='Enfiler le doigt mobile', mob=['doigt'], vis=D(2, 3, 4, 5, 6, 7), quoi='6 M3 × 5', chemin=[tuple(UA)]),
 dict(id='11.3', banc='poignet', titre='Brancher J6 avec sa rallonge, le glisser dans le poignet', mob=['poignet', 'moteur_j6'], vis=P(0, 1), quoi='2 M2 × 6', libre=True, note='Rallonge de 60 mm : après, la prise est contre le dos du poignet.'),
 dict(id='11.4', banc='poignet', titre='Poser le palonnier de J6, moteur au zéro', mob=M(2), libre=True, note='Vis centrale fournie avec le servo.'),
 # 12 ---------------------------------------------------------------- forearm
 dict(id='12.1', banc='avant-bras', titre='Glisser le moteur J5 dans le haut de l’avant-bras', mob=['avant_bras_2', 'moteur_j5', *P(2, 3)], vis=A(4, 5), quoi='2 M2 × 8 fraisées', libre=True, note='Moteur au zéro avant de poser les palonniers. Les deux vis se serrent depuis le fond du tambour.'),
 dict(id='12.2', banc='avant-bras', titre='Emboîter les deux moitiés de l’avant-bras', mob=['avant_bras'], vis=['vis_avant_bras'], quoi='1 M4 × 30', chemin=[tuple(-UA)], tient='le manchon'),
 dict(id='12.3', banc='avant-bras', titre='Enfiler le poignet sur les palonniers de J5', poser='poignet', vis=P(6, 7, 8, 9), quoi='4 M3 × 5', chemin=[tuple(UA)]),
 dict(id='12.4', banc='avant-bras', titre='Enrouler les cinq fils à J5, brancher J5 et la rallonge de J6', mob=['cables_avant_bras'], libre=True, note='Moteur à 0°, un tour et demi, USB au fond. Un tour de trop et le fil casse en bout de course.'),
 dict(id='12.5', banc='avant-bras', titre='Fermer le tambour J5', mob=['capot_j5'], vis=P(4, 5), quoi='2 M3 × 5', chemin=[NY], note='Ce capot porte : ne jamais bouger le bras sans lui.'),
 dict(id='12.6', banc='avant-bras', titre='Enrouler les fils dans la coupe de J6', mob=['cables_poignet', 'cables_main'], libre=True, note='Moteur au zéro, deux tours trois quarts.'),
 dict(id='12.7', banc='avant-bras', titre='Visser la main sur J6, doigt ouvert', poser='main', vis=M(3, 4, 5, 6), quoi='4 M3 × 5', pose=dict(j7=60), chemin=[tuple(UA)], note='Le tournevis passe par la place du tiroir caméra.'),
 dict(id='12.8', banc='avant-bras', titre='Brancher J7, pousser la prise USB-C dans la paume', mob=['prise_camera'], libre=True, note='La prise caméra vient du poignet, enfilée par le bout.'),
 dict(id='12.9', banc='avant-bras', titre='Pousser le tiroir de la caméra : clic', mob=['tiroir_camera', 'camera_prise'], libre=True),
 dict(id='12.10', banc='avant-bras', titre='Enfiler les deux gants', mob=['gant_fixe', 'gant_mobile'], libre=True),
 # 13 ---------------------------------------------------------------- arm and S3, flat on the table
 dict(id='13.1', banc='haut', titre='Visser l’embase du pivot J3 sur le bras', mob=['bras', 'embase_j3'], vis=B(2, 3, 7, 8), quoi='4 M3 × 6 fraisées', libre=True, note='Ses quatre écrous minces se posent avant le moteur.'),
 dict(id='13.2', banc='haut', titre='Emboîter les deux moitiés du bras', mob=['bras_2'], vis=['vis_bras'], quoi='1 M4 × 40', chemin=[tuple(UB)], tient='le manchon'),
 dict(id='13.3', banc='haut', titre='Glisser les moteurs J4 et J3 par la gauche', mob=['moteur_j4', 'moteur_j3'], trajet=[('t', [0, 160, 0])], note='Aucune vis à J4 : c’est l’avant-bras qui le retient. Garder le bras à plat.'),
 dict(id='13.4', banc='haut', titre='Enfiler l’avant-bras sur J4', poser='avant-bras', chemin=[tuple(UA)], libre=True, note='Passer d’abord les fils dans l’anneau.'),
 dict(id='13.5', banc='haut', titre='Enrouler les cinq fils à J4, brancher J4 et J3', mob=['cables_bras'], libre=True, note='J4 à −45°, un tour trois quarts.'),
 dict(id='13.6', banc='haut', titre='Fermer le tambour J4', mob=['capot_j4'], vis=A(2, 3), quoi='2 M3 × 6', chemin=[NY], note='Ces deux vis portent tout le couple de J4.'),
 dict(id='13.7', banc='haut', titre='Coucher les fils, fermer les quatre couvercles', mob=['couvercles_bras#0', 'couvercles_bras#1', 'couvercles_avant_bras#0', 'couvercles_avant_bras#1'], vis=B(0, 1) + A(0, 1), quoi='2 M2 × 8, 2 M2 × 6', chemin=[NY]),
 dict(id='13.80', banc='S3', titre='Coucher la première pièce de S3', mob=['s3_1', 'index_j2#1']),
 dict(id='13.81', banc='S3', titre='Poser le hub USB dans S3', mob=['support_hub', 'hub_usb'], vis=['vis_hub'], quoi='2 M3 × 8', trajet=[('t', [12.35, 0, -11.68]), ('t', [82, 0, 87])], note='Avant la seconde pièce. Hub et convertisseur déjà collés sur leur support.'),
 dict(id='13.8', banc='S3', titre='Emboîter la seconde pièce de S3', mob=['s3_2'], vis=['vis_s3#0', 'vis_s3#1'], quoi='2 M4 × 10 bombées', trajet=[('r', 0, 984, 14)], note=MANCHON),
 dict(id='13.9', banc='S3', titre='Pousser le bras dans la fourche de S3', poser='haut', vis=[f'mecanisme_j3#{i}' for i in range(6)], quoi='6 M4 × 16', trajet=[('t', [0, .8, 0]), ('t', [90, 0, 0])], recule=dict(moteur_j3=[0, -.9, 0]), tient='la table', note='Une rondelle Ø 8 par vis. Elles tirent le moteur de 0,9 mm contre la joue.'),
 dict(id='13.10', banc='S3', titre='Coucher la gaine de S3 dans sa goulotte', mob=['cables_s3#0', 'cables_s3#1'], gaines=['cables_s3#0'], libre=True, note='La demi-poignée J2 sort par l’encoche. Brancher le hub par la fenêtre de la caméra.'),
 dict(id='13.11', banc='S3', titre='Enrouler les fils à J3, poser le capot et son roulement', mob=['capot_j3', 'roulement_j3', 'butee_j3'], vis=S3(2, 3, 4), quoi='3 M2 × 6', chemin=[NY], note='J3 à 60°, un tour et deux tiers.'),
 dict(id='13.12', banc='S3', titre='Poser le pivot J3', mob=['pivot_j3'], vis=B(4, 5, 6), quoi='3 M3 × 18', chemin=[NY], note='Classe 12.9.'),
 dict(id='13.13', banc='S3', titre='Fermer la goulotte de S3', mob=['couvercle_s3'], vis=S3(0, 1), quoi='2 M2 × 6', chemin=[(-1, 1, -1)], note='Clé coudée, par l’intérieur de la fourche.'),
 dict(id='13.15', banc='caméra', titre='Visser la caméra de tête dans son tiroir', mob=['tiroir_gemini', 'camera_scene'], vis=['vis_tiroir#0', 'vis_tiroir#1'], quoi='2 M2,5 × 8', libre=True),
 dict(id='13.16', banc='S3', titre='Brancher la caméra, pousser le tiroir, serrer la vis', poser='caméra', vis=['vis_tiroir#2'], quoi='1 M4 × 8', chemin=[(.707, 0, -.707)], note='Le tirer par ses joues.'),
 # 14 ---------------------------------------------------------------- the top on the S
 dict(id='14.1', titre='Descendre S3 et le bras sur le mât de J2, serrer la vis à coin', poser='S3', vis=['vis_j2s3'], quoi='1 M4 × 25', chemin=[Z], deux_mains=True, tient='son poids, sur le mât', note='2,3 kg, à deux : l’un porte, l’autre visse. Bras replié et sanglé. Goupille de montage dans J2.'),
 dict(id='14.2', titre='Brancher la poignée J2', mob=['prises_j2', 'poignee_j2'], chemin=[NY]),
 dict(id='14.3', titre='Rebrancher la batterie', libre=True, note='Ôter les goupilles de montage. Tenir le bras au premier démarrage.'),
]
DEPART = []; _n = {}
for e in ETAPES: k = e['sachet'] = int(e['id'].split('.')[0]); _n[k] = _n.get(k, 0) + 1; e['id'] = f'{k}.{_n[k]}'                    # numbered in the order of the list
