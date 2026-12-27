# Imprimer Nano

**Un témoin à lire, un dossier à ouvrir, 25 plateaux à lancer dans l’ordre du tableau.** 189 h de machine, 5,4 kg de plastique, supports compris. Sans arrêt, il faut 8 jours ; avec un plateau la nuit et un le jour, compte deux semaines. **Certains plateaux attendent un essai ou un achat** : la colonne « Pas avant » le dit.

Matière : **PETG Basic**, 7 bobines de 1 kg, et une bobine de TPU 95A HF pour les gants. Machine : Bambu Lab X2D, buse de 0,4, plateau PEI texturé.

## 1. Le témoin

1. Sèche la bobine 8 h à 65 °C. Mets un voile de colle sur le plateau.
2. Dans `3mf/`, imprime `00-temoin.3mf`, **celui posé à côté des quatre dossiers**. Ceux qui sont dans les dossiers portent déjà un jeu : ils faussent la lecture.
3. Lis la clé, mesure la grande plaque, casse l’éprouvette : [TEMOIN.md](TEMOIN.md).

| Fichier | Durée | Poids |
|---|---|---|
| `00-temoin` | 2 h | 39 g |

## 2. Le dossier

| La clé s’arrête au trait | Ouvre | si la grande plaque mesure au moins | sinon ouvre |
|---|---|---|---|
| 0 | `3mf/0.05` | 139,4 mm | rien |
| 0,05 | `3mf/0.05` | 139,8 mm | `3mf/0.10` |
| 0,10 | `3mf/0.10` | 139,9 mm | `3mf/0.15` |
| 0,15 | `3mf/0.15` | 140,0 mm | `3mf/0.20` |
| 0,20 | `3mf/0.20` | 140,1 mm | rien |

- Entre deux traits, prends le plus grand.
- **Dossier 0.15 ou 0.20 : imprime d’abord le témoin de ce dossier.** La clé doit s’y arrêter à 0 ou 0,05.
- **Témoin à recommencer** : « rien », clé au-delà de 0,20, plaque plus courte de 0,3 mm que le chiffre, ou second témoin raté. Sèche la bobine 8 h et reprends le témoin sans jeu, celui posé à côté des dossiers. Deux fois de suite : change de bobine.
- **Tu changes de dossier une seule fois, et seulement après `01-main`**, si le tiroir ne glisse pas dans une fente bien vidée. Passe au dossier au-dessus, imprime son témoin si c’est 0.15 ou 0.20, refais `01-main`, garde les autres pièces. Déjà en 0.20 : témoin à recommencer.
- Ensuite, garde ce dossier jusqu’au bout, même en changeant de bobine, et mets les trois autres de côté. Une pièce qui coince se gratte : [JEUX.md](JEUX.md).

## 3. Les plateaux, dans l’ordre

Double-clique sur le fichier. Si Bambu Studio parle de préréglages personnalisés, c’est normal : accepte. Clique sur **Trancher le plateau**, puis sur **Imprimer plateau**. Reste devant les dix premières minutes.

| Fichier | Ordre | Bobine | Pas avant | Pièces | Durée | Poids | En sortant du plateau |
|---|---|---|---|---|---|---|---|
| `00b-gabarits` | 1 | 1 | témoin lu, dossier choisi (E1) | Levier d’essai, chaise d’essai, cale à roulement, bloc de roue d’essai | 3 h 50 | 161 g | Lis le diamètre du roulement avant de te servir de la cale. |
| `00c-chute` | 2 | 1 | témoin lu, dossier choisi (E1) | Coin d’essai des bornes, rail d’essai d’un porte-fusible | 1 h 50 | 27 g | Essai des bornes : trois bornes et leurs fils entrent, claquent, ressortent dix fois. Garde le rail pour les porte-fusibles : il tient 6 kg au peson. |
| `01-main` | 3 | 1 | témoin lu, dossier choisi (E1) | Paume, poignet, doigt, tiroir de la caméra | 6 h 10 | 122 g | **Reviens voir après une heure** : la pièce repose sur ses supports. **Vide d’abord la fente de la paume**, passe l’ongle sur les deux faces. Le tiroir glisse alors à la main. Sinon, change de dossier : partie 2. |
| `07-avant-bras` | 4 | 1 | témoin lu, dossier choisi (E1) | Avant-bras (coude), avant-bras (poignet) | 7 h 40 | 177 g | **Reviens voir après une heure** : la pièce repose sur ses supports. Emboîte les deux moitiés, à la main, jusqu’à l’épaulement. |
| `08-bras` | 5 | 1 | témoin lu, dossier choisi (E1) | Bras (coude) | 5 h 25 | 132 g | **Reviens voir après une heure** : la pièce repose sur ses supports. |
| `08b-bras` | 6 | 1 | témoin lu, dossier choisi (E1) | Bras (épaule) | 7 h 10 | 163 g | **Reviens voir après une heure** : la pièce repose sur ses supports. Emboîte ensuite les deux moitiés. |
| `04-berceau` | 7 | 2 | E1, E2 et E4 réussis | Berceau de la batterie | 5 h 25 | 165 g |  |
| `05-cassette-avant` | 8 | 2 | E1, E2 et E4 réussis | Cassette avant | 10 h 50 | 306 g |  |
| `06-cassette-arriere` | 9 | 2 | E1, E2 et E4 réussis | Cassette arrière | 11 h 15 | 319 g |  |
| `09-s1-2` | 10 | 3 | éprouvette neuve à 20 kg au moins, colle bonne (E1) | S1-2 | 11 h 25 | 302 g | Regarde la tranche du tenon : pleine, 4 mm environ, sans lamelles. Sinon, n’imprime pas les autres sections. |
| `10-s1-3` | 11 | 3 | tenon de S1-2 plein (E1 bis, essai 4) | S1-3 | 11 h 25 | 299 g | Emboîte S1-2 et S1-3. **S’il faut un maillet, arrête-toi** et gratte : [JEUX.md](JEUX.md). |
| `03b-petites-pieces` | 12 | 3 | témoin lu, dossier choisi (E1) | 2 couvercles du bras, 2 couvercles de l’avant-bras, tiroir de la caméra de tête, support de l’arrêt d’urgence, support de la prise de charge, couvercle S3 | 4 h 40 | 115 g | Essaie les couvercles sur le bras et l’avant-bras. |
| `03c-petites-pieces` | 13 | 3 | témoin lu, dossier choisi (E1) | Capot J5, capot J3, embase du LiDAR, capot J4, bague J4 | 1 h 45 | 48 g |  |
| `11-s1-4` | 14 | 4 | tenon de S1-2 plein (E1 bis, essai 4) | S1-4 | 10 h 50 | 352 g | Les deux axes du pied entrent à la main. |
| `12-s1-1` | 15 | 4 | bornes (E1 bis, essai 1), éprouvette neuve à 20 kg au moins, colle bonne (E1) | S1-1, couvercle J1 | 14 h 05 | 430 g |  |
| `13-s2-2` | 16 | 5 | bornes (E1 bis, essai 1), éprouvette neuve à 20 kg au moins, colle bonne (E1) | S2-2, couvercle J2 | 11 h 05 | 384 g |  |
| `14-s2-1` | 17 | 5 | éprouvette neuve à 20 kg au moins, colle bonne (E1) | S2-1 | 14 h 30 | 462 g | Emboîte S2-1 et S2-2. |
| `15-s3-1` | 18 | 6 | colle bonne (E1) | S3-1 | 13 h 10 | 379 g |  |
| `16-s3-2` | 19 | 6 | bloc réducteur bon (E5 et E6) | S3-2 | 12 h 30 | 322 g | Emboîte S3-1 et S3-2. Le mécanisme J3 entre à la main. |
| `03-petites-pieces` | 20 | 6 | queue du hub pliée (E1 bis, essai 2) | Support du haut du S | 2 h 20 | 51 g |  |
| `03d-platine` | 21 | 6 | relais et porte-fusibles mesurés, rail tenu à 6 kg (E1 bis, essai 3) | Platine | 5 h 30 | 150 g |  |
| `03p-moyeux-paliers` | 22 | 7 | bloc réducteur bon (E5 et E6) | Mât J1, mât J2, pivot J3, 4 blocs de roue, cale de butée J1 | 10 h 50 | 352 g | Le pivot entre dans le petit roulement, à la main. |
| `17-recharge-peau` | 23 | 7 | bobine encastrée retenue (essai 13 de la station) | Peau de la bobine de recharge | 1 h 15 | 55 g | Face lisse vers le sol. Elle ferme la fenêtre du plancher, quatre M3 × 6 fraisées. |
| `18-recharge-support` | 24 | 7 | module de charge reçu et mesuré (station) | Support des cartes de recharge | 1 h 10 | 33 g | Les deux cartes se clipsent sans forcer. |
| `02-gants` | 25 | TPU | bobine de TPU reçue | Gant mobile, gant fixe | 0 h 50 | 12 g | Les gants doivent serrer. |

![Tous les plateaux](planche.png)

- Durées et poids : ceux du logiciel pour le dossier 0.10. Les autres dossiers en diffèrent de quelques pour cent.
- **« Pas avant » prime sur l’ordre.** Les essais E1 à E6 sont dans le [plan d’essais](../6-essais/PLAN.md), avec le chiffre à atteindre.
- **Éprouvette neuve sous 20 kg : n’imprime ni S1 ni S2.** Les plateaux 09 à 14 sont en PETG Basic ; il faudrait les refaire en PETG-CF.
- Le témoin est déjà fait : il se trouve aussi dans chaque dossier, ne le relance qu’en 0.15 ou 0.20.
- **S, bras, avant-bras, mâts : vérifie le fil avant de lancer.** Il en faut le poids du plateau, plus 100 g. Une panne au milieu de la nuit, et la pièce est perdue.
- **Gants, en TPU** : bobine séchée 12 h à 65 °C, posée hors du changeur automatique, fil poussé dans la buse principale. L’autre buse ne passe pas le TPU. Voile de colle sur le plateau, comme pour le PETG : il aide à décoller.
- **Capot J4** : il sera collé dans l’avant-bras à la fin du sachet 8. Pour changer le câble de la caméra, casse-le et réimprime-le seul : une demi-heure, 11 g. Ouvre `03c-petites-pieces.3mf`, sélectionne les quatre autres pièces dans la liste des objets, touche Suppr, tranche, imprime. Ferme sans enregistrer.

## Retirer les supports

Pièce froide, lunettes, pince à bec fin. **Avant tout essai d’emboîtement** : un reste de support fait croire que la pièce coince.

| Pièce | Où | Avec quoi |
|---|---|---|
| Paume, poignet, doigt | tout le dessous et l’intérieur ; dans la paume, la fente du tiroir, 5 mm de haut | pince ; pour la fente, petit tournevis plat, puis l’ongle sur les deux faces |
| Les huit sections du S et les couvercles J1 et J2 | le grand dessous et les fenêtres, de 25 à 72 g par section | pince ; les trous de vis sont vides, sauf un dans S3-2 |
| S3-2 | après le dessous, un brin fin dans un trou de vis, près d’un bord | pousse-le avec une tige de 3 mm |
| Bras, avant-bras | tout le dessous ; un reste au fond du passage des câbles, surtout dans le bras (coude) | pince longue, puis passe un fil d’un bout à l’autre |
| Mâts J1 et J2 | l’anneau de 1 mm sous la collerette | pince fine |
| Blocs de roue | le creux du dessous | pince fine |
| Cassettes, berceau | les cases ; dans la cassette arrière, la colonne du LiDAR par ses fenêtres | pince longue, une heure pour les deux cassettes |
| Platine | sous les becs des quatre cases, parois minces | coupe le support en tranches au cutter, ne tire pas |
| Capot J5 | une colonne dans chacun des deux trous de vis, côté plateau | petit tournevis plat : elle sort par où il entre |
| Capot J4 | l’anneau sous la petite bride, et le bord des quatre rainures | pince, par le côté |
| Coin d’essai des bornes, rail d’essai | deux petits supports sous les doigts ; le bas du rail | pince fine, sans plier les doigts |
| Témoin | les deux morceaux de bras, et les bordures | à la main, puis le cutter |
| Toutes les autres | le dessous et les fenêtres, s’il y en a | pince |

Un reste de support au fond d’un trou de vis : foret du diamètre de la vis, tourné **à la main**.

## Il est minuit, un plateau a raté

| Ce que tu vois | Ce que tu fais |
|---|---|
| Des spaghettis, une pièce décollée | Arrête. Lave le plateau à l’eau chaude et au savon, sèche-le, remets de la colle, relance le même fichier. |
| Une seule pièce ratée sur plusieurs | Sur l’imprimante, **Ignorer les objets** : les autres finissent. Demain, rouvre le fichier, supprime les pièces réussies, relance. |
| Fil emmêlé, et tu es là | Démêle, reprends tout de suite. |
| Plus de fil, ou une coupure de courant | Petites pièces, cassettes, berceau : remets du fil sec, reprends. **S, bras, avant-bras, mâts : recommence** si la pièce a refroidi, la couche reprise à froid casse là. |
| Un coin relevé de moins de 1 mm | Garde la pièce si elle s’emboîte et pose à plat. |
| Une fente entre deux couches | Jette-la, même petite, si c’est le S, un bras ou un mât. |
| Deux ratés de suite, le même plateau | Sèche la bobine, passe à un plateau dont le « Pas avant » est déjà fait, reviens-y demain. |
| Tu ne sais pas | Arrête l’impression, va dormir. Un plateau raté coûte 8 € de plastique au plus. |

Garde les pièces ratées du S : elles servent à essayer la colle et les vis.
