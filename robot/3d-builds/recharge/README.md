# Recharge autonome par induction

Conception du 25 décembre 2026, validée par Thibaut. Redessinée le 26 décembre : station plate, un seul boîtier.
**Reprise le 27 décembre sur le Nano du prototype** : nouveau socle, batterie Li-ion 12 V, charge à 12,3 V et 2 A. **Le récepteur encastré est maintenant dans [« Nano S, prototype »](https://claude.ai/artifact/TPBjjSfCYwcXLvkpPKcGog)**, avec tous ses fils. Rien n’est acheté ni mesuré.

> **Verdict : la station va avec le nouveau socle, pas l’ancien récepteur.**
> - La plaque, le câble et le boîtier ne changent pas.
> - L’ancienne place du circuit récepteur est prise par les fusibles, le gros relais et la résistance de frein. Le circuit passe **au-dessus de la barre d’acier**, tenu par la sangle qui y est déjà.
> - **La fenêtre, sa fente et les huit trous sont dans le robot dessiné**, et dans les tôles à commander (`lot-a-toles.zip`).
> - Chaleur : batterie à 22 °C une nuit normale, 37 °C en canicule, 43,7 °C dans le pire cas, pour 45 au plus.
> - À 2 A, une batterie vide demande **13 h**, moteurs coupés. 30 h si tout reste allumé.
> - La nuit ne s’ouvre qu’après les cinq conditions de [DECISIONS.md](../../prototype/7-preuves/DECISIONS.md). **Ne rien acheter pour la station avant la réponse de Rebelcell.**

## À décider

| Question | Avis |
|---|---|
| **Percer les tôles dès la première commande ?** Un trou de 16 mm dans chacune des trois tôles d’acier, à X 16,5, Y 0. Un trou de 12,5 mm dans le fond du berceau | Oui. Au laser, ils ne coûtent presque rien. Après montage, il faut vider le socle et percer 17 mm d’acier. **Fait dans `lot-a-toles.zip`**, à confirmer à la commande |
| **Commander le plancher avec la fenêtre ?** Une fenêtre de 134 mm, une fente de 12 mm pour les fils, quatre M3 taraudées à X −133 et 13, Y ±73, et la chute de la fenêtre. Voir [Bobine encastrée](#bobine-encastrée) | Oui. Le même plancher sert aux deux versions : si l’essai 13 échoue, la chute rebouche la fenêtre et le bac de 6,5 mm, élargi à 164 mm, se visse dans les mêmes trous. **Fait dans `lot-a-toles.zip`** |
| **Couper les moteurs seul, la nuit ?** Aujourd’hui, seul le bouton d’arrêt ouvre le gros relais. La condition 4 ne peut pas être tenue sans quelqu’un | Un second petit relais Pololu 2480, le même que celui des roues, 8 €. Son contact fermé au repos se met en série avec la bobine du gros relais : si le Pi tombe en panne, le bras reste tenu. À relire avec le schéma |
| **Rester à 2 A ?** | Oui. À 3 A, la nuit suffit, 8 h, mais le pire cas ne passe plus : batterie à 47 °C, air du boîtier à 62 °C côté cartes, pour 55 au plus |

- 3D · [Station de recharge de Nano](https://claude.ai/artifact/EZ84LdBzDcyeRPgRe9G3W2) et sa variante [bobine encastrée](https://claude.ai/artifact/TdMEudRSKGm3tR7xH672fP), privées. Onglet « Build it » pour le montage, « Try it » pour voir Nano se garer. Copie dans [`station/project/`](station/project/).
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

L’objection de chaleur portait sur 150 W. À 23 W, la perte tombe à 4 à 9 W, partagée entre le boîtier et Nano.

## La station

![La station fermée](station/fermee.jpg)

Une plaque de 9 mm, cachée sous Nano. Un câble plat. Un seul boîtier, avec le bloc d’alimentation et l’électronique. Un cordon secteur.

| Élément | Détail |
|---|---|
| Plaque | 150 × 150 mm, 9 mm d’épaisseur, bords à 45°. Une semelle en silicone la ferme et l’empêche de glisser |
| Bobine | 120 × 120 mm, sous 2 mm de plastique |
| Sept sondes à 60 °C | Une au centre, six en cercle, en série |
| Repère AprilTag | 120 mm, gris sur gris, au centre de la plaque. La caméra vise la bobine elle-même |
| Câble plat | 9 × 4 mm. Les deux fils de la bobine et celui des sondes, dans une gaine. Il va tout droit de la plaque au boîtier, 9 cm à l’air libre. Fils de 30 cm |
| Boîtier | 163 × 172 × 40 mm, même gris que la plaque. **Posé derrière la plaque, côté mur**, à 30 mm de Nano. Le câble entre par l’avant, le cordon secteur sort sur le côté |
| Bloc 48 V, 60 W | [Mean Well GST60A48](https://www.tme.eu/en/details/gst60a48-p1j/desktop-power-supplies/mean-well/), entier dans le boîtier. **Il reste fermé : on ne touche jamais au 230 V** |
| Vis | 2 M3 × 10 |

![Intérieur du boîtier](station/interieur.jpg)

- Nano arrive de côté. La plaque passe entre les roues, à 67 mm au moins. Aucune roue ne monte dessus, ni sur le câble.
- **Boîtier dans l’axe, depuis le 31 décembre** · Avant, il était au bout de Nano et le câble faisait un coude. Nano se gare maintenant à 20 cm du mur au lieu de 6. Les photos de cette page montrent encore l’ancienne place.
- **Deux compartiments** · Une cloison sépare le bloc, qui chauffe, des deux cartes. Chacun a ses ouvertures.
- **Rien sur la grille** · Ni linge ni liquide sur le boîtier. La plaque n’est pas étanche non plus.
- **Montage** · Les cartes se glissent sous des crochets, le capot les tient. Aucun clip à forcer.
- **Bloc de 60 W** · Il suffit pour 2 A, 33 W à la prise. Il borne aussi la puissance si le module est mal réglé.
- **Coupure à 60 °C** · Une sonde chaude coupe le 48 V avec un transistor, sans logiciel et sans passer par le module. Schéma à dessiner et à essayer.
- Boîtier en PETG ignifugé (UL94 V-0) : il entoure les circuits.

**Ce que la version plate fait perdre**

- Le petit repère, visible quand Nano était posé, a disparu. Les 20 derniers centimètres se font sans repère, avec les roues et la recherche du courant.
- Les fils de bobine font 30 cm. Calculés pour 60 cm, ils ajoutaient 1,5 % d’inductance et 0,03 W : la moitié environ maintenant. Le fabricant doit l’accepter, son marquage CE vaut pour des fils courts.
- Quelques dizaines de volts alternatifs passent dans le câble plat. Les fils doivent être isolés.

## Dans Nano

![Le récepteur au-dessus de la barre d’acier, à côté de la batterie](station/recepteur.jpg)

| Élément | Place, repère de Nano |
|---|---|
| Bobine et ferrite | Sous le plancher, centre à X −60, comme avant. Bac imprimé de 6,5 mm, 4 vis M3 × 10. La garde y passe de 28 à 21,5 mm |
| Passage des fils | Trou de 16 mm à X 16,5, entre la batterie et la barre, avec un tube en silicone. Les fils montent droit à leur borne |
| Support | Posé sur la barre d’acier, X 28 à 107. La sangle de la barre passe par-dessus. **Aucune vis, aucun taraudage dans l’acier** |
| Circuit récepteur | À plat sur ce support, X 15 à 105, Y 14 à 104, à 92 mm du sol. Carrée, la carte se pose dans les quatre sens |
| Carte de protection, à faire | Sur le même support, côté droit, 68 × 28 mm réservés. Une borne à quatre leviers, [WAGO 2604-1104](https://www.wago.com/gb/pcb-terminal-blocks-and-pluggable-connectors/pcb-terminal-block/p/2604-1104), reçoit la ligne de charge |
| Thermostat | Collé sur le flanc de la batterie, face au circuit : le point le plus chaud. L’adhésif aluminium qui le tient couvre tout ce flanc, 12 cm × 50 mm, à 95 mm des cosses |
| Sortie | Sur la ligne de charge existante. Le fil rouge C3f et le noir C3i sont coupés sous la carte. De l’arrière vers l’avant : rouge et noir vers la batterie, rouge et noir vers la prise. Le fusible F3 de 5 A les protège |

**Compatibilité avec le socle du 26 décembre**

| Point | Résultat |
|---|---|
| Contacts, Nano posé, puis en train d’arriver | aucun |
| Plaque et roues | 67 mm entre les deux |
| Plaque et bac | 12,5 mm libres |
| Récepteur et S replié | 49 mm |
| Tournevis | **Aucun tournevis droit n’atteint la carte de protection** : le pied du S passe à 5 cm au-dessus. D’où les leviers, et les fils entre les deux cartes vissés sur la table, avant de les poser |
| Fil rouge de charge | 51,3 cm de trajet au lieu de 44,6 : coupé à 60 cm dès le premier montage |
| Récepteur et batterie | 7,5 mm. La batterie sort sans démonter le récepteur, une fois le thermostat débranché |
| Sortie des deux cartes et du support | 44 mm vers le haut puis par la gauche, même S replié |
| Pi, relais, fusibles, convertisseur | rien ne bouge |
| Poids | environ 430 g de plus, tout en bas |

- **Jamais le chargeur filaire et la station ensemble** : 4 A et 2 A, soit 6 A pour un fusible de 5 A.
- **Une seconde batterie prendrait cette place.** Le support se poserait alors dessus, à 17 mm sous le S : à redessiner.
- **Écart** · 15,5 mm de bobine à bobine, 12,5 mm libres entre Nano et la plaque.
- **Module** · [ONEPOINTECH TE03](https://onepointech.com/wireless-charging-solutions/), 200 W, bridé à 12,3 V et 2 A. Fiche : 15 à 35 mm d’écart, ±15 mm de décalage, 0,5 W en veille, détection des objets métalliques, marquage CE. **12,3 V n’y figure pas** : c’est un réglage à demander.
- **Secours** · La prise de charge manuelle reste.

![Coupe le long de Nano : la bobine, le trou des fils, le circuit au-dessus de la barre](station/coupe.jpg)

Supposé, à reprendre sur les pièces reçues : place des composants et des bornes sur les deux circuits, diamètre des fils de bobine, place des cosses de la batterie.

## Bobine encastrée

Variante dessinée le 27 décembre, à la demande de Thibaut. **La bosse passe de 6,5 à 3 mm.** Le choix se fait à l’[essai 13](essais.md).

![La bobine sous le plancher aujourd’hui, dans le plancher avec la variante](station/encastree.jpg)

La bobine descend dans une fenêtre découpée dans le plancher d’aluminium. Le lest ne change pas. Du haut vers le bas :

| Pièce | Hauteur au-dessus du sol |
|---|---|
| Lest en acier, avec son trou de 16 mm | à partir de 32 mm |
| Feuille d’aluminium de 0,5 mm, 130 × 130 mm, collée sous le lest | 31,5 à 32 mm |
| Bobine et ferrite, dans la fenêtre de 134 mm | 26 à 31,5 mm |
| Peau imprimée de 3 mm, 1 mm sous la bobine, 4 vis M3 × 6 | 25 à 28 mm |

| | Sous le plancher | Encastrée |
|---|---|---|
| Bosse | 6,5 mm | **3 mm** |
| Garde au sol, au centre | 21,5 mm | **25 mm** |
| Libre au-dessus de la plaque | 12,5 mm | **16 mm** |
| Écart de bobine à bobine, 15 à 35 sur la fiche | 15,5 mm | 19 mm |
| Couplage, 0,40 au moins | 0,58 | 0,50 |
| Chaleur dans le plancher et le lest | 0,14 W | 0,15 W |
| Batterie, pire cas | 43,7 °C | 43,7 °C |
| Champ au bord de Nano, module non bridé, 27 µT au plus | 7,7 µT | 8,2 µT |
| Papier aluminium oublié, à 23 W, sans aucune coupure | 97 °C | 104 °C |
| Masse | | −190 g |
| Marge au freinage, 10 mm au moins | 12,8 mm | 12,2 mm |
| Pièces en plus | | une feuille d’aluminium |

- **Le risque** · La bobine est entourée d’aluminium à 7 mm. La détection d’objet du TE03 peut le prendre pour un objet oublié, plus facilement que dans la version actuelle. Aucun calcul ne le dit : c’est l’essai 13.
- **Un papier aluminium oublié chauffe un peu plus** · Le couplage est plus faible, la bobine du sol prend plus de courant. Les sondes coupent toujours quand il est à 78 °C.
- **Fente à ébavurer** · Les fils de la bobine passent à 2 mm de son bord, sans tube de silicone à cet endroit.
- **La feuille de 0,5 mm est nécessaire.** Sans elle, l’acier chauffe de 0,9 W, pour 0,5 W visés. Elle doit couvrir la fenêtre à 5 mm près de chaque côté.
- **Le plancher reste assez raide** · Il ne fait que 4 % de la raideur du socle, le lest fait le reste. La fenêtre en retire la moitié. Estimé à la main.
- **Pourquoi pas zéro ?** Il faudrait aussi ouvrir la tôle de lest de 5 mm : une deuxième tôle à refaire, 580 g de lest en moins tout en bas, pour 1 mm gagné.
- Pièces de la variante dans [`station/encastree/`](station/encastree/), une par une. Le reste est commun.

![Le dessous de Nano, avec la peau de 3 mm](station/dessous.jpg)

## La coupure indépendante

Condition 3 de la charge de nuit. Elle marche sans le Pi et sans le logiciel. **La place est dessinée, pas le schéma.**

| Barrière | Ce qui la déclenche |
|---|---|
| La station s’arrête d’elle-même | 12,3 V atteints |
| Carte de protection | plus de 12,6 V. Piste : un circuit du type LTC4365, qui a une fiche complète |
| Thermostat | la batterie passe 45 °C. Ces pièces ont ± 5 °C : il s’ouvre entre 40 et 50 °C |
| Batterie | son propre circuit coupe aussi. Rebelcell ne publie pas les seuils |

- En canicule, le thermostat lit 36 °C (calculé) : il ne coupe pas à tort.
- Le seuil de 50 °C, dans le mauvais cas, dépasse les 45 °C de la notice. Un modèle à ± 3 °C serait mieux, s’il existe avec une fiche.
- La carte mesure aussi le courant de charge, pour l’accostage et l’alerte. Le nouveau socle n’avait plus cette mesure.
- **À faire relire par quelqu’un de qualifié avant tout essai.**

## Énergie

Batterie de 323 Wh, utilisée de 90 à 15 %. Consommations reprises de l’étude du socle du 25 décembre, estimées.

| | Bas | Probable | Haut |
|---|---|---|---|
| Ménage, moyenne | 16 W | 29 W | 58 W |
| Ménage d’une traite | 15 h | 8 h 15 | 4 h 10 |

| Recharge de 15 à 90 % | Moteurs coupés, Pi au repos (3,5 W) | Tout allumé (14,6 W) |
|---|---|---|
| **2 A, 23 W** | **13 h** | 30 h : trop long |
| 3 A, 35 W | 8 h 20 | 13 h |

- **En 10 h de nuit à 2 A, Nano reprend 57 % de batterie**, soit 6 h de ménage. Au-delà, il lui faut des pauses dans la journée.
- **Couper les moteurs n’est pas qu’une sécurité** : sans cela, la nuit ne suffit pas. La bobine du gros relais prend 1,7 W à elle seule (calculé).
- « Endormi à 0,3 W », écrit ici jusqu’au 26 décembre, ne va plus : c’est le Pi qui garde les moteurs coupés. Éteint, il les rallume.
- **À la prise** : 435 Wh pour une recharge complète.

## Bobines et métal

Calcul des champs en 2D autour de l’axe, à 130 kHz, avec le plancher de 4 mm et le lest de 17 mm. Écart de 2,3 % avec la formule de Maxwell.

| À 23 W | Couplage | Chaleur dans le plancher |
|---|---|---|
| Bobines seules, sans métal | 0,62 | |
| **Ferrite de 2 mm, sous le plancher** | **0,58** | **0,14 W** |
| Sans ferrite, sous le plancher | 0,18 | 6,5 W |
| Ferrite, écart de 25 mm | 0,39 | 0,17 W |

- L’aluminium arrête le champ : le lest en acier ne chauffe pas.
- À 15 mm de décalage, il reste 76 à 90 % du couplage.
- Au bord de Nano, le champ vaut 5 µT, 8 µT si le module n’est pas bridé. La [limite ICNIRP pour le public](https://www.icnirp.org/cms/upload/publications/ICNIRPLFgdl.pdf) est de 27 µT.

## Chaleur

![Chaleur sur la plaque](chaleur.png)

Modèle 3D du nouveau socle posé sur la plaque, en régime établi. Échange avec l’air connu à ± 30 %.

| | Batterie | Dessus de la plaque | Circuit récepteur |
|---|---|---|---|
| **Nuit normale, 20 °C, 2 A** | **22 °C** | 21 °C | 37 °C |
| **Canicule, 35 °C, 2 A** | **37 °C** | 36 °C | 52 °C |
| Pire cas : 35 °C, housse, tapis, tout allumé, module non bridé | **43,7 °C**, pour 45 au plus | 40 °C | 71 °C |
| 3 A, canicule | 38 °C | 36 °C | 60 °C |
| 3 A, pire cas | **47 °C : refusé** | 41 °C | 89 °C |

- **Le point chaud est le circuit récepteur**, 2,8 W. Il chauffe la batterie par son flanc, à travers 7,5 mm d’air. Une nuit normale, c’est 2 °C de plus que la pièce.
- **L’adhésif aluminium sur ce flanc est nécessaire** : il renvoie la chaleur du circuit. Sans lui, le pire cas donne 45,1 °C, au-dessus de la limite. Les 44,5 °C écrits ici le matin du 27 décembre étaient trop bas : le calcul lisait la batterie trop loin de sa face chaude.
- La barre d’acier de 2 kg, juste dessous, étale cette chaleur.
- Le reste ne compte pas : 0,2 W dans les bobines et le plancher, 0,3 W dans la batterie.
- Le pire cas passe avec 1,3 °C de marge, moins que l’erreur du calcul. Les conditions de la nuit l’écartent : sol dur, moteurs coupés, rien sur Nano. **Pas de housse pendant la charge.**
- Le support en PETG reste sous 55 °C.

| Air dans le boîtier | Côté cartes | Côté bloc |
|---|---|---|
| Nuit normale, 20 °C | 35 °C | 43 °C |
| Canicule, 35 °C | 50 °C | 58 °C |
| Pire cas, module non bridé | 54,5 °C, pour 55 °C au plus | 60 °C, pour 66 °C visés |

**Le côté cartes n’a plus de marge dans le pire cas** : à 12,3 V, le module perd plus qu’à 29 V. À mesurer dès le premier essai. Sinon, élargir les ouvertures.

**Objet métallique oublié sur la plaque**

| Objet | À 23 W | Module non bridé |
|---|---|---|
| Pièce de 1 € | 30 °C | 42 °C |
| Pièce de 5 centimes | 40 °C | 62 °C |
| Papier aluminium, 6 cm | **97 °C** | **189 °C** |

Trois barrières, dans l’ordre :

1. Le module détecte l’objet et coupe. À vérifier avec le papier aluminium.
2. Une sonde atteint 60 °C et coupe le 48 V. Le papier aluminium est alors à 78 °C au plus, où qu’il soit posé. Une seule sonde au centre ne suffisait pas : à 50 mm du centre, il montait à 137 °C.
3. Le bridage à 2 A, demandé à l’usine, et le bloc de 60 W limitent ce qui peut passer.

Le calcul suppose que l’objet chauffe autant hors du centre qu’au centre. À mesurer sur table.

## Refaire les calculs

`uv run --no-project 3d-builds/recharge/source/etude.py` compare avec `resultats.json` et échoue si une cible n’est plus tenue. `--write` accepte les nouvelles valeurs. Le contrôle s’appelle `recharge` dans le [banc](../../nano-banc.html#checks).

`uv run --no-project 3d-builds/recharge/source/place.py` cherche les contacts entre la station, le récepteur et Nano, et compare les tailles du modèle de chaleur à celles des pièces. C’est le contrôle `station`.

`source/rendu.py` refait les images de Nano à partir de la 3D. `source/variante.py` assemble le projet 3D de la bobine encastrée. Les deux contrôles couvrent aussi cette version.

Estimé, à mesurer : rendement du module à 12,3 V et 2 A (80 %, de 73 à 86 %), ferrite et bobinage du TE03, fréquence, consommation de Nano, échange avec l’air (± 30 %).

## Arrivée

1. Nano s’approche avec sa carte, puis se cale sur le repère de la plaque, lu par la caméra.
2. Il avance de côté, lentement. Le repère passe sous lui : les 20 derniers centimètres se font avec les roues.
3. Il cherche le meilleur point en se décalant de 5 mm à la fois, et garde la position où le courant de charge est le plus fort.
4. Il se replie, pose le bras, verrouille J1 et J2, puis coupe ses moteurs. Demande le second petit relais, voir « À décider ».

## Si la charge ne vient pas

1. Il recule et recommence trois fois.
2. Il envoie une alerte avec la cause : pas de champ, objet métallique ou passage bloqué.
3. Il coupe ses moteurs et attend. Il rentre toujours à 15 % : il lui reste environ 14 h.

Une deuxième plaque identique dans une autre pièce couvre une prise coupée ou un passage bloqué.

## Reste à régler

- **Le métal de Nano peut couper la charge.** Le calcul passe avec de la ferrite, mais la détection d’objet du TE03 peut prendre le plancher pour un objet oublié. Le fabricant doit la régler avec le plancher en place. Sinon, contacts à ressort. Voir [les essais](essais.md).
- Poser le récepteur sur le robot fini : [les étapes](../../prototype/3-cablage/RECHARGE.md). Coucher Nano sur le flanc pour visser la bobine n’a pas été vérifié sur la 3D.
- Dessiner les schémas de la carte de coupure de la station et de la carte de protection de Nano, puis les faire relire par quelqu’un de qualifié.
- Voir le repère gris sur gris depuis la caméra, le soir et de jour. Sinon, contraste plus fort ou encre infrarouge.
- Précision d’arrêt réelle de Nano, inconnue. Elle doit rester sous ±15 mm avec la recherche du courant.
- Seuils de porte : 6,5 mm de garde en moins au centre.
- Bras plié sans courant : J3 et J4 n’ont plus de verrou.
- Réveil : J1, J2 et J3 perdent leur nombre de tours hors tension. Sur la plaque, Nano est toujours replié : le logiciel peut le savoir sans demander.
- Place du LiDAR. Thibaut le veut tout en haut, la 3D le montre encore à 153 mm du sol. La recharge ne dépend pas de ce choix.
  Au banc, 110 g de plus sur S3 font passer J1 de 95 à 97 % et retirent 1,1 mm de marge à l’arrêt.
