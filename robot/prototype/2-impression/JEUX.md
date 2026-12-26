# Quand deux pièces ne s’emboîtent pas

Le plastique déborde un peu de chaque côté. Le dossier choisi avec la clé rogne chaque surface d’autant : on retrouve le jeu dessiné. Les gants ne sont pas rognés, ils doivent serrer.

Jeu **par côté, en millimètres**, lu dans la 3D.

| Ce qui s’emboîte | Jeu | Ça doit | Si ça coince |
|---|---|---|---|
| Bras dans bras | 0,15 | entrer à la main jusqu’à l’épaulement | gratter les arêtes à la lame |
| Avant-bras dans avant-bras | 0,20 | pareil | pareil |
| Sections du S entre elles | 0,13 à 0,18 | entrer à la main, avant la colle | gratter le bourrelet de la première couche |
| Mâts J1 et J2 dans le S | 0,18 à 0,22 | glisser | poncer le plastique, jamais le bloc |
| Couvercles J1 et J2, dents | 0,14 | se poser à la main | gratter les dents |
| Couvercles du bras et de l’avant-bras | 0,12 à 0,20 | se clipser | gratter le bord, pas le clip |
| Couvercle S3 | 0,10 | se poser à la main, puis deux M2 | gratter le bord |
| Capot J5 | 0,10 | se poser à la main, puis deux M3 | pareil |
| Mécanisme J3 dans S3-2 | 0,07 | entrer à la main | poncer le logement |
| Vis M4 de J3 | 0,06 | passer sans visser | percer à 4,2 |
| Axes du pied | 0,05 | glisser | passer un foret de 12 à la main |
| Écrou M4 | 0,04 | s’enfoncer au pouce | le tirer avec une vis |
| Petit roulement de J3 et son pivot | 0,02 | entrer à la main, bien droit | poncer au papier 400, un tour à la fois |
| Roulements 608 dans le bloc de roue | 0,05 | s’enfoncer à l’étau, entre deux planches | poncer le logement |
| Moteurs J3 et J4 dans le bras | 0,25 et 0,19 | glisser | gratter le fond du logement |
| Moteurs des roues dans les cassettes | 0,16 | glisser | pareil |
| Tiroirs des caméras | 0,20 et 0,28 | coulisser | gratter les glissières |
| Gants | 0,12 | serrer | mouiller d’alcool pour les enfiler |

**Ne force jamais au maillet.** Un S fendu ne se voit pas tout de suite. Le dossier ne se change qu’une fois, juste après `01-main` : [PLATEAUX.md](PLATEAUX.md), partie 2. Ensuite, une pièce qui coince se gratte.

## Si la clé dit 0

Prends quand même le dossier `0.05`. Les quatre ajustements les plus serrés passent alors à la main : mécanisme J3 0,12, vis M4 de J3 0,11, axes du pied 0,10, écrou M4 0,09. Les pièces imprimées ont entre elles 0,10 de plus par côté : elles flottent un peu avant le serrage ou la colle, c’est normal.

## Pourquoi mesurer la grande plaque

Le plastique rétrécit en refroidissant, de 0,2 à 0,4 % (estimé). Entre deux pièces imprimées, cela ne change rien : les deux rétrécissent. Sur le métal, trois endroits seulement se serrent (calculé) :

| Endroit | Jeu qui reste à 0,2 % | à 0,4 % | à 0,4 %, dossier au-dessus |
|---|---|---|---|
| Axes du pied dans S1-4 | −0,04 | −0,09 | −0,04 |
| Moteurs J3 et J4 dans le bras | −0,03 | −0,10 | −0,05 |
| Petit roulement de J3 | −0,01 | −0,03 | +0,02 |

Négatif : il faut forcer. À 0,05, la main suffit (estimé). Changer de dossier est donc le seul réglage à faire, il n’y a rien à toucher dans Bambu Studio.

## D’où viennent ces chiffres

- **Mesuré dans la 3D** : les jeux. **Calculé** : l’effet du retrait et du dossier. **Vérifié dans le fichier d’impression** : chaque trou s’ouvre bien du double de la valeur du dossier.
- **Estimé** : ce qu’une main peut forcer, et le retrait du PETG, 0,2 à 0,4 %. Rien n’a encore été imprimé : le témoin tranche.
