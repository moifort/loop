# Nano · Socle mobile à quatre roues Mecanum

Nano reprend le [montage à quatre roues de XLeRobot](https://github.com/Vector-Wangel/XLeRobot/blob/main/docs/en/source/hardware/getting_started/assemble_mecanum.md). Le socle monobloc de **65 × 27 cm** garde la même emprise dans toutes les configurations. Les quatre roues sont ses seuls appuis. Aucun stabilisateur ni mécanisme latéral. L’épaule reste centrée et les deux segments du bras mesurent 380 et 340 mm. Les dimensions ci-dessous décrivent une étude d’implantation. La tenue en charge reste à mesurer.

[Suivi du prototype](nano-todo.html) · [Capteurs à vérifier](nano-todo.html#capteurs) · [Idées · Usages et produit](nano-todo.html#idees) · [Pour plus tard · AI Lab 07 à 11](nano-todo.html#suite-ia) · [Liste des tâches en Markdown](TODO.md) · [Rapport de simulation](mujoco/validation.html)

[Dossier de construction](prototype/README.md) · Tout pour acheter, imprimer, câbler, monter et essayer Nano S. Calculé, pas encore mesuré : le premier essai à faire est E3, avec un seul gros moteur.

[Coût du prototype, livré à Paris](cout/bom-prototype.xlsx) · 200 lignes, prix du 31 décembre 2026 : robot, coque et station de recharge, 8 567 € TTC, entre 7 100 et 10 800 tant que les ateliers n’ont pas répondu. Il remplace les prix du dossier de construction, qui datent du 26 décembre et gardent l’ancien pied. Refaire : `uv run --no-project --with xlsxwriter robot/cout/bom.py`.

[Coque à clipser](3d-builds/coque/README.md) · Dessinée le 31 décembre 2026, en filament transparent, sans vis. Elle demande un autre pied, retenu mais pas encore reporté dans le dossier de construction : deux équerres en acier S235 de 4 mm qui rentrent dans S1, deux goupilles de 12 × 100 mm et un `s1_4` fendu. Le pied fait 117 mm de large au lieu de 147. Le robot prend 0,6 kg. Tenue calculée, à faire vérifier avant de fabriquer. Depuis le 1er janvier 2027, le socle habillé fait 242 mm de large, au ras des roues, avec la prise et l’interrupteur à gauche. L’intérieur est resserré pour cela : c’est une proposition, les plans et les cotes ci-dessous restent ceux du robot nu.

[Banc d'essai](nano-banc.html) · Changer une masse, une longueur ou un couple et voir si Nano tient. La page réunit aussi les [exigences](nano-banc.html#exigences) et leur évolution, les [boucles d’amélioration](nano-banc.html#boucles), la relecture d’une modification 3D, l’état de tous les contrôles et l’audit des méthodes. [Mode d'emploi](banc/README.md).

## Nano AI Lab

[Exercice 1 · Atteindre une cible](nano-ai.html) permet de rejouer les essais MuJoCo avant et après apprentissage.

[Exercice 02 · Se déplacer](nano-ai-drive.html) permet de poser un départ et une cible dans une pièce vide de 5 × 5 m. Le réseau ajuste les quatre vitesses de roue selon la position et le cap. Les 48 trajets de référence sont testés sous MuJoCo. La page recalcule les trajets personnalisés en local avec les mêmes équations planes.

[03 · Perception](nano-ai-perception.html) simule le C1, les capteurs de proximité V06 et la caméra V01. Alterner entre la pièce, la carte perçue et les relevés de V05 et V06. Cliquer sur une vignette pour agrandir les échos du C1 ou lire la distance de chaque capteur de proximité. Lancer le trajet de la tasse ou ajouter un pied de chaise pendant un trajet libre. Le comparatif rejoue 20 approches latérales et exporte les résultats en CSV.

[591 essais de référence](nano-ai-perception.html#studies) · Neuf implantations de V05, six traversées d’un appartement de 52 m² et 576 approches d’une marche avec et sans V11. Cliquer sur un résultat pour le rejouer ou télécharger le CSV. Le trajet du séjour à la cuisine aboutit avec des portes de 80 et 90 cm, avec ou sans les deux piétons. À 70 cm, les deux essais échouent.

[04 · Cartographie et mémoire](nano-ai-memory.html) · Nano explore les quatre pièces et retrouve le séjour en 343,4 s. La carte se conserve dans le navigateur. Les [42 essais](nano-ai-memory.html#resultats) comparent les mêmes missions avec et sans carte sur trois niveaux d’adhérence. Sur 36 trajets accessibles, la carte réduit le temps cumulé de 16,2 % et la distance de 17,4 %, hors exploration. Six autres essais portent sur la cuisine fermée. Départ connu et cap fixe en simulation.

[05 · Fusion 3D](nano-ai-fusion.html) · Tourner la carte, rejouer la reconstruction et exporter le nuage de points. Sur le mobilier échantillonné, le C1 couvre 5,2 % des surfaces, le C1 et V01 de face 29,1 %, puis 46,6 % avec des vues latérales simulées à 72 positions. Les [15 contrôles de passage](nano-ai-fusion.html#passages) montrent un contact avec le bras tendu à la sortie du séjour. Le repli compact passe les trois trajets en simulation géométrique.

[06 · Découverte autonome](nano-ai-discovery.html) · Lancer une première exploration sans carte. Passer du plan 2D à la carte 3D, puis tester le trajet vers la cuisine avec la carte locale. Le [scénario en six étapes](nano-ai-discovery.html#scenario) décrit aussi les fonctions à développer pour identifier les objets, optimiser les gestes et mémoriser les changements durables.

[Protocoles, modèles et réentraînement local](ai/README.md).

### Perception de Nano S avant achat

Dans Plans, la section [Capteurs](nano-bom.html#capteurs) suit les pièces. Elle regroupe les [caméras V01 et V02](nano-bom.html#vision), les capteurs virtuels V03 et V04 et le [LiDAR V05](nano-bom.html#v05). Les fiches sont repliées par défaut. Les plans montrent S3, la pince et les [liaisons vers C02](nano-bom.html#optique). Les capteurs et supports restent hors des 21,61 kg du modèle. Les cartes et câbles sont des schémas de principe.

Les [coupes de côté](nano-bom.html#champs) replacent la pince courte dans deux poses du simulateur à 500 g, sans corriger leurs trajectoires. Les cônes indiquent le champ théorique. Les masques de V02 sont calculés séparément sur la nouvelle géométrie, jusqu’au plan de prise. Les résultats des 15 trajets de vision concernent encore la prise à 145 mm.

Pour [l’IA](nano-bom.html#ia), adapter les [exemples de XLeRobot](https://github.com/Vector-Wangel/XLeRobot/blob/main/software/src/robots/xlerobot/config_xlerobot.py) à un seul bras. Relier le [SDK Orbbec](https://github.com/orbbec/pyorbbecsdk) à LeRobot pour V01. Calibrer les deux vues et synchroniser les images, les angles et les commandes de la pince. Le test 01B utilise V01 seule. Le gain du duo reste à mesurer sur des objets tenus à l’écart de l’entraînement.

- **Scène V01** · [Orbbec Gemini 335](https://www.orbbec.com/products/stereo-vision-camera/gemini-335/) de 90 × 25 × 30 mm et 97 g. Sur l’intrados de S3 à 135°, son axe descend à 45°. En retrait de 8 mm, le boîtier dispose de 96 mm de largeur et laisse 47 mm derrière lui. Prévoir une ouverture de 80 × 25 mm à vérifier devant les cinq optiques. En pose déployée, 93,9 % des rayons couleur et 92,3 % des rayons de profondeur sont libres. Au pliage, la distance échantillonnée entre la fenêtre et les sommets du bras de référence est de 144,8 mm. Valider séparément le berceau dans le treillis et l’évacuation thermique.
- **Prise V02** · Micro-module RGB à sélectionner, carte de 24 × 14 mm, profondeur visée de 14 mm, 12 g estimés. Fenêtre de 16 × 12 mm après J6, en X 94, Y +5, Z −5 mm depuis J5. La cible en X 123, Y 0, Z 0 mm est à 29,8 mm du centre optique, à 13,7° de l’axe X. En visant la cible avec un champ de 100° × 68°, 52 % des rayons simulés passent à J7 fermé et 61 % à 23°. Vérifier la mise au point, l’orientation réelle de l’optique et le câble.
- **Électronique** · Le [MX6800 de V01](https://www.orbbec.com/wp-content/uploads/2025/06/Gemini-330-series-Datasheet-V1.6.pdf#page=10) fournit la profondeur sur USB 3.0. Prévoir le SDK Orbbec et un flux USB UVC pour V02 via [OpenCV dans LeRobot](https://huggingface.co/docs/lerobot/en/cameras). La pointe de V01 est donnée sous 6,5 W. Avec une réserve de 1,3 A à 5 V, il reste 0,3 A sur le budget USB partagé de 1,6 A du [Pi 5 alimenté en 5 V / 5 A](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply). Mesurer V02 et les autres périphériques, prévoir si nécessaire un concentrateur alimenté.

#### [V05 · LiDAR de navigation](nano-bom.html#v05)

La [planche 12](nano-bom.html#sheet-B01) montre le RPLIDAR C1 entre les deux moteurs, à l’opposé de S1. Son axe est à X −260 et Y 0 mm. Le pied du support se fixe sur le plancher. Une colonne ajourée porte la platine de 66 × 62 × 3 mm. Les quatre vis M2,5 sur carré de 43 mm pénètrent de 3 mm dans le boîtier, dans la limite de 4 mm du [plan SLAMTEC, p. 18](https://wiki.slamtec.com/download/attachments/83066883/SLAMTEC_rplidar_datasheet_C1_v1.0_en.pdf?api=v2&download=true&modificationDate=1700531479533&version=1#page=18). L’embase est à Z 123,2 mm, le faisceau à Z 153 mm et le sommet à Z 164,5 mm. Le profil de 169 mm est conservé. Le contrôle géométrique ne détecte pas de recouvrement avec les volumes voisins. Vérifier le connecteur, la sortie du câble UART et l’alimentation 5 V sur pièces.

Une bande optique sombre est prévue partout où le faisceau coupe le profil, y compris dans les changements de pente. Le [calcul de visibilité](sensor_clearance.py) suppose cette bande parfaitement transparente. À 153 mm du sol, les deux joues et la selle de B1 masquent 11,1° au total, en trois secteurs côté S1, en pose déployée et repliée. La garde verticale calculée pendant la bascule de J1 dépasse 86 mm, bras rangé et J2 au neutre. Ce calcul ne couvre ni les autres gestes, ni les câbles, ni les pertes et reflets du matériau optique. Tester la bande et le balayage complet avant de retenir l’implantation.

**Variante V05**. Les neuf positions passent le [contrôle nominal](socle/check_scans.py) des volumes étudiés. À X −260 mm, le faisceau à 135 mm donne 46 échos sur la tranche de la porte ouverte du lave-vaisselle simulé, contre zéro à 153 mm. Le masque reste à 11,1°. Tester cette variante avec un support réglable. Les 5 mm sous le dessus de cette porte ne permettent pas de conclure sur d’autres cuisines.

#### [V06 · Proximité périphérique](nano-ai-perception.html)

Six capteurs restent le point de départ. Sur cinq obstacles à cinq positions, les montages à six et huit terminent chacun 20 trajets sur 25. Les cinq échecs concernent la marche descendante. Le montage à quatre capteurs en diagonale ne voit pas les obstacles bas au milieu du flanc. Ces résultats dépendent du champ, de la hauteur et des angles simulés. Les essais suivants ajoutent V11.

#### [V11 · Détection du vide](nano-bom.html#v11)

Deux sondes aux extrémités manquent les approches latérales. Quatre sondes au centre des côtés manquent les approches diagonales. La variante à étudier place une sonde près de chaque coin à 69 mm de haut. Avec une visée au sol à 190 mm et une consigne limitée à 9 cm/s, le modèle s’arrête dans les 72 essais. La plus petite marge atteint seulement 17 mm. Les 72 essais complémentaires aux angles intermédiaires donnent 72 arrêts et une marge minimale de 55,8 mm sur cette série. Ces contrôles se limitent au scénario de marche de l’exercice 03. Le mode Découverte ne déclenche pas le freinage V11. Le montage et la protection physique contre les chutes restent à vérifier.

#### Historique de V05

**Étude initiale à Z 182 mm.** Le tableau suivant utilise l’ancienne selle du simulateur et une embase à Z 152,2 mm. Le sommet du C1 dépassait le profil du socle de 24,5 mm.

| X du LiDAR sur le plan, Y = 0 | Secteur masqué déployé | Secteur masqué replié |
|---:|---:|---:|
| −275 mm | 16,8° | 32,6° |
| −245 mm | 18,4° | 39,3° |
| −200 mm | 21,2° | 56,9° |
| +245 mm | 86,8° | 86,8° |

Le [calcul géométrique](sensor_clearance.py) vérifie la largeur de section de S3 au droit du retrait de 8 mm, le dégagement du cône stéréo de 90°, la visibilité des champs couleur et profondeur de V01 en pose déployée, la garde au pliage et les angles masqués du LiDAR à la hauteur du faisceau. V01 étant encastrée dans S3, elle n’ajoute plus de saillie au balayage du C1 (−4,1° gagnés en position repliée). Le calcul utilise les deux poses du plan, sans câbles, supports ajoutés ni mobilier. Pour X = −275 mm, il borne aussi la garde verticale pendant la bascule de J1, bras rangé et J2 au neutre. Dans la bande de 55,6 mm du LiDAR, le rayon maximal des sommets autour de J1 laisse plus de 79 mm au-dessus du boîtier. Ce calcul ne couvre pas les autres mouvements du bras. Les [essais à poursuivre](TODO.md#perception--placer-les-capteurs-avant-achat) incluent les supports et les câbles.

Depuis le dossier `robot`, relancer les mesures avec `uv run --python 3.13 --with numpy --with scipy --with shapely --with scikit-image --with trimesh --with numba --with mapbox-earcut python sensor_clearance.py`.

#### [V03 · Capteur de pression virtuel](nano-bom.html#v03)

Les [24 simulations V03](nano-efforts.html#v03) utilisent le courant synthétique, la vitesse et la position du [moteur J7](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/). Le doigt rencontre une résistance sur les trois largeurs testées. Une butée à vide produit aussi un signal. Sur [dix levées simulées avec V02](nano-control.html#v03), la vue de paume écarte les deux fausses prises de J7, mais confirme seulement trois des six levées réussies. Sur [huit objets du quotidien](nano-domestic.html#objets), le jumeau passe de 19 à 27 transports réussis sur 28 avec le recentrage des cylindres, des patins à frottement supposé doublé et le suivi des contours. La bouteille glisse encore à faible adhérence. Les quatre cas du mug sont hors ouverture. Étalonner la force sur banc. La pression locale reste inconnue.

Les [prises spéciales](nano-special.html) comparent le duo V02 et V03 avec le contrôle par V01 sur 18 scénarios, 18 variantes et six pertes de signal simulées. Trois gabarits sont écartés. Sur les quinze gestes, cinq transports aboutissent avec les trois capteurs. Le repli sur le duo permet deux transports de verre supplémentaires, sans confirmation indépendante de la levée. Dans les deux modes avec V01, deux glissements du linge interrompent le geste. Sur la variante du mug de 175 g, V01 bloque un départ accepté à tort par le duo. La pose de S3 est fixe et la pince déjà en place. Le modèle ne valide ni le freinage du bras ni l’insertion des doigts.

La [reprise automatique](nano-recovery.html) conserve l’objet dans MuJoCo entre les deux tentatives. Sur 56 scénarios dont trois gabarits exclus, 16 transports aboutissent directement. Neuf autres réussissent après dépose et recentrage, dont six après rétablissement du signal et trois sur la tasse décalée. Les 36 scénarios et variantes de départ restent à dix réussites. La confirmation de l’appui utilise les contacts et les vitesses du simulateur. Elle reste à développer sur le robot.

La [prise par objet](nano-adaptive.html) compare les 36 cas de départ avec et sans adaptation du premier geste. Trois gabarits restent exclus. Sur 33 gestes, 22 transports réussissent contre 10 avec le contrôle à trois capteurs de référence. Le poignet incline les patins sous la traverse de la grande anse. Sur le linge, la pince recule de 9 mm et lève la serviette de 220 mm. La classe et les dimensions sont fournies au modèle. Les 30 essais supplémentaires donnent 18 réussites. Ces résultats concernent les patins seuls.

Le [geste complet](nano-motion.html) reprend les deux doigts du plan et les efforts de J1 à J6. À 0 mm, 23 des 33 entrées touchent l’objet avant le serrage. À 2 mm, toutes passent cette étape mais seules la chaussette et la lavette terminent le transport dans les limites. À 3 mm, seule la lavette passe. Le mug de 650 g dépasse le nominal estimé de J5 même en maintien. La trajectoire reste imposée et la paume est exclue des collisions.

Les [profils de pince](nano-profiles.html) comparent le dessin initial et quatre variantes, avec J7 à 84,5 mm de J5 sur X. En rapprochant la prise de 22 mm et en limitant J7 au serrage, le profil court incliné transporte le mug de 650 g dans les cinq poses testées un axe à la fois. Il passe trois poses sur cinq avec le mug de 400 g. Les 30 contrôles complémentaires croisent les décalages sur deux axes avec une autre graine de bruit. Ces résultats de transport ne valident pas la [nouvelle pince A06](nano-bom.html#sheet-A06).

#### [Pince A06 · 137 essais MuJoCo](nano-a06.html)

Ces essais portent sur l’ancienne pince. La [pince redessinée](3d-builds/pince/README.md) a ses propres simulations de tenue.

Le [banc A06](mujoco/a06.py) conserve la référence sans embout tactile. Il reprend les solides du plan par tronçons convexes, le pivot J7 à 93,5 mm et la prise à 123 mm de J5. Le bras suit une trajectoire imposée. Les efforts calculés aux contacts sont réinjectés dans la dynamique inverse de J1 à J6. Les masses et inerties sont estimées. Un objet peut donc arriver à destination avec un dépassement moteur. Ce résultat ne compte pas comme un succès.

- **Serrage** · Sur le mug sec de 400 g centré, limiter J7 à 0,16 N·m donne 4,73 N estimés par V03 pour 6,50 N aux contacts du doigt mobile au début de la levée. L’estimation utilise un levier nominal de 29,5 mm, à recaler selon le point de contact et le frottement.
- **Transport** · Neuf décalages X/Z par masse, trois commandes, 81 essais. Le serrage doux réussit 9/9 à 400 g, 9/9 à 525 g et 8/9 à 650 g. À X +2 et Z +2 mm, J5 atteint 1,007 N·m pour 0,981 N·m disponibles à 650 g. Les deux autres commandes échouent aux critères combinés sur les 27 cas chacune. Le réglage doux a été sélectionné sur des poses centrées.
- **Objets** · 56 essais pour 36 scénarios avec plusieurs variantes de masse et de contraste. Avec la commande douce sur grande anse et directe ailleurs, 9/36 passent, tous avec une anse. Les stratégies de prise recentrent le mug standard et celui présenté plus haut sur la même pose. Le doigt mobile heurte les récipients de 45 et 54 mm à l’entrée. Le linge ne termine aucun trajet dans les limites.
- **Vision** · V02 vise la prise à 29,8 mm du centre optique. Sur le mug de 400 g centré en serrage doux, la profondeur médiane de la surface visible au serrage est de 23 mm. Le repère couleur est détecté sur 27/27 images, même avec un flou gaussien de 2 pixels appliqué après coup. Il s’agit d’un centroïde de couleur synthétique. Tester la mise au point réelle entre 20 et 30 mm et les reflets. La profondeur calculée est réservée à l’évaluation.

Depuis `robot/mujoco`, `uv run --python 3.13 a06.py` rejoue les essais et compare les données au fichier versionné. Ajouter `--write` pour le régénérer. `node test_a06.cjs` vérifie les vues avec Playwright Core et Chrome.

#### [V04 · Capteur virtuel d’effort au poignet](nano-bom.html#v04)

Les [36 simulations V04](nano-efforts.html#v04) comparent les couples de J3 à J5 au geste sans contact. Avec les courants bruités, le signal est intermittent à 1 N et stable à 3 N. À 500 g et 6 N, J5 dépasse son couple nominal sur une partie du geste imposé. Sur la [vitre inclinée avec régulation](nano-control.html#v04), la part du balayage entre 2,5 et 3,5 N passe de 16,8 % à 99,7 % à 338 g avec 40 ms de retard ajouté. Les [14 scénarios d’approche](nano-domestic.html#approche) donnent huit balayages, trois retraits et trois refus avant départ. Le roulis J6, le freinage et la mesure sur banc restent à traiter. Voir la [méthode](mujoco/README.md).

#### [Visibilité en mouvement](camera-coverage.csv)

Le [test IA sur table](ai/README.md#implantation-de-v01) privilégie 135° sur S3. Bras relevé, 95 cibles sur 128 sont atteintes au contrôle, contre 12 à 150°. En contrepartie, V01 seule voit le point de prise pendant 176 des 5 988 poses de transport à 135°, contre 1 872 à 150°. V02 le garde en vue sur les 9 trajets de transport et leurs 240 poses d’approche (dernière seconde avant chaque prise).

Pour les 6 passes sur la vitre ou sous le canapé, le doigt masque le point extrême. Au moins un repère voisin à ±50 mm est visible dans les 1 740 poses aux décalages latéraux +4, +5 et +6 mm. Au centre, les deux repères disparaissent sur les passes canapé à ±150°. Il faut encore mesurer l’effort au contact.

Le [test](camera_coverage.py) rejoue les angles enregistrés à cadence adaptée et charge réglée à 500 g, avec le carénage du plan et la mâchoire mobile autour de J7. Il ne recalcule ni le mouvement ni les collisions. Le robot et le mobilier masquent les rayons, les objets mobiles sont réduits à un point. Le calcul suppose le passage de V01 libre sur les 16 premiers mm et tolère 5 mm au contact. Il ne simule ni les reflets ni la netteté. Les [anciens essais](camera-trials.csv) utilisaient le poignet SO-101 et une D405 latérale.

Depuis `robot`, avec Chrome et `playwright-core`, lancer `node mujoco/audit.cjs /tmp/nano-vision.json --vision`, puis reprendre la commande `uv` ci-dessus en remplaçant `sensor_clearance.py` par `camera_coverage.py /tmp/nano-vision.json > camera-coverage.csv`, puis par `gen_capteurs.py`.

#### [Note de conception · Inspection en hauteur](nano-bom.html#inspection-hauteur)

**Choix du prototype.** Garder V01 fixe dans S3 et V02 dans la paume. La plupart des gestes visent la table ou le sol. Les lampes, les étagères et le haut des vitres demandent une inspection ponctuelle. On essaie d’abord de réorienter le S. Une tête motorisée ajouterait un mécanisme dans le logement de V01. Une troisième caméra ajouterait un flux, du câblage et un coût. On pourra réserver un passage de câble en haut de S3 si les essais montrent qu’une vue haute permanente est nécessaire.

**Pourquoi 45° vers le bas ?** V01 se trouve à environ 1,14 m du sol, à 135° sur l’arc. Avec 55° de champ vertical couleur, le bord supérieur vise encore 17,5° sous l’horizontale. À 1 m devant l’objectif, il atteint environ 82 cm du sol. L’axe central croise un plateau de 75 cm à 39 cm devant l’objectif. La caméra ne voit donc pas le haut de la scène en posture droite.

À emplacement constant, bras relevé, le même réseau atteint 95 des 128 cibles sur table avec une inclinaison de 45° vers le bas, 56 à 35°, 44 à 30° et 42 à 20°. Ce second essai virtuel change uniquement la visée, sans modéliser de mécanisme. Le score de 12 sur 128 indiqué plus haut concernait une autre position sur l’arc, à 150°.

**Postures étudiées.** Le signe de la visée indique la direction par rapport à l’horizontale. Le socle reste immobile. Pour l’inspection, la pince est vide, le bras dégagé et les angles J3 à J7 valent respectivement 20°, 6°, 57°, 0° et 0°.

| Usage | J1 · bascule | J2 · rotation haute | Visée de V01 | Hauteur de l’objectif |
|---|---:|---:|---:|---:|
| Table et sol | 0° | 0° | −45° | 1,14 m |
| Inspection oblique | 90° | −90° | +45° | 0,83 m |
| Lampes | 120° | −90° | +75° | 0,61 m |
| Plafond | 135° | −90° | +90° | 0,50 m |

**Ce que la simulation vérifie.** Pour chaque posture haute, on centre une grille horizontale de 9 × 9 points sur l’axe optique à 2,40 m du sol. Les 81 rayons atteignent le carré de 20 × 20 cm sans traverser le robot. La cible change de position entre les essais. Le bras complètement replié peut masquer V01. Le dégager avant l’observation fait partie du scénario.

Sur 46 poses statiques espacées de 5° (J2 de 0° à −90°, puis J1 de 0° à 135°), le contrôle des pièces non adjacentes n’a relevé aucune collision interne parmi les paires testées. La marge de stabilité minimale est de 31 mm sur sol horizontal, avec les masses estimées des deux caméras. Le couple de maintien maximal du modèle sans ces masses ajoutées atteint environ 71 % du nominal. Le balayage latéral est important, jusqu’à environ 96 cm du centre du socle d’un côté et 85 cm de l’autre. Ces mesures ne valident pas encore un mouvement continu dans une pièce.

**Cycle à essayer.** Depuis une zone dégagée, observer la cible avec V01, enregistrer sa position 3D dans le repère du socle et revenir en posture de travail. Saisir le plumeau et vérifier si V02 peut guider le geste malgré l’outil. Pour une inspection rapprochée, essayer aussi V02 seule en levant la pince vide. Vérifier la reconnaissance, l’erreur de repositionnement, le passage des câbles, les obstacles, les couples en mouvement et la stabilité avec l’outil. Voir une lampe à 2,40 m ne prouve pas qu’on puisse l’atteindre ni la nettoyer.

## Explorer le prototype

Ouvrir [la simulation 3D de Nano](nano-s.html) dans un navigateur compatible WebGL 2. Le fichier fonctionne hors ligne, sans serveur.

- **Socle ouvert** montre les quatre moteurs, le plateau découpé, les cartes et le volume réservé à la batterie.
- **Socle fermé** est la vue initiale. La coque en lin présente une surface continue. Les roues dépassent de 24 mm sous le socle.
- **Dessus** indique les distances entre les axes. Le contour pointillé représente la coque.
- **Nano entier** permet de déplier et de replier le robot. Toutes les vues 3D utilisent le bras SO-101 adapté et le socle XLeRobot à quatre roues Mecanum. Le **Plan initial** est une archive 2D indépendante.

Sous les commandes du socle, ouvrir **Pourquoi les roues ont-elles des galets ?** pour comparer les poussées. Le schéma place l’avant en haut. Dans la vue 3D, l’axe d’avance longe le grand côté du socle.

## Huit scénarios à la maison

Ouvrir les [scénarios 3D](nano-s.html#scenarios) ou sélectionner **Scénarios**. Les scènes s’ouvrent en pause, sans introduction automatique. À la cadence initiale, les séquences durent de 14 à 28 secondes. Cliquer sur **Lire** pour démarrer ou sur **Simuler** pour voir la bascule du canapé depuis la position verticale. L’onglet **Canapé** montre l’approche de côté. Les autres poses du canapé restent dans l’étude, sans simulation. Le curseur et les boutons d’étape permettent d’inspecter chaque pose.

Pendant le nettoyage sous le canapé, le socle reste fixe. Pour la vitre, il recule puis avance de 30 cm. Il roule de la table au comptoir ou jusqu’à l’évier. Entre l’évier et le lave-vaisselle, le socle reste fixe. La pince SO-101 reste montée, sans manche, rallonge ni patin. Les points matérialisent la trajectoire d’un doigt. Leur disparition indique que le doigt est passé sur la ligne. Le modèle ne simule ni le frottement ni l’enlèvement des salissures.

| Scène | Mouvement simulé | Hypothèses |
|---|---|---|
| Sous le canapé (retirée du simulateur) | Les sections 2 et 3 basculent ensemble autour de J1. J2 reste à 0°. L’épaule passe de 124,5 à 27,1 cm du sol. Le bras se déploie ensuite et le doigt suit le sol sur 24 cm, dont 15 cm sous l’assise. | Vide de 12 cm. Le bord du canapé est à 60 cm de l’axe médian du socle, dans la direction du bras. |
| Table vers comptoir (retirée du simulateur) | Nano saisit un verre au bord de la table, le lève à 1 m, roule de 1 m et le pose sur le comptoir. | S vertical. Table à 75 cm, comptoir à 90 cm. Verre de 44 mm de diamètre. |
| [Débarrasser la table](nano-s.html#n2-desk) | Nano prend un mug sur la table de la salle à manger, roule sur 2,40 m et le pose debout dans l’évier de la cuisine. | Table et fond de cuve à 75 cm. Mug de 64 mm de diamètre. Passage libre le long des meubles. |
| [Nettoyer la vitre](nano-s.html#vitre) | Le doigt suit le battant gauche d’une fenêtre haussmannienne de 1 m jusqu’à 2,03 m du sol. Au-dessus de 1,30 m, le poignet relève la pince de 55°. Le socle recule de 30 cm en bas de la course et revient contre la vitre pour monter. | Fenêtre de 2,71 m avec imposte. Le verre se trouve à 38 cm de l’axe du bras en fin de montée. Les 27 derniers centimètres du vitrage du battant et l’imposte restent hors de portée. |
| [Remplir le lave-vaisselle](nano-s.html#lave-vaisselle) | Nano sort un mug retourné de l’évier. La partie haute du S tourne de 60° vers la gauche. Le bras dépose le mug dans le panier du bas. | Socle fixe à 30°. Plan de travail à 90 cm, fond de cuve à 75 cm, panier sorti à 24 cm. Mug de 64 mm de diamètre. |
| [Vider la machine à laver](nano-s.html#linge) | Nano sort une serviette du lave-linge. Le haut du S pivote de 50° vers le bac. La pince descend et libère la serviette au fond. | Socle fixe, hublot ouvert. Le pli est à 11 cm dans le tambour. Le bac mesure 19 cm de haut. |
| [Chaussures](nano-s.html#chaussures) | Nano déplace les chaussures une par une sur un tapis à 80 cm, avec un retour à vide. | Prise par une languette accessible. Les deux chaussures reposent côte à côte sur le tapis de 5 mm. |
| [Cuisine → salon](nano-s.html#salon) | Nano roule bras replié de la cuisine au salon, sur 3,86 m en 28 s. Il contourne l’îlot, passe en diagonale entre la table basse et la plante, puis s’arrête devant le fauteuil. | À vide, 21,6 kg. Sol facile (2 %) ou difficile (6 % de résistance au roulement). Calcul MuJoCo `mujoco/salon.py`. Aucun des 11 moteurs ne sature. Les roues montent à 26,6 % du couple nominal et à 38,9 tr/min sur 45 : la vitesse est la limite, pas le couple. Pic de 2,8 W pour les quatre roues. Passage le plus étroit : 12,5 cm. |

Pour le canapé, le simulateur montre la bascule à +150°. L’étude calcule aussi −150°. La simulation compare deux mises en place indépendantes, avec le canapé aligné sur la trajectoire du doigt pour chaque côté. Le changement de côté ne simule pas le déplacement entre ces positions. La course négative de J1, les butées et le passage des câbles restent à confirmer.

Pour la **Table**, la pince descend verticalement sur le verre, à 66 cm de l’axe du bras, le coude en haut. Nano finit de lever le verre avant de rouler et s’arrête avant de le descendre. J1 et J2 restent à 0°. Le geste dure 17 s, ou 42,5 s à cadence adaptée.

Pour **Débarrasser la table**, le socle est parallèle à la table et J2 reste à +90°. Nano soulève le mug de 24,5 cm. Le fond du mug passe à 9,5 cm au-dessus du plan de travail. Le socle s’arrête avant la descente dans la cuve. Nano ouvre la pince et la remonte. Le geste dure 25 s, ou 62,5 s à cadence adaptée. La prise est supposée sans glissement.

Pour **Remplir le lave-vaisselle**, le socle garde la même position et le même cap pendant 20 s, ou 50 s à cadence adaptée. Une fois le mug levé à 99,5 cm, seul J2 tourne, de −30° à −90°. J1 incline ensuite le S pendant que le bras descend vers le panier. La rotation seule change la direction du bras et conserve la hauteur du mug. La porte est déjà ouverte et le panier tiré. Le modèle suppose que la pince tient le mug. Avec 10,8 kg de lest et 500 g en pince, la marge statique minimale vaut 30,1 mm. À 1 kg, J1 puis J5 saturent et la dépose échoue.

Le [rapport de simulation](mujoco/validation.html) détaille les jeux mesurés sur les maillages avec le modèle Feetech. Les longueurs des deux segments sont de 380 et 340 mm. Les mesures par échantillonnage ne couvrent pas les positions intermédiaires. Le contact, les déformations et la tenue des objets restent à vérifier.

### Du lave-linge au bac

Le S est déjà abaissé à −180°. Nano saisit un pli de 16 mm sur la serviette posée en haut de la pile. Il la soulève de 37 mm et la tire de 29 cm pour dégager le joint du hublot. J2 tourne ensuite vers le bac, du côté opposé à la porte. La pince descend jusqu’au fond, s’ouvre et remonte. Le socle garde la même position et le même cap pendant les 14 s du geste, ou 35 s à cadence adaptée.

| Posture | Orientation du socle | J2 de la prise à la dépose | Marge statique minimale |
|---|---:|---:|---:|
| De côté | 90° | −90° à −40° | +50,2 mm |
| S retourné | 155° | −25° à −75° | +59,2 mm |
| S déployé | 75° | −105° à −55° | +52,0 mm |

Ces mesures utilisent le modèle Feetech à cadence adaptée, avec 10,8 kg de lest et 500 g en pince. En S retourné, le bac et la charnière changent de côté pour conserver la course de J2. Le jeu entre les doigts et le décor reste supérieur à 54,8 mm sur les 701 positions contrôlées par posture. À l’approche, J5 atteint −94,7° pour une limite de −95°. La hauteur de la pile et la position du pli sont donc à vérifier sur le prototype. La simulation suppose que la serviette suit la pince sans se déformer ni glisser.

### Chaussures et prise au sol

La scène **Chaussures** démarre de côté avec le S abaissé et l’épaule à 201 mm du sol. Le socle avance de 80 cm avec chaque chaussure et revient à vide entre les deux prises. Le changement de posture conserve l’instant et les emplacements des chaussures. La mise en place et le retour à la verticale restent à vérifier.

| Posture | J2 | Pivot du socle | Implantation |
|---|---:|---:|---|
| De côté | −90° | 90° | Nano longe un meuble bas. Le socle garde 5 cm de jeu en projection horizontale dans un passage de 105 cm. |
| S retourné | −25° | 155° | La dernière section revient vers le socle. Le socle garde 5 cm de jeu à gauche dans un passage de 120 cm. |
| S déployé | −105° | 75° | Le socle se place en biais, son centre à 30 cm du repère de la scène. |

Le curseur **Linge ou chaussure** du panneau **Stabilité** vaut 500 g par défaut. La charge passe à zéro quand la pince est libre. En mode manuel, la charge est réglée séparément et la prise n’est pas automatisée.

| Objet | Prise | Dépose | Centre de masse supposé au-dessus du dessous de l’objet |
|---|---:|---:|---:|
| Serviette | 3,20 s | 11,80 s | 29 mm |
| Première chaussure | 1,12 s | 9,88 s | 46 mm |
| Deuxième chaussure | 18,12 s | 26,88 s | 46 mm |

Le [calcul Feetech](nano-feetech.html) applique aussi une décélération théorique de 0,5 m/s² aux poses figées, avec un haut alourdi de 10 %, 10,8 kg de lest et 500 g par objet. Pour la serviette, le socle reste à l’arrêt pendant tout le geste.

| Posture | Marge avec décélération théorique, serviette | Marge avec décélération théorique, chaussures |
|---|---:|---:|
| De côté | +40,4 mm | +45,3 mm |
| S retourné | +50,2 mm | +70,2 mm |
| S déployé | +42,2 mm | +46,1 mm |

## Centre de gravité et stabilité statique

Ouvrir [Stabilité](nano-s.html#stabilite). La scène est en pause au minimum de marge du scénario sous le canapé. Cliquer sur la courbe pour changer d’instant ou sur un mouvement du tableau pour examiner son minimum.

### Portée 3D selon la charge

Ouvrir [Portée 3D](nano-s.html#portee). La vue démarre à la table avec le S en PETG à 10 %, un coude de 405 g, une charge de 500 g et 10,8 kg de lest. Depuis **Manuel** ou une vue avec **Stabilité** active, elle reprend les masses du simulateur. Le bouton **PETG · 500 g · 10,8 kg de lest** rappelle les hypothèses de départ.

- Choisir la table de face ou de côté, le canapé, la vitre, le lave-vaisselle, le bac à linge, les chaussures ou l’espace libre. Le socle reste à la position de départ de la scène ou de la pose manuelle.
- Modifier la charge et le lest. Les points verts correspondent à au moins 20 mm de marge statique. Décocher **Points verts seuls** montre aussi les poses avec moins de 20 mm de marge positive en orange et les poses à la limite ou en dehors des appuis en rouge.
- Pour lire une portée à hauteur de table, choisir **Dessus** puis **Coupe horizontale** à 75 cm. La tranche couvre 70 à 80 cm. Les deux cercles indiquent 50 et 100 cm depuis le centre des appuis.
- Cliquer sur un point pour afficher la pose, son centre de gravité et les coordonnées de la charge dans le repère du socle. Le panneau évalue la pose affichée, même si les filtres l’excluent. En cas de superposition, le clic sélectionne la projection la plus proche. Faire tourner la vue ou affiner la hauteur. **Ajuster en manuel** reprend les angles et les masses de cet essai.

Le calcul explore 120 000 combinaisons déterministes avec une suite de Halton. J1 et J2 parcourent ±180°, J3 ±80°, J4 ±135° et J5 ±120°. Le roulis et l’ouverture de la pince sont fixés à zéro. Un sixième des échantillons privilégie le bras allongé. La charge ponctuelle est située à 145 mm du poignet. Les filtres écartent des interférences probables en approchant les meubles par des boîtes et les éléments du robot par leurs lignes centrales épaissies. Pour chaque cube de 5 cm, le calcul conserve la pose échantillonnée ayant la meilleure marge pour la charge et le lest choisis.

Dans la vue initiale, 29 196 points atteignent la réserve de 20 mm. La plus grande distance horizontale échantillonnée est de 148,7 cm depuis le centre du socle. Cette distance varie selon la direction et la hauteur. Elle inclut le déport de l’épaule. Les zones vides peuvent provenir des filtres, du pas de calcul ou des limites de portée. Les points retenus décrivent des poses statiques indépendantes. Les collisions fines, la taille de l’objet, les limites réelles des moteurs, la tenue de la pince, les efforts de contact et les mouvements entre les poses restent à valider.

### Centre de gravité en commande manuelle

Ouvrir [Manuel](nano-s.html#manuel) ou choisir **Manuel** pendant un scénario pour reprendre les angles affichés, arrondis au dixième de degré. Le point **G**, sa projection et la vue de dessus des quatre appuis restent visibles pendant les réglages. Le panneau indique la hauteur de G, la masse totale et le bord le plus proche dans les axes du socle. Le bouton **Stabilité** donne accès au lest, aux autres masses et aux couples.

**Charge en pince** se règle de 0 à 2 kg par pas de 10 g. Les boutons proposent 0, 250, 500 et 1 000 g. Le point orange représente la masse à 145 mm du poignet, même si les doigts sont ouverts. La valeur de 500 g reste la cible du prototype. Le réglage est indépendant des objets du décor et s’applique aux poses mémorisées. Les codes de pose conservent les angles et déplacements, les masses restent séparées.

Le panneau est vert pour une marge statique d’au moins 20 mm. Il devient orange entre 0 et 20 mm, puis rouge à la limite des appuis ou au-delà. Le bord concerné est surligné. Seule la pose actuelle est évaluée sur sol horizontal. Le modèle ne simule ni la chute ni la trajectoire nécessaire pour atteindre la pose.

Pour essayer les trois états, choisir **Test de bascule** dans les positions de départ. Avec les masses initiales sans lest, la marge vaut +25,7 mm à vide, +9,8 mm avec 500 g et −4,8 mm avec 1 kg. Cette pose conserve les réglages de masse en cours. **Stabilité** puis **Réinitialiser les masses** rétablit les valeurs initiales.

Le point G représente le barycentre des masses. Le rectangle bleu relie les quatre contacts supposés des roues, espacés de 500 × 204 mm. Pour chaque position, la marge vaut `min(250 − |X|, 102 − |Y|)` en millimètres depuis le centre du socle. Une valeur négative indique que la projection de G dépasse un bord. La [méthode de la marge statique](https://projects.csail.mit.edu/stair/papers/tedrake_byl_pratt_stability_june2006.pdf#page=2) suppose ici un sol horizontal et des positions successives à l’arrêt. La trajectoire reste affichée même après une perte d’équilibre.

### Orienter Nano face au meuble

En mode **Manuel**, le curseur **Socle · Pivot** tourne le robot entier autour du centre des quatre roues, de −180° à +180°. **Gauche 90°** et **Droite 90°** effectuent un quart de tour. Deux pressions dans le même sens effectuent un demi-tour. **0°** rétablit l’orientation initiale sans modifier le bras. Glisser sur la scène change seulement le point de vue.

Les déplacements du socle restent exprimés dans les axes de la pièce. Le pivot change la position de la pince par rapport au meuble. À posture identique sur sol horizontal, le centre de gravité et les appuis tournent ensemble et la marge statique reste la même. La rotation est géométrique. Les obstacles et les efforts pendant le pivot restent à vérifier.

Les poses orientées utilisent le code `N2`, qui ajoute le pivot en degrés après les deux déplacements. Les codes `N1` correspondent à un pivot de 0°.

### Comparer les poses mémorisées

En mode manuel, **Mémoriser** ajoute la position au tableau. Chaque ligne affiche la marge statique, la hauteur du centre de gravité et les couples de maintien de J1 et de l’épaule. Changer la charge ou le lest dans **Stabilité** recalcule toutes les lignes avec les mêmes masses. Cliquer sur une ligne rappelle les angles et la position du socle.

Les codes restent dans le stockage local du navigateur si celui-ci l’autorise. Pour conserver les poses hors de la page, ouvrir **Copier ou importer plusieurs poses** et choisir **Copier toutes les poses**. Pour les reprendre, coller un code par ligne et cliquer sur **Ajouter les codes**. Les doublons sont ignorés. Les anciennes commandes manuelles ne conservaient les poses que dans la page ouverte.

### Deux poses de travail et leurs variantes

Ouvrir [les essais canapé et table](nano-s.html#poses). Cliquer sur un nom pour rappeler une pose, ou sur une marge pour choisir la charge. Les cinq poses de travail sont distinctes des quatre références historiques du dimensionnement. Les marges ci-dessous correspondent aux masses initiales sans lest.

| Pose | Marge à vide | Avec 250 g | Avec 500 g | Couple de maintien J1 / épaule avec 250 g |
|---|---:|---:|---:|---:|
| Canapé, opposé | +34,6 mm | +15,2 mm | −3,4 mm | 10,64 / 5,61 N·m |
| Canapé, de côté | +31,6 mm | +11,4 mm | −8,1 mm | 11,11 / 5,71 N·m |
| Canapé, recul de 35 mm | +34,6 mm | +15,2 mm | −3,4 mm | 10,64 / 5,61 N·m |
| Table, origine | +53,0 mm | +40,9 mm | +29,3 mm | 7,49 / 4,71 N·m |
| Table, socle réorienté | +79,6 mm | +74,1 mm | +68,7 mm | 3,43 / 4,71 N·m |

Les marges négatives indiquent une sortie des appuis. Le [modèle motorisé](mujoco/README.md) utilise le S imprimé, les moteurs Feetech et 10,8 kg de lest. Ses résultats diffèrent de cette configuration sans lest.

- **Canapé** — Le socle et J2 se placent à −105°. La pince atteint 59,2 cm sous le canapé ou 55,7 cm avec 35 mm de recul. La pose historique à −179,2° dépasse la butée de J2 et reste exclue de la lecture de référence.
- **Table** — La pose d’origine conserve 29,3 mm de marge statique avec 500 g, hors lest. Orienter le socle à −60°, régler J2 à 19,8° et les déplacements à +229 et −61 mm conserve l’orientation de la pince et décale son extrémité de 0,44 mm. Le doigt reste à 0,36 mm au-dessus du plateau. Cette distance ne laisse quasiment aucune tolérance en hauteur.

La pince est fermée dans les deux codes reçus. Ces essais ne valident ni la prise d’un objet, ni les couples disponibles, ni le trajet pour atteindre ou quitter la pose. En particulier, avec 500 g sans lest, la bascule automatique de J1 dépasse les appuis avant d’atteindre la position basse.

### Résultats des trajectoires automatiques avec les masses de départ

Le modèle pèse **12,248 kg à vide** par hypothèse. Les arcs ont une densité uniforme. Les autres composants sont ramenés à des masses ponctuelles. Pour remplacer les estimations par des pesées, ouvrir **Masses des composants**. Le calcul parcourt chaque cycle par pas de 20 ms et ajoute une position juste avant chaque dépose.

| Mouvement | Marge minimale | Observation |
|---|---:|---|
| Dépliement et repliement | +9,3 mm | J1 passe près de 90° avec le bras rangé. |
| Sous le canapé, bascule inverse | +9,3 mm | Minimum pendant la bascule. À 9,52 s, bras déployé, la marge atteint +43,6 mm. |
| Table vers comptoir | +102 mm | J1 et J2 restent à 0°. Le bras reste dans l’axe long du socle : le petit côté du rectangle limite la marge, même avec 1 kg porté. L’accélération du socle est ignorée. |
| Vitre | +102 mm | Bras tendu jusqu’à 2,03 m dans l’axe long du socle. Le centre de gravité reste dans le rectangle. |
| Ancien trajet du linge au sol, de côté | +25,6 mm | Serviette de 500 g portée pendant la translation. Le trajet depuis le lave-linge est détaillé plus haut. |
| Chaussures, de côté | +18,1 mm | Une chaussure de 500 g à la fois. Minimum lors de la deuxième prise. |

Sous le canapé à 9,52 s, la marge atteint **+36,6 mm avec 250 g** et **+29,9 mm avec 500 g**. Le minimum sur la trajectoire complète à 500 g est de **−2,4 mm** pendant la bascule. Ces essais utilisent une charge à 145 mm du poignet. Ils ne simulent ni la saisie ni le retour avec l’objet. Pendant la bascule à vide, le couple de maintien de J1 atteint environ 11,1 N·m.

Avant tout essai physique, relever les masses, leurs positions et les contacts réels des galets. Vérifier séparément les efforts de nettoyage, les accélérations, le freinage, les butées et les couples disponibles. Une marge statique positive ne valide pas le mouvement réel.

## Charge utile pour les tâches domestiques

**Cible de travail pour la V1 — 500 g en pince**, pour un seul objet à la fois, accessoires compris. Les objets plus lourds restent des cas de comparaison. La capacité du bras, la tenue de la pince et les trajectoires de prise au sol restent à mesurer.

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

## Plans d’ensemble

Le [plan 3D](nano-bom.html#ensemble) montre Nano dans trois positions : déplié avec le bras au repos, bras levé, fermé. Les boutons sous le plan changent la position et la vue. Les trois sections, leurs couvercles, les moyeux et les cartouches de J1 et J2 viennent des pièces du modèle 3D, dans `corps/`. Le socle, le bras et le tracé des câbles restent ceux des scripts, antérieurs à ce modèle. Le bras, le poignet et la pince sont redessinés autour des moteurs dans `nano_arm.py`. Le socle est l’ossature B1 de `socle/` : plancher, longerons, joues, selle, cartes, batterie, modules de traction et roues. Le capot et les carters sont en pointillés.

Les moteurs J1 à J7 se voient à travers les coques. Le ST-3200 de J3 est logé dans la racine du bras, entre les joues de S3, et tourne avec lui. Celui de J4 est couché dans le bout du bras, celui de J5 dans le bout de l’avant-bras. Chaque pièce suivante les prend en fourche. La visserie reste à définir.

J1, J2 et J3 reçoivent le même bloc, dans l’axe de leur articulation : un ST-3200 et un étage planétaire 3:1 (module 1, soleil 24, satellites 12, couronne 48, sortie sur le porte-satellites). Le bloc de J1 est dans le haut de S1, celui de J2 dans le haut de S2, juste derrière le moyeu Ø 62. Ils finissent à 85 et 84 mm du plan de l’articulation. Ces cotes apparaissent de face, une fois zoomé. Un quart de la couronne est ouvert sur le dessin pour montrer les engrenages. Une transmission par courroie ne loge pas à côté du moteur dans la section de 96 × 112 mm. À 90 % de rendement, le bloc donne 17,66 N·m nominaux : 95 % pour les 16,79 N·m de J1, 40 % pour les 7,08 N·m de J2 et 49 % pour les 8,65 N·m de J3, à 500 g avec le haut alourdi de 10 %. À J3, le bloc de 74,9 mm tient entre les joues écartées de 82 mm. Sa sortie est vissée à une joue par six M4, l’autre joue porte un pivot Ø 16 sur roulement. [Coupe de J3](nano-j3.html). Avec les masses du corps au trancheur, augmentées de 15 %, le banc donne 98 % à J1. Dents, roulement et freinage à dimensionner.

La [pince courte A06](nano-bom.html#sheet-A06) garde les entraxes du bras de 380 et 340 mm. Le doigt mobile fermé s’arrête à 139 mm de J5. L’embout tactile du doigt fixe atteint 143 mm. La prise à 123 mm porte la distance J3–prise à 843 mm, bras droit. J7 reste à X 93,5 et Z 15,5 mm pour dégager V02. L’écart sur X entre J7 et la prise est de 29,5 mm. Le doigt fixe s’affine entre 85 et 100 mm. Les appuis font 20 mm de long. Celui du doigt mobile descend de 1,6 mm vers la pointe.

**Dessin de la pince.** Une seule coque enveloppe J7 et V02, puis se resserre vers le pivot. Elle mesure 53 mm de large et 56 mm de haut. Les deux leviers du doigt mobile se logent dans la coque et se fondent dans le doigt. Le poignet perd sa bague en relief. Les appuis, le pivot, la caméra et l’embout gardent leurs cotes. V02 garde 52 % de champ libre pince fermée et 61 % à 23°. Les solides de la paume, du doigt mobile et du poignet gagnent ensemble 6,8 cm³ sur 190. Avec 7,6 g de plus sur la pince, un peu plus que le gain de la paume et du doigt mobile en PETG plein, les neuf trajets à 650 g passent encore, avec un pic de 0,977 N·m sur J5 pour 0,981 N·m disponibles. Peser les pièces réelles.

**Schéma 3D.** `grip-plan.js` dessine la pince seule avec les tracés et les couleurs du plan général. Il lit les coques dans `touch-data.js` et les moteurs J6 et J7 et V02 dans `plan-3d-data.js`. La projection générale montre la même pince. Bras replié, elle passe à 10 mm de S1, son point le plus proche du reste du robot, avant-bras exclu.

**[Embout tactile du doigt fixe](nano-bom.html#doigt-tactile)** · Embout en silicone conducteur emboîté sans colle sur un tenon rectangulaire de 6 × 3 mm, engagé de 4 mm. Deux bourrelets intérieurs de 0,35 mm entrent dans les rainures du tenon. La section rigide se réduit à 6 × 2,3 mm au fond des rainures. Le silicone graphite rejoint le doigt sans marche. Le col passe de 9 à 8,5 mm de diamètre. La face plane conserve ses 8 mm de diamètre et son bord arrondi. Pince fermée, le centre d’appui est à X 143, Y 0, Z −8,2 mm depuis J5. Ce repère est distinct du centre de prise. V02 voit toujours la cible de préhension mais le doigt masque son propre contact. Repérer le bouton avant l’approche, avancer suivant la normale, surveiller V04, se retirer puis vérifier le changement d’état avec V01. Ces étapes de commande restent à développer.

**Remplacement proposé.** Pince ouverte et moteurs coupés, saisir la partie large et tirer dans l’axe. Aligner le logement sur le tenon, pousser à fond et vérifier l’absence de jeu. Le balayage géométrique de `mujoco/test_touch.py` donne un écartement maximal de 0,35 mm par bourrelet sur 81 positions. La coupe illustre ce mouvement. La matière, les tolérances, la tenue du tenon aminci et la force d’arrachement restent à vérifier. Mesurer l’effort au montage et au retrait, puis vérifier que les frottements latéraux ne déchaussent pas l’embout, à sec et mouillé, avant et après des remplacements répétés.

Les six vues 3D de la fiche A06 montrent la pince, l’embout monté, l’éclaté, le logement, la coupe et l’appui sur un bouton. Le curseur ouvre la pince de 0 à 60° ou écarte les pièces pour montrer l’emboîtement. Les vues de détail sont recadrées sur le bout du doigt. Depuis `robot/`, lancer `python gen_touch.py` avec les dépendances de `gen_capteurs.py` pour reconstruire `touch-data.js` à partir de `nano_arm.py`. La projection générale du robot est indépendante.

Le [doigt de référence ST](https://www.st.com/resource/en/application_note/an4316-how-to-tune-touch-sensing-applications-on-stm32-mcus-stmicroelectronics.pdf#page=6) inspire la face conductrice. Le déclenchement capacitif dépend de l’appareil et du couplage électrique. Tester sur batterie, sans opérateur en contact avec Nano, puis comparer avec une électrode interne reliée à l’insert et isolée de l’électronique. Vérifier également l’usure et les traces sur le verre.

Depuis `robot/mujoco`, `uv run --python 3.13 test_touch.py` vérifie le passage dans une ouverture de 12 mm, pour une course de 1,5 mm et un écrasement supposé de 0,5 mm. Avec les neuf décalages de −1, 0 et +1 mm sur chaque axe, il reste au moins 2 mm devant les parties rigides et 0,336 mm de jeu radial au pire, contre 0,086 mm auparavant. Une ouverture de 10 mm échoue en diagonale. Le calcul néglige le gonflement du silicone sous effort. Il ne valide ni le clic ni la détection électrique.

Sur le banc du mug sec, les deux formes passent les 27 transports avec le même serrage doux. Les pics de J5 sont identiques à la précision du banc. Ils atteignent 0,799 N·m à 400 g, 0,845 N·m à 525 g et 0,969 N·m à 650 g. Ce dernier résultat laisse seulement 0,012 N·m sous le plafond nominal de 0,981 N·m. Le résultat est sensible aux contacts. La charge réelle reste à valider.

**Comparaison à inertie constante.** Le banc local de contact ajoutait 1 g à chaque tranche de maillage. Le raccord plus finement découpé faisait artificiellement passer la paume de 20 à 33 g. Deux trajets sur neuf dépassaient alors la limite de J5 à 650 g. Le banc conserve désormais les propriétés d’inertie du modèle de référence `20cbcbb`, avec et sans embout. Les 20 g servent au calcul local des contacts. Le modèle dynamique du bras conserve ses propres masses. Le volume de silicone passe de 0,504 à 0,555 cm³. Peser les pièces réelles et reprendre ces essais avec les masses mesurées.

[Contrôle géométrique](check_gripper.py) · Avec les dépendances de `gen_capteurs.py`, lancer `python check_gripper.py` dans `robot/`. De 0 à 60° par pas de 1°, aucun contact entre le doigt mobile et la paume. Le rayon central de V02 reste libre. À 60°, roulis −60°, l’insertion rectiligne de 90 mm dans l’anse du mug de 82 mm passe pour les neuf combinaisons de décalages X et Z de −2, 0 et +2 mm. La marge de 1,9 mm est vérifiée en agrandissant le corps et chaque branche de l’anse de 1,9 mm dans toutes les directions. Ce contrôle à vide exclut le serrage, les efforts, les câbles, les tolérances et le repli du bras. Les anciens essais de repli et les calculs à 145 mm restent liés au modèle précédent.

**Réductions.** La CAO, la BOM, l’étude Feetech et les simulateurs utilisent les mêmes rapports : 3:1 à J1, J2 et J3, prise directe à J4 et J5. En direct, J3 aurait demandé 132 % du couple nominal. Le jeu des trains et leur rendement réel restent à mesurer. Le banc A06 utilise le nouveau pivot. Les anciens scénarios du simulateur général conservent leurs cotes de référence.

Les capteurs sont en bleu. V01, V02 et V05 suivent leurs fiches. Les six V06 sont aux positions simulées dans `ai/perception.js`, à 69 mm du sol. Les quatre V11 sont avancés de 6 mm vers les coins par rapport à la simulation, à X ±311,2 et Y ±121,2 mm, pour dégager les roues : il reste 4,6 mm entre la carte et la roue, 4,9 mm avec le capot. À chaque bout du plancher, une traverse en tôle de 3 mm passe devant les roues sur deux pieds vissés. Elle porte un V06 au milieu et un V11 sur une patte à 45° à chaque coin. Quatre équerres portent les V06 des flancs. L’ensemble pèse environ 140 g en aluminium, à 4,4 mm au moins des roues et 2,5 mm du capot. Ces supports sont dans `probe_mounts()`, dans `socle/running_gear.py`. Les planches, le STEP et la masse du socle ne les comptent pas encore. V07 est dessiné dans le socle, à une place proposée. V09 et V10 n’ont pas encore de place définie et ne sont pas dessinés. V03, V04 et V08 utilisent les moteurs.

Glisser pour tourner. Pincer, double-cliquer ou utiliser + et − pour zoomer. Maj ou le bouton droit déplace la vue. Les cases à cocher montrent ou cachent les capteurs, les moteurs, l’électronique (cartes, batterie et énergie), le câblage et l’ossature (sections, bras, pince et structure du socle). Les roues restent visibles. « Références » et « Cotes » retirent les repères et les mesures. « Tout » coche ou décoche l’ensemble. Au survol d’une case, « seul » ne garde qu’elle. « Plein écran » étend le plan à toute la page, où la molette zoome. Échap le referme. Les cotes propres à la face et au profil apparaissent quand la vue est de face ou de profil. Un clic sur un repère ouvre la fiche de la pièce. `plan-3d.js` dessine la vue, `gen_plan_3d.py` exporte les maillages allégés dans `plan-3d-data.js`. Le passage d’une position à l’autre suit l’ordre du simulateur : le S se déplie, puis le bras sort, puis il se lève. Au repos, le bras forme un V de 60° et la main prolonge l’avant-bras : J3 est à 60°, J4 à −120°, J5 à 0°. Bras levé, la pince est dans l’axe et l’ensemble penche de 10° : J3 est à sa butée de −80°, J4 et J5 sont à 0°. Les angles sont dans `POSES`, dans `gen_plan_3d.py`.

**Axes, énergie et câbles.** `nano_harness.py` décrit ce qui relie les pièces. Ce sont des propositions, à valider avant de les reporter dans les STL, la CAO du socle et le simulateur.

- **J1 et J2** · Le haut de S1 et de S2 garde la section du tube, 112 × 96 mm. Une cartouche porte le moteur et son réducteur 3:1. Un couvercle porteur referme le tube par-dessus : peau de 5 mm, sept dents dans la paroi, serré par les trois M4 de la cartouche. Une fois le couvercle ôté, la cartouche sort d’un bloc. Le couvercle de J2 est le miroir de celui de J1. À J2, la prise du moteur est face au couvercle et son fil passe dessous avec 1,1 mm de jeu. Le calcul donne la même rigidité qu’avec les anciens bossages, à 3 % près sur le côté et 12 à 18 % de mieux d’avant en arrière, pièces supposées parfaitement serrées. Le jeu des dents, le fluage et l’arrachement des inserts restent à essayer. Une butée à anneau flottant permet ±180°. Un verrou à ressort bloque l’arbre arrière quand le courant est coupé. Un capteur à effet Hall repère la position de sortie.
- **J3** · Le palier du réducteur porte un côté du bras, un roulement 16 × 24 × 5 dans la joue de S3 porte l’autre. Le verrou à 24 encoches et les deux butées sont du côté du roulement, à l’intérieur de la boucle des câbles.
- **J4** · Une couronne crantée sur le bras et un verrou dans l’avant-bras. Aucun roulement ajouté, faute de place : les deux flasques du moteur portent l’avant-bras.
- **Câbles** · Huit brins montent dans le S : quatre fils de puissance de Ø 2,3, deux câbles de bus de Ø 2,3, l’USB de V01 et celui de V02. Une paire de puissance alimente J1 à J3, l’autre J4 à J7. À J1 et J2, les brins font une boucle qui roule autour du réducteur. À J3, ils forment une boucle libre de longueur constante entre le bras et la joue de S3 : `slack()` calcule sa forme pour chaque angle du bras. À J4 et J5, ils passent sur le côté, devant l’axe, et dépassent la largeur du bras d’environ 5 mm. `plan-3d.js` recalcule les boucles à chaque position. La puissance plie à 8 mm de rayon à J1 et J2 et à 15 mm à J3. Longueurs, diamètres et points à régler : [Câblage](nano-bom.html#cablage), mesurés sur le tracé du plan 3D et à reprendre s’il change.
- **Énergie** · Contacteur, fusible principal, prise de charge et interrupteur sur une tablette entre les roues avant. Régulateur 12 V sur un longeron, fusibles et convertisseur 5 V sur l’autre. L’arrêt d’urgence sort du capot derrière S1, dans le secteur que la selle masque déjà au LiDAR.
- **Nouvelle version, dans 3D Builds** · J3 n’a plus de verrou, les deux caméras se débranchent en tirant leur tiroir, et le socle se câble en nappes sur une carte mère. Ce plan 3D ne la montre pas encore. [Faisceaux, démontage et contrôles](3d-builds/nappes/README.md).
- **Ossature allégée, dans 3D Builds** · Les pièces de S1, S2, S3 et du bras sont ajourées. S1 perd 280 g, S2 en perd 188. Les vis de la platine de J2, de J3 et des couvercles du bras changent. La résistance n’est pas recalculée. [Masses, vis et contrôles](3d-builds/allegement/README.md).
- **Pince redessinée, dans 3D Builds** · Elle remplace A06. Le doigt mobile passe par-dessus l’objet et deux gants en TPU couvrent les doigts. En simulation, elle tient des objets de 1 à 75 mm et un verre de 500 g. Le servo de J5 devient un STS3250 et le couple de J7 est limité à 50 %. J1 monte à 105 % de son couple nominal au banc, ce qui est trop. Rien n’est imprimé. [Méthodes, résultats et montage](3d-builds/pince/README.md).
- **Montage complet, dans 3D Builds** · Nano se monte en 14 sachets et 122 étapes, du socle au bras, et se démonte dans l’ordre inverse. Chaque vis, prise et pièce a été essayée avec une main simulée, et 20 réparations rejouées sur le robot fini. [Schéma 3D](3d-builds/montage/schema.html), [film avec les outils](3d-builds/montage/film.mp4), [plans à imprimer](3d-builds/montage/plans.pdf) et [étude](3d-builds/montage/README.md)
- **Socle sans ventilateur, dans 3D Builds** · Une tôle d’aluminium porte la carte mère et le calculateur et les refroidit. Un tampon thermique relie chaque moteur de roue au plancher. Tous les câbles du socle passent en gaines, une prise à chaque bout, et l’arrêt d’urgence a la sienne. Calculé à 63 °C pour la puce et 59 °C pour les moteurs de roue, en effort à 30 °C. Rien n’est mesuré. [Chaleur, câblage et contrôles](3d-builds/thermique-cablage/README.md).
- **Reste à reporter** · Percer la selle et le pont en Ø 22 à X 146 pour les câbles. Percer aussi les passages des trois petits fils de capteur et de verrou dans les parois.

Du sol au sommet du S, les maillages donnent 771 mm en position repliée et 1 282 mm en position déployée. Les anciens STL donnaient 770 et 1 288 mm. L’écart vient des joues de la fourche S3. L’axe de J3 reste à 1 245 mm en position déployée.

Uniquement lors de la préparation d’un push autorisé qui change la forme du robot, relancer `gen_plan_3d.py` depuis le dossier `robot`, avec le STEP goBILDA qui sert aussi à `socle/draw.py`. L’assemblage est décrit dans `gen_views.py`, `gen_capteurs.py` et `socle/`. Les commandes figurent en tête des scripts.

## Socle monobloc de 65 × 27 cm

[Plans · Pièces · B1](nano-bom.html#sheet-B01) et le repère B1 du plan général ouvrent les mêmes [13 planches et le détail V05](socle/ossature.pdf). La vue 12 des composants apparaît en premier. Le PDF garde la numérotation d’origine et ajoute la coupe de V05 en page 14. Les cotes sont en mm. Les éclatés séparent les pièces pour montrer leurs interfaces. Les planches servent à étudier les assemblages. La visserie, les portées et les jeux restent à définir avant fabrication.

### B01 · Ossature et traction · Étude 02

Les planches 01 à 04 montrent le châssis nu. Les planches 05 à 09 détaillent chaque module de traction jusqu’aux roulements des galets. Les planches 10 et 11 montrent la liaison avec S1. Les deux dernières situent les composants et les connexions. L’étude 01 avec habillage et ses gabarits reste archivée à part.

Je garde l’aluminium pour le plancher, les tubes, le pont et les joues. La selle en PETG répartit l’appui du pied. Une variante à pièces imprimées devra reprendre les mêmes efforts et conserver le serrage des douilles. La [déformation sous charge du PETG imprimé](https://www.mdpi.com/2073-4360/17/15/2075) dépend du temps et de l’orientation des couches.

- **Plancher** · Une tôle de 4 mm conserve la face supérieure à Z 32. Le centre mesure 396 × 228 mm. Les deux extensions de 104 × 156 mm reçoivent les entraînements. Les quatre paliers externes R04 et leur reprise sur le plancher restent à dimensionner. Vérifier la flexion des extensions et la garde de 24 mm sous les têtes de vis.
- **Pied de S1** · L’appui est à 146 mm du centre vers S1, soit X −146 dans le simulateur. Les deux axes transversaux proposés sont à 124 et 168 mm du centre vers S1, aux hauteurs 204,3 et 230,5 mm. Les deux joues de 5 mm laissent 113 mm entre elles. Des douilles de 113 × Ø 12, alésage 6,6 mm, reprennent le serrage des M6. Les deux axes traversent environ 79 mm de vide dans le STL d’origine. Créer des bossages reliés aux nervures, ajuster la longueur des douilles, vérifier l’appui et le jeu latéral avant le perçage. Aucun filetage structurel dans le PETG.
- **Pont et longerons** · Pont de 76 × 216 × 6 mm à Z 112–118. Quatre entretoises de 20 × 20 × 50 mm au-dessus des tubes de 380 × 20 × 30 mm, épaisseur 2 mm. Entraxes des tirants 52 × 192 mm. Les douilles internes des longerons protègent les parois au serrage. Contrôler le matage des trous, la torsion, les pieds des joues, le desserrage et la fatigue.
- **Lest et alimentation** · Retenir le lest de 375 × 160 × 17 mm au plancher par quatre vis et des butées à définir. Centre à Z 40,5. Au-dessus, isolant de 2 mm puis volume batterie à Z 51–126. Garder les sorties de câble à l’écart du pont, à 2 mm de la réservation. Prévoir un maintien et un accès propres au pack. Le passage des faisceaux de S1 et la dissipation sous le pont restent à vérifier.
- **R01** · Les vues utilisent le [modèle fabricant goBILDA](https://www.gobilda.com/content/step_files/3213-3606-0002.zip) sans les marquages. Les 10 galets de chaque roue tournent sur 20 roulements. Le moyeu proposé prend quatre des perçages sur un carré de 16. Vérifier les têtes de vis et la retenue.
- **R02** · Le [plan Feetech, page 6](feetech/fiches/ST-3215-C018.pdf#page=6) donne le profil et la sortie 25T. Par rapport au jumeau, les moteurs reviennent de 20 mm vers le centre. La demi-profondeur vaut 18,25. Le bout de sortie est donc à |Y| = 37,25 + 18,25 = 55,5. Le bord réservé de la roue est à 102 − 19 = 83. Il reste 27,5 entre les deux. Les extrémités opposées laissent 38 mm entre elles, hors connecteurs. Vérifier le rayon de courbure des fils.
- **R04** · Le manchon entraîne l’arbre de 8 mm. Le palier contient deux roulements de 8 × 16 × 5 et se visse sur le plancher. Sa largeur de 14 mm le place entre |Y| = 68 et 82. Vérifier le millimètre nominal jusqu’à l’enveloppe de roue, l’alignement et la possibilité de monter le manchon. Définir les épaulements, la retenue axiale et la liaison arbre-bride. Le freinage et les efforts latéraux sur les deux roulements restent à calculer.
- **Cartes** · C02 et les deux C04 sont schématiques. La vue de dessus retire le pont pour montrer la place des cartes. Les liaisons indiquent les fonctions. Vérifier les protections, le brochage, les retours de masse et le passage réel des câbles.

**Contrôle géométrique.** Le générateur vérifie les intersections nominales entre les groupes du module de traction sur un coin, roue et plancher inclus, avec un seuil de 0,001 mm³. Les trois autres coins sont construits par symétrie. Ce contrôle statique exclut les contacts internes à chaque groupe, les tolérances, les mouvements, les câbles et la déformation sous charge. Les masses et positions du jumeau restent celles de la référence. Peser l’ossature et les quatre modules complets avant de reprendre le calcul de stabilité.

**Charge au pied.** Les [16 trajectoires](socle/charges.csv) donnent 14 628 états commandés. Le moment de flexion est la norme des moments de pesanteur autour de deux axes horizontaux passant par le centre de la selle. Le calcul inclut S1, J1, toutes les masses supérieures et la charge de 500 g lorsqu’elle est portée. Il exclut le socle, la dynamique, les chocs et les efforts de contact. Le maximum de 21,36 N·m concerne deux variantes canapé N2. Le poids vertical maximal vaut 44,75 N. Ces valeurs décrivent la sollicitation. La rigidité, les contraintes et la durée de vie restent à vérifier.

Depuis `robot/`, avec Chrome et `playwright-core`, régénérer les mesures et les planches. Passer le chemin du fichier `3606-0000-0096 assembly.STEP` extrait de l’archive goBILDA. Le PDF utilise directement les dessins vectoriels de la fiche.

```sh
node mujoco/poses.cjs /tmp/nano-foot-load.json
uv run --python 3.12 --script socle/loads.py /tmp/nano-foot-load.json
uv run --python 3.13 --with cadquery==2.7.0 --with trimesh --with shapely --with scipy --with networkx --with rtree python socle/draw.py "3606-0000-0096 assembly.STEP"
node socle/print.cjs
```

### Socle de référence du simulateur

Ouvrir [le test du monobloc](nano-s.html#monobloc) ou choisir **Stabilité → Tester le monobloc**. Le panneau démarre à 500 g de charge et 2 kg de lest pour montrer le cas limite. Le curseur de largeur de l’étude comparative est indépendant de la géométrie 3D et des résultats du monobloc. Les anciens liens `#fin` et `#socles` mènent au même test.

Les centres des roues sont à 33 mm des flancs. Chaque roue et son moteur ont été décalés de 35 mm vers l’extérieur par rapport à la coque de 20 cm. Le plateau central mesure 396 × 228 mm et ses deux extensions 104 × 156 mm. La coque et le plateau gardent les masses estimées du premier modèle en attendant la pesée.

### S1 à S3 · Tube en PETG HF

Les pièces à imprimer sont dans `corps/`, dans le repère du robot. `corps/exporter.py` les tire du projet 3D Builds de Nano S. `nano_corps.py` les assemble pour le plan 3D et les fiches.

| Fiche | Arc | Encombrement (mm) | Volume | Découpe | Filament | Impression |
|---|---:|---|---:|---:|---:|---:|
| [S1 · section fixe](nano-bom.html#sheet-S01) | 165° | 305 × 112 × 605 | 1 310 cm³ | 4 pièces | 1 277 g | 34 h 34 |
| [S2 · section basculante](nano-bom.html#sheet-S02) | 88° | 305 × 112 × 305 | 650 cm³ | 2 pièces | 695 g | 20 h 43 |
| [S3 · fourche](nano-bom.html#sheet-S03) | 99° | 345 × 112 × 294 | 606 cm³ | 2 pièces | 604 g | 17 h 10 |
| Couvercle porteur de J1 | | 108 × 112 × 32 | 66 cm³ | 1 pièce | 80 g | 2 h 20 |
| Couvercle porteur de J2 | | 32 × 112 × 108 | 64 cm³ | 1 pièce | 76 g | 2 h 10 |

Bambu Studio estime l’impression sur X2D (buse de 0,4 mm, PETG HF, couches de 0,20 mm, 8 parois, gyroïde à 25 %, sans supports), une pièce par plateau, debout. `s3_1` fait 264 mm debout et dépasse les 261 mm de l’imprimante : elle est comptée inclinée, à 236 mm. Aucune pièce n’est encore imprimée ni pesée.

`slice_sections.py` refait ces estimations. `gen_s1_plan.py s1 s2 s3` trace les vues des fiches. `gen_plan_3d.py --corps` remet le corps à jour dans le plan 3D sans refaire le socle ni le bras.

**À reporter** · Les simulateurs utilisent encore les masses et les STL de l’ancienne ossature décrite ci-dessous.

### Ancienne ossature organique · STL des simulateurs

Les trois arcs ont un rayon médian de 261 mm et une section nominale de 96 × 112 mm. Les coques ont une paroi nominale de 11 mm. Les ajours se prolongent sur les deux faces et les deux courbures.

| Fiche | Arc | Encombrement (mm) | Ajours | Volume du STL | Tronçon d’essai de 35,25° |
|---|---:|---|---:|---:|---|
| [S1 · section fixe](nano-bom.html#sheet-S01) | 165° | 305 × 112 × 604 | 59 | [1 430 cm³](s1/s1-petg.stl) | [Milieu de l’arc](s1/s1-essai.stl) |
| [S2 · section basculante](nano-bom.html#sheet-S02) | 88° | 304 × 112 × 304 | 36 | [894 cm³](s2/s2-petg.stl) | [Milieu de l’arc](s2/s2-essai.stl) |
| [S3 · fourche](nano-bom.html#sheet-S03) | 99° | 356 × 112 × 300 | 24 | [1 084 cm³](s3/s3-petg.stl) | [Jonction du pont et des joues](s3/s3-essai.stl) |

S1 garde son appui plein sur la selle. S2 garde ses deux extrémités pleines côté J1 et J2. Le pont ajouré de S3 va de 1° à 65°. Les deux joues pleines de 15 mm se prolongent jusqu’à 100° et laissent 82 mm pour J3.

Les STL sont des modèles d’étude en millimètres. Vérifier les supports, peser chaque impression et tester la rigidité avant de définir la découpe et les fixations. Les masses et les calculs de stabilité ci-dessous restent ceux de la forme initiale.

Bambu Studio estime l’impression sur X2D (buse de 0,4 mm, PETG HF, couches de 0,20 mm, 4 parois, gyroïde à 10 %, sans supports). Aucune section ne tient sur le plateau de 256 mm : chaque arc est coupé en tronçons égaux, imprimés debout, un par plateau.

| Fiche | Découpe | Filament | Impression |
|---|---:|---:|---:|
| S1 | 4 pièces | 726 g | 28 h 25 |
| S2 | 2 pièces | 444 g | 16 h 59 |
| S3 | 3 pièces | 501 g | 17 h 40 |

`gen_s1.py s1 s2 s3` produit ces maillages.

### Simulation du S imprimé avec 500 g en pince

Ouvrir [S imprimé · 500 g](nano-s.html#impression) ou utiliser le bouton du même nom sur la vue du socle. Choisir le profil d’impression et le coude, puis **Voir ces masses en 3D** pour examiner la bascule à sa marge statique minimale. Les réglages s’appliquent aux trajectoires et aux poses enregistrées. **Réinitialiser les masses** rétablit les hypothèses initiales, à vide et sans lest. Le comparateur reste indépendant des curseurs manuels.

La simulation estime la masse du S à partir des contours et des arrondis de la maquette. Elle suppose du [PETG HF à 1,28 g/cm³](https://apple-tree.co.jp/wp/wp-content/themes/appletree/uploads/bambulab/datasheet/Bambu_PETG_HF_TDS_EN.pdf#page=2). Pour chaque section, on calcule le volume extérieur et celui du noyau après retrait de l’épaisseur de paroi sur toutes les faces. La matière occupe la paroi et la fraction du noyau donnée par le remplissage. Le même calcul sur les moments des volumes donne le centre de masse. S3 comprend un pont central de 82 mm et deux joues de 15 mm, chacun avec ses propres parois.

| Paroi et remplissage | S1 fixe | S2 | S3 | S complet | Haut mobile hors objet | Lest minimal à 27 cm | Lest minimal à 23 cm |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1,2 mm et 5 % | 956 g | 519 g | 666 g | 2,141 kg | 3,790 kg | 6,33 kg | 11,80 kg |
| 1,6 mm et 10 % | 1 579 g | 852 g | 1 005 g | 3,436 kg | 4,462 kg | 7,52 kg | 13,72 kg |
| 2 mm et 15 % | 2 186 g | 1 176 g | 1 327 g | 4,689 kg | 5,108 kg | 8,63 kg | 15,53 kg |

Ces résultats historiques précèdent le trajet de la table à l’évier. Ils utilisent les 11 227 positions de l’étude initiale, un objet de 500 g et le coude de 405 g. Les minima de lest sont arrondis au centième de kg supérieur. S1 reste sur le châssis. Le haut mobile inclut S2, S3, J2, J3 et le bras. Les centres des roues sont à 33 mm des flancs dans les deux largeurs. Seule la coque de 27 cm est dessinée en 3D.

**Résultat avec 1,6 mm et 10 % à 27 cm** — Avec le lest précédent de 5,5 kg, la masse totale atteint 19,239 kg avec l’objet. La marge minimale est de +21,2 mm à l’arrêt, +16,1 mm en alourdissant le haut de 10 % et +0,8 mm avec le freinage simulé. Le cycle de pliage et les deux bascules canapé manquent les objectifs. Les scénarios table, vitre, lave-vaisselle, linge et chaussures les atteignent. Avec 8 kg de lest, les trois marges passent à +30,5, +25,8 et +12,0 mm pour 21,739 kg au total. Ces chiffres ne valident pas la faisabilité du lest à 40 mm du sol.

**Masses et moteurs du plan** — Le profil **Plan · trancheur + 15 %** reprend le filament mesuré au trancheur, augmenté de 15 % pour les inserts, la visserie et les câbles : S1 835 g, S2 511 g et S3 576 g. J1 à J4 utilisent chacun un [Feetech ST-3200-C001](nano-bom.html#bom) de 210 g. J1, J2 et J3 ajoutent 270 g de réducteur, palier, verrou et vis, soit 480 g par axe. J4 ajoute 90 g de montage, soit 300 g. Les trois réducteurs 3:1 donnent 17,66 N·m en sortie et l’entraînement direct au coude 6,54 N·m. Le poignet, le roulis et les roues gardent le ST-3215 de 0,98 N·m nominaux. Le lest passe de 8 à 10,8 kg pour compenser ces masses en hauteur. Le modèle MuJoCo pèse 21,61 kg à vide. La nomenclature suit le modèle 3D actuel et donne 22,83 kg : S1 1 469 g, S2 799 g, S3 695 g et les couvercles 92 et 87 g. Avec ces masses, le banc garde 27,4 mm de marge à l’arrêt et 15,5 mm au freinage, et J1 monte de 95 à 98 % de son couple nominal.

Avec ces masses, 10,8 kg de lest et 500 g en pince sur la base de 27 cm, le lave-vaisselle fixe les marges minimales des 13 trajectoires et 4 poses de l’étude Feetech. Il reste 30,1 mm à l’arrêt, 25,7 mm avec le haut alourdi de 10 % et 14,9 mm si on applique en plus le freinage théorique. Les objectifs de 20 et 10 mm sont tenus. Les maxima de maintien atteignent 15,60 N·m à J1, 6,66 à J2, 8,23 à l’épaule, 3,59 au coude et 0,83 au poignet. Avec le haut alourdi, J1 monte à 95 % de son couple nominal. MuJoCo rejoue désormais les charges de 0, 250, 500, 750 g et 1 kg. Jusqu’à 500 g, aucun moteur ne sature. Au-delà, le poignet J5 sature le premier : à 750 g pendant la vitre, le pliage et les poses canapé N2, avec 83 à 287 mm d’écart. À 1 kg, J1 sature aussi sous le canapé. J2 et J3 ne saturent dans aucun essai. Le simulateur affiche une alerte rouge quand la stabilité statique ou un moteur dépasse sa limite.

Il s’agit d’une estimation géométrique avant tranchage. Les logements de moteurs, la découpe des pièces pour le plateau d’impression, les raccords, les renforts et les câbles modifieront les masses et leurs centres. Comparer les résultats au trancheur puis aux pesées. La rigidité, les liaisons et la tenue des couches sous charge restent à tester. Les résultats de collision de la maquette initiale ne couvrent pas le nouveau moteur de coude.

### Effet du lest à 500 g avec les masses initiales (étude historique)

| Lest centré à 40 mm du sol | Marge statique minimale | Haut alourdi de 10 % | Haut alourdi et freinage |
|---|---:|---:|---:|
| 0 kg | −2,4 mm | −8,3 mm | −27,4 mm |
| 2 kg | +11,7 mm | +6,3 mm | −10,5 mm |
| 5,5 kg | +29,1 mm | +24,3 mm | +10,3 mm |
| 6 kg | +31,0 mm | +26,4 mm | +12,6 mm |

Le calcul donne **5,45 kg de lest** au minimum pour viser 20 mm à l’arrêt et 10 mm au freinage avec les masses mobiles majorées. Le cas à 5,5 kg donne une masse totale estimée de **18,25 kg avec l’objet** et seulement 0,26 mm au-delà de l’objectif de freinage. Ce sont des hypothèses à tester. Le lest n’est pas intégré au modèle 3D et son volume disponible reste à vérifier. Les objectifs de marge sont des choix d’étude.

Dans cette série antérieure au transport du mug, les mouvements limitants sont l’ouverture, le repli et les deux bascules vers le canapé. Les trois scènes automatiques avec le S vertical atteignent les objectifs de marge à 500 g avec 2 kg de lest. La pose canapé d’origine reste en collision, même si sa marge est positive.

### Calcul et limites

- Les 12 529 positions comprennent treize trajectoires échantillonnées tous les 20 ms, douze instants juste avant les déposes et quatre poses fixes. Les trajectoires couvrent le cycle de pliage, les deux sens de bascule sous le canapé, les deux transferts depuis la table, la vitre, le lave-vaisselle et les trois postures pour le linge et pour les chaussures. Les quatre poses sont les deux codes reçus et leurs variantes. La pose canapé d’origine reste en collision avec l’assise. Les trajets vers les poses fixes ne sont pas inclus.
- Pour le verre, le mug, le linge et les chaussures, la charge correspond à un seul objet et ne compte que de la prise à la dépose. Pour le pliage, le nettoyage et les quatre poses fixes, elle est placée à 145 mm du poignet. Ce test ne vérifie pas qu’un objet puisse rester dans la pince pendant le rangement.
- Le comparateur part des masses initiales sans lest. Le test de sensibilité ajoute 10 % aux sections 2 et 3, à J2, à l’épaule, aux segments du bras, au coude, au poignet et à la pince. La masse de l’objet ne change pas.
- Pour chaque axe, avec `D` le demi-entraxe, `m` la masse sans lest, `q` la coordonnée horizontale de G, `z` sa hauteur et `B` le lest, la marge vaut `D − (m × |q| + (m × z + B × 40) × a / 9,81) / (m + B)` en mm. On prend le minimum sur les deux axes et toutes les poses. Le freinage applique une accélération horizontale défavorable de 0,5 m/s² à chaque pose figée. Ce calcul quasi statique ignore les accélérations articulaires, les chocs, le glissement et le déplacement du point de contact des galets.
- Le contrôle FCL de la coque de 27 cm face aux sections mobiles et au bras couvre les treize trajectoires tous les 100 ms et les quatre poses fixes. Le plus petit jeu échantillonné vaut 13,8 mm pendant le repli ou l’ouverture. Pour la pose table réorientée, la distance minimale entre la coque et les boîtes englobantes des pieds de table est de 94,3 mm. Ce contrôle exclut les câbles, les fixations, les tolérances et les instants intermédiaires.

- Avec 500 g, les couples de maintien nominaux atteignent 15,60 N·m sur J1 et 8,23 N·m à l’épaule. L’élargissement et le lest ne réduisent pas ces efforts. Mesurer les masses et les réactions aux roues, puis vérifier les couples, la prise et le freinage sur prototype retenu avant d’en déduire une charge admissible. Les [essais du NIST sur un manipulateur mobile](https://www.nist.gov/publications/mobile-manipulator-stability-measurements) illustrent l’effet d’une charge déportée pendant les déplacements.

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

## Implantation de référence du simulateur avant l’étude B1

| Élément | Dimensions ou hypothèses |
|---|---|
| Coque | 650 × 270 mm. Hauteur au centre de 113 mm hors roues. |
| Roues envisagées | 4 [goBILDA Ø 96 mm](https://www.gobilda.com/96mm-mecanum-wheel-set-70a-durometer-bearing-supported-rollers/), deux de chaque orientation. Largeur d’environ 37,2 mm sur le modèle STEP pour 38 mm réservés. |
| Entraxes | 500 mm dans la longueur et 204 mm dans la profondeur. |
| Moteurs envisagés | 4 [Feetech ST-3215-C018](https://www.feetechrc.com/Data/feetechrc/upload/file/20240507/6385067068652648096680943.pdf) de 12 V. Enveloppe de 45,23 × 36,5 × 24,73 mm, arbre vers la roue. |
| Jeux nominaux | 78 mm entre moteurs opposés. Avec des parois de 8 mm, il reste 6 mm entre roue et flanc à hauteur d’axe. Les découpes du plateau laissent 4 à 5 mm autour des roues. |
| Batterie | 97 mm utiles au centre après retrait de 8 mm de plancher et 8 mm de couvercle. La batterie de 172 mm du premier plan dépasse de 75 mm. Le bloc vert de 220 × 140 × 75 mm est une réservation, sans capacité ni autonomie garanties. |
| Électronique | 76 × 94 mm pour le calculateur et 70 × 45 mm par carte de commande. La distribution électrique et les câbles restent à placer. |

### Réutiliser la commande de XLeRobot

Le [contrôleur Mecanum de référence](https://github.com/Vector-Wangel/XLeRobot/blob/main/software/src/robots/xlerobot_mecanum/xlerobot.py) utilise le deuxième bus et les identifiants 7, 8, 9 et 10 dans l’ordre des colonnes du tableau. Pour adapter sa géométrie à Nano, les valeurs nominales en mètres sont `wheel_radius_m = 0.048`, `half_wheelbase_m = 0.250` et `half_track_m = 0.102`. Vérifier l’ordre des moteurs et les signes de `base_wheel_signs` sur le montage réel. La maquette HTML calcule les rotations à l’écran et ne pilote aucun moteur.

## Ce que les essais établissent

Le contrôle géométrique de la version `5c7ef96` a porté sur 301 positions du bras et du S, hors surfaces de liaison. Aucun contact n’a été détecté entre les pièces testées. Le plus petit jeu mesuré est de **7,3 mm entre le bras et la fourche**. Ce résultat porte sur les positions échantillonnées et ne valide pas les mécanismes internes du socle.

La démonstration du socle dans la page Simulation montre les roues à 0,10 m/s en translation et le socle à 20°/s en rotation. Le sol défile sous le châssis. Le modèle suppose un sol plan sans patinage et n’anime pas la rotation individuelle des galets.

### À vérifier sur le prototype physique

1. Adapter les moyeux et les paliers aux roues choisies. Contrôler les dégagements sur un tour complet avec les fixations, les connecteurs et les câbles en place.
2. Vérifier la charge sur chaque roue, le couple disponible et la stabilité au freinage, d’abord bras rangé puis avec un déport progressif. Les 204 mm entre les roues dans la profondeur limitent la marge de stabilité.
3. Comparer un trajet droit et un déplacement latéral de même longueur. Mesurer la dérive, les vibrations et l’énergie consommée. La [consommation dépend de la direction de déplacement](https://www.mdpi.com/2073-8994/11/11/1372). Le passage d’un galet au suivant peut [provoquer des vibrations](https://www.mdpi.com/2075-1702/10/10/886).
4. Tester d’abord un sol dur et lisse, puis les tapis et les petits seuils. Vérifier que les galets restent libres et que les cheveux ou la poussière ne bloquent pas leurs axes.
