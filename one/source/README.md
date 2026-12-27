# One, the home page

`one/` stands on its own: it only links to `nano/caracteristiques/` for the technical page, and shares no file with `nano/`.

- `index.html`, `one.css`, `one.js`: the page. No build step.
- The film is drawn live by `one.js`, on one clock (`t`, 19 s). One keeps one single gesture, from the floor to the sink, and stays in the middle of the picture. `COUPES` holds the seconds at which the picture cuts from one room to the next (the first room comes up through the floor instead, `montent`), `CAM` the camera, `P.x` how One rolls: one even speed from the word to the sink. It takes the ball on the way, the hand goes back along One while the fingers close (`SUIT`). In `index.html`, `data-plan` ties a word to its room, `data-de` / `data-a` time the others.
- `robot.json`, `robot.bin`, `attente.webp`, `vendor/three.js`: copies of Nano's files (how they are made: `nano/source/README.md`).
- After the film, `s` goes from 0 to 1 with the scroll: One sets off once the page has gone up by `DEBUT`, rolls onto its charger when it has gone up by `Y_GARE`, no sooner, then charges by itself. It stops and goes back with the page, and never moves faster than `VITE`: the room goes down through the floor, One folds itself up along the film's own path played backwards (`repli`) and rolls onto its charger straight ahead (`GARE`, `ici`). It works from any second of the film. `ONE.vaS(.5)` shows it halfway.
- `station.bin`: the charger, copy of Nano's file (made by `nano/source/station.py`).
- `film.bin`: the five things and the five rooms. `python source/film/decors.py out/`, then copy `out/film.bin` here.
- `cartes.js`: the cards at home. Under the mouse, each plays its own scene, drawn live on the film's own canvas (the robot is loaded once), in a corner of it, then copied onto the card. With no mouse, or when the visitor asks for less motion, the pictures stay still and none of this is loaded.
  - A scene is a function of `u`: 0 is the picture, 1 the end. `CARTES` says for each how long it takes (`s`), where the hand goes (`geste`), what it holds (`outil`), what else moves (`plus`) and where it is seen from (`vue`). `chaussures` is taken from the film itself (`film`). In `jouets` One stays where it is, folded: its arm takes a toy from the floor and puts it at the bottom of the basket (`range`).
  - The mouse starts the scene when it comes in. It plays once and stays at its end. When the mouse leaves, the picture comes back.
  - `cartes/`: the rooms and the tools, one file each, made by `python source/film/decors.py cartes --cartes` (`--seul=wc,brosse` for some of them) from `source/cartes/decors.py`. Fetched when the section comes near.
- `images/`: the pictures of the cards, that is each scene at `u` = 0: `node source/cartes/images.mjs images` (add `vitres,garde` for some of them, then `.4` for another moment). To be made again when a scene changes: the picture gives way to the live scene without a jump.
  - The measures on « Compact, mais grand » are drawn in `index.html` (`.cotes`), in the units of the picture (1424 × 760).
- « Précommander » opens a panel, there is no shop yet. Put the real address in place of `#precommande` in the two links of `index.html`.
- `inter.woff2`: Inter (SIL Open Font License), for the devices that do not have San Francisco.

`window.ONE.va(12.5)` shows the film at a given second, `ONE.joue(12.5)` plays it from there.

A change to the arm's path is checked twice: against the sets, and against the robot itself on the CAD. The wrist (`j5`) stays under 100 degrees.
