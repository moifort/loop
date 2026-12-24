# Banc d'essai de Nano

Une commande change une ou plusieurs valeurs de Nano, rejoue les 14 632 poses de 20 scénarios sous MuJoCo et compare le résultat au robot actuel.

Depuis `robot/` :

```sh
uv run --no-project banc/banc.py "Lest −2 kg: lest-=2" "Bras long: bras+=30, lest=12"
uv run --no-project banc/banc.py --balayer lest=4:12:1
uv run --no-project banc/banc.py --reglages
uv run --no-project banc/test_banc.py
```

Opérations : `=`, `+=`, `-=`, `*=`. Masses en kg, longueurs en mm, couples en N·m. `--csv fichier.csv` donne le détail par scénario.

## Lire le tableau

- **Marges** · Distance entre le centre de gravité et la limite de basculement, haut du robot alourdi de 10 %. Il faut 20 mm à l'arrêt et 10 mm au freinage à 0,5 m/s², comme dans l'étude de `nano-s.html`.
- **Lest minimum** · Lest qui respecte juste ces deux réserves sur tous les scénarios.
- **Charge par roue** · Quatre roues de même raideur sur un sol plat, à l'arrêt.
- **Moteurs** · Part du couple nominal estimé. « Tenue » pour la pose immobile, « geste » avec les accélérations au rythme ralenti de la page.
- **Bras tendu** · S déplié, bras à l'horizontale. Charge maximale avec les mêmes réserves et couples, cherchée jusqu'à 5 kg.

## Limites

- Les masses, les inerties et les couples sont des estimations. Peser les pièces et mesurer les moteurs.
- Une variante garde les mêmes angles. Un bras plus long n'atteint donc plus exactement le même point, et les collisions ne sont pas vérifiées.
- La masse du bras et de l'avant-bras suit leur longueur, sauf si `masse_bras` ou `masse_avant_bras` est donnée.
- Le banc ne calcule ni la résistance des pièces, ni les pentes, seuils, chocs et poussées.

## Mettre à jour les poses

Le banc prévient quand le script de `nano-s.html` a changé. Avec Chrome et `playwright-core` accessible à Node, lancer `node banc/extraire.cjs`, puis le test. Il vérifie que MuJoCo retrouve les marges et les couples de la page.
