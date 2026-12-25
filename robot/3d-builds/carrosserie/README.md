# Carrosserie du socle

Proposition du 25 décembre 2026, masquée le jour même dans l’artifact 3D Builds : pas nécessaire pour l’instant. Les pièces y restent, en `//off` dans `main.asm` et `vis_carrosserie.part`. Les quatre supports restent visibles, ils portent les sondes latérales. Sans la coque, les deux plateaux électriques ne tiennent que par leurs crochets.

La hauteur des épaules reste à valider. Les plans et la liste des pièces ne sont pas encore à jour. Rien n’est imprimé.

![Salon](salon.jpg)
![Une moitié ôtée](ouvert.jpg)

## Principe

- Deux moitiés, gauche et droite. Chacune se tire de côté, S plié ou déplié, sans démonter S1 ni débrancher un fil.
- Deux clips par moitié, une seule vis M4 à l’arrière. Une fente de 90 × 18 mm de chaque côté sert de prise.
- Capteurs, arrêt d’urgence et prise de charge restent sur le châssis.
- Moitié gauche ôtée : batterie. Moitié droite ôtée : carte mère, calculateur, poignée du pied. Les roues, de leur côté.

## Forme

Emprise 650 × 270 mm, selle à Z 137 et garde de 24 mm inchangées. Les deux épaules descendent de 169 à 147 mm.
À 169 mm, l’épaule avant cache environ 37° au LiDAR, droit devant. À 147 mm, il reste 9 à 10° masqués, comme sans coque.

![Épaules avant et après](epaules.jpg)

Le LiDAR dépasse de 17,5 mm. Son faisceau passe à 6 mm de la peau avant : il faut le caler à ±0,25°.

## Structure

- Gardés : plaque alu, équerres, paliers, cassettes.
- Lest : deux tôles d’acier (5 et 12 mm, 10,68 kg) remplacent la dalle et les deux barres.
- Supprimés : deux barres, le flanc gauche, les deux vis des plateaux, qui tiennent alors par leurs crochets et par la coque.
- Vis du socle : 14, plus 4 pour les supports de clip et 1 de fermeture. 19 au lieu de 20.
- Prise de la batterie déplacée à gauche. Prise de charge avancée de 12,5 mm et enfin portée par une potence, encore à visser.

## Impression

Six pièces de coque, 1,36 kg en plein (3 parois), et quatre supports. Coupes à X −94 et +88. Les trois pièces d’un côté se collent, avec une languette de recouvrement.
Milieu : couché sur son flanc. Bouts : debout sur la coupe, 231 et 237 mm de haut, avec bordure et supports intérieurs.
Une première découpe demandait 23 h 34 au trancheur. À refaire sur ces pièces.

## Contrôles

| Contrôle | Résultat |
|---|---|
| Retrait de chaque moitié | libre ; seul le cran de 1,2 mm résiste, comme prévu |
| Batterie, carte mère, calculateur, poignée du pied, roues, l’autre moitié en place | libre |
| Jeu avec le S, J1 et J2 | 14,9 mm au moins |
| J3, S plié | 14,6 mm à 60°. Limiter J3 à 65° par logiciel |
| Plaque et palier, choc d’une roue, efforts montés de 5 % | facteurs 3,0 et 2,7 pour 2 visés |
| Équerres du pied, bras tendu et S penché | facteurs 3,0 et 4,3 (le second est une estimation) |
| Appui de 100 N, milieu | facteur 4,8, avec des joints supposés rigides |
| Appui de 100 N, arrière | facteur 2,7, 4,2 mm pour 4 visés : estimation |
| **Appui de 100 N, avant** | **facteur 1,9 pour 2 visés, 7 mm pour 4 : ne passe pas** |

Les essais ne comptent ni l’autre moitié ni le couvre-joint. Le bord de l’ouverture du pied reste le point faible.

## Estimations à mesurer

- Force des clips : 16 N pour poser, 28 N pour retirer. Imprimer un support et une languette, puis faire 200 poses.
- Chaleur : 40 °C dedans à 30 °C ambiants, la limite du LiDAR. Rouler 30 minutes avec un thermomètre.
- Hauteur du faisceau LiDAR sur un mur, à 0,5 et 3 m.
- Effet des 1,36 kg : environ 4 mm de marge en plus à l’arrêt au banc, calculé pour 1,25 kg.

## Reste à dessiner

- Un col autour des équerres du pied : l’ouverture de 115 × 132 mm laisse voir l’intérieur.
- Les vis de la potence de charge et l’appui avant du toit.
- Le jeu de 19 mm sous le S plié peut pincer un doigt. Ralentir J1 sur la fin de la course.
