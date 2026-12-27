# One, the home page

`one/` stands on its own: it only links to `nano/caracteristiques/` for the technical page, and shares no file with `nano/`.

- `index.html`, `one.css`, `one.js`: the page. No build step.
- The film is drawn live by `one.js`, on one clock (`t`, 19 s). One keeps one single gesture, from the floor to the sink, and stays in the middle of the picture. `COUPES` holds the seconds at which the picture cuts from one room to the next (the first room comes up through the floor instead, `montent`), `CAM` the camera, `P.x` how One rolls: one even speed from the word to the sink. It takes the ball on the way, the hand goes back along One while the fingers close (`SUIT`). In `index.html`, `data-plan` ties a word to its room, `data-de` / `data-a` time the others.
- `robot.json`, `robot.bin`, `attente.webp`, `vendor/three.js`: copies of Nano's files (how they are made: `nano/source/README.md`).
- After the film, `s` goes from 0 to 1 with the scroll: One sets off once the page has gone up by `DEBUT`, rolls onto its charger when it has gone up by `Y_GARE`, no sooner, then charges by itself. It stops and goes back with the page, and never moves faster than `VITE`: the room goes down through the floor, One folds itself up along the film's own path played backwards (`repli`) and rolls onto its charger straight ahead (`GARE`, `ici`). It works from any second of the film. `ONE.vaS(.5)` shows it halfway.
- `station.bin`: the charger, copy of Nano's file (made by `nano/source/station.py`).
- `film.bin`: the five things and the five rooms. `python source/film/decors.py out/`, then copy `out/film.bin` here.
- `galerie.js`: the first cards at home, one at a time, as on Apple's product pages. The card in the middle plays its scene (`s` in `cartes.js`), and as soon as the gesture is over (0.3 s, `REPOS`) the next one comes; after the last, the first again. Its dot fills up meanwhile (`remplit` in `one.css`). Dots, edges of the neighbours, arrow keys and finger all lead to a card, the button stops and starts, and it waits as long as less than half of it is in sight. To take a card away, remove its `<li>`: the dots follow. When the visitor asks for less motion, nothing moves alone.
- `cartes.js`: the scenes of the cards, those of the gallery, those of the bento and those of the technical grid. They are drawn live on the film's own canvas (the robot is loaded once), in a corner of it, then copied onto the card. Only the part of the picture that the card shows is drawn. When the visitor asks for less motion, the pictures stay still and none of this is loaded.
  - A scene is a function of `u`: 0 is the picture, 1 the end. Some start earlier, at `de` = -1, and their picture is that one. `CARTES` says for each how long it takes (`s`), where the hand goes (`geste`), what it holds (`outil`), what else moves (`plus`) and where it is seen from (`vue`; `dx` moves everything to the right, to leave the words their corner). `base` puts One somewhere else, turned another way. In `jouets` One stays where it is, folded: its arm takes a toy from the floor and puts it at the bottom of the basket (`range`).
  - `lave_vaisselle` and `linge` repeat the gestures of the bench's simulator (`robot/nano-s.html`, « Remplir le lave-vaisselle » and « Vider la machine à laver ») at the same distances: where J2 stands, how far it turns, how J1 tilts the S (`charge`, `vide`, `penche`).
  - The round cloth of `tables` and `vitres` (`tampon`) is held by a magnet in the palm, between the fingers, and turns on a ball: it stays flat on what it wipes (`lacet` is its way). The camera of the hand is behind it, so One does not see through it while it wipes.
  - `garde`: the arcs start from the beep of the detector (`BIP`), the cone from the camera in the hand.
  - In the bento and the grid, the mouse starts the scene when it comes in. It plays once and stays at its end. When the mouse leaves, the picture comes back.
  - `cartes/`: the rooms and the tools, one file each, made by `python source/film/decors.py cartes --cartes` (`--seul=vitre,lingette` for some of them) from `source/cartes/decors.py`. Fetched when the section comes near.
- `images/`: the pictures of the cards, that is where each scene starts: `node source/cartes/images.mjs images` (add `vitres,garde` for some of them, then `.4` for another moment). To be made again when a scene changes: the picture gives way to the live scene without a jump. On a narrow screen the words go above, and `--x` in `index.html` says which part of the picture is kept.
  - The measures on « Compact, mais grand » are drawn in `index.html` (`.cotes`), in the units of the picture (1424 × 760).
- « Précommander » opens a panel, there is no shop yet. Put the real address in place of `#precommande` in the two links of `index.html`.
- `inter.woff2`: Inter (SIL Open Font License), for the devices that do not have San Francisco.

`window.ONE.va(12.5)` shows the film at a given second, `ONE.joue(12.5)` plays it from there.

A change to the arm's path is checked twice: against the sets, and against the robot itself on the CAD. The wrist (`j5`) stays under 100 degrees.
