# Nano S · Suivi du prototype

Objectif · Porter 500 g sans basculer. À vérifier sur le vrai robot.

En simulation · Comparer les emplacements des capteurs avant achat.

Au banc · Tester deux moteurs ensemble avant d’acheter les autres.

## Construire

- [ ] Lire le dossier · [Dossier de construction](prototype/README.md)
  - Achats, impression, câblage, notice, logiciel, essais et preuves. Tout est calculé, rien n’est mesuré.
- [ ] Passer la première commande · [Achats](prototype/1-achats/ACHATS.md)
  - 1 084 €. Un seul gros moteur, de quoi l’essayer et toutes les vis.
- [ ] Réussir E3 avant d’acheter la suite · [Plan d’essais](prototype/6-essais/PLAN.md)
  - Le gros moteur tient le poids de Nano 30 minutes sans chauffer. Sinon, rien d’autre ne se commande.

## Plans et pièces

- [x] Dessiner Nano · [Plans d’ensemble](nano-bom.html#ensemble)
  - Le plan 3D montre le tube du S, ses couvercles à J1 et J2, le bras et le socle de 65 × 27 cm. Le sommet du S est à 771 mm du sol en position repliée et à 1 282 mm en position déployée.
- [x] Adapter le bras · [Plan du bras](nano-bom.html#ensemble)
  - Les deux parties du bras mesurent ensemble 72 cm, sans la pince.
- [x] Choisir les roues · [Ossature du socle](nano-bom.html#chassis) · [Simulateur](nano-s.html)
  - Vus du dessus, les galets des quatre roues forment un X. Nano peut rouler de côté sans tourner.
- [x] Dessiner l’ossature roulante · [Socle B1](nano-bom.html#sheet-B01) · [13 planches et le détail V05](socle/ossature.pdf)
  - Les coupes et les éclatés montrent la jonction S1, les quatre entraînements, les galets, le lest, les cartes et leurs liaisons.
  - Le [calcul de pesanteur](socle/charges.csv) donne jusqu’à 22,0 N·m en flexion sur les 16 trajectoires. La tenue de l’assemblage reste à vérifier.
- [x] Choisir les moteurs · [Étude Feetech](nano-feetech.html)
  - On a retenu deux modèles Feetech pour les onze moteurs de Nano.
- [x] Préparer les plans · [BOM](nano-bom.html#bom)
  - Les dimensions et la liste des pièces sont réunies au même endroit.

- [x] Dessiner la coque et le pied fin · [Coque à clipser](3d-builds/coque/README.md)
  - Le pied a la largeur du S, 117 mm. Les équerres passent à l’intérieur, en acier de 4 mm au lieu de l’alu.
- [ ] Faire vérifier le pied, puis le reporter dans le dossier de construction · [Les équerres dans le S](3d-builds/coque/README.md#les-équerres-passent-dans-le-s)
  - Équerres, goupilles et bas de S1 à remplacer dans les plans, les achats, l’impression et la notice. D’ici là, le dossier garde l’ancien pied.

## Simulateur

- [x] Voir Nano se replier · [Simulateur 3D](nano-s.html)
  - La vue 3D montre comment le bras se range.
- [x] Piloter Nano à la main · [Manuel](nano-s.html#manuel)
  - On peut enregistrer une position et la rejouer.
- [x] Repérer le risque de chute · [Stabilité](nano-s.html#stabilite) · [Portée 3D](nano-s.html#portee)
  - Le simulateur prévient quand Nano risque de basculer.
- [x] Choisir le poids du socle · [Monobloc](nano-s.html#monobloc) · [S imprimé](nano-s.html#impression)
  - Sans le poids ajouté au socle, Nano risque de basculer avec 500 g sous le canapé.
- [x] Simuler les onze moteurs · [MuJoCo 3D](nano-s.html#mujoco) · [Moteurs](nano-s.html#moteurs)
  - On peut comparer le geste demandé au mouvement obtenu.
- [x] Limiter les mouvements · [Manuel](nano-s.html#manuel) · [Méthode](mujoco/README.md)
  - Le simulateur bloque les angles qui vont trop loin.
- [x] Tester le bras avec différentes charges · [Rapport MuJoCo](mujoco/validation.html)
  - Les 96 essais simulés jusqu’à 500 g passent, mais une articulation atteint sa limite.
- [x] Réunir les documents · [Dossier ZIP](nano-documentation.zip)
  - Les plans et les résultats sont consultables hors ligne.

## Gestes simulés

- [x] Passer sous le canapé · [De côté](nano-s.html#n2-side)
  - La pince atteint 59 cm sous le canapé en venant du côté opposé.
- [x] Porter un verre de la table au comptoir · retiré du simulateur
  - Prise à 75 cm, 1 m de transport, dépose à 90 cm.
- [x] Porter un mug de la salle à manger à l’évier · [Débarrasser la table](nano-s.html#n2-desk)
  - Nano lève le mug de 24,5 cm, roule sur 2,40 m et le pose debout au fond de la cuve.
- [x] Nettoyer une vitre · [Vitre](nano-s.html#vitre)
  - Nano suit le battant gauche d’une fenêtre haussmannienne de 2,71 m. La pince atteint 2,03 m. Les 27 derniers centimètres du vitrage du battant et l’imposte restent hors de portée.
- [x] Charger le lave-vaisselle · [Évier vers panier bas](nano-s.html#lave-vaisselle)
  - Socle fixe. Nano saisit le mug dans l’évier, tourne le haut du S de 60° vers la gauche et le dépose dans le panier du bas.
- [ ] Vérifier sur le prototype la tenue du mug mouillé, le maintien du socle et le passage au-dessus du bord de l’évier.
- [x] Déposer une serviette dans un bac · [Linge](nano-s.html#linge)
  - Nano sort une serviette du tambour ouvert, tourne le haut du S de 50° et la dépose dans le bac. Le socle reste fixe.
- [ ] Tester la prise du linge après essorage et mesurer la réserve du poignet à différentes hauteurs de pile.
- [x] Déplacer deux chaussures · [Chaussures](nano-s.html#chaussures)
  - Nano les déplace une par une sur 80 cm.
- [x] Rouler de la cuisine au salon · [Cuisine → salon](nano-s.html#salon)
  - 3,86 m en 28 s, bras replié. Aucun moteur ne sature. Les roues tournent à 38,8 tr/min sur 45 et utilisent 22,7 % de leur couple nominal.
- [ ] Mesurer sur le prototype la vitesse réelle des roues sur parquet et sur tapis.
- [x] Corriger les sept gestes bloqués · [Rapport MuJoCo](mujoco/validation.html)
  - Les sept passent après avoir changé les mouvements, avec les mêmes moteurs.

## Nano AI Lab · Apprentissage en simulation

- [x] 01A · Viser un point · [01A · Cibler](nano-ai.html)
  - Le bras atteint les 128 cibles quand il connaît leur position.
- [x] 01B · Trouver une cible avec la caméra · [01B · Caméra RGB-D](nano-ai-vision.html)
  - En levant le bras pour dégager la vue, Nano passe de 84 à 125 réussites sur 128.
- [x] 02 · Traverser une pièce vide · [02 · Se déplacer](nano-ai-drive.html)
  - Nano réussit les 48 trajets sans obstacle.
- [x] 02.1 · Simuler les roues
  - On a ajouté les 40 petits rouleaux des roues à la simulation.
- [x] Vérifier les résultats
  - On a refait les huit essais avec un calcul plus précis.
- [ ] Changer la position de départ
  - Vérifier que le bras atteint encore la cible quand la caméra manque de précision.
- [x] 03 · Contourner un obstacle imprévu · [Perception](nano-ai-perception.html)
  - Recaler l’odométrie sur le C1 et recalculer la route. Tester un pied de chaise ajouté après le départ.
- [x] Transporter une tasse de la table au panier ouvert en simulation
  - Neuf dépôts géométriques sur neuf avec trois positions et trois sols. Les deux points de stationnement sont connus.
- [x] 04 · [Cartographie et mémoire](nano-ai-memory.html) dans l’appartement simulé
  - Explorer les quatre pièces et revenir au départ. Enregistrer et recharger la grille de 5 cm.
  - Rejouer les trajets avec et sans carte. Tester une chaise déplacée, deux piétons et une porte fermée. [42 essais sur trois adhérences](nano-ai-memory.html#resultats).
- [x] 05 · [Fusion 3D](nano-ai-fusion.html) du C1 et de V01
  - Reconstruire progressivement les surfaces, comparer les vues, mesurer les dimensions et les angles morts. Tester cinq postures sur trois trajets.
- [x] 06 · [Découverte autonome](nano-ai-discovery.html) dans le jumeau
  - Partir sans carte, sélectionner les vues de S3 avec le C1 et mémoriser les points 3D. Recharger la grille 2D et tester quatre trajets vers la cuisine.
- [ ] Compléter le [scénario de premier démarrage](nano-ai-discovery.html#scenario)
  - Définir les surfaces utiles par tâche avant de tester l’objectif de 80 %. Choisir les vues selon la surface à découvrir. Gérer les zones interdites et faire confirmer les objets incertains.
  - Comparer les positions du socle, la portée, les collisions et les efforts des moteurs. Conserver les postures validées et distinguer les changements durables des obstacles temporaires.
- [ ] Valider la transition vers le repli compact avec la pince et la charge
  - Mesurer les couples, la stabilité et les masques de V01 pendant la rotation de S3. Chercher des points de vue pour le plan de travail et le lave-vaisselle.
- [ ] Tester la localisation après un départ inconnu et des rotations du socle
  - Varier les heures de passage des piétons et les plans. Mesurer les arrêts inutiles et les erreurs de position avant les essais réels.
- [ ] Vérifier la prise en dynamique
  - Simuler les contacts des doigts, le glissement, les collisions du bras et la vue masquée de V01. Vérifier les passages étroits avec le bras déployé.

## 02.1 · Déplacements simulés

En simulation, Nano replié réussit 6 essais sur 8. [Voir les essais](nano-ai-rollers.html)

- [x] Avancer tout droit
  - Après 1,24 m, Nano s’arrête à moins de 1,5 cm de la cible.
- [x] Rouler de côté
  - Nano se décale de 76 cm sans tourner.
- [x] Faire un quart de tour
  - Nano termine son quart de tour à moins de 5 mm de son point de départ.
- [x] Rouler sur un sol glissant
  - Nano atteint la zone visée de justesse, à 1 mm de sa limite.
- [x] Freiner
  - Nano avance encore de 1,5 à 1,8 cm après l’ordre d’arrêt.
- [x] Monter sur un tapis
  - Nano passe sur un tapis simulé de 4 mm, sans franges.
- [ ] Franchir un seuil de 5 mm
  - Selon la position des roues, Nano passe ou se bloque.
- [ ] Franchir un seuil de 12 mm
  - Nano reste bloqué de face. Prochain essai en diagonale.

## Perception · Placer les capteurs avant achat

Prochain essai proposé · Relier la détection du vide [V11](nano-bom.html#v11) au mode [Découverte](nano-ai-discovery.html). Le freinage au bord reste limité au scénario de marche de l’exercice 03.

- [x] Comparer les emplacements de V01 et V02 · [Plans des deux caméras](nano-bom.html#vision)
  - [Champs sur la table et la vitre](nano-bom.html#champs) · À 8 s sur la vitre, V02 voit un repère à 5 cm du doigt. Le point de contact est masqué.
  - V01 sur S3 à 135°, visée à 45°. Sur 128 cibles de contrôle, bras relevé, 95 atteintes contre 12 à 150°. [Contrôle IA](ai/camera-holdout.csv)
  - V02 dans la paume à X 94, Y +5, Z 0 mm. Le point reste visible sur 9 transports. Seul le voisinage est visible sur 6 passes de nettoyage. [Essais](camera-coverage.csv)
- [x] Vérifier la visée vers le haut avec J1 et J2 · [Note de conception](nano-bom.html#inspection-hauteur)
  - Bras dégagé et pince vide, les trois postures donnent une ligne de vue libre vers une cible dans l’axe à 2,40 m de hauteur.
- [ ] Tester le cycle complet d’inspection en hauteur sans ajouter de caméra
  - Simuler l’aller et le retour avec le mobilier, les câbles, les masses et les efforts dynamiques. Vérifier le volume balayé et la stabilité avec le plumeau.
  - Repérer une lampe, une étagère ou le haut d’une vitre avec V01. Mesurer l’erreur après changement de posture, la portée réelle de l’outil et le masquage de V02 par le plumeau.
- [ ] Valider le berceau de V01 et l’alimentation commune · [Section haute](nano-bom.html#section-haute)
  - Vérifier les ouvertures, la tenue thermique et la rigidité de S3. Mesurer les pointes USB simultanées avec le Pi 5.
- [ ] Valider la caméra RGB et son câble dans la paume · [Détail pince](nano-bom.html#pince-detail)
  - Contrôler le logement de J7, la visée à 13,7° de l’axe X, la netteté à 30 mm et la torsion dans J6. Rejouer les trajectoires et le pliage avec les supports et les câbles, puis recalculer le couple de J5.
  - Calibrer et synchroniser les deux flux avec les articulations. Vérifier la reconnaissance des objets entiers, les reflets et l’effort de contact sur la vitre et sous le canapé.
- [ ] Comparer V01 seule au duo V01 et V02 pour [l’IA](nano-bom.html#ia)
  - Adapter la configuration XLeRobot au bras de Nano S. Relier le SDK Orbbec à LeRobot et vérifier la capture simultanée avec V02 sur le Pi 5.
  - Enregistrer les mêmes démonstrations avec les deux vues. Comparer les prises réussies et les pertes de vue sur des objets absents de l’entraînement.
- [x] Intégrer le [LiDAR V05](nano-bom.html#v05) à la [planche 12 du socle](nano-bom.html#sheet-B01)
  - Faisceau à 153 mm du sol. Le pied de S1 masque 11,1° dans les deux poses étudiées avec un passage optique idéal.
- [ ] Valider le passage optique de V05
  - Mesurer la transmission et les reflets de la bande sombre. Contrôler les changements de pente, la connexion UART, le 5 V et les masques pendant le pliage avec les supports et les câbles.
- [x] Comparer V06 sur 100 trajets latéraux · [Protocole](ai/README.md)
  - Avec six ou huit capteurs, vingt arrivées sur vingt-cinq. Les cinq positions de la marche restent invisibles.
- [x] Comparer neuf positions de V05 · [Résultats et relecture](nano-ai-perception.html#studies)
  - Tester sur le futur support les deux hauteurs de 135 et 153 mm à X −260 mm. Vérifier les tolérances de montage et la bande optique.
- [x] Traverser un appartement simulé de 52 m² avec et sans deux piétons
  - Quatre arrivées sur six. Les portes de 70 cm bloquent la traversée.
- [x] Tester V11 sur 576 approches avec et sans détection du vide
  - Quatre coins à 190 mm de visée et 9 cm/s donnent 72 arrêts sur 72. Marge minimale de 23 mm.
- [ ] Vérifier V11 sur les angles intermédiaires, les sols sombres, les mesures manquantes et les défaillances de commande
  - Huit angles intermédiaires testés en complément sur trois sols et trois délais. Avec les quatre sondes aux coins, 72 arrêts simulés sur 72 à 9 cm/s. Plus petite marge de cette série, 55,8 mm.
  - Simuler une sonde muette, un retard de freinage et une approche en biais dans l’appartement. Vérifier les dégagements près des roues et la visibilité sous le carénage. Refaire le freinage avec les inerties du bras en charge.
- [x] Ajouter la vue [Perception](nano-ai-perception.html) au jumeau
  - Afficher la couleur et la profondeur de V01. Isoler les échos et les secteurs masqués du C1, puis les distances mesurées par chaque V06. Régler l’écartement et l’angle de V06, le bruit et le retard.
- [ ] Classer les implantations sur les 16 trajectoires · [Scénarios](nano-s.html#scenarios)
  - Éliminer les montages qui gênent le pliage ou le passage des câbles. Rejouer les autres avec du bruit et du retard. Mesurer la durée de perte de vue, l’erreur de localisation en mm et la distance de première détection des obstacles.
  - Revoir chaque échec en 3D. À couverture équivalente, privilégier moins de capteurs et moins de masse au poignet. Confirmer sur le matériel les résultats sur verre et les interférences infrarouges.
- [ ] Simuler les mesures de mouvement et d’effort
  - Prévoir une centrale inertielle au centre du socle et vérifier le retour de position des quatre servos avant d’ajouter des codeurs. Une fois le socle libre de basculer, suivre les forces aux quatre appuis.
  - [V03 · 24 simulations de serrage](nano-efforts.html#v03) réalisées. Après les [dix levées avec V02](nano-control.html#v03), les [huit objets libres](nano-domestic.html#objets) montrent les limites du suivi couleur. Le recentrage, les patins et les contours donnent 27 transports sur 28 en simulation. Mesurer l’adhérence sur bouteille humide et tester les couleurs parasites et les collisions à l’insertion. Étalonner plusieurs ouvertures avec une cellule de force temporaire.
  - [V01, V02 et V03 · Anses, verre et linge](nano-special.html) · 18 scénarios, 18 variantes et 6 pertes de signal simulées. V01 bloque le mug de 175 g et interrompt deux glissements du linge. Vérifier les masquages par le bras, la latence et la distance de freinage. Tester la reprise du linge et la profondeur sur verre sans repère. L’insertion et le linge à plat restent à traiter.
  - [Reprise automatique](nano-recovery.html) · 9 transports supplémentaires sur 56 scénarios simulés. Remplacer le contrôle direct des contacts MuJoCo par une estimation d’appui. Tester le recentrage sans connaître le décalage initial, la dépose du linge plié et une autre prise du mug lourd.
  - [Prise par objet](nano-adaptive.html) · 22 transports sur 33 gestes simulés. Résultat limité aux patins. Tester le mug à 150 et 200 g, la tolérance de pose à 650 g et le repère V02 sur le linge glissant. Estimer les dimensions depuis V01.
  - [Geste complet](nano-motion.html) · À 2 mm, 2 transports sur 33 passent avec les doigts du plan. Ajouter la paume et le retour des moteurs dans la simulation.
  - [Pince A06 · 137 essais](nano-a06.html) · Ancienne pince, remplacée dans 3D Builds. À 0,16 N·m, 26/27 transports sur le mug sec. Revoir la marge J5 à 650 g et le biais de V03. Tester une approche sans choc sur les diamètres 45 et 54 mm. Distinguer déformation du linge et glissement. Vérifier la netteté réelle de V02 de 20 à 30 mm.
  - [V04 · 36 simulations sur vitre](nano-efforts.html#v04) réalisées avec J3 à J5. Après les [onze comparaisons avec régulation](nano-control.html#v04), les [14 approches simulées](nano-domestic.html#approche) couvrent les refus et retraits. Tester le freinage avec inertie, les retards variables et le roulis J6. Étalonner sur banc avant de décider si un capteur à six axes est nécessaire.

## Priorité 1 · Tester les moteurs

- [ ] Essayer deux moteurs avant l’achat complet · [Ordre des essais](nano-feetech.html#bench)
  - Vérifier qu’une seule carte peut commander les deux modèles.
- [ ] Lire les informations des moteurs · [Logiciel](nano-feetech.html#software)
  - Vérifier que chaque moteur indique sa position, sa vitesse et sa température.
- [ ] Tester une perte de connexion
  - Vérifier que le bras ne bouge pas tout seul quand la connexion revient.
- [ ] Redémarrer après une coupure
  - Vérifier que le bras reste en place et retrouve sa position.
- [ ] Mesurer la force du bras
  - Déterminer combien de temps le bras tient une charge sans surchauffer.

## Priorité 2 · Préparer la fabrication

- [ ] Adapter les supports des moteurs · [Implantation](nano-feetech.html#plan)
  - Vérifier que les pièces et les câbles ont assez de place quand le bras se plie.
  - Approfondir les poches de J1 et J2 pour élargir les plis, et choisir les fils de puissance. [Câblage](nano-bom.html#cablage)
  - Faire tourner J1 de ±180° avec tous les câbles et mesurer leur usure.
  - Couper le courant sous charge et vérifier que les verrous de J1 et J2 tiennent. J3 et J4 n’en ont plus : choisir comment ralentir la chute du bras.
- [ ] Finir le câblage en nappes · [Faisceaux et démontage](3d-builds/nappes/README.md)
  - Choisir pour J1 : réduction 4:1, ou charge limitée dans la pose lave-vaisselle. Avec l’ossature allégée et la pince redessinée, J1 est à 105 % au banc.
  - Redessiner la jonction des deux moitiés de S3 : facteur 1,0 pour 2 visés.
  - Dessiner la glissière du LiDAR et le patin de butée de J3.
- [ ] Monter Nano pour de vrai, sachet par sachet · [Schéma 3D](3d-builds/montage/schema.html) · [Étude](3d-builds/montage/README.md)
  - Dessiner ce qui manque : fixations des sondes de côté, de la prise de charge et des capteurs Hall, griffes de la prise de J2, goupilles de montage de J1 et J2.
  - Trouver le roulement 49 × 62 × 8 du réducteur, ou adapter la butée à un 61810. Il porte seul le basculement de J1 et J2.
  - Essayer J1 au levier, 20 N·m puis 53 N·m, avant de poser le S dessus.
  - Casser trois éprouvettes de PETG imprimées debout, 10 000 cycles à 6 MPa : les coques du bras dépassent la limite supposée.
  - Commencer par les gestes notés « place juste » dans l’étude.
- [ ] Essayer le socle sans ventilateur · [Chaleur, câblage et mesures](3d-builds/thermique-cablage/README.md)
  - Mesurer la puissance du Pi 5 avec le vrai logiciel, puis la température de quatre servos de roue après dix minutes de poussée, avec et sans tampon.
  - Dessiner le schéma de la carte mère : arrêt d’urgence à deux canaux, courant d’appel, limiteur à 13 V, fusibles. Régler le convertisseur à 11,5 V.
  - Confirmer la batterie 24 V, puis mesurer les vraies prises avant de plier la tôle.
  - Essayer l’arrêt d’urgence bras tendu, à vide puis avec 500 g : le bras n’a plus de frein.
  - Comparer le bruit d’un ST3215-HS et d’un ST3215-C018 sur la même roue. Les roues font plus de bruit que l’ancien ventilateur.
- [ ] Imprimer et essayer la pince redessinée · [Méthodes, résultats et montage](3d-builds/pince/README.md)
  - Peser la paume, le doigt mobile et les deux gants. Suspendre 1 kg au bout du doigt et mesurer sa flèche.
  - Mesurer le frottement du TPU sur un verre sec, puis mouillé. Mesurer la hauteur et la mise au point de la caméra.
  - Limiter J7 à 50 % dans le servo avant le premier serrage. Visser le capot de J5 avant de faire tourner le bras.
  - Rejouer les simulations longues, qui utilisent encore l’ancienne pince.
- [ ] Vérifier la solidité de l’ossature allégée · [Masses, vis et contrôles](3d-builds/allegement/README.md)
  - Recalculer la résistance des pièces ajourées. Imprimer la pièce 2 de S1, la tordre à la main, puis la charger.
- [ ] Peser le corps de Nano · [S1](nano-bom.html#sheet-S01) · [S2](nano-bom.html#sheet-S02) · [S3](nano-bom.html#sheet-S03)
  - Imprimer le haut de S1 et le couvercle de J1. Essayer le jeu des dents (0,15 mm), le passage des câbles sous la voûte (2,1 mm) et l’arrachement des inserts.
  - Imprimer ensuite le haut de S2 et le couvercle de J2. Marquer J1 et J2 : les deux couvercles sont en miroir.
  - Réduire la pièce de S3 côté J2 : 264 mm debout, pour 261 mm dans l’imprimante. Sinon l’imprimer inclinée.
  - Vérifier le passage des câbles de S2 et les 82 mm entre les joues de S3 avec J3 équipé. Définir les perçages et les fixations. [Coupe de J3](nano-j3.html).
  - Dessiner le train planétaire commun à J1, J2 et J3 en acier, avec déport de denture sur les satellites. Mesurer son jeu, son rendement et sa température.
  - Peser S1, S2 et S3 complètes, puis reporter leurs masses dans les simulateurs. Au trancheur, J1 passe de 95 à 98 % de son couple nominal.
- [ ] Valider un module de traction · [Planches 05 à 09](socle/ossature.pdf#page=5)
  - Confirmer le recul de 20 mm du servo, les 27,5 mm de passage, les prises et le dégagement du palier. Mesurer les portées et contrôler la retenue de l’arbre, du manchon 25T et de la bride.
  - Vérifier les ancrages, les efforts latéraux et le freinage. Tester la rotation complète de la roue et les deux orientations de galets.
- [ ] Valider le pied de S1 · [Planches 10 et 11](socle/ossature.pdf#page=10)
  - Relier les bossages des douilles aux nervures de S1. Vérifier les appuis avant de percer. Dimensionner pont, joues, vis et tirants. Contrôler flexion, torsion, chocs et desserrage.
- [ ] Vérifier le lest, la batterie et les cartes · [Socle B1](nano-bom.html#chassis)
  - Immobiliser les 10,8 kg d’acier, plaque et deux barres latérales, indépendamment de la batterie. Vérifier le passage des câbles, les fixations, le refroidissement, le jeu de 2 mm côté pont et l’accès aux deux cartes TTL.
- [ ] Vérifier l’alimentation et l’arrêt d’urgence · [Énergie](nano-feetech.html#power)
  - Tester les protections quand le bras et les roues fonctionnent ensemble.
- [ ] Alléger le socle
  - Peser B01 et les quatre modules de traction. Actualiser les centres de masse et reprendre les calculs avec la nouvelle position des moteurs.
  - Mesurer combien de poids on peut retirer sans perdre en stabilité.
- [ ] Finaliser la liste des achats · [BOM](nano-bom.html#bom)
  - Confirmer les pièces, les prix et les fournisseurs après les essais.

## Priorité 3 · Tester le robot

- [ ] Assembler Nano par étapes
  - Tester le socle, le corps et le bras séparément pour repérer les problèmes.
- [ ] Régler les articulations
  - Vérifier le sens et les limites de chaque mouvement sur le robot.
- [ ] Tester le trajet complet de chaque geste
  - Vérifier que le bras sort et se range sans rien heurter.
- [ ] Comparer le robot à la simulation
  - Corriger la simulation avec les mesures du vrai robot.
- [ ] Tester la pince et le chiffon
  - Vérifier que les objets ne glissent pas et que le chiffon appuie assez.
- [ ] Rejouer les sept gestes sur le robot
  - Tester à vide, puis avec 250 g et 500 g quand le geste s’y prête.

## Pour plus tard · AI Lab 07 à 11

- 07 · Comprendre la scène — Reconnaître la table, le verre et le lave-vaisselle à partir des capteurs. Réserver les noms et positions du simulateur à la vérification.
- 08 · Choisir les points de vue — Déplacer le socle ou réorienter S3 pour observer les surfaces encore inconnues.
- 09 · Se relocaliser — Retrouver la position et l’orientation du robot après un déplacement ou un redémarrage.
- 10 · Préparer le geste — Comparer la portée du bras, les risques de contact et les efforts moteurs pour choisir où se placer.
- 11 · Ranger un verre — Trouver le verre sur la table, le saisir, replier le bras, rejoindre le lave-vaisselle et vérifier le dépôt.

Suivre les réussites, les contacts, l’erreur de position, la durée et l’énergie estimée dans le jumeau.

## Idées · Usages et produit

- Application compagnon — Suivre Nano, lancer une tâche et compléter les informations sur le logement depuis le téléphone.
- Installation dans l’appartement — Au premier démarrage, Nano découvre les pièces, repère les meubles et les appareils, puis fait confirmer ce qu’il a reconnu.
- Catalogue d’objets — Réunir les modèles des objets à utiliser : panier à linge, meuble IKEA, machine à laver, cafetière, robinet. Simuler chaque geste dans le jumeau numérique. Pendant l’installation, Nano cherche la correspondance avec les objets du logement. Sinon, l’utilisateur choisit le modèle dans l’application compagnon. Le geste est alors réglé sur l’objet exact.
- Coordination avec les autres robots — Communiquer avec un Roborock, par exemple. Ne pas travailler dans la même pièce, ou dégager et nettoyer avant son passage.
- Nettoyage des toilettes — Étudier le geste, l’outil et l’hygiène.
- Ronde et écoute de nuit — La nuit, Nano fait le tour des pièces et écoute. Un bruit inhabituel : il va voir et prévient sur le téléphone. Prévoir un micro, absent de la BOM aujourd’hui.
- Frigo resté ouvert — Reconnaître le bip de la porte, aller au frigo et la refermer. Si elle résiste, prévenir.
- Fenêtre cassée — Reconnaître le bruit du verre, aller voir, envoyer une photo et prévenir. Ne pas rouler dans les éclats.
- Alarme incendie — Reconnaître la sirène du détecteur, prévenir tout de suite, puis intervenir. Définir l’intervention : chercher la pièce, envoyer l’image, dégager le passage. Nano ne remplace pas le détecteur et ne combat pas le feu.
- [Doigt tactile A06](nano-bom.html#doigt-tactile) — Embout amovible sans colle. Vérifier la résistance du tenon rainuré, les tolérances, l’effort d’arrachement et la tenue au frottement à sec et mouillé après plusieurs remplacements. Tester le couplage capacitif sur batterie et la déformation. Étalonner V04 pour limiter l’appui, puis faire vérifier la réponse de l’appareil par V01 après retrait.
