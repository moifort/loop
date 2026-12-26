# Essais de Nano : dans quel ordre, avec quel seuil

Rien n'est mesuré à ce jour : les valeurs « attendues » sont calculées ou lues dans une fiche. Entre crochets : les lignes de `REGISTRE.csv`.

**La règle : une vague ne part que si ses essais ont dit oui.** Quatorze essais avant que le robot soit entier, trois pendant la mise en route, un essai final.

| Vague | Ce qu'on achète | Part quand |
|---|---|---|
| **0** | un ST-3200, un STS3215, une carte, une alimentation réglable, l'axe et le moyeu d'une roue, le relais, une bobine, la colle, des bornes, toute la visserie | tout de suite |
| **1** | les trois autres ST-3200, **un** bloc réducteur, les berceaux, toutes les tôles | **E3 dit oui, avant le 21 janvier** : après, les trois ST-3200 partent deux à trois semaines plus tard (Nouvel An chinois) |
| **2** | la base et l'électricité : batterie, ordinateur, caméras, roues, petits moteurs, manette, fils | E1, E2 et E4 disent oui |
| **3** | les blocs 2 et 3 | E5 et E6 disent oui |

Les montants sont dans `../1-achats/ACHATS.md`. **Si E3 dit non, seule la vague 0 est dépensée.** Les ST-3200 n'attendent pas le bloc : le plan B de J1 les garde aussi. Calendrier calculé : base montée entre le 28 janvier et le 22 février, robot complet entre le 26 février et le 19 avril.

**En parallèle, sans risque** : les devis d'atelier, celui du Neugart (le plan B de E3) et `nano-s --virtuel` ; la main, l'avant-bras, puis le S dès que E1 et sa colle ont dit oui. **À ne pas lancer trop tôt** : les moyeux et `s3_2`, qui suivent le bloc ; S1-1, S2-2, le support du haut et la platine, qui attendent leur petit essai (E1 bis).

La notice de montage, `../4-montage/NOTICE.md`, place chaque essai au bon sachet. **E12 se fait à la fin du sachet 4, avant E10 et E11** : une fois l'électronique posée, il n'y a plus de place pour la planche.

## Les gabarits : un plateau, 3 h 55, 163 g de PETG **Basic**

- `gabarits/levier.stl` : un bras de 286,5 mm. **5 mm au crochet = 1°. 10 kg = 28 N·m.** Il se visse sur le disque du ST-3200 comme sur le bloc.
- `gabarits/chaise.stl` : elle tient le servo nu, ou le bloc par ses quatre M3 × 25. Deux serre-joints la plaquent **au bord de la table**, le levier tourne devant, dans le vide.

Tout est sur le plateau `00b-gabarits`, avec un vrai bloc de roue pour E4 : **à imprimer après la clé témoin, dans le dossier qu'elle donne** : sans cette correction, les roulements n'entrent pas. Les `.stl` de `gabarits/` ne la portent pas : ne pas les imprimer. Pour faire tourner les roues sur la table, **deux tasseaux de 45 mm** sous le lest suffisent : elles restent à 13 mm du sol (lu dans la 3D).

![Le levier au bord de la table](img/banc.png)

**Solidité (calculée)** : levier à 28 N·m, facteur 3,8 ; chaise, 4 au moins. En PETG HF le levier tomberait à 2,6 : exiger le Basic. **S'il casse** : le seau tombe de 10 cm sur la mousse. **Où se tenir** : derrière la chaise, côté servo. Lunettes. Rien sous le seau, personne dans le plan où le levier tourne.

**Trois commandes** (le logiciel s'installe avec la partie 1 de `../5-logiciel/GUIDE.md`). Essayées sur de faux moteurs, jamais sur un vrai.
- `nano-essai-levier tenir`, `va` ou `arrets` : un servo et le levier. Elle affiche ✓ ou ✗, termine par **OUI** ou **NON**, abandonne à 65 °C et écrit un journal.
- `nano-check --banc` : qui répond sur la carte. Ni bouton d'arrêt, ni Raspberry Pi, le Mac suffit.
- `nano-bouge j4` ou `nano-bouge roues` : fait tourner un axe ou les roues, avec des arrêts nets.

---
## Vague 0 · sur un coin de table

### E1 · La bobine et l'imprimante tiennent-elles leurs promesses ? [IM1 IM2 IM4 ST1]
**Matériel** : bobine séchée 8 h à 65 °C, plateau `../2-impression/3mf/00-temoin.3mf`, peson de 30 kg au moins, lunettes, époxy. **Durée** : 6 h d'impression, 1 h de mains, 24 h de colle.
1. Suivre `../2-impression/TEMOIN.md`, points 1 à 8. **La clé donne le dossier**, un seul pour tout le robot (`../2-impression/PLATEAUX.md`).
2. Imprimer `00b-gabarits` de ce dossier. Glisser le ST-3200 dans la chaise dès qu'il arrive.
3. Serrer une M4 à 0,4 N·m sur une rondelle Ø 12, **sans frein-filet**. Trait de feutre de la tête à la pièce. Regarder et resserrer après une heure, puis le lendemain.

**Oui** : la clé s'arrête à 0,10 au plus ; éprouvette cassée à **28 kg** (20 au minimum) ; recollée, elle tient **26 kg** (13 au minimum) ; la vis tourne moins le lendemain que la veille.
**Non** : clé à 0,15 ou 0,20, imprimer le témoin de ce dossier avant la suite. Sous 20 kg, sécher et recommencer, puis PETG-CF pour S1 et S2. Sous 13 kg collé, changer de colle, pas de forme.

### E1 bis · Quatre petits essais avant les grandes pièces [EL6 EL11 ST1]
**Quand** : chacun juste avant le plateau qu'il protège. **Durée** : 1 h 50 d'impression pour la chute, une heure de mains en tout.
1. **La poche des trois bornes**, avant `12-s1-1` et `13-s2-2`. Imprimer `00c-chute.3mf`, du dossier que donne la clé : c'est le vrai coin de S1-1. Ôter à la pince les deux petits supports sous les doigts.
   - Pousser trois WAGO 221-413 serrées sur chant, avec leurs neuf fils. **Les deux doigts claquent devant les bornes.**
   - Les ressortir : lame plate à plat sur les bornes, pousser les becs vers les fils, tirer. Dix fois.
   - Poche ouverte vers le bas, pendre aux fils une bouteille d'eau de 1 litre, dix secondes. Puis de 1,5 litre : **15 N, la limite estimée des doigts.** Noter celle où ça sort.
2. **La queue du hub, la vraie**, avant `03-petites-pieces`, le support du haut. La plier autour d'un rond de Ø 16, un gros feutre. Une caméra au bout, dix minutes d'images.
3. **Un rail de fusible**, avant `03d-platine`, une fois le relais et les porte-fusibles reçus et mesurés. Le rail est sur `00c-chute.3mf`, à côté du coin de S1-1. Y glisser un porte-fusible, le tirer au peson dans le sens du rail : **6 kg (60 N)**.
4. **La tranche des tenons**, sur la première section de S1 imprimée, **avant toute colle**. À la lampe, pied à coulisse en main : plein sur **4,1 à 4,3 mm**. Une ancienne version sortait en lamelles, sans que le trancheur le dise.

**Oui** : 1 litre tenu, doigts intacts après dix sorties au tournevis, aucune ligne blanche ; hub : aucune image perdue, gaine lisse ; rail ni cassé ni blanchi ; tenon plein.
**Non** : un collier autour des trois bornes, et la forme des doigts à revoir avant S1-1. Hub : support à redessiner, pour un coude plus large. Rail : platine à renforcer. **Des lamelles séparées dans le tenon : ne pas coller**, arrêter les autres sections : le fichier n'est pas le bon.

### E2 · Le moteur reçu est-il celui des calculs ? [MO2 MO4 MO5 MO6 MO7 EL9 LO1 LO2]
**Matériel** : ST-3200, STS3215, carte (cavalier sur B), alimentation réglée à **12,0 V au multimètre, limite 4 A**, avant de brancher ; pour le point 5, le levier, une cale de bois et un troisième serre-joint. **Durée** : 1 h 20.
1. Lire l'étiquette : `ST-3200-C001`, 12 V. Photographier l'arbre de face avec le pied à coulisse ouvert à côté. Mesurer diamètre et longueur de la cannelure, compter les dents : 15.
2. Servo seul dans la chaise, rien sur l'arbre : `nano-essai-servo st3200`, puis `nano-essai-servo sts3215`.
3. Brancher, couper, rebrancher cinq fois à des angles différents. Il ne bouge jamais au réveil.
4. **Ouvrir la boîte : le disque d'alu y est-il ?** La fiche du fabricant le montre, le vendeur n'en parle pas. Au pied à coulisse : **Ø 29,9, 15 dents, huit trous M3 à 12 mm du centre**. L'enfoncer : à fond, sans jeu. Il sert au levier ici, puis un autre pour de bon à J4, tenu par quatre M3 × 6 fraisées : même mesure sur les trois moteurs suivants. **S'il est différent, ne pas imprimer `capot_j4`** (plateau `03c-petites-pieces`, plein, deux coins carrés), le redessiner sur le vrai disque. Absent : le bras de servo GPM de la liste. Il est donné pour un axe de 8 mm, celui-ci en fait 7,6 : le pincer, et refuser tout jeu.
5. **À combien d'ampères il se coupe, arbre bloqué.** Feetech ne le publie pas, et les fils fins (AWG 22) de J2 à J4 en dépendent.
   - Levier monté comme au point 0 de E3, **rien au crochet**, posé sur la cale, serrée au bord de la table. Lunettes, mains loin : il pousse 54 N au bout (calculé).
   - Alimentation à 12,0 V, **limite à 10 A pour ce point seulement**. Un téléphone filme son afficheur.
   - `nano-essai-levier va --kg 3.4 --fois 1 --degres 20 --allure 0.1`. Les 3,4 kg n'existent pas : ils lui font donner 79 % de sa force. Il appuie quatre secondes, et l'écran finit par NON, c'est normal. **Entrée aussitôt** : jusque-là, il force encore.
   - Noter sur la boîte le plus fort courant **de l'alimentation**, et ce que dit l'écran : « surintensité », ou « le levier s'arrête ». Une seconde fois après cinq minutes. **Remettre 4 A.**

**Oui** : aucune ligne ✗, disque aux bonnes cotes, numéro de modèle noté sur la boîte ; arbre bloqué, il se coupe, ou reste à **7,5 A au plus** (7 attendus sans coupure ; à 7,5, le fil fin monterait à 70 °C, calculé). Aucune table publiée ne nomme le ST-3200 : ce que le logiciel suppose de lui, seul cet essai le vérifie.
**Non** : ne pas commander les autres moteurs, garder ce servo, envoyer le fichier dont l'écran donne le nom. Plus de 7,5 A sans se couper : ne pas brancher J2 à J4 avant d'avoir baissé leur limite de courant. Ni le disque ni le bras n'entrent : bride taillée avec le soleil, à l'atelier. Mauvais modèle : renvoi.

### E3 · Le ST-3200 tient-il le poids de Nano sans cuire ? [MO1 MO3 MO7 EL9 IM5 LO7 ST2]
**C'est l'essai le plus important du projet. À finir avant le 21 janvier.** **Matériel** : chaise, levier, seau d'eau pesé, tapis. **Durée** : 2 h 30.
0. **Le levier sur le disque livré avec le moteur** : six M3 × 20 dans les trous du levier à 12 mm du centre, une rondelle Ø 9 sous chaque tête, 0,4 N·m. Elles prennent 4 mm d'alu. Pas de disque : le bras GPM, deux M4 × 30 par la longue rainure.
1. Chaise serrée, levier à l'horizontale, seau à **10 cm** du sol.
2. `nano-essai-levier va --kg 1.57 --fois 10 --degres 20 --allure 0.1`. Noter le courant le plus fort : il sert à E5.
3. `nano-essai-levier tenir --kg 1.75 --minutes 30` : 5,0 N·m, ce que J1 demande au servo à travers le bloc (76 % de son nominal). **Noter aussi le courant affiché par l'alimentation : environ 1 A attendu quand le servo en lit 3** (calculé). S'il est près de 3, le fusible de 10 A du bras sera trop juste : le savoir ici évite de le voir sauter bras levé [EL14]. Si la commande demande d'écrire un nombre dans `COURANT_LU`, le faire : personne ne publie l'échelle de ce registre.
4. Laisser refroidir. Régler 12,6 V. Recommencer le point 3.
5. **L'échelle de couple.** À la fin de chaque `tenir`, la commande baisse la force jusqu'à ce que le levier cède de 2 cm, puis le remonte. Elle affiche le vrai couple de blocage, 19,6 N·m sur la fiche. **À plus de 15 % d'écart, écrire le nombre demandé dans `config.py`.** Sans lui, les plafonds qui empêchent le S de casser (24 N·m à J1, 20 à J2 et J3) ne valent qu'une fiche.
6. Contre-essai : `nano-essai-levier tenir --kg 2.79 --minutes 10`, 1,2 fois le nominal. Il doit chauffer bien plus vite. Sinon, repeser.

**Attendu** : 2,9 A au plus (fiche : 17,7 kg·cm par ampère). Personne ne publie la température : c'est ce qu'on cherche.
**Oui** : moins de 60 °C, moins de 0,15 °C par minute à la fin, levier immobile à 0,5° près, 3 A au plus, prise tiède au doigt, aucune alarme à 12,6 V, couple de blocage lu.
**Non, trop chaud** : J1 prend le Neugart PFHE064, J2 et J3 gardent le bloc. **Non à 12,6 V seulement** : charge arrêtée à 12,0 V. **On n'achète aucun autre ST-3200 avant ce oui.**

Après E3, **le servo part à l'atelier, sans son disque** : il sert de gabarit pour tailler les 15 cannelures du soleil, et la bride de J4 si le disque a refusé [MO5 MO6].

### E4 · La roue tient-elle sans charger le servo ? [BA1 BA2 IM1]
**Vers le 14 janvier** (calculé) : c'est le STS3215 qu'on attend, plus les roulements. **Matériel** : STS3215, arbre 1911, deux roulements 608, palier imprimé, moyeu 1310. **Durée** : 1 h 30.
1. Enfoncer les deux 608 dans le palier, à l'étau entre deux planches. Emboîter l'arbre, monter l'ensemble, pincer le palier au bord de la table. Trait de feutre sur chaque vis.
2. Pendre 10 kg au moyeu : le servo garde 0,3 mm de jeu, une feuille de papier passe.
3. Sans poids, 45 min d'allers-retours : `nano-essai-levier va --servo sts3215 --kg 0 --degres 360 --fois 600`.

**Oui** : emboîté à fond, moins de 1 mm de jeu au bord, traits intacts, servo libre.
**Non** : frein-filet sur le métal seulement ; poche agrandie de 0,3 mm. Arbre qui n'entre pas : palonnier d'origine et moyeu imprimé.

### E7, première moitié · Le bon relais, dans le bon sens [EL2]
Le Durakool DG85C-7011-76-1012-**DR** coupe 80 A pour 34 demandés (fiche ; besoin calculé). Sa fiche de juin 2026 ne dit plus ce qu'il supporte à la fermeture, 135 A chez Nano : la preuve est l'essai aux ampoules, à la vague 2. **Durée** : 5 min par relais. Gestes : `../3-cablage/MISE-EN-ROUTE.md`, étape 3.
1. Lire la référence. « DR » ou « DR/2 » à la fin : bon. Sans DR, la diode manque : renvoyer.
2. Ohmmètre : 30 touche 87a, pas 87 ; **81 à 99 Ω** entre 85 et 86.
3. 12 V limités à 0,3 A, plus sur 86 : clac, 30 touche 87.

**Oui** : point vert sur le relais. **RS ne le vend pas** : `../3-cablage/RELAIS-DE-SECOURS.md`, et son essai aux condensateurs, 2 h 30.

---
## Vague 1 · un bloc réducteur, un seul

### E5 · Le bloc tourne, tient et n'a pas de jeu [BL1 BL3 BL4 BL5 MO5]
**Matériel** : le bloc (4,57 tours de moteur pour un), le ST-3200 revenu de l'atelier, chaise, levier, règle collée au mur devant le crochet. **Durée** : 3 h. **Ni berceau ni frein-filet avant le oui de E5 et de E6** : la chaise prend les quatre M3 × 25 du berceau, et E6 rouvre le bloc. Levier : quatre M4 × 25 dans les mêmes trous, rondelle, 0,4 N·m, et les deux goupilles Ø 4 × 16 du bloc : ce sont elles qui passent l'effort.
1. Contrôler les cotes de l'atelier sur les plans, `../1-achats/atelier/bloc/plans/`. Soleil enfoncé à la main, sans jeu. Graisser. Monter le bloc **sans serrer le servo** : deux tours lents, puis serrer, puis encore un tour, sans point dur.
2. `nano-essai-levier va --bloc --kg 0 --fois 10 --allure 0.1` : il tourne rond dans les deux sens.
3. `nano-essai-levier va --bloc --kg 7.25 --fois 10 --degres 20 --allure 0.1`. **Rendement = courant noté à E3 ÷ courant lu ici.**
4. `nano-essai-levier tenir --bloc --kg 7.25 --minutes 30` : 20,4 N·m, J1 bras tendu avec 500 g.
5. `nano-essai-levier tenir --bloc --kg 9.94 --minutes 5` : 28 N·m, un tiers de plus que l'usage.
6. Jeu : servo tenu, pousser le crochet vers le haut puis vers le bas avec 1 kg au peson. Lire la règle.

**Oui** : rendement de **0,80 au moins** (0,90 estimé) ; **4 mm au plus** à la règle, soit 0,8° (0,4 calculé pour les dents seules) ; mêmes seuils qu'à E3.
**Non** : point dur, desserrer, deux tours lents, resserrer ; sinon la couronne retourne à l'atelier. Jeu : soleil retaillé plus épais. Rendement sous 0,80 après une heure de rodage : Neugart à J1.

### E6 · Vingt arrêts brusques [BL2 ST2]
**Matériel** : le même, plus un bloc de bois serré au bord de la table, 20° sous le levier. Seau retiré. **Durée** : 45 min.
1. `nano-essai-levier arrets --bloc --kg 0 --fois 20 --degres 20` : plus vite que J1, J2 et J3 dans le robot.
2. Ouvrir le bloc, essuyer, regarder les dents du soleil **et des satellites** à la loupe. Refaire la mesure de jeu de E5.

**Oui** : même angle à 0,3° près, dents lisses, jeu inchangé.
**Non** : satellites KHK trempés, mêmes cotes, J1 et J3 à mi-vitesse, et on recommence avant d'acheter les deux autres blocs.
*Le choc peut atteindre 45 N·m un instant (calculé). Le levier n'a plus qu'un facteur 2,4. Lunettes.*

---
## Vague 2 · la batterie, l'arrêt et les images

**Avant l'achat** : rapports IEC 62133 et UN38.3 du fabricant. Pas de rapport, pas de batterie. **Batterie posée sur du carrelage, détecteur de fumée, quelqu'un à la maison.** Chaude, gonflée ou odorante : dehors. Fumée : sortir, fermer la porte, le 18.

### E7, seconde moitié · Dix-huit ampères pendant vingt minutes [EL1 EL2]
**Matériel** : batterie pleine, fusible de 25 A, le relais au point vert, le bouton d'arrêt, quatre ampoules H7 sur du carrelage (elles brûlent), multimètre. **Durée** : 1 h, dont 10 min pour le relais.
1. Relever le bouton, l'enfoncer : **les quatre ampoules s'éteignent**. Dix fois, cinq secondes entre deux. Froides, elles tirent environ 110 A un instant (calculé), presque autant que les moteurs.
2. Débrancher les ampoules, fermer le relais, les rebrancher **une par une**. Vingt minutes. Pendant ce temps, lire la tension entre les lames 30 et 87.
3. Lire la tension de la batterie aux languettes, tout débrancher, relire 10 s après.

**Oui** : aucune coupure, moins de 45 °C, **0,7 V d'écart au plus** ; relais : **90 mV au plus**, pointes sur les lames, et assez froid pour le tenir en main. Entre 70 et 90, refaire la cosse et relire.
**Non** : une ampoule reste allumée une seule fois, second relais. Plus de 90 mV : second relais. Batterie : second pack identique en parallèle, sa place est gardée, avec un fusible de 15 A sur chacun. La barre porte alors onze cosses, pas dix.

### E8 · L'arrêt d'urgence coupe, et le bras descend sans danger [EL3 EL4]
**Matériel** : bouton, relais, résistance de 1 Ω, ST-3200 au levier, téléphone en vidéo ralentie. **Durée** : 1 h.
1. Batterie pleine, bouteille de 500 g **sanglée** au bout du levier : `nano-essai-levier va --kg 0.5 --degres 60 --fois 5 --allure 0.6`. La commande juge la tension.
2. Seau de 1,49 kg à 30 cm du sol, levier tenu à l'horizontale. Filmer. Enfoncer le bouton.

**Oui** : **13,8 V au plus** ; le levier met **1 s au moins** à descendre d'un quart de tour.
**Non** : vitesse à 50 % ; résistance de 0,5 Ω, puis repli obligatoire avant de couper. Ne pas compter sur la diode de protection : elle agit à 14,3 V, les petits moteurs lâchent à 14.

### E9 · L'ordinateur, les deux caméras ensemble et la manette [EL10 EL11 EL13 LO6 LO9]
**Matériel** : Raspberry Pi, ses deux convertisseurs, la rallonge USB 2 de 2 m, le hub, **les deux caméras**, la carte, la manette, le STS3215 et son moyeu (E4). **Durée** : 4 h, dont 2 h seul.
0. **La caméra de main avec son vrai câble** : la LINDY 36734 (Ø 3,5) coupée à 2,21 m, ses quatre épissures en manchons à souder. Avant de brancher la caméra, au multimètre : le +5 V sur la broche V, le 0 V sur la première broche G. À l'envers, elle meurt. **Lui donner ses vrais plis** : un quart de tour serré sur un rond de Ø 14, fixé au ruban (8,9 mm de rayon dans le poignet), et une boucle sur un rond de Ø 24 (14 mm dans les articulations). Sa fiche demande 16 : seul l'essai dira si l'image passe. **Il n'entre dans le bras qu'après deux heures ici.**
1. Mesurer **avant de brancher** : 5,05 à 5,25 V pour l'ordinateur, 4,9 à 5,25 V pour le hub, cavalier sur 5 V.
2. Partie 3 de `../5-logiciel/GUIDE.md`, jusqu'à `./installe.sh`. Puis, sur le Pi, `nano-s --virtuel --reseau` : de vraies caméras, un faux robot.
3. **Enregistrer à la manette**, depuis le Mac : partie 7 du guide, un épisode de 30 s, puis « Le revoir ». Essayer d'abord la manette seule : `nano-s --virtuel --commande manette`. Le bras maître est une option.
4. Laisser tourner **deux heures**. Pendant ce temps, faire bouger les deux câbles, scotchés au moyeu du STS3215 : la rallonge de 2 m en boucle de 22 mm de rayon, comme dans le S, celui de la caméra de main avec sa boucle de 14. `nano-essai-levier va --servo sts3215 --kg 0 --degres 180 --fois 2000`.
5. Quitter avec `x`, puis Entrée. **Lire à l'écran du Pi, pour chaque caméra : les coupures et les images par seconde.** Puis `vcgencmd get_throttled`.

**Oui** : **zéro coupure et 28 images par seconde au moins, sur chaque caméra** ; `throttled=0x0` ; épisode relu.
**Non** : la caméra de main seule coupe : refaire les épissures, fils blanc et vert torsadés jusqu'au bout, puis une LINDY neuve, puis son câble d'origine. Les deux coupent : caméra de main à 15 images par seconde, puis câble actif. Manette qui décroche sur le Mac : une DualSense passe par son câble, une Xbox Series n'y marche **qu'en Bluetooth**.

### E10 · Tout le câblage sur la table [EL5 EL6 EL7 EL8 EL14 LO1 LO2 LO4 LO5 LO7 LO8]
**Matériel** : le socle du sachet 4 sur ses tasseaux, les sept moteurs du bras, les deux cartes, le LiDAR, le hub, les caméras, tout le faisceau. **Durée** : une journée. **Suivre les points 12 à 25 de `../3-cablage/MISE-EN-ROUTE.md`, sans 25 bis.**
1. `nano-ids`, un moteur à la fois, étiquette collée aussitôt. Puis `nano-check --banc` : 4 sur la carte des roues, 7 sur celle du bras.
2. Page **« Avant de mettre le courant »**, toutes les lignes sauf la 15 b des roues, faite au sachet 3 ; en 16, toucher le bornier – de leur carte. Elle voit les fils échangés qui mettraient 12 V dans l'ordinateur. Tirer chaque fil à 2 kg.
3. **Fusibles** : F1 25 A, F2 et F3 5 A, **voies 1, 2 et 4 en 10 A, voie 3 en 5 A**, F4 7,5 A. **Bouton enfoncé, poser le fusible, relâcher**, dans cet ordre : voies 3, 4, 1, 2. Voie 1 : J1 seul, puis J2. Voie 2 : moteur après moteur, `nano-bouge j3`, puis `j4`…, tenu à la main, à 30 % de vitesse.
4. `nano-check --table` : les moteurs, libres, tournent pendant 10 000 lectures. Puis `nano-check` : 11 moteurs, 2 caméras, LiDAR.
5. **Vider la batterie jusqu'à 11 V au repos.** Une heure et demie au plus, **sans quitter la pièce**. Ordinateur éteint, interrupteur sur O, bouton enfoncé, F1 tiré.
   - Un fil rouge de **2,5 mm²** du trou libre de W1 aux quatre ampoules, un noir de 2,5 mm² jusqu'à la barre. Plus fin, il chaufferait à 70 °C au moins (calculé).
   - Remettre F1, ajouter les ampoules une par une. **Le bouton d'arrêt ne les coupe pas : pour arrêter, tirer F1.** Après 15 min, la main sur F1, W1 et les bornes : tièdes au plus.
   - Vers 10,3 V ampoules allumées (calculé), tirer F1, attendre dix secondes, relire. À la fin : F1 tiré, ôter les deux fils, recompter dix cosses, remettre F1. **Puis remettre l'interrupteur sur I, bouton enfoncé** : sur O, le gros relais ne se ferme pas.
6. **Une ampoule à la place de chaque moteur, de J1 à J4**, moteurs débranchés, avec les câbles d'essai du point 24. **Bouton enfoncé : poser les quatre câbles, sans ampoule au bout. Relâcher.** Enfiler les cosses sur une ampoule, deux secondes, puis sur la suivante. Les quatre ensemble : dix secondes, pas plus, 18 A, 9 par voie de 10. Lire la tension **entre les bornes PH et MH**, puis à la prise de J4. **Bouton enfoncé avant de tout ôter** : du 12 V sur le contact blanc tue tous les servos du bus.
7. **Première charge, ici, avant de faire tourner les roues**, point 24 bis : ampoules ôtées, interrupteur sur O, bouton enfoncé, 5 A dans F3. Détecteur dans la pièce, minuterie à 3 h, rester là. 12,6 V au plus, bornes tièdes au plus après 15 min. Charge finie, interrupteur sur I, bouton encore enfoncé.
8. **Quatre pannes**, une à une, roues en l'air et en marche (`nano-bouge roues --fois 10`) : USB de la carte des roues arraché ; ordinateur débranché ; programme tué (`pkill -9 -f nano-bouge`) ; ordinateur figé (`sudo sh -c 'echo c > /proc/sysrq-trigger'`). **Avant chaque relance : arrêt enfoncé**, sinon le petit relais des roues peut coller.
9. Dix coupures, dix rallumages. Une heure de mouvement, puis l'ohmmètre encore une fois.
10. **Relire à voix haute les huit fusibles**, tableau en main (point 30). Un trop gros marche aussi, et ne protège plus rien.

**Oui** : moins de 0,3 Ω partout ; **PH et MH à 8,0 V au moins (9,0 attendus, calculé), prise de J4 à 7,5 V au moins (8,5 attendus, calculé)** ; roues arrêtées en 3 s ; 10 lectures ratées au plus ; moins de 1° au réveil ; aucun fusible sauté.
**Non** : fil refait (10 min) ; limites de courant baissées ; bus à 500 kbit/s. Un 10 A saute : `nano-check` d'abord, puis 15 A si les limites de couple sont bien posées.
**Ce que E10 ne dit pas** : le 10 A de la voie 2 ne travaille vraiment que bras monté. On le refait au sachet 11, **bras tenu à deux mains** : s'il saute, J3 à J7 tombent sans frein.

### E11 · Le socle roule trente minutes [BA2 BA3 BA4 IM4 EL14]
**Matériel** : socle complet, sans le S, avec **10 kg de sable** sanglés à la place : plus que le haut et l'objet, 7,3 kg (calculé). Une barre de seuil ou une latte de 10 mm. **Durée** : 2 h.
1. Sur deux tasseaux de 45 mm : `nano-bouge roues --allure 0.6 --fois 38`, cinq minutes. Quatre sens justes. Arrêt d'urgence en marche.
2. Au sol : `nano-bouge roues --commande manette`, ou `clavier`. Le courant de chaque roue s'affiche. Une feuille A4 est pincée sous chaque roue. 1 m en avant, 1 m de côté, un tour.
3. **La barre de seuil**, de face puis de biais. Lire le courant des quatre roues ensemble : le logiciel le tient sous **3,8 A**, le fusible de la voie 3 fait 5 A.
4. 30 min en alternant les trois directions. **La commande fait les pauses toute seule** : 90 s de route, puis 3 min 30 d'arrêt, temps restant et température à l'écran. Roues sous tension pendant la pause : pas de doigts. « Elles peuvent repartir » : lâcher tout, puis reprendre. À la fin, `x`, **bouton enfoncé**, regarder les traits de feutre et resserrer.

**Attendu (calculé)** : sans pause, 60 °C en 18 min en avant, **en 2 à 4 min de côté**. **Oui** : 30 min sous 60 °C, pauses comprises ; 3 cm d'écart au plus sur 1 m ; barre passée à 3,8 A au plus, fusible intact.
**Non, la barre** : recommencer avec 7,5 kg. Toujours non : `COURANT_ROUES` à 6 dans `config.py`, fusible de **7,5 A** en voie 3, et l'écrire sur la boîte : la carte des roues n'est plus protégée. **Non, trop chaud** : se tourner puis avancer au lieu de glisser de côté ; puis des STS3250 aux roues.

### E12 · Le S collé tient [ST1]
**Quand** : **fin du sachet 4, socle nu**, donc avant E10. **Matériel** : S1 collé depuis 24 h, ses deux tubes d'acier de 114,4 mm collés dans le pied (sans eux, serrer l'écrase), monté entre ses équerres ; deux tasseaux sous la plaque, roues en l'air ; planche de 23 × 22 cm posée sur deux tasseaux en travers du lest, **une personne debout dessus** ; peson, sangle. **Durée** : 1 h, à deux.
1. Sangle à hauteur de J1. Tirer à l'horizontale jusqu'à **8 kg**, 10 s, dans les quatre directions. C'est 47 N·m au pied (calculé). Se tenir de côté, pas dans l'axe : si ça lâche, on recule d'un pas.

**Oui** : aucun craquement, aucun jour dans un joint de colle, retour à moins de 2 mm.
**Non** : section réimprimée et recollée, en PETG-CF si la casse est entre couches.

**La pesée, avant le sachet 9** [BA5]. Peser au peson S1, S2, S3 et le bras, moteurs compris : 6,8 kg en tout (calculé). La barre de lest a **six plaques**, pas quatre : les vrais fils pèsent plus que dessinés. Équilibre attendu : 24,6 mm au repos, 11,7 au freinage, pour 10 voulus (calculé, à confirmer sur la 3D finale). **Au-dessus de 7,1 kg**, elle passe sous 10 : `ACCEL_BASE` de 0,3 à 0,2 dans `config.py`, puis une plaque de plus.

**Puis on monte**, un sachet à la fois, avec la valeur attendue de la notice avant d'ouvrir le suivant [BL7 HU1].

**Le bras seul, à la fin du sachet 8** [EL5]. Alimentation à 12,0 V, limite 4 A. Trouver son + au multimètre, puis **l'éteindre avant de brancher** : à l'envers, cinq moteurs peuvent griller. Le rouge de C14 sur le +, le noir sur le –, **avec un second fil du – au bornier – de la carte du banc** : sans lui, « 0 moteur ». Le blanc dans la prise a de la carte. Relire le sens, puis allumer. `nano-check --banc j3 j4 j5 j6 j7` : « 5 moteurs vus sur 5 attendus ».

### E13 · Les fils tiennent-ils dix mille gestes ? [EL13]
Les fils du bras tournent serré : 4,8 fois leur diamètre dans les boucles, 4 pour le câble de la caméra (14 mm), pour 6 visés. Personne ne publie l'endurance de ce câble. **Quand** : sachet 8, avant de fermer le capot de J5, la boucle la plus tendue. **Durée** : 30 min de mains, une demi-journée à côté. Ne pas le laisser tourner seul.
1. Avant-bras serré à la table, poignet monté, main absente, dans l'axe. J5 ne va que de −100 à +95° : partir poignet bien droit. En place, dans la boucle de J5 : C15, de J5 à J6, **et C22, le câble de la caméra**, sa bague jaune à l'encoche. Sur l'autre prise de J5, remplacer le temps de l'essai le câble de l'avant-bras par un câble de servo livré, jusqu'à la carte, sous 12,0 V et 4 A au plus. Multimètre en volts au bout libre de C16, branché derrière C15 : 12 V.
2. `nano-essai-levier va --servo sts3250 --kg 0 --degres 180 --fois 10000`. **Dix mille allers-retours : plus d'un an à vingt gestes par jour.**
3. À 100, 1 000, 3 000 et 10 000 gestes, regarder une minute le multimètre **pendant que ça bouge**. Puis, à l'arrêt, sous la lampe : l'intérieur du coude, la sortie des fiches, les deux fils qui doivent glisser l'un sur l'autre. **Même arrêt pour C22 : la caméra branchée au bout, posée à côté, l'autre bout sur le Mac.** Photo Booth ouvert, bouger J5 à la main, courant coupé : l'image ne coupe pas. Ôter la caméra avant de repartir.
4. À la fin, courant coupé : ohmmètre d'un bout à l'autre de chaque fil, le blanc compris.

**Oui** : les 12 V ne sautent jamais ; chaque fil à 0,1 Ω au plus, comme un fil neuf ; image sans coupure ; gaine sans pli blanc, sans méplat, sans trace brillante ; chaque fil tient encore 2 kg.
**Non, C22** : compter les gestes, le remplacer en entier maintenant. Ni le capot de J4 ni S3 ne sont encore collés ; après, il faut casser ce capot et souder le neuf sur l'ancien. C'est une pièce d'usure. **Non, C15** : boucle plus longue de 15 mm, ou fil à brins plus fins. Dans les deux cas, noter le nombre de gestes à la casse : le quart devient la date de remplacement.
*Ce que cela ne dit pas* : J3, J4 et J6. On les regarde à la lampe après la première heure, puis tous les mois, image à l'écran.

### E14 · La colle du capot de J4 tient-elle ? [ST6]
Sans colle, l'anneau de l'avant-bras n'a qu'un facteur 1,5 à une fois et demie 500 g ; collé au capot, 5,7 (calculé). Mais la tenue de l'époxy sur ce plastique est estimée, 3 MPa, et les coins du joint dépassent ce chiffre : c'est ici qu'on la prouve. **Quand** : le capot se colle à la fin du sachet 8, une fois E13 et l'essai du sachet réussis. E14 vient **24 h après, avant de monter le bras sur S3**. D'ici là, aucun objet dans la pince. **Matériel** : sangle, seau pesé, peson, deux serre-joints, mousse, règle, lunettes. **Durée** : 45 min.
1. Trois traits de cutter à cheval sur le joint. Bras serré au bord de la table, avant-bras à l'horizontale dans le vide, mousse dessous. Sangle à **32 cm de l'axe de J4**.
2. À vide, `nano-bouge j4`. Quand l'écran dit « Il va se relâcher », **ne pas appuyer sur Entrée** : J4 tient l'avant-bras.
3. **Vers le bas** : 0,5 kg, et noter la hauteur de la sangle à la règle. Puis 1 kg. Puis **1,4 kg, trois fois une minute**, une minute de repos sans charge entre deux. C'est 6 N·m à J4, une fois et demie l'usage avec 500 g (calculé).
4. **Vers le haut** : tirer au peson à **2,4 kg, trois fois une minute**, même repos.
5. Remettre 0,5 kg, relire la hauteur. Ôter la charge, soutenir l'avant-bras, Entrée.

**Oui** : aucun craquement ; les trois traits restent alignés ; une feuille de papier n'entre nulle part dans le joint ; la sangle revient à **0,5 mm** près. Un joint décollé donne environ 3 mm.
**Non** : ne pas monter le bras. Ôter les quatre M3, casser le capot à la pince sans tirer sur l'anneau, gratter, poncer, dégraisser. Capot neuf (`03c-petites-pieces`, plein) ; anneau fendu ou blanchi : avant-bras neuf (`07-avant-bras`). Recoller à l'acrylique bi-composant, attendre 24 h, refaire E14. **Second échec** : J4 à 4 N·m dans `config.py`, aucun objet dans la pince, et capot à redessiner avec un ergot de plus.
*Ce que cela ne dit pas* : la fatigue et la chaleur. Relire les traits et repasser le papier après une heure d'usage.

---
## Mise en route, le robot monté (deux jours, à deux)
**Nano se porte par le châssis, à deux.** Jamais par le haut du S : il casse (calculé). Tapis de mousse devant lui, une main près de l'arrêt. Chacun tire une fois **F1, « TIRER ICI »**, Nano replié : **ordinateur éteint, interrupteur sur O, bouton enfoncé, puis tirer. Le remettre dans le même état** : bouton relâché, tout repartirait d'un coup. **Relais collé : une personne tient le bras et le S, l'autre tire F1. Il n'y a plus de frein, tout tombe d'un coup.**

**Où ne pas mettre les mains.** L'arrêt d'urgence coupe tout, et **le bras ne reste pas où il est** : il descend, freiné, jusqu'à ce que quelque chose l'arrête. L'avant-bras part le premier. Bras sur le côté, le S tombe avec lui : plus de 120° en 3 s (calculé).
- Jamais dessous : ni sous la main, ni sous l'avant-bras, ni sous le bras. Un fusible de 10 A qui saute les lâche sans frein.
- Jamais dans un pli : le coude J4, entre le bras et le S, entre les deux moitiés du S. Bloqué par quelqu'un, le S pousse 53 N au lever et 68 au pli, à 10 cm de l'axe (calculé) ; à 5 cm, le double.
- Pour le soutenir : debout sur le côté, une paume ouverte sous le milieu de l'avant-bras, l'autre sous le bras près de J3.

| | Gestes | Oui | Non |
|---|---|---|---|
| **M1 · le pli, puis la première charge** [ST4 BL6 EL4 EL14 ST1] | Points 25 bis, 26 et 27 de la mise en route. J1 et J2 à la main jusqu'aux butées, courant coupé. `nano-calibrer`. **Retirer les deux tiges et la clé, les montrer à l'autre** : oubliée, une tige bloque J1. Puis `nano-s` et `x`, cinq fois ; le lever prend 34 à 45 s. **Puis la charge, par paliers** : 100, 250, 500, 750 g sanglés, une minute chacun, bras tendu devant, mousse dessous, **personne à moins de 1,5 m**, commande depuis l'ordinateur. Entre deux paliers, S1-1 à la lampe, au coin arrière du berceau de J1, et le joint du capot de J4. **En dernier**, une coupure, bras sur le côté, S et bras tenus à deux | la butée arrive avant que les câbles tirent ; une cale de 3 mm passe partout ; le S descend dans les mains, sans à-coup ; 750 g tenus sans craquement ni ligne blanche | zéros refaits à la tige, 0,2° au plus ; chanfrein de `s3_2` à la lime. Un craquement : arrêter, réimprimer S1-1. S'il lâche, 6 kg tombent : tout ce qui est au-dessus de S1, charge comprise (calculé). Nano refuse les 750 g : rester à 500, le noter |
| **M2 · la prise** [LO3 PI1] | `nano-calibrer --verifier` ; la main vise trois croix au sol (`nano-s --sol`) ; cinq prises de 500 g ; objet arraché au peson | 5 mm au plus ; 5 sur 5 ; 0,75 kg au moins | calibration refaite ; patin de silicone collé dans la pince |
| **M3 · la charge qui dure** [ST3 MO8 LO7] | bras tendu, 500 g, 10 min, devant puis sur le côté ; mesurer de combien la main baisse | **65 mm devant, 106 sur le côté** (calculé, à 25 % près), calme en 3 s, J5 sous 55 °C, aucun arrêt pour rien | le nombre `FLECHE` que dit `nano-calibrer --verifier` ; arrêts étalés sur 1 s (`RAMPE`) ; pause après 5 min |

**Les vis, au début** : courant coupé, regarder les traits de feutre et resserrer **après chaque heure d'essai**, puis le lendemain. 0,4 N·m sur les M4 à écrou. **Jamais de frein-filet sur un écrou dans le plastique : il le fend.** Capot de J4 : quatre M3 × 6 fraisées à **0,4 N·m**, frein-filet dans l'alu du disque, têtes à ras ; elles portent tout l'effort de l'avant-bras. Une vis qui tourne autant le lendemain que la veille : la sortir, regarder si le logement est fendu [IM4].

## L'essai final : les sept points, le même jour, sans rien régler entre deux

| ☐ | Point | Gestes | Seuil |
|---|---|---|---|
| ☐ 1 | Tout s'allume | trois allumages à froid, `nano-check` | 11 moteurs, 2 caméras, LiDAR ; aucun fusible |
| ☐ 2 | L'arrêt coupe | trois arrêts : replié ; bras devant, soutenu par le côté ; roues en marche | plus aucun moteur ne répond ; roues arrêtées en 3 s ; rien de cassé |
| ☐ 3 | Il se déplie et se replie | cinq cycles, puis courant coupé replié, une heure | aucun contact ; il ne bouge pas |
| ☐ 4 | Il roule | 30 min sur parquet, dans les trois directions | moins de 60 °C ; aucune trace |
| ☐ 5 | Il prend et repose 500 g | 20 fois : 7 au sol (`nano-s --sol`), 7 sur table, 6 à 1 m. Ø 30, 50 et **65** mm au sol, **75 seulement à la table** | **20 sur 20**, moteurs sous 60 °C |
| ☐ 6 | Il apprend | conduit à la **manette**, puis 5 épisodes LeRobot relus sur l'ordinateur | 5 sur 5, images des deux caméras et angles présents ; zéro coupure affichée |
| ☐ 7 | Il dure | une heure d'usage, puis tour complet : vis, colle, fils, jeu au crochet de la pince | traits de feutre intacts, rien de fendu, chaque fil tiré à 2 kg, jeu inchangé |

**À trancher avant l'essai**, sinon il est perdu d'avance :
- point 5 : rien de plus de **65 mm** au sol par le dessus (calculé), 75 sur table seulement ;
- point 4 : une séance de 30 min **avec des pauses**, pas 30 min de côté sans arrêt ;
- point 2 : l’arrêt laisse descendre le bras. Si le gros relais colle un jour, le bouton ne coupe plus que les roues. **Relais collé : une personne tient le bras et le S, l'autre tire F1. Il n'y a plus de frein, tout tombe d'un coup.**

**20 prises sur 20 prouvent 86 % au moins, pas 98** (à 95 % de confiance). Pour 98 %, il en faut 149 de suite.
