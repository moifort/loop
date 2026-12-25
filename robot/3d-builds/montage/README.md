# Mains et outils simulés : essai sur la caméra de la tête

Essai du 25 décembre 2026, sur la version en ligne de l’artifact 3D Builds « Nano S » ce jour-là. **Rien n’est changé dans l’artifact, rien n’est imprimé.**
Question : peut-on simuler les mains et les gestes pour simplifier le montage de Nano ? Oui, pour la place, les prises et les angles. Pas pour la force.

![Quatre gestes](apercu.jpg)

Film : [gestes.mp4](gestes.mp4). Tiroir proposé : [tiroir-joues.stl](tiroir-joues.stl).

## Résultats

Trois mains droites : petite (femme, 5e centile, 165 mm), moyenne (homme, 50e, 193 mm), grande (homme, 95e, 210 mm).

| Geste | Petite | Moyenne | Grande |
|---|---|---|---|
| Tourner la vis M4 au tournevis | passe, 140° | passe, 140° | passe, 140° |
| Tirer le tiroir, version actuelle | **échec** | **échec** | **échec** |
| Le pousser par-derrière, par les fenêtres | pas trouvé | pas trouvé | pas trouvé |
| Débrancher l’USB-C, tiroir sorti de 45 mm | passe | **échec** | **échec** |
| *Variante* : vis moletée Ø 16 × 13, à la main | **échec** | **échec** | **échec** |
| *Variante* : deux joues de 9 mm sur le tiroir | passe | passe | passe |
| *Variante* : languette de 20 mm sur la prise | passe | passe | passe |

- **Tiroir actuel** · Il affleure la coque. Un doigt de 7 mm de rayon ou plus n’y trouve aucune surface à tirer, même avec un frottement de 0,8. La petite main, 6,8 mm, trouve 16 mm² : trop peu.
- **Joues** · 1,4 g, une seule pièce, rien de masqué dans les champs de la caméra (0,4 mm de marge avec les optiques infrarouges, c’est juste). Plus de 15 mm de tout le reste sur les courses de J1 à J4 essayées.
- **Prise USB-C** · Elle est collée à la caméra. La pulpe devrait s’écraser de 2,2 à 2,5 mm, pour 1,5 permis.
- **Vis** · Jusqu’à 29 coups de poignet si l’insert fait 8 mm de long. Une M4 × 8 à la place de la M4 × 12 descend à environ 18. Elle devrait rester captive dans le tiroir.
- **Regard** · Debout, on voit la vis à 83° de son axe. Assis sur un tabouret, 43°.

## Comment ça marche

- **Main** · 29 articulations. Tailles tirées des fichiers publics [ANSUR II](https://www.openlab.psu.edu/ansur2/) (4 082 hommes, 1 986 femmes), longueurs des os de [Buryanov et Kotiuk, 2010](https://www.scielo.cl/pdf/ijmorphol/v28n3/art15.pdf). Rayons des doigts et butées des articulations : estimés.
- **Prise du tournevis** · Reprise des photos du [guide iFixit](https://www.ifixit.com/Guide/Screwdriver+Best+Practices/25630) : bout du manche dans la paume, pouce et index près de la lame.
- **Calcul** · Les pulpes vont sur les points de prise, tout le reste évite le robot, l’outil et l’autre main. Coude entre 70 et 113 cm du sol, devant Nano.
- **Contre-essai** · `exact.py` recoupe la main avec les vrais volumes de toutes les pièces. Tournevis, joues et languette : la main droite ne touche rien d’autre que sa prise.

## Ce que ça ne dit pas

- La force : serrage de la vis, dureté de la prise, tiroir qui coince.
- La souplesse des fils. Le câble de la caméra n’est pas dans la 3D : celui du film est dessiné.
- « Pas trouvé » n’est pas une preuve d’impossibilité : 160 départs par main.
- Une main qui passe ici à moins de 1 mm est à vérifier en vrai.

## Relancer

`source/run.sh scene.py`, `loin.py`, puis `variante.py`, `tout.sh`, `exact.py`. Il faut la copie du projet dans `robot/archives/montage-20261225`, hors git.
L’essai n’est pas encore dans le catalogue du banc.
