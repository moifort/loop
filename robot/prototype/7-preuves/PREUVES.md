# Ce qui a été vérifié, et comment

| Question | Méthode | Résultat |
|---|---|---|
| Les pièces se touchent-elles ? | Chaque paire de solides, bras déplié puis replié | Rien ne se touche, sauf les fils dans leurs bornes et les pièces faites pour serrer |
| Et en mouvement ? | 74 poses sur les sept axes, câbles et vis compris | 0 contact |
| Les moteurs tiennent-ils ? | Banc de calcul, masses du trancheur et des fiches | J1 79 %, J4 68 %, J5 67 % du nominal (80 au plus) |
| Nano bascule-t-il ? | Même banc : bras dans la pire position | 24 mm de marge à l’arrêt (20 demandés), 11 mm au freinage (10 demandés) |
| Et si tout varie un peu ? | Jumeau numérique : 4 000 robots tirés au hasard | 95 sur 100 font tout ce qu’on leur demande. 99 sur 100 ne basculent pas à l’arrêt d’urgence. 72 sur 100 roulent 30 minutes avec des pauses, 15 sans pause. Un objet de 75 mm posé au sol échoue toujours : 65 au plus |
| Les pièces cassent-elles ? | Éléments finis, 500 g × 1,5, dans la mauvaise direction des couches | S1 : 2,0. S2 : 2,1. S3 : 2,4, manchons collés. Anneau J4 de l’avant-bras : **1,5 sans colle**, 3,9 une fois le capot collé, au plafond du logiciel. Capot J4 collé : 3,5. Bras : 4,2 et plus. Poignet : 3,6. À 25 % près. La tenue de la colle est estimée : un essai de charge la prouve. **Un axe bloqué net casse S2-2 ou S3-1** : le logiciel plafonne les couples pour l’éviter |
| Le câblage est-il juste ? | Chaque fil suivi d'une borne à l'autre, puis 68 erreurs mises exprès | 116 fils, 0 faute au schéma. 68 erreurs vues sur 68, et 23 sur 23 par la page « Avant de mettre le courant » |
| Le logiciel marche-t-il ? | Servos simulés, pannes provoquées, puis un second relecteur qui cherche à le casser | 371 essais d’un seul bloc : 363 passés, 8 échecs, sur le code livré. Sept viennent sans doute de la machine, chargée : six passent seuls, trois fois sur trois, le septième sept fois sur neuf. Le dernier est un contre-essai mal réglé, qui rate une fois sur cinq. À refaire sur une machine libre |
| Les fichiers de l'atelier sont-ils justes ? | Chaque tôle et chaque pièce usinée comparée à la 3D réunie | Tout concorde |
| Les plateaux s'impriment-ils ? | Chaque plateau tranché, rouvert, tranché une seconde fois. Puis chaque couche relue : ce que la buse dépose vraiment | 23 plateaux, quatre dossiers selon le témoin. Chaque pièce sort d’un seul morceau |
| Peut-on le monter ? | Chaque pièce amenée à sa place dans la 3D, chaque vis avec sa clé | 72 étapes passent sans les mains. Avec les mains, 41 gestes contrôlés sur une version d’avant, six sur la dernière |
| Une prise bloque-t-elle une pièce qui bouge ? | Chaque mouvement rejoué avec ses prises branchées, à leur taille | Cinq gênes trouvées, réglées par l’ordre des gestes. Taille de deux fiches estimée |
| Un inconnu s'y retrouve-t-il ? | Cinq lecteurs neufs, avec ce seul dossier, deux ou trois fois | Première lecture : acheteur 8/10, électricien 7,5, logiciel 6, monteur 5, imprimeur 4. Dernière lecture, après corrections : électricien 9, monteur 8,5, logiciel 7, imprimeur 7. Dix-huit blocages trouvés, corrigés. **Personne n’a relu après les dernières corrections du logiciel, de l’impression et des prises** |

## Ce que ces contrôles ne voient pas
- **Le vrai ST-3200.** Aucune table publiée ne nomme ce modèle. Sa chaleur, son échelle de courant et ses 15 cannelures se mesurent sur le premier reçu.
- **La colle sur le PETG.** Les manchons du S et le capot J4 en dépendent. Sa force est estimée, la pièce témoin et l'essai de charge la donnent.
- **L'imprimante.** Les jeux supposent 0,05 à 0,12 mm de débord. La pièce témoin donne le vrai chiffre.
- **Le temps** : usure des dents, plastique qui plie, vis qui se desserrent.
- **Une main** : la force, la patience, l'ordre des gestes à minuit.
- **Ce à quoi personne n'a pensé.** C'est le premier risque du registre.
