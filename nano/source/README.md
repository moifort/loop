# Nano, the 3D site

`../index.html` is one continuous WebGL shot driven by the scroll. No build step for the page: edit `index.html`, `nano.css`, `nano.js`.

- `nano.js`: `P` holds the tracks (joints, base, colours), `CAM` the camera keys, `CHAINE` / `SUIT` / `BASE` the exploded view. Time is the section number plus how far it has scrolled. `P.verre` is the height under which the shells turn to glass (the wiring chapter): `coupee` cuts them out of the first pass, `enVerre` draws them again as glass.
- `nano.bin` and `nano.json`: the robot itself, 356 shapes and 400 bodies, built from the CAD below.
- `station.bin`: the charging station, from `robot/3d-builds/recharge/station/solides.npz` (`python station.py <solides.npz> ../station.bin`).
- `P.change` / `ECHANGE` take off the parts that are easy to replace, `P.bat` slides the battery out, `P.soc` opens the base alone, `P.gare` and `P.onde` show the station.
- `vendor/three.js`: the parts of three.js r188, meshoptimizer 1.3.0 and lenis 1.3.32 the page uses (all MIT).

- The loader is drawn by the small script in `index.html`: Nano closed and centered (eight ring sections, one orange thread, wheeled base), cross-fading directly into the centered 3D robot before `ouverture()` pulls back into the word. `#trace` uses the same closed-robot icon for scroll progress.
- The scroll is smoothed by a single input-adaptive Lenis stage (crisp on trackpads, silky on notched wheels, 1:1 on touch) locked directly to `t` on the same animation frame, with gentle tactile resistance and magnetic settle around each chapter's hero stop (`ETAPES`) and animated section-to-section keyboard navigation (`ArrowUp` / `ArrowDown` / `PageUp` / `PageDown` / `Home` / `End`). Every track is one smooth curve: to rest somewhere, give two equal keys.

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
