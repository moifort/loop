# Registre des leçons

Une erreur trouvée devient un contrôle, pour ne pas la refaire. Une ligne par erreur, la plus récente en haut.
« Aucun » dans la dernière colonne veut dire que l'erreur peut encore revenir.

| Date | Ce qui s'est passé | Pourquoi on ne l'a pas vu | Contrôle ajouté |
|---|---|---|---|
| 25/12/2026 | La pièce 2 de S3 accrochait le bras de 0,07 mm³. J3 calait à 67° dans le simulateur. | Le contrôle des courses ignorait tout ce qui faisait moins de 0,5 mm³. | Seuil à 0,02 mm³ dans `3d-builds/allegement/source/balaye.py`, et le scénario « Se déployer » avant chaque mise en ligne |
| 25/12/2026 | Une vis était murée derrière une peau neuve, et une prise encliquetée ne pouvait pas entrer. | L'audit regardait la vis en place, pas le chemin du tournevis ni celui de la pièce. | Aucun. Un agent « monteur » l'a trouvé à la main |
| 25/12/2026 | Les moyeux en aluminium pesaient 1 g dans les fiches, pour 209 g. J1 et J5 paraissaient moins chargés. | Personne ne comparait la fiche au volume de la pièce. | `densite.py`, dans `3d-builds/allegement/source` |
| 25/12/2026 | Tous les contrôles d'équilibre passaient alors que J1 dépassait son couple, 101 à 102 %, dans la dernière 3D. | Le banc comparait Nano à son résultat publié, sur les masses du 22 décembre. Il ne regardait pas la cible de 80 %. | `sante`, avec les exigences et l'historique des versions |
| 24/12/2026 | S3 ne tient pas : facteur 0,28, puis 1,0 après renfort, pour 2 visés. | Le premier calcul de la joue, à la main, était trop optimiste. Il ne comptait pas la vis M4 entre les deux moitiés. | Exigence `s3`. Le calcul lui-même n'est pas encore dans le catalogue |
| 24/12/2026 | Des câbles étaient pliés trop serré autour de J6. | Aucun contrôle ne mesurait le rayon de pliage. | `cables`, sur les plans du site |
| 23/12/2026 | Des fils finissaient dans le vide et le moteur de J1 n'avait pas de prise, dans une version annoncée comme vérifiée. | La relecture ne suivait pas chaque fil jusqu'au bout. | Étape 5 de la relecture, à l'œil |
