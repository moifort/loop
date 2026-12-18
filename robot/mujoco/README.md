# Nano S · Relecture MuJoCo

Ouvrir [Simulation](../nano-s.html#mujoco) dans un navigateur WebGL 2. Les résultats des calculs MuJoCo sont embarqués dans la page pour une relecture hors ligne. Les fichiers XML et Python permettent de reproduire l’étude. Aucun servo physique ne reçoit de consigne.

## Vérification des scénarios

Le [rapport interactif](validation.html) regroupe les 17 trajets et les 5 poses manuelles intégrés au site. Les positions ajoutées dans le stockage local d’un autre navigateur ne sont pas incluses. Le CSV du rapport reprend les 102 sélections de trajet et les 15 calculs statiques. Les 90 intégrations distinctes sont dans [tracking.csv](tracking.csv).

- Les deux cadences et les trois charges sont comparées sur chaque trajectoire. Les seuils de vitesse et couple proviennent de la dynamique inverse. La saturation correspond à un écrêtage de la commande de couple en dynamique directe. La marge de stabilité repose sur les positions simulées à chaque image enregistrée. Elle est statique, avec 8 kg de lest, des ensembles J1 à J4 de 360 g et un châssis de 650 × 270 mm. La charge varie avec les phases de prise et dépose.
- Les distances utilisent les triangles de la vue 3D et python-fcl. À 500 g et à cadence adaptée, on contrôle une image sur sept, soit 101 instants par trajet et 201 pour les chaussures. Les cinq poses fixes sont contrôlées directement. Les intervalles entre deux images restent inconnus. Le test ignore les marquages au sol, la rotation des roues et les interférences internes aux articulations voisines. Zéro indique une intersection ou un contact, sans mesure de pression. Le point le plus bas des maillages mobiles est comparé au sol.
- Les objets suivent la pince par hypothèse. Les écarts entre les doigts et les objets restent sous la résolution des traces. Le test entre objet et mobilier en transit exclut les 5 premiers millimètres au-dessus de la hauteur de dépose, ainsi que la prise et la dépose elles-mêmes. Il ne valide ni le serrage, ni le glissement, ni la libération de l’objet.
- Les amplitudes cumulées représentent les extrema des consignes avec les zéros actuels. J2 va de −180° en ramassage déployé à +90° à la table ou au canapé de côté. J4 va de −133,2° pour les chaussures de côté à +132,3° pour la table de côté. J5 va de −94° au pliage ou sous le canapé à +109,1° dans l’approche de table N2. Il faut vérifier les butées et le chemin des câbles sur le montage Nano. Les courses SO-101 donnent une référence, sans imposer les limites des réducteurs Nano.
- À cadence adaptée, les 17 trajectoires passent le filtre moteur. La pose canapé opposée corrigée et sa trajectoire passent sous l’assise aux instants contrôlés. Les deux balayages au sol passent environ 0,2 mm sous le plan de référence. Les contacts sur la table et la vitre demandent un modèle d’effort et un essai instrumenté. Les transferts et le déploiement depuis une posture commune restent à tester.

## Butées logicielles

Ouvrir la [commande manuelle](../nano-s.html#manuel). Le profil **Courses SO-101** est sélectionné à chaque ouverture. Les limites s’appliquent aux curseurs, aux valeurs numériques, aux codes N1 et N2, aux rappels de poses, au volume de travail et aux scénarios. Le pivot du socle reste indépendant de J2.

| Axe | Courses SO-101 dans le repère Nano | Étude Nano |
|---|---:|---:|
| J1 · Bascule du S | −180° à +180° | −180° à +180° |
| J2 · Rotation haute | −110° à +110° | −180° à +110° |
| J3 · Épaule | −80° à +120° | −80° à +120° |
| J4 · Coude | −140° à +50° | −140° à +135° |
| J5 · Poignet | −95° à +95° | −95° à +110° |
| J6 · Roulis | −180° à +140° | −180° à +140° |
| J7 · Pince | 0° à 60° | 0° à 60° |

Seules les amplitudes de J2 à J6 proviennent du [MJCF SO-101 de référence](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/Simulation/SO101/so101_old_calib.xml). Les origines angulaires sont des hypothèses de montage. J2 et J5 sont centrés sur zéro. J3, J4 et J6 sont décalés pour conserver le pliage, les prises au sol et le retournement de la pince. J1 et J7 gardent les bornes du simulateur de Nano. Les plages d’étude élargissent J2, J4 et J5 pour examiner les trajectoires précédentes. Les deux profils nécessitent une calibration physique avant tout usage matériel.

La saisie manuelle s’arrête à la borne. Une pose hors plage est refusée en entier. Un import contenant un code hors plage est annulé. Les codes déjà mémorisés restent disponibles. Pour resserrer les butées, ramener d’abord les axes concernés dans la plage demandée.

Avant la lecture ou un saut dans le temps, le simulateur vérifie les consignes du trajet complet à la cadence d’échantillonnage de 20 ms de la chronologie initiale. En mode Moteurs actifs, il contrôle aussi les angles enregistrés au dixième de degré. Un dépassement bloque le trajet dès la sélection. Le profil Étude Nano conserve le blocage des consignes et affiche un avertissement pour les dépassements des moteurs. Les calculs MuJoCo d’origine restent accessibles sans modifier les angles mesurés. Ces contrôles ne reproduisent pas une butée physique et ne préviennent ni les collisions ni le basculement.

À cadence adaptée, le profil de référence bloque 7 trajets sur 17. J2 limite les prises avec S déployé et les deux approches opposées du canapé. J4 bloque la table de côté. J5 bloque la table de face et l’approche latérale N2. Une cible fixe peut rester admissible alors que le chemin pour y arriver dépasse les bornes. À la cadence initiale, trois trajets supplémentaires dépassent la limite de J1 en dynamique directe.

## Lecture

Le bouton MuJoCo active la relecture sur une trajectoire ou le pliage. La première vue montre le transport de chaussures dans la posture retournée, au premier maximum de vitesse des roues. Choisir la cadence initiale ou adaptée, puis la charge de 0, 250 ou 500 g. En mode Trajet imposé, une ligne sélectionne la courbe d’un axe. Le bouton du pic arrête le mouvement à l’instant le plus contraignant. En mode Trajet imposé, la ligne horizontale indique le seuil de 100 %. La commande ×2 ne change que la lecture à l’écran.

Chaque trajet est indépendant. La durée adaptée est multipliée par 2 pour le cycle et le canapé, par 2,5 pour les transferts et le lave-vaisselle. Table et vitre gardent leur durée. Le facteur s’applique à tout le trajet afin de préserver la synchronisation, y compris les pauses. Les scènes démarrent déjà orientées. Le passage entre deux scénarios reste à tester.

## Nettoyage de vitre

[Simuler le nettoyage de vitre](../nano-s.html#vitre). Le socle reste fixe à 78 cm du verre, distance mesurée depuis l’axe du bras. Nano approche la pince de 35 mm puis effectue trois passages verticaux de 51 cm entre 99 et 150 cm du sol. Après la montée, la descente et la seconde montée, il se retire de 35 mm. Le cycle complet dure 14 s. Les points matérialisent la ligne visée par le doigt. Le modèle exclut la raclette, les efforts de contact, les frottements et la qualité du nettoyage.

## Mes poses

Les codes N2 enregistrent la consigne à atteindre. Le trajet pour y arriver et le retour sont reconstitués. Le bouton **Simuler** relance le mouvement depuis le départ. **Pose N2** rejoint le milieu du cycle, en pause sur la cible entre 42 % et 58 % du trajet. **Manuel** reprend la consigne de l’instant affiché. Les quatre poses fixes de l’étude de dimensionnement restent inchangées.

- [Table de côté](../nano-s.html#n2-desk) · `N2/desk/0/47.8/39.4/-24.6/75.2/0/0/108/-26/-88`. Socle fixe à −88°, J2 à +47,8°. Le poignet avance de 130 mm et descend de 100 mm, à orientation constante. À la cible, le doigt passe à 0,36 mm au-dessus du plateau. Cette marge laisse très peu de place aux erreurs de montage.
- [Canapé de côté](../nano-s.html#n2-side) · `N2/sofa/-180/90/-25/30.3/-21.1/-180/0/51/138/90`. Le grand côté du socle reste parallèle à l’assise. J1 est déjà abaissé à −180° et J2 oriente la dernière section à +90°. Les roues Mecanum déplacent le socle latéralement de 600 mm, de −549 à +51 mm sur la commande d’avance du repère de la pièce. La pince part à l’extérieur du canapé et pénètre de 55,7 cm sous l’assise. **Vue du dessus** rend l’assise transparente. **Détail** montre le passage de profil. La transition depuis la posture verticale reste à vérifier.
- [Canapé opposé](../nano-s.html#n2-sofa) · `N2/sofa/-180/-179.2/-28/36.4/-24.2/-180/0/-164/425/-180`. Socle et J1 à −180°, J2 à −179,2°. J3 passe à −28°, J4 à +36,4° et J5 à −24,2°. Le coude descend et la pince garde son inclinaison. Le socle se rapproche de 11 mm par rapport à la pose d’origine. Le bras est déjà engagé quand le socle avance de 360 mm. La profondeur reste de 59,2 cm. La pose d’origine `N2/sofa/-180/-179.2/-25/30.3/-21.1/-180/0/-175/425/-180` est conservée dans l’étude de dimensionnement et signalée en collision si elle est rechargée manuellement.
- [Canapé avec recul](../nano-s.html#n2-back) · Variante décalée de 35 mm par rapport à la pose d’origine, avec les anciens angles. La profondeur du socle à la cible passe de −175 à −210 mm. La pince atteint 55,7 cm, à 9,4 mm du sol. Le bras passe à 10,5 mm de l’assise à la cible.

Pour la pose de côté, à 500 g et à cadence adaptée, les 101 échantillons de la simulation motorisée donnent au minimum 10,4 mm entre le bras et l’assise et 9,4 mm entre la pince et le sol. La marge statique minimale sur les 701 positions simulées est de 31,5 mm avec le modèle moteur, le S imprimé standard et 8 kg de lest. Elle mesure la distance entre la projection du centre de gravité et le bord des appuis. Elle exclut les accélérations, les efforts de contact et le glissement des roues.

Le contrôle géométrique porte sur les maillages affichés. À 500 g et à cadence adaptée, sur 101 instants par cycle, le jeu minimal observé est de 0,32 mm à la table et de 10,4 mm sous l’assise avec recul. La trajectoire opposée corrigée a aussi été contrôlée sur 701 positions par combinaison de charge et de cadence, soit 4 206 positions. Pour le bras et la pince, les minima observés sur ces six essais sont de 8,06 mm sous l’assise et 8,39 mm au-dessus du sol. MuJoCo ne modélise pas la réaction du mobilier. Le mouvement continue même en cas d’intersection. Ces distances échantillonnées ne garantissent pas le passage réel.

## Moteurs actifs · Dynamique directe

Ouvrir [le cas des chaussures](../nano-s.html#moteurs). Choisir « Étude Nano » pour examiner le dépassement de J1 à la cadence initiale. La croix orange montre la cible et le point noir la position obtenue. Changer de cadence au même instant du scénario pour observer la différence. Le bouton du pic rejoint le maximum de la configuration affichée. Les 17 trajectoires, les 3 masses et les 2 cadences donnent 102 sélections pour 90 calculs distincts. La table et la vitre conservent leur vitesse initiale.

### Résultats à 500 g

Les valeurs sont les distances 3D maximales entre la cible et le point situé 145 mm après le poignet, dans le repère du sol. L'erreur de déplacement du socle est donc incluse. Ces valeurs sont des prédictions de modèle.

| Cas | Durée initiale | Écart maximal | Durée adaptée | Écart maximal |
|---|---:|---:|---:|---:|
| Pliage complet | 14 s | 234,93 mm | 28 s | 0,76 mm |
| Chaussures, S retourné | 28 s | 210,97 mm | 70 s | 0,74 mm |
| Linge, S retourné | 14 s | 114,61 mm | 35 s | 0,42 mm |
| Chaussures, de côté | 28 s | 95,07 mm | 70 s | 0,53 mm |
| Vitre | 14 s | 1,62 mm | 14 s | 1,62 mm |
| Table de côté N2 | 14 s | 0,07 mm | 14 s | 0,07 mm |
| Canapé de côté N2 | 14 s | 1,42 mm | 28 s | 0,37 mm |
| Canapé opposé N2 corrigé et variante avec recul | 14 s | 0,48 mm | 28 s | 0,12 mm |

[Résultats complets en CSV](tracking.csv). La colonne de limitation donne, pour chaque actionneur, le temps cumulé durant lequel le régulateur demandait plus que le couple disponible. Les quatre roues sont calculées séparément. La vue 3D affiche le maximum des quatre par colonne.

### Calcul

- Le [modèle motorisé](nano-motors.xml) est construit à partir du MJCF réduit. Sept charnières et deux translations représentent Nano. Quatre actionneurs de couple agissent sur les translations via des transmissions linéaires MuJoCo, avec la matrice XLeRobot et le rayon des roues de 48 mm. Chaque ligne donne une position angulaire équivalente de roue. Sa transposée transforme les couples en forces. Le cap est constant, sans roulis, tangage, glissement ni perte de contact.
- Une seule initialisation de la position au début du scénario, départ au repos. À chaque pas de 2 ms, [mj_step1 et mj_step2](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html#mj-step1) encadrent la commande de couple. Le régulateur utilise les erreurs de position et de vitesse, avec une compensation idéale des termes de gravité et de vitesse. Les gains, les inerties réfléchies et la répartition des masses J6 et J7 sont des hypothèses explicites du [script](forward.py). Aucun recalage sur la cible pendant le mouvement.
- Le couple en sortie est limité au nominal et, dans le sens moteur, par une courbe linéaire entre blocage et vitesse à vide. Le freinage reste limité au nominal. Une vitesse peut dépasser momentanément la valeur à vide par inertie. Les réductions de J1 à J3 et leur rendement reprennent [l’étude Feetech](../nano-feetech.html). Cette commande idéale ne reproduit pas le firmware Feetech.
- La prise et la dépose commutent entre deux modèles de même structure. La charge, de masse choisie, est solidaire de la pince pendant le transport, avec la position de son centre de masse déduite du scénario. L’état mécanique est conservé. Les chocs, le glissement, les efforts de serrage et les prises manquées ne sont pas modélisés. Les objets affichés suivent le décalage de la pince. Les traces de nettoyage décrivent le parcours programmé.
- Le navigateur relit des positions absolues simulées, interpolées entre les mesures enregistrées tous les 20 ms de la chronologie initiale, soit 20, 40 ou 50 ms de temps physique. La résolution des positions enregistrées est de 0,1 mm pour les translations et 0,0001 rad pour les angles. L'écart est calculé avant cet arrondi. Le pas d’intégration est distinct de la cadence d’affichage.
- [Contrôles numériques](check_forward.py). À 1 ms au lieu de 2 ms, le pic du pliage initial passe de 234,93 à 234,94 mm, celui des chaussures retournées de 210,97 à 211,00 mm. Un essai sans commande vérifie la dérive sous l’effet de la pesanteur. Ce contrôle vérifie la simulation, sans valider le matériel.

## Trajet imposé · Dynamique inverse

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
uv run --no-project --python 3.12 mujoco/forward.py
uv run --no-project --python 3.12 mujoco/check_forward.py
audit_dir=$(mktemp -d)
node mujoco/audit.cjs "$audit_dir/meshes.json"
uv run --no-project --python 3.12 mujoco/clearance.py "$audit_dir/meshes.json" "$audit_dir/result.json"
node mujoco/test.cjs
node feetech/check.cjs
python3 feetech/package.py
```

Le code de la cinématique Mecanum est adapté de XLeRobot, Copyright 2024 The HuggingFace Inc. team. Les conventions SO-101 proviennent de TheRobotStudio. Licence Apache 2.0 reproduite dans [le simulateur](../nano-s.html) et [les sources du plan](../nano-bom.html#sources).
