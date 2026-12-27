# Ajouter la recharge sans fil

**Nano se monte d’abord sans elle.** On l’ajoute plus tard, sur le robot fini. Tout est calculé sur la 3D, rien n’est mesuré.

![Le récepteur au-dessus de la barre d’acier, vu de dessus, le S ôté](img/recepteur.png)

## Pas avant

1. **Rebelcell accepte par écrit** la charge de nuit sans surveillance. Avant sa réponse, ne rien acheter pour la recharge.
2. **Les essais 1 et 13 de la station** ont dit si la bobine entre dans la fenêtre ([essais](../../3d-builds/recharge/essais.md)).
3. **Le schéma de la carte de protection est dessiné, puis relu par quelqu’un de qualifié.** Aujourd’hui, sa place est dessinée, pas son schéma.
4. Nano roule et se charge à la prise depuis au moins dix charges, sans rien d’anormal.

## Ce que le robot a déjà

| Fait dès le premier montage | Pourquoi |
|---|---|
| Fenêtre de 134 mm, fente et quatre M3 dans la plaque d’aluminium | la bobine s’y loge |
| Trou de 16 mm dans les trois tôles d’acier, 12,5 mm dans le berceau | ses fils montent |
| Fil rouge de charge coupé à 60 cm au lieu de 50 | son nouveau trajet en demande 52, dénudage compris |

## À préparer sur la table

Pièces : lignes RX1 à RX6 de la [liste d’achats](../1-achats/achats.csv), plateaux `17-recharge-peau` et `18-recharge-support`, quatre vis M3 × 6 fraisées, prises dans le lot **V5** : il en reste 22.

- [ ] Relier le circuit récepteur et la carte de protection entre eux. **Une fois en place, le S passe à 5 cm au-dessus : aucun tournevis droit n’atteint plus ces vis.** Seules les deux bornes de la bobine restent accessibles.
- [ ] Régler la sortie sur **12,3 V et 2 A**. La mesurer sur une charge d’essai, jamais sur la batterie.
- [ ] Sur une alimentation réglable, sans batterie : la carte de protection coupe entre 12,4 et 12,8 V.
- [ ] Thermostat dans un bain chaud : il s’ouvre entre 40 et 50 °C.

## Poser

- [ ] Nano replié, éteint. **F1 tiré, cosse rouge de la batterie ôtée et isolée, puis la noire.** Chargeur débranché.
- [ ] Sangler ensemble le S et le bras repliés. Coucher Nano sur le flanc, à deux, sur de la mousse, en le portant par la plaque. **Ce geste n’a pas été vérifié sur la 3D** : regarder d’abord où il s’appuie, aucun poids sur le bras ni sur la caméra.
- [ ] Coller la feuille d’aluminium sous l’acier, au centre de la fenêtre.
- [ ] Aplatir le tube de silicone, le pousser par la fente dans le trou de 16 mm. Il reprend sa forme et protège les fils du bord de l’acier.
- [ ] Coller la bobine sur la feuille : la ferrite contre la feuille, le cuivre vers le sol. Monter ses deux fils par la fente, dans le tube.
- [ ] Visser la peau, quatre M3 × 6 fraisées, 0,4 N·m. Redresser Nano.
- [ ] Ouvrir la sangle de la barre d’acier, poser le support, refermer la sangle par-dessus.
- [ ] Poser les deux cartes ensemble : sous les crochets, puis clic. Le circuit à gauche, la carte de protection à droite.
- [ ] Coller le thermostat sur le flanc de la batterie, face au circuit. L’adhésif aluminium couvre tout ce flanc, **loin des cosses : il conduit**.
- [ ] Visser les deux fils de la bobine sur le circuit récepteur.

## Brancher

Deux fils de C3 passent sous la carte : le rouge de W5 à W7, le noir de W8 à la barre 0 V. **Batterie toujours débranchée**, les couper sous la carte et dénuder les quatre bouts sur 10 mm. Lever le levier, enfoncer, rabattre, tirer pour vérifier.

| Levier, de l’arrière vers l’avant | Fil | Vient de | Longueur dessinée |
|---|---|---|---|
| 1 | rouge 1,5 mm² | W5, côté batterie | 29 cm |
| 2 | noir 1,5 mm² | barre 0 V, côté batterie | 31 cm |
| 3 | rouge 1,5 mm² | W7, côté prise | 22 cm |
| 4 | noir 1,5 mm² | W8, côté prise | 20 cm |

**Les autres fils**

| Fil | De | À | Quand |
|---|---|---|---|
| deux fils de la bobine, 3 mm | bobine | circuit récepteur | sur le robot, au tournevis |
| rouge et noir AWG 20, 4 cm | sortie du circuit | carte de protection | sur la table |
| deux fils du thermostat | flanc de la batterie | carte de protection | sur la table, puis coller le thermostat |
| quatre fils Dupont de 30 cm, mesure du courant | carte de protection | ordinateur, pattes 1, 3, 5 et 9 | sur le robot, à la main |

La borne est une [WAGO 2604-1104](https://www.wago.com/gb/pcb-terminal-blocks-and-pluggable-connectors/pcb-terminal-block/p/2604-1104), quatre leviers. F3, 5 A, protège toujours ces fils.

## Avant de remettre la batterie

| Fais | Tu dois lire |
|---|---|
| Ohmmètre entre les leviers 1 et 2, puis 3 et 4 | jamais 0 |
| Ohmmètre du levier 1 à W5, puis du levier 3 à W7 | moins de 0,3 Ω |
| Ohmmètre du levier 2 à la barre 0 V, puis du levier 4 à W8 | moins de 0,3 Ω |
| Tirer sur chaque fil | rien ne bouge |
| Batterie remise, F1 puis F3 posés : volts entre les leviers 1 et 2 | batterie, sans signe moins |
| Nano sur sa plaque, dix charges complètes **de jour, surveillées** | batterie à moins de 3 °C au-dessus de la pièce |

- **Jamais le chargeur filaire et la plaque ensemble** : 4 A et 2 A, soit 6 A pour un fusible de 5 A.
- **La nuit reste fermée** tant que les cinq conditions de [DECISIONS.md](../7-preuves/DECISIONS.md) ne sont pas remplies.
- La station elle-même, sa chaleur et ses essais : [fiche de la recharge](../../3d-builds/recharge/README.md).

## Ce qui change sur le robot

| | Sans la recharge | Avec |
|---|---|---|
| Poids à vide | 26,2 kg | 26,7 kg |
| Marge à l’arrêt, 20 mm demandés | 23,9 mm | 25,1 mm |
| Marge au freinage, 10 mm demandés | **10,9 mm** | 12,3 mm |
| Garde au sol, au centre | 28 mm | 25 mm |

**Sans la recharge, la marge au freinage est mince** : la fenêtre retire 0,2 kg tout en bas. Reposer la chute dans la fenêtre, collée sous l’acier avec l’adhésif double face, la ramène à 11,6 mm environ (estimé).
