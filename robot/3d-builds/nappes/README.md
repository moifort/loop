# Câblage en nappes et caméras débrochables

Version du 25 décembre 2026, dans l’artifact 3D Builds « Nano S ». Les plans du site restent gelés jusqu’à la validation.
Rien n’a été imprimé ni mesuré. Les cotes des connecteurs sont des volumes à confirmer sur les pièces reçues.

![Socle](socle.jpg)

## Ce qui change

- **J3** · Le verrou, son ressort et ses 24 encoches sont retirés. Reste une goupille de butée en acier Ø 4. J1 et J2 gardent leur verrou : sans lui, le S tombe quand le courant est coupé.
- **Caméra de la tête** · Le tiroir Gemini revient, deux vis.
- **Caméra de la main** · Elle est sur un tiroir à prise USB-C. On tire, elle se débranche. Aucun fil à toucher.
- **Corps** · S2 et S3 reprennent les renforts. Les trois liaisons (pied, J1, J2) ont la même poignée : deux XT30(2+2) de sexes opposés et un USB-C au milieu. On tire sur le ruban.
- **Socle** · Une carte mère sur le flanc droit. Tout s’y branche. Les nappes se préparent à l’établi et se posent dans la goulotte.

## Faisceaux à préparer

| Faisceau | Contenu | Prises |
|---|---|---|
| Batterie | 2 fils AWG12 | XT60 |
| Convertisseur | 3 fils représentés, section à confirmer | bornes à vis / carte mère |
| Nappe avant | 10 contacts : moteurs et sondes avant | carte mère / carte avant |
| Nappe arrière | 8 contacts : moteurs, sondes et LiDAR | carte mère / carte arrière |
| Nappe calculateur | ruban 10 fils | IDC 2 × 5 |
| Nappe du tronc | 4 fils de puissance, 2 de données | 2 prises / poignée du pied |
| USB du pied | câble rond | USB-A / USB-C |
| Corps S1, S2, S3 | 4 fils de puissance, 2 de données, USB | poignées du pied, J1 et J2 |

La puissance passe en fils silicone AWG18 lacés à plat, pas en nappe moulée. La nappe silicone Cicoil plie à 36 mm de rayon :
trop raide pour J1 et J2. Le FFC porte environ 1 A par piste : réservé aux données.

## Protections proposées

Batterie 20 A · J1 et J2 15 A · J3 à J7 15 A · roues 7,5 A. Budget logiciel de 18 A sur le convertisseur.
Une XT30(2+2) porte 15 A continus. J3 à J7 tous bloqués demanderaient 30,7 A : le fusible et la limite de couple sont nécessaires.

Le dessin réserve un convertisseur 24 → 12 V et suppose donc une batterie 24 V. La nomenclature dit encore 12 V.

## Démonter

Chemins contrôlés contre toutes les autres pièces, par `source/demonte.py`. « Libre » veut dire sans collision dans le modèle.

| Pièce | À défaire avant | Résultat |
|---|---|---|
| Batterie, par la gauche | XT60, sangles | libre, S plié ou déplié |
| Convertisseur | son faisceau, S déplié | libre |
| Carte mère, lever de 19 mm puis tirer à droite | 6 faisceaux, 1 vis M4 | libre |
| Calculateur, lever de 19 mm puis tirer à droite | nappe calculateur, USB, 1 vis M4 | libre |
| Nappe avant ou arrière | carte mère ; à l’avant, aussi le calculateur et la poignée du pied | libre |
| Pied, J1, J2 | rien : tirer la poignée | libre |
| Chaque roue | palier et moteur du coin | libre |
| Caméra de la tête | 2 vis, son USB | libre |
| Caméra de la main | rien | libre, sauf le cran du tiroir (0,8 mm), prévu pour fléchir |
| J7 | tiroir caméra, doigt, vis | libre |
| J6 | la main | libre |

## Contrôles

| Contrôle | Résultat |
|---|---|
| Course complète de J1 à J7 | pas de nouvelle collision de structure |
| Doigt contre S1, plié | 1,7 mm, pour 3 mm visés |
| Rayons des fils | 5,5 mm au moins à J6, 6,9 mm au moins au pied |
| Équilibre au banc, lest 10,8 kg | 22 mm à l’arrêt, 10,7 mm au freinage |
| **J1, pose lave-vaisselle** | **101 à 102 % du couple nominal : ne passe pas** (95 % avant) |
| **S3, pièce 2, 1,5 fois 500 g** | **facteur 1,0 pour 2 visés, 3,4 mm pour 2 : ne passe pas** |
| Pieds, palier et plaque de roue | facteur 2,8 à 4,3 (celui du pied sur le côté est approximatif) |

**S3.** Debout, les couches s’ouvrent à la vis M4 : facteur 0,5. Couchée sur la joue du moteur, 1,0. Avec 6 parois et 30 %, 1,4 au
plus, mais elle pèse plus lourd et J1 est déjà à la limite. Le calcul est approximatif et ne compte pas l’appui du manchon.
La jonction est à redessiner. Ne pas imprimer S3 en l’état.

## Pas fait

- Poches des moteurs du bras : le passage de Ø 9 est trop petit pour la prise 5264 (9,9 × 3,9 mm).
- Glissière du LiDAR : ses vis restent sous les poteaux de la colonne.
- Patin souple sur la butée de J3.
- Tenue des fentes latérales du bras : pas calculée.
- S2 est ouvert entre 45° et 60° : à fermer ou à remplir.

## Valeurs estimées, mesures qui trancheraient

- Masses de S2, S3 et du bras : les peser.
- Couple tenu par J1 : 20 minutes à 17 N·m, en relevant la température.
- Courant réel : relever le rail 12 V avec J3 bloqué.
- Raideur des boucles de fils : monter un J1 et faire 1 000 allers-retours.

**Coupure de courant.** Sans verrou à J3 et J4, le bras tombe. Estimation : 6 J, 2 à 2,5 m/s à la main. Garder les mains hors du
volume du bras et prévoir un ralentissement avant tout essai avec quelqu’un à côté.

## Sources

- [XT30(2+2), fiche Amass](https://atta.szlcsc.com/upload/public/pdf/source/20240112/A815AE62CB016131F8636555ECBDABF7.pdf)
- [Molex Mini-Fit HCS](https://www.farnell.com/datasheets/3959491.pdf), la solution de repli en une seule prise
- [Nappe silicone Cicoil](https://www.amphenol.co.jp/military/catalog/Cicoil_MasterCatalog.pdf)
- [Molex FFC](https://www.content.molex.com/dxdam/2d/2d73ee52-1c37-44c5-8b5e-787e4af51b13/987650-6631.pdf)
- [Fil silicone AWG18](https://pro.maplin.co.uk/products/red-silicone-lead-wire-18awg-150-0-08mm-price-per-metre)
- [Orion-Tr 24/12-20](https://solarkontor.de/en/products/victron-orion-tr-24-12-20-240w-dc-dc-converter-low-power-non-isolated)
- [Embase USB-C Pololu 3411](https://www.pololu.com/product/3411/specs)

`source/` contient les scripts qui ont produit les pièces, avec les chemins absolus de la nuit du 25 décembre.
