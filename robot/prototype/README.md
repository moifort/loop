# Nano S, dossier de construction

![Nano S](img/nano-s.png)

**Le dossier est complet : quoi acheter, quoi imprimer, comment monter, quoi essayer. Tout est calculé, rien n’est mesuré. Les 98 % ne sont pas prouvés : ce sont les essais qui les donneront**

## Par où commencer

1. **Aujourd'hui, sans payer** : les deux devis d'atelier et la question au vendeur de la batterie. Tout est prêt dans [1-achats/ACHATS.md](1-achats/ACHATS.md).
2. **La première commande, 1 084 €** : un seul gros moteur, de quoi l'essayer, et toutes les vis.
3. **En l'attendant** : piloter le Nano virtuel, 15 minutes sur le Mac ([5-logiciel/GUIDE.md](5-logiciel/GUIDE.md), § 1), et imprimer la pièce témoin ([2-impression/TEMOIN.md](2-impression/TEMOIN.md)).
4. **À réception** : les essais, dans l'ordre ([6-essais/PLAN.md](6-essais/PLAN.md)). L'essai **E3** décide de tout le reste : le gros moteur tient-il le poids de Nano 30 minutes sans chauffer ?
5. **Monter** : [4-montage/NOTICE.md](4-montage/NOTICE.md), étape par étape, avec les images.

| Dossier | Dedans |
|---|---|
| [1-achats](1-achats/ACHATS.md) | Quoi commander, chez qui, dans quel ordre. Plans et messages prêts pour les ateliers |
| [2-impression](2-impression/PLATEAUX.md) | Les plateaux prêts à ouvrir dans Bambu Studio, dans l'ordre |
| [3-cablage](3-cablage/MISE-EN-ROUTE.md) | Le schéma, chaque câble, chaque contrôle avant d'allumer. [La recharge sans fil](3-cablage/RECHARGE.md), à ajouter plus tard |
| [4-montage](4-montage/NOTICE.md) | La notice : sachets, étapes, vis, outils |
| [5-logiciel](5-logiciel/GUIDE.md) | Le programme de Nano et son mode d'emploi |
| [6-essais](6-essais/PLAN.md) | Les essais, leurs seuils, les remèdes si ça ne marche pas |
| [7-preuves](7-preuves/PREUVES.md) | Ce qui a été vérifié, ce qui a été écarté et pourquoi |

## En chiffres

| | |
|---|---|
| Prix | 7 218 € en quatre commandes : 1 084, 2 576, 2 239 et 1 319 € (60 % lu chez le vendeur, 40 % estimé, aucun devis) |
| Forme | inchangée : 65 × 27 cm, S de 770 mm replié et 1 288 mm déplié, bras de 72 cm |
| Poids | 26,2 kg à vide, dont 12,7 de lest et de plaques d’acier |
| Équilibre | 23 mm de marge à l’arrêt (20 demandés), 10 mm au freinage (10 demandés) |
| Avec la recharge sans fil | 26,7 kg, 25 mm à l’arrêt et 12 mm au freinage |
| Moteur le plus chargé | J1, 79 % de son couple nominal (80 au plus) |
| Impression | 25 plateaux et une pièce témoin, 189 h de machine, 5,4 kg de PETG, 7 bobines. Deux plateaux sont pour la recharge sans fil |
| Montage | 72 étapes en 12 sachets, 150 vis. Environ 58 h de présence, montage et essais compris (estimé) |

| Replié | Les fils du bras | Le socle |
|---|---|---|
| ![Replié](img/nano-s-plie.png) | ![Bras](img/fils-bras.png) | ![Socle](img/socle.png) |

## Les 98 %

Aucun calcul ne peut les promettre. Voici l’estimation honnête, tirée des 58 risques du [registre](6-essais/REGISTRE.csv) :

| Quand | Chance que tout marche | Plage à 90 % |
|---|---|---|
| Tout acheter et tout monter d’un coup | moins de 0,1 % | 0 à 0,1 % |
| Premier essai complet, après les essais de chaque commande | 2 % | 0 à 13 % |
| Après un remède sur chaque panne prévue | 35 % | 3 à 71 % |
| Après une seconde boucle de corrections | 77 % | 47 à 92 % |

Ce qui fait monter le chiffre, ce sont les essais, pas un calcul de plus. Le premier risque reste ce que personne n’a vu : pendant la dernière heure, les relectures trouvaient encore un trou de vis bouché, deux fiches USB qui ne passaient pas et une pièce du bras trop faible, qu’il faut coller. C’est corrigé. Il en reste sûrement d’autres.

## À toi de trancher

1. **Les deux ateliers et la batterie.** Les messages sont prêts, à toi de les envoyer. Aucun devis n’est reçu : les prix d’atelier sont estimés.
2. **La recharge : tranché le 26 décembre, Nano se recharge seul la nuit.** La batterie prévue reste, à condition que Rebelcell l’accepte par écrit : la question est dans le message à envoyer. Le récepteur sans fil est maintenant dans le robot dessiné, avec ses fils ([comment l’ajouter](3-cablage/RECHARGE.md), [fiche de la station](../3d-builds/recharge/README.md)). Les tôles à commander ont déjà sa fenêtre et ses trous. Le reste ne s’achète pas avant la réponse de Rebelcell. **Tant que les cinq conditions de [DECISIONS.md](7-preuves/DECISIONS.md) ne sont pas remplies, on charge à la prise, de jour, avec quelqu’un à la maison.**
3. **Le bras qui descend courant coupé.** Il est freiné, pas retenu. Un frein mécanique à J1 et J2 le retiendrait, au prix de pièces et de poids en hauteur. Pas étudié en détail. Je conseille d’essayer sans.
4. **Un cinquième ST-3200 d’avance**, 325 € l’un, environ 400 avec les taxes (estimé). Utile seulement si E3 passe : sans lui, un moteur mort arrête tout pendant deux à quatre semaines.

## À savoir avant de l'allumer

- **Le bouton d'arrêt fait descendre le bras**, freiné, en quelques secondes. S'il est sorti sur le côté, le S descend avec lui. Pour finir une séance : `x`, Nano se replie, puis couper.
- **Batterie lithium** : chargeur de 12,6 V seulement, sur un sol dur, quelqu'un à la maison, jamais la nuit tant que les cinq conditions de la charge de nuit ne sont pas remplies.
- **Si le bouton ne coupe plus le bras** (relais collé) : une personne tient le bras et le S, l’autre tire le fusible F1. Il n’y a plus de frein, tout tombe d’un coup.
- **Une fois par mois** : `nano-calibrer --verifier`. Le plastique plie lentement.
