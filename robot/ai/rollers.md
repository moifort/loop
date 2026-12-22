# Nano AI Lab · 02.1 · Roues et contacts

Ouvrir [le banc virtuel](../nano-ai-rollers.html). Choisir un essai, puis une roue pour voir les galets en coupe visuelle. Le trait clair tourne avec le galet. Les deux commandes pilotent le même modèle physique. Changer de commande ou de pas de calcul conserve l’instant affiché dans la limite de la durée du trajet.

## Ce qui est mesuré sur les plans

Le [kit goBILDA 3213-3606-0002](https://www.gobilda.com/96mm-mecanum-wheel-set-70a-durometer-bearing-supported-rollers/) pèse 207 g par roue et utilise du caoutchouc 70A sur roulements. Le fichier [STEP du fabricant](https://www.gobilda.com/content/step_files/3213-3606-0002.zip) contient les deux orientations. Dans l’assemblage 3606-0000-0096, on compte dix enveloppes de galet, dix axes et vingt roulements. La roue de 96 mm mesure environ 37,2 mm en largeur hors tout. Les 38 mm du plan Nano restent une enveloppe d’implantation.

Les axes des galets sont à 45°, sur un rayon d’environ 39,944 mm. Le galet mesure 41 mm de long et 16,11 mm au plus grand diamètre. Le profil de révolution est échantillonné sur la pièce « roller cover » du STEP. Le maillage de contact est une enveloppe convexe à 21 sections et 32 points par section. Les extrémités, supports et moyeux sont simplifiés. Le modèle ne simule ni les billes des roulements ni la déformation locale de la gomme.

## Modèle de déplacement

- Corps libre dans MuJoCo avec gravité, six degrés de liberté, quatre moyeux motorisés et quarante pivots passifs. Le robot peut se soulever et s’incliner. Le corps en S et le bras restent repliés et rigides. Deux volumes simplifiés représentent leur encombrement au sol.
- Masse totale à vide de 21,61 kg. Les quatre roues sont retirées du calcul du corps puis réintroduites comme pièces mobiles. Le modèle affecte 8 g par galet et 127 g au reste de la roue. Les centres des masses fixes reprennent les estimations de Nano. Les inerties du bras proviennent du modèle Feetech replié. La plaque de 8 kg et les deux barres de 1,4 kg reprennent la CAO du socle. Plusieurs inerties sont estimées.
- Entraxes de 500 × 204 mm. Les forces de réaction proviennent du solveur de contact. Le poids ne se répartit donc pas forcément à parts égales. L’appui affiché additionne les composantes verticales des réactions par roue. Le glissement est la vitesse tangentielle relative au point de contact, pondérée par la charge. L’appui et le glissement sont échantillonnés toutes les 5 ms et moyennés sur les 50 ms précédentes, sauf la première mesure instantanée.
- Les [données Feetech du ST-3215-C018](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/) indiquent 10 kg·cm nominaux, 30 kg·cm au blocage et 0,222 s pour 60° à vide sous 12 V. La [fiche locale](../feetech/fiches/ST-3215-C018.pdf) complète ces données. La simulation plafonne le couple à 0,981 N·m et interpole linéairement de 2,942 N·m au blocage vers zéro à 45 tr/min. Le freinage reste limité au couple nominal. La boucle de vitesse utilise un gain hypothétique de 0,12 N·m par rad/s et une inertie additionnelle à l’arbre de 0,0027 kg·m². La vitesse de rotation résultante est libre. Une pointe au-delà de 45 tr/min déclenche une alerte de simulation, sans établir une limite de dommage matériel.
- Le sol sec et le sol peu adhérent utilisent des coefficients de frottement supposés de 0,85 et 0,18. Le tapis est un rectangle de 480 mm de long, surélevé de 4 mm avec un contact plus souple et un coefficient de 1,05. Les seuils ont des arêtes franches, une longueur de 80 mm dans le sens du trajet et un coefficient de 0,78. Le sol, la bande et les roues sont rigides avec des contacts régularisés. Les fibres, les câbles, les jeux, la tension d’alimentation et la température ne sont pas modélisés.

## Apprentissage

La commande 02 utilise les poids de l’exercice précédent. La commande 02.1 est entraînée sur CPU par imitation avec PyTorch. Douze trajectoires MuJoCo de neuf secondes produisent 2 160 observations à 20 Hz. Un contrôleur de référence convertit l’erreur locale en vitesses de roues et compense l’écart à la vitesse mesurée. 4 096 états complémentaires sont tirés au hasard. Les graines sont 211 pour PyTorch et 212 pour les exemples. Le réseau utilise six entrées, deux couches de 48 neurones avec tanh et quatre sorties, pendant 100 époques.

La commande connaît la pose et la vitesse exactes. Elle reçoit les deux écarts de position, l’erreur de cap et les trois composantes de vitesse locales. Elle ajuste les quatre vitesses toutes les 50 ms. Des règles ajoutées à la sortie du réseau corrigent le cap près de la cible et limitent la commande à 1,1 rad/s quand un essieu redescend d’un seuil connu. Quand le robot cale contre un seuil connu, une troisième règle augmente la consigne jusqu’à 1,6 fois sa valeur. Sans elle, le socle alourdi s’arrêtait sur 5 mm dans une orientation de galets sur quatre. Ces règles supposent un passage dans le sens +X. Les résultats incluent ces règles et l’apprentissage. Les huit scénarios servent au réglage et au diagnostic. Ils ne mesurent pas un taux de réussite généralisable à un logement.

## Interpréter le résultat

1. Chaque essai commence après 250 ms de mise en appui. Le contrôleur dispose de 17 s pour rester 0,5 s à moins de 5 cm et 3° de la cible, avec une vitesse horizontale maximale de 1 cm/s et une rotation maximale de 2°/s. Pour le freinage il doit s’arrêter après une consigne nulle à 3 s. L’indicateur de freinage mesure le plus grand déplacement depuis cette consigne. Il ne représente pas une coupure d’alimentation.
2. Les deux commandes sont recalculées à 1 ms et 0,5 ms à partir de la même phase initiale de 0,126 rad. Les seuils sont également testés à 1 ms avec trois autres orientations initiales communes aux quatre roues, soit 0, 0,26 et 0,45 rad. Une différence de verdict entre les deux pas de calcul signale un résultat non convergé.
3. Le seuil de 5 mm passe dans les quatre orientations à 1 ms et dans l’orientation de référence à 0,5 ms. **Le passage de 5 mm est confirmé en simulation seulement**, avec la règle de poussée. Le seuil de 12 mm bloque dans les configurations testées. Au freinage, Nano avance encore de 16,2 mm à 1 ms de pas et de 18,4 mm à 0,5 ms. Un essai réel instrumenté doit mesurer la phase des roues, les charges, la vitesse, le glissement et le courant avant toute conclusion sur une hauteur franchissable.

## Reproduire et vérifier

Extraire le dossier Nano en entier. Depuis sa racine, avec uv et Python 3.12, exécuter les deux premières commandes. Pour la troisième, installer Node, Chrome et playwright-core.

```sh
uv run --no-project --python 3.12 ai/rollers.py
uv run --no-project --python 3.12 ai/check_rollers.py
node ai/test_rollers.cjs
```

[Le script](rollers.py) régénère [les poids et relectures](rollers-data.js) et [le modèle MJCF du seuil de 5 mm](rollers.xml). Le fichier XML seul décrit le banc mécanique. La boucle moteur et la politique sont exécutées en Python. Le site rejoue les traces interpolées sans piloter le matériel. L’export CSV inclut les deux contrôleurs et les deux pas de calcul. Le quaternion suit l’ordre W, X, Y, Z. Les roues sont classées avant gauche, avant droite, arrière gauche puis arrière droite. Les identifiants de galet vont de 1 à 10. Zéro signifie qu’aucun galet porteur n’a été relevé à l’instant échantillonné.
