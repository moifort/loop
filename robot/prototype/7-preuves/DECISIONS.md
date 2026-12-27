# Les choix de la nuit, et ce qui a été écarté

Chaque ligne se conteste avec un chiffre. « Calculé » : vient d'un modèle. « Lu » : vient d'une fiche ou d'une page de vendeur. « Estimé » : un jugement. **Rien n'est mesuré.**

## Ce qui n'a pas bougé
Emprise 65 × 27 cm, S de 770 mm replié et 1 288 mm déplié, bras de 72 cm, section du S de 112 × 96 mm, 500 g en pince, quatre roues Mecanum, caméra de main LeRobot, câbles du bras cachés. **Le S n'a pas été épaissi** : les moteurs entrent. S1 et S2-2 sont plus épais *à l'intérieur* seulement.

**Une seule course a changé : J3 s'ouvre à 113° au lieu de 112°.** Le bras replié passe alors à 6,2 mm du S au lieu de 2,2 (calculé).

## Moteurs
| Axe | Choix | Pourquoi | Écarté |
|---|---|---|---|
| J1, J2, J3 | ST-3200 + réducteur 14/18/50 (4,57:1), le même trois fois | J1 à 79 % du nominal, objectif 80 | Réducteur Neugart PFHE064 : 790 € HT l'un (estimé), il oblige à redessiner S1 et S2, facteur 1,1 à S2. Il reste le plan B de J1 |
| | | | Deux ST-3200 face à face, sans engrenage : 7 mm de trop à J3, la main tombe à 2,2 m/s si le courant saute |
| | | | Réducteur 16/18/52 : pas de cannelures au soleil, couronne non centrée |
| J4 | ST-3200 en direct, sur le disque livré avec lui | 68 % du nominal | STS3250 : trop faible |
| J5 | STS3250 | 66 %, reconnu par LeRobot | STS3215 : 0,98 N·m pour 0,84 à 0,99 demandés |
| J6, J7, roues | STS3215, celui de LeRobot | même code, même câble | – |

**Dents en acier 42CrMo4 prétraité, taillées au fil, la même référence pour les trois axes.** L'acier C45 ordinaire marque à 20 N·m, la limite du logiciel, et plie si le moteur se bloque (calculé). Un bloc coûte environ 630 € (estimé), contre 1 120 € avec les premières pièces.

**Platines d’aluminium percées par le tourneur**, avec la couronne. Au laser, les vis ne passaient pas à coup sûr et il fallait percer à la main.

## Énergie
- **Batterie Li-ion 12 V en direct**, sans convertisseur pour les moteurs. La version 24 V demandait un convertisseur de plus, 31 câbles et 12 soudures. Celle-ci : 25 câbles, **aucune soudure**.
- **Relais Durakool DG85C**, diode intégrée. Il voit 135 A au plus à la fermeture (calculé). Sa fiche de 2020 en permet 240 ; celle de juin 2026 ne donne plus ce chiffre. L’essai de 10 minutes aux ampoules H7 tranche. Le relais d’Amazon n’avait aucune fiche : il reste en secours.
- **Diode de protection 1.5KE15A.** La 5KP12A, prévue d'abord, travaille déjà au-dessus de sa tension de service quand la batterie est pleine.
- **Bouton d'arrêt Schneider XB4BS8444**, collerette chromée. Même hauteur que sur le dessin : sommet à 159 mm.
- **Fusibles au plus juste** : 25 A sur la batterie, 10 A pour J1, J2 et le bras, 5 A pour les roues (calculé). Celui de J2 se prouve bras tenu, à l’essai. Si une barre de seuil fait sauter celui des roues : 7,5 A, et le logiciel remonte de 3,8 à 6 A.
- **La station de charge par induction est redessinée pour cette batterie** : 12,3 V et 2 A, circuit au-dessus de la barre d’acier. **Le 27 décembre, son récepteur entre dans le robot dessiné** : bobine dans une fenêtre du plancher, deux cartes au-dessus de la barre d’acier. Les tôles à commander portent déjà la fenêtre, sa fente, quatre M3 et un trou de 16 mm dans chaque plaque de lest. Il s’ajoute après le premier montage : [RECHARGE.md](../3-cablage/RECHARGE.md). Rien n’est acheté.
- **Borne à leviers sur la carte de protection**, pas à vis : le pied du S passe à 5 cm au-dessus, aucun tournevis droit n’y entre (calculé).
- **Nano se recharge seul la nuit** (décidé le 26 décembre), **avec la même batterie Li-ion**. Une LiFePO4 12 V est plus sûre, mais elle ne va pas : 13,6 V chargée, plus 0,5 V à un arrêt net, soit 14,1 V (calculé). Les petits moteurs lâchent à 14 V, et aucune fiche de moteur ne dépasse 12,6 V. Celles de 12 Ah ont aussi deux fois moins d’énergie et n’entrent pas dans le berceau.
- **La charge de nuit s’ouvre quand les cinq conditions sont remplies.** Avant, jamais la nuit ni seul :
  1. Rebelcell a envoyé le rapport IEC 62133 et accepte cette charge **par écrit**.
  2. La station s’arrête à **12,3 V et 2 A**, au lieu de 12,6 V et 4 A : les cellules travaillent moins, on perd environ 10 % d’autonomie (estimé).
  3. Une coupure **indépendante du logiciel** arrête la charge si la batterie chauffe ou si la tension dépasse 12,6 V. À dessiner avec la station.
  4. Moteurs coupés pendant la charge, plaque sur un sol dur, rien qui brûle autour, détecteur de fumée dans la pièce.
  5. Dix charges complètes de jour, surveillées, température notée, sans rien d’anormal.
- **Ce qui reste** : un défaut à l’intérieur d’une cellule peut prendre feu malgré tout. C’est rare, ces barrières ne l’annulent pas.
- **Si Rebelcell refuse** : LiFePO4 24 V avec un convertisseur 12 V pour les moteurs, le schéma d’avant. Plus sûr, mais plus de câbles et un socle à redessiner.

## Fils et USB
- **Câble de la caméra de main : LINDY 36734, Ø 3,5 mm**, coupé à 2,21 m, quatre soudures à manchon dans la paume. Un seul câble traverse les cinq articulations, sans prise au milieu. Aucune donnée d’endurance : c’est une pièce d’usure, à regarder chaque mois.
- **Chaque fil est tracé de borne à borne dans la 3D**, avec son diamètre. Les longueurs de coupe en viennent.
- **Bornes de J1 et J2 du côté qui ne tourne pas**, serrées dans une poche imprimée, retenues par deux doigts souples. Sans vis.
- **USB 2 dans le S**, pas USB 3. Un câble USB 3 demande 48 mm de rayon (lu), le S en offre 22. La fiche de la caméra de tête donne en USB 2 la couleur en 640 × 480 et la profondeur en 640 × 400, 30 images par seconde : ce que le logiciel demande.
- **Les coudes du bras sont plus serrés que visé** : 3 × le diamètre aux prises, 5 × dans les boucles (calculé). L'essai d'endurance dira s'ils tiennent.
- **Trois faisceaux dans le socle** : puissance contre la batterie, roues et USB contre les cartes. Ils suivent le couloir entre les deux murets du berceau, tenus par six colliers qui passent dans neuf trous neufs. L’USB longe la puissance sur 15 cm : aucun effet attendu (estimé), l’essai du sachet 6 le dira.
- **Une gaine tressée fendue sur les fils du S**, 48 cm dans S1 et 20 cm dans S2. Elle s’ouvre à la main : on change un fil sans rien démonter. **Les boucles de J1 et de J2 restent nues**, une gaine les raidirait. Rien dans S3 : les fils s’y séparent tout de suite. Ceux de la caméra de main doivent y glisser au montage.
- **Pas de prise rapide au pied du S**, pour ce premier robot : quatre cosses à dévisser et une fiche USB pour l’ôter, mais aucun contact de puissance de plus à sertir ni à surveiller.
- **Le câble USB du LiDAR ne passe plus sous le berceau.** Il y risquait d’être pincé en posant la plaque. Il passe dessus, avec l’autre USB.

## Règle de sécurité
**Une panne de capteur, de fil ou de programme coupe les roues et tient le bras. Seul le bouton d'arrêt coupe tout.** Raison : couper le courant fait descendre le bras. Une panne ne doit pas créer une chute.

**Le logiciel plafonne la force** : 24 N·m à J1, 20 à J2 et J3, 7,2 à J4, écrits dans chaque servo et relus au démarrage. Sans ce plafond, S2-2 et S3-1 cassent si l'axe se bloque net (calculé). Prix : Nano met 34 à 45 s à se lever. Il refuse la pose S couché, bras tendu, 500 g en pince.

Trois limites acceptées :
1. Bras sorti sur le côté, le bouton d'arrêt laisse descendre le S de 122° en 3 secondes, freiné (calculé). Aucun logiciel n'y peut rien.
2. Relais collé : une personne tient le bras et le S, l’autre tire F1. Il n’y a plus de frein, tout tombe d’un coup.
3. Si la bobine de ce relais perd son courant, le bras descend aussi, freiné.

## Structure et impression
- **Barre d’acier de six plaques** (2,1 kg) sur le châssis. Quatre ne suffisaient plus au freinage une fois les vrais câbles comptés (calculé). Avec une seconde batterie, refaire le calcul.
- **J4 est vissé sur le disque de la boîte du ST-3200** : quatre M3 fraisées à 12 mm du centre. Le disque dessiné avant n’existait pas dans la boîte.
- **Capot J4 collé dans l’avant-bras**, à la fin du sachet 8, une fois la caméra et les fils essayés. Sans colle, l’anneau de l’avant-bras n’a qu’un facteur 1,5 ; collé, 5 environ, et 3,9 au plafond du logiciel (calculé, colle estimée). Un gousset ajouté dessous ne changeait rien : 1,51 au lieu de 1,48. Prix : pour changer le câble de la caméra, on casse ce capot et on en réimprime un.
- **PETG Basic partout.** Il tient 35 MPa entre couches (lu), le HF 23. Le PET-CF raidirait le bras, mais complique l'impression : à garder pour le deuxième tour, si la main tremble.
- **Sections du S collées à l'époxy**, vissées pendant la prise. Sans colle, les manchons cassent avant la charge visée.
- **Moyeux de J1 et J2 imprimés**, serrés sur une tôle inox. En aluminium fraisé : plus cher, et la main ne descendrait que de 3 mm de moins (calculé).
- **La main plie de 65 mm bras tendu devant, 106 mm de côté, avec 500 g** (calculé, moteurs tenus). Le logiciel corrige. Objectif de 20 mm : hors d’atteinte sans changer la forme.

- **Pas de frein-filet liquide sur les écrous qui serrent du plastique** : le solvant peut fissurer le PETG. Un trait de feutre, un resserrage une heure après, un autre le lendemain.
- **Nano se porte par le châssis.** Soulevé par le haut du S, il casse en S1 (calculé).

## Roues et objets
- Roue sur **deux roulements 608**, plus sur l'arbre du servo.
- **30 minutes de roulage avec des pauses.** De côté, les moteurs atteignent 60 °C en 2 à 4 minutes (calculé) : avancer plutôt que glisser.
- **Au sol, 65 mm de large au plus par le dessus**, contre 75 demandés. Sur une table, 75.

## Piloter et enregistrer
- **Une manette Xbox**, par câble sur l’ordinateur de Nano, en Bluetooth sur le Mac (il ne la reconnaît pas par câble, lu). Une DualSense marche par câble sur les deux. Rien à construire, tout Nano dans les mains. Le bras maître SO-101 donne de meilleures démonstrations, mais il coûte 320 € et demande un second montage : à prendre quand Nano marche.

## Montage
- Chaque section porte son nom gravé, avec la flèche vers la suivante.
- **S3-2 s’enfile sur le câble de la caméra avant de le coucher dans le bras.** La fiche USB n’y passe pas. Agrandir le trou aurait changé deux pièces la dernière heure : on change l’ordre, pas la pièce.
- **La fiche de la caméra de tête se branche en dernier, par la fenêtre du flanc de S3.** Branchée, elle empêche le tiroir d’entrer. Élargir le passage aurait retiré jusqu’à 30 % de résistance à S3-1.
- Zéros des axes : une tige de 4 mm (J1, J2) ou une clé de 2,5 mm (J3 à J6) couchée dans une rainure. Pas de capteur à coller.
- Verrous mécaniques de J1 et J2 retirés : l'électronique du commerce ne les commandait plus.
