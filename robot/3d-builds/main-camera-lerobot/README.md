# Main avec la caméra LeRobot, câbles enroulés dans J5 et J6

Étude du 24 décembre 2026. Reportée dans le modèle 3D Builds « Nano S », pas encore imprimée. Remplace la sonde d'endoscope de `tiroir-main`.

## Caméra
Module USB UVC 32 × 32 mm de LeRobot / XLeRobot (InnoMaker U20CAM-1080P). Fiche : objectif M12, mise au point à la main, 130° en diagonale.
La hauteur de l'objectif (24 mm), le diamètre de sa tête (16 mm) et la place de la prise sont estimés sur photo : **à mesurer sur la vraie carte avant d'imprimer**.

## Ce qui change
| | Avant | Après |
|---|---|---|
| J5 → point de prise | 123 mm | 138 mm |
| Axe J7 (X ; Z) | 93,5 ; 15,5 | 108,5 ; 21,5 |
| Hauteur de la main | 56 mm | 69 mm |
| Bague de J6 | - | Ø 65,6 mm |
| Pièces imprimées, masse estimée | 73 g | 126 g |

## Vue de la caméra
Première version refusée : le doigt du bas cachait la moitié basse de l'image. La prise descend de 8 mm sous l'axe de J6 et la racine du doigt fixe s'amincit (13 à 18 mm de large).

| Part de l'image | Première version | Cette version |
|---|---|---|
| Doigt du bas | 26 % | 10 % |
| Objet Ø 45 tenu, partie visible | 91 % | 93 % |
| Même objet 60 mm devant | 97 % | 100 % |
| Volume entre les doigts, pince à 26° | 94 % | 83 % |
| Volume entre les doigts, pince à 60° | 42 % | 47 % |

Image simulée avec la position estimée de l'objectif (`vue-camera.png`). Le point de prise logiciel passe à (138 ; 0 ; -8). Avec 500 g, ce décalage ajoute 0,04 N·m sur J6.
Doigt fixe, calcul de poutre : 8 MPa à la force nominale (33 N), 25 MPa moteur calé (100 N). À imprimer couché, sans essai réel à ce jour.

## Tambours de câble
Fils sur une seule couche : USB Ø 2,8, deux fils de puissance Ø 1,8, deux fils Ø 1,1. La longueur reste constante, le rayon mobile est de 14 mm au moins.

| Axe | Course | Rayons du tambour | Câble enroulé |
|---|---|---|---|
| J6 | 320° | 12,6 à 31 mm | 292 mm |
| J5 | 190° | 12,6 à 27 mm | 181 mm |
| J4, calcul seul | 190° | 12,5 à 28 mm | 147 mm |
| J3, calcul seul, côté pivot | 192° | 32 à 52 mm | 524 mm |

## Plis fixes et fils visibles
Règle : au moins 3 fois le diamètre du fil. Rayon le plus serré, tambours à mi-course :

| Fil | Avant | Maintenant | Minimum |
|---|---|---|---|
| USB Ø 2,8 | 7,6 mm | 10,9 mm | 8,4 mm |
| Puissance Ø 1,8 | 4,2 mm | 7,7 mm | 5,4 mm |
| Bus Ø 1,1 | 3,4 mm | 4,9 mm | 3,3 mm |

Les deux jours près de J5 sont fermés : aucun point de fil exposé (seuil de 2 % des rayons), à mi-course (`cables.png`). La joue de J5 dépasse de 2,4 mm de plus. Depuis l'ajout des vis, 1 point sur 60 de l'USB est juste au seuil, au centre du moyeu de J6.

## Cotes du ST3215 corrigées
Fiche Feetech et modèle SO-ARM100 : l'axe est à 10,2 mm du bout du carter. Les 12,5 mm utilisés jusqu'ici vont du milieu du carter à l'axe. Logements de J5, J6 et J7 refaits. Sources : [fiche](https://core-electronics.com.au/attachments/uploads/sts3215-smart-servo-datasheet-translated.pdf), [SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100).

## Vis et ordre de montage (`vis.png`)
22 vis : 16 M3 × 5 à tête bombée, 4 M2 × 6 et 2 M2 × 8 autotaraudeuses fraisées. En plus, la vis centrale M3 × 6 de chaque palonnier, vendue avec le moteur.

1. J5 dans l'avant-bras : 2 M2 × 8, par le tambour.
2. J6 dans le poignet : 2 M2 × 6, par l'avant. Poser le palonnier.
3. Poignet enfilé sur J5 : 4 M3 côté moteur, vis centrale par le trou du milieu.
4. Fils posés dans le tambour, puis capot de J5 : 2 M3.
5. J7 dans la paume : 2 M2 × 6.
6. Paume sur J6 : 4 M3, par la place de la caméra. Possible aussi avec le doigt monté, ouvert à 45°.
7. Doigt sur J7 : 4 M3 côté moteur, 2 M3 côté palier, vis centrale.
8. Tiroir de la caméra : sans vis.

Chaque vis a été contrôlée avec un tournevis Ø 4,5 mm.

## Verrou du tiroir
Languette imprimée de 1,5 mm, à côté de l'objectif. Pousser le tiroir : elle s'enclenche. Pour l'ouvrir, lever son bout de 1 mm par l'avant et tirer sur le côté. Déformation estimée 1,3 % : PETG conseillé.

## À reprendre
- J5 au-dessus de la règle des 80 % avec 500 g : 89 % avec les masses du trancheur, 95 % au banc (86 % avant). Essayer le STS3250 : mêmes cotes annoncées, 16 kg·cm nominaux.
- Fils : le capot de J5 ouvre le tambour, mais les passages vers J6 restent à la taille des fils. Passer les contacts sertis un par un, puis clipser les boîtiers.
- Place des prises sur J6 et J7 (celle de J5 est faite), et fin du câble USB jusqu'à la carte : non dessinées.
- Solidité hors doigt fixe et tenue du verrou dans le temps : non vérifiées.
- Frottement des spires en fin de course et usure du câble : essai au banc.
- Repère : X vers les doigts. Pour le modèle 3D Builds, inverser X.

`vis.py` contrôle les vis, le montage et le verrou. `source/run.sh main.py` refait les pièces et les contrôles, `champ.py` la vue, `oeil.py paume` l'image réelle de la caméra, `effort.py` la flexion du doigt, `cache.py` la visibilité des fils, `j5.py` le couple.
