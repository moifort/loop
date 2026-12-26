# Nano, the 3D site

`../index.html` is one continuous WebGL shot driven by the scroll. No build step for the page: edit `index.html`, `nano.css`, `nano.js`.

- `nano.js`: `P` holds the tracks (joints, base, colours), `CAM` the camera keys, `CHAINE` / `SUIT` / `BASE` the exploded view. Time `t` starts at a section's `data-i` and covers `data-d` units of it (1 by default); section 1 covers 1 to 4, with its only text at the end; before it, `COTES` draws the folded size (77, 65 and 27 cm, all at once) in the robot's own frame, while Nano comes and picks the orange up. `P.verre` is the height under which the shells turn to glass (the wiring chapter): `coupee` cuts them out of the first pass, `enVerre` draws them again as glass.
- `nano.bin` and `nano.json`: the robot itself, 356 shapes and 400 bodies, built from the CAD below.
- `station.bin`: the charging station, from `robot/3d-builds/recharge/station/solides.npz` (`python station.py <solides.npz> ../station.bin`).
- « Conçu pour durer » (t 4 to 5.64): `P.e` opens the robot, every body slams home at once at `CLAQUE` (`ferme`), the wheels snap on one by one (`ROUE_T`, `claque`), the screws turn in along their own axis from the base up (`visse`, `axeVis`), and all locks at `VERROU`. `HEURTS` lists the hits that shake the camera and the base (`choc`); `onde` is the ring on the floor. The bounce is one move of about 1 s with no rest at the top: Nano crouches (`tasse`), leaps and bursts open (`jaillit`, from `BOND` to `FRONT`), closes as it falls, then opens a little on two smaller rebounds (`saut`, `rebond`). It hops again at `VERROU` and the title follows (`ressort`). The camera keeps the whole robot in frame.
- « 8 h d'autonomie » (section 6): Nano folds, then drives straight on, front first, onto its plate at `GARE` (`P.x`; the camera goes ahead, `P.vx`). The box stands in front of it here, not behind as in `robot/3d-builds/recharge`, so that nothing is in the way, `P.gare` and `P.onde` show the station and the current, `P.charge` (0 to 1) fills the ring on the floor (`gare.jauge`, radius `RJ`), the green bolt and the counter (`#auto`, `--plein`). The 8 h are an estimate: 360 Wh, 80 % used, 36.6 W on average (`robot/3d-builds/recharge/README.md`).
- `vendor/three.js`: the parts of three.js r188, meshoptimizer 1.3.0 and lenis 1.3.32 the page uses (all MIT).

- The loader is the small script in `index.html`: the orange runs around the ring and uncovers `attente.webp`, a picture of the opening's first frame that falls exactly on the 3D robot (the opening is seen from 4125 mm on every screen). When all is ready the orange flies off, and `ouverture()` makes it fall back on the word. After any change of the 3D or the light, make the picture again: `node source/attente.mjs attente.webp` (needs `puppeteer-core`, Chrome and the page served on port 8766).
- `#trace` (top right) is the same orange on a small Nano, one equal hop per chapter. `#suite` (bottom) plays the next chapter, like `ArrowDown`: both go through `avance()`.
- The opening is played by the clock (`ouverture(s)`): the letters rise, then the orange falls on a letter and rolls to `BALLE`, like a full stop after the word. `prepareChute` works out the fall for the screen, `chute(s)` gives its position; 0 is the hit on the letter.
- « Une vision avancée » (section 7, t 7 to 8.72): a living room that only exists as points. `OBJETS` lists its simple solids, `rayon3` casts the sensors' rays on them at load, so the shadows behind the furniture are those of a real scan. Three clouds (`nuage`): the LiDAR's flat slice (`P.balaye`), the depth camera's volumes while Nano turns once on itself (`P.cap`), the hand camera's close-up. `repere` / `reperes` draw the brackets and the names. The mug (`MUG`) turns real under the hand camera (`P.mug`), then follows the hand from `PRISE` on. The reach is solved on the CAD: mug 72 mm wide on a 72 cm table, thumb at 67°, no contact with the table. The room and the recognition are an illustration, not a recording. At the end (t 8.62) the three sensors light up in the text and `.eti.capteur` labels point at them on the robot, each in its own colour.
- The first four steps are long plays, paced by `ALLURES` (seconds to `t`). The first: Nano rolls to `ICI`, picks the orange up, unfolds in one single swing (no stop on the orange) and puts it on the 1.80 m stand, which is up before the orange comes over it. The charging and everything after happen at `GARE`.
- Scroll triggers each chapter's animation autonomously to its hero stop (`ETAPES`) once pushed past a light elastic threshold (decoupling scroll during the transition so the whole section animation finishes cleanly), while `.fiche` remains free scroll and keyboard (`ArrowUp` / `ArrowDown` / `PageUp` / `PageDown` / `Home` / `End`) steps through the same animations. Every track is one smooth curve: to rest somewhere, give two equal keys.

In the console, `NANO.va(5.5)` jumps to any moment.

## Rebuild the 3D after a CAD change

The CAD is `robot/archives/prototype-20261225/neuf/project`. Python needs numpy, scipy, trimesh, manifold3d, networkx, cadquery, embreex and rectpack. Node needs `three`, `meshoptimizer`, `lenis` and `esbuild` (`npm i --no-save` in this folder).

```bash
python modele.py <project> /tmp/nano-3d   # CAD to bodies, normals, soft light baked per vertex (1 min)
python plat.py /tmp/nano-3d               # the two flat layouts
node alleger.mjs /tmp/nano-3d ../nano.bin ../nano.json
npx esbuild three.entree.js --bundle --minify --format=esm --outfile=../vendor/three.js
```

If a joint or the hand changed, the shown gestures must be solved again: the poses in `P` really reach the floor and 1.80 m (the highest place where the hand can lay the ball flat, 48 cm in front of the axis), and the folding was checked for contacts every 0.01 to 0.03 of a section.
- « Un système nerveux » (section 9): the shells turn to glass (`P.verre`), the background stays night blue and the signal runs along the real cables (`P.nerf`). `NERFS` measures, once at load, the length of cable between the computer and every point of the harness (attribute `nerf`); `ondes` (`ONDE_GLSL`) turns it into waves, warm for the orders going out, blue for the senses coming back. The cables, the glow points (one per 14 mm cell, a large one at each motor, board and sensor) and the dendrites all read the same waves. The clock is `nerfPhase`: it goes on while the page rests here. The speed is slowed down and the dendrites are only there for the picture.
