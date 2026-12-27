# Dossier d'atelier

Deux lots, deux ateliers, et une question à un vendeur de couronnes. Tout prix d'atelier est **estimé** : aucun devis n'a été demandé.

1. **Aujourd'hui** : lire le prix du lot A en ligne chez LaserBoost, avec le tableau plus bas. Envoyer le message du lot B, avec son archive, et celui d'Ameco. Le message du lot A sert à avoir un second prix, chez John Steel. Un devis ne coûte rien et fait gagner une semaine.
2. **Vague 1** : quand le ST-3200 a réussi l'essai E3 de `../6-essais/PLAN.md`, commander le même jour **le lot A entier** et **le lot B pour un seul bloc**, avec les berceaux et les tubes. Le premier bloc prend une bague du lot A. Tout le reste, platine comprise, vient du lot B.
3. **Vague 3, blocs 2 et 3** : quand le premier a réussi E5 et E6.

Un « bloc » est le réducteur d'une grosse articulation : il multiplie la force du moteur par 4,57. Nano en a trois, à J1, J2 et J3. Dedans : un pignon central, le **soleil** ; quatre pignons autour, les **satellites** ; un anneau denté, la **couronne**. 

**Les deux archives à joindre sont prêtes, dans ce dossier.** Rien à compresser. Elles passent par courriel.

| Archive | Ce qu'elle contient |
|---|---|
| `lot-a-toles.zip` | les tôles : tout le dossier `atelier/toles/` |
| `lot-b-usinage.zip`, 5,5 Mo | les blocs et les berceaux : tout le dossier `atelier/bloc/`, platines comprises |

## Lot A · Tôles au laser (≈ 308 €, estimé)

| Pièce | Fichier | Qté | Matière | Ép. | Opérations | Cote qui compte |
|---|---|---|---|---|---|---|
| Châssis | `atelier/toles/chassis.dxf` | 1 | alu 5754 | 4 mm | 8 taraudages M4 (trous Ø 3,3) ; **4 taraudages M3 (trous Ø 2,5)** ; fenêtre de 134 × 134 et sa fente, **chute à joindre** ; fraisures 90° Ø 12,6 **dessous** aux Ø 6,6. **Le dessin est vu de dessus : les fraisures sont sur la face cachée** | entraxes ± 0,3 ; 592 × 260 |
| Équerre du pied | `atelier/toles/equerre_pied_gauche.step`, `equerre_pied_droite.step` ; à plat : `equerre_pied.dxf` | 1 + 1 | alu 5754 | 4 mm | 1 pli à 90°, rayon intérieur 4. **Une gauche, une droite** | hauteur du trou d'axe ± 0,5 |
| Lest | `atelier/toles/lest_6mm.dxf`, `lest_5mm.dxf` | 2 + 1 | acier DD11 | 6 et 5 mm | aucune | trou Ø 16 au même endroit dans les trois |
| Barre de lest | rectangle 150 × 60, à saisir en ligne | 6 | acier DD11 | 5 mm | aucune | 2,12 kg les six |
| Plaquette de roue (4), bride de frein (1) | `atelier/toles/plaquette_roue.dxf` | 5 | inox 304 | 1,5 mm | aucune | entraxe 32 ± 0,2 |
| Tôle de moyeu, J1 et J2 | `atelier/toles/tole_moyeu.dxf` | 3 : deux servent, une de rechange | inox 304 | 2 mm | aucune | – |
| Bague de roulement, une par bloc | `atelier/toles/bague_3809.dxf` | 3 | inox 304 | 1 mm | aucune | Ø 45,4 / Ø 48,4 : anneau de 1,5 mm, demander s'il passe |
| Embase de J3 | `atelier/toles/embase_j3.dxf` | 1 | inox 304 | 2 mm | 3 taraudages M3 ; 4 fraisures 90° Ø 6,4, toutes du même côté, n'importe lequel : la pièce est symétrique | Ø 44 ± 0,2 |

Dans les DXF, seule la couche DECOUPE se découpe. Les couches `TEXTE`, `PERCAGE` et `PLI` sont des notes. La barre de lest n'a pas de fichier : c'est un rectangle.

**± 0,3 suffit au châssis.** Au-delà de 315 mm, LaserBoost n'annonce pas mieux en 4 mm. Les trous de passage ont le jeu qu'il faut.

### À recopier chez LaserBoost, une ligne par fichier

Le prix se lit en ligne, sans message. Aucun achat à cette étape : noter le total, le port et le délai.

| Fichier à déposer | Matière | Ép. | Qté | Taraudages | Fraisures | Plis |
|---|---|---|---|---|---|---|
| `chassis.dxf` | alu 5754 | 4 mm | 1 | 8 × M4, dans les trous Ø 3,3, **et 4 × M3, dans les trous Ø 2,5** | 8 × 90°, Ø 12,6, sur les trous Ø 6,6, **face de dessous** : le dessin est vu de dessus | aucun |
| `equerre_pied_gauche.step` | alu 5754 | 4 mm | 1 | aucun | aucune | un, 90°, rayon intérieur 4 |
| `equerre_pied_droite.step` | alu 5754 | 4 mm | 1 | aucun | aucune | un, 90°, rayon intérieur 4 |
| `embase_j3.dxf` | inox 304 | 2 mm | 1 | 3 × M3, dans les trous Ø 2,5 | 4 × 90°, Ø 6,4, sur les trous Ø 3,3, une seule face, au choix | aucun |
| `tole_moyeu.dxf` | inox 304 | 2 mm | 3 | aucun | aucune | aucun |
| `plaquette_roue.dxf` | inox 304 | 1,5 mm | 5 | aucun | aucune | aucun |
| `bague_3809.dxf` | inox 304 | 1 mm | 3 | aucun | aucune | aucun |
| `lest_6mm.dxf` | acier DD11 | 6 mm | 2 | aucun | aucune | aucun |
| `lest_5mm.dxf` | acier DD11 | 5 mm | 1 | aucun | aucune | aucun |
| rectangle 150 × 60, sans fichier | acier DD11 | 5 mm | 6 | aucun | aucune | aucun |

- Ne garder que la couche DECOUPE, sinon le laser grave les notes.
- **La fenêtre du châssis et le trou de 16 mm du lest servent à la recharge sans fil.** Les découper maintenant ne coûte presque rien ; plus tard, il faudrait vider le socle et percer 17 mm d’acier. Écrire en commentaire : « joindre la chute de la fenêtre 134 × 134 ». Si le site ne le fait pas, commander un carré de 133,5 × 133,5 en alu 5754 de 4 mm : il rebouche la fenêtre si la bobine n’y va pas.
- Si le site refuse les STEP des équerres : déposer `equerre_pied.dxf` deux fois, avec un pli vers le haut et l'autre vers le bas.
- Si le site ne demande pas la face des fraisures, l'écrire en commentaire. À l'envers, le châssis est perdu : ses trous ne sont pas symétriques.

## Lot B · Usinage (estimé : 530 € pour le premier bloc, 300 € pour les deux berceaux, 20 € pour les deux tubes)

Dans `atelier/bloc/` : plans cotés dans `plans/`, solides dans `step/`, contours dans `dxf/`.

| Pièce | Fichiers | Par bloc | Matière | Ce qui compte | Prix estimé |
|---|---|---|---|---|---|
| **Satellite 18 dents** | `plans/satellite.pdf`, `dxf/satellite18_secours_fil.dxf` | 4 | **42CrMo4 prétraité (+QT), 300 HV au moins** | **au fil, une ébauche et deux finitions ; alésage Ø 6 H7 et dents dans le même serrage** ; largeur 8,0 (0/−0,1), dans une tôle rectifiée | 160 € (30 à 60 pièce) |
| Soleil 14 dents | `plans/soleil.pdf`, `dxf/soleil14_cannelures_a_relever.dxf` | 1 | même acier, rond Ø 20 | au fil, dents et cannelures dans le même serrage ; longueur 9,05 (0/−0,05) ; **cannelures relevées sur le servo envoyé**, jeu 0,02 à 0,03 | 100 € (80 à 150) |
| Couronne 50 dents, reprise | `plans/couronne.pdf`, `step/couronne.step` | 1 | Mädler 224 450 00, fournie | centrer **sur la denture**, faux-rond 0,03 au plus ; Ø 58 g6 ; 8,5 ± 0,02 ; Ø 67 | 80 € (60 à 100) |
| Porte-satellites | `plans/porte_satellites.pdf`, `step/…` | 1 | alu 7075-T6 | 4 trous Ø 6 N7 à r 16, position ± 0,02 ; Ø 45 k6 ; 11,0 ± 0,02 | 160 € les deux (120 à 200) |
| Logement | `plans/logement.pdf`, `step/logement_doigt.step` (J1, J2), **`step/logement_j3.step` (J3)** | 1 | **alu 7075-T6, rien d'autre** | Ø 58 H7, fond perpendiculaire à 0,02 | – |
| **Platine**, livrée finie | `plans/platine.pdf`, `dxf/platine.dxf`, `step/platine_j1_j2.step` ; **J3 : `step/platine_j3_fraisee.step`** | 1 | alu 5754, 2 mm | centres des trous à **± 0,05** : quatre Ø 3,2 et deux Ø 3,0, percés **avant** de finir le contour ; fraise Ø 5 au plus. **À J3 seulement, quatre fraisures 90° Ø 6,1 côté servo** : elles débordent un peu du lobe, c'est voulu | 30 €, 35 à J3 |
| Entretoise | M3 × 3, Ø 5,5 | 1 | acier | bouts parallèles | comprise |
| Berceaux J1 et J2 | `plans/berceau.pdf`, `step/berceau_j1.step`, `berceau_j2.step` | un de chaque pour le robot | alu 6082-T6 | face avant plane à 0,05 ; oreilles de 6,0 (0/−0,1) ; quatre Ø 3,2 à ± 0,1, percés **avant** le contour ; deux prises et une petite, 154 g | 150 € pièce |
| Tube d'axe du pied | aucun fichier, deux coupes d'équerre | 2 pour le robot | acier E235 Ø 12 × 3 | 114,4 ± 0,1, bouts d'équerre. Fourni par l'usineur | 10 € pièce |

Tout le reste : ISO 2768-mK.

- **Les douze satellites sont la même pièce** pour les trois blocs. En acier ordinaire C45, les dents se marqueraient (calculé) : ne pas accepter d'échange.
- **Repli : si le devis dépasse 60 € par satellite, KHK SSG1-18 chez zahnrad24 à 47,17 € TTC, 12 jours ouvrés, moyeu à couper.** [Page lue le 26/12](https://zahnrad24.com/produkt/stahl-stirnzahnrad-modul-modul-1-597/) : 44,81 € pièce par douze, port 14,90 € vers la France. Compter la coupe du moyeu en plus.
- Le KHK de repli a les mêmes cotes : rien à redessiner.
- `couronne50_secours_fil.dxf` ne sert que si la couronne Mädler manque : elle se taille alors au fil, environ 150 € (estimé).
- **Le ST-3200 déjà essayé voyage avec le lot** : l'atelier relève ses 15 cannelures dessus. Il ne part pas avant d'avoir réussi E3.
- Fournir aussi le roulement 3809 et une aiguille : l'atelier ajuste sur la pièce réelle.
- **Le disque de J4, seulement si aifitlab répond que le ST-3200 arrive sans le sien.** L'ajouter alors au lot B, taillé au fil avec les soleils : les mêmes 15 cannelures que le soleil, Ø 29,9, huit trous taraudés M3 sur Ø 24. D'après la fiche du fabricant, il fait 9 mm de haut en tout, avec un moyeu Ø 14 et un trou central Ø 3,1, en alu 6061-T6. Prix pas demandé.

## À qui l'envoyer

| Atelier | Lot | Ce que sa page dit accepter (lue le 26/12/2026) |
|---|---|---|
| **[LaserBoost](https://www.laserboost.com/fr/)**, Espagne, prix immédiat en ligne | A entier | Dès 1 pièce, sans minimum. Alu [5754, inox 304, acier DC01/DD11](https://www.laserboost.com/fr/materiaux/), de 0,5 à 15 mm. Pliage : rayon intérieur égal à l'épaisseur, comme nos équerres. [Taraudage](https://www.laserboost.com/fr/guide-de-conception-pour-les-composants-filetes-et-lames/) M4 dans 4 mm et M3 dans 2 mm. Devis valable un mois. Délai et port vers la France : **pas trouvés** |
| **[John Steel](https://www.john-steel.com/)**, France | A, sans les taraudages | Particuliers, DXF. [8 jours ouvrés, 15 avec pli](https://www.john-steel.com/fr/content/44-livraison), port 5 à 7 €. Taraudage et fraisure : pas trouvés. Les 8 M4 et les 4 M3 se font alors à la main |
| **[lusinage.fr](https://lusinage.fr/devis)**, Le Havre | B entier | [STEP et PDF](https://lusinage.fr/devis), particuliers, fraisage, tournage **et électroérosion**. [6082 et 7075](https://lusinage.fr/services/usinage/aluminium), dès une pièce. Prix et délai sur devis. Tolérances du fil et 42CrMo4 : non dits, à demander |
| [Protolabs Network](https://www.hubs.com/fr/usinage-cnc/france/) (ancien Hubs) | B sans les pièces au fil | Prix immédiat, port compris, « à partir de 5 jours ouvrables ». Ajustements H7 avec un plan coté |

À écarter : **JLCCNC pour les dents** (son fil laisse une peau trop rugueuse d'après sa page). Xometry : page bloquée, non lue.

## Message prêt à copier · lot A, pour John Steel

LaserBoost donne son prix en ligne : il n'a pas besoin de ce message, le tableau plus haut suffit.

> Bonjour,
>
> Je souhaite un devis pour un lot de tôles découpées au laser, livraison en France, à un particulier. Tous les fichiers sont dans lot-a-toles.zip.
>
> - Alu 5754, 4 mm : 1 châssis (8 taraudages M4 dans les trous Ø 3,3, 4 taraudages M3 dans les trous Ø 2,5, 8 fraisures 90° Ø 12,6). **Merci de joindre la chute de sa fenêtre de 134 × 134 mm.** **Son DXF est vu de dessus, les fraisures sont sur la face cachée**, voir le STEP du châssis dans l'archive ; 2 équerres avec un pli à 90°, rayon intérieur 4 mm, **une gauche et une droite**, voir les STEP. Après pliage, hauteur des deux trous Ø 6,4 : ± 0,5 mm par rapport au STEP.
> - Inox 304 : 5 plaquettes en 1,5 mm ; 3 tôles en 2 mm ; 1 disque en 2 mm avec 3 taraudages M3 et 4 fraisures Ø 6,4 ; 3 anneaux en 1 mm, Ø 45,4 / Ø 48,4.
> - Acier doux DD11 ou S235 : 2 plaques en 6 mm ; 1 en 5 mm ; 6 rectangles 150 × 60 en 5 mm.
>
> Dans les DXF, seule la couche DECOUPE est à découper. Tolérance ± 0,3 mm sur les entraxes du châssis, ± 0,2 mm sur les autres pièces. Bords ébavurés.
> Pouvez-vous me dire si l'anneau de 1,5 mm de large est faisable, le prix livré et le délai ?
>
> Merci.

## Message prêt à copier · lot B

> Bonjour,
>
> Je cherche un atelier pour les pièces d'un petit réducteur planétaire (module 1, 14/18/50 dents, angle de pression 20°). Je commande **un seul réducteur d'abord**, puis deux autres si l'essai est bon. Plans, STEP et DXF sont dans lot-b-usinage.zip. **Les quantités à suivre sont celles de ce message, pas celles écrites sur les plans.** Merci de chiffrer chaque ligne **pour 1, 2 et 3 réducteurs**.
>
> Pour un réducteur :
> 1. **Quatre pignons de 18 dents, taillés au fil dans du 42CrMo4 prétraité, 300 HV au moins.** Une ébauche et deux finitions. Alésage Ø 6 H7 et dents dans le même serrage. Largeur 8,0 (0/−0,1), par exemple dans une tôle rectifiée. Contour exact dans le DXF.
> 2. **Un pignon de 14 dents, au fil, dans le même acier**, longueur 9,05 (0/−0,05). Son alésage porte 15 cannelures, à relever sur un arbre que je vous envoie, jeu 0,02 à 0,03.
> 3. Une couronne de 50 dents du commerce (Ø 75 × 10, C45), que je fournis, à reprendre au tour, **centrée sur sa denture** : faux-rond 0,03 au plus, Ø 58 g6, 8,5 ± 0,02, Ø 67, quatre trous.
> 4. Un porte-satellites, alu 7075-T6 : 4 trous Ø 6 N7 sur un rayon de 16, position ± 0,02 ; Ø 45 k6.
> 5. Un logement de roulement, **alu 7075-T6** : Ø 58 H7. Je fournis le roulement (45 × 58 × 10) et une aiguille Ø 6, pour ajuster sur les pièces réelles. Le troisième réducteur prend une variante sans doigt, plan joint.
> 6. Une entretoise en acier Ø 5,5, longueur 3, trou de 3,2.
> 7. **Une platine finie, alu 5754 de 2 mm** : centres des trous à ± 0,05, à percer avant de finir le contour. Sur celle du troisième réducteur, quatre fraisures 90° Ø 6,1, voir le STEP « j3 ». Elles débordent un peu du bord, c'est voulu.
>
> Une seule fois :
> 8. Deux berceaux de moteur en miroir, alu 6082-T6, brut 104 × 72 × 85 : face avant plane à 0,05, oreilles de 6,0 (0/−0,1). Deux prises et une petite.
> 9. Deux tubes d'acier E235 Ø 12 × 3, longueur 114,4 ± 0,1, bouts d'équerre. **Matière fournie par vous.**
>
> `couronne50_secours_fil.dxf`, dans l'archive, n'est pas à chiffrer.
>
> Tolérance générale ISO 2768-mK. Pouvez-vous me donner le délai, la dureté et le certificat de l'acier, le prix d'un quatrième pignon de 14 dents fait dans la même barre, et me dire quelles lignes vous ne faites pas ?
>
> Merci.

## Message prêt à copier · Ameco, pour la couronne

> Bonjour,
>
> Je suis un particulier en France. Livrez-vous chez moi la couronne à denture intérieure Mädler **224 450 00** (module 1, 50 dents, Ø 75 × 10), vue sur votre site à 34,94 € hors taxes ?
> Il m'en faut **une** maintenant, puis deux dans quelques semaines. Pouvez-vous me donner le prix livré, taxes comprises, et le délai ?
>
> Merci.

En anglais, si besoin :

> Hello,
>
> I am a private customer in France. Can you ship to me the internal ring gear Mädler **224 450 00** (module 1, 50 teeth, Ø 75 × 10), listed on your site at €34.94 excluding VAT? I need **one** now and two more in a few weeks. Please tell me the total price with shipping and VAT, and the delivery time.
>
> Thank you.

**S'ils refusent, ou ne répondent pas en une semaine** : demander à l'usineur du lot B de tailler la couronne au fil, dans le même acier que les pignons, avec `couronne50_secours_fil.dxf`. Environ 150 € pièce au lieu de 42 (estimé). Dans son message, la ligne 3 devient : « Une couronne de 50 dents, au fil, contour dans le DXF, puis reprise au tour ».

## À la réception

- **Peser** le lest : 12,7 kg avec les six plaques de la barre. Il empêche Nano de basculer : chaque kilo manquant compte.
- Une vis M4 entre à la main dans les 8 taraudages du châssis. Diagonales égales à 0,3 mm près. Les deux équerres sont en miroir, pas identiques.
- **Satellites** : 7,9 à 8,0 mm d'épaisseur au pied à coulisse. L'aiguille Ø 6 tourne librement, sans jeu sensible. La dureté se lit sur le certificat, 300 HV au moins : on ne la voit pas à l'œil.
- **Soleil** : il entre à la main sur l'arbre du ST-3200 et ne tourne pas dessus. C'est la dent qui s'usera la première.
- **Platine** : posée sur la couronne, les quatre M3 passent sans forcer. Rien à percer chez toi.
- Roulement 3809 : il entre au maillet doux dans le logement. S'il tombe tout seul, refuser.
- Bloc monté à sec : un tour complet à la main, sans point dur, **avant** de graisser. Mesurer le jeu, puis encore après 1 000 gestes.
