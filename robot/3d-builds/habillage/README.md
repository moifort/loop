# Habillages de One

Des peaux pour voir le robot fini, 28 décembre 2026. Ce sont des images, pas des pièces : aucune fixation, aucun jeu, aucune masse n'est étudié. Rien n'est choisi, Givre plaît beaucoup à Thibaut.

## Premier tour

![Planche](planche.jpg)

## Deuxième tour

Le dessin de Maille (segments, boules aux articulations, liseré orange), dans quatre matières.

![Planche 2](planche-2.jpg)
![Nid d'abeille et USM de près](gros-plan.jpg)

## Troisième tour

Demandes de Thibaut : pas de boules en J1 et J2, juste une fente d'un peu moins de 1 cm dans une couleur qui tape ; un cylindre en J3 ; moins d'arrondi, un corps plus carré pour la tôle ; des trous fins sur toute la plaque ; un givre au plus près de la proposition 4, qui diffuse l'orange ; une maille sans orange, en couleurs douces.

![Givre et tôle fine](planche-3.jpg)
![La tôle de près](usm-2-gros-plan.jpg)
![Mailles](planche-4.jpg)

La tôle fine est dessinée en 3D sur le vrai robot : fente de 9 mm, trous de 3,2 mm tous les 5,6 mm. Givre et mailles sont des images, faites à partir de `source/forme.jpg`, le rendu de cette même forme en porcelaine.

## Refaire une image

`source/base.jpg` est le rendu du robot actuel, replié et déplié.

- `skin.py duo sortie.png base.jpg "consigne en plus"` : une peau à partir de ce rendu.
- `skin2.py plaque-hexa sortie.png porcelaine-rotules.jpg` : une autre matière sur une peau déjà dessinée.
- `skin3.py hexa sortie.png detail.png` : un gros plan à partir d'un détail agrandi.
- `skin5.py maille-sauge sortie.png forme.jpg` : une maille ; `skin5.py givre-forme sortie.png forme.jpg ../givre.jpg` : la matière de la proposition 4 sur la nouvelle forme.
- `coque.py 8 1 nid.npz` dessine la forme en 3D (rayon des arêtes, tôle ou non), `rendu.py nid duo sortie.png` la rend dans Blender. `dump.mjs` leur sort le robot de `one/robot.bin`, avec une copie de `one/vendor/three.js` nommée `three.mjs` à côté.
