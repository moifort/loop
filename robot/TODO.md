# Nano S · Suivi du prototype

Objectif · Porter 500 g sans basculer. À vérifier sur le vrai robot.

Prochaine étape · Tester deux moteurs ensemble avant d’acheter les autres.

## Plans et pièces

- [x] Dessiner Nano
  - Le bras part du centre d’un socle de 65 × 27 cm.
- [x] Adapter le bras
  - Les deux parties du bras mesurent ensemble 72 cm, sans la pince.
- [x] Choisir les roues
  - Nano peut rouler de côté sans tourner.
- [x] Préparer les plans · [Plans](nano-bom.html)
  - Les dimensions et la liste des pièces sont réunies au même endroit.
- [x] Choisir les moteurs · [Étude](nano-feetech.html)
  - On a retenu deux modèles Feetech pour les onze moteurs de Nano.
- [x] Donner plus de force au bras
  - Le bras gagne en force mais perd en vitesse.
- [x] Vérifier la place dans l’épaule
  - Le nouveau moteur exige un autre support.

## Simulateur

- [x] Voir Nano se replier · [Simulation](nano-s.html#simulation)
  - La vue 3D montre comment le bras se range.
- [x] Piloter Nano à la main
  - On peut enregistrer une position et la rejouer.
- [x] Repérer le risque de chute
  - Le simulateur prévient quand Nano risque de basculer.
- [x] Choisir le poids du socle
  - Sans le poids ajouté au socle, Nano risque de basculer avec 500 g sous le canapé.
- [x] Simuler les onze moteurs
  - On peut comparer le geste demandé au mouvement obtenu.
- [x] Limiter les mouvements
  - Le simulateur bloque les angles qui vont trop loin.
- [x] Tester le bras avec différentes charges · [Rapport](mujoco/validation.html)
  - Les 102 essais simulés passent, mais une articulation atteint sa limite.
- [x] Réunir les documents
  - Les plans et les résultats sont consultables hors ligne.

## Gestes simulés

- [x] Passer sous le canapé
  - La pince atteint 59 cm sous le canapé en venant du côté opposé.
- [x] Essuyer la table
  - Le bras balaie 19 cm de face ou de côté.
- [x] Nettoyer une vitre
  - Le bras fait trois passages de 51 cm, sans mesurer la pression sur la vitre.
- [x] Charger le lave-vaisselle
  - Nano atteint le panier avec un verre déjà en main.
- [x] Déposer une serviette dans un bac
  - Nano transporte la serviette sur 80 cm une fois qu’elle est en main.
- [x] Déplacer deux chaussures
  - Nano les déplace une par une sur 80 cm.
- [x] Corriger les sept gestes bloqués
  - Les sept passent après avoir changé les mouvements, avec les mêmes moteurs.

## Nano AI Lab · Apprentissage en simulation

- [x] 01A · Viser un point · [Essai](nano-ai.html)
  - Le bras atteint les 128 cibles quand il connaît leur position.
- [x] 01B · Trouver une cible avec la caméra · [Essai](nano-ai-vision.html)
  - En levant le bras pour dégager la vue, Nano passe de 84 à 125 réussites sur 128.
- [x] 02 · Traverser une pièce vide · [Essai](nano-ai-drive.html)
  - Nano réussit les 48 trajets sans obstacle.
- [x] 02.1 · Simuler les roues · [Essais](nano-ai-rollers.html)
  - On a ajouté les 40 petits rouleaux des roues à la simulation.
- [x] Vérifier les résultats
  - On a refait les huit essais avec un calcul plus précis.
- [ ] Changer la position de départ
  - Vérifier que le bras atteint encore la cible quand la caméra manque de précision.
- [ ] Contourner les meubles
  - Vérifier que Nano fait un détour ou s’arrête si le passage est trop étroit.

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

## Priorité 1 · Tester les moteurs

- [ ] Essayer deux moteurs avant l’achat complet
  - Vérifier qu’une seule carte peut commander les deux modèles.
- [ ] Lire les informations des moteurs
  - Vérifier que chaque moteur indique sa position, sa vitesse et sa température.
- [ ] Tester une perte de connexion
  - Vérifier que le bras ne bouge pas tout seul quand la connexion revient.
- [ ] Redémarrer après une coupure
  - Vérifier que le bras reste en place et retrouve sa position.
- [ ] Mesurer la force du bras
  - Déterminer combien de temps le bras tient une charge sans surchauffer.

## Priorité 2 · Préparer la fabrication

- [ ] Adapter les supports des moteurs
  - Vérifier que les pièces et les câbles ont assez de place quand le bras se plie.
- [ ] Peser le corps de Nano
  - Imprimer et peser une partie du corps pour mieux prévoir son équilibre.
- [ ] Faire entrer la batterie
  - La première batterie dépasse de 7,5 cm dans le sens prévu.
- [ ] Vérifier l’alimentation et l’arrêt d’urgence
  - Tester les protections quand le bras et les roues fonctionnent ensemble.
- [ ] Alléger le socle
  - Mesurer combien de poids on peut retirer sans perdre en stabilité.
- [ ] Finaliser la liste des achats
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
- [ ] Rejouer les six gestes sur le robot
  - Tester à vide, puis avec 250 g et 500 g quand le geste s’y prête.
