"""What to say when the sequence is read backwards: id -> (title, note). The note only when taking apart asks for something of its own."""
DEFAIRE = {}
def D(k, *L):
    for i, t in enumerate(L): DEFAIRE[f'{k}.{i + 1}'] = t if isinstance(t, tuple) else (t, '')
D(1,
  ('Retirer les six vis M6 de la plaque', 'Ôter les rubans, plaque à l’envers.'),
  'Retourner la plaque',
  ('Lever la tôle de 5 mm', 'Avec un aimant de levage : aucun doigt ne passe dessous.'),
  'Retirer les deux sangles',
  ('Remonter la tôle de 12 mm par les sangles', '7,7 kg, à deux.'),
  'Desserrer les cinq écrous M6 et ôter les deux équerres',
  ('Décoller les quatre tampons des moteurs', 'En remettre des neufs au remontage.'),
  'Ôter les quatre cosses, puis la prise de charge et l’interrupteur',
  'Dévisser le support avant gauche')
car_roue = lambda e: [f'Tirer le moteur {e} droit par la droite, débrancher ses deux câbles en main', f'Tirer le moteur {e} gauche par la gauche, débrancher son lien']
D(2,
  *car_roue('avant'),
  'Déclipser l’arrêt d’urgence, dégager le câble des roues de sa fente',
  *car_roue('arrière'),
  ('Déclipser le LiDAR, le débrancher en main, décoller son adaptateur', 'L’adaptateur glisse vers la gauche.'))
D(3,
  'Défaire les deux blocs de roues gauches (×2)',
  'Défaire les deux blocs de roues droites (×2)',
  ('Déclipser la cassette avant, la sortir par l’avant', 'La lever de 4 mm, l’avancer de 80 mm, puis la monter.'),
  'Lever la cassette arrière',
  ('Desserrer les plaquettes et tirer les deux roues gauches (×2)', 'Chaque bloc sort entier : palier, axe et roue.'),
  ('Desserrer les plaquettes et tirer les deux roues droites (×2)', 'Chaque bloc sort entier : palier, axe et roue.'),
  ('Lever le berceau de la batterie', 'Avant la cassette arrière : sa tablette passe au-dessus d’elle.'))
D(4,
  'Dévisser les deux convertisseurs du mur',
  'Dévisser le porte-fusibles, puis la platine',
  ('Écarter les crochets : sortir le relais, la borne et les deux cartes', 'Un tournevis plat de 3 par crochet.'),
  'Dévisser le bloc d’aluminium de la puce',
  ('Dévisser le Pi 5 et son cadre, débrancher les capteurs en main', 'La carte microSD sort par l’arrière sans rien démonter.'),
  'Débrancher les fils du mur, posé à plat')
D(5,
  ('Lever le mur câblé d’un seul geste', 'Toute l’électronique sort avec lui.'),
  'Déclipser la prise du pied et les prises de la tablette',
  'Sortir les câbles des trois attaches',
  'Débrancher les roues, la charge, l’arrêt d’urgence et le LiDAR',
  ('Remonter le socle sur ses cales, à deux', '16 kg sans la batterie.'),
  ('Ôter le fusible de 25 A, puis les deux cosses', 'Une borne à la fois, l’autre coiffée.'),
  ('Ouvrir les sangles, tirer la batterie par le ruban orange', 'La lever de 5 mm, elle sort par la gauche. 2,9 kg.'),
  'Couper l’interrupteur, débrancher la batterie')
car = lambda j: [
    f'Cartouche {j} : débrancher moteur et verrou, dévisser la platine et ôter le disque',
    (f'Cartouche {j} : dévisser le moyeu et la butée', 'Clé de 3 par le mât pour les 4 M4 × 16 ; l’anneau vient avec le moyeu.'),
]
D(6, *car('J1'), *car('J2'))
m = 'Tourner autour du centre de l’arc en tirant.'
D(7,
  ('Déboîter S1-3 et sortir les deux entretoises du pied', m),
  ('Déboîter S1-1 et S1-2, décoller le capteur Hall', m),
  'Sortir la gaine de S1 de sa goulotte',
  ('Sortir la cartouche J1', 'D’un bloc : moteur, réducteur, verrou et moyeu.'),
  'Ôter le couvercle J1',
  'Tirer la languette et débrancher le moteur J1',
  ('Lever S1 d’entre les équerres', '1,9 kg, à deux : l’un tient S1, l’autre sort les axes.'),
  'Pousser les deux axes dehors par la droite',
  'Dévisser les deux boutons de droite à la main',
  'Débrancher la poignée du pied')
D(8,
  ('Déboîter les deux pièces de S2', m + ' L’aimant et le capteur Hall restent collés.'),
  'Sortir la gaine de S2 de sa goulotte',
  ('Sortir la cartouche J2 par le dos', 'La tirer par son mât.'),
  'Ôter le couvercle J2',
  'Déclipser et débrancher le moteur J2',
  ('Desserrer la vis à coin, tirer S2 du mât de J1', 'Verrou fermé, goupille lisse Ø 4 dans J1. À deux.'),
  ('Tirer la poignée J1', 'Par ses deux languettes : la prise s’ouvre en sortant.'))
D(9,
  'Dévisser et sortir le moteur J7',
  'Dévisser le doigt mobile',
  'Ôter le palonnier et dévisser le moteur J6',
  'Dévisser et sortir le moteur J5',
  'Ouvrir l’avant-bras en deux',
  'Dévisser le poignet des palonniers de J5',
  ('Ouvrir le tambour J5 et dérouler le faisceau de J5', 'Le bras posé : ce capot porte. Un tournevis de 2,5 dans son encoche le décolle.'),
  ('Dévisser la main, doigt ouvert, et dérouler le faisceau de J6', 'Tournevis de 2,5 × 125 mm par la place de la caméra.'),
  'Retirer les deux gants, tirer la caméra de main et débrancher J7',
  'Dévisser l’embase du pivot J3',
  'Ouvrir le bras en deux',
  'Faire glisser les moteurs J3 et J4 par la gauche',
  'Dérouler le faisceau de J4, débrancher J4 et J3 et tirer l’avant-bras',
  ('Dévisser les quatre couvercles, puis le tambour J4', 'Le bras posé : les deux M3 × 6 portent le couple de J4. Un tournevis de 2,5 dans l’encoche décolle le capot.'))
D(10,
  ('Dévisser le hub USB', 'S3 fermé, il sort aussi par la fenêtre de la caméra, en basculant.'),
  ('Déboîter la seconde pièce de S3', m),
  ('Dévisser le bras de la fourche de S3', 'Le bras à plat sur la table.'),
  ('Dévisser le couvercle de S3, sortir la gaine', 'Clé coudée de 1,5, par l’intérieur de la fourche.'),
  'Dévisser le pivot J3 et le capot J3, dérouler le faisceau',
  'Dévisser la caméra de tête de son tiroir',
  'Desserrer la vis captive, tirer le tiroir de la caméra et débrancher',
  ('Desserrer la vis à coin, lever S3 et le bras', '2,3 kg, à deux. Bras replié et sanglé, goupille lisse Ø 4 dans J2.'),
  ('Couper l’interrupteur, débrancher la batterie et tirer la poignée J2', 'Avant tout le reste. Tenir le bras : les verrous se ferment, J3 et J4 n’en ont pas.'))
