# Recharge : questions au fabricant et essais sur table

À faire avant d’imprimer la station. Rien n’est encore envoyé.

## Questions à ONEPOINTECH, pour une paire TE03

1. Pouvez-vous régler la sortie à **29,2 V et 1 A à l’usine**, sans logiciel de notre côté ?
2. La bobine réceptrice sera à 5,5 mm sous une **tôle d’aluminium de 4 mm, avec 17 mm d’acier derrière**. Avec votre ferrite, la charge démarre-t-elle ? Pouvez-vous régler la détection d’objet avec cette tôle ?
3. La détection coupe-t-elle avec un **papier aluminium de 6 cm** à 27 W ? Et avec une pièce de monnaie ?
4. Que fait le module si le 48 V est coupé puis remis ? Repart-il seul ?
5. Le récepteur démarre-t-il sur une **batterie LiFePO4 vide ou dont le BMS a coupé** (0 V) ?
6. Longueur, diamètre et rayon de pliage des fils de bobine. Peut-on les avoir à 30 cm, avec bornes à vis ?
7. Plans cotés des deux circuits : trous, bornes, hauteur des composants, fichiers STEP.
8. Rendement et température à 27 W. Le module accepte-t-il un bloc de 48 V et 60 W ?
9. Prix d’une paire, délai, certificat CE et rapport d’essai.

## Essais sur table

Matériel : une paire de modules, le bloc 48 V, une tôle d’aluminium de 4 mm, 17 mm d’acier, la batterie, un wattmètre, un thermomètre à sondes.

| N° | Essai | Réussi si |
|---|---|---|
| 1 | **Métal derrière la bobine**, écart de 15,5 mm, 12 h | 27 W sans une seule coupure |
| 2 | Décalage de 0 à 30 mm, écarts de 12, 15 et 20 mm | 27 W jusqu’à ±15 mm |
| 3 | Papier aluminium de 6 cm au centre, à 25 et à 50 mm, module seul puis avec les sondes | coupure, papier sous 85 °C |
| 4 | Pièces de 1 € et de 5 centimes | pièce sous 50 °C |
| 5 | Batterie vide, BMS coupé, Nano éteint | la charge démarre seule |
| 6 | 48 V coupé puis remis, dix fois | la charge repart seule dix fois |
| 7 | Température pendant une nuit | batterie à moins de 3 °C au-dessus de la pièce, circuit à moins de 20 °C |
| 8 | 300 arrivées de suite, sur le robot | aucun raté après trois essais : moins de 1 % d’échec, à 95 % de confiance |

L’essai 1 décide de tout. S’il échoue même après réglage par le fabricant, on passe aux contacts à ressort.
L’essai 3 se fait sur une surface qui ne brûle pas, sans quitter la table.
