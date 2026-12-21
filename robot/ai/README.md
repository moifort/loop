# Nano AI Lab

[01A · Atteindre une cible](../nano-ai.html) · [01B · Caméra RGB-D](../nano-ai-vision.html) · [02 · Se déplacer](../nano-ai-drive.html) · [02.1 · Roues et contacts](../nano-ai-rollers.html) · [Protocole des essais de roues](rollers.md) · [03 · Perception](../nano-ai-perception.html)

## 01A · Atteindre une cible

Ouvrir [Nano AI Lab](../nano-ai.html) avec le dossier extrait au complet. La page rejoue les gestes de MuJoCo hors ligne. Faire glisser la scène pour tourner la vue. Choisir **Écart maximal** pour inspecter le cas le moins précis de la série sélectionnée. Basculer entre **Avant** et **Après** conserve la cible et l’instant du geste. L’export CSV contient les deux mesures par cible.

## Reproduire sur CPU

Depuis la racine du dossier Nano avec uv, sans carte ni moteur connecté, exécuter les commandes suivantes. Le premier lancement télécharge les dépendances épinglées.

```sh
uv run --no-project --python 3.12 ai/reach.py
uv run --no-project --python 3.12 ai/check.py
```

La première commande remplace [les poids](policy.json) et [les traces](results.js). Recharger la page. La seconde vérifie les limites du simulateur, la géométrie des cibles, la détection du plateau et les 128 trajectoires après apprentissage avec une implémentation NumPy indépendante du réseau. Gymnasium conseille de normaliser les actions pour les algorithmes de renforcement. Cet exercice supervisé expose directement les quatre angles en radians.

Avec Node, Chrome et playwright-core disponibles, `node ai/test.cjs` teste le site. Pour régénérer le dossier téléchargeable, exécuter `python3 feetech/package.py` depuis le dépôt.

## Ce que le réseau apprend

La cible est tirée uniformément dans un volume au-dessus de la table. Le repère est centré au sol sous le socle initial. X va de −705 à −520 mm, Y de −200 à +200 mm, Z de 830 à 965 mm. Le plateau est à 750 mm. Le centre outil mesuré, appelé TCP, est à 145 mm du poignet sur l’axe de la pince. Il diffère du bout des doigts.

1. Un calcul de cinématique inverse fournit 4 096 exemples avec une inclinaison de pince de 44° et la même configuration de coude. Le réseau PyTorch apprend par imitation. Il reçoit uniquement XYZ en mètres et donne les angles J2 à J5. Deux couches cachées de 48 neurones utilisent tanh. Adam optimise l’erreur quadratique sur les sorties standardisées pendant 120 époques par lots de 128.
2. Toutes les cinq époques, on relève la racine de l’erreur quadratique moyenne sur les quatre angles de 512 autres cibles. Le graphe représente cette erreur en degrés.
3. Le test utilise 128 nouvelles cibles identiques pour les deux versions du réseau, à son initialisation et après apprentissage. Aucune correction par le calcul inverse ne vient ajuster ses prédictions. Les graines sont 101 pour les exemples, 102 pour la validation, 103 pour le test et 104 pour PyTorch.
4. Un épisode Gymnasium correspond à une seule décision du réseau. Le bras part du même point (−470, 0, 1 040 mm). La consigne suit un polynôme de degré cinq pendant 2 s puis reste fixe pendant 0,5 s. J1 et J6 visent 0°, J7 vise 8° et le socle conserve sa consigne de départ. Le [contrôleur Feetech](../mujoco/forward.py) utilise les positions et vitesses simulées pour commander les couples des onze moteurs toutes les 2 ms. Le réseau ne corrige pas lui-même le geste en cours.
5. Pour réussir, le TCP doit rester à 5 mm ou moins de la cible pendant les 200 dernières millisecondes. Sur tout le trajet, le test exclut la saturation de couple, le dépassement de vitesse ou de butée, le contact avec le plateau et une marge statique nulle ou négative. Les traces 3D sont échantillonnées toutes les 50 ms et interpolées à l’écran. Le verdict utilise chaque pas de 2 ms.

Le JSON contient les bornes en mètres, les moyennes et écarts types de sortie en radians et trois couches de poids et biais. [La fonction inference](check.py) donne un exemple de lecture. Dans les traces, chaque ligne contient X et Y du socle en mm, les sept angles en degrés, puis XYZ du TCP en mm.

## Portée de la mesure

Le modèle de portée actuel de 18,51 kg à vide conserve le socle XLeRobot de 65 × 27 cm, le bras SO-101 adapté, les transmissions et les limites logicielles de référence. La marge mesure la distance de la projection du centre de masse au bord du rectangle d’appui de 500 × 204 mm. Les roues ne glissent pas, le cap reste fixe et le modèle ne peut pas se renverser physiquement.

Seules les quatre capsules du bras et de la pince interagissent avec le plateau. Les pieds, le bol, l’autocollision, les câbles, les jeux, les incertitudes de vision et la charge ne sont pas testés. Les coordonnées sont connues et la distribution du test est la même qu’à l’entraînement. Les résultats caractérisent cet exercice virtuel, sans garantie de précision sur le prototype. La prochaine expérience fera varier le départ et les erreurs de mesure.

## 01B · Localiser avec une caméra RGB-D

[Ouvrir la caméra](../nano-ai-vision.html). Sur la cible 1, choisir **Bras devant**, puis **Bras relevé**. Les deux photos correspondent à l’instant précédant le geste. Cliquer sur une image pour l’agrandir. Le disque rouge mesure 52 mm de diamètre. La croix dans la scène 3D marque la cible de contrôle, à 55 mm au-dessus du disque.

### De l’image à la consigne

- La caméra virtuelle se trouve près du haut du S à (−60, 110, 1 290) mm par rapport au centre du socle au sol. Elle vise (−610, 0, 850) mm. Projection sténopé, 320 × 240 pixels, champ horizontal de 68°. La fixation reste à concevoir.
- MuJoCo lance un rayon par pixel pour déterminer la première surface visible. Les matériaux sont simplifiés. Le modèle produit une couleur et la profondeur sur l’axe optique. Il fait varier la luminosité et ajoute une erreur de translation de 1 mm par axe, un biais de profondeur de 1,5 mm par image et un bruit de 2 mm par pixel (écarts types). La profondeur est arrondie au millimètre. Environ 2,5 % des retours manquent. La plage utile va de 20 cm à 1,80 m. Les images du site utilisent une échelle de gris pour la lecture.
- Le détecteur classique ne reçoit que les pixels couleur et les profondeurs en millimètres. Il isole le rouge et reconstruit les points par projection inverse. Il exige au moins 50 pixels valides et 70 % de retours sur le masque. Il contrôle la dispersion des points et la planéité. Il estime le centre horizontal en compensant la perspective, puis ajoute 55 mm à la hauteur médiane.
- Si la détection échoue ou si la cible estimée sort du volume du 01A, le bras ne reçoit aucune commande. Sinon les poids du 01A calculent les quatre consignes. Aucune nouvelle couche de vision n’est entraînée. La position exacte sert à construire la scène, à dessiner la croix et à noter le geste. Elle n’entre ni dans le détecteur ni dans la prédiction des angles.
- Les deux postures utilisent les mêmes 128 cibles du 01A et la même graine de bruit pour chaque paire. Le bras relevé commence à J3 = 0°, J4 = −65°, J5 = 80°. J1 et J2 restent à zéro. La posture a été choisie après observation des occlusions. Cette comparaison ne mesure pas la généralisation sur un autre environnement.
- Les contacts avec la table, le cylindre et le bol sont surveillés sur les formes simplifiées. L’erreur de vision mesure la distance entre cible estimée et cible exacte. L’erreur au maintien est le maximum de la distance entre le centre outil simulé et la cible exacte pendant les 200 dernières millisecondes. Les refus restent dans le dénominateur des réussites.

Le simulateur ne vérifie pas le passage entre les poses, la fixation physique de la caméra, la saisie, le suivi visuel en mouvement ou le LiDAR. La couleur et la taille du repère sont connues. Une tasse ou une chaussure quelconque demanderait un autre détecteur.

### Implantation de V01

Le mode de comparaison réutilise le réseau figé, le détecteur de disque rouge et les seuils de 01B. Il projette des images RGB-D recalées de 320 × 240 pixels sur le champ couleur de 86° × 55°. La caméra virtuelle est à 221 mm du centre de courbure de S3, avec J1 et J2 au neutre. Pour simuler l’ouverture, le rendu ignore les capsules de S3. Le [contrôle statique](../sensor_clearance.py) vérifie séparément le dégagement de la structure. Le test suppose une profondeur disponible sur chaque pixel utile, avec les pertes et le bruit de 01B.

Les [11 positions](camera-placement.csv) utilisent les mêmes 128 cibles. À 135°, bras relevé, le réseau en atteint 92. Le [contrôle indépendant](camera-holdout.csv) compare 135° à l’ancienne position de 150° sur 128 autres cibles (graine 7462). À 135°, 98 sont localisées et 95 atteintes, contre 12 et 12 à 150°. Bras devant, les scores de mouvement tombent à 51 et 8. Le contrôle porte uniquement sur V01 et cette tâche sur table. V02 est évaluée par lancer de rayons, sans apprentissage à deux caméras.

```sh
uv run --script ai/vision.py --placement > ai/camera-placement.csv
uv run --script ai/vision.py --holdout > ai/camera-holdout.csv
```

Ces deux modes laissent les images de démonstration et la caméra de référence de 01B inchangées.

### Reproduire le 01B

Depuis la racine du dossier Nano avec uv, puis Node, Chrome et playwright-core pour le dernier contrôle.

```sh
uv run --no-project --python 3.12 ai/vision.py
uv run --no-project --python 3.12 ai/check_vision.py
node ai/test_vision.cjs
```

[Le générateur](vision.py) reconstruit les deux séries de photos et les trajectoires dans [les données du site](vision-data.js). [Le test](check_vision.py) rejoue les 256 cas. Il vérifie également le refus sans profondeur ou sans couleur et la sensibilité de la mesure à une modification de la profondeur seule.

## 02 · Se déplacer dans une pièce

Ouvrir [Se déplacer](../nano-ai-drive.html). Choisir **Départ** ou **Cible**, puis cliquer dans le plan ou utiliser les touches fléchées par pas de 5 cm. Régler le cap du point sélectionné. Zéro pointe vers la droite, +90° vers le haut. Les coordonnées sont en mètres depuis le centre de la pièce. Pour que le rectangle du socle puisse pivoter, les deux points sont limités à ±2,14 m sur chaque axe. La trajectoire reste libre et tout contact avec un mur fait échouer l’essai.

**Lire** lance la relecture. Le réglage ×4 accélère uniquement l’affichage. La flèche noire suit le cap du robot, la flèche orange indique celui de la cible. La ligne pointillée relie les deux centres et le trait plein suit le trajet calculé. **Trace CSV** exporte le parcours affiché. **Exporter en CSV** fournit les 96 résultats des 48 tests de référence, avant et après apprentissage.

### Apprentissage et test

Le réseau PyTorch apprend par imitation une commande de déplacement omnidirectionnel. Le professeur applique la cinématique inverse des quatre roues à l’erreur locale, puis limite la vitesse demandée à 4 rad/s. Le réseau utilise deux couches de 32 neurones avec tanh, sans biais pour conserver une commande nulle à l’équilibre. Il observe deux écarts de position et le plus court écart de cap. L’angle en radians est multiplié par 0,352 m. Le vecteur est divisé par la racine de sa norme au carré plus 0,15². Les quatre sorties sont ramenées à une amplitude maximale de 4 rad/s en conservant leurs proportions.

L’entraînement utilise 8 192 exemples, 1 024 autres pour la validation et 100 époques. Les graines 201 à 204 séparent l’entraînement, la validation, les trajets de test et l’initialisation PyTorch. Les 48 couples départ / arrivée sont tirés indépendamment dans le carré central de 4 m de côté, avec au moins 50 cm de déplacement et des caps entre −180° et +180°. Chaque niveau d’adhérence reçoit 16 trajets différents. Le changement de sol dans la page permet de tester un même trajet sur plusieurs sols.

Le réseau observe la pose exacte toutes les 50 ms et redemande quatre vitesses. Un trajet est réussi si, pendant 0,5 s, le centre reste à 5 cm ou moins de la cible, l’erreur de cap à 3° ou moins, la vitesse à 1 cm/s ou moins et la rotation à 2°/s ou moins. Le calcul vérifie ces critères toutes les 2 ms et termine à la fin du cycle de commande correspondant. Le délai maximal est de 65 s. La distance au mur tient compte de l’orientation du socle.

### Modèle mécanique

Le socle de 650 × 270 mm et le bras replié forment un corps rigide centré de 20,024 kg. Le moment d’inertie autour de l’axe vertical est calculé à partir du modèle Nano replié. MuJoCo intègre les deux translations, le cap et quatre rotations de roues indépendantes. Les quatre coordonnées de rotation représentent les inerties équivalentes des arbres. Les masses auxiliaires des rotors sont découplées de la translation. La masse de Nano inclut déjà ses roues. Le couplage se fait par les forces de contact et leur réaction sur chaque arbre.

Les quatre ST-3215 reprennent les plafonds de couple et de vitesse du modèle Feetech. Les valeurs de 0,003 kg·m² d’inertie par roue et de 0,12 N·m par rad/s d’erreur de vitesse sont des hypothèses. Le rayon est de 48 mm et les demi-entraxe et demi-voie de 250 et 102 mm. Pour chaque roue, le glissement est l’écart entre vitesse périphérique et vitesse projetée du châssis, divisé par √2 pour les galets à 45°. La réaction est proportionnelle au glissement et plafonnée par le frottement sous un quart du poids. Le modèle ajoute une résistance linéaire de 2 N par m/s en translation et 0,08 N·m par rad/s en rotation.

| Adhérence supposée | Coefficient de frottement | Force par m/s de glissement |
|---|---:|---:|
| Normale | 0,65 | 230 N |
| Réduite | 0,24 | 65 N |
| Très faible | 0,09 | 22 N |

La simulation ne modélise ni les galets un par un, ni les chocs contre les murs, ni le basculement ou les variations de charge entre roues. Les paramètres de contact restent à mesurer. La pièce est vide et la pose exacte est fournie au réseau. La perception, la cartographie et l’évitement d’obstacles restent à développer.

### Reproduire l’exercice 02

Depuis le dossier Nano avec uv, puis Node, Chrome et playwright-core pour le dernier contrôle, lancer les commandes suivantes.

```sh
uv run --no-project --python 3.12 ai/drive.py
uv run --no-project --python 3.12 ai/check_drive.py
node ai/test_drive.cjs
```

La première commande régénère [les poids et les résultats](drive-data.js). La deuxième contrôle l’environnement Gymnasium, les sens de rotation, l’arrêt au mur et les 96 simulations MuJoCo. La troisième vérifie que [le calcul local](drive.js) reproduit les indicateurs MuJoCo à 10⁻⁷ près, puis teste l’interface hors ligne. Aucun logiciel de cet exercice n’envoie de commande matérielle.

## 03 · Perception

Ouvrir [Perception](../nano-ai-perception.html) avec le dossier complet, même hors ligne. Démarrer puis basculer sur **Carte perçue**. Les meubles disparaissent. Les points mesurés et l’itinéraire restent visibles. **Ajouter un pied** crée un obstacle en cours de route sans renseigner la carte. Glisser un meuble dans **Pièce** efface les anciennes observations et relance l’acquisition. En **Destination libre**, cliquer dans la pièce pour déplacer le but.

### Lire les capteurs

Cliquer sur les vignettes dans **Capteurs et sol** ou sur les onglets au-dessus de la pièce. Le trajet continue pendant le changement de vue. Les vignettes montrent le dernier relevé disponible. Avant la réception du premier relevé, elles donnent un aperçu du balayage initial.

- **V05 · LiDAR**. Les points verts marquent les premiers échos du C1. Chaque cercle représente un mètre depuis le LiDAR. Les secteurs gris correspondent aux masques du S. Décocher **Rayons du C1** pour garder les points seuls.
- **V06 · Proximité**. Les cônes indiquent la couverture théorique. Les points orange viennent des mesures. Chaque capteur affiche sa plus courte distance horizontale en centimètres ou un tiret en l’absence de retour dans sa portée de 80 cm.
- Le cercle blanc entoure l’écho le plus proche. Les deux vues utilisent les distances depuis les capteurs. La marge au sol se mesure depuis le contour du socle.

### Ce que connaît le robot

- Le départ, le cap fixe et les points de stationnement sont donnés. La carte commence vide. Le modèle de déplacement reprend les paramètres de l’exercice 02, avec deux paires de roues symétriques et un pas de 2 ms. Le bras reste déployé dans la vue. La masse et les paramètres de roulement sont ceux de 02.
- V05 est à 260 mm du centre du côté opposé au S, à 153 mm du sol. Le signe de X est inversé par rapport au plan. La simulation émet 360 rayons par tour à 10 Hz. Le pied en masque 11. La bande optique est supposée transparente.
- V06 échantillonne neuf directions horizontales sur 45° et quatre élévations par direction, de −12° à +22°. Hauteur de 69 mm, portée horizontale de 80 cm. Les quatre capteurs de coin regardent en diagonale. À six, deux regardent en bout et quatre sur les côtés à ±165 mm du centre. À huit, deux capteurs supplémentaires regardent au milieu des flancs. Ces rayons idéalisés ne reproduisent pas les mesures multizones du VL53L5CX.
- V01 est modélisée à −45° avec un champ commun couleur et profondeur de 90 × 65°. Le nuage de points alimente la carte à 2 Hz. À l’arrêt, une image de 240 pixels de large localise la tasse rouge et la cible bleue. La segmentation par couleur est déterministe. Aucun réseau ni pilote LeRobot n’intervient.
- L’odométrie intègre la rotation des roues. Les retours alignés du premier tour servent de références pour corriger la dérive en X et Y. La carte conserve les impacts, avec une cellule par carré de 5 cm. A* traite les zones inconnues comme libres et élargit les obstacles selon le gabarit du socle. Le trajet est recalculé toutes les 300 ms ou dès que le chemin manque. Ce modèle ne gère ni rotation ni relocalisation complète.
- L’évaluateur connaît la géométrie réelle. Il interrompt le trajet au premier contact de l’empreinte de 650 × 270 mm avec un obstacle projeté au sol, une paroi ou le bord d’une marche. Le modèle ne vérifie pas les collisions du bras. Les vues couleur et profondeur montrent l’instant présent. Le retard affecte les observations utilisées pour la commande.

### Reproduire les essais

Depuis la racine du dépôt, exécuter `node robot/ai/test_perception.cjs`. Dans l’archive extraite, utiliser `node ai/test_perception.cjs`. Aucun paquet à installer. Les valeurs par défaut utilisent une graine fixe, un bruit uniforme de ±5 mm et un retard de 100 ms.

1. **Obstacle imprévu**. Ajouter un pied de chaise à 92 cm sur la route après 3 s, sans V06. Le robot contourne le pied avec le C1. Quand on désactive le C1, il le touche.
2. **Proximité**. Parcourir 3,20 m de côté sur le sol normal. Le pied de chaise, la chaussure, le jouet, le tiroir et la marche sont décalés de −250, −125, 0, +125 et +250 mm. Le bouton de la page rejoue les 20 cas centrés avec les réglages choisis. Le script couvre les 100 cas. Arrivée à 5 cm ou moins, sans contact, dans les 90 s.
3. **Transport**. Décaler la tasse de −120, 0 et +120 mm sur les trois sols. Les neuf prises passent le seuil de 18 mm. Les neuf dépôts restent dans les tolérances de 50 mm horizontalement et 20 mm en hauteur. Au centre sur sol normal, le trajet dure 43,6 s avec 12 mm d’erreur à la prise et 7 mm au dépôt. La pince suit la cinématique inverse puis transporte la tasse par attache rigide. La porte et le panier sont déjà ouverts.

| Implantation | Pied | Chaussure | Jouet | Tiroir | Marche | Arrivées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| V01 et C1 seuls | 5 | 0 | 0 | 0 | 0 | 5 / 25 |
| + 4 V06 | 5 | 0 | 0 | 0 | 0 | 5 / 25 |
| + 6 V06 | 5 | 5 | 5 | 5 | 0 | 20 / 25 |
| + 8 V06 | 5 | 5 | 5 | 5 | 0 | 20 / 25 |

Les résultats portent sur ces positions et ce sens de déplacement. Les cinq marches sont franchies à tort dans toutes les configurations. La prochaine vérification concerne V11 vers le sol, puis les angles d’approche, les surfaces réfléchissantes, les masques de V01 et la tenue de la tasse.
