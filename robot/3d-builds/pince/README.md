# Pince de Nano, reprise de zéro

Version du 25 décembre 2026, dans l’artifact 3D Builds « Nano S ». Les plans du site restent gelés.
**Rien n’est imprimé, rien n’est pesé.** Tous les chiffres viennent du calcul.

![Avant et après](avant-apres.png)

## Verdict sur l’ancienne pince

Elle ne faisait pas le travail. Le doigt mobile n’avait que 30 mm de levier : au-delà de 40 mm, il poussait l’objet dehors au lieu de le tenir.
Il cassait aussi avant que le moteur ne cale. L’ancien calcul le croyait plein, il est imprimé à 15 %.

| | Avant | Après |
|---|---|---|
| Objets tenus | Ø 8 à 35 mm | **Ø 1 à 75 mm** |
| Ouverture | 60°, reste 6 mm d’écart fermée | 80°, se ferme à zéro, bouche de 78 mm |
| Verre Ø 70, 500 g, sec | éjecté | tenu dans les 6 sens, à 0,5 N·m |
| Le même, mouillé | éjecté | tenu à 0,75 N·m, soit 77 % du couple nominal |
| Doigt mobile, moteur calé à 2,94 N·m | facteur **0,63** | 1,9 |
| Doigt mobile, moteur bridé à 50 % | 1,3 | **3,8** |
| Paume, moteur calé | facteur **0,85**, plie de 7,6 mm | 1,9, plie de 3,3 mm |
| Paume, moteur bridé à 50 % | 1,7 | **3,8** |
| Poussée de 30 N au bout, sur le côté | 1,3 | 1,7 |
| Objet Ø 35 devant la caméra | à 23 mm, flou de 15 px | à 51 mm, flou de 4 px |
| Jeu entre le doigt et S1, bras plié | 1,7 à 4 mm selon la pose | 4,0 mm |
| Pièces imprimées de la main | 53 g | 79 g |
| Vis | 12 | 12 |

## Ce qui change

- **Paume** · Une seule peau lisse, du disque de J6 au doigt fixe. Le doigt fixe est droit et part du fond de la main. Deux nervures derrière la caméra. L’ancienne fente du fond, qui ne servait plus, est rebouchée : c’était le point faible.
- **Doigt mobile** · Une arche qui passe par-dessus l’objet. Levier de 55 à 60 mm au lieu de 30.
- **Deux gants en TPU 95A** · Sans vis ni colle. Une bosse de chaque côté les retient. Ce sont des pièces d’usure.
- **Caméra** · Même module LeRobot 32 × 32, même tiroir, même prise. Les doigts plus longs l’éloignent de l’objet : on voit ses deux bouts.
- **Poignet** · Un dégagement de 14 mm³. J5 plie à −100° au lieu de −95°, sinon les doigts touchent S1.

![Coupe](coupe.png)

## Méthodes

| Question | Méthode | Outil |
|---|---|---|
| Tient-elle ? | Angle entre les deux contacts. Au-delà d’un certain angle, l’objet part comme un noyau de cerise. | `prise2d.py`, `prise3.py` |
| Et dans tous les sens ? | Simulation MuJoCo, 5 objets, gravité dans 6 directions, couple croissant, frottement 0,5 puis 0,3. | `tenue.py` |
| Est-ce le gant qui touche ? | Distance de l’objet au plastique dur et au gant, pour chaque diamètre. | `touche.py` |
| Est-elle solide ? | Éléments finis en cubes de 0,8 à 1 mm. Parois et remplissage séparés, contrainte entre couches lue à part. Vérifié sur une poutre : 5 % d’écart en flèche, 15 % trop optimiste en contrainte. | `ef.py`, `ef1.py` |
| La caméra voit-elle ? | Image simulée, objet tenu puis à 80 mm. Flou calculé avec une mise au point à 100 mm. | `oeil.py` |
| Se monte-t-elle ? | Chaque pièce retirée pas à pas. Tournevis Ø 7 × 90 derrière chaque vis. Fils contre plastique. | `geo.py`, `visse.py`, `enfile.py` |
| Passe-t-elle sur le robot ? | Course de J1 à J7, seuil à 0,02 mm³. Scénarios « Se déployer » et « Charge en pince ». | `robot/` |
| Combien pèse-t-elle ? | Bambu Studio, réglages de chaque fiche. | `tranche.py` de l’allègement |

`source/run.sh controle.py` rejoue l’essentiel en 11 secondes. Il est au catalogue du banc sous le nom `pince`.
Les scripts de `source/robot/` se lancent avec `PYTHONPATH=../../../allegement/source` et `PROJ=` le dossier du projet 3D Builds.

## Relecture en dix étapes

| Étape | Résultat |
|---|---|
| 1 Intention · 2 Simplicité | Passe. Deux pièces de plus, aucune vis de plus. |
| 3 Pièces imprimables | Passe au trancheur, avec supports. Paume et doigt couchés sur le flanc. |
| 4 Montage | Passe. Doigt ouvert à 30° au moins pour visser la paume. |
| 5 Câblage | Passe pour la main. J6 n’a toujours ni dérivation ni prise dessinée. |
| 6 Mouvement | Passe, J5 replié à −100°. |
| 7 Physique | **Ne passe pas pour J1.** J5 est à 65 % avec le STS3250 déjà dessiné dans la 3D. |
| 8 Solidité | Passe seulement avec J7 bridé à 50 %. |
| 9 Non-régression | Contrôles rapides et `pince`. Les simulations longues utilisent encore l’ancienne pince. |
| 10 Preuve | Calcul seulement. |

## Ce qui reste ouvert

- **J1 passe d’environ 104 à 106 %.** La main pèse 26 g de plus et porte 26 mm plus loin. J1 était déjà trop chargé. Il faut une réduction 4:1, un haut plus léger, ou moins de 500 g au lave-vaisselle.
- **Le banc comptait J5 avec l’ancien servo.** La version « Ossature allégée » y est notée à 101 % et 0,49 kg. Avec le STS3250, elle est à 63 % et 0,66 kg. La pince neuve donne 65 % et 0,64 kg.
- **Brider J7 à 50 % dans le servo** (`Max_Torque_Limit` à 500). LeRobot le fait déjà pour sa pince. Sans ça, le facteur tombe à 1,9.
- **Un choc de 60 N au bout du doigt** ne laisse qu’un facteur 1,4 au doigt et 1,7 à la paume.
- **Au-delà de Ø 75**, l’objet n’entre plus.
- **Le capot J5 est structurel.** Il ferme l’anneau coupé du poignet. Vissé, facteur 3,4. Sans lui, 0,5 : ne jamais faire tourner le bras sans ce capot.
- L’essai de contrainte de S3 dans l’artifact n’est pas relancé. Son moment monte d’environ 3 %.

## À mesurer sur la vraie pièce

| Mesure | Pourquoi |
|---|---|
| Hauteur et mise au point de l’objectif | La focale, le flou et la place de la caméra sont estimés. |
| Frottement du TPU sur un verre sec, puis mouillé | 0,5 et 0,3 sont des hypothèses. Tout le résultat « verre » en dépend. |
| Poids des pièces | Le trancheur, pas la balance. |
| Flèche du doigt avec 1 kg au bout | Vérifie le calcul de solidité d’un coup. |

## Impression

| Pièce | Matière | Réglage | Pose | Masse |
|---|---|---|---|---:|
| Paume | PETG HF | 4 parois, 15 % | couchée côté fils, tiroir vers le haut, supports (10 g) | 49,8 g |
| Doigt mobile | PETG HF | 4 parois, 15 % | couché côté palier, supports (4 g) | 13,5 g |
| Tiroir de la caméra | PETG HF | 4 parois, 25 % | sur le côté | 5,1 g |
| Gant fixe | TPU 95A | 2 parois, 15 % | debout, bout en bas, bordure | 5,0 g |
| Gant mobile | TPU 95A | 2 parois, 15 % | debout, bout en bas, bordure | 6,0 g |

## Montage

1. Visser J6 dans le poignet, puis le poignet sur J5. Mettre le capot J5 tout de suite.
2. Glisser J7 dans la paume, deux M2 × 6.
3. Poser le doigt mobile, six M3 × 5. L’ouvrir à 45°.
4. Visser la paume sur J6 par l’avant, quatre M3 × 5.
5. Pousser le tiroir de la caméra jusqu’au clic.
6. Enfiler les gants. Celui du doigt mobile s’enfile en biais, à 25° vers le bas.
