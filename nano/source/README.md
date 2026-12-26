# Nano, the 3D site

Two pages share the robot (`nano.bin`, `nano.json`, `station.bin`), the opening, the scroll and `vendor/three.js`:

- `../index.html`, `accueil.css`, `accueil.js`: the home page, one day with Nano in a house. See the next section.
- `../caracteristiques/index.html`, `nano.css`, `nano.js`: the technical page. It lives one folder down with a `<base href="../">`, everything else is where it was. The rest of this file is about it.

No build step for either: edit the files.

## The home page

One shot again, but `t` is in **seconds**: `AUBE`, `MATIN`, `JEUX`, `VITRE`, `SOIR`, `NUIT`, `DEMAIN`, `FIN` in `accueil.js` are the starts of the chapters, the same numbers as `data-i` and `data-d` in `index.html`. The orange of the opening lifts off and becomes the sun, the house builds itself, and at 19 h the sun sets in Nano's hand.

- The house is modelled and lit by `maison/maison.py` (Blender 5.3 as a Python module). One mesh, `maison.bin`, whose vertices carry when and how they come in (`piv`, `del`, `POUSSE` in the shader). Six light maps in `../maison/`: the sky, the sun at 8, 11, 15 and 19 h, the lamp. `melange` adds them up into a single one, in the colours of the hour (`JOURNEE`, `P.jour`, `P.soleil`, `P.s0`...). The sun itself and its shadows are live; `abris` are the walls and the ceiling nobody sees, which stop it.
- The gestures are given in space: `tend(t0, t1, t => ({ r, z, f }))` says how far, how high and at what angle the hand is, `bras` finds the joints. `jalon` sets joints directly, `plie` plays the folding. The base goes anywhere (`P.x`, `P.y`, `P.cap`), its mecanum wheels follow (`ROULE`).
- After a change of a gesture, check two things over the whole day, every 0.1 s: no vertex of the robot inside the furniture, and the robot against itself on the CAD. Known limits: elbow `j4` above -131°, wrist `j5` below 113°, and `j2` 20° out before the folded arm opens.
- `ASTRE` places the sun in the picture, not in the room, so that it is where it must be on any screen. `CAM` works as on the technical page, `m` holds the other values of an upright screen.
- The sky is six CSS layers (`CIELS`), and `#voile` is the same sky again over the text's side.
- The window: `propre(p)` in the shader says what Nano has wiped; the same function dims the sun that comes through the dirty part.

```bash
python3.13 -m venv v && v/bin/pip install bpy numpy scipy pillow pyoidn
v/bin/python maison/maison.py out --bake      # model and light, about 10 minutes on a Mac (without --bake: the model only)
v/bin/python maison/cartes.py out ../maison   # noise off, light maps to webp, maison.bin
node maison/gestes.mjs ../maison              # the four pictures of the end part, taken from the page itself (served on port 8766)
```

## The technical page

One continuous WebGL shot driven by the scroll.

- `nano.js`: `P` holds the tracks (joints, base, colours), `CAM` the camera keys, `CHAINE` / `SUIT` / `BASE` the exploded view. Time `t` starts at a section's `data-i` and covers `data-d` units of it (1 by default); section 1 covers 1 to 4, with its only text at the end; before it, `COTES` draws the folded size (77, 65 and 27 cm, all at once) in the robot's own frame, while Nano comes and picks the orange up. `P.verre` is the height under which the shells turn to glass (the wiring chapter): `coupee` cuts them out of the first pass, `enVerre` draws them again as glass.
- `nano.bin` and `nano.json`: the robot itself, 356 shapes and 400 bodies, built from the CAD below (12-bit quantised positions, 16-bit indices, Meshopt + gzip; sensors and Raspberry Pi kept exact for wireframes and brain glow). `niveaux.mjs` adds two lighter index lists on the same vertices: 0.8 mm (165 000 triangles drawn instead of 503 000), used on phones when the difference is under a pixel, and 2.5 mm (44 000), used for every shadow. `dessine3` / `niveler` switch between them.
- `station.bin`: the charging station, fetched lazily after opening, from `robot/3d-builds/recharge/station/solides.npz` (`python station.py <solides.npz> ../station.bin`).
- « Conçu pour durer » (t 4 to 5.64): `P.e` opens the robot, every body slams home at once at `CLAQUE` (`ferme`), the wheels snap on one by one (`ROUE_T`, `claque`), the screws turn in along their own axis from the base up (`visse`, `axeVis`), all of it in the air: Nano rises as it opens (`enAir`, `HAUT`). Only once the last screw is in does it drop, in one block, at `LACHE`, and land with all its weight at `VERROU`, with the shockwave ring (`onde`), one kick of the camera (`choc`) and of the title (`ressort`). No jump before the fall, no rebound after it, and Nano never bends nor trembles: that is what makes it look solid. The camera keeps the whole robot in frame.
- « 8 h d'autonomie » (section 6): Nano folds, then drives straight on, front first, onto its plate at `GARE` (`P.x`; the camera goes ahead, `P.vx`). The box stands in front of it here, not behind as in `robot/3d-builds/recharge`, so that nothing is in the way, `P.gare` and `P.onde` show the station and the current, `P.charge` (0 to 1) fills the ring on the floor (`gare.jauge`, radius `RJ`), the green bolt, the counter (`#auto`, `--plein`), and the battery glow in the base (`BATTERIE`, which fills vertically and breathes in sync with `ondePhase`). The 8 h are an estimate: 360 Wh, 80 % used, 36.6 W on average (`robot/3d-builds/recharge/README.md`).
- `vendor/three.js`: the parts of three.js r188, meshoptimizer 1.3.0 and lenis 1.3.32 the page uses (all MIT).

- The loader is the small script in `index.html`: it uncovers `attente.webp` all around the ring as the page loads, with no orange, a picture of the opening's first frame that falls exactly on the 3D robot (the opening is seen from 4125 mm on every screen). When all is ready `ouverture()` begins at the same place; the orange is first seen there, when it falls on the word. After any change of the 3D or the light, make the picture again: `node source/attente.mjs attente.webp` (needs `puppeteer-core`, Chrome and the page served on port 8766).
- Language: French when the browser's primary language starts with `fr`, English otherwise (`?lang=fr` or `?lang=en` overrides). Static copy switches synchronously in `index.html`; vision labels and flat-view part tooltips switch in `nano.js`.
- `#trace` (top right) is a small orange on a small Nano, one equal hop per chapter. `#suite` (bottom) plays the next chapter, like `ArrowDown`: both go through `avance()`.
- The opening is played by the clock (`ouverture(s)`): the letters rise, then the orange falls on a letter and rolls to `BALLE`, like a full stop after the word. `prepareChute` works out the fall for the screen, `chute(s)` gives its position; 0 is the hit on the letter.
- « Une vision avancée » (section 7, t 7 to 8.72): a living room that only exists as points. `OBJETS` lists its simple solids, `rayon3` casts the sensors' rays on them at load, so the shadows behind the furniture are those of a real scan. Three clouds (`nuage`): the LiDAR's flat slice (`P.balaye`), the depth camera's volumes while Nano turns once on itself (`P.cap`), the hand camera's close-up. `repere` / `reperes` draw the brackets and the names. The mug (`MUG`) turns real under the hand camera (`P.mug`), then follows the hand from `PRISE` on. The reach is solved on the CAD: mug 72 mm wide on a 72 cm table, thumb at 67°, no contact with the table. The room and the recognition are an illustration, not a recording. At the end (t 8.62) the three sensors light up in the text and `.eti.capteur` labels name them at the end of a thin white leader (slanted, then flat). Beside each name the sensor turns on itself in wire frame: `FIL` takes its edges from the real CAD at load, `tourne` draws them on a small canvas of their own, hidden lines faint, without drawing the 3D scene again.
- The first four steps are long plays, paced by `ALLURES` (seconds to `t`). The first: the sizes come up at once (`COTES`), and while they are being read Nano rolls to `ICI` and already opens its arm towards the orange, picks it up, unfolds in one single swing (no stop on the orange) and puts it on the 1.80 m stand, which is up before the orange comes over it. The charging and everything after happen at `GARE`.
- Scroll triggers each chapter's animation autonomously to its hero stop (`ETAPES`) once pushed past a light elastic threshold (decoupling scroll during the transition so the whole section animation finishes cleanly), while `.fiche` remains free scroll and keyboard (`ArrowUp` / `ArrowDown` / `PageUp` / `PageDown` / `Home` / `End`) steps through the same animations. Every track is one smooth curve: to rest somewhere, give two equal keys.

- A finger plays the chapters like the arrow does (`geste`): the browser's own scroll is held back, except in `.fiche`. Upright, `cadreTexte` stops the picture where the chapter's text begins, and `Hv` is the height really in sight, without the browser's bar.
- Startup only downloads and builds what frame 0 needs (`nano.json`, `nano.bin`, opening meshes and ~5 shaders, streamed through `DecompressionStream`). Chapters 2–6 (exploded axes, `station.bin`, vision point clouds, cable Dijkstra `nerf`, sensor wireframes, flat layout, secondary shaders) are built after the opening, one by one, only while the page rests (`PREPARE`), or synchronously on demand. Each new thing is also rehearsed there (`repete`): drawn once and covered by the right picture in the same frame, so shaders and buffers are ready before their first real appearance. The render loop (`boucle`) is on-demand: it sleeps at 0 rAF/s when idle or when the tab is hidden, and uses a lightweight `imagePulse` redraw on rest states that keep subtle ambient waves.

In the console, `NANO.va(5.5)` jumps to any moment.

## Rebuild the 3D after a CAD change

The CAD is `robot/archives/prototype-20261225/neuf/project`. Python needs numpy, scipy, trimesh, manifold3d, networkx, cadquery, embreex and rectpack. Node needs `three`, `meshoptimizer`, `lenis` and `esbuild` (`npm i --no-save` in this folder).

```bash
python modele.py <project> /tmp/nano-3d   # CAD to bodies, normals, soft light baked per vertex (1 min)
python plat.py /tmp/nano-3d               # the two flat layouts
node alleger.mjs /tmp/nano-3d ../nano.bin ../nano.json
node niveaux.mjs ../nano.bin ../nano.json   # the lighter lists, for phones and shadows
npx esbuild three.entree.js --bundle --minify --format=esm --outfile=../vendor/three.js
```

If a joint or the hand changed, the shown gestures must be solved again: the poses in `P` really reach the floor and 1.80 m (the highest place where the hand can lay the ball flat, 48 cm in front of the axis), and the folding was checked for contacts every 0.01 to 0.03 of a section.
- « Un condensé de technologie » (section 9): the shells turn to glass (`P.verre`), the background stays night blue and the signal runs along the real cables (`P.nerf`). A block before `figure` measures, once at load, the length of cable between the computer and every point of the harness (attribute `nerf`); `ondes` (`ONDE_GLSL`) turns it into waves, warm for the orders going out, blue for the senses coming back. Only the cables light up: no halo on the motors, they blinked and hurt the eyes. In the base the cables step back for `CERVEAU`: the Raspberry Pi, solid, beats slowly (never off) as each wave of orders leaves it. The clock is `nerfPhase`: it goes on while the page rests here. The speed is slowed down.
