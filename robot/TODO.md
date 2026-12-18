# Nano S · Suivi du prototype

Objectif V0 · Manipuler jusqu’à 500 g avec un socle monobloc de 65 × 27 cm, sans stabilisateur. Cette charge reste à démontrer sur le prototype.

Prochaine étape · Tester la communication avec un ST-3200 et un ST-3215 sur le même bus avant de commander les onze moteurs.

## Conception et composants

- [x] Définir le corps en S imprimé en 3D, le socle élargi et le départ du bras centré.
- [x] Adapter la géométrie du SO-101 avec deux segments de 380 et 340 mm.
- [x] Intégrer au modèle quatre roues Mecanum de 96 mm sur le principe XLeRobot.
- [x] Documenter les dimensions, les plans et la nomenclature de référence.
- [x] Étudier la variante Feetech avec quatre ST-3200 sur J1 à J4 et sept ST-3215 pour le poignet, le roulis, la pince et les roues.
- [x] Comparer les réductions et retenir pour la simulation 3:1 sur J1, 2:1 sur J2 et J3, puis la prise directe.
- [x] Étudier l’encombrement de l’épaule WHJ30 en CAO. Les fichiers STEP de cette étude ne conviennent pas au ST-3200.

## Simulateur et mesures

- [x] Afficher le pliage, le dépliage, les pièces du socle et le déplacement omnidirectionnel.
- [x] Ajouter la commande manuelle des sept axes, le pivot du socle et la sauvegarde des poses N1 et N2.
- [x] Afficher le centre de gravité, la marge avant basculement et le volume accessible selon la charge.
- [x] Comparer la largeur du socle, le lest et les masses imprimées. Le modèle Feetech utilise 8 kg de lest.
- [x] Simuler les onze moteurs dans MuJoCo et comparer la consigne à la position obtenue.
- [x] Appliquer des butées logicielles provisoires aux commandes, aux poses importées et aux trajectoires.
- [x] Rejouer 17 trajets à deux cadences et trois charges de 0, 250 et 500 g. Contrôler aussi cinq poses fixes.
- [x] Publier dans le dossier hors ligne les plans, les fiches, la BOM, les modèles, les tests et les rapports.

## Gestes vérifiés en simulation

- [x] Canapé · Tester les deux sens de bascule et les approches parallèle, opposée et en retrait. La pince atteint 59,2 cm sous l’assise en approche opposée.
- [x] Table · Balayer 19 cm de face et de côté. Conserver la cible latérale N2 en modifiant l’approche et le retour.
- [x] Vitre · Effectuer trois passages verticaux de 51 cm.
- [x] Lave-vaisselle · Déposer un verre déjà en pince dans un panier ouvert.
- [x] Linge · Saisir une serviette par un pli et la transférer de 80 cm vers le bac.
- [x] Chaussures · Déplacer deux chaussures de 80 cm chacune, avec retour à vide.
- [x] Revoir les sept gestes bloqués puis les accélérations et le freinage, à moteurs et butées inchangés.

Les 102 combinaisons passent les contrôles logiciels de couple, de vitesse et de butée au dixième de degré. Sur les traces brutes, J1 atteint −180,046°. Le modèle sans lest peut basculer avec 500 g au canapé. Les essais physiques restent à faire.

## Nano AI Lab

- [x] Entraîner un réseau à viser un point au-dessus de la table. Comparer les mouvements avant et après apprentissage sur 128 cibles inédites dans MuJoCo.
- [x] Entraîner Nano à rejoindre une position et un cap dans une pièce vide de 5 × 5 m. Vérifier 48 trajets sur trois niveaux d’adhérence.
- [ ] Varier la pose initiale et perturber les mesures avant de passer au contact avec le plateau.
- [ ] Ajouter les obstacles intérieurs et tester les détours avec une localisation imparfaite.

## Priorité 1 · Banc moteur et compatibilité

- [ ] Confirmer les références et obtenir un exemplaire de chaque moteur, un adaptateur et un banc d’essai adapté.
- [ ] Lire les identifiants, les registres et les retours des deux servos. Documenter les écarts avec le pilote LeRobot et Rustypot.
- [ ] Tester sur banc la commande de position, les limites, la perte de communication et le retour après coupure.
- [ ] Valider le référencement de J1 et J2 après coupure et la retenue des axes chargés.
- [ ] Mesurer couple, vitesse, jeu, courant et température sur une articulation représentative avant de figer les achats.

## Priorité 2 · Mécanique et alimentation de la V0

- [ ] Refaire la CAO de J3 pour le ST-3200, puis modéliser J1, J2, les paliers, les courroies, les butées et les câbles.
- [ ] Imprimer un tronçon du S et peser les pièces, moteurs et fixations. Reporter les masses et centres mesurés dans le simulateur.
- [ ] Résoudre l’encombrement de la batterie. Le premier modèle mesure 172 mm de haut pour 97 mm utiles dans le socle.
- [ ] Dimensionner et faire vérifier l’alimentation, les protections, l’arrêt d’urgence et la répartition des deux bus.
- [ ] Vérifier la répartition des masses dans le socle et le besoin réel de lest avec la batterie retenue.
- [ ] Figer la nomenclature Feetech, les fournisseurs, le coût et les fichiers de fabrication après les essais.

## Priorité 3 · Intégration et essais réels

- [ ] Construire et tester le socle seul, puis le S et le bras séparément. Mesurer l’adhérence, le freinage et les efforts.
- [ ] Configurer les sept axes Nano dans LeRobot, étalonner les zéros et mesurer la réserve de course avant les butées physiques, en particulier sur J1.
- [ ] Simuler les transitions depuis la position rangée jusqu’à chaque geste, puis le retour. Vérifier les câbles et les collisions entre les poses.
- [ ] Recaler le modèle sur les mesures du prototype. Contrôler la stabilité dynamique, le glissement, les contacts et les déformations.
- [ ] Valider la tenue des objets et la pression de nettoyage. La simulation suppose la prise et ne calcule pas la réaction du mobilier.
- [ ] Répéter les six usages à vide, puis à 250 et 500 g quand la tâche s’y prête. Consigner les échecs, les erreurs, les températures et les marges.
