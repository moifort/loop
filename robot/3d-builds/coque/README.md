# La coque de One, à clipser

Dessinée le 31 décembre 2026 pour ressembler au n° 26 « Givre » de la page des habillages, en **filament transparent**. L'orange vient des vrais câbles, vus à travers : aucune lumière.
**Aucune vis, aucun aimant.** Rien n'est imprimé ni mesuré : tout vient des volumes du prototype du 25 décembre.

![La coque sur le vrai robot, câbles orange](givre.jpg)

**En 3D dans le navigateur** : [index.html](https://heylino.ai/robot/3d-builds/coque/). On tourne autour, on plie le robot, on enlève la coque ou on l'éclate.

**Le robot entier, sa coque et sa station** : la page 3D Builds [« Nano S, prototype »](https://claude.ai/artifact/TPBjjSfCYwcXLvkpPKcGog) (privée). Elle est produite par `./run.sh builds.py DEST` sur une copie du projet du prototype, sans toucher à l'original.

![Le socle, 126 mm de haut et 242 mm de large, au ras des roues](socle.jpg)

![La coque montée, puis ouverte](robot.jpg)

Les deux premières images sont des rendus. Le flou d'un vrai filament se jugera sur une pièce imprimée.

## Quoi imprimer en quoi

| Pièces | Filament |
|---|---|
| Coque du S, du bras et du socle | PETG transparent, paroi de 0,9 mm (deux lignes de 0,45), 2,4 mm au socle |
| **Ossature du S et du bras, supports du socle** | **PETG transparent aussi.** En blanc, ses découpes se dessinent sous la coque et cachent le câble |
| Joues de l'épaule, disques du coude | PETG blanc |
| Anneaux de J1 et J2 | Orange. Ce sont les 4,5 derniers millimètres de quatre pièces (`s1_dos_3`, `s1_ventre_2`, `s3_dos_1`, `s3_ventre_1`) : un changement de filament à cette hauteur |
| Câbles | Gaine orange dans le S, le bras et l'avant-bras |

Changer le filament de l'ossature ne change pas son dessin, mais sa solidité est à revérifier sur la pièce témoin.

## Comment ça se monte

1. **Dos du S** · Il s'enfile par l'extérieur de la courbe. Ses deux côtés s'écartent de 1 mm et se referment sur l'ossature.
2. **Bandes** · Elles ferment l'intérieur de la courbe. On engage un bout, on appuie : les pattes passent sous le bord des dos.
3. **Joues, bras, avant-bras** · Deux moitiés à chaque fois. Les deux disques du coude se collent au ruban fin sur la première moitié de l'avant-bras.
4. **Socle** · Deux moitiés poussées par les côtés. Elles prennent aussi le bas du S. Chacune glisse sur le bord de la plaque alu, trois rails par côté (X −148, 30 et 130), sous la tôle haute du lest, et s'accroche à l'autre par huit crochets.

Pour ouvrir : les bandes d'abord, en partant du haut. Le socle s'enlève seul, par les côtés. Ensuite chaque dos s'enlève seul, sans toucher aux autres.

## Les pièces

| Zone | Éléments | Masse |
|---|---:|---:|
| Socle, pied du S compris | 2 à clipser | 1 020 g |
| S1 | 5 à clipser | 305 g |
| S2 | 4 à clipser | 197 g |
| S3 et joues | 6 à clipser | 199 g |
| Bras | 2 à clipser | 103 g |
| Avant-bras | 2 à clipser, 2 disques | 84 g |
| **Total** | **23** | **1 907 g** |

Masse calculée sur le volume plein à 1,27 g/cm³, pas sortie du trancheur. La première version du jour pesait 2 361 g.
Il y a 33 impressions pour un plateau de 256 mm : chaque moitié du socle se colle en quatre, à mi-épaisseur pour ne pas faire de trait sombre, chaque moitié du bras et de l'avant-bras en deux (fichiers `a` et `b`).

## Le pied

Le S ne se pose plus sur le socle, il en sort. Le talon et la semelle ont disparu, le socle les remplace.

- **Devant** · Un quart de cercle de 78 mm descend du bout du S jusqu'au toit. Robot replié, l'épaule se loge dedans, à environ 5 mm.
- **Derrière** · Un arc de 64 mm part du dos du S et finit autour de l'arrêt d'urgence. Il reste environ 3,5 cm entre le bouton et le pied.
- **Sur les côtés** · Le pied fait 117 mm de large, exactement comme le S, jusqu'aux courbes qui rejoignent le socle. Avant, il en faisait 147.

Le même dessin sert aux habillages : `../habillage/source/pied.py`.

## Les équerres passent dans le S

![Équerres en bleu, goupilles en orange, coque en transparence](pied.jpg)

C'est ce qui permet un pied aussi fin. Proposition écrite dans `source/pied_dedans.py` et `source/equerre_pied.part.txt`, le prototype n'est pas modifié.

| Pièce | Avant | Maintenant |
|---|---|---|
| Deux équerres | Alu 5754 de 4 mm, à l'extérieur du S | **Acier S235 de 4 mm.** Même semelle, mêmes quatre vis. Au-dessus de la cassette avant, elles rentrent de 14 mm et montent dans le S |
| Bas du S (`s1_4`) | Coincé entre les équerres, 322 g | Deux fentes, une nervure de 8 mm de chaque côté, 381 g |
| Deux axes | M6 et entretoises, têtes à l'extérieur | Goupilles 12 × 100 taraudées M6 (ISO 8735), tenues à gauche par une vis et une rondelle noyées |

**Montage** · Équerres d'abord, sur la plaque. Le S descend tout droit dessus, puis les deux goupilles se poussent par la gauche. Aucun contact en chemin, câbles compris. Les trous des équerres s'alèsent à 12 H7, les deux ensemble : avec du jeu, le haut du S bougerait.

**Tenue de l'équerre**, calculée avec les efforts du prototype. Le S étant tenu sur 90 mm au lieu de 118, l'effort de côté passe de 240 à 316 N par équerre.

| Cas | Avant, alu | Même forme en alu | Acier retenu |
|---|---:|---:|---:|
| S penché, 2 visé | 3,3 (estimation) | **0,8** | **2,3** |
| Bras tendu, 2 visé | 2,2 | 2,4 | 7,2 |
| Déplacement du haut de l'équerre, S penché | 0,1 mm | 3,9 mm | 1,2 mm |

- **Plus souple de côté** · Le haut du robot devrait bouger d'environ 2 mm de plus au pire effort.
- **Bas du S** · Un calcul grossier, par cubes de 2,75 mm, donne une contrainte maximale de 3,8 MPa contre 4,4 avant.
- **Masse** · 0,6 kg de plus, en bas. Les marges de stabilité gagnent environ 2 mm au banc, J1 ne change pas.

Rien n'est imprimé ni plié. À faire vérifier par quelqu'un du métier avant de fabriquer.

## Le socle plus étroit : 1er janvier 2027

Trois demandes de Thibaut : la prise et l'interrupteur sur le côté, le même arrondi sur toute la longueur, une coque au ras des roues.

- **Largeur** · 242 mm au lieu de 270. Les flancs sont à 121 mm de l'axe, les roues à 120,8. L'emprise passe à 65 × 24,2 cm.
- **Une seule section** · Un quart d'ellipse de 46 × 50 mm fait tout le tour, devant, derrière et sur les flancs. Plus de bosses au-dessus des roues, ni autour du LiDAR et de l'arrêt d'urgence. L'arrondi de l'avant faisait 54 × 52 : à cette taille, la batterie ne passait plus.
- **Prise et interrupteur** · À gauche, 5 cm derrière la roue avant, dans une fenêtre de 41 × 28 mm. Ils restent en retrait des roues.

La forme est dans `source/socle_forme.py`. La tôle alu faisait 260 mm, plus large que les roues. L'intérieur est donc resserré aussi :

| Pièce | Maintenant |
|---|---|
| Plaque alu | 235 mm de large au lieu de 260. Deux vis M6 rentrent : (173 ; 108) et (−0,7 ; −109) |
| Lest | 234 mm de large, six encoches pour les rails. **Une tôle de 4 mm en plus sous la plaque**, 142 × 160 mm, 0,7 kg, tenue par les quatre vis des équerres, 4 mm plus longues. Garde au sol 24 mm à cet endroit |
| Batterie | 20 mm vers le milieu, avec ses murets et sa sangle. Deux bandes de mousse adhésive collées dessus, 25 × 120 × 6 mm, de part et d'autre de la sangle |
| Porte-fusibles des moteurs | 9 mm vers le milieu |
| F1, F2, F3 | Couchés sur une tablette à 84 mm, au-dessus du convertisseur 5 V. F2 est plus en avant, passé la batterie |
| Ordinateur | 12,5 mm vers l'intérieur et 12,5 mm vers l'avant, 8,5 mm plus bas. Ses deux borniers 12 V s'écartent pour laisser passer ses fiches. Le bas de la carte entre dans deux rainures, les deux vis du haut restent : 34 vis au lieu de 36 |
| Convertisseur 5 V | 4 mm. Il sort par la droite, en passant un rebord de 2 mm |
| Carte des servos | 3,6 mm. Posée sur quatre plots, tenue par quatre clips |
| Relais, deux borniers | 3 à 4 mm |
| Supports de capteurs aux quatre coins | 9 mm vers l'intérieur |
| Bas du S (`s1_4`) | Ses deux coins avant sont arrondis : carrés, ils perçaient la coque |
| Fils du socle | 42 fils redessinés, tenus par dix colliers |

C'est une **proposition**, écrite dans `source/dispo.py`. Le prototype n'est pas modifié : si on la garde, il faut reprendre la tôle, le lest, la platine, le berceau, le support avant, les huit longueurs de fils ci-dessous et la notice.
Aucun nouveau contact entre pièces rigides.

### Les fils

`source/range_fils.py` les place : il part des chemins de `dispo.py`, écarte les fils entre eux et des pièces, et garde un rayon d'au moins 2,35 diamètres (2,7 pour une gaine).

| | Avant | Maintenant |
|---|---|---|
| Fils qui se traversent | 76 | 0 |
| Plis trop serrés | 14 | 0 |
| Fils dans une pièce | 7 | 0 |

Huit fils sont à couper plus longs que dans `cables.csv` :

| Fil | Tracé | Prévu | À couper |
|---|---|---|---|
| C1a | 102 mm | 100 | 125 |
| C1b | 69 mm | 60 | 90 |
| C2a | 126 mm | 90 | 180 |
| C2e | 70 mm | 70 | 90 |
| C3a | 235 mm | 100 | 255 |
| C3b | 185 mm | 100 | 205 |
| C3c | 97 mm | 100 | 120 |
| C5c | 24 mm | 30 | 60 |

C8d est juste : 180 mm tracés pour 200 coupés. En prendre 220.

## Ce qui reste différent du n° 26

- **Le trait orange est plus fin** · C'est le vrai chemin des câbles. Il se voit bien sur S1 et S2, moins sur S3 et sur l'autre face.
- **Moteurs visibles** · Une tache sombre derrière la coque près de J1, J2 et J4.
- **Tube un peu moins rond à l'intérieur de la courbe** · Les clips ont besoin d'un coin de 18 mm. L'extérieur est à 28.
- **Joints visibles** · Deux traits fins sur chaque côté du socle, un sur chaque segment du S. Un trait fait aussi le tour du pied, à 196 mm : le haut est collé, il ne tient pas sur le plateau.
- **Poignet et pince nus.**

L'emprise est de 65 × 24,2 cm, au lieu de 65 × 27.

## Contrôles

| Contrôle | Résultat |
|---|---|
| Contact à l'arrêt | Aucun avec une pièce rigide |
| J2, J3, J4, J5 | Libres sur toute la course, par pas de 2 à 22° |
| J1 | Libre à ±120° bras déplié. Au-delà, replier le bras d'abord |
| Replié | Passe, avec 2,1 mm au plus serré, entre le doigt et S1. **L'objectif est de 3 mm** |
| Retrait de chaque pièce | Possible en ligne droite, côtés écartés de 1 mm. Pour le bras, tourner J3 d'abord |
| LiDAR | Toit 21 mm plus bas : le faisceau passe à environ 26 mm au lieu de 5 (hauteur estimée). Le pied en cache une partie vers l'arrière |
| Marge à l'arrêt | 25,0 mm pour 20 |
| **Marge au freinage** | **12,0 mm pour 10.** 11,8 avec la coque large, même calcul au banc, même masse totale. 9,8 sans la tôle de 4 mm |
| **Moteur J1** | **87 % du couple, pour 80 % au plus.** 79 % sans coque. Écart accepté par Thibaut le 1er janvier 2027 : il peut baisser, pas monter |

Le calcul du 31 décembre donnait 10,0 mm pour la coque large, avec des masses plus sévères. C'est l'écart entre les deux coques qui compte ici.

| Accès aux composants | Batterie, fusibles, convertisseur, carte des servos, relais, ordinateur, prise, LiDAR et bouton d'arrêt sortent tous en ligne droite. La carte des servos sort après le convertisseur |
| Vis du socle | Tournevis de 7 × 90 mm : 21 passent sur 34. Une pièce gêne 9 vis, un fil seul en gêne 4. Avant : 10 et 3 sur 36 |
| Trancheur | Les huit pièces du socle tiennent sur le plateau : 1 143 g avec supports, 58 h |
| **Toit du socle** | Seul, il plierait de 6 à 15 mm pour 10 kg posés dessus, estimé à la main. Au-dessus de la batterie, il s'appuie maintenant sur les mousses après 0,6 mm. Elles s'écrasent d'environ 1 mm de plus, 1,5 mm si une seule porte (EPDM cellulaire mi-dur, estimé). La boucle de la sangle est à 3 mm du toit : il ne la touche pas. **Ailleurs, il plie toujours** : ne rien poser dessus |

**Pas fait** : force des clips avec la paroi de 0,9 mm, calcul du toit par éléments finis, choc, chaleur à l'intérieur, champ du LiDAR. Rien n'est mesuré sur une vraie pièce.
**À imprimer en premier** : un dos et une bande de S2, en transparent. Ils règlent le clip et montrent le vrai flou.

## Refaire

Il faut la copie du projet dans `robot/archives/prototype-20261225`, hors git. Depuis `source/` :
`./run.sh fais_s.py` · `./run.sh fais_bras.py` · `./run.sh fais_socle.py`, puis `./run.sh controle.py pose`, `course j3`, `retrait`, `epaisseur`, `./run.sh plie.py fin` et `./run.sh vue.py image.png tout`.
Les fils : `./run.sh range_fils.py` après chaque déplacement dans `dispo.py`, puis `./run.sh acces.py` (démontage et tournevis) et `./run.sh trancher.py` (Bambu Studio).
Les rendus : `./run.sh givre_sort.py robot.npz`, puis `./rendu.sh robot.npz image.jpg duo` (ou `haut`, `epaule`, `socle`, `pli`). La page 3D : `./run.sh page_sort.py robot.npz` réécrit `robot.bin`.
