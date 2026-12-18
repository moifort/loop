# Nano S · Relecture MuJoCo

Ouvrir [Simulation](../nano-s.html#mujoco) dans un navigateur WebGL 2. Tout le calcul nécessaire est embarqué dans la page. Les fichiers XML et Python permettent de reproduire l’étude. Aucun servo physique ne reçoit de consigne.

## Lecture

Le bouton MuJoCo active la relecture sur une trajectoire ou le pliage. La première vue montre le transport de chaussures dans la posture retournée, au premier maximum de vitesse des roues. Choisir la cadence initiale ou adaptée, puis la charge de 0, 250 ou 500 g. Une ligne sélectionne la courbe d’un axe. Le bouton du pic arrête le mouvement à l’instant le plus contraignant. La ligne horizontale indique le seuil de 100 %. La commande ×2 ne change que la lecture à l’écran.

Chaque trajet est indépendant. La durée adaptée est multipliée par 2 pour le cycle et le canapé, par 2,5 pour les transferts et le lave-vaisselle. Table et vitre gardent leur durée. Le facteur s’applique à tout le trajet afin de préserver la synchronisation, y compris les pauses. Les scènes démarrent déjà orientées. Le passage entre deux scénarios reste à tester.

## Modèle

- [SO-101 de TheRobotStudio](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/Simulation/SO101/so101_old_calib.xml). La chaîne, les noms et les courses de référence proviennent du MJCF d’origine. Les axes et longueurs sont adaptés au repère de Nano. La bascule J1 s’ajoute à la chaîne. Le couple de J6 et le serrage de J7 sont exclus. Le poignet et la pince sont des masses équivalentes. Les amplitudes des trajectoires sont comparées aux courses d’origine sans supposer des zéros identiques. Les graphismes sont ceux du simulateur de référence.
- [XLeRobot à quatre roues](https://github.com/Vector-Wangel/XLeRobot/blob/7af6d56384391a04f5e9ec4978639eb59c0bf113/software/src/robots/xlerobot_mecanum/xlerobot.py). La matrice des roues est lue dans le code amont. Le calcul utilise un rayon de 48 mm et les demi-entraxe et demi-voie de 250 et 102 mm. Seule la vitesse absolue la plus élevée est affichée, sans inversion de signe électrique. Aucun modèle de contact ou d’adhérence.
- [MuJoCo](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html#mj-inverse). Le MJCF réduit représente les mouvements du socle sur deux axes et les cinq articulations étudiées. Les corps sont rigides, les inerties approchées par des parallélépipèdes centrés sur les centres de masse du simulateur. La géométrie du MJCF est schématique et sans collision. À lui seul, le XML ne contient ni trajectoire, ni actionneur piloté, ni charge en pince.
- Les différences finies utilisent un pas de 20 ms. Les points supplémentaires avant une dépose utilisent les dérivées interpolées. Le calcul inverse sépare la gravité, les termes inertiels et les contributions de la charge ponctuelle appliquée au centre de l’objet avec mj_applyFT. Au repos, le script recoupe chaque couple avec le modèle statique du site, à 10⁻⁷ N·m près avant quantification. Il ne teste pas la capacité du contrôleur à suivre les consignes.
- Pour chaque axe, la durée multiplie le temps par un facteur k, les vitesses sont divisées par k et les termes inertiels par k². Les contributions de la charge sont proportionnelles à sa masse. Les traces signées sont arrondies au millième de N·m et les vitesses au centième de tr/min. Le navigateur conserve l’échantillon précédent entre deux instants calculés.
- Seuils identiques à [l’étude Feetech](../nano-feetech.html). Réductions 3, 2, 2, 1, 1. Rendement de 90 % sur les trois premières. Vitesse disponible de J1 à J4 estimée à partir de la droite entre 38 tr/min à vide et 200 kgf·cm au blocage, sans crédit pour le freinage. Seuil de 45 tr/min à vide pour J5 et les roues. Les pics constituent un premier filtre. Les vibrations, l’échauffement, les frottements, les efforts de nettoyage et le basculement dynamique restent hors modèle.

## Reproduction

Depuis robot, utiliser Chrome, Node.js avec playwright-core accessible, curl et uv. La régénération charge les deux sources publiques épinglées après vérification de leur empreinte. Les tests de la page sont hors ligne.

```sh
uv run --no-project --python 3.12 mujoco/compute.py
node mujoco/test.cjs
node feetech/check.cjs
python3 feetech/package.py
```

Le code de la cinématique Mecanum est adapté de XLeRobot, Copyright 2024 The HuggingFace Inc. team. Les conventions SO-101 proviennent de TheRobotStudio. Licence Apache 2.0 reproduite dans [le simulateur](../nano-s.html) et [les sources du plan](../nano-bom.html#sources).
