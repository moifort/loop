# Nano AI Lab · Atteindre une cible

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

Le modèle de 20,024 kg à vide conserve le socle XLeRobot de 65 × 27 cm, le bras SO-101 adapté, les transmissions et les limites logicielles de référence. La marge mesure la distance de la projection du centre de masse au bord du rectangle d’appui de 500 × 204 mm. Les roues ne glissent pas, le cap reste fixe et le modèle ne peut pas se renverser physiquement.

Seules les quatre capsules du bras et de la pince interagissent avec le plateau. Les pieds, le bol, l’autocollision, les câbles, les jeux, les incertitudes de vision et la charge ne sont pas testés. Les coordonnées sont connues et la distribution du test est la même qu’à l’entraînement. Les résultats caractérisent cet exercice virtuel, sans garantie de précision sur le prototype. La prochaine expérience fera varier le départ et les erreurs de mesure.
