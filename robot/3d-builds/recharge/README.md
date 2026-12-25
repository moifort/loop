# Recharge autonome par induction

Fiche de conception du 25 décembre 2026, à valider. Rien n’est dessiné dans 3D Builds, acheté ni mesuré.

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

L’objection de chaleur portait sur 150 W. À 30 W, la perte tombe à 3 à 7 W, partagée entre la plaque et Nano.

## Principe

- **Plaque** · 150 × 150 × 9 mm, posée le long d’un mur. Nano arrive de côté. Elle passe entre les roues, qui laissent environ 40 cm. Aucune roue ne monte dessus.
- **Bobine de Nano** · Au centre, sous le plancher en aluminium, entre Z 22,5 et 28. Capot de 1 mm : la garde passe de 24 à 21,5 mm. Le plancher sert d’écran entre la bobine et le lest en acier.
- **Écart** · 15,5 mm de bobine à bobine, 12,5 mm libres entre Nano et la plaque.
- **Module** · [ONEPOINTECH TE03](https://onepointech.com/wireless-charging-solutions/), 200 W, bridé. Fiche : 15 à 35 mm d’écart, ±15 mm de décalage, bobines de 120 × 120 × 5,5 mm, 0,5 W en veille, détection des objets métalliques, marquage CE. Sortie réglable à 29,2 V selon le fabricant. Prix sur devis, une paire possible. Le TD01 de 60 W n’a pas le marquage CE et ne tolère que ±10 mm.
- **Batterie** · 24 V LiFePO4, environ 10 Ah, 256 Wh. La nomenclature dit encore 12 V.
- **Circuit** · Récepteur → fusible → BMS, avant l’arrêt d’urgence et l’interrupteur. La plaque réveille le récepteur : un Nano éteint ou vide se recharge quand même, s’il est posé dessus.
- **Secours** · La prise de charge manuelle reste.

## Énergie

| Cas | Calcul | Résultat |
|---|---|---|
| Recharge de 0 à 90 %, 1 A | 230 Wh à 27 W, Nano en veille | 8 h 30 |
| Recharge de 0 à 90 %, 2 A | 230 Wh à 55 W, Nano en veille | 4 h 10 |
| Même recharge à 1 A, Nano allumé (10 W) | 230 Wh à 17 W | 13 h 30 : trop long pour une nuit |
| 8 h d’autonomie | 230 Wh | 29 W de moyenne au plus |
| 12 h d’autonomie | 230 Wh | 19 W de moyenne au plus |

Réglage proposé : 1 A la nuit, 2 A si Nano doit repartir vite. Arrêt à 90 %, reprise à 75 %, charge complète de temps en temps pour équilibrer les cellules.
Les 10 W allumé et 0,5 W en veille sont des estimations.

## Arrivée

1. Nano s’approche avec sa carte, puis se cale sur un repère collé au mur, lu par la caméra.
2. Il avance de côté, lentement. Les sondes latérales donnent la distance au mur.
3. Il cherche le meilleur point en se décalant de 5 mm à la fois, et garde la position où le courant de charge est le plus fort.
4. Il se replie, pose le bras, verrouille J1 et J2, puis se met en veille.

## Si la charge ne vient pas

1. Il recule et recommence trois fois.
2. Il envoie une alerte avec la cause : pas de champ, objet métallique ou passage bloqué.
3. Il se met en veille. Il rentre toujours à 30 % : il lui reste environ 6 jours en veille.

Une deuxième plaque identique dans une autre pièce couvre une prise coupée ou un passage bloqué.

## À essayer avant de dessiner

Sur table, avec une paire de modules, une tôle d’aluminium de 4 mm et une plaque d’acier de 17 mm derrière la bobine.

| Essai | Réussi si |
|---|---|
| Métal derrière la bobine. **Le fabricant dit que du métal proche peut couper la charge** | 30 W pendant 12 h, sans coupure |
| Décalage de 0 à 30 mm, écart de 12, 15 et 20 mm | 30 W à ±15 mm |
| Pièce de monnaie et papier aluminium sur la plaque | coupure, objet sous 50 °C |
| Batterie vide, BMS coupé, Nano éteint | la charge démarre seule |
| Température de la bobine et du dessous de la batterie, 12 h | moins de 10 °C au-dessus de la pièce |
| 300 arrivées de suite, sur le robot | aucun raté après trois essais : moins de 1 % d’échec, à 95 % de confiance |

Si le premier essai échoue : ouvrir le plancher sous la bobine et ajouter de la ferrite, puis passer au plan B.

## Reste à régler

- Place du circuit récepteur dans le socle, 90 × 90 × 18 mm.
- Précision d’arrêt réelle de Nano, inconnue. Elle doit rester sous ±15 mm avec la recherche du courant.
- Seuils de porte : 2,5 mm de garde en moins.
- Bras plié sans courant : J3 et J4 n’ont plus de verrou.
- Réveil : J1 et J2 perdent leur nombre de tours hors tension.
- Place du LiDAR. Thibaut le veut tout en haut, la 3D le montre encore à 153 mm du sol. La recharge ne dépend pas de ce choix.
  Au banc, 110 g de plus sur S3 font passer J1 de 95 à 97 % et retirent 1,1 mm de marge à l’arrêt.
