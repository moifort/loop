# Monter et démonter Nano

Étude du 25 décembre 2026. Tout le robot est monté puis démonté dans le calcul, pièce par pièce, du socle au bras : outils, mains, gaines et prises compris.
Les pièces en aluminium et en 3D sont supposées prêtes, les câbles sont déjà dans leurs gaines.

**[Le schéma 3D : monter, démonter, réparer](schema.html)** · un seul fichier, il s’ouvre aussi sur le téléphone. Flèches du clavier pour avancer. [Copie privée en ligne](https://claude.ai/artifact/M6vgdSKkTFYbN7ZjR1ZMNw).

![Quatre étapes du schéma](schema.jpg)

**[Le film du montage](film.mp4)** · les 122 étapes avec les outils, un chapitre par sachet. Il accélère : ni le nombre de tours ni la force ne sont montrés.

**[Les plans à imprimer](plans.pdf)** · 52 pages A4 : un dessin par étape, les vis à taille réelle, puis le démontage et les 20 réparations. Imprimer à 100 % et vérifier le trait de 50 mm de la page 2.

![Trois pages des plans](plans.jpg)

## Résultat

- **14 sachets, 122 étapes, 139 vis et écrous.** Chaque sachet se prépare sur la table, s’essaie seul, puis se pose. Le bras vient en dernier.
- **Chaque pièce entre et ressort**, sur les volumes exacts. Un outil et une main atteignent chaque vis dessinée.
- **20 réparations rejouées sur le robot fini.** Aucune ne demande de tout défaire.
- Le démontage est la même liste, lue à l’envers.

| Sachet | À la fin | Vis et écrous | À |
|---|---|---|---|
| 1 · Le plateau | La plaque, le lest et les équerres du pied, sur deux cales | 6 M6 × 35 fraisées, 5 écrous M6, 4 M4 × 12 | 2 |
| 2 · La cassette avant | Un bloc câblé : deux moteurs, trois sondes, centrale, arrêt d’urgence | – | 1 |
| 3 · La cassette arrière | Un bloc câblé : deux moteurs, trois sondes, LiDAR | – | 1 |
| 4 · Les quatre roues | Quatre blocs prêts à glisser : palier, axe, roue | 16 M4 × 14 | 1 |
| 5 · Le socle roulant | Cassettes, roues et sondes de côté sur le plateau | 8 M4 × 40 | 1 |
| 6 · Le mur froid | La carte mère et le Pi vissés sur leur radiateur | 3 M3 × 8, 4 M2,5 × 25 | 1 |
| 7 · Le socle câblé | Mur posé, prises branchées, socle au sol, batterie dedans | 1 M4 × 12, 1 écrou M6 | 2 |
| 8 · Les cartouches J1 et J2 | Deux moteurs avec leur verrou, leur moyeu et leur butée | 8 M3 × 6, 4 M3 × 8 fraisées, 8 M4 × 16 | 1 |
| 9 · S1 debout | La première section, sur ses deux axes | 6 M4 × 10 bombées, 2 M4 × 40, 1 M4 × 25 | 2 |
| 10 · S2 sur S1 | Le S à mi-hauteur | 2 M4 × 10 bombées, 2 M4 × 40, 2 M4 × 25 | 2 |
| 11 · La main et le poignet | La pince et son moteur, le poignet et le sien | 4 M2 × 6, 6 M3 × 5 | 1 |
| 12 · L’avant-bras | Avant-bras complet, main montée, fils enroulés à J5 et J6 | 2 M2 × 8 fraisées, 1 M4 × 30, 10 M3 × 5 | 1 |
| 13 · S3 et le bras, à plat | Tout le haut assemblé sur la table | 4 M3 × 6 fraisées, 1 M4 × 40, 2 M3 × 6, 2 M2 × 8, 7 M2 × 6, 2 M3 × 8, 2 M4 × 10 bombées, 6 M4 × 16, 3 M3 × 18, 2 M2,5 × 8, 1 M4 × 8 | 2 |
| 14 · Le haut sur le S | Nano entier | 1 M4 × 25 | 2 |

## Ce qu’il a fallu corriger

| Problème trouvé | Correction |
|---|---|
| Les moyeux de J1 et J2 n’étaient fixés à rien | Quatre M4 × 16 et deux goupilles Ø 4 × 16 dans le réducteur. La butée se visse dans la couronne |
| Les platines de J1 et J2 ne passaient pas par-dessus le moteur | Ouverture rectangulaire, deux M3 déplacées |
| Les prises des moteurs J3 à J6 étaient murées | Quatre passages ouverts dans les coques du bras, coins arrondis à 2 mm |
| Le réducteur de J3 n’était serré que sur du plastique tendre | Bossage de 1,4 mm, six rondelles Ø 8, M4 × 16. L’axe séparé disparaît |
| Le moteur J5 n’était tenu par rien | Deux M2 × 8, vissées depuis le fond du tambour |
| Deux têtes de vis étaient cachées derrière une lèvre | Lamages ouverts dans le bras et dans S3 |
| Le hub USB ne pouvait ni entrer ni sortir | Support entaillé, arêtes de la fenêtre cassées de 3 mm. S3 fermé, il sort en basculant |
| Le mur froid demandait deux vis, dont une sous la carte | Une seule M4, une main suffit |
| Les prises de la carte mère se touchaient, ou entraient dans la mauvaise | Prises écartées, formes différentes, numéros 1 à 8 devant, 11 à 18 derrière |
| Les roues étaient câblées en chaîne | Un câble par roue |
| Les poignées J1 et J2, la batterie, la caméra de tête et les sondes ne se saisissaient pas | Languettes, ruban orange, deux joues sur le tiroir, une encoche sous chaque sonde |

La taille ne change pas : socle 65 × 27 cm, S 770 mm replié et 1 288 mm déployé, bras 72 cm. Masses : + 25 g dans le socle et S1, + 15 g dans S2, − 4 g dans S3, − 3 g dans le bras.

## Changer une pièce

| Pièce | À ôter, dans l’ordre | Vis |
|---|---|---|
| Batterie | Débrancher les deux prises de la batterie → Ouvrir les sangles, tirer la batterie par le ruban orange | aucune |
| Roue | Desserrer la plaquette, tirer la roue avant gauche → Dévisser la roue de son moyeu | 2 M4 × 40, 4 M4 × 14 |
| Moteur de roue | Desserrer la plaquette, tirer la roue avant gauche → Débrancher le moteur gauche, par le dessus → Tirer le moteur par la gauche, avec son câble | 2 M4 × 40 |
| Pi 5 et SSD | Dévisser le Pi et son SSD, les tirer droit | 4 M2,5 × 25 |
| Carte mère | Dévisser le Pi et son SSD, les tirer droit → Dévisser la carte mère | 4 M2,5 × 25, 2 M3 × 8 |
| Carte de bord | Débrancher les huit prises et la grosse, déclipser la carte avant | aucune |
| LiDAR | Débrancher et déclipser le LiDAR | aucune |
| Arrêt d’urgence | Déclipser l’arrêt d’urgence | aucune |
| Poignée J1 | Tirer la poignée J1 | aucune |
| Caméra de tête | Desserrer la vis, tirer le tiroir de la caméra, débrancher | 1 M4 × 8 |
| Hub USB | Desserrer la vis, tirer le tiroir de la caméra, débrancher → Dévisser le hub, le sortir par la fenêtre de la caméra | 1 M4 × 8, 2 M3 × 8 |
| Caméra de main | Tirer le tiroir de la caméra | aucune |
| Gants | Retirer les deux gants | aucune |
| Moteur J1 | Tirer la poignée J1 → Desserrer la vis à coin, tirer S2 du mât de J1 → Tirer la languette, débrancher le moteur J1 → Ôter le couvercle J1 → Sortir la cartouche J1 | 2 M4 × 25, 2 M4 × 40 |
| Moteur J2 | Tirer la poignée J2 → Desserrer la vis à coin, lever S3 et le bras → Débrancher le moteur J2 → Ôter le couvercle J2 → Sortir la cartouche J2 par le dos | 2 M4 × 25, 2 M4 × 40 |
| Moteur J3 | Tirer la poignée J2 → Desserrer la vis à coin, lever S3 et le bras → Dévisser le pivot J3 → Ôter le capot J3, dérouler les fils → Ouvrir la goulotte de S3 → Dérouler les cinq fils de J3 → Dévisser le bras de la fourche de S3 → Débrancher et sortir le moteur J3 par la gauche | 1 M4 × 25, 3 M3 × 18, 5 M2 × 6, 6 M4 × 16 |
| Moteur J4 | Ouvrir le tambour J4 → Ouvrir les quatre couvercles, lever les fils → Dérouler les cinq fils de J4, débrancher J4 et J3 → Sortir l’avant-bras de J4 → Sortir le moteur J4 par la gauche | 2 M3 × 6, 2 M2 × 8 |
| Moteur J5 | Ouvrir le tambour J5 → Dérouler les cinq fils de J5, débrancher J5 et J6 → Dévisser le poignet des palonniers de J5 → Dévisser et sortir le moteur J5 | 6 M3 × 5, 2 M2 × 8 fraisées |
| Moteur J6 | Tirer le tiroir de la caméra → Débrancher J7, sortir la prise USB-C de la paume → Dévisser la main, doigt ouvert → Dérouler les fils de J6 → Ouvrir le tambour J5 → Dévisser le poignet des palonniers de J5 → Dévisser et sortir le moteur J6 | 10 M3 × 5, 2 M2 × 6 |
| Moteur J7 | Dévisser le doigt mobile → Dévisser et sortir le moteur J7 | 6 M3 × 5, 2 M2 × 6 |

Chez un client, le plus simple est de changer **S3 et le bras d’un bloc** : une vis, une poignée, 2,3 kg, à deux.

## Les places justes

Ces gestes passent dans le calcul, mais avec moins d’un doigt de marge. À essayer en premier avec une vraie main.

- **Prise du moteur gauche sur chaque carte de bord** (2.9 et 3.9) · la carte se câble en main, avant de la poser.
- **LiDAR** (3.7) · la prise passe avec une petite main.
- **Grosse prise de la carte avant** (5.2) · petite main.
- **Carte mère** (7.2, 7.3, 7.5) · prises arrière, arrêt d’urgence et USB du S.
- **Troisième morceau de S1** (9.3) · petite main.
- **Cartouche J2** (10.4 et changement du moteur J2) · la tenir par son mât.
- **Quatre couvercles du bras** (changement du moteur J4) · petite main.

Cinq pièces affleurent et n’offrent aucune prise aux doigts. Le schéma donne l’astuce : une clé coudée dans un trou de vis pour les capots J4 et J5, deux vis remises dans le palonnier pour les moteurs J5 et J7, une M3 dans l’arbre pour un moteur de roue. Le hub glisse seul dans la main.
**Deux prises n’ont pas été trouvées par le calcul** : le doigt mobile, tenu par son gant, et le tiroir de la caméra de tête, tenu par ses joues sur le robot fini. Pour le tiroir, l’essai plus fin décrit en bas de page passe avec les trois tailles de main. À essayer en vrai.

## Ce qui reste estimé, et la mesure qui tranche

| Question | Mesure |
|---|---|
| J1 tient-il son couple sans glisser au moyeu ? | J1 monté, un levier : 20 N·m, puis 53 N·m |
| Le roulement 49 × 62 × 8 du réducteur porte-t-il seul le basculement ? **Aucun équivalent trouvé au catalogue** | Comparateur à 1 m de J1, 15 N·m. Un 61810 fait 50 × 65 × 7 et toucherait la butée |
| Les coques du bras tiennent-elles la fatigue ? La limite supposée du PETG, 4,6 MPa, était déjà dépassée avant les ouvertures | Éprouvettes imprimées debout, 10 000 cycles à 6 MPa |
| Les écrous M6 du pied serrent-ils assez ? | Couple de serrage, filet sec puis graissé |
| Les prises s’enfoncent-elles sans faire plier la carte ? | Dynamomètre sur chaque prise |
| Le PETG flue-t-il sous les six vis de J3 ? | Resserrer après une semaine, noter l’angle |

La simulation ne dit rien de la force, de la souplesse des fils ni du temps de montage.

## Pas encore dessiné

Fixations des sondes de côté, de la prise de charge et des capteurs Hall. Griffes de la prise du moteur J2. Goupilles de montage de J1 et J2. Câble USB de la caméra de tête.
Les fils des sondes d’angle passent à 4,5 mm des roues : à attacher.

## Refaire le calcul

Il faut une copie du projet dans `robot/archives/montage-20261225`, hors git.

| Fichier de `source/` | Rôle |
|---|---|
| `sequence.py` | Les 122 étapes. C’est lui qu’on modifie |
| `corrige.py`, `neuf.sh` | Les corrections de la 3D, depuis le projet publié |
| `atelier.py`, `pieces.py`, `prise.py`, `mains.py` | Sorties, tournevis, mains, gaines |
| `verifie.py` | Rejoue des étapes, avec `--mains` pour les mains |
| `reparations.py`, `plan2d.py` | Les réparations, et le chemin du hub qui bascule |
| `arrivees.py` | Vérifie que chaque pièce arrive par un passage libre dans le schéma et le film |
| `controle.py` | Contrôle `montage` du catalogue. `resultats.json` garde le dernier essai complet |
| `scene_schema.py`, `page.py`, `defaire.py`, `schema.html` | Le schéma 3D |
| `plans.py`, `plans.html` | Les plans à imprimer, tirés du schéma : `python3 plans.py` |
| `pdf_images.py` | Les pages du PDF en images, pour les relire |
| `film_outils.py`, `film_montage.py`, `film_montage.html` | Le film : l’outil de chaque vis, puis les images. `FIN=8 ./run.sh scene_schema.py out/film/scene.npz` donne la 3D fine |

## L’essai qui a précédé : la caméra de la tête

Essai du 25 décembre 2026, sur la version en ligne de l’artifact 3D Builds « Nano S » ce jour-là. **Rien n’est changé dans l’artifact, rien n’est imprimé.**
Question : peut-on simuler les mains et les gestes pour simplifier le montage de Nano ? Oui, pour la place, les prises et les angles. Pas pour la force.

![Quatre gestes](apercu.jpg)

Film : [gestes.mp4](gestes.mp4). Tiroir proposé : [tiroir-joues.stl](tiroir-joues.stl).

### Résultats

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

### Comment ça marche

- **Main** · 29 articulations. Tailles tirées des fichiers publics [ANSUR II](https://www.openlab.psu.edu/ansur2/) (4 082 hommes, 1 986 femmes), longueurs des os de [Buryanov et Kotiuk, 2010](https://www.scielo.cl/pdf/ijmorphol/v28n3/art15.pdf). Rayons des doigts et butées des articulations : estimés.
- **Prise du tournevis** · Reprise des photos du [guide iFixit](https://www.ifixit.com/Guide/Screwdriver+Best+Practices/25630) : bout du manche dans la paume, pouce et index près de la lame.
- **Calcul** · Les pulpes vont sur les points de prise, tout le reste évite le robot, l’outil et l’autre main. Coude entre 70 et 113 cm du sol, devant Nano.
- **Contre-essai** · `exact.py` recoupe la main avec les vrais volumes de toutes les pièces. Tournevis, joues et languette : la main droite ne touche rien d’autre que sa prise.

### Ce que ça ne dit pas

- La force : serrage de la vis, dureté de la prise, tiroir qui coince.
- La souplesse des fils. Le câble de la caméra n’est pas dans la 3D : celui du film est dessiné.
- « Pas trouvé » n’est pas une preuve d’impossibilité : 160 départs par main.
- Une main qui passe ici à moins de 1 mm est à vérifier en vrai.

### Relancer

`source/run.sh scene.py`, `loin.py`, puis `variante.py`, `tout.sh`, `exact.py`. Il faut la copie du projet dans `robot/archives/montage-20261225`, hors git.
L’essai n’est pas encore dans le catalogue du banc.
