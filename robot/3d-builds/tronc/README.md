# Un tronc et des bras au milieu de S1

Exemple simplifié du 28 décembre 2026, pour voir l'idée de Thibaut : un tronc au centre, des bras vers l'extérieur, un habillage qui ne porte rien.
**Rien n'est changé dans le robot, rien n'est imprimé.** Seules les deux pièces du milieu de S1 sont remplacées, soit 376 mm.

**[La vue 3D](exemple.html)** · un seul fichier, il s'ouvre aussi sur le téléphone.

![Le tronçon](troncon.jpg)

![Sur Nano](nano.jpg)

## Ce qui est dessiné

- **Tronc** · Tube fermé de 60 × 70 mm, paroi de 6 mm. Il s'élargit aux deux bouts pour rejoindre les pièces actuelles.
- **Bras** · Trois jeux de quatre, tous les 80 mm. Un clip ouvert tient la gaine.
- **Câbles** · La gaine actuelle, au même endroit, rapprochée du tronc de 2,6 mm.
- **Tissu** · Une chaussette avec un zip à l'intérieur de la courbe, sur quatre joncs souples de Ø 4.
- **Plaques** · Quatre demi-coques de 1,4 mm, à aimants.

## Ce que l'exemple apprend

- **Le tissu seul casse la courbe.** Tendu entre des bras tous les 80 mm, il fait des facettes. Il ressort aussi à l'intérieur : le bras replié passe à 4,2 mm au lieu de 6,2. Avec quatre joncs, la courbe revient et le jeu est de 6,6 mm.
- **C'est plus lourd.** À remplissage égal, 78 % du plein comme aujourd'hui :

| Version | Masse |
|---|---:|
| Aujourd'hui, deux pièces | 560 g |
| Tronc et bras | 706 g |
| Avec le tissu et les joncs | 765 g |
| Avec les coques | 934 g |

S1 est fixe : ce poids ne charge pas J1. Sur S2, il le chargerait.

## Contrôles

`source/controle.py`, sur les volumes : aucun contact entre le tronc, les bras, la gaine, l'habillage, les pièces voisines, les vis et le moteur J1. La gaine passe à 1,3 mm du tronc dans les deux bouts et à 1,4 mm des coques.

**Pas fait** : résistance, flèche, chaleur, trancheur, tournevis, doigts autour des prises. La jonction du milieu n'est qu'un trait : les manchons longs, environ 75 mm, ne sont pas dessinés. La tenue du tissu et sa masse, 300 g/m², sont supposées.

## Refaire

Il faut la copie du projet dans `robot/archives/prototype-20261225`, hors git. Depuis `source/` :
`./run.sh controle.py` · `./run.sh scene.py` (la page) · `node vues.cjs` puis `./run.sh planche.py` (les images), puis `./run.sh scene.py` pour les remettre dans la page.
