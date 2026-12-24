# Tiroir de la Gemini : ce que S3 doit prévoir

Dessiné sur K13. Validé dans son principe par Thibaut, pas encore imprimé. Résistance de S3 avec cette ouverture : non calculée.
À inclure dans le renfort de S3 pièces 1 et 2 et dans le calcul (marge visée 2).

## Repère local (mm)

- Origine, plan des optiques, dans le repère de S3 déployé : (-156,27 ; 0 ; 1140,27).
- X, visée vers l'extérieur : (0,7071 ; 0 ; -0,7071).
- Y, côté gorge des câbles : (0 ; -1 ; 0).
- Z, vers le bas : (-0,7071 ; 0 ; -0,7071).

## À laisser vide, jusqu'à la sortie vers l'avant (+X)

| Volume | X à partir de | Y | Z |
|---|---|---|---|
| Bague, stade 95,86 × 31,4 | -8 | ±47,93 | ±15,7 |
| Corps de la caméra, stade 92,46 × 26,3 | -20,8 | ±46,23 | ±13,15 |
| Deux arceaux | -38 | 16,25 à 28,75 et -28,75 à -16,25 | ±15,7 |
| Radiateur | -31 | ±35,9 | ±13,3 |
| Prise USB-C coudée et son col | -43 | 35 à 46 | ±6,6 |
| Oreille de la vis M4 | 1,5 | ±13,3 | 14 à 28,85 |

Derrière la caméra : boucle du câble V01, Ø 4, jusqu'à environ X -65, côté +Y.

## À ajouter sur S3 pièce 1

- Fourreau de 3 mm autour de la bague, de X -11,2 à la peau extérieure, arasé sur la peau.
- Épaulement de butée, face avant à X -8,0, interrompu au droit des arceaux et de la prise.
- Bossage de la vis à Y 0, Z 22,5 : Ø 13,2, face à X 1,5, trou Ø 5,6 de X -9 à la face pour un insert M4.
- Paroi de 1,2 mm entre prise et fils : X -36,5 à -18,5, Y 46,1 à 47,3, Z ±9.
- Fils de la gorge écartés de 2,7 mm vers +Y entre Z -10 et +9, retour progressif de Z -34 à +24.

## À retirer

- Pièce `cadre_camera`, remplacée par le tiroir.
- S3 pièce 2 : dégager 0,25 mm autour du fourreau, qui descend sur elle côté Z négatif.

La caméra du modèle K13 est fausse : l'USB-C est sur le côté (Y +35,25, X -25), pas derrière.

Fichiers : `tiroir-gemini.stl`, `apercu.png`, code dans `source/` (`s3.py`, `final.py`).
