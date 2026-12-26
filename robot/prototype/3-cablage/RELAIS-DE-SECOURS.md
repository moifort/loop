# Seulement si RS ne vend pas le Durakool

Le relais prévu est le **Durakool DG85C-7011-76-1012-DR**, code RS **915-6666**. Taper ce code sur [rs-particuliers.com](https://www.rs-particuliers.com/). Il y est : fermer cette page, tout est dans [MISE-EN-ROUTE.md](MISE-EN-ROUTE.md).
Il n'y est pas : prendre le relais ci-dessous. Il fait le même travail, mais aucun fabricant ne garantit ce qu'il supporte. **Relais collé : une personne tient le bras et le S, l'autre tire F1 vers l'arrière. Il n'y a plus de frein, tout tombe d'un coup.** **Un essai long remplace la fiche** : 1 h 30 à la réception, 1 h avec la batterie (durées estimées).

## À acheter en plus, 21 € environ, hors port
| Pièce | Où | Prix lu le 26 décembre |
|---|---|---|
| Relais inverseur 12 V 80 A, à patte : eMagTech JD2912-1Z, lot de 2 | [Amazon.fr](https://www.amazon.fr/dp/B0DKMFGL3C) | 16,02 € |
| Diode de la bobine du relais : 1N 4007, en prendre 5 | [Reichelt](https://www.reichelt.com/fr/fr/shop/produit/diode_de_redressement_do41_1_000_v_1_a-1729) | 0,15 € |
| Condensateurs 4 700 µF 25 V, en prendre 4 | [Reichelt](https://www.reichelt.com/fr/fr/shop/produit/condensateurs_electrolytiques_aluminium_axial_4700_uf-4524) | 5,04 € |

Il faut aussi, déjà dans la liste d'achats : la résistance 1 Ω 50 W, un porte-fusible et son fusible de 25 A, les ampoules H7, le bouton d'arrêt, l'alimentation, le fil 18 AWG, la pince et ses cosses. **Recevoir le fil et le bouton avant de commencer.** Les cosses bleues de 9,5 mm : attendre d'avoir lu la largeur des lames.

## Ce qui change au câblage
- **Une diode en plus**, parce que ce relais n'en a pas. Les fils, les couleurs et les longueurs ne changent pas.
- *Petite diode, 1N 4007* : une patte dans la cosse du fil orange, l'autre dans celle du fil noir. **L'anneau va sur 86, avec l'orange. Le bout sans anneau sur 85, avec le noir.** À l'envers, le fusible de 5 A saute et rien ne se ferme. Oubliée, rien ne se voit, et les étincelles usent le bouton : la regarder avant de fermer.
- **Lire la largeur des lames** 30, 87 et 87a sur la pièce : cosses bleues de 9,5 mm, ou cosses isolées de 6,3 mm du coffret.
- Il se clipse à la même place, et sa patte se visse avec une M4 × 10.
- Dans `MISE-EN-ROUTE.md`, l'étape 3 est remplacée par l'essai ci-dessous. Tout le reste s'applique tel quel.

## L'essai
**Le gros relais est-il bon ?** Il n'a pas de fiche du fabricant : **c'est cet essai qui l'accepte ou le refuse.** En deux fois : la fermeture tout de suite, avec l'alimentation réglable ; le reste quand la batterie arrive. Le faire sur le relais qui ira dans le robot, puis sur le second du lot.

**D'abord les lames, à l'ohmmètre.** Cinq lames. 30 et 87a se touchent, 30 et 87 non. Entre 86 et 85, la bobine : 60 à 120 Ω.

**3 a. Fermer, avec l'alimentation.** Au branchement, les moteurs avalent 100 à 135 A pendant une demi-milliseconde. L'alimentation s'arrête à 10. Trois condensateurs de 4 700 µF en réserve donnent le reste, le quatrième joue les moteurs. Lunettes, planche de bois, rien de métallique qui traîne : la réserve fait une vraie étincelle.

| Où | Ce qu'on y serre |
|---|---|
| **Boulon PLUS** (vis M4 × 25, écrou, cosses à œil) | rouge de l'alimentation · les trois pattes **+** de la réserve · un bout du porte-fusible de 25 A · un fil vers la borne 11 du bouton d'arrêt |
| **Boulon MOINS**, à 10 cm du premier | noir de l'alimentation · les trois pattes **−** de la réserve · la patte **−** du quatrième condensateur · un bout de la résistance 1 Ω 50 W · un fil vers la lame 85 |
| Lame 87 | l'autre bout du porte-fusible |
| Lame 30 | la patte **+** du quatrième condensateur, sans fil entre les deux |
| Lame 87a | l'autre bout de la résistance 1 Ω 50 W |
| Lame 86 | la borne 12 du bouton · la patte **à l'anneau** de la petite diode |
| Lame 85 | l'autre patte de la petite diode, dans la cosse du fil noir |

Une cosse par patte. La bande dessinée sur un condensateur est son **moins** : à l'envers, il éclate. Garder entiers les deux fils du porte-fusible, 23 cm chacun, et ne rien y ajouter : plus long, l'appel faiblit. Fil 18 AWG pour la bobine et le bouton.
0. L'alimentation est livrée **sans cordon de sortie** : visser 50 cm de fil 2,5 mm² rouge et 50 cm de noir dans les deux fiches bananes, une cosse à œil à l'autre bout.
1. Bouton **enfoncé**. Alimentation : 12,6 V, 10 A, voyant OCP **éteint** (allumé, elle couperait tout). Allumer sa sortie.
2. Multimètre en volts sur le quatrième condensateur.
3. Relever le bouton : clac, 12,6 V. Appuyer : clac, **0 V en moins d'une seconde**, il se vide dans la résistance. **100 fois**, une toutes les trois secondes.
4. Monter à 15 V, pas plus. **20 fois** : l'appel est plus fort d'un cinquième, c'est la marge.
5. **Vider** : sortie éteinte, bouton relevé dix secondes, la bobine vide la réserve. Moins de 1 V entre les deux boulons avant de toucher.
6. Ôter le quatrième condensateur, mettre la résistance 1 Ω 50 W à sa place, rien sur 87a. 12,6 V, limite à **7 A**. Relever le bouton 20 secondes au plus, elle chauffe. **27 mV au plus entre les lames 30 et 87.** Vider de nouveau.

**Refusé si le multimètre reste une seule fois à 12,6 ou 15 V, bouton enfoncé** : il est collé, même s'il se décolle d'un choc. Passer au second. Les deux collent : faire commander le Durakool par une entreprise. Pas un relais ordinaire de 40 A : sur la seule fiche complète lue (Hella), il ne ferme que 5 A sur des condensateurs.

*Ce que cela prouve* : qu'il se ferme sans coller sur 115 à 240 A à 12,6 V, 135 à 285 à 15 V (calculé : cela dépend des condensateurs reçus, le multimètre est trop lent pour le voir). Dans le robot, 100 à 135 A, parfois un peu plus longtemps. Sans la réserve, l'alimentation n'en donnerait que 20 à 35 et l'essai ne vaudrait rien.
*Ce que cela ne prouve pas* : qu'il coupe un fort courant, qu'il reste froid, que la batterie supporte cet appel, ni qu'il tiendra des années.
*Pas d'ampoule derrière le relais avec l'alimentation* : froides, elles écrasent sa tension, la bobine lâche et le relais claque en boucle.

**3 b. Le reste, avec la batterie pleine et son fusible de 25 A**, à la place de l'alimentation et de la réserve.
- *Fermer* : le même montage, **10 fois**. La batterie ne se coupe pas.
- *Couper* : les quatre ampoules H7 entre la lame 30 et le moins, 18 A. **20 coupures**, ampoules allumées. Dans le robot, la coupure ira jusqu'à 34 A : cet essai n'en montre que la moitié.
- *Conduire* : pendant les 20 minutes de l'essai 1, **90 mV au plus entre les lames 30 et 87** (entre 70 et 90, refaire la cosse), et le relais reste assez froid pour le tenir en main.
