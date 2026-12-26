# Première mise sous tension, charge, transport

Garder le schéma sous les yeux : dix planches, chaque fil y a son nom, sa longueur et sa couleur. Outils : multimètre, **testeur USB-C** (100 W, 5 A), pince à dénuder, pince coupante, **pince à cliquet et ses cosses isolées**, pince pour petits contacts ouverts, tournevis, **pistolet à air chaud** pour la gaine (pas de briquet près de la batterie), alimentation réglable avec limite de courant. Pas de fer à souder.
**À mesurer à la réception, avant de sertir** : la largeur des deux languettes de la batterie (6,3 mm supposés), les deux grosses vis du porte-fusibles (M5 probable, cosses à œil à la bonne taille), le corps du gros relais (28,3 ou 29 mm de côté selon l'année), et le compte des embouts : **dix embouts isolés** pour vis, blancs, 0,75 mm² (quatre au bouton, deux au petit relais, quatre aux cartes). Ils sont dans la boîte de 120 embouts de la liste d'achats, pas dans le coffret de cosses.
Toutes les valeurs attendues sont calculées. Aucune n'a encore été mesurée.
**La règle du câblage : des bornes à leviers (Wago) partout où il y a la place, des manchons à sertir dans le bras.** Deux exceptions dans le socle, étape 8. De J5 à J7, ni l'un ni l'autre : des prises de servo serties, étape 11.

| Ici et sur le schéma | Dans la liste d'achats |
|---|---|
| gros relais, K1 | Relais inverseur 12 V 80 A, diode intégrée |
| cosses bleues de 9,5 mm | Cosses plates femelles de 9,5 mm, pour les lames 30, 87 et 87a du relais |
| petit relais, RM | Petit relais des roues |
| bouton d'arrêt, S2 | Arrêt d'urgence 2 contacts NC, Ø 22 |
| interrupteur, S1 | Interrupteur général à bascule, Marquardt 1801.1146 |
| « en face du noir, du rouge, du blanc » | la place du contact dans la prise, vue sur un câble Waveshare d'usine posé à côté. Aucun numéro de broche |
| F1, F2, F3 | Porte-fusible étanche à fils, 30 A. Dedans : 25 A pour F1, 5 A pour F2 et F3. Les huit fusibles sont dans un tableau, partie C |
| porte-fusibles, voies 1 à 6, et barre 0 V | Boîte à fusibles 6 voies avec barre 0 V |
| F4 | Porte-fusible mini à fils, avant-bras, et son fusible mini 7,5 A |
| diode, D1 | Diode TVS de l'entrée (1.5KE15A) |
| résistance de frein, R1 | Résistance de frein 1 Ω 15 W |
| W1 | Borne à leviers 5 × 6 mm² |
| W2 à W8, WR et les autres Wago | Bornes à leviers 2, 3 ou 5 entrées |
| carte des roues, carte du bras | Carte USB vers bus des servos, une pour chaque |
| fils du Pi | Fils Dupont femelle-femelle 30 cm |
| prises 5264 | Prises de servo à sertir, 3 broches, et contacts à sertir pour ces prises |
| câble qui monte au hub, C18 | Rallonge USB 2 de 2 m, Pi → hub |
| alimentation du hub, C20 | Câble USB-C coudé gauche/droite 0,5 m, à couper |
| S-A, S-B | les deux câbles qui montent dans le S, en fil silicone 1,5 mm² |

| Couleur du fil | Ce qu'il porte |
|---|---|
| rouge / noir | le plus / le moins, jamais un signal |
| **jaune** | le 12 V de l'interrupteur général |
| orange | le 12 V de la bobine du gros relais |
| **bleu** | le contact du bouton d'arrêt, lu par le Pi |
| vert | le 3,3 V du Pi. Jamais avec un orange : le 12 V tuerait le Pi |
| blanc | signal des moteurs, et commande du petit relais |

## A. Sur la table, avant de monter quoi que ce soit
Les trois premiers essais décident du reste.
**L'alimentation est livrée sans cordon de sortie.** Visser 50 cm de fil 2,5 mm² rouge et 50 cm de noir dans les deux fiches bananes. À l'autre bout, une cosse plate isolée de 6,3 mm : elle va sur les lames 85 et 86 du relais. Pour l'essai 2, la couper et dénuder le fil.
1. **La batterie donne-t-elle vraiment 20 A ?** Batterie pleine, derrière un fusible de 25 A. Quatre ampoules H7 55 W en parallèle (18 A environ), posées sur du carrelage : elles brûlent. Les brancher **une par une**, froides elles tirent dix fois plus. **20 minutes**, à travers le gros relais : l'étape 3 donne le montage.
   - Elle ne se coupe pas et reste sous 45 °C.
   - La chute aux languettes est de **0,7 V au plus** : l'écart entre la tension en charge et celle lue 10 secondes après avoir tout débranché. Ne pas comparer avec le début, la batterie s'est vidée entre-temps.
   - Raté ? **Premier recours : une seconde batterie identique en parallèle**, sur le trou libre de W1. **Un fusible de 15 A sur chacune, à la place du 25 A** (+ 319 €, + 1,5 kg, place gardée). Les charger à fond séparément et les relier à moins de 0,1 V d'écart. **Avec deux batteries, onze cosses** sur la barre, et non dix. **Le 24 V ne vient qu'après**, si deux batteries ne suffisent pas.
2. **Le ST-3200 accepte-t-il 12,6 V ?** Un seul servo, une heure à mi-effort à 12,6 V, alimentation réglable ou batterie pleine. La commande `nano-essai-servo st3200` lit le reste. Puis des arrêts nets à 30, 60 et 90 % avec un levier et 500 g. Lire la tension et le registre d'erreur du servo. Attendu : 13,1 V au plus à 60 %. La fiche dit « 9 V à 12 V » : demander aussi l'accord écrit de Feetech.
3. **Le gros relais est-il bon ?** Il coupe 80 A d'après sa fiche, Nano lui en demande 34 au plus (calculé). À la fermeture, Nano lui en demande 135 pendant moins d'une demi-milliseconde (calculé) : **sa fiche de juin 2026 ne dit plus ce qu'il supporte**, celle de 2025 disait 240 A. La preuve est l'essai des ampoules, plus bas. *Si RS ne vend pas ce relais : [RELAIS-DE-SECOURS.md](RELAIS-DE-SECOURS.md) remplace cette étape.*

   **À la réception, 5 minutes, sur les deux relais.**
   - Lire la référence, sur le boîtier ou le sachet : **DG85C-7011-76-1012-DR**. **DR/2** à la fin est bon aussi, c'est une révision. Sans les lettres **DR**, le renvoyer : la diode manque, ou elle est à l'envers.
   - Ohmmètre : 30 et 87a se touchent, 30 et 87 non. Entre 85 et 86, **81 à 99 Ω**.
   - Sens de la bobine : alimentation sur 12 V, **limitée à 0,3 A**. Le plus sur **86**, le moins sur **85**. Allumer : clac, 0,13 A environ. Cette fois 30 et 87 se touchent, 30 et 87a non. Pas de clac et une tension tombée vers 1 V : c'est à l'envers, inverser. L'ohmmètre seul ne montre pas ce sens.

   **Avec la batterie pleine, 10 minutes, juste avant l'essai 1.** Le plus de la batterie passe par le fusible de 25 A, puis entre par la lame 87. Il sort par la lame 30 vers les quatre ampoules, et de là au moins. La bobine passe par le bouton d'arrêt : du fusible à la borne 11, de la borne 12 à la lame 86, de la lame 85 au moins.
   - **Batterie en dernier. Fusible ôté, bouton enfoncé : 12 à 12,6 V aux languettes, sans signe moins. Cosse noire, cosse rouge, puis le fusible de 25 A.** À l'envers, la diode du relais conduirait derrière 25 A. Pour finir : fusible ôté, le rouge d'abord, l'isoler, puis le noir.
   - Relever le bouton : les ampoules s'allument. Appuyer : **elles s'éteignent toutes.** Dix fois, cinq secondes entre deux. Froides, elles tirent environ 110 A un instant (calculé, filaments estimés).
   - **Ce que cela prouve** : ce relais-ci s'ouvre encore après dix fermetures à 110 A environ, tenus bien plus longtemps que l'appel des moteurs. **Ce que cela ne prouve pas** : la pointe de 135 A elle-même, un quart plus haute et plus raide ; la millième fermeture ; le montage à deux batteries, qui pousse plus fort. C'est pourquoi Nano vérifie à chaque démarrage que le relais coupe.
   - La batterie se coupe, ou le fusible saute ? Ce sont les ampoules froides, pas le relais. Débrancher ses cosses quelques minutes, recommencer avec deux ampoules.
   - Laisser ce montage pour les 20 minutes de l'essai 1 : ampoules débranchées, fermer le relais, puis les brancher une par une. **90 mV au plus entre les lames 30 et 87** au bout des 20 minutes, pointes sur les lames et non sur les cosses, et un relais assez froid pour le tenir en main (sa fiche : 50 mV à 10 A, donc 90 à 18 A). Entre 70 et 90 : refaire la cosse et mesurer encore. Plus de 90 : essayer le second relais.

   **Refusé si une ampoule reste allumée une seule fois, bouton enfoncé.** Prendre le second.
4. **Le câble de servo de 90 cm est-il assez gros ?** Une alimentation ou une ampoule qui tire 1 A dans un seul fil, le multimètre en millivolts d'un bout à l'autre. À 90 cm, **48 mV : AWG 22, c'est bon. 120 mV : AWG 26**, trop fin pour les 13 à 23 cm qui vont à J3, J4 et J5 : les refaire en AWG 22, avec des prises à sertir.
   Même mesure sur le **câble de 15 cm livré avec le ST-3200**, à 1 A aussi : **8 mV : AWG 22, il sert à J1. 20 mV : AWG 26, trop fin**, prendre la queue de J1 dans un câble de 90 cm. Entre les deux, vers 13 mV : AWG 24, trop fin aussi. (Calculé.) Noter ce qui est écrit sur sa gaine.
5. **Le petit convertisseur 5 V 3 A, pour le hub, sort-il 5 V ?** **Cavalier sur 5 V**, fiche JR coupée. Mesurer **4,9 à 5,25 V** avant de brancher le hub. Sur 6 V, il le détruit. Coller le cavalier.
6. **Le hub renvoie-t-il du 5 V vers le Pi ?** Hub USB 3 alimenté par son USB-C seul : 0 V entre les deux contacts extérieurs de sa fiche USB-A. S'il y a 5 V, changer de hub.
7. **La rallonge USB 2 de 2 m tient-elle ?** Pi, rallonge, hub, carte du bras et **les deux caméras ensemble**, deux heures, sans décrochage. Couleur en 640 × 480 MJPEG sur les deux, profondeur en 640 × 400, 30 images par seconde. Elles se partagent un seul câble USB 2 : une caméra seule ne prouve rien. Raté ? Passer la caméra de main à 15 images par seconde et recommencer. Pas de rallonge USB 3 à la place : aucune trouvée n'accepte les virages du S.
   **La caméra de main se branche avec son câble définitif, C22**, coupé à 2,21 m et ses quatre épissures faites, chacune à 6 mm de la précédente. Côté caméra, il reste 75 mm de ses quatre fils, hors de leur gaine. Avant de la brancher, au multimètre : le +5 V sur la broche V de la caméra, le 0 V sur la première broche G. Pendant les deux heures, le plier comme dans le bras : un pli de 11 mm de rayon près du hub, trois plis de 9 mm qui ne bougent pas, et une boucle de 14 mm qu'on ouvre et ferme. Sa fiche demande 16 mm : c'est cet essai qui dit s'il tient. Il n'entre dans le bras qu'après.

## B. Câbler : ce qui se trompe facilement
8. **Les pièces qui ont un sens, ou un piège.**
   - *Gros relais* : **orange sur 86, noir sur 85.** À l'envers, sa diode intégrée fait un court-circuit : le fusible de 5 A saute et le relais peut être perdu.
     Ses trois grosses lames prennent les **cosses bleues de 9,5 mm**, serrées dans la mâchoire **bleue** de la pince : fil de **2,5 mm² sur les trois**, 87a comprise : le fil vendu « 1,5 mm² » n'en fait que 1,27, la cosse ne le tiendrait pas. Tirer fort sur chacune. Le bout de ces cosses est nu : **une gaine sur chacune**, jusqu'au ras du relais.
     Enfiler les cinq cosses relais en main, 87a d'abord, puis le clipser. 87a passe à 3 mm environ des lames de la bobine : aucune cosse ne doit en toucher une autre.
   - *Diode, 1.5KE15A* : **l'anneau sur la voie 4 du porte-fusibles**, l'autre bout sur la barre 0 V. Lire « 1.5KE15A » sur le corps : une 5KP12A travaille déjà batterie pleine, une 5KP15A agit trop tard.
   - *Câble USB-C coudé, pour l'alimentation du hub* : le couper à 25 cm de la fiche qui va au hub. **Seuls le plus et le moins se branchent**, ses deux plus gros fils, rouge dans la borne Q5, noir dans Q0. Ne pas croire les couleurs. À l'ohmmètre : le moins sonne avec la coque de la fiche, le plus non. La coque ne sonne avec aucun fil : elle n'est pas reliée sur ce câble, prendre le second. Les autres fils : coupés net, isolés un par un. Puis, la fiche USB-C d'alimentation du hub débranchée, convertisseur allumé : 4,9 à 5,25 V entre Q5 et Q0, plus sur Q5. **Puis le testeur USB-C au bout du câble : la même valeur.** C'est la seule preuve de son fil noir.
   - *Porte-fusibles F1, F2 et F3* : les trois sont **identiques et rouges**. Coller l'étiquette **« F1 · TIRER ICI »** sur le capuchon de F1, **tournée vers l'arrière : il se tire vers l'arrière, à la main**, pas vers le haut. Enrouler du **ruban noir** sur F2 et F3 : en urgence, on ne doit pas tirer le mauvais. Fil de 2,5 mm² ; un modèle noir n'a que du 1,5 mm², à refuser. Chaque porte-fusible a un fil en haut et un en bas. **Celui du haut garde 9 cm de boucle, il est donc plus long.** F1 : haut 18 cm, vers la batterie ; bas 6 cm, vers W1. F2 : haut 16 cm, vers W2 ; bas 12 cm, vers W1. F3 : haut 16 cm, vers W5 ; bas 10 cm, vers W1.
   - *Étiquettes* : une à **chaque bout de fil, au nom de la borne où il va** (P3.1, M4.2), pas au nom du câble : C14 compte dix-neuf fils. La liste à découper est `etiquettes.csv`, livrée avec ce guide.
   - *Carte des roues* : ses deux fils noirs entrent **sous la même vis −**, la carte n'en a qu'une. Torsader les deux brins ensemble, serrer, tirer sur chacun.
   - *Prise de charge* : elle reste au plus de la batterie, derrière F3. Un **bouchon XT60, repère BC**, dessus dès qu'on ne charge pas, et à la réception vérifier que ses contacts sont cachés au fond du plastique.
   - *Interrupteur général* : deux cosses de **4,8 mm**, plus petites que les autres. Une cosse de 6,3 n'y tient pas. Les deux fils jaunes, dans n'importe quel sens. I allumé, O éteint.
   - *Pattes trop courtes* : celles de la diode couvrent 60 mm, ses deux vis sont à 78. Rallonger celle qui va à la barre 0 V avec un manchon et un bout de fil de 1,5 mm². Pareil pour une patte de la résistance de frein.
9. **Les fils du Pi**, avec les **fils Dupont femelle-femelle 30 cm**. Un fil femelle d'un seul côté ne va pas : le petit relais a des broches mâles, comme le Pi.
   - *Petit relais* : trois fils entiers. Rouge, patte 2 vers VDD. Noir, patte 6 vers GND. Blanc, patte 18 vers EN.
   - *Résistance de 330 Ω* : un fil **vert** entier sur la patte 17 (3,3 V). L'autre prise reçoit une patte de la résistance, sous gaine. Sa seconde patte va dans la borne WR. Jamais la patte 2 ou 4 : c'est du 5 V, le Pi en mourrait.
   - *Bouton d'arrêt* : un fil **bleu** de la patte 16 à WR, puis du fil 18 AWG bleu, 30 cm, de WR à la borne 21. Un fil **noir** de la **patte 14** à la borne 22 : elle touche la 16.
   - Un brin de Dupont est très fin : le dénuder sur 2 cm et le replier avant la borne ou la cosse. Pas de bleu ou de vert dans le lot : une bague de gaine de cette couleur aux deux bouts.
10. **Prise de charge** : le cordon XT60 livré avec le chargeur 12,6 V 4 A, ses cosses coupées. Rouge et noir vérifiés au multimètre, chargeur branché, **avant** de fermer les Wago.
11. **Dans le bras** : dix manchons, trois à J3, trois à J4, un à F4, trois à J5. Un manchon se serre deux fois, une par bout, puis on tire dessus. À J3 et J4, deux fils entrent du même côté : les torsader d'abord. Mesurer chaque trajet à la ficelle, puis couper à la longueur de `etiquettes.csv`, **pas plus long** : les bagues jaunes se mesurent depuis les bouts. Plus de 3 cm d'écart avec la ficelle : s'arrêter et chercher pourquoi.
    - *Fils qui vont à chaque moteur, du manchon ou de la borne à la prise* (rouge, noir, blanc) :

      | J1 | J2 | J3 | J4 | J5 |
      |---|---|---|---|---|
      | 11, 10, 9 cm | 14, 14, 15 cm | 22, 19, 17 cm | 23, 20, 17 cm | 13, 16, 19 cm |

      J1 : le câble de 15 cm livré avec le moteur, une prise ôtée. J2, J3, J4, J5 : deux câbles de servo de 90 cm, coupés en deux, un bout chacun ; à J2 le câble livré serait juste, rien à dénuder deux fois. À J1 et à J2, **trois bornes à trois leviers** : un trou reste libre chez les blancs de J1 et chez les rouges de J2.
    - *J5–J6 et J6–J7* : trois fils de 0,33 mm², **une prise 5264 sertie à chaque bout, sans manchon**. J5–J6 : noir 39 cm, rouge 36, blanc 37. J6–J7 : 51 cm les trois. **Pas de numéro de broche** : ils changent d'un fabricant à l'autre. Poser un câble Waveshare d'usine à côté et copier : noir en face du noir, rouge du rouge, blanc du blanc, aux deux bouts. Les deux prises côté carte du bras ne portent **qu'un seul contact, en face du blanc** de ce même câble. S'exercer d'abord sur les contacts en trop : la pince n'est pas donnée pour ce contact précis.
    - *F4* : il vient **après le manchon rouge de J4, dans la poche sous le canal de l'avant-bras**. On y accède par les couvercles de l'avant-bras. Contre J4, le bras le heurterait.
    - *Haut du S, cinq petits fils*, à couper à la longueur donnée puis à essayer en place :

      | De | Vers | Fil | Longueur |
      |---|---|---|---|
      | borne rouge PH, trou 2 | petit convertisseur, entrée + | rouge AWG 18 | 15 cm |
      | borne noire MH, trou 3 | petit convertisseur, entrée − | noir AWG 18 | 12 cm |
      | borne noire MH, trou 4 | carte du bras, bornier − | noir AWG 18 | 12 cm |
      | petit convertisseur, 5 V | borne Q5, trou 1 | rouge AWG 22 | 12 cm |
      | petit convertisseur, 0 V | borne Q0, trou 1 | noir AWG 22 | 12 cm |

      Quatre sont les fils du convertisseur, s'ils sont assez longs. Trop courts : les allonger avec une borne à leviers 2 entrées de rechange. Le reste de PH et MH : PH trou 1 et MH trou 1 au S-B, MH trou 2 au noir qui vient de J2, PH trou 3 et MH trou 5 au bras.
    Gaine sur le fil rouge entre batterie et fusible F1, cosses de la batterie isolées. Batterie à 4 cm au moins de la résistance de frein et des convertisseurs.

## C. Avant de mettre le courant
**Une page, de haut en bas, une ligne après l'autre.** La 18 vient avant la 17 b : elle évite d'envoyer 12 V dans le Pi. Une réponse différente : on s'arrête à cette ligne. Batterie débranchée, ses deux cosses isolées : **le rouge d'abord, l'isoler, puis le noir.** Aucun fusible en place, sauf F4. Interrupteur sur O.
**S'arrêter : bouton enfoncé, interrupteur sur O, F1 tiré, cosse rouge ôtée et isolée.** Valable aussi pour toute la partie D.
« Bip » : le multimètre en continuité sonne. Toucher d'abord les deux pointes entre elles, retenir la valeur et la retrancher des autres. Tout se touche **au bout du fil**, pas à la vis d'où il part. **Un bip bref est normal**, ce sont les condensateurs. Un bip qui dure ne l'est pas.

**Cette page se fait trois fois.**

| Quand | D'abord, ôter | Cosses sur la barre | On saute | On ajoute | Page bonne, la suite |
|---|---|---|---|---|---|
| **Essai E10**, tout sur la table | batterie, tous les fusibles sauf F4 | **dix** | 15 b des roues, faite au sachet 3 | en 16, toucher le bornier − de leur carte | partie D : **20 à 25, sans 25 bis**. Avec cette page, cela fait les points 12 à 25. Après l'heure de mouvement : 29 sans la 26, puis 30. De 25 bis à 28, il faut le bras monté |
| **Sachet 6**, le socle seul. **À deux pour la 18 d** | batterie, tous les fusibles | **huit** : S-A et S-B n'y sont pas | 12, faite à E10. 15 et 15 b : les prises du bras n'y sont pas, celles des roues sont enfermées. En 15 c, la carte du bras et Q0. En 16, S-A et S-B. En 18 d, cinq fusibles au lieu de huit : F1, F2, F3, voies 3 et 4 | en 16, pour les deux noirs des roues, toucher le bornier − de leur carte | partie D : 20 à 24, voies 3 et 4 seulement, puis 24 bis. Avant l'essai du sachet 6 : remettre l'interrupteur sur I, bouton enfoncé |
| **Étape 11.8**, le S relié | **Batterie débranchée. Ôter F1, F2, F3 et les voies 3 et 4** : ils y sont depuis le sachet 6. F4 reste | **dix** | 12, 15 et 15 b : les prises sont enfermées, l'essai E10 les a vues. En 15 c, la carte du bras et Q0, vues à l'étape 11.2 | borne PH ↔ voie 2 : bip. MH ↔ barre : bip. PH ↔ MH : rien. En 16, pour S-A et S-B, toucher la borne MH au lieu de J1, J2, J7 ; pour les roues, le bornier − de leur carte | **refaire l'étape 6.7, de la mesure de la batterie à la voie 4, fil bleu et dix essais du relais compris, puis F3, interrupteur sur O, bouton enfoncé, et le bouchon BC** : éteindre d'abord l'ordinateur, `sudo poweroff`, lampe rouge. **Avant l'essai du sachet 11 : remettre l'interrupteur sur I, bouton enfoncé.** Voies 1 et 2 pendant cet essai |

**À l'étape 11.8, pourquoi tout ôter** : fusible de la voie 4 en place, la ligne 18 c ment, elle lit la résistance de 1 Ω à travers lui. Et le fil bleu, ôté à la ligne 13, ne se remet qu'à la 21 : sans lui, Nano refuse de partir.

Le noir de MH vers la carte du bras se vérifie **avant de fermer le haut du S**, à l'étape 11.2, l'USB de la carte débranché : MH ↔ bornier − de la carte, moins de 0,3 Ω. Plus tard, le câble USB cacherait son oubli.

| | Geste | Attendu | Sinon |
|---|---|---|---|
| **12** | Relire l'étiquette de chaque servo : son numéro a été donné un par un, avec `nano-ids`. | onze numéros différents, 1 à 11 | refaire `nano-ids`, un seul moteur branché |
| **13** | Débrancher **tous** les câbles USB et l'USB-C du Pi. Laisser **le fil bleu de la patte 16 débranché** et isolé jusqu'à l'étape 21. | rien de branché sur le Pi, sauf ses fils Dupont | un USB laissé cache 8 fils noirs oubliés sur 24 |
| **14** | Compter les cosses sur la barre 0 V (onze avec deux batteries) : batterie (grosse vis), S-A, S-B, deux noirs de la carte des roues, convertisseur du Pi, bobine du relais, prise de charge, résistance de frein, diode. Tirer sur chacune. | **dix** | chercher celle qui manque dans `etiquettes.csv` |
| **15** | **Câbles J5–J6 et J6–J7, avant de les poser** : à côté d'un câble Waveshare d'usine, prises tournées pareil. Une pointe à chaque bout, contact après contact. | chaque contact bipe avec les mêmes que sur le câble d'usine, avec aucun autre | rouge et noir échangés : ressortir les deux contacts, ne pas brancher le moteur |
| **15 b** | **Chaque prise de moteur, débranchée du moteur**, dans l'ordre J1 à J7. Celles des roues se font au sachet 3, avant d'être enfermées. Tenir à côté le câble d'usine : c'est **la place** du contact qui compte, pas la couleur de son fil. Contact en face du noir : l'autre pointe sur la grosse vis de la barre. Contact en face du rouge : sur la sortie de sa voie (voie 1 pour J1 et J2, voie 2 pour J3 à J7). Contact en face du blanc : ni l'un ni l'autre. Brancher le moteur, passer au suivant. | noir et rouge : **moins de 0,3 Ω** (0,19 au pire, calculé) ; blanc : rien | rien au noir : un noir oublié. Bip croisé : prise à l'envers, elle détruirait le moteur. Du 12 V sur un blanc tue tous les servos du bus |
| **15 c** | Même pointe sur la barre, l'autre sur les 2 cartes (bornier −), la lame 85, le moins de la prise de charge, la borne Q0 (0 V du convertisseur du hub), la cosse noire du convertisseur du Pi. **Pas la coque des fiches USB-C** : sur certains câbles, elle n'est reliée à rien. | moins de 0,3 Ω partout. Le noir du convertisseur du Pi est prouvé à l'étape 20 : sans lui, le testeur reste éteint | un noir oublié ou une cosse mal serrée |
| **16** | Recommencer quatre fois, **une cosse ôtée de la barre à chaque fois** : S-A (toucher J1, J2, J7) ; S-B (J1, J2, J7) ; premier noir de la carte des roues (une roue) ; second noir (une roue). La remettre avant d'ôter la suivante, puis recompter dix. | toujours moins de 0,3 Ω | l'autre fil du couple manque : ils se cachaient l'un l'autre |
| **17** | Gros relais au repos : grosse vis d'entrée du porte-fusibles ↔ barre 0 V. Puis grosse vis ↔ W1. | **1 Ω** environ (0,8 à 1,3), puis **rien** | rien au lieu de 1 Ω : **ne pas mettre F1**, relire les lames 30, 87 et 87a avant de soupçonner la résistance. Bip vers W1 : 87 et 87a échangées. 0 Ω : court-circuit, chercher |
| **18** | Bouton d'arrêt, quatre fils : les deux **orange** (l'un dans W3, l'autre sur la lame 86), le **bleu** (dans WR), le **noir** (patte 14 du Pi, par la petite fente de sa prise). Les essayer deux à deux, relâché puis enfoncé. | relâché : orange ↔ orange bipe, bleu ↔ noir bipe, **rien d'autre**. Enfoncé : plus rien | orange avec bleu ou noir : deux fils échangés sous le bouton. **12 V iraient dans le Pi**, on ne continue pas |
| **17 b** | Bobine, **seulement si la 18 est bonne** : lever le levier de W3 et sortir le fil **orange**. Alimentation sur 12 V, **limitée à 0,3 A**, plus sur cet orange, moins sur la barre. Bouton relâché, puis enfoncé. | relâché : **clac**, 0,13 A, et la grosse vis bipe avec W1. Enfoncé : clac, plus rien. Remettre l'orange dans W3 | **aucun clac, tension restée à 12 V : débrancher, refaire la 18.** Tension tombée vers 1 V : 85 et 86 échangées, rien n'est cassé, les remettre. Clac sans bip vers W1 : 30 et 87a échangées |
| **18 b** | Fils du Pi, Pi éteint : patte 1 ↔ patte de la résistance de 330 Ω côté fil vert ; patte 4 ↔ la même. Patte 4 ↔ VDD du petit relais. Patte 14 ↔ GND du petit relais. | **bip, rien**, bip, bip | bip avec la patte 4 : le vert est sur du 5 V, le remettre sur la patte 17, la neuvième de la rangée intérieure |
| **18 c** | Grosse diode, multimètre sur « diode » : pointe rouge sur la barre, noire sur la sortie de la voie 4. Puis les pointes échangées. | **0,4 à 0,7 V**, puis rien | l'inverse : diode à l'envers, l'anneau va sur la voie 4 |
| **18 d** | Poser chaque fusible **devant** son logement, tableau ci-dessous en main, et **lire son chiffre à voix haute**. Une deuxième personne lit le tableau. | huit chiffres justes | un trop gros marche aussi, et ne protège plus le fil |
| **19** | Bouton enfoncé, interrupteur sur O, F1 ôté. Batterie, juste avant d'enfiler les cosses. Cosse noire ↔ barre : bip. Cosse rouge ↔ barre : rien. Puis, sur « volts », pointe rouge sur la languette plus. Enfiler le noir, puis le rouge. | **11 à 12,6 V, sans signe moins** | signe moins : c'est à l'envers. **Aucun fusible ne protège le convertisseur du Pi**, et F1 ne sauterait pas |

Dix erreurs d'un câbleur fatigué et treize autres ont été jouées sur ces lignes, dans le schéma : les 23 sont vues. Ce que cette page ne voit pas : un manchon mal serti, une vis qui se desserre, deux erreurs qui s'annulent.

### Les huit fusibles

| Où | Valeur | Couleur | Ce qu'il protège |
|---|---|---|---|
| F1 | **25 A** | blanc, transparent | les fils de 2,5 mm² de la batterie. Il est au-dessus des 20 A que la batterie donne longtemps : entre les deux, c'est elle qui coupe tout, Pi compris |
| F2 | **5 A** | beige | l'interrupteur, le convertisseur du Pi, la bobine |
| F3 | **5 A** | beige | le fil de la prise de charge |
| Voie 1 | **10 A** | rouge | S-A, J1 et J2 |
| Voie 2 | **10 A** | rouge | S-B, J3 à J7, le petit convertisseur du hub |
| Voie 3 | **5 A** | beige | la carte des roues, marquée 6 A au plus, et ses fils fins |
| Voie 4 | **10 A** | rouge | les pattes de la grosse diode |
| F4 | **7,5 A** | brun, petit modèle | les fils fins de l'avant-bras |

Avec **deux batteries** : 15 A (bleu) sur chacune à la place du 25, soit 30 A en tout. Deux fois 25 laisseraient passer 50 A dans du 2,5 mm².
Un 10 A laisse passer 11 A sans fin. Les fils fins de J1 à J4 (0,33 mm²) montent alors à 112 °C (calculé) : bon pour du silicone à 200, **trop pour le plastique autour, et peut-être pour le câble livré avec le moteur, dont la gaine n'est pas connue**. La protection de surcharge des servos reste donc activée.

## D. Mise sous tension, un fusible à la fois
20. **Bouton d'arrêt enfoncé, interrupteur sur O.** F1, puis F2. Interrupteur sur I. **Brancher le testeur USB-C au bout du câble du convertisseur, et rien d'autre : lire 5,05 à 5,25 V.** Jamais de pointe de multimètre au fond d'une fiche USB-C : ses contacts sont tous les demi-millimètre, elle les met en court-circuit. Testeur éteint : le noir ou le rouge du convertisseur manque. Hors de la plage : renvoyer le convertisseur. Ôter le testeur.
21. **Brancher le Pi seul, sans aucun USB, le fil bleu toujours hors de la patte 16.** S'il démarre, le fil noir de son convertisseur est bon. Multimètre en volts, entre le levier du fil bleu dans WR et la patte 14 : **3,3 V bouton enfoncé, 0 V relâché.** Jamais 5, jamais 12. Alors seulement, **éteindre le Pi** : depuis le Mac, `ssh nano@nano.local`, puis `sudo poweroff`. Attendre que sa lampe passe au rouge, puis interrupteur sur O. Brancher le bleu sur la patte 16, interrupteur sur I.
    Multimètre en millivolts entre les deux cosses de l'interrupteur : **moins de 60 mV** (calculé). Plus, il est usé ou mal enfiché, et le Pi peut s'éteindre dans un gros effort. Ensuite les USB.
22. **Régler le Pi**, une fois pour toutes. `./installe.sh`, dans le dossier `nano_s`, pose les deux premiers, `nano-check` les vérifie :
    - `usb_max_current_enable=1` dans `/boot/firmware/config.txt`. Sans lui, les ports USB s'arrêtent à 0,6 A et le LiDAR en demande jusqu'à 0,9 au départ.
    - `RuntimeWatchdogSec=2s` : c'est le chien de garde. **Il faut l'activer**, il ne l'est pas d'origine.
    - Bouton d'arrêt : `pinctrl get 23` passe de bas (relâché) à haut (enfoncé).
23. **Le gros relais coupe-t-il ?** Voies encore vides. Arrêt relâché : la grosse vis d'entrée du porte-fusibles est à la tension de la batterie. Arrêt enfoncé : 0 V, et le Pi reste allumé. Dix fois. **Pas 0 V bouton enfoncé, une seule fois : relais collé, tirer F1, prendre le second relais.** Jamais la tension de la batterie, bouton relâché : F1 tiré, refaire 17 et 17 b. **À refaire après la pose définitive, avant le fusible des roues** : voir les roues s'arrêter ne prouve rien, le Pi et le petit relais les coupent aussi.
24. **Les fusibles des voies. Un seul ordre, partout : voie 3, voie 4, voie 1, voie 2. Un seul geste, une fois par voie : bouton enfoncé, poser le fusible, relâcher.** Bouton enfoncé, le porte-fusibles est à 0 V : pas d'étincelle. Même geste avant de brancher un moteur. Au sachet 6, voies 3 et 4 seulement. À E10, les quatre. À l'étape 11.8, remettre 3 et 4, puis F3 ; 1 et 2 à l'essai du sachet 11.
    - Voie 3 (**5 A**), puis voie 4 (**10 A**) : la grosse diode, elle reste froide. **Les roues ne tournent, en l'air, qu'une fois la voie 4 posée** : c'est elle qui protège des surtensions.
    - Voie 1 (**10 A**) : J1 seul, puis J2. Voie 2 (**10 A**) : moteur après moteur. Bras tenu à la main : `nano-bouge j1`, puis `nano-bouge j2`, et ainsi de suite jusqu'à `j7`. Chacun tourne de 15° de chaque côté, à 30 % de sa vitesse.
    - **Vider d'abord la batterie, à E10 seulement.** Ordinateur éteint (`sudo poweroff`, attendre la lampe rouge), interrupteur sur O, bouton enfoncé, F1 tiré : allumé, le Pi porterait le total à 20 A, trop pour F1 et pour la batterie. **F1 ôté : un fil rouge de 2,5 mm² du trou libre de W1 aux quatre ampoules, un noir de 2,5 mm² jusqu'à la barre, comme à l'essai 1. Ampoules sur du carrelage. Remettre F1, ajouter les ampoules une par une. Le bouton d'arrêt ne les coupe pas : pour arrêter, tirer F1. Ne pas quitter la pièce.**
      Les deux fils font 80 cm chacun. Le rouge finit dans la borne 221-615 de rechange, le noir dans la 221-415 de rechange : quatre trous libres chacune, un par câble d'essai. Côté barre, une cosse à œil M5 sous la grosse vis, avec celle de la batterie. Jamais de fil plus fin : à 18 A, un AWG 18 monterait à 70 °C au moins, le 2,5 mm² reste sous 50 (calculé). Après 15 minutes, la main sur F1, W1 et les deux bornes : tièdes au plus. Une heure et demie au plus.
      Suivre la tension aux languettes, ampoules allumées. Vers 10,3 V (calculé), tirer F1, attendre dix secondes, relire. **11 V : c'est fini.** Plus : débrancher les ampoules, remettre F1, les rebrancher une par une. À la fin, F1 tiré, ôter les deux fils, recompter dix cosses, remettre F1. Interrupteur sur I, bouton toujours enfoncé : sur O, le gros relais ne se ferme pas. **Les ampoules brûlent : attendre dix minutes avant de les prendre.**
    - **Puis les ampoules à la place de J1 à J4, à E10 seulement. Bouton enfoncé : poser les quatre câbles d'essai, sans ampoule au bout. Relâcher. Enfiler les cosses sur une ampoule, deux secondes, puis sur la suivante. Bouton enfoncé avant de tout ôter.** Les cosses qui attendent restent écartées l'une de l'autre. Les quatre allumées : dix secondes ensemble, pas plus. Froide, une ampoule tire dix fois plus : deux à la fois peuvent faire sauter un 10 A. Les laisser sur le carrelage, elles brûlent.
    - **Câble d'essai, un par ampoule** : deux fils AWG 18 de 20 cm, chacun avec une cosse plate isolée de 6,3 mm, sur les deux lames de l'ampoule. À J1 et J2, les deux bouts nus prennent, dans les bornes à leviers rouge et noire, la place des fils du moteur. À J3 et J4, chaque fil finit par une patte coupée à une résistance de 330 Ω de rechange, sertie dans un manchon rouge une fois la batterie vidée : elle entre dans la prise du moteur, moteur débranché, rouge en face du rouge, noir en face du noir, un ruban entre les deux. **Jamais bouton relâché** : le contact blanc est à 2,5 mm, et du 12 V dessus tue tous les servos du bus. Une prise 5264 sertie n'irait pas : elle n'entre que dans un moteur.
    - **Remettre les moteurs. Bouton toujours enfoncé, câbles d'essai ôtés : remettre les fils de J1 et J2 dans leurs bornes, rouge avec rouge, noir avec noir, et les prises de J3 et J4. Les relire avant de relâcher.** Rouge et noir échangés, le moteur grille.
    - *Un 10 A saute en voie 1 ou 2, bras tenu* : le courant dépasse ce qui est calculé (1,6 A et 7,1 A dans le fil au pire, moteurs à leur limite de couple). Vérifier d'abord `nano-check`. Ne passer à 15 A que si la limite de couple est bien posée : le fusible ne protège alors plus les fils fins, seule la protection des servos le fait.
    - *Le 5 A saute en voie 3* : le logiciel doit tenir les quatre roues sous **3,8 A** en tout. À cette limite, passer une barre de seuil. Si Nano n'y arrive pas, remettre 6 A au logiciel et 7,5 A en voie 3, et l'écrire sur la boîte : **la carte des roues n'est plus protégée.**
    **24 bis. Première charge.** À E10, c'est ici : **ampoules ôtées, moteurs remis, `sudo poweroff`, attendre la lampe rouge, puis interrupteur sur O, bouton enfoncé, 5 A dans F3, avant l'heure de mouvement.** **Lire d'abord « Batterie Li-ion : charge et feu ». Détecteur dans la pièce, minuterie à 3 h, rester là toute la première charge.** Ôter le bouchon BC. Robot d'abord, prise murale ensuite. Languettes de la batterie : la tension monte, **12,6 V au plus**. Après 15 minutes, la main sur W5, W7 et W8 : tièdes au plus. Chaud : débrancher la prise murale, refaire la borne. **Pour finir : prise murale, fiche XT60, bouchon BC.** Au bout de 3 h, 40 % environ sont rendus : assez pour la suite. **Avant l'essai qui suit : remettre l'interrupteur sur I, bouton enfoncé.** Sur O, l'ordinateur est éteint et `nano-check` ne peut pas démarrer.
25. **Pi mort** : lancer `nano-bouge roues --fois 10`. Roues en l'air et en marche, débrancher l'USB-C du Pi. Les roues s'arrêtent, le bras tient. Même essai en arrachant l'USB de la carte des roues, puis en tuant le programme, depuis un second terminal : `pkill -9 -f nano-bouge`, puis en figeant le Pi : `sudo sh -c 'echo c > /proc/sysrq-trigger'` : arrêt en 3 s au plus. **Avant chaque relance : bras soutenu, arrêt enfoncé.** Sinon le petit relais, donné pour 10 A, se ferme sur 50 A et peut coller.
    **25 bis. Fil du bouton débranché.** Le bras ne doit pas tomber pour un fil. Roues en l'air et en marche, tiges de 4 mm dans J1 et J2 pour bloquer le S, bras à mi-hauteur, main vide. **Une personne tient le bras à deux mains**, l'autre débranche.
    - Ôter le fil **bleu** de la patte 16 (GPIO 23). Attendu : les roues s'arrêtent en 1 s au plus, **le bras reste dur et ne bouge pas**, Nano demande de renfoncer les deux fils du bouton.
    - Fil toujours ôté, bras toujours tenu, appuyer sur le vrai bouton : **le bras devient mou, sans l'aide du Pi.** C'est K1 qui coupe.
    - **Remettre le fil d'abord**, arrêt enfoncé, puis relancer `nano-s`. Refaire l'essai avec le fil noir de la patte 14.
    - **Raté si le bras mollit quand on débranche, ou s'il reste dur quand on appuie.** Dans les deux cas, on n'utilise pas Nano.
26. **Cosses desserrées** : bras tendu avec 500 g, roues en marche, multimètre en millivolts entre chaque cosse noire et la barre. **Moins de 15 mV** ; une cosse mal serrée en donne de 23 à plus de 1 000 (calculé), sans aucun autre signe.
27. Même pose : entre le bornier noir de la carte du bras et le fil noir de J7, moins de 0,25 V (calculé : 0,15). Tension à J7 : plus de 11 V batterie pleine.
28. **Batterie pleine**, arrêts nets : `nano-bouge j4 --allure 0.3`, puis `0.45`, puis `0.6`. L'écran donne la tension la plus haute. Un multimètre est trop lent. Au-delà de 14 V, on n'augmente plus la vitesse, sans compter sur la diode : elle n'agit qu'entre 14,3 et 15,8 V. Aucune coupure de la batterie. Un arrêt net lui rend 3,5 A à 60 % de vitesse, 9,4 à 90 % (calculé) ; son manuel accepte 10 A en charge : **ne pas dépasser 90 %**.
29. **Après une heure de mouvement : refaire 13 à 16 et 26**, et tirer sur chaque fil. Un manchon ou une vis qui se desserre se voit là.
30. **Relire à voix haute le chiffre des huit fusibles, en place, tableau de la partie C en main.** Un fusible trop gros ne se remarque jamais autrement. À refaire après chaque fusible changé.

### Tu dois lire : première mise sous tension, au sachet 6
« Batterie » veut dire la valeur lue à ses languettes, 11 à 12,6 V. « Grosse vis » : celle de l'entrée du porte-fusibles. Au premier chiffre différent, on s'arrête : la ligne dit quel fil regarder. **S'arrêter : bouton enfoncé, interrupteur sur O, F1 tiré, cosse rouge ôtée et isolée.**

| Moment | Pointes du multimètre, en volts | **Tu dois lire** |
|---|---|---|
| Chargeur branché, sans F3 ni batterie | W7 et W8 | 12,6 V, sans signe moins. Rien du tout : ce chargeur attend peut-être la batterie, relire à la première charge |
| Batterie, avant ses cosses | ses deux languettes | 11 à 12,6 V, sans signe moins |
| Cosses mises, sans F1 | W1 et barre | 0 V |
| F1 posé | W1 et barre | batterie |
| F2 posé, interrupteur sur O, puis sur I | W3 et barre | 0 V, puis batterie |
| Pi débranché | testeur USB-C au bout du câble | 5,05 à 5,25 V |
| Pi branché seul, bouton enfoncé, puis relâché | levier du fil bleu et patte 14 | 3,3 V, puis 0 V |
| Bouton enfoncé, puis relâché | lame 86 et barre. Par l'arrière de la cosse, une seule lame touchée ; ou à la vis 12 du bouton | 0 V, puis batterie |
| Pi allumé, bouton relâché, dix fois | grosse vis et barre | batterie relâché, 0 V enfoncé. Pas 0 V bouton enfoncé, une seule fois : relais collé, tirer F1, prendre le second relais |
| Pi allumé | les deux cosses de l'interrupteur, en millivolts | moins de 60 mV |
| Voie 3 posée, petit relais ouvert | bornier + et − de la carte des roues | 0 V |
| Voie 4 posée, bouton relâché | sortie de la voie 4 et barre | batterie, fusible intact, diode froide |
| Roues en marche, `nano-bouge roues` | bornier + et − de la carte des roues | batterie. À l'écran : moins de 14 V, 3,8 A au plus |
| F3 posé | W7 et W8 | batterie : la prise est sous tension, mettre le bouchon BC |

### Tu dois lire : essai E10, tout sur la table

| Geste | **Tu dois lire** |
|---|---|
| Compter les cosses de la barre | dix |
| Barre et chaque noir | moins de 0,3 Ω, 0,19 au pire |
| S-A ôté, puis S-B, puis chaque noir des roues | toujours moins de 0,3 Ω |
| Prises des moteurs, une par une | en face du noir et du rouge, moins de 0,3 Ω ; en face du blanc, rien |
| Batterie, F1, F2, preuve du gros relais, voies 3 et 4 | comme au tableau du dessus |
| Voie 1 posée : J1 seul, puis J2 | batterie entre les bornes rouge et noire de ce moteur |
| Voie 2 posée, la fiche USB-C d'alimentation du hub débranchée | batterie entre PH et MH ; 4,9 à 5,25 V entre Q5 et Q0, puis au testeur, au bout du câble du hub |
| `nano-check --table` | 11 moteurs, 10 lectures ratées au plus sur 10 000 |
| Vidage : quatre ampoules sur W1, en 2,5 mm² | languettes : 11 V, ampoules éteintes |
| Quatre ampoules H7 à la place de J1 à J4, batterie à 11 V au repos | entre PH et MH : **8,0 V au moins**, 9,0 environ attendus. À la prise de J4 : **7,5 V au moins**, 8,5 environ attendus. Si la batterie lit encore 11 V pendant l'essai : 9,8 et 9,2 (calculé) |
| Première charge, 24 bis, 5 A dans F3 | languettes : la tension monte, 12,6 V au plus |
| Roues en marche, USB-C du Pi débranché | roues arrêtées en 3 s ; grosse vis toujours à la batterie |
| Après une heure, ohmmètre | moins de 0,3 Ω partout |

## À chaque démarrage
La commande est **`nano-s`**. (`nano` tout court ouvre l'éditeur de texte du Pi.)
Nano est replié, ou debout avec ses deux tiges de 4 mm et le bras soutenu. Elle demande d'**enfoncer l'arrêt**, puis cherche les onze moteurs : **aucun ne doit répondre**. Alors seulement, elle ferme le petit relais des roues. Si un seul répond, le gros relais est collé, ou un fil du bouton a sauté : ne pas s'en servir. **Relais collé : une personne tient le bras et le S, l'autre tire F1 vers l'arrière. Il n'y a plus de frein, tout tombe d'un coup.** Ensuite seulement, elle demande de relever le bouton.
Le petit relais se ferme toujours avant le gros. Dans l'autre ordre, il prend l'appel de courant et peut coller.
Un contact oxydé ou un fil coupé se lit « bouton enfoncé ». Au démarrage, Nano refuse de partir. En marche, **il coupe ses roues et tient son bras** : il ne le lâche jamais pour une panne.

## Ce que fait l'arrêt d'urgence
Il coupe tous les moteurs sans passer par l'ordinateur, et prévient le Pi. Aucune panne de capteur, de fil de signal ou de programme ne le fait à sa place. En revanche, le bras descend aussi, freiné, si la bobine du gros relais perd son courant : fil orange débranché, F1 ou F2 sauté, batterie qui se coupe. **Ne jamais couper l'interrupteur bras levé.**
**L'arrêt ne tient pas le bras, il le laisse descendre**, freiné par ses moteurs dans 1 Ω (calculé sur la version précédente : J4 à 44–82 °/s, J1 à 11–21). Personne dessous, rien de fragile. Les caméras et la carte du bras se coupent aussi : leur hub est nourri par la même ligne. Replier à la main avant de repartir : une personne confirme la pose.
Il n'y a qu'un gros relais. **S'il colle pendant l'usage, appuyer ne coupe plus que les roues : le bras reste tenu**, car le Pi ne peut pas distinguer un relais collé d'un fil débranché. **Relais collé : une personne tient le bras et le S, l'autre tire F1 vers l'arrière. Il n'y a plus de frein, tout tombe d'un coup.** Le frein passe par le relais : collé, il n'est plus relié. Avant la première mise en marche, chacun repère F1, à l'arrière droit, et le tire une fois vers l'arrière : la lame doit sortir avec le capuchon. **Ordinateur éteint, interrupteur sur O, bouton enfoncé, puis tirer F1. Le remettre dans le même état.** Remis bouton relâché, il recolle le relais et relance tout d'un coup. **Après chaque tirage, regarder la gaine du fil rouge entre la batterie et F1** : c'est le seul fil sans fusible.

## Batterie Li-ion : charge et feu
- **Avant l'achat** : demander au fabricant le rapport d'essai **IEC 62133**, dont il ne parle nulle part, et une copie du rapport **UN38.3** que son manuel annonce. Pas de rapport, pas d'achat.
- **Uniquement un chargeur Li-ion 12,6 V.** Jamais un chargeur au plomb (14,4 V), ni l'ancien 29,2 V.
- **Charger interrupteur sur O, arrêt d'urgence enfoncé, sur un sol dur, un détecteur de fumée dans la pièce, avec une minuterie de 3 h.** Jamais la nuit, jamais sans personne à la maison, tant que les cinq conditions de la charge de nuit ne sont pas remplies (`../7-preuves/DECISIONS.md`). Coller à côté de la prise : « interrupteur sur O, bouton enfoncé ». 3 h à 4 A rendent 40 % environ : une charge complète se fait en trois fois.
- Ôter le bouchon BC, brancher d'abord le robot, puis la prise murale. Pour finir : prise murale, fiche XT60, bouchon BC.
- Charge entre 0 et 45 °C (manuel, p. 6). Batterie rentrée de voiture en hiver : deux heures à l'intérieur d'abord. Au-dessus de 45 °C, on arrête tout.
- **Choc, bosse, odeur, gonflement : la batterie sort de la maison et ne se recharge plus.**
- **Fumée : sortir, fermer la porte, appeler le 18 ou le 112.** Ne pas essayer d'éteindre. Un pack Li-ion qui s'emballe brûle, l'ancien LiFePO4 presque pas.
- Retour à la charge à **10,8 V au repos**. Vitesse divisée par deux sous 11 V. Vidée jusqu'au bout, la batterie coupe tout d'un coup, Pi compris.
- Si elle s'est coupée seule : débrancher ses cosses quelques minutes, elle se réarme (manuel, p. 6).
- Rangement de plus de deux semaines : interrupteur coupé, la cosse rouge débranchée et isolée, recharge tous les trois mois (elle perd 2 % par mois, manuel p. 5).

## Transport
- Voiture : arrêt enfoncé, la cosse rouge de la batterie débranchée et isolée, bras replié et sanglé.
- Colis : 323 Wh, plus de 100 Wh, donc classe 9 (UN3480 seule, UN3481 dans l'appareil) et un transporteur qui l'accepte. Avion : non, au-dessus de 160 Wh. Le plus simple est d'expédier le robot sans batterie. (Règles citées de mémoire, à confirmer auprès du transporteur.)
