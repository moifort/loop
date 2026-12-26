# Recharge autonome par induction

Conception du 25 décembre 2026, validée par Thibaut. Redessinée le 26 décembre : station plate, un seul boîtier. Rien n’est acheté ni mesuré.

> **Tranché le 26 décembre : Nano se recharge seul la nuit, avec la batterie Li-ion 12 V de 30 Ah du prototype.**
> - La station doit sortir **12,3 V et 2 A**. 29,2 V détruiraient la batterie. La fiche du TE03 ne cite pas 12,3 V : à demander au fabricant.
> - Il manque une coupure indépendante du logiciel, sur la température et la tension de la batterie. À dessiner.
> - Une LiFePO4 12 V a été écartée : 14,1 V à un arrêt net (calculé), les petits moteurs lâchent à 14 V.
> - La nuit ne s’ouvre qu’après les cinq conditions de [DECISIONS.md](../../prototype/7-preuves/DECISIONS.md). **Ne rien acheter pour la station avant la réponse de Rebelcell.**
>
> Les calculs d’énergie et de chaleur plus bas sont ceux de la LiFePO4 24 V d’origine. À 12,3 V et 2 A, elle donne 25 W à la batterie.

- 3D · [Station de recharge de Nano](https://claude.ai/artifact/EZ84LdBzDcyeRPgRe9G3W2), privée. Onglet « Build it » pour le montage, « Try it » pour voir Nano se garer. Copie dans [`station/project/`](station/project/).
- [Questions au fabricant et essais sur table](essais.md), à faire avant d’imprimer.

![Nano arrive de côté sur sa plaque](station/arrivee.jpg)

## But

Nano se recharge seul, sans prise ni contact. Il rentre sur sa plaque dès qu’il n’a rien à faire et y passe la nuit.
Une charge ratée doit être signalée tout de suite et rester sans conséquence.

Hors sujet : charge rapide, charge en roulant, échange de batterie.

## Choix

| Solution | Décision | Raison |
|---|---|---|
| **Induction sous le robot, faible puissance** | **Retenue par Thibaut** | Rien à nettoyer, rien qui dépasse. La nuit suffit, donc peu de watts et peu de chaleur |
| Contacts à ressort sur le flanc | Plan B | Tolérance plus large, mais contacts à frotter et à surveiller |
| Contacts au sol | Écartée | Poussière, cheveux, eau |

L’objection de chaleur portait sur 150 W. À 27 W, la perte tombe à 3 à 8 W, partagée entre le mur et Nano.

## La station

![La station fermée](station/fermee.jpg)

Une plaque de 9 mm, cachée sous Nano. Un câble plat. Un seul boîtier, avec le bloc d’alimentation et l’électronique. Un cordon secteur.

| Élément | Détail |
|---|---|
| Plaque | 150 × 150 mm, 9 mm d’épaisseur, bords à 45°. Une semelle en silicone la ferme et l’empêche de glisser |
| Bobine | 120 × 120 mm, sous 2 mm de plastique |
| Sept sondes à 60 °C | Une au centre, six en cercle, en série |
| Repère AprilTag | 120 mm, gris sur gris, au centre de la plaque. La caméra vise la bobine elle-même |
| Câble plat | 9 × 4 mm. Les deux fils de la bobine et celui des sondes, dans une gaine. Il passe derrière Nano, à 30 mm des roues |
| Boîtier | 163 × 172 × 40 mm, même gris que la plaque. Posé où on veut, au bout du câble |
| Bloc 48 V, 60 W | [Mean Well GST60A48](https://www.tme.eu/en/details/gst60a48-p1j/desktop-power-supplies/mean-well/), entier dans le boîtier. **Il reste fermé : on ne touche jamais au 230 V** |
| Vis | 2 M3 × 10 |

![Intérieur du boîtier](station/interieur.jpg)

- Nano arrive de côté. La plaque passe entre les roues, à 67 mm au moins. Aucune roue ne monte dessus, ni sur le câble.
- **Deux compartiments** · Une cloison sépare le bloc, qui chauffe, des deux cartes. Chacun a ses ouvertures.
- **Rien sur la grille** · Ni linge ni liquide sur le boîtier. La plaque n’est pas étanche non plus.
- **Montage** · Les cartes se glissent sous des crochets, le capot les tient. Aucun clip à forcer.
- **Bloc de 60 W** · Il suffit pour 27 W, pas pour 54 W. Il borne aussi la puissance si le module est mal réglé.
- **Coupure à 60 °C** · Une sonde chaude coupe le 48 V avec un transistor, sans logiciel et sans passer par le module. Schéma à dessiner et à essayer.
- Boîtier en PETG ignifugé (UL94 V-0) : il entoure les circuits.

**Ce que la version plate fait perdre**

- Le petit repère, visible quand Nano était posé, a disparu. Les 20 derniers centimètres se font sans repère, avec les roues et la recherche du courant.
- Les fils de bobine passent à 60 cm. Ils ajoutent 1,5 % d’inductance et 0,03 W : peu de chose par le calcul. Le fabricant doit l’accepter, son marquage CE vaut pour des fils courts.
- Environ 25 V alternatifs passent dans le câble plat, 53 V si le module n’est pas bridé. Les fils doivent être isolés.

## Dans Nano

![Circuit récepteur](station/recepteur.jpg)

| Élément | Place, repère de Nano |
|---|---|
| Bobine et ferrite | Sous le plancher, centre à X −60. Bac imprimé de 6,5 mm, 4 vis M3. La garde y passe de 28 à 21,5 mm |
| Passage des fils | Trou de 16 mm dans le plancher et le lest, à X −130, avec un tube en silicone |
| Circuit | À plat dans l’ancienne place du convertisseur, X −204 à −114. Support clipsé, une vis M4 dans le lest |
| Sortie | 27 W, à la tension de la batterie : 12,6 V pour la Li-ion actuelle, **jamais 29,2 V**. Trajet du fil à redessiner : il touche le convertisseur de la nouvelle base |

- **À changer dans Nano** : cinq trous dans le plancher, deux dans le lest. Rien d’autre ne bouge.
- **À prévoir sur la carte mère**, derrière cette prise : fusible, diode anti-retour, mesure du courant de batterie. Le tout avant l’arrêt d’urgence et l’interrupteur.
- La plaque réveille le récepteur : un Nano éteint ou vide se recharge quand même, s’il est posé dessus.
- **Écart** · 15,5 mm de bobine à bobine, 12,5 mm libres entre Nano et la plaque.
- **Module** · [ONEPOINTECH TE03](https://onepointech.com/wireless-charging-solutions/), 200 W, bridé à 27 W. Fiche : 15 à 35 mm d’écart, ±15 mm de décalage, 0,5 W en veille, détection des objets métalliques, marquage CE. Prix sur devis.
- **Batterie des calculs** · 24 V LiFePO4, environ 10 Ah, 256 Wh. Celle du prototype est différente, voir en haut.
- **Secours** · La prise de charge manuelle reste.

![Coupe à la bobine](station/coupe.jpg)

Vérifié sur la 3D : aucun contact, Nano posé ou en train d’arriver ; support et circuit sortent par le haut ; fils pliés à 3 fois leur diamètre au moins.
Sur la base du 25 décembre au soir, la station passe aussi. Le récepteur aussi, sauf son fil de sortie.
Supposé, à reprendre sur le module reçu : place des composants et des bornes sur les deux circuits, diamètre des fils de bobine.

## Énergie

Consommations reprises de l’étude du socle du 25 décembre (fiches des composants, efforts des 16 gestes simulés). Batterie de 256 Wh, utilisée de 90 à 15 %.

| | Électronique dessinée | Électronique économe |
|---|---|---|
| Ménage, moyenne probable | 36,6 W | 29,3 W |
| Fourchette | 22 à 69 W | 16 à 58 W |
| Ménage d’une traite | 5 h 15 | 6 h 30 |
| Ménage sur une journée de 12 h, pauses à 1 A | 8 h | 9 h |
| Même journée, pauses à 2 A | 9 h 10 | 10 h |

| Recharge de 15 à 90 % | Nano endormi (0,3 W) | Nano allumé (14,6 W) |
|---|---|---|
| 1 A, 27 W | 7 h 30 | 16 h : trop long |
| 2 A, 54 W | 3 h 40 | 5 h |

- **Tenir 8 h d’une traite** demande 390 Wh avec l’électronique dessinée, 313 Wh avec l’économe.
- **Retour à 15 %**, au lieu de 30 % dans la première version de cette fiche : il reste 5 jours en veille, ou 2 h 30 allumé.
- **À la prise** : 265 Wh pour une nuit complète, environ 97 kWh par an.
- Arrêt à 90 %, reprise à 75 %, charge complète de temps en temps pour équilibrer les cellules.

## Bobines et métal

Calcul des champs en 2D autour de l’axe, à 130 kHz, avec le plancher de 4 mm et le lest de 17 mm. Écart de 2,3 % avec la formule de Maxwell.

| À 27 W | Couplage | Chaleur dans le plancher |
|---|---|---|
| Bobines seules, sans métal | 0,62 | |
| **Ferrite de 2 mm, sous le plancher** | **0,58** | **0,16 W** |
| Sans ferrite, sous le plancher | 0,18 | 7,5 W |
| Ferrite, écart de 25 mm | 0,39 | 0,19 W |

- L’aluminium arrête le champ : le lest en acier ne chauffe pas.
- À 15 mm de décalage, il reste 76 à 90 % du couplage.
- Au bord de Nano, le champ vaut 6 µT, 12 µT si le module n’est pas bridé. La [limite ICNIRP pour le public](https://www.icnirp.org/cms/upload/publications/ICNIRPLFgdl.pdf) est de 27 µT.

## Chaleur

![Chaleur sur la plaque](chaleur.png)

Modèle 3D du socle posé sur la plaque, en régime établi. Écart de moins de 1 °C avec le modèle de l’étude du socle, pour 6 W dans la bobine.

| | Batterie | Dessus de la plaque | Circuit récepteur |
|---|---|---|---|
| Nuit normale, 20 °C, 1 A | 20 °C | 20 °C | 32 °C |
| 2 A, 20 °C | 21 °C | 21 °C | 39 °C |
| Canicule, 35 °C, 1 A | 35 °C | 35 °C | 47 °C |
| Pire cas : 35 °C, housse, tapis, Nano allumé, module non bridé | 42 °C | 41 °C | 65 °C |

- La chaleur vient des circuits, pas des bobines : 2,2 W dans Nano, 2,2 W dans le boîtier, 0,3 W dans les bobines et le plancher.
- Une batterie LiFePO4 se charge entre 0 et 45 °C. Le pire cas laisse 3 °C : bloquer la charge au-dessus de 43 °C.
- Dans Nano, le circuit récepteur est le seul point chaud, sans conséquence : 32 °C une nuit normale.

| Air dans le boîtier | Côté cartes | Côté bloc |
|---|---|---|
| Nuit normale, 20 °C | 33 °C | 44 °C |
| Canicule, 35 °C | 48 °C | 59 °C |
| Pire cas, module non bridé | 52 °C, pour 55 °C au plus | 61 °C, pour 66 °C visés |

À 61 °C, la fiche du bloc permet encore 72 % de sa puissance. La station en demande 57 %. Le côté cartes n’a que 3 °C de marge : à mesurer.

**Objet métallique oublié sur la plaque**

| Objet | À 27 W | Module non bridé |
|---|---|---|
| Pièce de 1 € | 32 °C | 71 °C |
| Pièce de 5 centimes | 43 °C | 121 °C |
| Papier aluminium, 6 cm | **108 °C** | **188 °C** avec le bloc de 60 W, 406 °C sans |

Trois barrières, dans l’ordre :

1. Le module détecte l’objet et coupe. À vérifier avec le papier aluminium.
2. Une sonde atteint 60 °C et coupe le 48 V. Le papier aluminium est alors à 78 °C au plus, où qu’il soit posé. Une seule sonde au centre ne suffisait pas : à 50 mm du centre, il montait à 137 °C.
3. Le bridage à 27 W, demandé à l’usine, et le bloc de 60 W limitent ce qui peut passer.

Le calcul suppose que l’objet chauffe autant hors du centre qu’au centre. À mesurer sur table.

## Refaire les calculs

`uv run --no-project 3d-builds/recharge/source/etude.py` compare avec `resultats.json` et échoue si une cible n’est plus tenue. `--write` accepte les nouvelles valeurs. Le contrôle s’appelle `recharge` dans le [banc](../../nano-banc.html#checks).

`uv run --no-project 3d-builds/recharge/source/place.py` cherche les contacts entre la station, le récepteur et Nano, et compare les tailles du modèle de chaleur à celles des pièces. C’est le contrôle `station`.

Estimé, à mesurer : rendement du module à 27 W (85 %, de 78 à 91 %), ferrite et bobinage du TE03, fréquence, consommation de Nano, échange avec l’air (± 30 %).
L’électronique allumée n’est comptée dans l’air du socle que pour le pire cas.

## Arrivée

1. Nano s’approche avec sa carte, puis se cale sur le repère de la plaque, lu par la caméra.
2. Il avance de côté, lentement. Le repère passe sous lui : les 20 derniers centimètres se font avec les roues.
3. Il cherche le meilleur point en se décalant de 5 mm à la fois, et garde la position où le courant de charge est le plus fort.
4. Il se replie, pose le bras, verrouille J1 et J2, puis se met en veille.

## Si la charge ne vient pas

1. Il recule et recommence trois fois.
2. Il envoie une alerte avec la cause : pas de champ, objet métallique ou passage bloqué.
3. Il se met en veille. Il rentre toujours à 15 % : il lui reste environ 5 jours en veille.

Une deuxième plaque identique dans une autre pièce couvre une prise coupée ou un passage bloqué.

## Reste à régler

- **Le métal de Nano peut couper la charge.** Le calcul passe avec de la ferrite, mais la détection d’objet du TE03 peut prendre le plancher pour un objet oublié. Le fabricant doit la régler avec le plancher en place. Sinon, contacts à ressort. Voir [les essais](essais.md).
- Choisir la batterie et la règle de charge, voir en haut de cette fiche.
- Mettre le récepteur dans « Nano S », avec la nouvelle disposition de la base. Redessiner son fil de sortie.
- Dessiner le schéma de la carte de coupure, puis le faire relire par quelqu’un de qualifié.
- Voir le repère gris sur gris depuis la caméra, le soir et de jour. Sinon, contraste plus fort ou encre infrarouge.
- Précision d’arrêt réelle de Nano, inconnue. Elle doit rester sous ±15 mm avec la recherche du courant.
- Seuils de porte : 6,5 mm de garde en moins au centre.
- Bras plié sans courant : J3 et J4 n’ont plus de verrou.
- Réveil : J1 et J2 perdent leur nombre de tours hors tension.
- Place du LiDAR. Thibaut le veut tout en haut, la 3D le montre encore à 153 mm du sol. La recharge ne dépend pas de ce choix.
  Au banc, 110 g de plus sur S3 font passer J1 de 95 à 97 % et retirent 1,1 mm de marge à l’arrêt.
