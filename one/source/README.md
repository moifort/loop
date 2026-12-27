# One, the home page

`one/` stands on its own: it only links to `nano/caracteristiques/` for the technical page, and shares no file with `nano/`.

- `index.html`, `one.css`, `one.js`: the page. No build step.
- The film is drawn live by `one.js`, on one clock (`t`, 24 s). `MUES` holds the seconds at which the thing in the hand changes, `CAM` the camera, and `data-de` / `data-a` in `index.html` the words.
- `robot.json`, `robot.bin`, `attente.webp`, `vendor/three.js`: copies of Nano's files (how they are made: `nano/source/README.md`).
- `film.bin`: the five things and the five sets. `python source/film/decors.py out/`, then copy `out/film.bin` here.
- `images/`: the pictures of the cards, taken from the film. `node source/film/images.mjs images`, page served on port 8766.
- `inter.woff2`: Inter (SIL Open Font License), for the devices that do not have San Francisco.

`window.ONE.va(12.5)` shows the film at a given second, `ONE.joue(12.5)` plays it from there.

A change to the arm's path is checked twice: against the sets, and against the robot itself on the CAD. The wrist (`j5`) stays under 100 degrees.
