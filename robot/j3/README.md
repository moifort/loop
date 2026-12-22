# Nano S · Épaule J3 · Étude P1

**Étude abandonnée.** Elle portait sur un moteur WHJ30. L’épaule actuelle utilise un ST-3200 avec un réducteur planétaire 3:1 : voir la [coupe de J3](../nano-j3.html). Ce dossier est gardé comme archive.

[Plans et BOM](../nano-bom.html) · [Assemblages STEP](nano-j3.zip)

## Périmètre

Étude d’encombrement uniquement. Ne pas lancer d’usinage ni commander sur la base de cette révision. La commande manuelle et les animations gardent les maillages de référence. Les vues de la planche J3 proviennent du modèle local de la nouvelle liaison.

Le fichier nano-j3.step représente le montage à J3 = 20°. Le fichier nano-j3-exploded.step sépare les groupes pour inspection. Les deux utilisent une enveloppe moteur de révolution, avec un alésage schématique. La forme du connecteur et la sortie excentrée ne sont pas représentées. Les vis ont des tiges au diamètre de noyau. Aucun filet, rayon d’outil ou ajustement fonctionnel n’est défini.

Les longueurs sont en mm. Origine sur la face de sortie du WHJ30. Pour le corps droit et le bras à zéro, X CAO = Y Nano + 35, Y CAO = −X Nano et Z CAO = Z Nano − 1 245. La rotation de montage autour de X vaut −J3. La barre d’épaule d’origine Ø16 reste un repère du simulateur. Elle est absente du montage. Le perçage Ø9 du moteur est prévu pour les câbles.

## Montages comparés

- Entre les joues intactes, 86,5 mm dépassent de 4,5 mm les 82 mm disponibles avant même la fixation du bras.
- En amincissant les deux joues à 12,75 mm, il ne resterait aucun jeu ni aucune place pour la bride.
- En P1, le moteur entre dans la joue porteuse. Une bride de retour rejoint le bras à 65 mm de l’axe, en conservant la portée utile de 66 mm centrée sur Y = 0. La racine du bras doit être redessinée en gardant 380 mm entre J3 et J4. Les deux joues modélisées ne couvrent que le secteur 65° à 100° de S3. Le pont, les congés latéraux de peau et les carters sont exclus.

## Interfaces à contrôler

- [Fiche RealMan](https://develop.realman-robotics.com/en/joints/parameter/WHJ30/) et [PDF de définition](https://github.com/RealManRobot/rm_joints_model/blob/e71e76280e7501eeafb86d32b16d1a23c2a45c7f/joints/downloads/models/WHJ30/dimension/WHJ30_dimension.pdf). Le schéma de la fiche en ligne indique une phase de 15° et une profondeur de 6 mm depuis la face. Le couple PDF et STEP du dépôt montre une rangée axiale à 0° dans le repère du STEP et une entrée Ø3,3 sur 2 mm suivie de 4 mm filetés. Confirmer la révision, le calage par rapport à la connectique et les profondeurs utiles.
- La première couronne radiale à X = 5,4 appartient à la sortie mobile. Le manchon est réservé à la seconde, à X = 18. Le perçage axial et les deux couronnes ne doivent pas être solidarisés.
- Le palier interne reprend seul les efforts dans P1. Vérifier la capacité radiale, axiale et le moment admissible auprès de RealMan, la flexion sous charge et le besoin d’un palier opposé. Le couple nominal du moteur ne donne aucune de ces valeurs.
- Le manchon laisse 0,25 mm au rayon sur le corps nominal. Prévoir des portées de centrage et une reprise métallique dans la joue porteuse. Le calage, la précharge, la classe des vis, les rondelles éventuelles, les inserts, le serrage et les limites thermiques restent ouverts.
- Étudier la séquence de montage à blanc hors tension. Présenter le manchon sur le carter hors fourche, inspecter l’accès radial, puis présenter la cartouche sur la joue porteuse. Vérifier le branchement, l’accès axial côté sortie, le montage de la bride et enfin la fermeture de la joue démontable.
- La face arrière de l’enveloppe se trouve à Y = +51,5. Les 4,5 mm restants ne constituent pas un dégagement validé pour le câble. Refaire le contrôle avec connecteur, boucle de service, rayons de courbure et bras A01 complet.

## Régénération

Depuis ce dossier, avec uv et Python 3.12, la première commande produit les deux modèles partagés. La seconde permet de vérifier en plus le vrai STEP constructeur et de créer localement nano-j3-realman.step. Le fichier RealMan d’origine reste chez le fabricant.

```sh
uv run shoulder.py
curl -fL 'https://raw.githubusercontent.com/RealManRobot/rm_joints_model/e71e76280e7501eeafb86d32b16d1a23c2a45c7f/joints/downloads/models/WHJ30/model/WHJ30_model.step' -o WHJ30_model.step
uv run shoulder.py --motor WHJ30_model.step
```

Le script vérifie le SHA-256 du STEP d’entrée, la validité des solides, les enveloppes en largeur, les volumes communs et les dégagements de rotation locaux. Les jeux ne comprennent aucune tolérance. Ce test ne couvre ni le câblage, ni le bras complet, ni les contacts avec les meubles.

## Sensibilité des masses

Dans le dépôt, lancer `node check.cjs` avec Chrome et le module Node playwright-core disponibles. Le script charge le simulateur du dossier parent sans le modifier. Il compare le profil PETG de référence au même profil avec 104,7 g de bride mobile et 113,3 g de manchon fixe. Les masses proviennent des volumes CAO multipliés par 2,70 g/cm³. Le calcul conserve les centres de masse initiaux du moteur et du bras et ajoute les deux pièces à leurs centres volumiques. Il exclut les vis, les renforts et les déductions de matière.

Sur 11 227 positions, la marge avec les deux pièces au freinage passe de 11,98 à 7,12 mm. À 8 kg de lest, la limite de masse additionnelle à répartition identique est de 88,35 g. La condition limitante apparaît pendant la bascule à 1,98 s. Un lest additionnel de 0,718 kg au centre à Z 40 satisferait théoriquement les deux seuils mais son intégration physique reste à résoudre. Ces chiffres sont des sensibilités du modèle. La masse nette et les positions des pièces remplacées doivent être mesurées ou recalculées.
