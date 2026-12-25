# Banc d'essai de Nano

Tout passe par [la page du banc](../nano-banc.html) : essayer un réglage, relire une modification 3D, voir l'état des contrôles et lire l'audit des méthodes. Ce fichier explique comment s'en servir et comment l'entretenir. Les commandes se lancent depuis `robot/`.

## Quel outil pour quelle question

| Question | Outil |
|---|---|
| Et si on change une masse, une longueur ou un couple ? | Curseurs de la page, ou `banc.py` pour comparer plusieurs variantes |
| Quelle est la meilleure valeur ? | `banc.py --balayer` |
| Est-ce que ça tient si les estimations sont fausses ? | **Tester l'incertitude** dans la page |
| La pièce que je viens de dessiner est-elle imprimable ? | `pieces.py` |
| Les câbles sont-ils trop pliés ? | `cables.cjs` |
| Est-ce que j'ai cassé quelque chose ? | `controles.py` |
| Comment se comporte la prise, la vision ou la navigation ? | Les pages d'essai, dont `controles.py --liste` donne l'inventaire |

## Tester une variante

```sh
uv run --no-project banc/banc.py "Lest −2 kg: lest-=2" "Bras long: bras+=30, lest=12"
uv run --no-project banc/banc.py --balayer lest=4:12:1
uv run --no-project banc/banc.py --reglages
```

Opérations : `=`, `+=`, `-=`, `*=`. Masses en kg, longueurs en mm, couples en N·m. `--csv fichier.csv` donne le détail par scénario. Le bouton **Copier le réglage** de la page donne le même format.

**Lire le résultat**

- **Marges** · Distance entre le centre de gravité et la limite de basculement, haut du robot alourdi de 10 %. Il faut 20 mm à l'arrêt et 10 mm au freinage à 0,5 m/s².
- **Lest minimum** · Lest qui respecte juste ces deux réserves sur tous les scénarios.
- **Charge par roue** · Quatre roues de même raideur sur un sol plat, à l'arrêt.
- **Moteurs** · Part du couple nominal estimé. « Tenue » pour la pose immobile, « geste » avec les accélérations au rythme ralenti du simulateur.
- **Bras tendu** · S déplié, bras à l'horizontale. Charge maximale avec les mêmes réserves et couples, cherchée jusqu'à 5 kg.

## Relire une modification 3D

La liste à cocher est dans [la page](../nano-banc.html#relecture). Les dix étapes vont de la moins chère à la plus chère. Quand une étape échoue, corriger puis reprendre à la première étape touchée.

1. **Intention** · Une phrase sur ce qui change, et la liste de ce qui ne doit pas bouger.
2. **Simplicité** · Vis et pièces comptées avant et après.
3. **Pièces imprimables** · `uv run --no-project banc/pieces.py piece.stl`, puis le trancheur.
4. **Montage** · Tournevis, ordre d'assemblage, démontage de chaque moteur.
5. **Câblage** · `node banc/cables.cjs`, puis chaque fil suivi d'un bout à l'autre.
6. **Mouvement** · Toute la course de chaque articulation touchée, dans les deux sens.
7. **Physique** · Masse du trancheur, plus 15 %, reportée dans le banc.
8. **Solidité** · Effort maximal du moteur, puis choc. Contrainte et flèche.
9. **Non-régression** · `python3 banc/controles.py`.
10. **Preuve et documentation** · Un tronçon imprimé, pesé et chargé. Plans, BOM et vue 3D à jour.

Les seuils des étapes 6 à 8 et 10 (3 mm de jeu, 80 % du couple, facteur 3, flèche de 5 mm, 5 % sur la masse, deux fois l'effort) sont des objectifs de départ. Ils seront à revoir après les premières mesures. Les seuils de câblage et de montage viennent des règles du projet.

`cables.cjs` lit les tracés du plan 3D publié. Il ne voit donc une modification de câblage qu'après `gen_plan_3d.py`. Un rayon trop petit peut venir d'un tracé trop anguleux : revoir le dessin avant de changer de câble.

## Lancer tous les contrôles

```sh
python3 banc/controles.py                 # tout, une simulation à la fois
python3 banc/controles.py --rapide        # équilibre et pages
python3 banc/controles.py --famille prise
python3 banc/controles.py --seul a06,cables
python3 banc/controles.py --liste
```

Il faut `uv`, Node, npm et Chrome. Le premier lancement installe `playwright-core` dans `banc/node_modules`. Les journaux sont dans `banc/.rapport/`. L'état affiché par la page est dans `controles-data.js` : un passage partiel ne met à jour que les contrôles lancés.

Aucun contrôle ne réécrit un résultat publié. Quand un écart est voulu, relancer le script concerné avec `--write` (voir [les simulations](../mujoco/README.md), [l'AI Lab](../ai/README.md) et [les moteurs](../feetech/README.md)), relire la différence, puis relancer le contrôle.

**Hors du catalogue** · Les scripts qui réentraînent un réseau ou régénèrent des fichiers (`reach.py`, `drive.py`, `rollers.py`, `vision.py`, `compute.py`, `forward.py`), et les études ponctuelles de caméra et de dégagement (`camera_coverage.py`, `camera_trials.py`, `sensor_clearance.py`, `mujoco/clearance.py`).

**Étude dépassée** · `j3/check.cjs` échoue. Il date de l'étude P1, avec 8 kg de lest et 11 227 poses, avant le réducteur 3:1 et le lest de 10,8 kg. À refaire si la coupe de J3 sert encore de référence.

## Suivre les exigences

Les contrôles du catalogue répondent à « est-ce que quelque chose a bougé ? ». `sante.py` répond à « est-ce assez bon ? ».

```sh
uv run --no-project banc/sante.py                            # échoue sur un écart nouveau ou aggravé
uv run --no-project banc/sante.py --noter "S3 v4: s3+=0.05"  # ajoute une version 3D, avec les réglages de banc.py
uv run --no-project banc/sante.py --write                    # met à jour la page
```

- **`exigences.json`** · La cible et la dernière valeur connue. `accepte` garde un écart connu : il peut se réduire, jamais grandir. Quand la cible est tenue, retirer `accepte`. Une valeur reprise d'un README indique sa source.
- **`historique.csv`** · Une ligne par version 3D. Une case vide veut dire non calculé, la valeur précédente reste affichée avec sa date.
- **`mesures.json`** · Ce qui est encore estimé. Après une mesure, écrire le total dans `mesure`, dans la même unité que `estime`. Au-delà de 5 % d'écart, corriger la valeur dans `nano-s.html` et relancer tous les contrôles.
- **`lecons.md`** · Chaque erreur trouvée, et le contrôle qui l'empêche de revenir.

## Veille et routines

```sh
python3 banc/veille.py                                             # versions et dépôts suivis
python3 banc/veille.py --essayer mujoco=4.2.0 --seul banc,salon    # essai sur une copie
```

Trois routines utilisent ces outils : [santé](../routines/sante.md) du lundi au vendredi, [audit](../routines/audit.md) le lundi, [veille](../routines/veille.md) le vendredi. Elles commitent en local et ne poussent jamais. Leur trace est dans le [journal](../routines/journal.md).

## Ajouter un essai

1. Remplir la fiche de [la méthode](../nano-banc.html#methode) : question, changement, critère, hypothèses, contre-essai, décision.
2. Écrire un script qui sort en erreur quand le critère n'est pas tenu. Sans `--write`, il ne modifie rien.
3. L'ajouter à `CHECKS` dans `controles.py`, avec sa question en français.

## Entretenir le banc

Le banc prévient quand le script de `nano-s.html` a changé. Relancer alors, dans l'ordre :

```sh
NODE_PATH=banc/node_modules node banc/extraire.cjs
node banc/compacter.cjs
python3 banc/controles.py --famille equilibre
```

| Fichier | Rôle |
|---|---|
| `banc.py` | Banc MuJoCo en ligne de commande |
| `calcul.js` | Même calcul à l'arrêt, pour la page |
| `poses.json.gz`, `poses-data.js` | 14 632 poses du simulateur, et leur version réduite pour la page |
| `test_banc.py`, `test_calcul.cjs` | Accord entre le simulateur, MuJoCo et la page |
| `sante.py`, `sante.js`, `sante-data.js` | Exigences, historique et mesures à faire |
| `veille.py`, `veille.json` | Versions des paquets et derniers commits lus |
| `controles.py` | Catalogue et lanceur de tous les contrôles |

## Limites

- Les masses, les inerties, les couples et les frottements sont des estimations. Rien n'a été mesuré sur Nano.
- Une variante garde les mêmes angles. Un bras plus long n'atteint plus exactement le même point, et les collisions ne sont pas vérifiées.
- La masse du bras et de l'avant-bras suit leur longueur, sauf si `masse_bras` ou `masse_avant_bras` est donnée.
- Le banc ne calcule ni la résistance des pièces, ni les pentes, les seuils, les chocs et les poussées.
