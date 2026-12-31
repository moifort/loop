# Recharge : questions au fabricant et essais sur table

À faire avant d’imprimer la station. Rien n’est encore envoyé : attendre l’accord écrit de Rebelcell.

## Questions à ONEPOINTECH, pour une paire TE03

1. Pouvez-vous régler la sortie à **12,3 V et 2 A à l’usine**, sans logiciel de notre côté ? Précision de la tension et du courant ? À défaut, votre TD01 de 60 W, plus proche de 12 V, le peut-il ? Votre site ne lui donne ni marquage CE ni ± 15 mm.
2. La bobine réceptrice sera à 5,5 mm sous une **tôle d’aluminium de 4 mm, avec 17 mm d’acier derrière**. Avec votre ferrite, la charge démarre-t-elle ? Pouvez-vous régler la détection d’objet avec cette tôle ?
   Même question avec la bobine **dans une fenêtre de 134 mm découpée dans cette tôle**, 7 mm d’aluminium libre autour d’elle, et une feuille d’aluminium de 0,5 mm entre la ferrite et l’acier. Quelle marge minimale entre la bobine et le bord ?
3. La détection coupe-t-elle avec un **papier aluminium de 6 cm** à 23 W ? Et avec une pièce de monnaie ?
4. Que fait le module si le 48 V est coupé puis remis ? Repart-il seul ?
5. Le récepteur démarre-t-il sur une **batterie vide ou dont le BMS a coupé** (0 V) ?
6. Peut-on avoir les fils de la **bobine émettrice à 30 cm**, isolés, avec bornes à vis ? Le réglage et le marquage CE restent-ils valables ? Diamètre et rayon de pliage ?
7. Plans cotés des deux circuits : trous, bornes, hauteur des composants, fichiers STEP.
8. Rendement et température à 23 W. Le module accepte-t-il un bloc de 48 V et 60 W ?
9. Prix d’une paire, délai, certificat CE et rapport d’essai.

## Essais sur table

Matériel : une paire de modules, le bloc 48 V, une tôle d’aluminium de 4 mm et de 300 × 260 mm **avec une fenêtre de 134 mm et sa chute**, une feuille d’aluminium de 0,5 mm et de 130 × 130 mm, 17 mm d’acier, la batterie, une résistance de charge, un wattmètre, un thermomètre à sondes.

La même tôle sert aux essais 1 et 13 : chute en place, puis chute retirée.

| N° | Essai | Réussi si |
|---|---|---|
| 1 | **Métal derrière la bobine**, écart de 15,5 mm, 12 h | 2 A sans une seule coupure |
| 2 | Décalage de 0 à 30 mm, écarts de 12, 15 et 20 mm | 2 A jusqu’à ±15 mm |
| 3 | Papier aluminium de 6 cm au centre, à 25 et à 50 mm, module seul puis avec les sondes. À faire avec la bobine retenue, encastrée ou non | coupure, papier sous 85 °C |
| 4 | Pièces de 1 € et de 5 centimes | pièce sous 50 °C |
| 5 | Batterie vide, BMS coupé, Nano éteint | la charge démarre seule |
| 6 | 48 V coupé puis remis, dix fois | la charge repart seule dix fois |
| 7 | Température pendant une charge complète, **de jour et surveillée** | batterie à moins de 3 °C au-dessus de la pièce, circuit à moins de 20 °C |
| 8 | Boîtier fermé, 2 A pendant 12 h | air à moins de 55 °C côté cartes, de 66 °C côté bloc, ramené à une pièce à 35 °C |
| 9 | Repère gris sur gris, de 0,4 à 1 m, de jour, le soir et lampe allumée | lu à chaque image |
| 10 | 300 arrivées de suite, sur le robot | aucun raté après trois essais : moins de 1 % d’échec, à 95 % de confiance |
| 11 | Carte de protection, sur une alimentation réglable, sans batterie | coupe entre 12,4 et 12,8 V, sans le Pi |
| 12 | Thermostat dans un bain chaud, avec un thermomètre | s’ouvre entre 40 et 50 °C, noter la valeur |
| 13 | **Bobine encastrée** : dans la fenêtre, feuille de 0,5 mm et acier derrière, écart de 19 mm, 12 h. Puis décalée de 15 mm dans les quatre sens, 10 minutes chacun | 2 A sans une seule coupure, bord de la fenêtre et acier à moins de 5 °C au-dessus de la pièce |

**Les essais 1 et 13 décident de tout**, à faire l’un après l’autre, le même jour.

| Essai 13, encastrée | Essai 1, sous la tôle | Suite |
|---|---|---|
| réussi | peu importe | bobine encastrée, bosse de 3 mm |
| échoué, même après réglage par le fabricant | réussi | la chute retourne dans la fenêtre, le bac de 6,5 mm se visse dessous |
| échoué | échoué | contacts à ressort |

L’essai 3 se fait sur une surface qui ne brûle pas, sans quitter la table.
