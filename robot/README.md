# Nano · Socle mobile à quatre roues Mecanum

Nano reprend le [montage à quatre roues de XLeRobot](https://github.com/Vector-Wangel/XLeRobot/blob/main/docs/en/source/hardware/getting_started/assemble_mecanum.md). On conserve la coque en lin de **65 × 20 cm**, l’épaule centrée et les deux segments de bras de 380 et 340 mm. Les dimensions ci-dessous décrivent une étude d’implantation. La tenue en charge reste à mesurer.

## Explorer le prototype

Ouvrir [la simulation 3D de Nano](nano-s.html) dans un navigateur compatible WebGL 2. Le fichier fonctionne hors ligne, sans serveur.

- **Socle ouvert** montre les quatre moteurs, le plateau découpé, les cartes et le volume réservé à la batterie.
- **Socle fermé** montre la coque. Les roues dépassent de 24 mm sous le socle.
- **Dessus** indique les distances entre les axes. Le contour pointillé représente la coque.
- **Nano entier** permet de déplier et de replier le robot. Toutes les vues 3D utilisent le bras SO-101 adapté et le socle XLeRobot à quatre roues Mecanum. Le **Plan initial** est une archive 2D indépendante.

Sous les commandes du socle, ouvrir **Pourquoi les roues ont-elles des galets ?** pour comparer les poussées. Le schéma place l’avant en haut. Dans la vue 3D, l’axe d’avance longe le grand côté du socle.

## Quatre scénarios à la maison

Ouvrir les [scénarios 3D](nano-s.html#scenarios) ou sélectionner **Scénarios**. Les scènes s’ouvrent en pause, sans introduction automatique. Chaque séquence dure 14 secondes. Cliquer sur **Simuler** pour voir la bascule depuis la position verticale. **Détail** montre le passage de la pince en coupe. Le curseur et les boutons d’étape permettent d’inspecter chaque pose.

Pendant les trois essais de nettoyage, le socle reste fixe. La pince SO-101 reste montée, sans manche, rallonge ni patin. Les points matérialisent la trajectoire d’un doigt. Leur disparition indique que le doigt est passé sur la ligne. Le modèle ne simule ni le frottement ni l’enlèvement des salissures.

| Scène | Mouvement simulé | Hypothèses |
|---|---|---|
| Sous le canapé | Les sections 2 et 3 basculent ensemble autour de J1. J2 reste à 0°. L’épaule passe de 124,5 à 27,1 cm du sol. Le bras se déploie ensuite et le doigt suit le sol sur 24 cm, dont 15 cm sous l’assise. | Vide de 12 cm. Le bord du canapé est à 60 cm de l’axe médian du socle, dans la direction du bras. |
| Table | Le doigt descend sur le plateau puis suit une ligne de 19 cm en aller-retour. | S vertical, plateau à 75 cm de hauteur. |
| Vitre | Le poignet garde la pince face au verre. Le doigt parcourt 51 cm verticalement, de 99 à 150 cm du sol. | S vertical, vitre à 78 cm de l’axe de l’épaule. |
| Lave-vaisselle | Le socle se déplace avec le bras. Nano transporte un petit verre retourné, le descend dans le panier supérieur et retire la pince. | Verre de 44 mm de diamètre déjà saisi. Porte ouverte, panier sorti à 85 cm du sol. |

Pour le canapé, **Bascule inverse** sélectionne −150° au lieu de +150°. La simulation compare deux mises en place indépendantes, avec le canapé aligné sur la trajectoire du doigt pour chaque côté. Le changement de côté ne simule pas le déplacement entre ces positions. La course négative de J1, les butées et le passage des câbles restent à confirmer.

Le calcul utilise les longueurs de 380 et 340 mm et le maillage des doigts pour déterminer le point de contact. Un contrôle sur 141 poses par trajectoire a vérifié les distances entre le robot et le mobilier modélisé et entre les principaux maillages du bras, hors liaisons. Environ 21 mm séparent au minimum l’avant-bras du canapé dans les deux sens de bascule testés. Ce contrôle ne garantit pas les positions intermédiaires. Le contact des doigts et la tenue du verre sont imposés. Les limites articulaires, les efforts, l’adhérence et la stabilité restent à vérifier.

## Centre de gravité et stabilité statique

Ouvrir [Stabilité](nano-s.html#stabilite). La scène est en pause au minimum de marge du scénario sous le canapé. Cliquer sur la courbe pour changer d’instant ou sur un mouvement du tableau pour examiner son minimum. **Manuel** reprend les angles affichés, arrondis au dixième de degré. On peut aussi ouvrir [une pose libre](nano-s.html#manuel), puis activer **Stabilité**. Le calcul porte alors uniquement sur la pose affichée. La charge en pince se règle indépendamment du décor. Le code de pose contient les angles et les deux déplacements du socle. Les masses se règlent séparément.

Le point G représente le barycentre des masses. Le rectangle bleu relie les quatre contacts supposés des roues, espacés de 500 × 134 mm. Pour chaque position, la marge vaut `min(250 − |X|, 67 − |Y|)` en millimètres depuis le centre du socle. Une valeur négative indique que la projection de G dépasse un bord. La [méthode de la marge statique](https://projects.csail.mit.edu/stair/papers/tedrake_byl_pratt_stability_june2006.pdf#page=2) suppose ici un sol horizontal et des positions successives à l’arrêt. La trajectoire reste affichée même après une perte d’équilibre.

### Orienter Nano face au meuble

En mode **Manuel**, le curseur **Socle · Pivot** tourne le robot entier autour du centre des quatre roues, de −180° à +180°. **Gauche 90°** et **Droite 90°** effectuent un quart de tour. Deux pressions dans le même sens effectuent un demi-tour. **0°** rétablit l’orientation initiale sans modifier le bras. Glisser sur la scène change seulement le point de vue.

Les déplacements du socle restent exprimés dans les axes de la pièce. Le pivot change la position de la pince par rapport au meuble. À posture identique sur sol horizontal, le centre de gravité et les appuis tournent ensemble et la marge statique reste la même. La rotation est géométrique. Les obstacles et les efforts pendant le pivot restent à vérifier.

Les poses orientées utilisent le code `N2`, qui ajoute le pivot en degrés après les deux déplacements. Les codes `N1` correspondent à un pivot de 0°.

### Comparer les poses mémorisées

En mode manuel, **Mémoriser** ajoute la position au tableau. Chaque ligne affiche la marge statique, la hauteur du centre de gravité et les couples de maintien de J1 et de l’épaule. Changer la charge ou le lest dans **Stabilité** recalcule toutes les lignes avec les mêmes masses. Cliquer sur une ligne rappelle les angles et la position du socle.

Les codes restent dans le stockage local du navigateur si celui-ci l’autorise. Pour conserver les poses hors de la page, ouvrir **Copier ou importer plusieurs poses** et choisir **Copier toutes les poses**. Pour les reprendre, coller un code par ligne et cliquer sur **Ajouter les codes**. Les doublons sont ignorés. Les anciennes commandes manuelles ne conservaient les poses que dans la page ouverte.

### Deux poses de travail et leurs variantes

Ouvrir [les essais canapé et table](nano-s.html#poses). Cliquer sur le nom pour rappeler une pose, ou sur une marge pour afficher la pose avec la charge indiquée. Les deux positions d’origine sont intégrées au fichier et restent disponibles même sans stockage local. Les variantes sont des mises en place indépendantes.

| Pose | Marge à vide | Avec 250 g | Avec 500 g | Couple de maintien J1 / épaule avec 250 g |
|---|---:|---:|---:|---:|
| Canapé, origine | +66,0 mm | +65,7 mm | +65,5 mm | 0,16 / 5,71 N·m |
| Canapé, recul de 35 mm | +66,0 mm | +65,7 mm | +65,5 mm | 0,16 / 5,71 N·m |
| Table, origine | +18,0 mm | +5,9 mm | −5,7 mm | 7,49 / 4,71 N·m |
| Table, socle réorienté | +44,6 mm | +39,1 mm | +33,7 mm | 3,43 / 4,71 N·m |

Le calcul utilise les masses initiales sans lest. Le contrôle géométrique par FCL compare les triangles de Nano et des meubles aux quatre positions finales. Les distances concernent les maillages nominaux et ignorent le jeu mécanique et les déformations.

- **Canapé** — Dans la pose d’origine, le bras traverse le bord inférieur de l’assise. La projection de G reste dans les appuis mais la pose est incompatible avec ce meuble. Passer l’avance de −175 à −210 mm laisse 10,5 mm de jeu. L’extrémité de la pince passe de 59,2 à 55,7 cm sous l’assise. Le point le plus bas reste à 9,4 mm du sol.
- **Table** — Dans la pose d’origine, la projection de G atteint le bord des appuis vers 375 g de charge théorique. Orienter le socle à −60°, régler J2 à 19,8° et les déplacements à +229 et −61 mm conserve l’orientation de la pince et décale son extrémité de 0,44 mm. Le doigt reste à 0,36 mm au-dessus du plateau. Cette distance ne laisse quasiment aucune tolérance en hauteur.

La pince est fermée dans les deux codes reçus. Ces essais ne valident ni la prise d’un objet, ni les couples disponibles, ni le trajet pour atteindre ou quitter la pose. En particulier, la bascule automatique de J1 étudiée ci-dessous perd sa marge avant d’atteindre sa position basse.

### Résultats des trajectoires automatiques avec les masses de départ

Le modèle pèse **12,248 kg à vide** par hypothèse. Les arcs ont une densité uniforme. Les autres composants sont ramenés à des masses ponctuelles. Pour remplacer les estimations par des pesées, ouvrir **Masses des composants**. Le calcul parcourt chaque cycle de 14 s par pas de 20 ms et ajoute une position juste avant la dépose du verre.

| Mouvement | Marge minimale | Observation |
|---|---:|---|
| Dépliement et repliement | −25,7 mm | J1 passe près de 90° avec le bras rangé. |
| Sous le canapé, bascule inverse | −25,7 mm | Premier échantillon hors appuis à 1,14 s. Minimum à 1,74 s. À 9,52 s, bras déployé, la marge revient à +8,6 mm. |
| Table et vitre | +67 mm | J1 et J2 restent à 0°. Le petit côté du rectangle limite la marge. |
| Lave-vaisselle | +67 mm | Le verre de 150 g est porté jusqu’à 7,70 s. L’accélération du socle est ignorée. |

Sous le canapé à 9,52 s, la marge tombe à **+1,6 mm avec 250 g** au bout de la pince et à **−5,1 mm avec 500 g**. Ces essais utilisent une charge à 145 mm du poignet. Ils ne simulent ni la saisie ni le retour avec l’objet. Pendant la bascule à vide, le couple de maintien de J1 atteint environ 11,1 N·m. La masse de lest centrée qui ramènerait le minimum à zéro est estimée à 4,69 kg. Ce seuil ne laisse aucune réserve.

Avant tout essai physique, relever les masses, leurs positions et les contacts réels des galets. Vérifier séparément les efforts de nettoyage, les accélérations, le freinage, les butées et les couples disponibles. Une marge statique positive ne valide pas le mouvement réel.

## Charge utile pour les tâches domestiques

**Cible proposée pour Nano S — 750 g en pince**, pour un seul objet à la fois à la portée nécessaire au geste. Commencer les essais à 500 g. Prévoir un essai à 1 kg pour les jeans lourds et les accessoires. Il s’agit d’objectifs de conception. La capacité du bras, la tenue de la pince et les trajectoires de prise au sol restent à mesurer.

Ouvrir [la liste interactive des objets](nano-s.html#charges). La colonne « Essai » arrondit le haut de chaque fourchette aux 50 g supérieurs pour le curseur du simulateur. Cet arrondi ne fournit aucune marge de sécurité. Les masses proviennent de modèles ou de guides précis. Les valeurs d’eau ajoutée sont des exemples.

| Tâche | Objet | Masse indicative | Essai | Repères |
|---|---|---:|---:|---|
| Linge sec | Paire de chaussettes | 20–50 g | 50 g | [Sadler](https://www.sadler-athome.com/fr/bon-a-savoir.html) · [Electro Dépôt](https://www.electrodepot.fr/conseils/comment-savoir-la-quantite-de-linge-dans-une-machine-a-laver) |
| Linge sec | T-shirt | 125–200 g | 200 g | [Beko, p. 18](https://www.beko.fr/sites/default/files/Notice_SLC09W2.pdf#page=18) · [Electro Dépôt](https://www.electrodepot.fr/conseils/comment-savoir-la-quantite-de-linge-dans-une-machine-a-laver) |
| Linge sec | Chemise | 250–300 g | 300 g | [Beko, p. 18](https://www.beko.fr/sites/default/files/Notice_SLC09W2.pdf#page=18) |
| Linge sec | Serviette de bain | 500–700 g | 700 g | [Electro Dépôt](https://www.electrodepot.fr/conseils/comment-savoir-la-quantite-de-linge-dans-une-machine-a-laver) · [Beko, p. 18](https://www.beko.fr/sites/default/files/Notice_SLC09W2.pdf#page=18) |
| Linge sec | Jean courant | 600–700 g | 700 g | [Electro Dépôt](https://www.electrodepot.fr/conseils/comment-savoir-la-quantite-de-linge-dans-une-machine-a-laver) · [Beko, p. 18](https://www.beko.fr/sites/default/files/Notice_SLC09W2.pdf#page=18) |
| Linge sec | Jean épais | 800–1 000 g | 1 000 g | [Sadler](https://www.sadler-athome.com/fr/bon-a-savoir.html) |
| Tasses et vaisselle | Tasse à expresso | 150 g | 150 g | [Le Creuset, 100 ml](https://www.lecreuset.fr/fr_FR/p/tasse-a-espresso-en-ceramique/SW030510.html?dwvar_SW030510_color=blackOnyx&dwvar_SW030510_size=l0-1) |
| Tasses et vaisselle | Tasse à cappuccino | 210 g | 250 g | [Le Creuset, 200 ml](https://www.lecreuset.fr/fr_FR/p/tasse-a-cappuccino-en-ceramique/70303205410099.html) |
| Tasses et vaisselle | Mug vide | 290–380 g | 400 g | [Cocon](https://www.lecreuset.fr/fr_FR/p/mug-cocon-en-ceramique/80324327170099.html) · [Étoile de Noël](https://www.lecreuset.fr/fr_FR/p/mug-l-etoile-de-noel-en-ceramique/80064350980003.html) |
| Tasses et vaisselle | Bol vide | 440 g | 450 g | [Le Creuset, 650 ml](https://www.lecreuset.fr/fr_FR/p/bol-en-ceramique/70117162207080.html) |
| Tasses et vaisselle | Mug + 250 ml d’eau | 540–630 g | 650 g | [Cocon](https://www.lecreuset.fr/fr_FR/p/mug-cocon-en-ceramique/80324327170099.html) · [Étoile de Noël](https://www.lecreuset.fr/fr_FR/p/mug-l-etoile-de-noel-en-ceramique/80064350980003.html) |
| Tasses et vaisselle | Grande tasse + 350 ml d’eau | 770 g | 800 g | [Le Creuset, 400 ml](https://www.lecreuset.fr/fr_FR/p/tasse-a-cafe-latte-en-ceramique/70317402000099.html) |
| Chaussures à l’unité | Basket de course | 300 g | 300 g | [Nike Pegasus 42](https://www.nike.com/fr/t/chaussure-de-running-sur-route-nike-pegasus-42-pour-homme-3KFbYkUA/IW2349-001) |
| Chaussures à l’unité | Chaussure de basket | 436 g | 450 g | [adidas Harden 10](https://www.adidas.fr/chaussure-harden-volume-10/KI1605.html) |
| Chaussures à l’unité | Randonnée MH500 | 445 g | 450 g | [Decathlon MH500](https://www.decathlon.fr/p/chaussures-de-randonnee-montagne-impermeables-homme-mh500-noires/330812/c381c274m8851583) |
| Chaussures à l’unité | Randonnée robuste | 583–600 g | 600 g | [Salomon Quest 5](https://www.salomon.com/fr-fr/product/quest-5-gore-tex-li8737) · [Salomon XT-Quest](https://www.salomon.com/fr-fr/product/xt-quest-gore-tex-li5622/L49171800) |
| Nettoyage | Microfibre sèche | 47 g | 50 g | [Textiles Essuyages](https://www.textiles-essuyages.com/essuyage-des-surfaces/866-chiffon-microfibre-multicolore-luxe-multi-usage-40-x-40-cm.html) |
| Nettoyage | Raclette à vitre de 25 cm | 180–195 g | 200 g | [Aligne](https://www.aligne.fr/shop/vitres-surfaces-materiel-vitres-raclettes-vitres-162/2103-raclette-vitres-inox-complete-eco-25cm-3718) · [2PCI](https://www.2pci.fr/brosserie-lavage-accessoires-essuyage/969-1314-raclette-vitres-inox-25-cm.html) |
| Nettoyage | Microfibre imbibée | 238 g | 250 g | [Textiles Essuyages](https://www.textiles-essuyages.com/essuyage-des-surfaces/866-chiffon-microfibre-multicolore-luxe-multi-usage-40-x-40-cm.html) |
| Nettoyage | Nettoyeur de vitres à batterie | 600 g | 600 g | [Kärcher WV 2](https://www.kaercher.com/fr/home-garden/nettoyeurs-de-vitres/wv-2-universal-precision-16336720.html?bvstate=pg%3A3%2Fct%3Ar) |

### Ce qu’il faut compter dans la charge

- **Linge** — Peser à sec et après essorage. Par exemple, une serviette de 700 g qui retient 300 g d’eau atteint 1 kg. Une prise qui accroche plusieurs vêtements ou tire sur un tissu coincé demande un essai distinct.
- **Vaisselle** — Les exemples utilisent environ 1 g par ml d’eau. Le mug de 380 g avec 250 ml atteint 630 g. La grande tasse de 420 g avec 350 ml atteint 770 g. Commencer avec des récipients vides, puis tester le ballottement avec de l’eau froide.
- **Chaussures** — Prendre une chaussure par trajet. Deux chaussures de 600 g dépassent le kilogramme. Tester aussi le passage de la pince dans l’ouverture et le risque d’accrocher un lacet.
- **Nettoyage** — La microfibre de 47 g peut absorber 191 g d’eau selon la fiche. Ajouter le support et les fixations. Par exemple, un support de 100 g donne 338 g au total. Mesurer séparément en newtons l’effort d’appui et la traction sur la surface. Le comparateur ne les modélise pas.
- **Accessoires** — La pince de référence de 120 g est déjà comptée. Ajouter tout accessoire rapporté et son contenu. Si un outil remplace la pince, actualiser la masse et la position de son centre de gravité au lieu de compter les deux. Les essais théoriques utilisent un objet ponctuel à 145 mm du poignet.

### Effet sur le choix d’un socle fixe

Avec les hypothèses du comparateur ci-dessous, la cible de **750 g** donne un candidat de **65 × 33 cm avec 1,5 kg de lest**. Pour une cible de **1 kg**, tester **65 × 34 cm avec 1,5 kg**. La maquette et les préréglages historiques restent inchangés. La validation doit couvrir la prise, le levage, le transport, le freinage et la dépose avec des objets pesés, puis les couples continus et l’échauffement des moteurs.

| Objet | Socle avec 1,5 kg de lest | Marge statique minimale | Marge au freinage avec haut alourdi | Couple maximal de maintien J1 / épaule |
|---|---|---:|---:|---:|
| 500 g | 65 × 32 cm | +33,6 mm | +10,7 mm | 13,06 / 7,73 N·m |
| 750 g | 65 × 32 cm | +28,4 mm | +5,4 mm | 14,02 / 9,74 N·m |
| 750 g | 65 × 33 cm | +33,4 mm | +10,4 mm | 14,02 / 9,74 N·m |
| 750 g | 65 × 34 cm | +38,4 mm | +15,4 mm | 14,02 / 9,74 N·m |
| 1 kg | 65 × 34 cm | +33,4 mm | +10,3 mm | 14,98 / 11,76 N·m |

Ces valeurs sont les minima de marge et les maxima de couple sur les 4 211 positions existantes. Chaque extrême peut survenir à un instant différent. Changer la charge dans le comparateur ne crée pas une nouvelle trajectoire propre à chaque objet.

## Garder un socle fin en déplacement

Ouvrir [l’étude du socle fin](nano-s.html#fin) ou choisir **Stabilité → Comparer les socles → Socle fin**. La piste privilégiée conserve la coque de **65 × 20 cm** et les quatre roues aux emplacements actuels. Pour travailler à l’arrêt avec **750 g** en pince et **1,5 kg de lest** centré à 40 mm du sol, quatre patins sortiraient de **5 cm de chaque côté**. L’encombrement total passerait à **65 × 30 cm**. La maquette 3D ne contient pas encore ce mécanisme.

Les calculs reprennent les 4 211 positions du comparateur, avec les masses mobiles du haut majorées de 10 %. Les objectifs sont de 20 mm de marge statique et de 10 mm sous un effort horizontal équivalent à 0,5 m/s². Sur les patins, cet effort simule une perturbation à l’arrêt. Les efforts réels du nettoyage et les accélérations du bras restent à mesurer.

| Situation à 750 g | Marge statique minimale | Marge sous effort |
|---|---:|---:|
| Transport, pose rangée sur roues | +67,0 mm | +54,7 mm |
| Lave-vaisselle, trajectoire sur roues | +67,0 mm | +43,4 mm |
| Autres mouvements et poses, roues seules | −36,9 mm | −54,6 mm |
| Mêmes mouvements et poses, patins à 28 cm | +21,1 mm | +3,4 mm |
| Patins à 29 cm | +26,1 mm | +8,4 mm |
| Patins à 30 cm | +31,1 mm | +13,4 mm |

À 1 kg, la marge sous effort tombe à 8,3 mm à 30 cm et remonte à 13,3 mm à 31 cm. Ces calculs de basculement ne valident pas la capacité du bras. Les 4 poses manuelles restent isolées et la pose canapé d’origine touche le meuble.

**Séquence à prévoir** — Rouler avec le bras et le S rangés. Immobiliser Nano, déployer les quatre patins puis vérifier leur verrouillage et leur contact au sol avant d’autoriser la bascule. Replier le bras et le S avant de rentrer les patins. Le scénario du lave-vaisselle, qui demande de rouler sans basculer le S, est évalué séparément sur roues.

**Implantation à tester** — En vue de dessus, chaque patin de 30 mm de diamètre passerait de (±135, ±73) à (±230, ±135) mm par rapport au centre de la coque, soit 113,4 mm de course diagonale. Le jeu minimal calculé entre le disque et le rectangle de la roue est de 10,7 mm. Le calcul utilise les centres des contacts, espacés de 460 × 270 mm. Il faut encore vérifier en 3D le passage à travers les flancs, la place des glissières et des actionneurs, la descente au sol, les câbles et les collisions avec le mobilier. La masse des mécanismes est inconnue et exclue du calcul.

Sans appuis mobiles, une autre piste à 750 g serait un socle fixe de 28 cm avec 5,5 kg de lest. Elle ajouterait 4 kg de lest par rapport à la proposition ci-dessus, avant prise en compte des mécanismes.

## Comparer la largeur, le lest et la charge

Ouvrir [le comparateur de socles](nano-s.html#socles) ou choisir **Stabilité → Comparer les socles**. La maquette 3D de référence reste à 65 × 20 cm. Le comparateur fait varier son petit côté entre 20 et 36 cm. Les quatre roues se déplacent avec les flancs. Chaque centre de roue reste à 33 mm du bord. Une coque plus large avec les mêmes appuis ne change pas la marge.

**Candidat pour un objet de 500 g** — Socle de 65 × 32 cm, entraxes de 500 × 254 mm et 1,5 kg de lest centré à 40 mm du sol. Le robot pèserait 13,75 kg à vide et 14,25 kg en charge, à masse de coque inchangée. À vérifier sur la balance une fois les supports et les renforts dessinés. Prévoir un lest démontable pour tester aussi 2 kg.

### Résultats à 500 g

| Petit côté | Lest simulé | Marge nominale | Haut alourdi de 10 % | Haut alourdi et freinage |
|---|---:|---:|---:|---:|
| 20 cm actuels | 0 kg | −37,4 mm | −43,3 mm | −62,4 mm |
| 28 cm | 4,5 kg | +29,8 mm | +24,9 mm | +10,2 mm |
| 30 cm | 3 kg | +32,5 mm | +27,3 mm | +11,3 mm |
| 32 cm | 1,5 kg | +33,6 mm | +28,1 mm | +10,7 mm |
| 33 cm | 1 kg | +35,2 mm | +29,6 mm | +11,6 mm |
| 35 cm | 0 kg | +37,6 mm | +31,7 mm | +12,6 mm |

Le critère retenu privilégie le socle le plus étroit avec au plus 2 kg de lest, par pas de 1 cm et de 500 g. Les objectifs de comparaison sont de 20 mm à l’arrêt et de 10 mm lors du test de freinage, avec un haut alourdi dans les deux cas. Ils ne constituent pas une norme de sécurité. À 31 cm, le calcul demande 2,073 kg de lest. À 32 cm il demande 1,413 kg. Avec le même critère, les candidats pour 250 g, 750 g et 1 kg sont respectivement de 31 cm avec 1,5 kg, 33 cm avec 1,5 kg et 34 cm avec 1,5 kg.

### Calcul et limites

- Les 4 211 positions comprennent six trajectoires échantillonnées tous les 20 ms, un instant juste avant dépose et quatre poses fixes. Les trajectoires couvrent le cycle de pliage, les deux sens de bascule sous le canapé, la table, la vitre et le lave-vaisselle. Les quatre poses sont les deux codes reçus et leurs variantes. La pose canapé d’origine reste en collision avec l’assise. Les trajets vers les poses fixes ne sont pas inclus.
- La charge testée est maintenue à 145 mm du poignet, y compris pendant le repli, pour comparer le même effort de poids à chaque position. Pour le lave-vaisselle, elle remplace le verre à son centre jusqu’à la dépose. Ce test ne vérifie pas qu’un objet puisse rester dans la pince pendant le rangement.
- Le comparateur part des masses initiales sans lest. Le test de sensibilité ajoute 10 % aux sections 2 et 3, à J2, à l’épaule, aux segments du bras, au coude, au poignet et à la pince. La masse de l’objet ne change pas.
- Pour chaque axe, avec `D` le demi-entraxe, `m` la masse sans lest, `q` la coordonnée horizontale de G, `z` sa hauteur et `B` le lest, la marge vaut `D − (m × |q| + (m × z + B × 40) × a / 9,81) / (m + B)` en mm. On prend le minimum sur les deux axes et toutes les poses. Le freinage applique une accélération horizontale défavorable de 0,5 m/s² à chaque pose figée. Ce calcul quasi statique ignore les accélérations articulaires, les chocs, le glissement et le déplacement du point de contact des galets.
- À 32 cm, une vérification séparée des maillages de la coque et des roues élargies a donné environ 13,7 mm de jeu minimal avec les éléments mobiles pendant le cycle de repli. Elle ne valide ni les nouveaux supports de roues, ni la place du lest et des câbles. Les moteurs doivent être repositionnés ou la transmission revue pour la nouvelle voie.
- Avec 500 g, les couples de maintien nominaux atteignent 13,06 N·m sur J1 et 7,73 N·m à l’épaule. L’élargissement et le lest ne réduisent pas ces efforts. Mesurer les masses et les réactions aux roues, puis vérifier les couples, la prise et le freinage sur prototype retenu avant d’en déduire une charge admissible. Les [essais du NIST sur un manipulateur mobile](https://www.nist.gov/publications/mobile-manipulator-stability-measurements) illustrent l’effet d’une charge déportée pendant les déplacements.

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
