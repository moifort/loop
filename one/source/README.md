# One, the home page

`one/` stands on its own: it only links to `nano/caracteristiques/` for the technical page, and shares no file with `nano/`.

- `index.html`, `one.css`, `one.js`: the page. No build step.
- The film is drawn live by `one.js`, on one clock (`t`, 19 s). One keeps one single gesture, from the floor to the sink, and stays in the middle of the picture. `COUPES` holds the seconds at which the picture cuts from one room to the next (the first room comes up through the floor instead, `montent`), `CAM` the camera, `P.x` how One rolls: one even speed from the word to the sink. It takes the ball on the way, the hand goes back along One while the fingers close (`SUIT`). In `index.html`, `data-plan` ties a word to its room, `data-de` / `data-a` time the others.
- `robot.json`, `robot.bin`, `attente.webp`, `vendor/three.js`: copies of Nano's files (how they are made: `nano/source/README.md`).
- After the film, `s` goes from 0 to 1 as soon as the first screen starts to go up with the page, in `DUREE` seconds, or less when the page goes faster (`VITE` at the shortest, also the pace of the arrow and of « En savoir plus »), so that One is on its charger before it goes out of sight (`Y_GARE`): the room goes down through the floor, One folds itself up along the film's own path played backwards (`repli`) and rolls onto its charger straight ahead (`GARE`, `ici`). Back at the top, it plays backwards. It works from any second of the film. `ONE.vaS(.5)` shows it halfway.
- `station.bin`: the charger, copy of Nano's file (made by `nano/source/station.py`).
- `film.bin`: the five things and the five rooms. `python source/film/decors.py out/`, then copy `out/film.bin` here.
- `images/`: the pictures of the cards, all taken with the page's own robot, in its own studio (page served on port 8766).
  - `source/cartes/`: the rooms and the tools (`decors.py`, run by `python source/film/decors.py out/ --cartes`, `--seul=wc,brosse` for some of them) and the studio that puts One in them (`node source/cartes/images.mjs out/cartes.bin images`, add `vitres,garde` for some of them). `CARTES`, in `images.mjs`, says where the hand is, what it holds and where the picture is taken from. The technical cards come from there too: seen through (`filtre`), flat (`plat`), as points (`POINTS`), on the charger (`charge`).
  - `node source/film/images.mjs images`: the two cards taken from the film itself, toys and shoes.
  - The measures on « Compact, mais grand » are drawn in `index.html` (`.cotes`), at the places `images.mjs` prints (`mires`).
- « Précommander » opens a panel, there is no shop yet. Put the real address in place of `#precommande` in the two links of `index.html`.
- `inter.woff2`: Inter (SIL Open Font License), for the devices that do not have San Francisco.

`window.ONE.va(12.5)` shows the film at a given second, `ONE.joue(12.5)` plays it from there.

A change to the arm's path is checked twice: against the sets, and against the robot itself on the CAD. The wrist (`j5`) stays under 100 degrees.
