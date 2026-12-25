# Ossature allégée, vis reprises

Version du 25 décembre 2026, dans l’artifact 3D Builds « Nano S ». La coque du socle reste masquée, les plans du site restent gelés.
Un agent par partie du corps, puis deux contradicteurs : un imprimeur et un monteur. **Rien n’est imprimé, rien n’est pesé.**

![Avant et après](avant-apres.jpg)

![Vue de dos](avant-apres-dos.jpg)

## Masses

Trancheur Bambu Studio, réglages de chaque fiche. En grammes, pièces imprimées seules, sans supports.

| Pièce | Avant | Après |
|---|---:|---:|
| S1, pièce 1 | 369 | 286 |
| S1, pièce 2 | 230 | 169 |
| S1, pièce 3 | 229 | 168 |
| S1, pièce 4, le talon | 306 | 231 |
| S2, pièce 1 | 533 | 409 |
| S2, pièce 2 | 232 | 168 |
| S3, pièce 1 | 422 | 323 |
| S3, pièce 2 | non allégée | 258 |
| Bras, deux moitiés | 261 | 237 |
| Avant-bras, deux moitiés | 161 | 139 |
| Poignet et paume | 97 | 77 |
| Cassettes avant et arrière | 554 | 486 |

La pièce 2 de S3 garde sa matière : elle porte J3. Son ancienne fiche disait 284 g parce qu’elle était tranchée debout. Couchée, comme il faut l’imprimer, elle fait 258 g.

Les quatre pièces de S1 perdent 280 g. S2 en perd 188.

## Vis

L’audit suit l’axe de chaque vis et regarde ce qu’elle traverse (`source/audit_vis.py`).

- **Platine de J2** · Deux vis sur trois étaient dans le vide : la platine tenait par une seule. Les trois ont maintenant un bossage et un écrou.
- **J3** · Quatre M3 × 6 et des écrous minces à l’embase, trois M2 × 6 au capot.
- **Couvercles du bras et de l’avant-bras** · Une M2 et des crans chacun.
- **Prise du pied** · Encliquetée dans la fenêtre de l’équerre, sans vis : une lame souple de 26 mm, un crochet de 1,4 mm, un rail qui l’empêche de glisser.
- **Entre J2 et S3** · Un trou de 13 mm laisse passer le tournevis.
- **Écrous de S3** · Ils se pressent par l’intérieur, dans un logement à six pans.
- **Prise de charge** · Son poteau est fondu dans le support avant gauche. Une pièce de moins.

Le contrôle signale encore 19 vis sur 80. Toutes ont été relues : têtes dans une poche ouverte, axes dans le talon creux, bouts qui dépassent d’un écrou.

## Câbles

- La goulotte de S est ouverte d’un bout à l’autre, avec une encoche pour le pouce et l’index sur chaque pièce de S1.
- Le talon est creux et ouvert au bout. Les prises de J1 et J2 sortent de côté.
- S3 a deux fentes pour une attache, sous la première fenêtre de la goulotte.
- La prise de charge a de la place derrière elle pour ses cosses.
- Le tiroir du calculateur repose sur deux pieds. Il ne tenait que par son velcro.
- Le fil moteur de J2 traversait le bossage d’une vis. Il passe à côté.
- Les fils du bras sont sous les couvercles. Il en reste 12 mm visibles près du tambour J3 et 9 mm près de J4.

## Contrôles

| Contrôle | Résultat |
|---|---|
| Collisions, S déplié et plié | aucune nouvelle ; total 10 407 → 10 075 mm³ et 10 726 → 10 384 mm³ |
| Course complète de J1 à J7 | aucune nouvelle ; deux anciennes disparues |
| Scénario « Se déployer » | passe, après avoir calé sur J3 : la pièce 2 de S3 accrochait le bras de 0,07 mm³ |
| Une seule pièce par fichier | oui, sauf les paires voulues |
| Hauteur d’impression | 251 mm au plus |
| Marge à l’arrêt, 20 mm demandés | 22,0 → 23,5 mm |
| Marge au freinage, 10 mm demandés | **8,9** → 11,1 mm |
| Le même freinage, pièces imprimées 15 % plus lourdes | **8,3 mm, échec** : l’équilibre dépendra de la pesée |
| J1, couple nominal | 109 % → **104 %, trop** |
| J5, couple nominal | 63 % avec le STS3250 dessiné dans la 3D ; 101 % avec l’ancien servo, que le banc prend par défaut |

Une paire monte, `moteur_j4` avec ses vis (42 → 62 mm³) : fausse alerte, le palonnier du modèle ne tourne pas avec les vis.

Les masses des moyeux en aluminium étaient à 1 g dans les fiches. Elles viennent maintenant du volume : 209 g chacun. C’est ce qui fait passer J1 au-dessus de son couple.

## Ce qui reste ouvert

- **La résistance n’est pas recalculée.** Une section ajourée perd l’essentiel de sa raideur en torsion : jusqu’à 90 % sur les pièces 2 et 3 de S1 et la pièce 1 de S2 et de S3. Avant de tout imprimer : une pièce 2 de S1, tordue à la main puis chargée. Faire relire par quelqu’un du métier avant de porter une charge près d’une personne.
- **J1 à 104 %.** L’écart est plus grand que celui accepté, parce que l’aluminium est maintenant compté. À poids réel, la version d’avant faisait 109 %. J5 et la charge bras tendu passent avec le STS3250 : 63 % et 0,66 kg. Le levier suivant est l’aluminium des moyeux, pas le plastique.
- **La pièce 2 de S3 reste à un facteur 1,0 pour 2 visés.** Ne pas l’imprimer pour porter.
- L’ancien essai de l’épaule, `test_shoulder`, et trois essais du socle datent d’avant cette version. Ils n’ont pas été refaits.
- Fils qui s’arrêtent avant leur prise : moteurs de roues, hub USB, caméra de S3, centrale inertielle, une sonde. J6 n’a pas de dérivation. Aucun fil n’arrive à la prise de charge.
- Main repliée, un fil de J6 entre dans le poignet.
- Deux arêtes à ébavurer sous des fils mobiles : S2 pièce 1 et le capot de J3.
- L’USB de J2 frotte un arceau du tiroir de la tête (2 mm³).
- Moins de 15 mm pour les doigts autour des prises des moteurs du bras. Les prises des roues arrière sont difficiles à atteindre.
- Le moteur J4 n’est tenu par aucune vis.
- Le poignet n’a que 11 mm de matière coupée à l’anneau de J5 : à reprendre avec la pince.

## Les dix étapes de relecture

| Étape | Résultat |
|---|---|
| 1. Intention | passée : axes, longueurs, courses et encombrement inchangés |
| 2. Simplicité | passée : une pièce en moins |
| 3. Pièces imprimables | passée au trancheur, sauf la pièce 2 de S3 et la pièce 1 de S2 qui demandent des supports |
| 4. Montage | vis et moteurs passés. Non mesuré au doigt |
| 5. Câblage | **échec** : fils trop courts, J6 sans dérivation, moins de 15 mm autour des prises du bras |
| 6. Mouvement | aucune collision nouvelle. **Échec** pour les 3 mm d’écart : le doigt passe à 1,7 mm de S1, comme avant |
| 7. Physique | équilibre et J5 passés, **échec** pour J1 |
| 8. Solidité | non faite, comme demandé |
| 9. Non-régression | sans objet pour les plans du site, gelés. Le bilan de santé signale J1 ; il notait aussi J5 et la charge avec l’ancien servo |
| 10. Preuve | impossible sans impression |

## À l’impression

- Couvercles du bras et de l’avant-bras : deux pièces par fichier, « Séparer en objets », puis debout avec bordure.
- Pièce 2 de S3 : couchée sur la joue du moteur, avec supports.
- Pièce 1 de S2 : debout, 241 mm, avec supports.
- Moitiés du bras : debout. Les couches sont alors en travers de la flexion, à valider sur la première pièce.

## Nomenclature à changer avant le prochain push

M4 × 40 pour le bras, M4 × 30 pour l’avant-bras, deux M4 × 40 et une M4 × 25 pour la platine de J2, M3 × 6 pour le capot de J4, trois M2 × 6 pour le capot de J3 au lieu de trois M3 × 8, quatre M3 × 6 et leurs écrous minces pour l’embase de J3, M2 × 8 pour les couvercles du bras.
