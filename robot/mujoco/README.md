# Nano S · Relecture MuJoCo

Ouvrir [Simulation](../nano-s.html#mujoco) dans un navigateur WebGL 2. Les résultats des calculs MuJoCo sont embarqués dans la page pour une relecture hors ligne. Les fichiers XML et Python permettent de reproduire l’étude. Aucun servo physique ne reçoit de consigne.

## Efforts virtuels V03 et V04

La [page Essais](../nano-efforts.html) rejoue 60 calculs enregistrés. Le CSV reprend toute la trace. Les moyennes portent sur le maintien de la pince entre 1,95 et 2,25 s ou le balayage entre 2,8 et 17,2 s. Les seuils de 1 N et de 90 % de présence sur cette période sont des critères exploratoires. Les transitoires restent visibles dans les courbes.

- **V03** utilise une charnière J7 isolée, sans gravité, avec un doigt équivalent de 35 g. Le centre du patin suit un arc autour du pivot. Sa position à fermeture vaut 60,5 mm et −21,09 mm par rapport à l’axe. La commande de position est limitée à 0,48 N·m. La référence vient des contacts MuJoCo entre une sphère de rayon 4 mm et un plan. Les deux souplesses sont des réglages de contact hypothétiques. À vide, avec butée à 32° ou avec objet de 15, 35 et 55 mm, on obtient huit cas par mode. La force estimée est le couple de fermeture corrigé du frottement divisé par la dérivée de l’ouverture par rapport à l’angle. Le repère de contact concerne la pointe. Une prise plus près de l’axe modifierait le résultat. Le signal est coupé sous 1 N, à moins de 2 mm d’ouverture ou dès 0,15 rad/s.
- **V04** reprend les 1 001 poses de la vitre, la pointe issue du maillage et le centre de charge de la vue 3D. La gravité à 500 g est vérifiée à chaque pose. Un ressort de 1 N/mm représente le tampon. Les saillies de 0, 1, 3 et 6 mm donnent les quatre niveaux d’appui. Les charges sont de 200, 338 et 500 g. La dynamique inverse et `mj_applyFT` donnent les couples requis sur J3 à J5. Une résolution par moindres carrés pondérés sur la jacobienne sépare la réaction normale et le frottement vertical. Le contrôle vérifie que les deux directions sont indépendantes. Les couples restent calculés même au-delà du nominal pour repérer les configurations à écarter. Le geste imposé ne teste ni la stabilité du socle, ni J6, ni la régulation en boucle fermée.
- **Courants** signés synthétiques. Le rapport couple nominal sur courant nominal inclut la réduction de J3. Les paramètres idéaux, bruités et décalés sont décrits dans la page. Une même séquence de bruit sert à isoler l’effet du scénario. Ces essais ne mesurent ni la précision réelle des servos ni une probabilité de réussite. Vérifier la télémétrie et calibrer le gain, le décalage et les frottements avec un effort de référence.

Depuis `robot/`, avec Chrome, Node.js, playwright-core et uv, la première commande reconstruit les traces en mémoire et contrôle leur identité avec le fichier publié. Ajouter `--write` pour enregistrer de nouvelles traces après modification du modèle.

```sh
uv run --no-project mujoco/effort.py
node mujoco/test_effort.cjs
```

## Prise et appui

La page [Prise et appui](../nano-control.html) prolonge les essais d’effort sans modifier les 60 témoins. Les courants et les images sont synthétiques. Le CSV reprend les grandeurs de chaque essai.

- [V02 et V03](../nano-control.html#v03) · Dix levées de 30 mm, dont une pince bloquée avec une cible derrière les doigts. Dans le repère accéléré de la pince, MuJoCo résout les contacts du bloc sur la table et les deux patins. Le bloc a deux translations libres. Le suivi couleur lit les pixels bruités obtenus par lancer de rayons depuis la paume. Il ne reçoit ni la position ni la hauteur du bloc. Le centre détecté doit rester à 4 pixels au plus de sa position initiale pendant les onze vues. L’estimateur de J7 doit rester actif sur les quatre dernières vues. Les deux faux positifs de J7 sont écartés. Trois des six levées réussies ne sont pas confirmées. La couleur, le cadrage, le flou et les contacts hors du plan restent à étudier avec des objets variés.
- [V04](../nano-control.html#v04) · Onze paires de balayages de 20 s. On compare la force du ressort de contact avec et sans régulation à paramètres et bruit identiques. La régulation utilise uniquement la mesure d’effort retardée, le temps et la trajectoire prévue. La commande de vitesse est proportionnelle à l’écart à 3 N. Elle est intégrée à 50 Hz, limitée à 8 mm/s et ±4 mm, puis suivie par un modèle de vitesse du premier ordre avec accélération limitée. La cinématique inverse de J3 à J5 conserve la hauteur et l’orientation. Les couples sont recalculés à chaque pas sur le geste corrigé. La commande cesse de chercher la vitre si le déplacement demandé atteint 3,95 mm et que la mesure reste sous 0,3 N pendant dix pas. Le bras recule alors de 4 mm. La phase de retrait conserve la correction jusqu’à 12 mm de dégagement prévu.
- Le seuil exploratoire de stabilité est de 90 % du balayage entre 2,5 et 3,5 N. Les diagnostics signalent aussi les pics au-delà de 95 % du couple nominal. Le modèle ne simule ni saturation réelle des servos, ni stabilité du socle, ni résultat du nettoyage. Le gain réduit à 2,4 a été choisi sur le même cas de retard de 240 ms. Il reste à vérifier sur des trajectoires indépendantes.

Depuis `robot/`, avec les mêmes outils que pour les efforts virtuels, lancer les contrôles ci-dessous. Ajouter `--write` à la commande Python pour régénérer les données après une modification.

```sh
uv run --no-project mujoco/control.py
node mujoco/test_control.cjs
```

## Approche du bras et objets du quotidien

[Approche V04](../nano-domestic.html#approche) · 14 scénarios. Le moteur de calcul de `control.py` est commun aux deux gestes. La référence suit la régulation précédente dès 2,6 s. Dans le nouveau geste, le bras aborde la vitre avec un retrait de 9 mm puis cherche le contact à 3 mm/s au maximum. Le départ du balayage exige 15 mesures de suite entre 2,6 et 3,4 N. La pause de recherche dure 5,2 s. Les courbes partagent le même départ et les phases ne sont donc pas synchronisées.

- Avant départ, calcul du couple maximal sur le trajet nominal pour un contact nul ou de 3,5 N avec ±0,7 N de frottement. Refus au-delà de 95 % du nominal prévu, ou de 80 ms de retard annoncé. Ces valeurs sont des hypothèses d’étude. Le modèle ne connaît pas la position réelle de la vitre pour décider.
- À 50 Hz, le contrôleur vérifie les mesures retardées. Une perte de signal, un courant au-delà de 95 % du nominal, une estimation supérieure à 4,2 N ou un contact de plus de 0,55 N avant la phase lente déclenchent un retrait. Dix mesures sous 0,3 N en fin de course ou pendant le balayage indiquent une perte de contact. L’essai de télémétrie coupe le signal du nouveau geste à 6,16 s. Sa référence correspond au geste initial sans panne.
- À 338 g avec une vitre avancée de 3 mm, le pic baisse de 5,99 à 3,08 N. Le geste à 500 g est écarté avant départ. La simulation impose le maintien de la pose nominale lors d’un défaut et une correction de −15 mm. Elle ne modélise ni freinage d’urgence, ni défaillance de l’actionneur, ni chute du socle. Un retrait calculé ne prouve pas la sécurité du matériel.
- Le CSV indique les efforts en N et les rapports au nominal sur J3 à J5. Les phases 0 à 4 désignent l’approche, la recherche, le balayage, le dégagement et le retrait sur défaut. Les cases vides signalent une mesure indisponible ou une phase non exécutée.

[Objets V02 et V03](../nano-domestic.html#objets) · 8 gabarits et 4 conditions chacun. Les masses et formes sont des exemples modifiables dans `domestic.py`. La largeur utile est contrôlée avec 2 mm de jeu. Le mug de 82 mm ne passe pas entre les doigts. Pour chaque objet admissible, le solveur de contact MuJoCo laisse libres les trois translations et les trois rotations. La pince commence déjà autour de l’objet et suit un mouvement prescrit. Les collisions concernent les patins, la table et l’objet. La paume, le reste du bras et l’anse de la tasse sont exclus.

La position de l’objet sert à calculer la référence et les images par lancer de rayons. La décision utilise seulement les mesures de J7 et le suivi couleur de V02. La levée précède une translation de 100 mm en 1 s et un maintien de 0,6 s. Sur 28 prises lancées, 19 transports sont réussis, 5 levées échouent et 4 levées de la télécommande grise restent sans confirmation. Les critères géométriques sont vérifiés tous les 100 ms. Le résultat ne mesure ni la fragilité des objets, ni la qualité de dépose, ni un taux de réussite en conditions réelles.

Depuis `robot/` avec Chrome, Node.js, playwright-core et uv, contrôler les données puis les deux pages. Ajouter `--write` à la commande Python pour mettre à jour les enregistrements.

```sh
uv run --no-project mujoco/domestic.py
node mujoco/test_domestic.cjs
node mujoco/test_control.cjs
```

## Comparaison des prises améliorées

Dans [Approche et objets](../nano-domestic.html#objets), les boutons rejouent les mêmes 28 prises et 4 refus de gabarit pour chaque configuration. Le critère de réussite et la commande de fermeture de J7 sont inchangés. Le mug de 82 mm ne passe toujours pas. Les trois améliorations sont simulées, sans modification de la nomenclature.

| Configuration | Transports réussis sur 28 | Observation |
|---|---:|---|
| Référence | 19 | Cinq prises perdues et quatre levées sans confirmation |
| Recentrage seul | 21 | La bouteille et la tasse passent à +8 mm |
| Patins seuls | 22 | À +8 mm, la bouteille tombe après la confirmation |
| Contours seuls | 23 | Quatre transports de la télécommande |
| Les trois | 27 | La bouteille glisse encore à faible adhérence |

**Recentrage.** Pour un cylindre vertical de hauteur connue, la caméra observe le gabarit coloré 40 mm avant la prise. Elle compare les pixels à une bibliothèque de silhouettes calculées tous les millimètres, avec une tolérance de ±3 mm sur le diamètre. Une estimation ambiguë ou hors de ±10 mm bloque la prise. La translation mesurée place la pince avant fermeture. La position réelle de l’objet reste réservée à la simulation physique et à l’évaluation. L’insertion et ses collisions ne sont pas simulées.

**Patins.** Le coefficient de frottement des deux contacts est doublé et plafonné à 1. Les dimensions, la table et l’objet gardent leurs paramètres. Sur les quinze essais complémentaires à faible adhérence, les premiers gains testés permettant le transport sont ×1,5 pour la briquette, ×2 pour la tasse et ×3 pour la bouteille. Le facteur ×2 a été retenu comme hypothèse comparative. Les essais ne prédisent pas les propriétés d’un matériau réel.

**Contours.** Si la vue initiale d’une boîte ne donne aucune cible colorée, la prise est placée à 26 mm du bout, sans dépasser le centre. La caméra recherche deux bords longitudinaux et une extrémité visible. Les deux bords longs seuls laissaient passer un glissement. La décision exige un suivi cohérent sur les onze images de la levée, avec une dérive d’au plus quatre pixels. La méthode suppose un objet gris plus sombre que le fond. Une occultation ou un fond complexe restent à tester.

**Vérifications.** Sur 24 prises cylindriques avec une erreur de diamètre de ±2 mm et des positions de −8,5 à +7,3 mm hors de la grille, l’erreur maximale de recentrage vaut 0,6 mm. Les essais en gris couvrent quatre tons et trois positions. Les douze glissements sont refusés. Neuf des douze levées stables sont confirmées. Les trois autres ont le contraste le plus faible. Les essais réutilisent des géométries simples et ne fournissent aucune probabilité de réussite sur matériel.

Depuis `robot/`, avec les outils indiqués plus haut, régénérer les données domestiques avant les variantes si le modèle change. Sans `--write`, les commandes contrôlent les résultats enregistrés, y compris les 32 cas de référence.

```sh
uv run --no-project mujoco/domestic.py
uv run --no-project mujoco/grip_trials.py
node mujoco/test_domestic.cjs
```

## Prises spéciales avec V01, V02 et V03

### Référence V02 et V03

[Relecture et CSV](../nano-special.html) · 18 scénarios dont trois refus géométriques, puis 18 variantes sur une seconde graine de bruit d’image. Le modèle de J7 et l’estimation d’effort sont partagés avec les prises domestiques. La paume suit un mouvement imposé. L’objet est libre. Les patins sont déjà en position. Le bras, l’insertion et la dépose ne sont pas simulés ici.

- [Anses](../nano-special.html#anses) · Un doigt dans la boucle, un à l’extérieur. La tasse de 150 g passe. Sur la prise haute du mug de 400 g, V02 dérive de 2,9 pixels. Le seuil initial de 4 pixels autorise une levée de 23,5 mm. Le seuil exploratoire de 2 pixels bloque ce cas. Sur six autres masses avec la même géométrie, il laisse encore partir le mug de 175 g à 25,2 mm. Le contenu est une masse fixe.
- [Transparence](../nano-special.html#verre) · Deux lancers de rayons, avec et sans le cylindre. Le mélange simule l’atténuation du fond, sans réfraction. Le suivi travaille uniquement sur les pixels. Le flacon de 300 g sans contraste exploitable monte de 29,9 mm mais la commande refuse le transport. Le contraste renforcé ou la bande colorée permettent le départ. La bande ne sauve pas une prise glissante.
- [Linge](../nano-special.html#linge) · Bande de 72 mm de large, 5 à 12 segments articulés, bord qui dépasse de 24 mm. Les axes de flexion sont parallèles. La pince lève le bord, recule de 100 mm et monte à 150–210 mm. Chaussette, lavette et t-shirt quittent la table dans la tolérance. La serviette et le tissu glissant restent tenus avec 6,9 et 6,4 mm de glissement. Le modèle ne représente ni l’étirement, ni tous les plis d’une étoffe.

**Décision à 1 s.** Après la fermeture, la pince monte de 30 mm en 0,6 s et se stabilise. V03 doit détecter le contact aux quatre derniers relevés à 10 Hz. V02 doit suivre le même type de repère sans interruption avec une dérive maximale de 4 pixels, ramenée à 2 pour les anses. Le juge utilise séparément les contacts et les positions de MuJoCo. Il exige une levée d’au moins 27 mm sur les quatre relevés, les deux contacts et un écart maximal de 5 mm en translation et 3 mm en hauteur pendant le trajet. Le point bas doit rester à 5 mm ou plus du plan de travail sur les cinq derniers relevés, sans contact avec la table. Inclinaison maximale des récipients de 12°. Ces critères sont expérimentaux. Les variantes sont des points de comparaison, sans estimation de fiabilité en conditions réelles.

### Contrôle de la levée et du transport par V01

Le [comparatif](../nano-special.html) utilise les mêmes conditions initiales et la même commande de J7. La position et le contact réels du modèle servent à évaluer les résultats. Le contrôle reçoit les mesures simulées de V02 et V03, les consignes et les images couleur et profondeur de V01. Aucun poids réel ni capteur supplémentaire.

**Vue de scène.** Caméra fixe sur l’intrados de S3 à 135°, axe à −45°, hauteur 1 140 mm, table à 750 mm. La cible se trouve à 645,81 mm de l’axe du robot ou à 566 mm pour le bord du linge. La pince est horizontale, tournée pour pincer le tissu par-dessus et par-dessous. Le recadrage de 192 × 240 pixels correspond à une focale simulée de 450 pixels, dans les champs de profondeur de 90 × 65° et de couleur de 86 × 55°. Le rendu utilise les intersections de rayons avec les patins, la surface de travail et l’objet. Bruit gaussien de 1,5 mm et perte de 8 % des pixels de profondeur par hypothèse. Les objets ont des couleurs distinctes. Ni le bras complet ni les mouvements de S3 ne sont représentés.

**Décision à 10 Hz.** Sur l’anse, V01 suit le bas du corps coloré du mug. Sur le verre, seule la bande opaque renvoie une profondeur exploitable dans ce modèle. Sur le tissu, V01 suit les côtés du bord supérieur, en excluant les patins. Après accord de V02 et V03, la levée médiane des quatre derniers relevés V01 doit atteindre 27 mm. Le mode strict exige les quatre mesures. Le repli autorise le duo seul sur le verre déclaré sans bande dès le départ. Une perte de V01 en cours de transport ne déclenche jamais ce repli.

**Trajet.** Deux écarts consécutifs de translation de 4 mm ou plus, deux pertes du repère de paume, deux pertes de contact V03 ou deux mesures V01 manquantes pendant le contrôle à trois suspendent la consigne. Le jumeau maintient la position demandée pendant 600 ms. La coupure de chaque capteur est testée avant le départ et à 1,3 s sur la tasse. Les trois premiers essais refusent le départ. Les trois suivants suspendent la commande à 1,4 s après 35,2 mm. La cadence et la suspension instantanée sont des hypothèses. Le freinage avec inertie et la récupération restent à modéliser.

**Résultats.** Cinq transports sur quinze avec les trois capteurs obligatoires. Deux autres aboutissent avec le repli sur le verre. La serviette et le tissu glissant déclenchent un arrêt à 97,2 et 35,2 mm, après dépassement des 5 mm de glissement. Ces arrêts ne sont pas des réussites. Dans les variantes, le mug de 175 g est refusé avec une levée estimée de 24,7 mm à une seconde pour 25,2 mm dans MuJoCo. La bande de 350 g déclenche aussi un arrêt à 97,2 mm. Les seuils ont été choisis lors de ces essais. Il faudra les vérifier sur d’autres scènes.

Depuis `robot/`, utiliser `--write` sur les deux commandes Python dans cet ordre pour reconstruire les données. Sans cette option, elles vérifient les traces enregistrées.

```sh
uv run --no-project mujoco/special.py
uv run --no-project mujoco/fused.py
node mujoco/test_special.cjs
```

## Reprise automatique après une prise interrompue

La [relecture](../nano-recovery.html) montre les 37 gestes interrompus et les résultats des 56 scénarios. La politique de départ exige V01, V02 et V03. Les critères physiques de transport restent ceux des prises spéciales. Le modèle garde le même état MuJoCo, y compris les déformations, les positions et les vitesses des objets. Seules les commandes de paume et de J7 changent.

- La pince revient au point de dépose et descend. Si le contact des patins est perdu, seule une anse déjà en appui avec une inclinaison sous 20° autorise une descente verticale sur place.
- Avant chaque ouverture, trois relevés à 10 Hz doivent confirmer le contact avec la table. Le corps de référence doit se déplacer à moins de 10 mm/s et tourner à moins de 0,12 rad/s. Un récipient doit être à moins de 3° de la verticale et à moins de 2 mm de sa hauteur de repos. Pour le linge, le modèle vérifie notamment l’appui de deux segments et une flexion sous 45°. Lors d’un essai exploratoire, le simple contact d’une partie du linge avec la table laissait repartir un tissu mal posé qui tombait ensuite. Le contrôle renforcé bloque ces reprises.
- Une fois la pince ouverte, le contrôleur vérifie à nouveau l’appui. Sur une anse, il utilise le centre nominal connu et le décalage du corps observé par V01 depuis la première prise quand la référence est disponible. Un décalage estimé supérieur à 6 mm bloque le geste. Il alterne prise centrée et prise haute. Le test modélise le retour des signaux temporaires après la dépose. Une absence persistante interdit la reprise.
- Une seule nouvelle levée de 30 mm est autorisée. Avec l’accord des trois capteurs, le trajet de 100 mm dure 1,8 s et le maintien final 0,6 s. La mesure de translation repart de la position de l’objet au second serrage. Une seconde levée refusée déclenche une dernière dépose, sans troisième essai.

| Série | Cas | Réussis directement | Récupérés |
|---|---:|---:|---:|
| Objets et variantes | 36 | 10 | 0 |
| Coupures temporaires sur la tasse | 6 | 0 | 6 |
| Coupures persistantes | 3 | 0 | 0 |
| Tasse de 150 g décalée selon X | 11 | 6 | 3 |

Les reprises de la tasse aboutissent pour les décalages de +9, +10 et +12 mm. À +7 mm, la tasse est trop inclinée. À +8 mm, le second serrage échoue. Ces points discrets ne définissent pas une plage de fonctionnement. Les échecs du mug lourd, du verre sans profondeur et du linge instable restent ouverts. Trois gabarits des 36 cas initiaux sont écartés avant fermeture. Cette série choisie pour provoquer des défauts ne mesure pas un taux de réussite en appartement.

**Limites.** La dépose dépend des contacts et vitesses fournis par MuJoCo. La position cible est connue. La simulation ne mesure pas la capacité à localiser un objet inconnu, les collisions du bras complet ni le freinage réel. Les journaux CSV indiquent les mesures absentes par des champs vides. Les commandes suivantes vérifient les résultats après les essais de fusion. Ajouter `--write` à la commande Python pour les régénérer.

```sh
uv run --no-project mujoco/recovery.py
node mujoco/test_recovery.cjs
```

## Profils de pince

[Comparer les faces et le levier](../nano-profiles.html). Même table, mêmes trajectoires et critères que le geste complet, avec un décalage d’entrée de 2 mm. Les 36 résultats de référence et les six pics sont vérifiés contre `motion-data.js`. Les capteurs restent simulés.

- Le plan est le témoin. Les quatre variantes conservent les trois premières sections de chaque doigt. Le profil plat garde la cible à 145 mm. Les trois profils courts la placent à 123 mm et avancent le poignet de 22 mm. Les faces planes en coupe ont une longueur de 20 mm. La section transversale est une superellipse d’exposant 5. Les profils courts plat, pincé et incliné ont des jeux centraux de 6,8, 3,6 et 6,8 mm. La face mobile descend de 0, 2,4 et 1,6 mm sur les 20 mm. Les masses et inerties sont conservées pour comparer les formes. La caméra ne change pas de place dans la paume. L’estimateur V03 remplace le levier de 60,5 mm par 38,5 mm sur les profils courts.
- Pour chaque profil, 36 cas centrés dont trois hors gabarit et 32 décalages sur huit cas. Les erreurs X et Z de la scène valent ±2 mm autour de l’entrée de référence. X positif avance la pince. Z positif monte la pince pour le linge ou la décale latéralement pour les récipients. Les dix grandes anses centrées et les douze essais décalés correspondants sont également testés avec J7 limité à 0,24 N·m jusqu’à 60 ms après le début de la levée, puis retour au plafond initial sur 120 ms. Cette commande supplémentaire a été choisie après observation du pic de J5 au serrage. Elle ne reçoit pas la masse.
- 450 cas comparés, dont 15 refus de gabarit. Les 30 essais de contrôle ajoutent les profils courts plat et incliné, le serrage progressif, les masses de 400, 525 et 650 g et cinq poses par masse. On reprend le mug centré puis les quatre combinaisons de signes à ±2 mm simultanément en X et Z. La graine des images passe à 811. La masse de 525 g et les diagonales ne servent pas à choisir les profils. Le CSV contient aussi ces contrôles.
- À X +2 mm et Z −2 mm, les six contrôles en diagonale correspondants s’arrêtent sur le corps du mug, 80 ms avant la fermeture. Le segment `palm1` est la racine du doigt fixe entre 85 et 100 mm de J5. Ce contact apparaît pour les deux variantes compactes contrôlées et les trois masses.
- Les limites du geste complet persistent. Le contrôle de couple est effectué après le mouvement imposé. L’appui et le centre de masse réel peuvent différer. Une prise plus proche réduit l’ouverture utile et la distance optique. Ni la mise au point de V02 ni les collisions de la paume ne sont évaluées. Les résultats servent à comparer les prototypes.

Depuis `robot/`, la première commande compare le calcul au fichier livré. Ajouter `--write` pour le régénérer. La seconde utilise Chrome et playwright-core.

```sh
uv run --no-project mujoco/profiles.py
node mujoco/test_profiles.cjs
```

## Geste complet

[Relecture des 36 cas](../nano-motion.html) · Trois positions par cas. L’essai part à 90 mm de la prise, après positionnement du socle. Le contrôle de gabarit écarte trois cas par position. Les 99 trajectoires restantes reprennent les conditions de `adaptive.py`. Les décalages de 0, 2 et 3 mm déplacent la paume selon −Z de la scène, vers le bas pour le linge ou latéralement pour les récipients. Les angles, les points de prise et les seuils restent identiques entre ces trois essais.

- Les sections de `sculpted_finger` et le pivot J7 de `gen_capteurs.py` remplacent les deux patins. Huit enveloppes convexes par doigt. Contrôle géométrique toutes les millisecondes avant fermeture, puis contacts dynamiques avec frottement et contrôle V01, V02 et V03. La mesure V03 utilise la hauteur du pivot du modèle actif. Le premier contact anticipé ou un choc doigt-table interrompt la simulation.
- J1 et J2 restent à zéro. Le bras vise horizontalement la cible à 566 mm pour le linge et à 585 mm pour les récipients, table à 750 mm. V01 suit le déplacement du socle. Le roulis J6 de 30° sur la grande anse correspond à 90° d’orientation de la scène moins 60° d’inclinaison locale. La cinématique inverse retient la solution à coude négatif. La position du poignet est vérifiée par cinématique directe. Le modèle garde 120 g pour la pince dont 35 g mobiles.
- Les forces et moments de contact ramenés au poignet sont moyennés sur 10 ms. MuJoCo calcule les couples nécessaires avec les inerties de `nano-motors.xml` sans ajouter une seconde fois la charge. Comparaison toutes les 10 ms aux courses de référence, au nominal et à la courbe de vitesse de `forward.py`. Un dépassement élimine le geste du bilan. La trajectoire imposée continue pour le diagnostic. Les courbes et le CSV conservent les pics par axe, le premier dépassement et les points à 100 ms. La projection liée à la paume utilise l’image à 100 ms la plus proche ou celle du choc.
- Sans décalage, 23 contacts précoces et aucun transport validé. À 2 mm, la chaussette et la lavette passent. À 3 mm, la chaussette dépasse le nominal de J5 au serrage. Le mug de 650 g demande environ 1,05 N·m en maintien contre 0,981 N·m au nominal. Le modèle ne simule ni la saturation en boucle fermée, ni la paume et les collisions des autres segments, ni le trajet depuis le rangement. Les trois décalages sont exploratoires. Les 33 gestes ne sont pas indépendants.

Depuis `robot/`, la première commande recalcule et compare au fichier livré. Ajouter `--write` pour le régénérer. La seconde vérifie la relecture et l’export avec Chrome et playwright-core.

```sh
uv run --no-project mujoco/motion.py
node mujoco/test_motion.cjs
```

## Prise par objet

Le [comparatif](../nano-adaptive.html) reprend les 36 essais avec V01 obligatoire et sans seconde tentative. Il compare le premier geste à la référence de `recovery-data.js`. Les deux prises initiales du mug sec de 400 g aboutissent au même réglage. Elles ne constituent donc pas deux validations indépendantes. Les cas sans changement de stratégie réutilisent la trace de référence.

| Famille | Gestes hors exclusions | Référence | Prise adaptée |
|---|---:|---:|---:|
| Anses | 11 | 1 | 11 |
| Linge | 11 | 8 | 10 |
| Verre | 11 | 1 | 1 |

**Anses.** Dès 28 mm de profondeur libre et 44 mm de hauteur libre, le poignet tourne de −60° autour de X dans le repère local de la pince. Le coin supérieur du patin fixe se trouve 1 mm sous la traverse, avec 4 mm de jeu latéral. La caméra V02 tourne avec le poignet. Sur le mug de 400 g, le suivi médian des points visibles par V01 déclenche un arrêt. Suivre la face avant du corps par le cinquième centile des distances projetées sur X ramène l’écart maximal mesuré de 4,28 à 0,89 mm. La mesure verticale reste inchangée. Au-delà de 30,5 mm de levée médiane sur les quatre derniers relevés, la limite de fermeture J7 passe progressivement de 0,48 à 0,28 N·m en 250 ms. Cela réduit la remontée du mug de 175 g. Le contrôle ne reçoit ni la masse ni le frottement.

**Linge.** Pour un débord de 24 mm, la pointe à 166,5 mm dépasserait le bord de table à 159 mm avec le geste de référence. Le recul de 9 mm laisse 1,5 mm de garde projetée. La levée finale est au moins égale à la longueur dépliée du modèle moins 20 mm. La serviette de 500 g passe de 210 à 220 mm et garde 10,19 mm au minimum sur les cinq derniers relevés. V02 refuse toujours le tissu glissant.

**Sensibilité.** Les 30 essais supplémentaires utilisent une autre graine de bruit et font varier un paramètre à la fois. Dix-huit transports aboutissent. Les écarts de hauteur sortent de la tolérance pour le grand mug à 150 et 200 g ainsi que pour celui de 650 g avec un roulis de −63° ou un jeu supérieur de 2 mm. Un décalage de 2 mm vers la table bloque le geste du linge. Les paramètres ont été ajustés sur les essais principaux. Ces résultats ne donnent pas une probabilité de réussite en appartement.

**Limites.** La famille et les dimensions sont connues. Les poses sont imposées avant le serrage. Le contrôle de garde échantillonne les sections du doigt fixe de `gen_capteurs.py` dans la pose initiale. La dynamique utilise les deux patins simplifiés. Le modèle ne vérifie ni l’entrée dans l’anse, ni le volume complet du doigt mobile, ni les couples J1 à J6, ni le mouvement d’un liquide. La stratégie reste séparée de la boucle de reprise.

Depuis `robot/`, les commandes suivantes vérifient les données et le comparatif hors ligne. Ajouter `--write` à la commande Python pour reconstruire les traces.

```sh
uv run --no-project mujoco/adaptive.py
node mujoco/test_adaptive.cjs
```

## Vérification des scénarios

Le [rapport interactif](validation.html) regroupe les 16 trajets et les 5 poses manuelles intégrés au site. Les positions ajoutées dans le stockage local d’un autre navigateur ne sont pas incluses. Le CSV du rapport reprend les 96 sélections de trajet et les 15 calculs statiques. Les 160 intégrations distinctes sont dans [tracking.csv](tracking.csv).

- Les deux cadences et les cinq charges, de 0 à 1 kg, sont comparées sur chaque trajectoire. Les seuils de vitesse et couple proviennent de la dynamique inverse. La saturation correspond à un écrêtage de la commande de couple en dynamique directe. La marge de stabilité repose sur les positions simulées à chaque image enregistrée. Elle est statique, avec 10,8 kg de lest, des ensembles de 480 g à J1, J2 et J3, de 300 g à J4 et un châssis de 650 × 270 mm. La charge varie avec les phases de prise et dépose.
- Les distances utilisent les triangles de la vue 3D et python-fcl. À 500 g et à cadence adaptée, on contrôle les 1 251 positions de la table de côté, les 1 001 positions de chacun des trajets de la vitre et du lave-vaisselle et les 701 positions de chacune des trois postures du linge. Pour les autres gestes, on contrôle une image sur sept. Les cinq poses fixes sont contrôlées directement. Les intervalles entre deux images restent inconnus. Le test ignore les marquages au sol, la rotation des roues et les interférences internes aux articulations voisines. Zéro indique une intersection ou un contact, sans mesure de pression. Le point le plus bas des maillages mobiles est comparé au sol.
- Les objets suivent la pince par hypothèse. Les écarts entre les doigts et les objets restent sous la résolution des traces. Le test entre objet et mobilier en transit exclut les 5 premiers millimètres au-dessus de chaque surface de contact, ainsi que la prise et la dépose elles-mêmes. Il ne valide ni le serrage, ni le glissement, ni la libération de l’objet.
- Sur les 16 gestes, les consignes vont de −105° à +90° pour J2, de −133,2° à +47,8° pour J4 et de −94,7° à +79,3° pour J5. Ces amplitudes respectent les courses de référence. Les zéros, les butées et le chemin des câbles restent à vérifier sur le montage Nano.
- À cadence adaptée, les 16 trajectoires passent le filtre moteur. La pose canapé opposée corrigée et sa trajectoire passent sous l’assise aux instants contrôlés. Les deux balayages au sol passent environ 0,3 mm sous le plan de référence. Le contact du doigt sur la vitre demande un modèle d’effort et un essai instrumenté. Les transferts et le déploiement depuis une posture commune restent à tester.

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

Les 16 trajets passent les deux cadences à 0, 250 et 500 g, soit 96 sélections sans blocage logiciel ni saturation simulée. À 750 g et 1 kg, le poignet sature dans plusieurs trajets (voir plus bas). Les 5 poses manuelles intégrées passent aussi ce contrôle angulaire. Le profil de référence reste inchangé. Sur les traces brutes, J1 atteint environ −180,046° pendant le geste des chaussures. L’arrondi à 0,1° accepte cette position. Il reste à conserver une réserve mesurée avant les butées physiques.

## Répartition du temps dans les gestes

- Le pliage dure toujours 14 s. La bascule occupe 4,60 s dans chaque sens, le mouvement du bras 2,40 s. Le bras reste rangé pendant la bascule.
- Les deux balayages à 150° commencent par une bascule de 3,50 s. Les phases de translation et de bascule accélèrent progressivement, gardent une vitesse de croisière puis freinent.
- La pince se ferme sur la serviette à 3,20 s. Nano la soulève jusqu’à 4,40 s et la sort du tambour à 7 s. La rotation se termine à 9,60 s. La pince libère le linge à 11,80 s et remonte jusqu’à 14 s.
- Pour les deux chaussures, la translation dure 6,12 s chacune. Les prises ont lieu à 1,12 et 18,12 s et les déposes à 9,88 et 26,88 s. Le retour à vide prend 6 s. Nano finit de lever l’objet avant de rouler et s’arrête avant de le descendre.

## Gestes repris à moteurs constants

- Table vers comptoir (retirée du simulateur). La pince descend verticalement sur un verre à 66 cm de l’axe du bras, coude en haut. À 64 cm, J4 dépassait +50° avec le verre porté à 1 m. À 66 cm, J4 reste entre +7° et +47° et J5 entre +55° et +70°. Le socle roule de 1 m vers le comptoir.
- [Évier vers lave-vaisselle](../nano-s.html#lave-vaisselle). Le socle est placé en biais à 30° entre l’évier et la porte ouverte. Les roues compensent la réaction du bras. Le calcul vérifie les deux coordonnées du socle sur chaque position enregistrée, sans les réinitialiser. Le cap est constant par construction. La prise du mug retourné se termine à 3,4 s. De 5,4 à 10,8 s, seul J2 tourne de −30° à −90°. Le bas du mug passe à 9,5 cm au-dessus du plan de travail. J1 et le bras prennent ensuite le relais pour atteindre le panier à 24 cm du sol. Le mug est relâché à 16,3 s. Ces temps sont ceux de la cadence initiale.
- [Débarrasser la table](../nano-s.html#n2-desk). La trajectoire suppose le mug tenu debout à 3,4 s. Les [essais de prise par l’anse](../nano-special.html#anses) vérifient séparément cette hypothèse. À 5,4 s, le fond du mug atteint 99,5 cm. Le socle roule sur 2,40 m en 14 s, à cap constant de −90°. J2 reste à +90°. Nano descend le mug dans l’évier, ouvre la pince à 21,4 s puis la retire. Ces temps correspondent à la cadence initiale. À 500 g et à cadence adaptée, la marge statique minimale est de 42,8 mm avec 10,8 kg de lest. Sur les 1 251 positions contrôlées, le jeu minimal entre les doigts et les meubles est de 59,1 mm. Au relâchement, le fond du mug descend de 0,41 mm sous le plan de la cuve dans la trace motorisée. Le modèle conserve cet écart de suivi et ne calcule pas la réaction de la cuve.
- [Lave-linge vers bac](../nano-s.html#linge). Les roues compensent la réaction du bras, comme pour le lave-vaisselle. J1 reste à −180°. Une fois la serviette dégagée du hublot, J2 pivote de 50° pendant que le bras s’allonge vers le bac. En S retourné, la porte et le bac sont inversés. La consigne de J5 atteint −94,74° à l’approche pour une butée de −95°. Le modèle suppose un pli accessible et ignore les accrochages du tissu.
- [Chaussures](../nano-s.html#chaussures), posture S déployé, calculée dans l’étude. Le simulateur montre la posture de côté. Le socle est déjà à 75° et J2 à −105°. La pince reste orientée vers le bas. Les emplacements de prise et de dépose et la translation de 80 cm sont conservés.
- Les deux trajets opposés sous le canapé adoptent un départ en biais. Les anciens codes restent dans l’étude de dimensionnement historique. Le simulateur ne modifie pas les poses personnelles sauvegardées dans le navigateur.

## Lecture

Le panneau **Efforts moteurs** est toujours affiché sous la stabilité statique, au pliage et dans les scénarios. Choisir la cadence initiale ou adaptée, puis la charge en pince : 0, 250, 500, 750 g ou 1 kg. Une alerte rouge nomme le moteur qui dépasse son couple nominal. En mode Trajet imposé, une ligne sélectionne la courbe d’un axe. Le bouton du pic arrête le mouvement à l’instant le plus contraignant. En mode Trajet imposé, la ligne horizontale indique le seuil de 100 %. La commande ×2 ne change que la lecture à l’écran.

Chaque trajet est indépendant. La durée adaptée est multipliée par 2 pour le cycle, le canapé et la vitre, par 2,5 pour les transferts, la table et le lave-vaisselle. Le facteur s’applique à tout le trajet afin de préserver la synchronisation, y compris les pauses. Les scènes démarrent déjà orientées. Le passage entre deux scénarios reste à tester.

## Nettoyage de vitre

[Simuler le nettoyage de vitre](../nano-s.html#vitre). La fenêtre haussmannienne mesure 2,71 m avec son imposte. Le vitrage du battant gauche monte à 2,30 m du sol. En fin de montée, le verre est à 38 cm de l’axe du bras et à 5,5 cm de l’avant du socle. Nano approche la pince de 35 mm puis fait monter le doigt de 1 m jusqu’à 2,03 m, redescend et remonte. En bas de la course, le socle recule de 30 cm pour que le coude ne se replie pas trop. Il revient contre la vitre pour monter. Au-dessus de 1,30 m, le poignet relève la pince jusqu’à 55° pour gagner de la hauteur. La limite vient de J3 : plus haut, l’épaule sortirait de sa course. Les 27 derniers centimètres du vitrage du battant et l’imposte restent hors de portée. Le cycle complet dure 20 s, ou 40 s à cadence adaptée. Jusqu’à 500 g, J5 monte à 87 % de son couple. À 750 g, le poignet sature et le doigt décroche de 22 cm. Les points matérialisent la ligne visée par le doigt. Le modèle exclut la raclette, les efforts de contact, les frottements et la qualité du nettoyage.

À 500 g et à cadence adaptée, les 1 001 positions enregistrées donnent un jeu minimal de 28 mm entre le socle et le panneau bas. Le contrôle distingue le contact prévu avec le verre des autres surfaces de la fenêtre, dont la crémone et les moulures. Les toits en arrière-plan et le parquet sont décoratifs.

## Mes poses

Les codes N2 enregistrent la consigne à atteindre. Le trajet pour y arriver et le retour sont reconstitués. Le bouton **Simuler** relance le mouvement depuis le départ. **Pose N2** rejoint le milieu du cycle, en pause sur la cible entre 42 % et 58 % du trajet. **Manuel** reprend la consigne de l’instant affiché. Les quatre poses fixes de l’étude de dimensionnement restent inchangées.

- [Table · origine](../nano-s.html#manuel) · `N2/desk/0/47.8/39.4/-24.6/75.2/0/0/108/-26/-88`. Cette pose reste accessible en commande manuelle. Le doigt passe à 0,36 mm au-dessus du plateau.
- [Canapé · De côté](../nano-s.html#n2-side) · `N2/sofa/-180/90/-25/30.3/-21.1/-180/0/51/138/90`. Le grand côté du socle reste parallèle à l’assise. J1 est déjà abaissé à −180° et J2 oriente la dernière section à +90°. Les roues Mecanum déplacent le socle latéralement de 600 mm, de −549 à +51 mm sur la commande d’avance du repère de la pièce. La pince part à l’extérieur du canapé et pénètre de 55,7 cm sous l’assise. La transition depuis la posture verticale reste à vérifier.
- Canapé · Opposé (retirée du simulateur) · `N2/sofa/-180/-105/-28/36.4/-24.2/-180/0/29/685/-105`. J1 est abaissé à −180°. Le socle et J2 restent à −105° pour conserver le bras perpendiculaire au bord. La translation de 36 cm porte la pince à 59,2 cm sous le canapé.
- Canapé · Recul de 35 mm (retirée du simulateur) · `N2/sofa/-180/-105/-28/36.4/-24.2/-180/0/-6/685/-105`. Les angles restent identiques. Le socle recule de 35 mm par rapport à la variante opposée. La pince atteint 55,7 cm.

Pour la pose de côté, à 500 g et à cadence adaptée, les 101 échantillons de la simulation motorisée donnent au minimum 10,4 mm entre le bras et l’assise et 9,4 mm entre la pince et le sol. La marge statique minimale sur les 701 positions simulées est de 38,4 mm avec le modèle moteur, le S imprimé standard et 10,8 kg de lest. Elle mesure la distance entre la projection du centre de gravité et le bord des appuis. Elle exclut les accélérations, les efforts de contact et le glissement des roues.

À 500 g et à cadence adaptée, les 101 positions de chaque approche opposée donnent un jeu minimal de 8,45 mm avec l’assise, ou 16,49 mm avec recul. L’avant-bras reste à 8,40 mm du sol. MuJoCo ne modélise pas la réaction du mobilier. Ces distances échantillonnées ne garantissent ni le passage réel ni la pression de nettoyage.

## Moteurs actifs · Dynamique directe

Ouvrir [le cas des chaussures](../nano-s.html#moteurs). La lecture démarre en pause au pic d’écart de la cadence initiale. La croix orange montre la cible et le point noir la position obtenue. Changer de cadence au même instant du scénario pour observer la différence. Le bouton du pic rejoint le maximum de la configuration affichée. Les 16 trajets, les 5 charges et les 2 cadences donnent 160 simulations.

### Résultats à 500 g

Les valeurs sont les distances 3D maximales entre la cible et le point situé 145 mm après le poignet, dans le repère du sol. L'erreur de déplacement du socle est donc incluse. Ces valeurs sont des prédictions de modèle.

| Cas | Durée initiale | Écart maximal | Durée adaptée | Écart maximal |
|---|---:|---:|---:|---:|
| Pliage complet | 14 s | 2,66 mm | 28 s | 0,69 mm |
| Canapé à ±150° | 14 s | 2,80 mm | 28 s | 0,73 mm |
| Chaussures, S retourné | 28 s | 3,34 mm | 70 s | 0,52 mm |
| Linge, S retourné | 14 s | 1,65 mm | 35 s | 0,26 mm |
| Chaussures, de côté | 28 s | 2,55 mm | 70 s | 0,41 mm |
| Linge, de côté | 14 s | 1,73 mm | 35 s | 0,27 mm |
| Vitre | 20 s | 1,62 mm | 40 s | 0,41 mm |
| Lave-vaisselle | 20 s | 1,88 mm | 50 s | 0,30 mm |
| Linge, S déployé | 14 s | 1,65 mm | 35 s | 0,26 mm |
| Chaussures, S déployé | 28 s | 2,62 mm | 70 s | 0,42 mm |
| Table vers comptoir | 17 s | 3,35 mm | 42,5 s | 0,52 mm |
| Table de côté | 25 s | 2,37 mm | 62,5 s | 0,41 mm |
| Canapé de côté N2 | 14 s | 1,40 mm | 28 s | 0,36 mm |
| Canapé opposé N2 corrigé et variante avec recul | 14 s | 0,81 mm | 28 s | 0,21 mm |

Ces valeurs utilisent les masses du plan : S imprimé au trancheur + 15 % (S1 835 g, S2 511 g, S3 576 g), J1 à J4 en ST-3200-C001, 480 g avec réducteur 3:1 à J1, J2 et J3, 300 g à J4 en prise directe, 10,8 kg de lest, 21,61 kg à vide.

### Au-delà de 500 g

Les charges de 750 g et 1 kg montrent où Nano cède. Le poignet J5, un ST-3215 de 0,98 N·m, sature le premier. À 750 g, il reste limité pendant la montée de la vitre (227 mm d’écart) et des trois poses canapé N2 (83 à 86 mm), et 4 s pendant le pliage (287 mm). À 1 kg, J1 sature aussi sous le canapé et le bras décroche de 216 à 304 mm. Le transfert vers le comptoir, le linge et les chaussures restent sous 4,4 mm jusqu’à 1 kg. J2 et J3 ne saturent dans aucun essai.

Sur le trajet de la table à l’évier, à 1 kg, J1 sature pendant 0,66 s à cadence initiale. L’écart atteint 5,08 mm. À cadence adaptée, il reste sous 0,66 mm sans saturation.

Dans le lave-vaisselle, à cadence adaptée, J1 atteint 89 % du nominal à 500 g et 99 % à 750 g. La marge statique minimale passe de 30,1 à 22,4 mm avec 10,8 kg de lest. À 1 kg, J1 puis J5 saturent. L’écart atteint 635 mm et le mug manque le panier. Après la perte de suivi, les positions ne tiennent pas compte des contacts avec le mobilier.

[Résultats complets en CSV](tracking.csv). La colonne de limitation donne, pour chaque actionneur, le temps cumulé durant lequel le régulateur demandait plus que le couple disponible. Les quatre roues sont calculées séparément. La vue 3D affiche le maximum des quatre par colonne.

### Calcul

- Le [modèle motorisé](nano-motors.xml) est construit à partir du MJCF réduit. Sept charnières et deux translations représentent Nano. Quatre actionneurs de couple agissent sur les translations via des transmissions linéaires MuJoCo, avec la matrice XLeRobot et le rayon des roues de 48 mm. Chaque ligne donne une position angulaire équivalente de roue. Sa transposée transforme les couples en forces. Le cap est constant, sans roulis, tangage, glissement ni perte de contact.
- Une seule initialisation de la position au début du scénario, départ au repos. À chaque pas de 2 ms, [mj_step1 et mj_step2](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html#mj-step1) encadrent la commande de couple. Le régulateur utilise les erreurs de position et de vitesse, avec une compensation idéale des termes de gravité et de vitesse. Les gains, les inerties réfléchies et la répartition des masses J6 et J7 sont des hypothèses explicites du [script](forward.py). Aucun recalage sur la cible pendant le mouvement.
- Le couple en sortie est limité au nominal et, dans le sens moteur, par une courbe linéaire entre blocage et vitesse à vide. Le freinage reste limité au nominal. Une vitesse peut dépasser momentanément la valeur à vide par inertie. Les réductions de J1 à J3 et leur rendement reprennent [l’étude Feetech](../nano-feetech.html). Cette commande idéale ne reproduit pas le firmware Feetech.
- La prise et la dépose commutent entre deux modèles de même structure. La charge, de masse choisie, est solidaire de la pince pendant le transport, avec la position de son centre de masse déduite du scénario. L’état mécanique est conservé. Les chocs, le glissement, les efforts de serrage et les prises manquées ne sont pas modélisés. Les objets affichés suivent le décalage de la pince. Les traces de nettoyage décrivent le parcours programmé.
- Le navigateur relit des positions absolues simulées, interpolées entre les mesures enregistrées tous les 20 ms de la chronologie initiale, soit 20, 40 ou 50 ms de temps physique. La résolution des positions enregistrées est de 0,1 mm pour les translations et 0,0001 rad pour les angles. L'écart est calculé avant cet arrondi. Le pas d’intégration est distinct de la cadence d’affichage.
- [Contrôles numériques](check_forward.py). À 1 ms au lieu de 2 ms, le pic du pliage initial passe de 2,66 à 2,69 mm, celui du linge de côté de 1,73 à 1,77 mm et celui des chaussures de côté de 2,55 à 2,57 mm. Un essai sans commande vérifie la dérive sous l’effet de la pesanteur. Ce contrôle vérifie la simulation, sans valider le matériel.

## Trajet imposé · Dynamique inverse

- [SO-101 de TheRobotStudio](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/Simulation/SO101/so101_old_calib.xml). La chaîne, les noms et les courses de référence proviennent du MJCF d’origine. Les axes et longueurs sont adaptés au repère de Nano. La bascule J1 s’ajoute à la chaîne. Le couple de J6 et le serrage de J7 sont exclus. Le poignet et la pince sont des masses équivalentes. Les amplitudes des trajectoires sont comparées aux courses d’origine sans supposer des zéros identiques. Les graphismes sont ceux du simulateur de référence.
- [XLeRobot à quatre roues](https://github.com/Vector-Wangel/XLeRobot/blob/7af6d56384391a04f5e9ec4978639eb59c0bf113/software/src/robots/xlerobot_mecanum/xlerobot.py). La matrice des roues est lue dans le code amont. Le calcul utilise un rayon de 48 mm et les demi-entraxe et demi-voie de 250 et 102 mm. Seule la vitesse absolue la plus élevée est affichée, sans inversion de signe électrique. Aucun modèle de contact ou d’adhérence.
- [MuJoCo](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html#mj-inverse). Le MJCF réduit représente les mouvements du socle sur deux axes et les cinq articulations étudiées. Les corps sont rigides, les inerties approchées par des parallélépipèdes centrés sur les centres de masse du simulateur. La géométrie du MJCF est schématique et sans collision. À lui seul, le XML ne contient ni trajectoire, ni actionneur piloté, ni charge en pince.
- Les différences finies utilisent un pas de 20 ms. Les points supplémentaires avant une dépose utilisent les dérivées interpolées. Le calcul inverse sépare la gravité, les termes inertiels et les contributions de la charge ponctuelle appliquée au centre de l’objet avec mj_applyFT. Au repos, le script recoupe chaque couple avec le modèle statique du site, à 10⁻⁷ N·m près avant quantification. Il ne teste pas la capacité du contrôleur à suivre les consignes.
- Pour chaque axe, la durée multiplie le temps par un facteur k, les vitesses sont divisées par k et les termes inertiels par k². Les contributions de la charge sont proportionnelles à sa masse. Les traces signées sont arrondies au millième de N·m et les vitesses au centième de tr/min. Le navigateur conserve l’échantillon précédent entre deux instants calculés.
- Seuils identiques à [l’étude Feetech](../nano-feetech.html). Réductions 3, 3, 3, 1, 1. Rendement de 90 % sur les trois premières. Vitesse disponible de J1 à J4 estimée à partir de la droite entre 38 tr/min à vide et 200 kgf·cm au blocage, sans crédit pour le freinage. Seuil de 45 tr/min à vide pour J5 et les roues. Les pics constituent un premier filtre. Les vibrations, l’échauffement, les frottements, les efforts de nettoyage et le basculement dynamique restent hors modèle.

## Reproduction

Pour vérifier sans rien modifier, `python3 banc/controles.py` lance tous les essais. Les commandes ci-dessous régénèrent les résultats publiés.

Depuis robot, utiliser Chrome, Node.js avec playwright-core accessible, curl et uv. La régénération charge les deux sources publiques épinglées après vérification de leur empreinte. Les tests de la page sont hors ligne.

```sh
uv run --no-project --python 3.12 mujoco/compute.py
uv run --no-project --python 3.12 mujoco/forward.py
uv run --no-project --python 3.12 mujoco/check_forward.py
uv run --no-project --python 3.12 mujoco/salon.py
audit_dir=$(mktemp -d)
node mujoco/audit.cjs "$audit_dir/meshes.json"
uv run --no-project --python 3.12 mujoco/clearance.py "$audit_dir/meshes.json" "$audit_dir/result.json"
node mujoco/test.cjs
node feetech/check.cjs
python3 feetech/package.py
```

Le code de la cinématique Mecanum est adapté de XLeRobot, Copyright 2024 The HuggingFace Inc. team. Les conventions SO-101 proviennent de TheRobotStudio. Licence Apache 2.0 reproduite dans [le simulateur](../nano-s.html) et [les sources du plan](../nano-bom.html#sources).
