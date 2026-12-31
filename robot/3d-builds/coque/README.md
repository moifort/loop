# La coque de One, à clipser

Dessinée le 31 décembre 2026 sur le skin du teaser, sans les lumières. **Aucune vis, aucun aimant, aucune pièce du robot modifiée.**
Rien n'est imprimé ni mesuré : tout vient des volumes du prototype du 25 décembre.

![La coque montée, puis ouverte](robot.jpg)

![Le socle, et le robot replié](socle.jpg)

## Comment ça se monte

1. **Dos du S** · Il s'enfile par l'extérieur de la courbe. Ses deux côtés s'écartent de 1 mm et se referment sur l'ossature.
2. **Bandes** · Elles ferment l'intérieur de la courbe. On engage un bout, on appuie : les pattes passent sous le bord des dos.
3. **Talon et semelle** · Même principe tout en bas du S, où les équerres empêchent de passer par l'extérieur.
4. **Joues, bras, avant-bras** · Deux moitiés à chaque fois.
5. **Socle** · Deux moitiés poussées par les côtés. Chacune glisse sur le bord de la plaque alu, trois rails par côté, et s'accroche à l'autre par six crochets.

Pour ouvrir : le socle d'abord pour atteindre le talon, sinon les bandes, en partant du haut. Ensuite chaque dos s'enlève seul, sans toucher aux autres.

## Les pièces

| Zone | Éléments à clipser | Masse |
|---|---:|---:|
| Socle | 2 | 1 195 g |
| S1 | 7 | 467 g |
| S2 | 4 | 262 g |
| S3 et joues | 6 | 259 g |
| Bras | 2 | 103 g |
| Avant-bras | 2 | 76 g |
| **Total** | **23** | **2 361 g** |

Masse calculée sur le volume plein à 1,27 g/cm³, pas sortie du trancheur.
Il y a 31 impressions pour un plateau de 256 mm : chaque moitié du socle se colle en trois, chaque moitié du bras et de l'avant-bras en deux (fichiers `a` et `b`).

## Ce qui change par rapport au teaser

- **Toit du socle plus haut de 26 mm** · Les fusibles montent à 137 mm.
- **Pied plus large** · Il cache les équerres.
- **Roues en retrait de 14 mm** · La plaque alu dépasse des roues. Le jeu autour de la roue est de 3,5 mm.
- **Épaule plus petite de 3 mm de rayon** · Sinon elle touche le toit une fois repliée.
- **Ouvertures** · LiDAR, arrêt d'urgence, prise de charge, caméra de tête.
- **Poignet et pince nus**, comme dans le teaser.

L'emprise reste de 65 × 27 cm.

## Contrôles

| Contrôle | Résultat |
|---|---|
| Contact à l'arrêt | Aucun avec une pièce rigide. Un câble souple effleuré, 0,25 mm³ |
| J2, J3, J4, J5 | Libres sur toute la course, par pas de 2 à 22° |
| J1 | Libre à ±120° bras déplié. Au-delà, replier le bras d'abord |
| Replié | Passe, avec 2,2 mm au plus serré. **L'objectif est de 3 mm** |
| Retrait de chaque pièce | Possible en ligne droite, côtés écartés de 1 mm. Pour le bras, tourner J3 d'abord |
| Marge à l'arrêt | 23,8 mm pour 20 |
| Marge au freinage | 10,3 mm pour 10, contre 12,3 sans coque |
| **Moteur J1** | **88 % du couple, pour 80 % au plus.** 79 % sans coque |

Avec 15 % de masse en plus : J1 à 89 %, marge au freinage de 10,1 mm.

**Pas fait** : trancheur, force des clips, solidité du socle, choc, chaleur à l'intérieur, champ du LiDAR (le faisceau passerait à 5 mm du toit, hauteur estimée), accès des doigts aux prises.
**À imprimer en premier** : un dos et une bande de S2, pour régler le clip.

## Refaire

Il faut la copie du projet dans `robot/archives/prototype-20261225`, hors git. Depuis `source/` :
`./run.sh fais_s.py` · `./run.sh fais_bras.py` · `./run.sh fais_socle.py`, puis `./run.sh controle.py pose`, `course j3`, `retrait`, `epaisseur`, `./run.sh plie.py fin` et `./run.sh vue.py image.png tout`.
