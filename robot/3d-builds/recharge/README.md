# Recharge autonome par induction

Fiche de conception du 25 décembre 2026, calculée, à valider. Rien n’est dessiné dans 3D Builds, acheté ni mesuré.

![Chaleur sur la plaque](chaleur.png)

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

## Principe

- **Plaque** · 150 × 150 × 9 mm, posée le long d’un mur. Elle ne contient que la bobine. Nano arrive de côté. Elle passe entre les roues, qui laissent environ 40 cm. Aucune roue ne monte dessus.
- **Boîtier au mur** · Le circuit émetteur (100 × 100 × 18 mm) ne tient pas dans la plaque. Il va dans un boîtier au mur, avec l’alimentation 48 V. Longueur du fil entre les deux : à demander au fabricant.
- **Bobine de Nano** · Au centre, sous le plancher en aluminium, entre Z 22,5 et 28, capot de 1 mm. Rien d’autre ne dépasse à cet endroit dans la 3D du 25 décembre. La garde y passe de 28 à 21,5 mm.
- **Ferrite obligatoire** · Une feuille de ferrite entre la bobine et le plancher. Sans elle, plus du tiers de l’énergie part en chaleur (voir les calculs).
- **Circuit récepteur** · 90 × 90 × 18 mm, debout entre le convertisseur et la batterie, à X −100. La place est libre dans la 3D. À confirmer avec l’étude du socle en cours, qui déplace les composants.
- **Écart** · 15,5 mm de bobine à bobine, 12,5 mm libres entre Nano et la plaque.
- **Module** · [ONEPOINTECH TE03](https://onepointech.com/wireless-charging-solutions/), 200 W, bridé. Fiche : 15 à 35 mm d’écart, ±15 mm de décalage, bobines de 120 × 120 × 5,5 mm, 0,5 W en veille, détection des objets métalliques, marquage CE. Sortie réglable à 29,2 V selon le fabricant. Prix sur devis, une paire possible. Le TD01 de 60 W n’a pas le marquage CE et ne tolère que ±10 mm.
- **Batterie** · 24 V LiFePO4, environ 10 Ah, 256 Wh. La nomenclature dit encore 12 V.
- **Circuit** · Récepteur → fusible → BMS, avant l’arrêt d’urgence et l’interrupteur. La plaque réveille le récepteur : un Nano éteint ou vide se recharge quand même, s’il est posé dessus.
- **Secours** · La prise de charge manuelle reste.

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

Modèle 3D du socle posé sur la plaque, en régime établi. Écart de moins de 1 °C avec le modèle de l’étude du socle, pour 6 W dans la bobine.

| | Batterie | Dessus de la plaque | Circuit récepteur |
|---|---|---|---|
| Nuit normale, 20 °C, 1 A | 20 °C | 20 °C | 31 °C |
| Même nuit, circuit vissé sur le lest | 22 °C | 21 °C | 24 °C |
| 2 A, 20 °C | 21 °C | 21 °C | 39 °C |
| Canicule, 35 °C, 1 A | 35 °C | 35 °C | 46 °C |
| Pire cas : 35 °C, housse, tapis, Nano allumé, module non bridé | 42 °C | 41 °C | 65 °C |

- La chaleur vient des circuits, pas des bobines : 2,2 W dans Nano, 2,2 W dans le boîtier au mur, 0,3 W dans les bobines et le plancher.
- Une batterie LiFePO4 se charge entre 0 et 45 °C. Le pire cas laisse 3 °C : bloquer la charge au-dessus de 43 °C.
- Le circuit récepteur est le seul point chaud. Le visser sur le lest le refroidit de 7 °C, contre 1 °C de plus pour la batterie.

**Objet métallique oublié sur la plaque**

| Objet | À 27 W | Module non bridé, 117 W |
|---|---|---|
| Pièce de 1 € | 32 °C | 71 °C |
| Pièce de 5 centimes | 43 °C | 121 °C |
| Papier aluminium, 6 cm | **109 °C** | **409 °C** |

Le bridage à 1 A se demande donc à l’usine, pas dans le logiciel de Nano. La détection d’objet du module doit couper sur le papier aluminium. À 27 W, une pièce ne prend que 0,4 à 0,7 W et peut passer inaperçue, sans danger.

## Refaire les calculs

`uv run --no-project 3d-builds/recharge/source/etude.py` compare avec `resultats.json` et échoue si une cible n’est plus tenue. `--write` accepte les nouvelles valeurs. Le contrôle s’appelle `recharge` dans le [banc](../../nano-banc.html#checks).

Estimé, à mesurer : rendement du module à 27 W (85 %, de 78 à 91 %), ferrite et bobinage du TE03, fréquence, consommation de Nano, échange avec l’air (± 30 %).
L’électronique allumée n’est comptée dans l’air du socle que pour le pire cas.

## Arrivée

1. Nano s’approche avec sa carte, puis se cale sur un repère collé au mur, lu par la caméra.
2. Il avance de côté, lentement. Les sondes latérales donnent la distance au mur.
3. Il cherche le meilleur point en se décalant de 5 mm à la fois, et garde la position où le courant de charge est le plus fort.
4. Il se replie, pose le bras, verrouille J1 et J2, puis se met en veille.

## Si la charge ne vient pas

1. Il recule et recommence trois fois.
2. Il envoie une alerte avec la cause : pas de champ, objet métallique ou passage bloqué.
3. Il se met en veille. Il rentre toujours à 15 % : il lui reste environ 5 jours en veille.

Une deuxième plaque identique dans une autre pièce couvre une prise coupée ou un passage bloqué.

## À essayer avant de dessiner

Sur table, avec une paire de modules, une tôle d’aluminium de 4 mm et une plaque d’acier de 17 mm derrière la bobine.

| Essai | Réussi si |
|---|---|
| Métal derrière la bobine. **Le fabricant dit que du métal proche peut couper la charge** | 27 W pendant 12 h, sans coupure |
| Décalage de 0 à 30 mm, écart de 12, 15 et 20 mm | 27 W à ±15 mm |
| Pièce de monnaie et papier aluminium sur la plaque | pièce sous 50 °C, coupure avec le papier aluminium |
| Batterie vide, BMS coupé, Nano éteint | la charge démarre seule |
| Température, 12 h | batterie à moins de 3 °C au-dessus de la pièce, circuit à moins de 20 °C |
| 300 arrivées de suite, sur le robot | aucun raté après trois essais : moins de 1 % d’échec, à 95 % de confiance |

Le calcul prévoit que l’aluminium passe avec de la ferrite. Il ne dit pas si la détection d’objet du TE03 le prendra pour un objet oublié : le fabricant doit la régler avec le plancher en place. Sinon, plan B.

## Reste à régler

- Précision d’arrêt réelle de Nano, inconnue. Elle doit rester sous ±15 mm avec la recherche du courant.
- Seuils de porte : 6,5 mm de garde en moins au centre.
- Bras plié sans courant : J3 et J4 n’ont plus de verrou.
- Réveil : J1 et J2 perdent leur nombre de tours hors tension.
- Place du LiDAR. Thibaut le veut tout en haut, la 3D le montre encore à 153 mm du sol. La recharge ne dépend pas de ce choix.
  Au banc, 110 g de plus sur S3 font passer J1 de 95 à 97 % et retirent 1,1 mm de marge à l’arrêt.
