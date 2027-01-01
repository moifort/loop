const benchHealth = {
 "date": "2027-01-01",
 "exigences": [
  {
   "id": "arret",
   "nom": "Marge à l’arrêt, haut alourdi de 10 %",
   "cible": 20,
   "sens": "min",
   "unite": "mm",
   "cle": "marge_arret",
   "preuve": "Calculé",
   "valeur": 25.0,
   "date": "2027-01-01",
   "source": "banc : electronique=1.059, batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, masse_avant_bras=0.314, masse_bras=0.466, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.822, s2=1.253, s3=1.337, lest=10.814, socle=4.729, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "version": "Coque à clipser, socle étroit",
   "tenu": true,
   "pire": false
  },
  {
   "id": "freinage",
   "nom": "Marge au freinage, 0,5 m/s²",
   "cible": 10,
   "sens": "min",
   "unite": "mm",
   "cle": "marge_freinage",
   "preuve": "Calculé",
   "valeur": 11.9,
   "date": "2027-01-01",
   "source": "banc : electronique=1.059, batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, masse_avant_bras=0.314, masse_bras=0.466, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.822, s2=1.253, s3=1.337, lest=10.814, socle=4.729, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "version": "Coque à clipser, socle étroit",
   "tenu": true,
   "pire": false
  },
  {
   "id": "j1",
   "nom": "Couple de J1",
   "cible": 80,
   "sens": "max",
   "unite": "%",
   "cle": "j1",
   "preuve": "Calculé",
   "accepte": 87,
   "suite": "Accepté par Thibaut le 1er janvier 2027, avec la coque à clipser. Peser la coque imprimée, puis mesurer J1",
   "valeur": 87.0,
   "date": "2027-01-01",
   "source": "banc : electronique=1.059, batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, masse_avant_bras=0.314, masse_bras=0.466, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.822, s2=1.253, s3=1.337, lest=10.814, socle=4.729, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "version": "Coque à clipser, socle étroit",
   "tenu": false,
   "pire": false
  },
  {
   "id": "j2",
   "nom": "Couple de J2",
   "cible": 80,
   "sens": "max",
   "unite": "%",
   "cle": "j2",
   "preuve": "Calculé",
   "valeur": 34.0,
   "date": "2027-01-01",
   "source": "banc : electronique=1.059, batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, masse_avant_bras=0.314, masse_bras=0.466, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.822, s2=1.253, s3=1.337, lest=10.814, socle=4.729, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "version": "Coque à clipser, socle étroit",
   "tenu": true,
   "pire": false
  },
  {
   "id": "j3",
   "nom": "Couple de J3",
   "cible": 80,
   "sens": "max",
   "unite": "%",
   "cle": "j3",
   "preuve": "Calculé",
   "valeur": 40.0,
   "date": "2027-01-01",
   "source": "banc : electronique=1.059, batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, masse_avant_bras=0.314, masse_bras=0.466, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.822, s2=1.253, s3=1.337, lest=10.814, socle=4.729, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "version": "Coque à clipser, socle étroit",
   "tenu": true,
   "pire": false
  },
  {
   "id": "j4",
   "nom": "Couple de J4",
   "cible": 80,
   "sens": "max",
   "unite": "%",
   "cle": "j4",
   "preuve": "Calculé",
   "valeur": 71.0,
   "date": "2027-01-01",
   "source": "banc : electronique=1.059, batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, masse_avant_bras=0.314, masse_bras=0.466, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.822, s2=1.253, s3=1.337, lest=10.814, socle=4.729, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "version": "Coque à clipser, socle étroit",
   "tenu": true,
   "pire": false
  },
  {
   "id": "j5",
   "nom": "Couple de J5",
   "cible": 80,
   "sens": "max",
   "unite": "%",
   "cle": "j5",
   "preuve": "Calculé",
   "valeur": 67.0,
   "date": "2027-01-01",
   "source": "banc : electronique=1.059, batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, masse_avant_bras=0.314, masse_bras=0.466, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.822, s2=1.253, s3=1.337, lest=10.814, socle=4.729, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "version": "Coque à clipser, socle étroit",
   "tenu": true,
   "pire": false
  },
  {
   "id": "charge",
   "nom": "Charge portée bras tendu",
   "cible": 0.5,
   "sens": "min",
   "unite": "kg",
   "cle": "charge_max",
   "preuve": "Calculé",
   "valeur": 0.83,
   "date": "2027-01-01",
   "source": "banc : electronique=1.059, batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, masse_avant_bras=0.314, masse_bras=0.466, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.822, s2=1.253, s3=1.337, lest=10.814, socle=4.729, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "version": "Coque à clipser, socle étroit",
   "tenu": true,
   "pire": false
  },
  {
   "id": "s3",
   "nom": "Solidité de S3, pièce 2, à 1,5 fois 500 g",
   "cible": 2,
   "sens": "min",
   "unite": "fois",
   "valeur": 2.4,
   "date": "2026-12-26",
   "source": "prototype/7-preuves/PREUVES.md",
   "preuve": "Calculé",
   "tenu": true,
   "pire": false
  },
  {
   "id": "s3_fleche",
   "nom": "Flèche de S3 au même effort",
   "cible": 2,
   "sens": "max",
   "unite": "mm",
   "valeur": 3.4,
   "date": "2026-12-25",
   "source": "3d-builds/nappes/README.md",
   "preuve": "Calculé",
   "accepte": 3.4,
   "suite": "Même reprise que la jonction de S3",
   "tenu": false,
   "pire": false
  },
  {
   "id": "doigt",
   "nom": "Jeu entre le doigt et S1, bras plié",
   "cible": 3,
   "sens": "min",
   "unite": "mm",
   "valeur": 4.0,
   "date": "2026-12-25",
   "source": "3d-builds/pince/README.md",
   "preuve": "Calculé",
   "tenu": true,
   "pire": false
  },
  {
   "id": "coque",
   "nom": "Coque avant, appui de 100 N",
   "cible": 2,
   "sens": "min",
   "unite": "fois",
   "valeur": 1.9,
   "date": "2026-12-25",
   "source": "3d-builds/carrosserie/README.md",
   "preuve": "Calculé",
   "accepte": 1.9,
   "suite": "Renforcer le bord de l’ouverture du pied",
   "tenu": false,
   "pire": false
  },
  {
   "id": "coque_fleche",
   "nom": "Flèche de la coque avant, appui de 100 N",
   "cible": 4,
   "sens": "max",
   "unite": "mm",
   "valeur": 7,
   "date": "2026-12-25",
   "source": "3d-builds/carrosserie/README.md",
   "preuve": "Calculé",
   "accepte": 7,
   "suite": "Renforcer le bord de l’ouverture du pied",
   "tenu": false,
   "pire": false
  }
 ],
 "mesures": [
  {
   "id": "couches",
   "nom": "Tenue du PETG entre les couches",
   "exigences": [
    "s3",
    "s3_fleche",
    "coque"
   ],
   "comment": "Cinq éprouvettes debout et cinq couchées, avec les réglages de S3. Accrocher un seau, le remplir d’eau jusqu’à la casse et le peser.",
   "attend": "l’imprimante",
   "etape": 1,
   "effets": [],
   "score": 2
  },
  {
   "id": "couple_j1",
   "nom": "Couple tenu par J1 avec son réducteur",
   "reglages": [
    "couple_j1"
   ],
   "ecart": 20,
   "unite": "N·m",
   "exigences": [
    "j1"
   ],
   "comment": "Un ST-3200 et son réducteur 3:1 sur un levier. 17 N·m pendant 20 minutes, température relevée.",
   "attend": "2 moteurs et le réducteur",
   "etape": 2,
   "effets": [
    {
     "id": "j1",
     "ecart": 24,
     "unite": "%"
    }
   ],
   "score": 1,
   "estime": 17.661
  },
  {
   "id": "couple_j5",
   "nom": "Couple tenu par J5",
   "reglages": [
    "couple_j5"
   ],
   "ecart": 20,
   "unite": "N·m",
   "exigences": [
    "j5"
   ],
   "comment": "Un ST-3215 seul, levier de 100 mm, 1 kg accroché, 10 minutes. Température relevée.",
   "attend": "2 moteurs",
   "etape": 2,
   "effets": [
    {
     "id": "j5",
     "ecart": 22,
     "unite": "%"
    }
   ],
   "score": 1,
   "estime": 0.981
  },
  {
   "id": "patins",
   "nom": "Frottement des patins",
   "exigences": [],
   "comment": "Poser cinq objets sur une planche garnie du patin et l’incliner jusqu’au glissement. Le frottement est la tangente de l’angle.",
   "attend": "un patin",
   "etape": 2,
   "effets": [],
   "score": 0
  },
  {
   "id": "courant",
   "nom": "Courant de J3 bloqué",
   "exigences": [],
   "comment": "Alimentation de labo limitée à 3 A, moteur seul, axe bloqué une seconde. Sert à choisir les fusibles.",
   "attend": "2 moteurs",
   "etape": 2,
   "effets": [],
   "score": 0
  },
  {
   "id": "masse_poignet",
   "nom": "Masse de J4, J5 et de la pince",
   "reglages": [
    "j4",
    "j5",
    "pince"
   ],
   "ecart": 20,
   "unite": "kg",
   "exigences": [
    "j5",
    "j1",
    "freinage"
   ],
   "comment": "Peser les moteurs à la réception, puis la main montée avec sa caméra.",
   "attend": "moteurs et main imprimée",
   "etape": 3,
   "effets": [
    {
     "id": "j5",
     "ecart": 3,
     "unite": "%"
    },
    {
     "id": "j1",
     "ecart": 5,
     "unite": "%"
    },
    {
     "id": "freinage",
     "ecart": 3.8,
     "unite": "mm"
    }
   ],
   "score": 1.95,
   "estime": 0.53
  },
  {
   "id": "masse_bras",
   "nom": "Masse du bras et de l’avant-bras",
   "reglages": [
    "masse_bras",
    "masse_avant_bras"
   ],
   "ecart": 20,
   "unite": "kg",
   "exigences": [
    "j1",
    "freinage"
   ],
   "comment": "Balance de cuisine, couvercles et câbles posés.",
   "attend": "pièces imprimées",
   "etape": 3,
   "effets": [
    {
     "id": "j1",
     "ecart": 4,
     "unite": "%"
    },
    {
     "id": "freinage",
     "ecart": 3.0,
     "unite": "mm"
    }
   ],
   "score": 1.57,
   "estime": 0.47
  },
  {
   "id": "masse_axes",
   "nom": "Masse des blocs J1, J2 et J3",
   "reglages": [
    "j1",
    "j2",
    "j3"
   ],
   "ecart": 20,
   "unite": "kg",
   "exigences": [
    "j1",
    "freinage"
   ],
   "comment": "Peser un bloc complet, moteur, réducteur et vis, puis multiplier par trois.",
   "attend": "un bloc monté",
   "etape": 3,
   "effets": [
    {
     "id": "j1",
     "ecart": 4,
     "unite": "%"
    },
    {
     "id": "freinage",
     "ecart": 2.4,
     "unite": "mm"
    }
   ],
   "score": 1.57,
   "estime": 1.44
  },
  {
   "id": "masse_s",
   "nom": "Masse de S2 et S3 équipées",
   "reglages": [
    "s2",
    "s3"
   ],
   "ecart": 20,
   "unite": "kg",
   "exigences": [
    "j1",
    "arret",
    "freinage"
   ],
   "comment": "Balance de cuisine, inserts et câbles posés. S3 attend son nouveau dessin.",
   "attend": "pièces imprimées",
   "etape": 3,
   "effets": [
    {
     "id": "j1",
     "ecart": 2,
     "unite": "%"
    },
    {
     "id": "arret",
     "ecart": 1.0,
     "unite": "mm"
    },
    {
     "id": "freinage",
     "ecart": 1.4,
     "unite": "mm"
    }
   ],
   "score": 1.22,
   "estime": 1.087
  },
  {
   "id": "boucles",
   "nom": "Tenue des fils à J1",
   "exigences": [],
   "comment": "Un J1 monté, 1 000 allers-retours, continuité mesurée avant et après.",
   "attend": "un J1 monté",
   "etape": 3,
   "effets": [],
   "score": 0
  },
  {
   "id": "voie",
   "nom": "Écart réel entre les appuis des roues",
   "reglages": [
    "voie"
   ],
   "ecart": 5,
   "unite": "mm",
   "exigences": [
    "arret",
    "freinage"
   ],
   "comment": "Rouler sur une feuille avec de la craie et mesurer entre les traces. Les galets font bouger le point d’appui.",
   "attend": "socle monté",
   "etape": 4,
   "effets": [
    {
     "id": "arret",
     "ecart": 5.1,
     "unite": "mm"
    },
    {
     "id": "freinage",
     "ecart": 5.1,
     "unite": "mm"
    }
   ],
   "score": 2,
   "estime": 204
  },
  {
   "id": "masse_socle",
   "nom": "Masse du socle, sans lest ni roues",
   "reglages": [
    "socle",
    "batterie",
    "electronique"
   ],
   "ecart": 20,
   "unite": "kg",
   "exigences": [
    "arret",
    "freinage"
   ],
   "comment": "Pèse-personne, avec et sans le lest.",
   "attend": "socle monté",
   "etape": 4,
   "effets": [
    {
     "id": "arret",
     "ecart": 3.9,
     "unite": "mm"
    },
    {
     "id": "freinage",
     "ecart": 4.2,
     "unite": "mm"
    }
   ],
   "score": 1.78,
   "estime": 5.4
  }
 ],
 "historique": [
  {
   "date": "2026-12-22",
   "version": "Épaule 3:1",
   "source": "banc, référence",
   "masse": 21.61,
   "marge_arret": 25.7,
   "marge_freinage": 14.9,
   "j1": 95.0,
   "j2": 40.0,
   "j3": 49.0,
   "j4": 57.0,
   "j5": 86.0,
   "charge_max": 0.59
  },
  {
   "date": "2026-12-24",
   "version": "Tambours J3 et J4",
   "source": "3d-builds/tambours-j3-j4/README.md",
   "masse": null,
   "marge_arret": 24.7,
   "marge_freinage": 13.9,
   "j1": null,
   "j2": null,
   "j3": null,
   "j4": null,
   "j5": 95.0,
   "charge_max": null
  },
  {
   "date": "2026-12-25",
   "version": "Nappes et renforts",
   "source": "3d-builds/nappes/README.md",
   "masse": null,
   "marge_arret": 22.0,
   "marge_freinage": 10.7,
   "j1": 102.0,
   "j2": null,
   "j3": null,
   "j4": null,
   "j5": null,
   "charge_max": null
  },
  {
   "date": "2026-12-25",
   "version": "Ossature allégée",
   "source": "banc : s1=1.077, s2=1.037, s3=1.046, masse_bras=0.287, masse_avant_bras=0.162, j4=0.21, j5=0.0745, pince=0.252",
   "masse": 22.83,
   "marge_arret": 23.5,
   "marge_freinage": 11.1,
   "j1": 104.0,
   "j2": 42.0,
   "j3": 51.0,
   "j4": 63.0,
   "j5": 101.0,
   "charge_max": 0.49
  },
  {
   "date": "2026-12-25",
   "version": "Pince redessinée",
   "source": "banc : s1=1.077, s2=1.037, s3=1.046, masse_bras=0.287, masse_avant_bras=0.162, j4=0.21, j5=0.0745, pince=0.278, couple_j5=1.57",
   "masse": 22.86,
   "marge_arret": 22.7,
   "marge_freinage": 10.2,
   "j1": 105.0,
   "j2": 42.0,
   "j3": 52.0,
   "j4": 65.0,
   "j5": 65.0,
   "charge_max": 0.64
  },
  {
   "date": "2026-12-25",
   "version": "Socle sans ventilateur",
   "source": "banc : s1=1.077, s2=1.037, s3=1.046, masse_bras=0.287, masse_avant_bras=0.162, j4=0.21, j5=0.0745, pince=0.278, couple_j5=1.57",
   "masse": 22.86,
   "marge_arret": 22.7,
   "marge_freinage": 10.2,
   "j1": 105.0,
   "j2": 42.0,
   "j3": 52.0,
   "j4": 65.0,
   "j5": 65.0,
   "charge_max": 0.64
  },
  {
   "date": "2026-12-25",
   "version": "Montage corrigé",
   "source": "banc : s1=1.077, s2=1.052, s3=1.042, masse_bras=0.284, masse_avant_bras=0.162, j4=0.21, j5=0.0745, pince=0.278, couple_j5=1.57",
   "masse": 22.87,
   "marge_arret": 22.8,
   "marge_freinage": 10.3,
   "j1": 105.0,
   "j2": 42.0,
   "j3": 52.0,
   "j4": 65.0,
   "j5": 65.0,
   "charge_max": 0.64
  },
  {
   "date": "2026-12-25",
   "version": "Socle en pièces du commerce",
   "source": "banc : s1=1.077, s2=1.052, s3=1.029, masse_bras=0.284, masse_avant_bras=0.162, j4=0.21, j5=0.0745, pince=0.278, couple_j5=1.57, batterie=2.958, lest=10.603, electronique=1.545",
   "masse": 24.76,
   "marge_arret": 28.8,
   "marge_freinage": 17.1,
   "j1": 105.0,
   "j2": 42.0,
   "j3": 52.0,
   "j4": 65.0,
   "j5": 65.0,
   "charge_max": 0.64
  },
  {
   "date": "2026-12-26",
   "version": "Prototype du commerce",
   "source": "banc : batterie=3.640, electronique=1.029, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, lest=10.593, masse_avant_bras=0.230, masse_bras=0.363, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.450, s2=1.052, s3=1.138, socle=3.021, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "masse": 26.42,
   "marge_arret": 24.4,
   "marge_freinage": 11.6,
   "j1": 79.0,
   "j2": 31.0,
   "j3": 38.0,
   "j4": 68.0,
   "j5": 67.0,
   "charge_max": 0.76
  },
  {
   "date": "2026-12-26",
   "version": "Tiroir de la caméra affleurant",
   "source": "banc : batterie=3.640, electronique=1.029, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, lest=10.593, masse_avant_bras=0.230, masse_bras=0.363, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.450, s2=1.052, s3=1.138, socle=3.021, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "masse": 26.42,
   "marge_arret": 24.4,
   "marge_freinage": 11.6,
   "j1": 79.0,
   "j2": 31.0,
   "j3": 38.0,
   "j4": 68.0,
   "j5": 67.0,
   "charge_max": 0.76
  },
  {
   "date": "2026-12-26",
   "version": "Gaine et trois faisceaux",
   "source": "banc : batterie=3.640, electronique=1.029, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, lest=10.593, masse_avant_bras=0.230, masse_bras=0.363, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.459, s2=1.056, s3=1.138, socle=3.029, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "masse": 26.44,
   "marge_arret": 24.5,
   "marge_freinage": 11.6,
   "j1": 79.0,
   "j2": 31.0,
   "j3": 38.0,
   "j4": 68.0,
   "j5": 67.0,
   "charge_max": 0.76
  },
  {
   "date": "2026-12-27",
   "version": "Fenêtre de recharge, sans récepteur",
   "source": "banc : batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, lest=10.566, masse_avant_bras=0.230, masse_bras=0.363, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.459, s2=1.056, s3=1.138, electronique=1.032, socle=2.833, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "masse": 26.22,
   "marge_arret": 23.9,
   "marge_freinage": 10.9,
   "j1": 79.0,
   "j2": 31.0,
   "j3": 38.0,
   "j4": 68.0,
   "j5": 67.0,
   "charge_max": 0.74
  },
  {
   "date": "2026-12-27",
   "version": "Récepteur sans fil encastré",
   "source": "banc : batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, lest=10.566, masse_avant_bras=0.230, masse_bras=0.363, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.459, s2=1.056, s3=1.138, electronique=1.059, socle=3.247, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "masse": 26.66,
   "marge_arret": 25.1,
   "marge_freinage": 12.3,
   "j1": 79.0,
   "j2": 31.0,
   "j3": 38.0,
   "j4": 68.0,
   "j5": 67.0,
   "charge_max": 0.78
  },
  {
   "date": "2027-01-01",
   "version": "Coque à clipser, socle étroit",
   "source": "banc : electronique=1.059, batterie=3.640, j1=0.710, j2=0.710, j3=0.567, j4=0.210, j5=0.074, masse_avant_bras=0.314, masse_bras=0.466, moteurs_roues=0.220, pince=0.304, roues=1.108, s1=1.822, s2=1.253, s3=1.337, lest=10.814, socle=4.729, couple_j5=1.57, couple_j1=26.4, couple_j2=26.4, couple_j3=26.4",
   "masse": 29.34,
   "marge_arret": 25.0,
   "marge_freinage": 11.9,
   "j1": 87.0,
   "j2": 34.0,
   "j3": 40.0,
   "j4": 71.0,
   "j5": 67.0,
   "charge_max": 0.83
  }
 ]
};
