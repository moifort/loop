# Nano, the 3D site

`../index.html` is one continuous WebGL shot driven by the scroll. No build step for the page: edit `index.html`, `nano.css`, `nano.js`.

- `nano.js`: `P` holds the tracks (joints, base, colours), `CAM` the camera keys, `CHAINE` / `SUIT` / `BASE` the exploded view. Time is the section number plus how far it has scrolled.
- `nano.bin` and `nano.json`: the robot itself, 356 shapes and 400 bodies, built from the CAD below.
- `vendor/three.js`: the parts of three.js r188 and meshoptimizer 1.3.0 the page uses (both MIT).

In the console, `NANO.va(5.5)` jumps to any moment.

## Rebuild the 3D after a CAD change

The CAD is `robot/archives/prototype-20261225/neuf/project`. Python needs numpy, scipy, trimesh, manifold3d, networkx, cadquery, embreex and rectpack. Node needs `three`, `meshoptimizer` and `esbuild` (`npm i --no-save` in this folder).

```bash
python modele.py <project> /tmp/nano-3d   # CAD to bodies, normals, soft light baked per vertex (1 min)
python plat.py /tmp/nano-3d               # the two flat layouts
node alleger.mjs /tmp/nano-3d ../nano.bin ../nano.json
npx esbuild three.entree.js --bundle --minify --format=esm --outfile=../vendor/three.js
```

If a joint or the hand changed, the shown gestures must be solved again: the poses in `P` really reach the floor and one metre, and the folding was checked for contacts every 0.01 to 0.03 of a section.
