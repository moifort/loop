# Nano · Socle mobile à quatre roues Mecanum

Nano reprend le [montage à quatre roues de XLeRobot](https://github.com/Vector-Wangel/XLeRobot/blob/main/docs/en/source/hardware/getting_started/assemble_mecanum.md). On conserve la coque en lin de **65 × 20 cm**, l’épaule centrée et les deux segments de bras de 380 et 340 mm. Les dimensions ci-dessous décrivent une étude d’implantation. La tenue en charge reste à mesurer.

## Explorer le prototype

Ouvrir [la simulation 3D de Nano](nano-s.html) dans un navigateur compatible WebGL 2. Le fichier fonctionne hors ligne, sans serveur.

- **Socle ouvert** montre les quatre moteurs, le plateau découpé, les cartes et le volume réservé à la batterie.
- **Socle fermé** montre la coque. Les roues dépassent de 24 mm sous le socle.
- **Dessus** indique les distances entre les axes. Le contour pointillé représente la coque.
- **Nano entier** permet de déplier et de replier le robot. Choisir **SO-101 adapté** pour retrouver la version à roues Mecanum. Le **Plan initial** conserve l’ancienne étude à deux moteurs.

Sous les commandes du socle, ouvrir **Pourquoi les roues ont-elles des galets ?** pour comparer les poussées. Le schéma place l’avant en haut. Dans la vue 3D, l’axe d’avance longe le grand côté du socle.

## Quatre scénarios à la maison

Ouvrir les [scénarios 3D](nano-s.html#scenarios) ou sélectionner **Scénarios** dans la simulation. Chaque séquence dure 14 secondes. Utiliser **Détail** pour voir le contact, déplacer le curseur pour inspecter une pose et faire glisser la scène pour tourner autour du robot.

| Scène | Mouvement simulé | Hypothèses |
|---|---|---|
| Sous le canapé | Le socle avance de 32 cm, se décale de 11 cm et recule. La tête passe jusqu’à 28 cm sous l’assise. | Vide de 12 cm. Tête de 435 × 130 × 25 mm sur manche. La vue de détail masque la moitié proche du canapé. |
| Table | Le patin descend et balaie trois bandes de 25,5 cm de course, espacées de 12 cm. | Plateau à 75 cm. Patin de 110 × 140 mm. |
| Vitre | Le bras monte, descend puis remonte. Le socle se décale de 13 cm entre les passes. | Patin de 155 × 100 mm. Bande verticale accessible de 99 à 150 cm du sol dans cette pose. |
| Lave-vaisselle | Nano transporte un petit verre retourné, le descend dans le panier supérieur et retire la pince. | Verre de 44 mm de diamètre déjà saisi. Porte ouverte, panier sorti à 85 cm du sol. |

Le S reste vertical. La simulation calcule les angles de l’épaule et du coude à partir de la position du poignet, avec les longueurs de 380 et 340 mm. Les accessoires de nettoyage remplacent la pince et restent à concevoir. Les 36 points de chaque scène de nettoyage disparaissent au passage du patin. Ce compteur mesure les traces traversées, sans mesurer la propreté ni la surface totale couverte.

Un contrôle sur 141 poses par scène a vérifié les distances entre le robot et le mobilier modélisé, ainsi qu’entre les principaux maillages du bras, hors liaisons. Il ne garantit pas les positions intermédiaires. Le contact du patin et la tenue du verre sont imposés. Les limites articulaires, la pression, l’adhérence, la résistance du manche et le risque de basculement restent à vérifier.

## À quoi servent les petits cylindres ?

Une roue classique roule facilement vers l’avant et résiste au déplacement de côté. Une roue Mecanum porte une série de petits cylindres appelés **galets**. Leur axe est incliné à 45° par rapport à celui de la roue.

Le moteur fait tourner la grande roue. Chaque galet tourne librement sur son propre axe, sans moteur supplémentaire. Au contact du sol, il peut rouler dans une direction et transmettre un effort dans l’autre, le long de son axe. La poussée sur le robot est donc oblique. Les galets se relaient au sol à mesure que la roue tourne.

Les roues existent en deux versions symétriques. Vus du dessus, les axes des galets supérieurs forment un **X**. Ce sont les galets du dessous qui touchent le sol. Le [cours de robotique de Northwestern](https://modernrobotics.northwestern.edu/nu-gm-book-resource/13-2-omnidirectional-wheeled-mobile-robots-part-1-of-2/) explique le rôle des galets dans le mouvement.

## Comment Nano se déplace

Pour avancer, les quatre roues roulent vers l’avant. Les poussées latérales se compensent. Pour se décaler vers la droite, deux roues en diagonale avancent et les deux autres reculent. Cette fois, les efforts vers l’avant et l’arrière se compensent et les quatre poussées s’additionnent vers la droite.

Ainsi, si un verre est 15 cm plus à droite sur une table, Nano peut en principe se décaler de 15 cm tout en gardant le bras orienté vers la table. La précision réelle dépend du sol et du patinage.

**↑** signifie que la roue roule vers l’avant du châssis, **↓** vers l’arrière et **—** que la grande roue est à l’arrêt. Ses galets restent libres. Les roues actives ont ici la même vitesse en valeur absolue. Ces flèches indiquent le sens de roulement physique, avant correction du sens de montage des moteurs.

| Mouvement | Avant gauche | Avant droite | Arrière gauche | Arrière droite |
|---|:---:|:---:|:---:|:---:|
| Avancer | ↑ | ↑ | ↑ | ↑ |
| Reculer | ↓ | ↓ | ↓ | ↓ |
| Se décaler à droite | ↑ | ↓ | ↓ | ↑ |
| Se décaler à gauche | ↓ | ↑ | ↑ | ↓ |
| Pivoter à droite | ↑ | ↓ | ↑ | ↓ |
| Pivoter à gauche | ↓ | ↑ | ↓ | ↑ |
| Avancer en diagonale à droite | ↑ | — | — | ↑ |
| Avancer en diagonale à gauche | — | ↑ | ↑ | — |

En modulant la vitesse des quatre moteurs indépendamment, on peut combiner avance, déplacement latéral et rotation. Les roues gardent la même orientation sur le châssis.

## Implantation retenue pour la maquette

| Élément | Dimensions ou hypothèses |
|---|---|
| Coque | 650 × 200 mm. Hauteur au centre de 113 mm hors roues. |
| Roues envisagées | 4 [goBILDA Ø 96 × 38 mm](https://www.gobilda.com/96mm-mecanum-wheel-set-70a-durometer-bearing-supported-rollers/), deux de chaque orientation. |
| Entraxes | 500 mm dans la longueur et 134 mm dans la profondeur. |
| Moteurs envisagés | 4 [Feetech ST-3215-C018](https://www.feetechrc.com/Data/feetechrc/upload/file/20240507/6385067068652648096680943.pdf) de 12 V. Enveloppe de 45,23 × 36,5 × 24,73 mm, arbre vers la roue. |
| Jeux nominaux | 8 mm entre moteurs opposés. Avec des parois de 8 mm, il reste 6 mm entre roue et flanc à hauteur d’axe. Les découpes du plateau laissent 4 à 5 mm autour des roues. |
| Batterie | 97 mm utiles au centre après retrait de 8 mm de plancher et 8 mm de couvercle. La batterie de 172 mm du premier plan dépasse de 75 mm. Le bloc vert de 220 × 140 × 75 mm est une réservation, sans capacité ni autonomie garanties. |
| Électronique | 76 × 94 mm pour le calculateur et 70 × 45 mm par carte de commande. La distribution électrique et les câbles restent à placer. |

### Réutiliser la commande de XLeRobot

Le [contrôleur Mecanum de référence](https://github.com/Vector-Wangel/XLeRobot/blob/main/software/src/robots/xlerobot_mecanum/xlerobot.py) utilise le deuxième bus et les identifiants 7, 8, 9 et 10 dans l’ordre des colonnes du tableau. Pour adapter sa géométrie à Nano, les valeurs nominales en mètres sont `wheel_radius_m = 0.048`, `half_wheelbase_m = 0.250` et `half_track_m = 0.067`. Vérifier l’ordre des moteurs et les signes de `base_wheel_signs` sur le montage réel. La maquette HTML calcule les rotations à l’écran et ne pilote aucun moteur.

## Ce que les essais établissent

Le contrôle géométrique de la version `5c7ef96` a porté sur 301 positions du bras et du S, hors surfaces de liaison. Aucun contact n’a été détecté entre les pièces testées. Le plus petit jeu mesuré est de **7,3 mm entre le bras et la fourche**. Ce résultat porte sur les positions échantillonnées et ne valide pas les mécanismes internes du socle.

La simulation montre les roues à 0,10 m/s en translation et le socle à 20°/s en rotation. Le sol défile sous le châssis. Le modèle suppose un sol plan sans patinage et n’anime pas la rotation individuelle des galets.

### À vérifier sur le prototype physique

1. Adapter les moyeux et les paliers aux roues choisies. Contrôler les dégagements sur un tour complet avec les fixations, les connecteurs et les câbles en place.
2. Vérifier la charge sur chaque roue, le couple disponible et la stabilité au freinage, d’abord bras rangé puis avec un déport progressif. Les 134 mm entre les roues dans la profondeur limitent la marge de stabilité.
3. Comparer un trajet droit et un déplacement latéral de même longueur. Mesurer la dérive, les vibrations et l’énergie consommée. La [consommation dépend de la direction de déplacement](https://www.mdpi.com/2073-8994/11/11/1372). Le passage d’un galet au suivant peut [provoquer des vibrations](https://www.mdpi.com/2075-1702/10/10/886).
4. Tester d’abord un sol dur et lisse, puis les tapis et les petits seuils. Vérifier que les galets restent libres et que les cheveux ou la poussière ne bloquent pas leurs axes.
