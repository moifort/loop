"""Nano, from the bare parts to the finished robot, in 10 bags. Bottom to top, arm last; taking it apart is the same list read backwards.
./run.sh verifie.py sequence.py [first last] [--mains]      the format of a step is in verifie.py; `quoi` = screws as bought (count, size), checked against the screws drawn
colle: bodies held by glue or double-sided tape, maintien: what holds a block until its screws are in. Both are checked by tenu.py"""
import math, numpy as np
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); NX, NY, NZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
def f(nom, p, d, large, epais, long, travers=X, **k): return dict(nom=nom, p=p, d=d, large=large, epais=epais, long=long, travers=travers, **k)
UA, UB = np.array([.5, 0, .8660254]), np.array([.5, 0, -.8660254])
SACHETS = {
    1: ('Le plateau', 'La plaque, le lest, les équerres du pied et la prise de charge', 'Secouer : rien ne bouge.', 2),
    2: ('Les deux cassettes', 'Avant : deux moteurs et l’arrêt d’urgence. Arrière : deux moteurs et le LiDAR', 'Tirer sur chaque fil : aucun ne vient.', 1),
    3: ('Les roues et le socle roulant', 'Quatre blocs de roues, les deux cassettes sur le plateau, le berceau de la batterie', 'Chaque roue tourne libre ; vus de dessus, les galets dessinent un X.', 1),
    4: ('Le mur, à l’établi', 'Toute l’électronique du commerce sur une seule tôle, câblée à plat sur la table', 'Au multimètre, sans batterie : aucun court-circuit entre le plus et le moins, en 24 V et en 12 V.', 1),
    5: ('Le socle câblé', 'Le mur posé d’un bloc, sept prises, la batterie', 'Roues sur cales : elles tournent. L’arrêt d’urgence les coupe, le Pi reste allumé. Puis débrancher la batterie.', 2),
    6: ('Les cartouches J1 et J2', 'Deux moteurs avec verrou, platine, butée et moyeu sur goupilles', 'Sans courant le verrou tient, avec courant il s’ouvre.', 1),
    7: ('S1 debout', 'La première section, posée à deux sur ses deux axes', 'Aucun jeu au pied. J1 répond.', 2),
    8: ('S2 sur S1', 'Le S à mi-hauteur, câblé par la poignée J1', 'Petit mouvement de J1, puis verrou fermé.', 2),
    9: ('Le bras, l’avant-bras et la main', 'Tout le bras câblé d’un seul faisceau, couvercles vissés, main et gants montés', 'J4, J5, J6 et J7 de butée à butée : le faisceau reste libre.', 1),
    10: ('La tête S3 et le haut sur le S', 'S3 équipé (hub, caméra), bras monté sur table, puis le haut posé sur J2', 'Bras tenu : chaque axe répond, deux caméras visibles, puis test de l’arrêt d’urgence.', 2),
}
def cassette(s):
    """bag 2: front (s=+1) and rear (s=-1) cassettes. Two servos in a standard daisy chain: one lead to the right one, one link to the left one"""
    q, C, c, e = ('avant', 'cassette_avant', 'cassette avant', 'avant') if s > 0 else ('arriere', 'cassette_arriere', 'cassette arrière', 'arrière')
    L = [
        dict(id='2.1', banc=c, titre=f'Poser la {c}, glisser le moteur {e} droit, ses deux câbles déjà branchés', mob=[C, f'moteur_{q}_droite', f'lien_{q}', f'cable_roues_{q}'], libre=True,
             prises=[f(f'moteur {e} droit, câble de la carte', (s * 238, -12.9, 43), Y, 5.6, 9, 5, Z, main=True), f(f'moteur {e} droit, lien', (s * 238, -12.9, 53), Y, 5.6, 9, 5, Z, main=True)],
             note='Régler et coller le numéro du moteur d’abord. Brancher ses deux câbles en main, puis le glisser par la droite. Aucune vis : la poche le tient, puis le bloc de roue.'),
        dict(id='2.2', banc=c, titre=f'Brancher le lien sur le moteur {e} gauche et le glisser', mob=[f'moteur_{q}_gauche'], chemin=[Y], prises=[f(f'moteur {e} gauche, lien', (s * 238, 12.9, 53), NY, 5.6, 9, 5, Z, main=True)],
             note='En main, puis glisser par la gauche. Le mou du lien se range entre les deux moteurs.'),
    ]
    if s > 0: L.append(dict(id='2.3', banc=c, titre='Sortir le câble par la fente, clipser l’arrêt d’urgence', mob=['arret_urgence', 'faisceau_arret'], libre=True, note='Le câble des roues sort par la fente de l’arrêt d’urgence. Glisser la platine sous les crochets, puis basculer. Laisser pendre la gaine orange vers l’arrière.'))
    else: L.append(dict(id='2.6', banc=c, titre='Coller l’adaptateur USB, brancher le LiDAR et le clipser', mob=['adaptateur_lidar', 'cable_lidar#1', 'lidar'], colle=['adaptateur_lidar'], libre=True, prises=[f('LiDAR', (-222, 8, 127), X, 10, 4.8, 5, Y, main=True), f('LiDAR, sur son adaptateur', (-260, 29, 78.85), Y, 10, 6, 9, main=True)],
                        note='Glisser l’adaptateur par la gauche dans le creux de la colonne, sur ses deux tablettes, avec du double-face. Brancher le LiDAR en main, puis le clipser.'))
    return L
def cartouche(j, ax):
    """bag 6: 2 steps per cartridge (motor/lock side, then stop/hub side)"""
    m = f'mecanisme_{j}'; J = j.upper()
    disque, plaque, vis_p, anneau, butee, aim = dict(j1=(8, 3, (4, 5, 6, 7), 0, 2, 1), j2=(4, 0, (2, 3, 6, 7), 1, 8, 0))[j]
    av = [-t for t in ax]
    ps, cb = ('prise_s1', ['cables_socle#1', 'cables_socle#2']) if j == 'j1' else ('prise_s2', ['cables_s2#0', 'cables_s2#1'])
    pc = f'{ps}#1' if j == 'j1' else f'{ps}#0'
    return [
        dict(id='6.1', banc=J, titre=f'Cartouche {J} : disque, platine arrière et branchement moteur/verrou',
             mob=[f'moteur_{j}', f'{m}#{disque}', f'{m}#{plaque}', pc, *cb], vis=[f'{m}#{i}' for i in vis_p], quoi='4 M3 × 6', libre=True,
             note='Enfiler le disque du verrou (vis centrale du servo), poser la platine par l’arrière (4 M3 × 6), puis brancher le moteur et le verrou maintenant (prise cachée ensuite).'),
        dict(id='6.2', banc=J, titre=f'Cartouche {J} : butée de couronne, anneau et moyeu sur deux goupilles',
             mob=[f'{m}#{butee}', f'moyeu_{j}', f'{m}#{anneau}', f'index_{j}#{aim}', f'vis_moyeu_{j}#4', f'vis_moyeu_{j}#5'], colle=[f'index_{j}#{aim}'],
             vis=[f'{m}#9', f'{m}#10', *[f'vis_moyeu_{j}#{i}' for i in range(4)]], quoi='2 M3 × 8 fraisées, 4 M4 × 16', chemin=[av],
             tient='les deux goupilles Ø 4 × 16',
             note='Visser d’abord la butée (2 M3 × 8 fraisées), enfiler l’anneau sur le moyeu, poser le moyeu sur ses deux goupilles et serrer les 4 M4 × 16 par le mât (trou de vis à coin vers le haut, verrou fermé). Aimant collé dans le moyeu la veille.'),
    ]
P, M, D = (lambda *i: [f'visserie_poignet#{k}' for k in i]), (lambda *i: [f'visserie_paume#{k}' for k in i]), (lambda *i: [f'visserie_doigt#{k}' for k in i])
B, A, S3 = (lambda *i: [f'vis_tambours_bras#{k}' for k in i]), (lambda *i: [f'vis_tambours_avant_bras#{k}' for k in i]), (lambda *i: [f'vis_tambours_s3#{k}' for k in i])
MANCHON = 'Manchon courbe : tourner autour du centre de l’arc en poussant. Écrous pressés avant.'
ETAPES = [
 # 1 ---------------------------------------------------------------- plate, ballast, foot
 dict(id='1.1', banc='plaque', titre='Plaque à l’envers : poser les six vis M6, un ruban sur chaque tête', mob=['chassis', *[f'visserie_socle#{k}' for k in range(4, 10)]], quoi='6 M6 × 35 fraisées', libre=True, note='Graisser le filet, jamais le cône.'),
 dict(id='1.2', titre='Retourner la plaque sur deux cales', poser='plaque', deux_mains=True, note='Deux cales de 150 × 60 × 35 mm, sous les têtes des vis. Rien ne se retourne ensuite.'),
 dict(id='1.3', titre='Poser la tôle de lest de 5 mm', mob=['lest#0'], chemin=[Z], sans_prise='un aimant de levage : la tôle est en acier', tient='les six vis servent de guides', note='2,9 kg. La présenter sur les six vis et la lâcher à un doigt du fond.'),
 dict(id='1.4', titre='Poser les deux sangles de batterie, brins vers le haut', mob=['sangles'], libre=True, note='Maintenant : après, il faut les enfiler dans un tunnel.'),
 dict(id='1.5', titre='Descendre la tôle de 12 mm par les sangles', mob=['lest#1'], chemin=[Z], deux_mains=True, tient='les six vis', note='7,7 kg, à deux. Les sangles servent d’élingue : aucun doigt dessous.'),
 dict(id='1.6', titre='Poser les deux équerres du pied et serrer cinq écrous M6', mob=['equerre_gauche', 'equerre_droite'], vis=[f'visserie_socle#{k}' for k in range(15, 20)], quoi='5 écrous M6', chemin=[Z], tient='les vis M6', note='Quatre écrous sous les équerres, un à l’arrière gauche. Le sixième (arrière droit) attend le mur froid.'),
 dict(id='1.7', titre='Coller les quatre tampons thermiques des moteurs', mob=['plots_moteurs'], colle=['plots_moteurs#0', 'plots_moteurs#1', 'plots_moteurs#2', 'plots_moteurs#3'], libre=True, note='Souples et collants, sur la plaque.'),
 dict(id='1.8', banc='charge', titre='Monter la prise de charge et l’interrupteur dans leur support', mob=['support_avant_gauche', 'prise_charge', 'faisceau_charge'], libre=True, note='Chacun par devant, son écrou fourni serré par derrière. Enfiler les quatre cosses, manchons dessus.'),
 dict(id='1.9', titre='Visser ce support à l’avant gauche', poser='charge', vis=['vis_carrosserie'], quoi='1 M4 × 12', chemin=[Z], maintien='la main, 86 g', note='Laisser la gaine violette pendre vers la droite.'),
 # 2 ---------------------------------------------------------------- front and rear cassettes
 *cassette(1), *cassette(-1),
 # 3 ---------------------------------------------------------------- wheels and rolling base
 dict(id='3.1', banc='roues gauches', titre='Monter les deux blocs de roues gauches (×2 : avant et arrière)',
      mob=['palier_avant_gauche', 'essieu_avant_gauche#0', 'roue_avant_gauche', 'palier_arriere_gauche', 'essieu_arriere_gauche#0', 'roue_arriere_gauche'],
      vis=[*[f'essieu_avant_gauche#{k}' for k in range(1, 5)], *[f'essieu_arriere_gauche#{k}' for k in range(1, 5)]], quoi='8 M4 × 16', libre=True,
      note='Par roue : axe et moyeu dans le palier, rondelle 8 × 12 × 1, manchon serré par sa M3 sans tête, puis 4 M4 × 16. Galets : regarder le repère X.'),
 dict(id='3.2', banc='roues droites', titre='Monter les deux blocs de roues droites (×2 : avant et arrière)',
      mob=['palier_avant_droite', 'essieu_avant_droite#0', 'roue_avant_droite', 'palier_arriere_droite', 'essieu_arriere_droite#0', 'roue_arriere_droite'],
      vis=[*[f'essieu_avant_droite#{k}' for k in range(1, 5)], *[f'essieu_arriere_droite#{k}' for k in range(1, 5)]], quoi='8 M4 × 16', libre=True,
      note='Même montage qu’à gauche, symétrique (galets en X vus de dessus).'),
 dict(id='3.3', titre='Glisser la cassette avant par l’avant, puis la poser : clic', poser='cassette avant', trajet=[('t', [0, 0, 4]), ('t', [80, 0, 0]), ('t', [0, 0, 120])], clip=80, tient='deux ergots souples dans les équerres', note='À 4 mm au-dessus de la plaque, reculer de 80 mm, poser. Une main sous chaque joue.'),
 dict(id='3.5', titre='Descendre la cassette arrière sur le plateau', poser='cassette arrière', chemin=[Z]),
 dict(id='3.6', titre='Glisser les deux roues gauches (×2), serrer leurs plaquettes', poser='roues gauches', mob=['visserie_socle#23', 'visserie_socle#21'], vis=['visserie_socle#11', 'visserie_socle#13', 'visserie_socle#1', 'visserie_socle#3'], quoi='4 M4 × 40', chemin=[Y], tient='les axes dans les moteurs', maintien='les axes, dans les moteurs', note='Tourner chaque roue en poussant pour engager les cannelures. Serrer à la main dans l’aluminium.'),
 dict(id='3.7', titre='Glisser les deux roues droites (×2), serrer leurs plaquettes', poser='roues droites', mob=['visserie_socle#22', 'visserie_socle#20'], vis=['visserie_socle#10', 'visserie_socle#12', 'visserie_socle#0', 'visserie_socle#2'], quoi='4 M4 × 40', chemin=[NY], tient='les axes dans les moteurs', maintien='les axes, dans les moteurs'),
 dict(id='3.9', titre='Poser le berceau de la batterie', mob=['berceau_batterie'], chemin=[Z], tient='deux tenons dans la tôle', note='Après la cassette arrière : sa tablette passe au-dessus. Aucune vis, les sangles le serreront avec la batterie.'),
 # 4 ---------------------------------------------------------------- the wall, flat on the table
 dict(id='4.1', banc='mur', titre='Mur à plat : enfiler le joint, coller le pad, visser les deux convertisseurs', mob=['mur_froid', 'joint_mur', 'pads_mur#0', 'convertisseur', 'convertisseur_5v'], colle=['pads_mur#0'], vis=['vis_mur#1', 'vis_mur#3', 'vis_mur#8', 'vis_mur#12'], quoi='2 M4 × 8, 2 M3 × 6', libre=True, note='Côté batterie. Le 12 V sur son pad, le 5 V à nu.'),
 dict(id='4.2', banc='mur', titre='Retourner le mur, visser la platine et le porte-fusibles', mob=['platine', 'porte_fusibles'], vis=['vis_mur#5', 'vis_mur#0', 'vis_mur#2'], quoi='1 M3 × 6, 2 M4 × 10', chemin=[NY], note='Les deux M4 traversent le porte-fusibles et la platine.'),
 dict(id='4.3', banc='mur', titre='Cliquer le relais, la borne Wago et les deux cartes Waveshare', mob=['relais', 'borne_moins', 'cartes_servo#0', 'cartes_servo#1'], libre=True, note='Chacun dans sa poche, deux crochets par pièce. Avant : cavalier des deux cartes sur B, pour l’USB.'),
 dict(id='4.4', banc='mur', titre='Coller un pad sur chaque face du bloc d’aluminium, le visser par derrière', mob=['bloc_puce', 'pads_mur#1', 'pads_mur#2'], colle=['pads_mur#1', 'pads_mur#2'], vis=['vis_mur#9'], quoi='1 M3 × 10', libre=True),
 dict(id='4.5', banc='mur', titre='Brancher les capteurs sur le Pi 5, le visser avec son cadre', mob=['cadre_pi', 'calculateur'], vis=['vis_mur#6', 'vis_mur#7', 'vis_mur#10', 'vis_mur#11'], quoi='4 M2,5 × 30', chemin=[NY], prises=[f('capteurs J1 et J2, sur le Pi', (64, -93.5, 73.5), Y, 8, 5, 14, main=True)], note='La carte microSD est déjà gravée et en place. La prise des capteurs passe côté mur : la brancher avant de visser.'),
 dict(id='4.6', banc='mur', titre='Câbler le mur : 24 V, 12 V, USB et S', mob=['faisceau_energie', 'faisceau_mur', 'faisceau_s', 'faisceau_usb', 'cable_usb_roues', 'cable_usb_bras', 'cable_alim_pi', 'cable_lidar#0'], libre=True,
      prises=[f('USB du S, sur le Pi', (126, -97.9, 98), X, 7.2, 14, 8, Y, main=True), f('USB du LiDAR, sur le Pi', (126, -105.7, 79), X, 7.2, 14, 8, Y, main=True)],
      note='À plat, dans l’ordre du schéma électrique. Chaque fil porte son numéro aux deux bouts. Finir par les fusibles : 15 A, 15 A, 5 A.'),
 # 5 ---------------------------------------------------------------- wall on the base, plugs, battery
 dict(id='5.1', titre='Poser le mur câblé d’un seul geste', poser='mur', vis=['vis_mur#4', 'visserie_socle#14'], quoi='1 M4 × 12, 1 écrou M6', chemin=[Z], deux_mains=False, tient='la vis M6 arrière', maintien='la vis M6 arrière et la main', note='Écarter les câbles des cassettes. Écrou M6 à la douille longue de 10, puis la M4 avec sa rondelle.'),
 dict(id='5.2', titre='Cliquer sur la tablette les deux prises du 24 V et leurs fusibles, puis la prise du pied', mob=['prise_pied_fixe'], libre=True, note='Tablette du berceau : XT60, XT30 et deux fusibles, de haut en bas dans leurs crochets. La prise du pied entre dans l’équerre droite par l’intérieur du socle.'),
 dict(id='5.3', titre='Poser les trois attaches, y coucher les câbles', mob=['attaches_cables'], gaines=['charge.0', 'arret.0', 'roues_avant.0', 'roues_arriere.0', 'lidar.1'], libre=True, note='Fentes vers le haut. Le câble du LiDAR descend dans la rainure du lest, devant le mur.'),
 dict(id='5.4', titre='Brancher les roues, la charge, l’arrêt d’urgence et le LiDAR', libre=True,
      prises=[f('roues avant, carte des roues', (-26, -96.6, 118), Z, 8.4, 5.6, 10), f('roues arrière, carte des roues', (-35.2, -96.6, 118), Z, 8.4, 5.6, 10), f('charge, sur la tablette', (-133.5, -13, 102.2), NY, 13.8, 8.4, 11), f('arrêt d’urgence', (-66, -67.1, 125.2), X, 5, 6.4, 11, main=True), f('LiDAR, sur son adaptateur', (-260, -32, 78.85), NY, 10, 6, 12)],
      note='Cinq prises, toutes différentes sauf les deux des roues : elles sont interchangeables, le numéro du moteur suffit. La prise orange se branche en main, puis se couche dans l’attache.'),
 dict(id='5.5', titre='Descendre le socle au sol, à deux, et caler les roues', libre=True, kg=16, a_deux=True, note='16 kg sans la batterie.'),
 dict(id='5.6', banc='batterie', titre='Visser les deux cosses de la batterie, coller le ruban de tirage', mob=['batterie', 'ruban_batterie', 'faisceau_batterie'], colle=['ruban_batterie'], libre=True, note='Fusible de 25 A ôté pendant qu’on visse. Une borne à la fois, l’autre coiffée. Cette queue reste sur la batterie.'),
 dict(id='5.7', titre='Glisser la batterie par la gauche, fermer les sangles', poser='batterie', trajet=[('t', [0, 0, 5]), ('t', [0, 190, 0])], deux_mains=False, sans_prise='le ruban orange, qui reste dehors', tient='la lèvre du berceau, puis les deux sangles', note='2,9 kg. La passer par-dessus la lèvre de 4 mm. Le ruban orange reste dehors : on tire dessus pour la sortir.'),
 dict(id='5.8', titre='Remettre le fusible de 25 A, brancher la batterie, interrupteur coupé', prises=[f('batterie', (-103.7, 96, 102.2), Y, 12.8, 8.4, 18)], libre=True, note='Pour l’essai du socle seulement, puis débrancher et coiffer la prise jusqu’à la fin.'),
 # 6 ---------------------------------------------------------------- cartridges J1 & J2
 *cartouche('j1', [1, 0, 0]), *cartouche('j2', [0, 0, -1]),
 # 7 ---------------------------------------------------------------- S1, two people: its centre of gravity is 63 mm outside the rest lugs
 dict(id='7.1', banc='S1', titre='Coucher le pied, y coller les deux entretoises et emboîter S1-3', mob=['s1_4', 'axes_pied#2', 'axes_pied#5', 's1_3'], vis=['vis_s1#5', 'vis_s1#6'], quoi='2 M4 × 10 bombées', libre=True, colle=['axes_pied#2', 'axes_pied#5'], note='Un point de colle : elles tombent quand on relève S1. ' + MANCHON),
 dict(id='7.2', banc='S1', titre='Emboîter S1-2 et S1-1, coller le capteur Hall', mob=['s1_2', 's1_1', 'mecanisme_j1#1'], vis=['vis_s1#7', 'vis_s1#8', 'vis_s1#3', 'vis_s1#4'], quoi='4 M4 × 10 bombées', trajet=[('r', 0, 462, -14)], colle=['mecanisme_j1#1'], note='Capteur Hall à la colle époxy dans sa poche. Tourner autour du centre de l’arc pour chaque manchon.'),
 dict(id='7.3', banc='S1', titre='Coucher la gaine de S1 dans sa goulotte', mob=['cables_socle#0', 'prise_s1#0', 'prise_s1#3', 'prise_s1#4', 'prise_s1#5'], gaines=['cables_socle#0'], libre=True, note='Avant la cartouche. La demi-poignée J1 sort par la fenêtre, la poignée du pied par-dessous.'),
 dict(id='7.4', banc='S1', titre='Descendre la cartouche J1', poser='J1', chemin=[Z], note='Sortir d’abord la queue du moteur par la fenêtre.'),
 dict(id='7.5', banc='S1', titre='Refermer avec le couvercle J1', mob=['couvercle_j1'], vis=['vis_s1#0', 'vis_s1#1', 'vis_s1#2'], quoi='2 M4 × 40, 1 M4 × 25', chemin=[Z], tient='sept dents'),
 dict(id='7.6', banc='S1', titre='Brancher le moteur J1 et clipser sa prise', mob=['prise_s1#2'], libre=True, note='La languette reste dehors.'),
 dict(id='7.6', titre='Descendre S1 entre les équerres', poser='S1', chemin=[Z], deux_mains=True, tient='une personne tient S1, l’autre pousse les axes', note='1,9 kg, à deux : lâché, S1 bascule vers l’avant. Les deux ergots mettent les trous en face. Poignée du pied sortie par l’avant, puis ramenée à droite.'),
 dict(id='7.7', titre='Pousser les deux axes du pied par la gauche', mob=['boutons_pied#1', 'axes_pied#1', 'boutons_pied#3', 'axes_pied#4'], chemin=[Y]),
 dict(id='7.8', titre='Visser les deux boutons à droite, à la main', mob=['boutons_pied#0', 'axes_pied#0', 'boutons_pied#2', 'axes_pied#3'], chemin=[NY]),
 dict(id='7.9', titre='Brancher la poignée du pied', mob=['prise_pied_mobile'], chemin=[X], prises=[f('poignée du pied', (177, -72.7, 121), X, 43, 19.3, 11.8, Z)]),
 # 8 ---------------------------------------------------------------- S2 on S1
 dict(id='8.1', banc='S2', titre='Coller l’aimant et le capteur Hall, emboîter les deux pièces de S2', mob=['s2_1', 'index_j1#0', 's2_2', 'mecanisme_j2#5'], vis=['vis_s2#3', 'vis_s2#4'], quoi='2 M4 × 10 bombées', libre=True, colle=['index_j1#0', 'mecanisme_j2#5'], note='Aimant et capteur à la colle époxy, la veille. ' + MANCHON),
 dict(id='8.2', banc='S2', titre='Coucher la gaine de S2 dans sa goulotte', mob=['cables_s2#2', 'prise_s2#2', 'prise_s2#3', 'prise_s2#4', 'prise_s2#5'], gaines=['cables_s2#2'], libre=True, note='Avant la cartouche. La gaine porte « haut » et « bas ».'),
 dict(id='8.3', banc='S2', titre='Pousser la cartouche J2 par le dos', poser='J2', chemin=[NX]),
 dict(id='8.4', banc='S2', titre='Refermer avec le couvercle J2', mob=['couvercle_j2'], vis=['vis_s2#0', 'vis_s2#1', 'vis_s2#2'], quoi='2 M4 × 40, 1 M4 × 25', chemin=[NX], tient='sept dents'),
 dict(id='8.5', banc='S2', titre='Brancher le moteur J2 et clipser sa prise dans les griffes', mob=['prise_s2#1'], libre=True, note='La prise se clipse entre les deux griffes imprimées de S2, languette dehors. Elles la recouvrent de 0,9 mm.'),
 dict(id='8.5', titre='Enfiler S2 sur le mât de J1, serrer la vis à coin', poser='S2', vis=['vis_j1s2'], quoi='1 M4 × 25', chemin=[NX], deux_mains=True, tient='le mât sur 60 mm ; une personne tient S2', note='Verrou fermé, goupille lisse Ø 4 dans le trou de montage de J1. Vis à coin imperdable.'),
 dict(id='8.6', titre='Brancher la poignée J1', mob=['prises_j1', 'poignee_j1'], chemin=[NY], note='Les deux moitiés se joignent dehors, puis se poussent dans la baie.'),
 # 9 ---------------------------------------------------------------- hand, wrist, forearm and arm (one loom)
 dict(id='9.1', banc='main', titre='Glisser le moteur J7 dans la paume', mob=['paume', 'moteur_j7', *D(0, 1)], vis=M(0, 1), quoi='2 M2 × 6', chemin=[Y], libre=True, note='Moteur au zéro avant de poser ses deux palonniers (vis centrales du servo).'),
 dict(id='9.2', banc='main', titre='Enfiler et visser le doigt mobile', mob=['doigt'], vis=D(2, 3, 4, 5, 6, 7), quoi='6 M3 × 5', chemin=[tuple(UA)]),
 dict(id='9.3', banc='poignet', titre='Glisser le moteur J6 dans le poignet et poser son palonnier', mob=['poignet', 'moteur_j6', *M(2)], vis=P(0, 1), quoi='2 M2 × 6', libre=True, note='Moteur au zéro avant le palonnier (vis centrale du servo). La dérivation J6 est intégrée au faisceau continu du bras.'),
 dict(id='9.4', banc='avant-bras', titre='Glisser le moteur J5 dans le haut de l’avant-bras', mob=['avant_bras_2', 'moteur_j5', *P(2, 3)], vis=A(4, 5), quoi='2 M2 × 8 fraisées', libre=True, note='Moteur au zéro avant les palonniers. Les deux vis se serrent depuis le fond du tambour.'),
 dict(id='9.5', banc='avant-bras', titre='Emboîter les deux moitiés de l’avant-bras', mob=['avant_bras'], vis=['vis_avant_bras'], quoi='1 M4 × 30', chemin=[tuple(-UA)], tient='le manchon'),
 dict(id='9.6', banc='avant-bras', titre='Enfiler le poignet sur les palonniers de J5', poser='poignet', vis=P(6, 7, 8, 9), quoi='4 M3 × 5', chemin=[tuple(UA)]),
 dict(id='9.7', banc='avant-bras', titre='Poser le faisceau à J5 (repères colorés) et fermer le capot J5', mob=['cables_avant_bras', 'capot_j5'], vis=P(4, 5), quoi='2 M3 × 5', chemin=[NY], note='Aligner les deux bagues colorées sur les encoches de J5 (moteur à 0°, zéro comptage de tours), brancher J5 et la dérivation J6. Ce capot porte : ne jamais bouger le bras sans lui.'),
 dict(id='9.8', banc='avant-bras', titre='Poser le faisceau dans J6 (repères colorés) et visser la main, doigt ouvert', poser='main', mob=['cables_poignet', 'cables_main'], vis=M(3, 4, 5, 6), quoi='4 M3 × 5', pose=dict(j7=60), chemin=[tuple(UA)], note='Aligner les bagues colorées à J6 (moteur au zéro). Le tournevis de 2,5 × 125 mm passe droit par la place de la caméra.'),
 dict(id='9.9', banc='avant-bras', titre='Brancher J7, pousser la caméra de main et enfiler les deux gants', mob=['prise_camera', 'tiroir_camera', 'camera_prise', 'gant_fixe', 'gant_mobile'], libre=True, note='Brancher J7, pousser l’USB-C dans la paume, pousser le tiroir jusqu’au clic, puis enfiler les deux gants TPU.'),
 dict(id='9.10', banc='haut', titre='Visser l’embase du pivot J3 sur le bras', mob=['bras', 'embase_j3'], vis=B(2, 3, 7, 8), quoi='4 M3 × 6 fraisées', libre=True, note='Poser ses quatre écrous minces avant le moteur.'),
 dict(id='9.11', banc='haut', titre='Emboîter les deux moitiés du bras', mob=['bras_2'], vis=['vis_bras'], quoi='1 M4 × 40', chemin=[tuple(UB)], tient='le manchon'),
 dict(id='9.12', banc='haut', titre='Glisser les moteurs J4 et J3 par la gauche', mob=['moteur_j4', 'moteur_j3'], trajet=[('t', [0, 160, 0])], note='Aucune vis à J4 : l’avant-bras le retient. Garder le bras à plat.'),
 dict(id='9.13', banc='haut', titre='Enfiler l’avant-bras sur J4, poser le faisceau à J4 et brancher J4 et J3', poser='avant-bras', mob=['cables_bras'], chemin=[tuple(UA)], libre=True, note='Passer le faisceau continu dans l’anneau, aligner les bagues colorées à J4 (−45°), brancher J4 et J3.'),
 dict(id='9.14', banc='haut', titre='Fermer le tambour J4 et visser les quatre couvercles', mob=['couvercles_bras#0', 'couvercles_bras#1', 'couvercles_avant_bras#0', 'couvercles_avant_bras#1', 'capot_j4'], vis=A(2, 3) + B(0, 1) + A(0, 1), quoi='2 M3 × 6, 2 M2 × 8, 2 M2 × 6', chemin=[NY], note='Coucher les fils dans les goulottes. Les deux M3 × 6 du capot portent tout le couple de J4 : les serrer en premier.'),
 # 10 --------------------------------------------------------------- S3 head and top on the S
 dict(id='10.1', banc='S3', titre='Coucher S3-1, coller l’aimant, visser le hub USB', mob=['s3_1', 'index_j2#1', 'support_hub', 'hub_usb'], colle=['index_j2#1', 'hub_usb#0', 'hub_usb#1'], vis=['vis_hub'], quoi='2 M3 × 8', libre=True, note='Hub et convertisseur 5 V déjà collés au double-face épais sur leur support. Avant la seconde pièce : après, il faut passer par la fenêtre de la caméra.'),
 dict(id='10.11', banc='S3', titre='Emboîter la seconde pièce de S3', mob=['s3_2'], vis=['vis_s3#0', 'vis_s3#1'], quoi='2 M4 × 10 bombées', trajet=[('r', 0, 984, 14)], note=MANCHON),
 dict(id='10.2', banc='S3', titre='Pousser le bras dans la fourche de S3', poser='haut', vis=[f'mecanisme_j3#{i}' for i in range(6)], quoi='6 M4 × 16', trajet=[('t', [0, .8, 0]), ('t', [90, 0, 0])], recule=dict(moteur_j3=[0, -.9, 0]), tient='la table', note='Une rondelle Ø 8 par vis. Elles tirent le moteur de 0,9 mm contre la joue.'),
 dict(id='10.3', banc='S3', titre='Coucher la gaine de S3 et visser son couvercle', mob=['cables_s3#0', 'cables_s3#1', 'couvercle_s3'], gaines=['cables_s3#0'], hors_gaine=['couvercle_s3', 'vis_tambours_s3#0', 'vis_tambours_s3#1'], vis=S3(0, 1), quoi='2 M2 × 6', chemin=[(-1, 1, -1)], note='Demi-poignée J2 sortie par l’encoche ; brancher le hub par la fenêtre de la caméra. Clé coudée de 1,5, par l’intérieur de la fourche.'),
 dict(id='10.4', banc='S3', titre='Aligner le faisceau à J3, poser capot J3, roulement et pivot J3', mob=['capot_j3', 'roulement_j3', 'butee_j3', 'pivot_j3'], colle=['butee_j3'], vis=S3(2, 3, 4) + B(4, 5, 6), quoi='3 M2 × 6, 3 M3 × 18', chemin=[NY], note='Goupille de butée collée dans le capot la veille. Aligner les bagues colorées à J3 (60°). Trois M2 × 6 sur le capot, puis trois M3 × 18 classe 12.9 sur le pivot.'),
 dict(id='10.5', banc='caméra', titre='Visser la caméra de tête dans son tiroir', mob=['tiroir_gemini', 'camera_scene'], vis=['vis_tiroir#0', 'vis_tiroir#1'], quoi='2 M3 × 6', libre=True, note='Deux M3 × 6 (fiche Orbbec Gemini 335, 2,7 mm engagés).'),
 dict(id='10.6', banc='S3', titre='Brancher la caméra, pousser le tiroir et serrer sa vis captive', poser='caméra', vis=['vis_tiroir#2'], quoi='1 M4 × 8', chemin=[(.707, 0, -.707)], note='Tirer le tiroir par ses joues.'),
 dict(id='10.7', titre='Descendre S3 et le bras sur le mât de J2, serrer la vis à coin', poser='S3', vis=['vis_j2s3'], quoi='1 M4 × 25', chemin=[Z], deux_mains=True, tient='son poids sur le mât', note='2,3 kg, à deux : l’un porte, l’autre visse. Bras replié et sanglé, goupille lisse Ø 4 dans le trou de montage de J2.'),
 dict(id='10.8', titre='Brancher la poignée J2 et rebrancher la batterie', mob=['prises_j2', 'poignee_j2'], chemin=[NY], note='Poignée J2 allégée (1 XT30 + USB-C, détrompée naturellement). Retirer les deux goupilles Ø 4, rebrancher la batterie et tenir le bras au premier démarrage.'),
]
DEPART = []; _n = {}
for e in ETAPES: k = e['sachet'] = int(e['id'].split('.')[0]); _n[k] = _n.get(k, 0) + 1; e['id'] = f'{k}.{_n[k]}'                    # numbered in the order of the list
