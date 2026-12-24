# Câbles du bras dans J3 et J4

Les cinq fils qui vont à la main passent dans un tambour plat à chaque axe, comme à J5 : USB Ø 2,8, deux fils de puissance Ø 2,3 et une paire de données 2 × Ø 1,1. Entre les axes, ils sont dans des canaux fermés. Reporté dans le modèle 3D Builds « Nano S ».

![Aperçu](apercu.png)
![Robot complet](robot-complet.png)

## Ce qui change
- **J3** : la paroi du tambour est sur le bras, le moyeu sur S3. Le verrou à 24 encoches et les butées passent à l'extérieur de la joue, sur `pivot_j3`. `embase_j3` remplace la couronne crantée. Le roulement 16 × 24 × 5 est dans `capot_j3`.
- **Verrou de J3** : un seul doigt d'acier, bec de 3 × 3 mm, guide de 8 × 6,8 mm, poussé par un ressort. Son téton Ø 3 dépasse dans une fente de la joue : il retient le doigt et sert à le reculer à la main, 3,5 mm.
- **S3** : l'ancienne gouttière est bouchée. Les fils passent dans un canal fermé par `couvercle_s3`, posé par l'intérieur de la fourche, deux M2.
- **J4** : la paroi est sur le bras, le moyeu sur l'avant-bras. `capot_j4` ferme le tambour.
- **Bras et avant-bras** : canal de 14 mm, deux couvercles chacun, une languette et une M2 × 6 par couvercle. Le canal de l'avant-bras rejoint celui de la main.
- **Prises de J3, J4 et J5** : un passage Ø 9 relie le canal à chaque moteur.
- **Pose repliée** : J4 passe de −126,35 à −131°. Avec la nouvelle main, l'ancien angle mordait dans S1. Jeu restant : 2,6 mm. L'encombrement ne change pas.

## Alimentation
J3 est maintenant sur la paire de J4 à J7. Une seule paire traverse J3 au lieu de deux.

| Courant nominal | Avant | Après |
|---|---|---|
| Paire 1 (J1, J2, et J3 avant) | 11,3 A | 7,5 A |
| Paire 2 (J4 à J7, et J3 après) | 6,5 A | 10,2 A |

- Les fusibles sont à recalculer. Un des XT30 de J2 devient inutile.
- Le câble des capteurs s'arrête dans S3. Le capteur du verrou de J3 est supprimé.
- Ø 2,3 correspond à un AWG18 silicone, ou à un AWG16 à gaine fine. Un AWG16 silicone courant fait environ 3,0 mm et n'entre pas. À vérifier sur la bobine avant d'acheter.

## Matières et masses
- `pivot_j3` en 7075, `embase_j3` en 6061, doigt du verrou en acier.
- `capot_j3` en PETG à 100 %, S3 à 100 % autour de J3, le reste comme avant.
- Masses du trancheur, dans `source/masses.json`. Le bras complet pèse 156 g de plus : 1,51 kg contre 1,35 kg.

## Montage
1. J3 : visser l'embase sur le bras, 4 M3 fraisées.
2. Glisser le ressort et le doigt du verrou dans la joue de S3.
3. Glisser le bras dans la fourche, décalé de 0,7 mm du côté du réducteur, puis le ramener : la lèvre du tambour entre dans sa rainure.
4. Enrouler les fils, poser le capot et son roulement (3 M3), puis le pivot (3 M3 × 25, classe 12.9).
5. J4 : glisser l'avant-bras sur le moteur, enrouler les fils, poser le capot (2 M3 dans le palonnier).
6. Coucher les fils dans les canaux et poser les couvercles. Pour ceux de S3, tournevis de moins de 85 mm.

## Contrôles passés
- Aucun choc : J3 de −80 à 112° tous les 6°, J4 de −140 à 50° tous les 5°. Bras contre S1, S2 et le socle : replié, pendant que J1 déplie le S, à l'ouverture et au lever.
- Pliure la plus serrée de l'USB : 10,7 mm à J3, 11,6 mm à J4 (il en faut 8,4).
- Les 16 vis sont accessibles.
- Fils vus dans trois poses : 3 % des directions au pire, sur 1 à 3 points par fil.
- Équilibre au banc : marge de 24,7 mm à l'arrêt (25,7 avant), 13,9 mm au freinage (14,9 avant).
- Verrou, calcul à la main avec 12 N·m : dent 186 MPa, guide dans le plastique 14 MPa, vis du pivot 162 MPa.

Bras tendu, 500 g en main, masses du bras + 15 % :

| Axe | Couple | Part du nominal |
|---|---|---|
| J3 | 9,6 N·m | 54 % |
| J4 | 4,1 N·m | 62 % |
| J5 | 0,87 N·m | **89 %** |

## À reprendre
- **S3 ne tient pas au calcul par éléments finis**, imprimé avec 4 parois et 8 % de remplissage. Il faut un facteur de 2, pour 13,3 N·m (1,5 fois le bras tendu avec 500 g). Le premier calcul à la main de la joue (2 MPa) était trop optimiste. Ne pas imprimer S3 en l'état.

| Cas | Facteur | Déplacement | Point faible |
|---|---|---|---|
| Moteur en charge, ancienne pièce (12,3 N·m) | 0,40 | - | vis M4 entre les deux moitiés de S3 |
| Moteur en charge, nouvelle pièce | 0,28 | 2,7 mm | même vis M4 |
| Bras tenu par le verrou, nouvelle pièce | 0,09 | 7,2 mm | logement du doigt du verrou |
| Moteur en charge, nouvelle pièce pleine à 100 % | 0,35 au plus | 2,0 mm au moins | même vis M4 |
| Bras tenu par le verrou, nouvelle pièce pleine à 100 % | 0,19 au plus | 5,2 mm au moins | vis du capot J3 |

  Le solveur donne ces chiffres comme approximatifs. Le remplissage ne suffit pas : la joue et la jonction des deux moitiés de S3 sont à redessiner.
- **J5 dépasse la règle des 80 %.** Il la respecte jusqu'à 440 g. Le banc, plus prudent, donne 95 % (86 % avant). Pistes : STS3250, ou une main plus courte.
- Bras déplié vers le bas (J3 au-delà de 40° avec J4 presque droit), il touche S1 et S2 : à interdire dans le logiciel.
- Spires serrées en fin de course (2,2 mm entre axes pour un USB de 2,8) : elles se touchent. Essai au banc.
- Prise de J6 : non dessinée.
- Capteur de J3 : à replacer.
- Vis, roulement, couvercles et verrou : masses estimées.

`source/run.sh bras34.py` refait les pièces, `ctl.sh` lance tous les contrôles. `model.py` puis `parts.py` écrivent les fichiers du modèle, `entier.py`, `jeu.py` et `couple.py` contrôlent le robot complet.
Repère : J3 à 0, J4 à x = −380, doigts vers −X.
