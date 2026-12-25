# Socle de Nano, sans ventilateur et câblé en gaines

Conception du 25 décembre 2026, dessinée dans [Nano S](https://claude.ai/artifact/Jtnavd4xnJbp9nkvTAjs7j), version 1798196465-f281.
Tout est calculé ou estimé. Rien n’est acheté, construit ni mesuré.

![Le socle, vu de l’avant droit](socle.jpg)

## Réponse

**Oui, le socle peut se passer de ventilateur.** Trois choix suffisent :

1. Une tôle d’aluminium debout, le **mur froid**, porte la carte et le calculateur et leur sert de radiateur.
2. Une **seule carte** remplace la carte mère, le gros convertisseur et leurs nappes.
3. Un **tampon thermique** sous chaque moteur de roue envoie sa chaleur dans le plancher.

La coque ne sert presque à rien pour refroidir, même en aluminium, avec des ailettes ou des caloducs : la surface du plancher et du lest suffit déjà. Une housse en lin coûte 2 à 4 °C.

## Température

Régime établi, à 30 °C dans la pièce, robot nu. « Effort » : dix minutes de poussée, comptées comme si elles duraient toujours.

| | Puissance | Puce | Moteur de roue | Batterie | Mur |
|---|---|---|---|---|---|
| Ancien socle, ventilateur coupé, ménage | 19,9 W | 82 °C | 50 °C | 35 °C | |
| Ancien socle, ventilateur coupé, effort | 31,6 W | **92 °C** | **79 °C** | 37 °C | |
| Nouveau socle, ménage | 16,0 W | 55 °C | 41 °C | 34 °C | 43 °C |
| Nouveau socle, effort | 28,3 W | 63 °C | 59 °C | 36 °C | 48 °C |
| Nouveau socle, effort, housse en lin | 28,3 W | 67 °C | 61 °C | 40 °C | 52 °C |
| Le même, à 35 °C | 28,3 W | 72 °C | 66 °C | 45 °C | 56 °C |
| La nuit sur sa station | 2,7 W | 32 °C | 31 °C | 31 °C | 32 °C |

La puce ralentit à 80 °C. Le servo se coupe à 70 °C. La batterie vieillit plus vite au-dessus de 40 °C.

- **Le cas limite est la canicule avec la housse** : la batterie passe 40 °C et le servo n’a plus que 4 °C de marge. Nano doit alors ralentir.
  Lire la température des servos et réduire la vitesse à partir de 60 °C.
- **La housse doit laisser passer l’air** : 120 cm² d’ouvertures, en bas et en haut. Sans elles, la batterie monte à 43 °C à 30 °C dans la pièce.
- Sans les tampons, les moteurs de roue restent à 78 °C : ce sont eux, et non le calculateur, le vrai point chaud.

`./run.sh thermique.py` refait le tableau et dix cas de sensibilité en 20 secondes. Résultats dans [`thermique.json`](thermique.json).
Un second calcul, refait sans voir le premier, tombait à 3 °C près avec les mêmes puissances.

## Bruit

Ordres de grandeur, à 1 m, tirés des fiches ou estimés.

| Source | Bruit | Quand |
|---|---|---|
| Quatre moteurs de roue | 66 dB | En roulant |
| Bras | 64 dB | En bougeant |
| LiDAR | 31 dB | Allumé |
| Ventilateur du calculateur | 30 dB | Avant, tout le temps |

Enlever le ventilateur rend Nano silencieux **à l’arrêt et la nuit**, LiDAR coupé. En roulant, on n’entendra pas la différence.
Pour un Nano discret en mouvement, il faut changer les moteurs de roue ou rouler plus lentement.
À essayer d’abord : un ST3215-HS et un ST3215-C018 sur la même roue, sonomètre à 1 m.

## Ce qui est dessiné

| Pièce | Détail |
|---|---|
| Mur froid | Aluminium 1050 de 3 mm, 294 × 77 mm, trois pattes pliées, peint en noir mat, 189 g. Un écrou M6 du socle et une seule M4 × 12 dans le lest, avec sa rondelle |
| Carte mère | 206 × 61 mm. Convertisseur, 5 V, quatre fusibles, deux condensateurs de 330 µF, limiteur de retour des roues, adaptateurs de bus |
| Convertisseur | TDK-Lambda i7A4W033A033V, 18 à 60 V, 33 A, plaqué au mur. **Réglé à 11,5 V** |
| Calculateur | Raspberry Pi 5 enfiché sur la carte, SSD au dos. Un bloc d’aluminium de 30 × 25 mm relie la puce au mur |
| Tampons | Quatre, 31 × 24 × 4,5 mm, serrés à 3,3 mm, à travers le fond des cassettes |

**11,5 V et non 12.** Le ST-3200 accepte 12 V au plus. Le convertisseur est précis à 3,5 %, donc 11,8 V pourrait dépasser.
L’ancien convertisseur, fixé à 12,5 V, dépassait déjà.

Huit vis en plus, trois pièces en plus, 230 g en moins. L’ancienne électronique tenait par des clips, mais un pad thermique demande une pression.
Marge au freinage avec la vraie position des pièces : 14,1 mm, contre 14,8 avant et 10 exigés ([`equilibre.py`](source/equilibre.py)).

## Câblage

![Le socle vu de dessus](dessus.jpg)

Un faisceau par fonction, d’un seul tenant, une prise à chaque bout. Il se prépare sur table et se change sans fer à souder.

| Faisceau | Fils | Gaine et repère | Longueur | Fusible | Chute au pic |
|---|---|---|---|---|---|
| Batterie | 2 AWG 14 | Ø 8,5, rouge | 26 cm | 20 A, au ras de la batterie | 0,2 % |
| S, J1 et J2 | 2 AWG 16, 2 données | Ø 7, rouge | 20 cm | 15 A | 0,5 % |
| S, J3 à J7 | 2 AWG 16, 2 données | Ø 7, rouge | 20 cm | 15 A | 0,4 % |
| Avant, puissance | 2 AWG 20 | Ø 4,6, rouge | 26 cm | 7,5 A | 0,8 % |
| Avant, données | 6 AWG 26 | Ø 5,4, bleu | 26 cm | 1 A sur le 5 V | |
| Arrière, puissance | 2 AWG 20 | Ø 4,6, rouge | 24 cm | 7,5 A | 0,8 % |
| Arrière, données | 8 AWG 26, dont 2 pour le LiDAR | Ø 5,4, bleu | 24 cm | 1 A sur le 5 V | |
| Charge et interrupteur | 2 AWG 18, 2 AWG 26 | Ø 5,5, violet | 42 cm | 7,5 A | 0,3 % |
| Arrêt d’urgence | 4 AWG 26 | Ø 4, **orange, seul dans sa gaine** | 35 cm | | |
| USB du S | câble rond | Ø 4, gris | 5 cm | | |
| Moteurs, sondes, centrale, LiDAR | un câble par appareil | Ø 2,8 à 3,2 | | | |

- **Gaine** : tresse fendue qui se referme seule, de type [Techflex F6](https://www.digikey.co.uk/en/product-highlight/t/techflex/f6-woven-wrap). On ajoute un fil sans rien couper.
  Aux points d’appui, un tour de [ruban feutre](https://tesa.com/en/industry/tesa-51608.html) évite que les câbles claquent.
- **Puissance et données dans deux gaines.** La masse des moteurs et celle des données ne se rejoignent que sur la carte mère.
- **Avant et arrière passent dans le couloir du lest**, tenus par quatre peignes sans vis. Le dessin montre un rang de fils sur deux.
- **La batterie sort seule** : on débranche son câble, on ouvre les sangles, puis on tire le ruban orange vers la gauche. Les autres câbles restent en place.
- Les prises de la carte ont besoin d’une languette de tirage, à coller. Leur modèle reste à choisir.

### Arrêt d’urgence

Deux contacts à ouverture, deux canaux de polarité opposée, relus par la carte avant chaque départ. Un fil coupé ou un court-circuit vers la masse coupe aussi les moteurs.
Il coupe le 11,5 V des moteurs et laisse le calculateur allumé. **Le bras n’a plus de frein : il tombe.** À essayer à vide, puis avec 500 g, avant tout usage.

## Contrôles passés

`controle.py` rejoue, en 5 secondes : 25 positions du S et de ses axes, la dépose de chaque pièce, le tournevis Ø 7 × 90 devant chaque vis,
15 mm pour les doigts autour de chaque prise de la carte, le champ du LiDAR, et la place du récepteur de recharge.
Il a besoin d’une copie du projet Nano S dans `robot/archives`, il n’est donc pas dans le catalogue.

- Aucun contact. Rien de mobile à moins de 6 mm des pièces neuves, 3 mm autour des roues.
- Rayons : 2,8 diamètres ou plus pour les gaines, 2,2 pour les fils plats des moteurs, 2,4 pour les fils nus aux prises.
- Test d’épaule rejoué : facteur 1,3 pour 2 visés. S3 reste trop faible, sans lien avec ce socle.
- La recharge par induction garde sa baie, son encoche et sa prise. **Ses perçages dans le plancher et le lest ne sont pas faits.**

## Ce qui est estimé, et la mesure qui tranche

| Valeur | Prise à | Mesure |
|---|---|---|
| Puissance du calculateur | 6 W, 7,5 W en effort | Wattmètre USB-C sur un Pi 5 qui fait tourner le vrai logiciel |
| Pertes du convertisseur | 2,5 W, 3,3 W en effort | Tension et courant des deux côtés, sur la carte d’essai |
| Chaleur des moteurs de roue | 3,7 W, 13 W en effort | Quatre servos, dix minutes de poussée, température lue sur le bus |
| Passage de la chaleur dans un tampon | 0,12 W/K | Le même essai, avec et sans tampon. À 0,08, le moteur monte à 64 °C |
| Masse de l’électronique | 285 g | Balance |
| Bruit | tableau ci-dessus | Sonomètre à 1 m |

**À faire avant d’acheter** : la carte n’est qu’un volume réservé. Il faut un schéma, avec l’arrêt d’urgence, la limitation du courant d’appel, le limiteur à 13 V et les fusibles.
Commencer par une carte d’essai et une tôle nue de 300 × 80 mm.

## Fichiers

`source/` : `geo.py` (pièces), `routeur.py` et `cables.py` (tracés), `controle.py`, `ecrire.py` (écriture dans une copie de Nano S), `modele.py` et `thermique.py` (chaleur),
`equilibre.py`, `faisceaux.py` (chutes de tension), `voir.py` (images). Lancer avec `./run.sh fichier.py`.

Sources : [Raspberry Pi 5, alimentation](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf) ·
convertisseurs TDK-Lambda i7A, [fiche 1](https://www.farnell.com/datasheets/3209414.pdf), [fiche 2](https://www.farnell.com/datasheets/3327391.pdf), [fiche 3](https://www.farnell.com/datasheets/3979562.pdf) ·
[Micro-Fit 3.0](https://www.molex.com/content/dam/molex/molex-dot-com/en_us/pdf/product-reference-guides/987652-7081.pdf) · [prise des servos, 3 A](https://www.mouser.lt/pdfdocs/987651-8703.pdf).
