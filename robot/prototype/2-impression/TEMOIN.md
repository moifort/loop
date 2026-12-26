# Lire la pièce témoin

Dans `3mf/`, imprime `00-temoin.3mf`, celui posé à côté des quatre dossiers, **avant tout le reste**, avec la bobine du robot, séchée 8 h à 65 °C.

![Le plateau témoin](temoin.png)

Il te faut : un pied à coulisse, un peson de 30 kg au moins, des lunettes, l’époxy du S.

1. **Attends une heure.** La pièce doit être froide. Retire les supports des deux morceaux de bras et toutes les bordures. Ne ponce rien.
2. **Longueur.** Mesure la grande plaque d’un bout nu à l’autre, sur la moitié haute de l’épaisseur. Elle est dessinée à 140,00 mm. Note le chiffre.
3. **Clé.** Pousse-la dans le trou carré, sans forcer, le trait vers toi. Lis le trait au ras de la plaque : `0`, `0,05`, `0,10`, `0,15` ou `0,20`. **Avec la longueur, c’est lui qui choisit le dossier** : [PLATEAUX.md](PLATEAUX.md).
4. **Roulement et axe.** Si tu les as, essaie le petit roulement dans `J3` et l’axe dans `Ø12`. S’ils refusent, c’est normal ici : le dossier choisi corrige.
5. **Vis et écrous.** Une M4 dans `4,1` puis `4,4`, une M3 dans `3,4`, une M2,5 dans `2,8`, un écrou dans chaque hexagone. Visse et dévisse cinq fois une M2 dans `M2`. Note ce qui coince.
6. **Bras.** Emboîte les deux morceaux. L’épaulement doit toucher, sans maillet. S’il reste un écart, c’est normal ici : le dossier choisi corrige.
7. **Solidité.** Lunettes. Passe un anneau dans chaque œil de l’éprouvette, tire au peson jusqu’à la casse. Note le chiffre et lis le tableau.
8. **Colle.** Ponce les deux bouts plats de l’éprouvette cassée, colle-les à l’époxy, attends 24 h, tire par les deux yeux. Note le chiffre et lis le tableau.

| | Éprouvette neuve, point 7 | Éprouvette recollée, point 8 |
|---|---|---|
| **Bon** | 28 kg et plus : imprime tout. | 26 kg et plus : colle le S avec elle. |
| **Juste** | 20 à 28 kg : sèche la bobine 8 h de plus, refais le témoin une fois. Même chiffre : imprime, le S garde moins de marge. | 13 à 26 kg : ponce mieux, dégraisse, recolle une fois. Même chiffre : elle suffit. |
| **Non** | Moins de 20 kg : n’imprime ni S1 ni S2. Sèche, refais le témoin. Toujours moins de 20 : S1 et S2 en PETG-CF, plateaux à refaire. | Moins de 13 kg : change de colle. Les pièces restent les mêmes. |

## Quand réimprimer un témoin

| Dossier choisi | Second témoin |
|---|---|
| 0.05 ou 0.10 | Non. Le plateau `01-main` sert de contrôle : le tiroir de la caméra doit glisser dans la paume. |
| 0.15 ou 0.20 | Oui, celui de ce dossier. La clé doit alors s’arrêter à 0 ou 0,05, le roulement et l’axe entrer. Sinon, sèche la bobine et recommence le témoin sans jeu. |

**Ce que le témoin ne dit pas** : si une longue pièce se relève aux coins, si un clip casse, si une vis tient des mois. Regarde-le sur les vraies pièces.
