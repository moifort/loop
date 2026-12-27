# Quoi commander, chez qui, dans quel ordre

**Une vague ne part que si ses essais ont dit oui.** Quatre vagues, **7 218 € en tout** (montants arrondis). La première coûte 1 084 € et répond à la grande question : le gros moteur tient-il le poids de Nano ?

La liste complète est dans `achats.csv`, rangée par vague puis par boutique. Suivre la colonne « nombre à mettre au panier » : un lot de 30 vis compte pour un. Les essais sont dans `../6-essais/PLAN.md`.

## Le stock, relu le 26 décembre 2026 à 7 h 49

**59 des 60 articles de la vague 0 sont en stock. Un seul n'a pas pu être vérifié : le relais**, son site refuse les lectures automatiques. Dans les vagues suivantes, aucune rupture non plus ; les pièces d'atelier se font sur devis.

- **Étaient en rupture, déjà remplacés dans la liste** : bras de servo 15 dents, colle époxy, ampoules H7, fusible de 25 A, fil rouge de 1,5 mm².
- **Partent vite** : la bobine de plastique et les serre-joints (vague 0) ; la carte microSD, le fil noir et rouge, les ampoules H7 et le jeu de clés Torx (vague 2). Si l'un manque, la colonne « deuxième source » dit quoi prendre.

Un stock change dans la journée : relire chaque page avant de payer.

## Aujourd'hui, sans rien payer

1. **Le relais, une minute.** Taper 915-6666 sur rs-particuliers.com. La référence du fabricant doit finir par « DR » ou « DR/2 ». S'il n'y est pas, prendre les trois lignes « secours » d'`achats.csv`, commander les ampoules H7 tout de suite et suivre `../3-cablage/RELAIS-DE-SECOURS.md`.
2. **Les deux devis d'atelier, et la question à Ameco.** Les trois messages sont prêts dans `ATELIER.md`. Rien n'est chiffré par un atelier à ce jour.
3. **La batterie : deux papiers et une question à Rebelcell** pour la 12V30 AV. Message : « Could you please send me the IEC 62133 test report and the UN38.3 test summary for the 12V30 AV (2025 model)? I also plan to charge it every night inside a mobile robot, with nobody watching, using a fixed CC/CV charger limited to 2 A and 12.3 V. Do you allow this use, and does the BMS cut an over-voltage by itself, at what voltage? »
   - **Pas de papiers** : pas de batterie.
   - **Les papiers, mais pas d'accord pour la nuit** : ne pas l'acheter non plus. Nano doit se recharger seul la nuit : il faut alors revoir l'alimentation (`../7-preuves/DECISIONS.md`).
4. **Une question à aifitlab** : le disque d'alu est-il dans chaque boîte de ST-3200 ? La fiche du fabricant le montre, la page du vendeur n'en parle pas. Il sert deux fois : pour l'essai du premier moteur, puis pour de bon à J4, où il entraîne l'avant-bras. Message : « Does every ST-3200-C001 ship with its 15T aluminium output disc (Ø 29.9 mm, 8 × M3)? I need it for one servo now, and for one of three more servos later. »
   - **Oui** : ne pas commander le bras de servo de rc-car-online.de, 33 € de moins.
   - **Non** : commander le bras pour l'essai, et ajouter le disque de J4 au lot B (`ATELIER.md`).
   - **Rien en deux jours** : commander le bras quand même, il évite d'attendre une semaine en janvier.

## Vague 0 · 1 084 € · tout de suite

| Boutique | Quoi | Prix |
|---|---|---|
| **aifitlab** | **un seul** ST-3200. À commander en premier : c'est lui qu'on attend | 438 €, dont 113 de port et taxes (estimé) |
| rc-car-online.de | un bras de servo 15 dents, **seulement si le moteur est livré sans son disque** (point 4 plus haut) | 33 €, dont 15 de port (estimé) |
| goBILDA | un arbre et un moyeu de roue | 56 €, port et taxes estimés |
| vis-express | toutes les vis du robot, en une fois : port offert | 113 € |
| Reichelt | alimentation, multimètre, peson, bobine de plastique, colle, gros fil, fiches bananes, résistance, cosses de 9,5, embouts, bornes à trois leviers, porte-fusibles, fusibles, trois serre-joints, lunettes, gants en nitrile (taille L, à changer au panier), graisse | 217 € |
| Amazon.fr | arrêt d'urgence, pince et cosses, petits fils de 8 couleurs, mousse, rondelles larges, frein-filet, pied à coulisse | 150 € |
| 123roulement | dix petits roulements 608 pour les roues, port compris. Pris ici et pas chez goBILDA, ils arrivent avant le moyeu : l'essai de la roue ne les attend pas | 14 € |
| RS Particuliers | deux relais Durakool, port compris | 23 €, prix lu dans un résultat de recherche |
| openELAB | un STS3215 et une carte. N'expédie rien avant le 7 janvier | 40 € |

## La recharge sans fil · hors total, pas maintenant

Les lignes RX1 à RX6 d'`achats.csv`. **Ne rien commander avant l'accord écrit de Rebelcell, puis les essais 1 et 13 de la station.** Le module TE03 et la carte de protection n'ont pas encore de prix. Le reste coûte 27 € (estimé). Seules les tôles s'en occupent dès la vague 1 : leur fenêtre et leurs trous sont déjà dans `lot-a-toles.zip`. La suite est dans `../3-cablage/RECHARGE.md`.

## À avoir chez soi

**Si tout manque : environ 195 € pour la vague 0, puis 80 € pour la vague 2** (estimé, sauf les trois prix marqués « lu »). Ce n'est pas compté dans le total. Il faut aussi une imprimante 3D et un ordinateur.

| Dès la vague 0 | Si on ne l'a pas |
|---|---|
| Clés mâles à boule de 1,5, 2, 2,5, 3 (longue) et 4 mm | 15 € |
| Tournevis six pans de 2,5 et 3, lame de 125 mm au moins, tige de 6 mm au plus | 12 € |
| Clé plate de 10, douille de 10 et rallonge | 15 € |
| Étau, deux planchettes, maillet doux | 45 € (lu) et 8 € (lu) |
| Bouteille de 500 g pleine, balance de cuisine | 10 € |
| Pince coupante, pince à dénuder, petit tournevis plat | 25 € |
| Pistolet à air chaud, pour les gaines. Jamais un briquet | 24 € : Einhell TH-HA 2000/1 (lu) |
| Papier abrasif 120 et 600, alcool, ruban de masquage, crayon | 15 € |
| Quatre tasseaux de 45 mm, une planche de 23 × 22 cm, deux cales de 150 × 60 × 35 mm, un seau | 20 € |
| Bâton de colle pour le plateau de l'imprimante | 5 € |
| Pour mélanger l'époxy : des bâtonnets de bois et un petit pot de plastique lisse | bâtonnets de glace, pot de yaourt propre |
| Câble USB-C qui passe les données | celui du téléphone, souvent |

| Pour la vague 2 | Si on ne l'a pas |
|---|---|
| Tournevis de précision de 2, manche de 13 mm au plus ; clé de 2,5 droite, 60 mm | 10 € |
| Foret de 4,2, passé à la main dans les trous du mât. Tournevis aimanté, pour les vis au fond de la main | 11 € |
| Tiges d'acier : deux de Ø 4 × 80, une de Ø 6 × 150, une de Ø 3,5 | 8 € |
| Colle chaude, feutre à peinture | 20 € |
| Lime douce | 5 € |
| Deux aimants forts, 10 kg de sable, une sangle | 23 € |
| Deux piles AA pour la manette | 3 € |

## Ce qui doit dire oui

| Vague | Part quand | Si c'est non |
|---|---|---|
| **1** · 2 576 € | **E3** : le ST-3200 porte 1,75 kg au levier pendant 30 minutes, sous 60 °C, à 12,0 puis à 12,6 V | on s'arrête, 1 084 € dépensés. Suite dans le plan d'essais |
| **2** · 2 239 € | **E1** : la pièce témoin et sa colle tiennent. **E2** : les moteurs reçus sont les bons. **E4** : la roue tourne sans forcer | on corrige l'impression ou la roue, rien d'autre n'est acheté |
| **La batterie et son chargeur**, dans la vague 2 | les **deux papiers** sont arrivés, et Rebelcell accepte **par écrit** la charge de nuit sans surveillance | chercher une autre batterie |
| **3** · 1 319 € | **E5 et E6** : le premier bloc tient la charge, puis vingt arrêts brusques | on retouche ce bloc avant de payer les deux autres |

La vague 2 peut partir avant la 1 : elles ne dépendent pas des mêmes essais.

## Le 22 janvier : une date qu'on peut rater

Après le 22 janvier, le Nouvel An chinois ajoute deux à trois semaines aux moteurs. Or le premier ST-3200, commandé le 28 décembre, arrive **entre le 11 et le 25 janvier** (calculé), et son essai demande quelques jours.

- **Il arrive avant le 18 environ** : faire E3 aussitôt, commander les trois autres le jour du oui.
- **Il arrive plus tard** : la date est ratée, ce n'est pas grave. Faire E3 calmement, commander ensuite, compter deux à trois semaines de plus. Pendant ce temps, la vague 2 avance : la base roule sans ces moteurs.
- **Ne pas commander les trois autres avant le oui de E3** pour gagner ces semaines : 1 258 € seraient perdus si l'essai dit non.

## Vague 1 · 2 576 €

- **aifitlab**, trois ST-3200, 1 258 €. Avec le premier, cela fait quatre : J1, J2, J3 et J4. Celui de J4 garde le disque de sa boîte. **En option, hors total** : un cinquième moteur de réserve, 325 €, environ 400 avec ses taxes (calculé).
- **L'usineur**, un bloc réducteur avec sa platine finie, deux berceaux, et les deux tubes du pied, qui servent dès le socle, 850 € (estimé). Joindre le ST-3200 déjà essayé : ses cannelures servent de modèle.
- **LaserBoost**, toutes les tôles en une commande, 308 € (estimé). Le prix se lit en ligne, fichier par fichier : le tableau à recopier est dans `ATELIER.md`. Le premier bloc en a besoin, la base aussi.
- **123roulement**, 117 €, port compris. Il reste **un** seul 3809 : le prendre dès le oui.
- **Ameco**, une couronne, 42 €. Livraison en France à demander. En cas de refus, l'usineur la taille au fil, environ 150 € (estimé).

## Vague 2 · 2 239 €

openELAB 760 € (caméra de tête, LiDAR, petits moteurs, fils) · Reichelt 447 € (ordinateur, carte microSD et son lecteur, électricité, plastique, câble et manchons de la caméra de main) · Rebelcell 379 €, **après les papiers** · goBILDA 308 € (roues ; port et taxes estimés) · Amazon.fr 286 € (caméra de main, manette, fils, pince à petits contacts, et trois outils) · Waveshare 16 € · GoTronic 14 € · Pearl 12 €, port compris (3 m de gaine fendue pour les fils du S) · Audiophonics 11 € · FIXNVIS 6 € (la goupille de butée de J3, port estimé).

- **Les trois outils** : un tournevis qui affiche le couple, de 0,3 à 8 N·m, avec ses embouts, 60 €. Toutes les vis de la notice ont un chiffre, il le lit. Un testeur USB-C, 15 € : il montre la tension sans mettre de pointe au fond d'une fiche. Un jeu de clés Torx coudées, 8 €, pour une vis du haut : mesurer le petit bout, 15 mm au plus.

- **La manette** conduit Nano et sert à enregistrer ses gestes. **En option, hors total** : un bras maître SO-101, qu'on bouge à la main et que Nano imite. Le kit de servos coûte 320 € (lu en extrait), sans ses pièces imprimées. Inutile pour commencer.
- **La carte microSD est vierge** : on y grave le système soi-même, avec le Wi-Fi et l'accès à distance. Une carte « système déjà posé » n'a ni l'un ni l'autre.

## Vague 3 · 1 319 €

L'usineur 1 065 € (estimé), deux platines finies comprises · Acorn 171 €, deux roulements, taxes payées au livreur (estimé) · Ameco 84 €, deux couronnes.

## Ce que valent ces prix

60 % sont lus sur la page du vendeur le 26 décembre 2026, 40 % estimés : ateliers, ports, douane. **Pas comptés** : le port d'Ameco et de LaserBoost (35 à 70 €, estimé), et les outils de la maison.

**Dates calculées**, si la vague 0 part le 28 décembre : base montée entre le 28 janvier et le 22 février, robot complet entre le 26 février et le 19 avril.
