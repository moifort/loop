# Registre des leçons

Une erreur trouvée devient un contrôle, pour ne pas la refaire. Une ligne par erreur, la plus récente en haut.
« Aucun » dans la dernière colonne veut dire que l'erreur peut encore revenir.

| Date | Ce qui s'est passé | Pourquoi on ne l'a pas vu | Contrôle ajouté |
|---|---|---|---|
| 25/12/2026 | Le convertisseur choisi sortait 12,5 V, alors que le ST-3200 accepte 12 V au plus. | La tension venait d’un catalogue, sans la comparer à la limite du moteur ni ajouter la tolérance. | Aucun. Réglé à 11,5 V, à mesurer sur la carte d’essai |
| 25/12/2026 | Les puissances du nouveau socle étaient sous-comptées de 3 W, et le tampon des roues compté trois fois trop bon. | Le calcul prenait un boîtier de servo en métal. Il est en plastique. | `socle_chaud`, avec dix cas de sensibilité |
| 25/12/2026 | Deux prises de la carte mère se chevauchaient et des tampons flottaient, alors que le contrôle annonçait zéro contact. | Les pièces étaient réunies avant d’être comparées : leur chevauchement disparaissait. | `lie()` et `seul()` dans `geo.py`. Pas dans le catalogue |
| 25/12/2026 | Le tiroir de la caméra de la tête, noté « libre », ne peut pas être saisi : il affleure la coque. | Le démontage déplaçait la pièce seule, sans main pour la tirer. | `gestes.py saisir`, dans `3d-builds/montage/source`. Pas encore dans le catalogue |
| 25/12/2026 | La fiche de recharge plaçait le circuit récepteur dans la batterie. Elle disait la place libre. | La taille de la batterie venait du modèle de chaleur, 140 × 140 mm, et non de la 3D, 220 × 140 mm. | `station`, qui compare le modèle de chaleur aux pièces dessinées et cherche les contacts |
| 25/12/2026 | Une seule sonde au centre de la plaque de recharge laissait un papier aluminium monter à 137 °C. | L’idée était notée sans calcul. | `recharge`, température du papier aluminium quand les sondes coupent |
| 25/12/2026 | La pince éjectait tout objet de plus de 40 mm, et son doigt cassait avant que J7 ne cale. Elle était annoncée comme vérifiée. | Le calcul de poutre comptait un doigt plein, imprimé à 15 %. Personne n’avait mesuré l’angle entre les deux contacts. | `pince`, qui rejoue la prise et la solidité |
| 25/12/2026 | Le gant du doigt mobile était trop court : le plastique dur touchait l’objet en premier dès Ø 20. | Le calcul de prise lisait la forme entière, sans regarder quelle matière touchait. Vu sur l’image, pas dans les chiffres. | `pince`, retrait du plastique dur derrière le gant |
| 25/12/2026 | La pièce 2 de S3 accrochait le bras de 0,07 mm³. J3 calait à 67° dans le simulateur. | Le contrôle des courses ignorait tout ce qui faisait moins de 0,5 mm³. | Seuil à 0,02 mm³ dans `3d-builds/allegement/source/balaye.py`, et le scénario « Se déployer » avant chaque mise en ligne |
| 25/12/2026 | Une vis était murée derrière une peau neuve, et une prise encliquetée ne pouvait pas entrer. | L'audit regardait la vis en place, pas le chemin du tournevis ni celui de la pièce. | Aucun. Un agent « monteur » l'a trouvé à la main |
| 25/12/2026 | Les moyeux en aluminium pesaient 1 g dans les fiches, pour 209 g. J1 et J5 paraissaient moins chargés. | Personne ne comparait la fiche au volume de la pièce. | `densite.py`, dans `3d-builds/allegement/source` |
| 25/12/2026 | Tous les contrôles d'équilibre passaient alors que J1 dépassait son couple, 101 à 102 %, dans la dernière 3D. | Le banc comparait Nano à son résultat publié, sur les masses du 22 décembre. Il ne regardait pas la cible de 80 %. | `sante`, avec les exigences et l'historique des versions |
| 24/12/2026 | S3 ne tient pas : facteur 0,28, puis 1,0 après renfort, pour 2 visés. | Le premier calcul de la joue, à la main, était trop optimiste. Il ne comptait pas la vis M4 entre les deux moitiés. | Exigence `s3`. Le calcul lui-même n'est pas encore dans le catalogue |
| 24/12/2026 | Des câbles étaient pliés trop serré autour de J6. | Aucun contrôle ne mesurait le rayon de pliage. | `cables`, sur les plans du site |
| 23/12/2026 | Des fils finissaient dans le vide et le moteur de J1 n'avait pas de prise, dans une version annoncée comme vérifiée. | La relecture ne suivait pas chaque fil jusqu'au bout. | Étape 5 de la relecture, à l'œil |
