# Nano S · Faisabilité Feetech

Ouvrir [les plans et la BOM](../nano-bom.html) ou [la variante Feetech](../nano-feetech.html) après extraction du ZIP. Les libellés de moteurs soulignés ouvrent l’étude. Les pièces du dessin ouvrent les lignes de référence. Les deux fiches Feetech sont incluses. Les liens vers les sites des fabricants nécessitent une connexion. La simulation 3D de référence demande WebGL 2.

## Ce que contient le dossier

- [Rapport à 500 g](output/pdf/nano-feetech.pdf), avec 150 g supplémentaires sur chacun des quatre axes, sans modification de la géométrie 3D.
- [Résultats](resultats.csv) des 17 cas pour chaque couple charge et masse de montage. Le calcul inclut les poses historiques, y compris celle du canapé qui touche l’assise.
- [Variante de nomenclature](bom.csv) à rapprocher de la BOM de référence. Aucun devis local du navigateur n’est inclus.
- [Étude d’épaule antérieure](../nano-j3.html) et [fichiers CAO](../j3/nano-j3.zip) pour le WHJ30 uniquement. Ces pièces ne conviennent pas au ST-3200.
- Les fiches [ST-3200-C001](fiches/ST-3200-C001.pdf) et [ST-3215-C018](fiches/ST-3215-C018.pdf) sont les originaux de Shenzhen Feetech RC Model. Les liens vers les sources sont dans la section Documents de la page Feetech.

## Reproduire les calculs

Depuis le dossier robot, utiliser Chrome, Node.js avec playwright-core accessible, Python 3 et uv pour le test Rustypot. Les calculs et la génération du PDF ne nécessitent ni carte ni robot. Aucun serveur local n’est requis.

```sh
node feetech/check.cjs
uv run --no-project feetech/models.py
```

Le script charge le simulateur dans un navigateur sans interface et vérifie les chiffres de la référence avant de comparer les neuf variantes aux résultats embarqués. La largeur de 270 mm, la géométrie du S, les masses et les angles viennent de nano-s.html. La réserve de masse par axe est une hypothèse globale pour les montages, sans déport de leur centre de gravité. La marge de freinage n’inclut pas les accélérations articulaires. La vitesse de roue est calculée sur la trajectoire à cap constant, sans transitions.

Pour reconstruire les livrables après examen des résultats, exécuter dans cet ordre les trois commandes suivantes puis vérifier les cinq pages imprimées.

```sh
node feetech/check.cjs --update
node feetech/print.cjs
python3 feetech/package.py
```

Le PDF correspond aux sélections initiales. L’impression depuis la page conserve les réglages affichés. L’archive contient les pages autonomes, les CSV, la documentation de travail et les calculs. Le générateur écrit uniquement les fichiers dérivés. Les liens externes renvoient à leur éditeur.
