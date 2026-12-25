# Audit de Nano · le lundi, 9 h

Lis d'abord `CLAUDE.md` et `robot/banc/README.md`, et suis-les. Tout se fait en ligne, sans agent.
D'autres sessions travaillent dans le même dossier : ne touche pas à leurs fichiers, commite seulement les tiens avec
leur chemin exact, sans `stash`, `reset` ni changement de branche. Jamais de push. Ne modifie ni la 3D, ni une cible, ni
un écart accepté : propose. Si la machine est déjà chargée (`uptime` au-dessus de deux fois le nombre de cœurs), attends
dix minutes une fois, puis lance seulement les contrôles rapides et dis-le. Réponds en français, en phrases courtes.

Une famille par semaine, celle dont l'audit est le plus ancien dans `robot/routines/journal.md` : équilibre, mouvement, prise, IA,
géométrie, solidité, câblage.

1. Lis les scripts de la famille et leurs critères. Cherche ce qu'ils ne voient pas : cible absente, valeur supposée,
   cas jamais testé, modèle plus ancien que la dernière 3D, total écrit à la main.
2. Prouve au moins un défaut : change volontairement une valeur sur une copie, hors du projet, et regarde si le contrôle échoue. Un
   contrôle qui passe malgré l'erreur est le défaut le plus grave.
3. Corrige le contrôle le plus utile, un seul, et vérifie qu'il échoue sur l'erreur puis passe sans elle.
4. Relis `robot/banc/exigences.json`. Un écart connu depuis plus de deux semaines remonte en tête du compte rendu.
5. Donne la prochaine mesure à faire, la première non faite du tableau de `sante-data.js`, avec le matériel et la durée.
6. Ajoute une ligne au journal, puis commite : `test(robot): …`.

Compte rendu : le défaut trouvé, la preuve, la correction, puis une seule mesure à faire cette semaine.
