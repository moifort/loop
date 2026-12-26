# Nano, du Mac neuf au premier objet pris

**Trois règles.**
1. Une main reste près de l'arrêt d'urgence.
2. **L'arrêt d'urgence coupe tout : le bras tombe, et le S avec lui si le bras est sur le côté** (122° en 3 s, calculé). Soutiens-les avant d'appuyer, sauf danger. Pour finir une séance, on quitte avec `x` : Nano se replie, puis on coupe.
3. Personne ne met les doigts dans le S quand Nano a du courant. S'il rencontre un bras en se levant ou en se pliant, il pousse encore jusqu'à 68 N pendant une demi-seconde, puis recule ; contre un objet dur, 200 N un instant (calculé, à 10 cm de l'axe, jamais mesuré ; plus près de l'axe, c'est davantage).

Tout ce qu'il faut faire est écrit à l'écran, une ligne à la fois : ici, il n'y a que l'ordre des commandes. Les essais **E2, E3, E9, E10 et E11** sont décrits dans le plan d'essais (`../6-essais/PLAN.md`), le câblage dans `../3-cablage/MISE-EN-ROUTE.md`, le montage dans `../4-montage/NOTICE.md`.

## 1. Apprendre sans robot (15 minutes, sur le Mac)

Copie le dossier `5-logiciel` entier dans ton dossier personnel, ouvre un terminal, puis :

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh     # ouvre ensuite un nouveau terminal
cd ~/5-logiciel/nano_s && uv sync --extra ordinateur
source .venv/bin/activate                           # à refaire dans chaque nouveau terminal
nano-check --virtuel
nano-calibrer --virtuel
nano-s --virtuel
```

Un faux Nano passe par les étapes du vrai, dans l'ordre du vrai : regarder, calibrer, puis arrêt d'urgence, lever, pilotage, pli. L'écran dit ce que tu verrais (« Tu vois : le bras descend »), et tu réponds. Fais les trois une fois en entier. Mac et Linux seulement, pas Windows.

## 2. Essayer les premiers moteurs, avant d'acheter les autres

- **E2**, le moteur est-il celui des calculs ? Servo seul dans un étau : `nano-essai-servo st3200`, puis `nano-essai-servo sts3215`. S'il finit par un ✗ : garde ce servo, ne commande pas les autres, et envoie le fichier dont l'écran donne le nom.
- **E3**, tient-il le poids sans cuire ? Avec le levier imprimé : `nano-essai-levier tenir --kg 1.75 --minutes 30`. La commande finit par **OUI** ou **NON**. Si elle demande d'écrire un nombre dans `COURANT_LU`, fais-le avant de monter ce moteur.

## 3. Préparer le Raspberry Pi (20 minutes de gestes, plus le téléchargement)

**Regrave la carte microSD, même si elle est vendue « système déjà posé »** : celle-là ne connaît ni ton Wi-Fi ni SSH. Il faut un lecteur microSD. Avec Raspberry Pi Imager : système 64 bits, nom `nano`, utilisateur `nano`, ton Wi-Fi, SSH activé. Puis, depuis le Mac :

```bash
rsync -a --exclude .venv ~/5-logiciel/nano_s nano@nano.local:
ssh nano@nano.local
cd nano_s && ./installe.sh                          # il redémarre à la fin
```

`installe.sh` télécharge environ 450 Mo (calculé d'après la liste des paquets, jamais essayé sur un Pi) : cinq minutes à 12 Mbit/s, sans rien afficher par moments. Il pose aussi la garde des roues, un petit service qui leur coupe le courant si le programme meurt ou se fige. Un Raspberry Pi 5 de 4 Go suffit.

Recopier `nano_s` une seconde fois efface les réglages écrits dans `config.py` sur le Pi : ajoute alors `--exclude config.py` à la ligne `rsync`.

Les commandes `nano-…` marchent ensuite partout sur le Pi. `nano` tout court y reste l'éditeur de texte : pour changer un réglage, `nano nano_s/nano_s/config.py`.

**E9**, l'ordinateur et les caméras : `nano-s --virtuel --reseau` sur le Pi filme avec les vraies caméras et un faux robot. Chaque coupure s'écrit avec son heure. Pour finir, `x` puis Entrée : l'écran compte pour chaque caméra, par exemple « 2 h 00, 0 coupure, 29,8 images/s ».

## 4. Les moteurs, avant et pendant le montage

**Tout ceci se tape sur le Mac**, avec la carte du banc en USB et l'alimentation 12 V : pas de Pi, pas de bouton, pas de calibration.

**Un numéro chacun** (30 minutes) : `nano-ids`, un seul moteur branché à la fois, une étiquette collée aussitôt. J1 à J7, puis les quatre roues. Elle lit le modèle des ST-3200 : note-le sur la boîte, les quatre doivent dire pareil.

**Regarder** : `nano-check --banc` compte les moteurs branchés, sans rien bouger. Avec des noms, elle dit lequel manque.

```
$ nano-check --banc roue_avg roue_avd
✓ la roue avant gauche, numéro 8 : 12,2 V, 25 °C
✓ la roue avant droite, numéro 9 : 12,2 V, 25 °C
2 moteurs vus sur 2 attendus.
```

**Bouger un moteur seul** : `nano-bouge j4`, 15° de chaque côté, avec un arrêt net au milieu. Plusieurs à la suite : `nano-bouge j4 j5 j6 j7`. Plus vite : `nano-bouge j4 --allure 0.45`, 0.6 au plus. Jamais sur Nano monté : elle ne voit pas le reste du robot. Un axe déjà calibré est refusé.

```
$ nano-bouge j4
J4 (coude) : il va tourner de 15° dans chaque sens. Tiens ce qu’il porte sans le freiner, dégage autour, puis Entrée :
✓ J4 (coude), 15° dans chaque sens, arrêts nets : 12,2 V (moins de 14) et 1,3 A (4,0 au plus)
  Il va se relâcher : soutiens ce qu’il porte, puis Entrée :
```

**Une fois le Pi dans le socle**, sur le Pi :

- `nano-check` : bras pas encore branché, elle dit « aucun moteur du bras vu → normal tant que le bras n’est pas branché », une seule ligne « Nano n’est pas encore calibré », et finit par « 4 moteurs vus sur 11 attendus. »
- `nano-bouge roues` : roues en l'air, les quatre avancent 3 secondes, s'arrêtent net, reculent.
- **E10**, tout le câblage sur la table : `nano-check --table`. Les moteurs, libres, tournent pendant 10 000 lectures ; dix ratées au plus.
- **E11**, le socle seul, au sol : `nano-bouge roues --commande clavier`. Flèches pour avancer, reculer, tourner ; `v` et `b` pour glisser ; espace pour arrêter ; `x` pour finir. Les quatre roues ne prennent jamais plus de 3,8 A à elles toutes. Chaque seconde, l'écran donne le courant de chacune, et à la fin le plus fort : c'est lui qu'on note pour la barre de seuil. **Les pauses se font toutes seules** : 90 secondes de route, puis 3 min 30 d'arrêt, avec le temps qui reste et la température à l'écran. Ensuite, lâche tout et reprends. Ne quitte pas pour y échapper : la commande ne se souvient pas de la chaleur.

## 5. Nano monté : regarder, puis calibrer (40 minutes, à deux)

Batterie pleine, Nano debout, tiges de 4 mm dans J1 et J2, bras soutenu, roues sur une cale.

```bash
nano-check                   # rien ne bouge. Une ligne par défaut, et quoi faire
nano-calibrer
```

La première finit par « 11 moteurs vus sur 11 attendus. » ; « Nano n’est pas encore calibré » est normal à ce moment.

Pour chaque axe : pose-le sur son repère (tige de 4 mm à J1 et J2, clé de 2,5 mm de J3 à J6), Entrée, retire la tige ou la clé, écarte les mains. L'axe bouge de 5° et la commande demande dans quel sens. **Regarde vraiment avant de répondre.** Puis elle relâche l'axe et te fait recommencer : les deux fois doivent tomber à 0,2° près, sinon elle refuse. Un seul axe : `nano-calibrer j5`. Après la seconde fois, l'écran demande de **montrer la tige ou la clé** : pose-la sur la table, jamais dans le trou.

**Arrêtée en route** (Ctrl-C, câble débranché) : **remets les deux tiges de 4 mm en J1 et J2**, soutiens le S et le bras, enfonce l'arrêt d'urgence, relance `nano-calibrer`. Un trou ne tombe pas en face ? Enfonce d'abord, S soutenu, puis mets la tige. Elle remet le couple aux axes déjà finis et reprend au premier qui manque. Laisse les tiges : `nano-s` dira quand les ôter.

Ensuite `nano-s` : elle redemande les deux tiges et la clé avant tout mouvement. Puis `x` : Nano se plie pour la première fois, à mi-vitesse. Une cale de 3 mm doit passer partout. Puis `nano-calibrer --verifier` : il se pose sur ses six repères, tend le bras, et te demande une hauteur au mètre.

## 6. Le premier objet, sur une table

`nano-s` : l'arrêt d'urgence est essayé, tu dis s'il est replié ou debout, Nano se lève en 40 secondes, tu le conduis au clavier. **Lâche la touche, il s'arrête.** Espace arrête tout, Entrée reprend, `x` replie et finit.

1. Un gobelet ou une boîte, de 30 à 75 mm de large, 500 g au plus, au bord de la table.
2. Ouvre la pince (`o`). Amène la **mâchoire fixe à un doigt de l'objet, 12 mm** : c'est l'autre mâchoire qui vient le chercher.
3. Ferme (`l`) jusqu'à ce qu'elle bute. Elle serre, puis se relâche un peu toute seule : c'est normal.
4. Lève (`r`), pose (`f`), ouvre (`o`).

**Au sol**, il faut `nano-s --sol` : le S reste couché, le bras sort par la gauche. Debout, la main s'arrête à 37 cm du sol. **Par le dessus, 65 mm de large au plus** ; plus gros, pose l'objet d'abord sur une table.

**Les roues** tournent 90 secondes d'affilée au plus, puis 30 % du temps : elles chauffent. Nano affiche dans combien de temps elles repartent. Avance plutôt que de glisser de côté.

## 7. À la manette, et enregistrer

**La manette** tient tout Nano dans deux mains : stick gauche la base (bouton du bas, A ou croix, tenu : glisser de côté), stick droit épaule et coude, croix directionnelle poignet et rotation du bras, les deux boutons du dessus tournent la main, les deux gâchettes la pince. Bouton de droite, B ou rond : **tout arrêter**. Start ou Options : reprendre. Lâche tout, Nano s'arrête.

| Manette | Branchée au Mac | Branchée au Pi |
|---|---|---|
| PlayStation 5, DualSense | par son câble USB-C, ou en Bluetooth | par son câble |
| Xbox Series | **en Bluetooth seulement** : par câble, le Mac ne la reconnaît pas | par son câble |

C'est ce que dit la bibliothèque qui lit les manettes ; aucune vraie n'a encore été branchée à Nano. Essaie-la dès qu'elle arrive, sans robot : `nano-s --virtuel --commande manette`. « Aucune manette connue » : rebranche-la, puis relance la commande. `nano-s` la cherche avant de lever Nano. Perdue en marche : tout s'arrête, le bras tient ; rebranche-la, puis Start.

- **Depuis le Mac**, la manette branchée au Mac : `nano-s --reseau` sur le Pi, puis `nano-s --distant nano.local --commande manette` sur le Mac. Sans `--commande`, c'est le clavier. Branchée au Pi : `nano-s --commande manette`.
- Wi-Fi perdu : les roues s'arrêtent, le bras tient. Le premier ordinateur garde la main : un second est refusé, son programme s'arrête, et le terminal de Nano le dit. Un second terminal du même Mac, lui, s'ouvre, mais prévient que ses touches ne font rien.

**Enregistrer avec LeRobot.** Relance d'abord `nano-s --reseau` sur le Pi, à chaque série : Nano part de sa pose de départ, sinon il refuse. Puis, sur le Mac :

```bash
lerobot-record --robot.type=lekiwi_client --robot.remote_ip=nano.local \
  --robot.cameras='{main: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}, front: {type: opencv, index_or_path: 1, width: 640, height: 480, fps: 30}}' \
  --teleop.type=nano_s_commande \
  --dataset.repo_id=maison/verre --dataset.no_stamp=true --dataset.single_task="Prends le verre" \
  --dataset.num_episodes=10 --dataset.episode_time_s=30 --dataset.reset_time_s=15 --dataset.push_to_hub=false
```

- **Durée** : dix épisodes de 30 secondes, 15 secondes entre deux pour remettre le verre : 7 minutes 15.
- **Touches**, dans le terminal (mais le Mac les lit parfois dans toutes les fenêtres : n'écris nulle part ailleurs pendant une prise) : flèche droite, épisode fini, au suivant. Flèche gauche, raté, on le refait. Échap, on s'arrête là, le reste est gardé. (`n`, `r` et `q` font pareil.)
- **Où** : sur le Mac, dans `~/.cache/huggingface/lerobot/maison/verre`. Rien ne part sur Internet. Une autre série : un autre nom à la place de `verre`, ou `--resume=true` en plus pour continuer celle-ci.

**Le revoir** : les images et les courbes du premier épisode, dans une fenêtre.

```bash
lerobot-dataset-viz --repo-id maison/verre --episode-index 0
```

**Le rejouer** : Nano refait les gestes. Relance d'abord `nano-s --reseau`, dégage autour, une main sur l'arrêt.

```bash
lerobot-replay --robot.type=lekiwi_client --robot.remote_ip=nano.local --dataset.repo_id=maison/verre --dataset.episode=0
```

Nano va à la vitesse de l'enregistrement, sans dépasser ses limites habituelles. LeRobot ne sait pas ralentir : son option `--dataset.fps` ne change rien.

Le premier épisode seulement : les suivants partent de là où finit le précédent, et Nano refuse un départ à plus de 15° de sa pose.

**Avec un bras maître SO-101, en option** : il se construit à part et se calibre une fois par LeRobot sous le nom `leader`. À la place de `--teleop.type=nano_s_commande`, écris `--teleop.type=composite --teleop.arm.type=nano_s_commande --teleop.arm.source=leader --teleop.base.type=keyboard --teleop.mapping.type=keyboard --teleop.mapping.layout=azerty` : le bras suit le tien, les roues sont au clavier (`z` `s` avancer, reculer, `q` `d` glisser, `w` `x` tourner), et macOS demande une fois d'autoriser le terminal dans Réglages, Confidentialité, Surveillance de l'entrée. Sans enregistrer : `nano-s --commande leader`.

Essayé avec **LeRobot 0.7.1**, la version que `uv sync` installe : ne la change pas. Au sol : `nano-s --reseau --sol` sur le Pi, et `--teleop.sol=true` dans la ligne.

## Tous les jours, tous les mois

- **Transporter, charger, ranger : toujours replié.** Sous 10,8 V au repos, Nano ne se lève plus : charge-le.
- Ne laisse pas Nano debout sans personne : ses moteurs tiennent le bras, une coupure le fait tomber.
- **Une fois par mois : `nano-calibrer --verifier`.** Le plastique plie lentement : 2 à 4 mm de plus en six mois (estimé). La commande dit quel zéro refaire et quel nombre écrire dans `config.py`.
- La vitesse est bridée de moitié : `ALLURE = 0.5` dans `config.py`. Laisse-la ainsi les deux premières semaines.
- **Couple plafonné, même en mouvement : 24 N·m à J1, 20 à J2 et à J3, 7,2 à J4, 1,5 à J6.** Au-delà, un axe qui se bloque net casse le plastique. Nano va donc plus lentement quand l'effort monte, et il refuse de tendre le bras là où J1 porterait plus de 24 N·m avec 500 g. **Ces plafonds sont calculés d'après la fiche du moteur : personne ne les a mesurés.** À la fin de l'essai E3 (`../6-essais/PLAN.md`), `nano-essai-levier tenir` pèse le couple réel et dit s'il faut écrire un autre nombre dans `config.py`. Avant, ne bloque jamais le bras à la main.

## Si ça ne marche pas

Une seule commande cherche les pannes : `nano-check`. Chaque ligne finit par ce qu'il faut faire.

| Nano dit | Ce qui se passe |
|---|---|
| ne sait plus à quel tour est chaque axe | normal après une coupure. Deux réponses : replié, ou debout avec le bras rangé. Sinon, replie-le à la main comme l'écran le dit |
| n'est pas dans cette pose | les moteurs lisent autre chose que ta réponse. Regarde l'axe nommé, ou replie Nano à la main |
| a buté sur quelque chose | il s'est arrêté et a reculé de quelques degrés. Dégage, Entrée, il continue. Rien ne gênait ? `nano-calibrer --verifier` dit quel réglage est trop serré |
| la garde des roues ne tourne pas | sur le Pi : `systemctl status nano-garde`, puis relance `./installe.sh` |
| un autre ordinateur veut piloter Nano | le second a été refusé. LeRobot, lui, dit `Timeout waiting for LeKiwi Host` |
| l'arrêt d'urgence est lu enfoncé, mais les moteurs ont encore du courant | un de ses deux fils a sauté, ou le relais est collé. Roues coupées, bras tenu. **Relais collé : une personne tient le bras et le S, l'autre tire F1 vers l'arrière. Il n'y a plus de frein, tout tombe d'un coup.** |
| les roues n'ont plus de courant, le bras marche | leur relais ne se ferme que bouton enfoncé, sinon il collerait. Le plus simple : `x`, puis relance |
| la carte USB des roues a disparu | les roues ont déjà perdu leur courant. Rebranche, Entrée, `x`, relance |
| n'arrive plus à suivre | quelque chose bloque, ou l'objet pèse plus de 500 g |
| le bras va trop loin | S couché ou penché, bras tendu : J1 porterait trop. Plie le coude |
| ralentit, ou se repose | trop chaud, dès 50 °C. Pose l'objet ; à 60 °C, replie-le dix minutes |
| a perdu le courant un instant | sa prise bouge : renfonce-la, Entrée |
| un autre programme pilote déjà Nano | un autre terminal est ouvert sur le Pi : va dedans, tape `x`, il replie Nano |
| un autre programme de cet ordinateur conduit déjà Nano | deux terminaux du Mac pilotent à la fois : ferme le premier avec `x`, relance le second |
| cette commande se tape sur le Raspberry Pi | tu es sur le Mac : `ssh nano@nano.local`, puis la même ligne |
| batterie vide | soutiens le S et le bras, enfonce l'arrêt d'urgence, replie Nano à la main, mets-le en charge |
| n'est plus protégé contre la surintensité ou la surcharge | un moteur a perdu ce réglage : ses fils ne sont plus protégés. Branche-le seul, puis `nano-ids j3` (son nom) : elle le remet |
| fais de la place sur la carte | la carte du Pi est pleine : `rm -r ~/.cache/uv`. Nano peut encore se replier |
| ce dossier n'existe pas, commande inconnue | sur le Mac : `cd ~/5-logiciel/nano_s && source .venv/bin/activate` |
