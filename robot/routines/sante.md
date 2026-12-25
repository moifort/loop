# Santé de Nano · du lundi au vendredi, 8 h

Lis d'abord `CLAUDE.md` et `robot/banc/README.md`, et suis-les. Tout se fait en ligne, sans agent.
D'autres sessions travaillent dans le même dossier : ne touche pas à leurs fichiers, commite seulement les tiens avec
leur chemin exact, sans `stash`, `reset` ni changement de branche. Jamais de push. Ne modifie ni la 3D, ni une cible, ni
un écart accepté : propose. Si la machine est déjà chargée (`uptime` au-dessus de deux fois le nombre de cœurs), attends
dix minutes une fois, puis lance seulement les contrôles rapides et dis-le. Réponds en français, en phrases courtes.

1. `git log --since="1 day ago" --name-only -- robot` (3 jours le lundi). Rien n'a changé sous `robot/` : réponds « Rien n'a
   changé » et arrête-toi.
2. Choisis les familles touchées dans `python3 robot/banc/controles.py --liste`. `equilibre` à chaque fois, `geometrie` si une
   pièce ou un câble a changé, `prise` pour la pince, `mouvement` pour les moteurs, `ia` et `pages` pour leurs fichiers.
   Lance-les avec `--famille`.
3. Une version 3D est sortie sans ligne dans `robot/banc/historique.csv` : ses masses sont écrites dans son README, note-la avec
   `sante.py --noter`. Sinon, dis quelle masse manque. N'en invente aucune.
4. `uv run --no-project robot/banc/sante.py --write`.
5. Pour chaque échec nouveau, trouve le commit responsable et la cause. Une cause claire dans un script de contrôle se corrige.
   Le reste se propose. L'erreur s'ajoute à `robot/banc/lecons.md`.
6. Commite les fichiers de résultats changés : `test(robot): …`.

Compte rendu : le verdict en une phrase, ce qui s'est amélioré ou dégradé en chiffres, ce qu'il faut décider.
