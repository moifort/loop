# One, the prototype in 3D

The robot as it will be built, in the browser: with its shell, without it, or with only its electronics. Open
`http://localhost:8767/prototype/` with the `deck` server. The page is marked `noindex` and no other page links to it.

- `index.html`, `prototype.css`, `js/page.js`: the robot alone on the screen. A click opens a zone and its card, a second
  click opens a component. The texts come from `js/fiches.js`; `cles` lists what a zone shows first.
- `details.html`, `js/details.js`: the way of the current, the motors, the table of the 116 wires (`js/fils.js`).
- `js/rendu.js`: the renderer. While it moves, one picture lit by shadows worked out once, from sixteen directions, for the
  robot folded and unfolded. At rest, a photo built from 256 samples (120 on a phone). Both must look the same.
- `js/composants.js`: the components, redrawn from the makers' photos at their real size and place.
- `js/givre.js`: the frosted shell. What each point of it receives from the inside is worked out once, at the start, from 32 directions;
  the picture of the inside is laid over it, blurred by its distance to the wall. The four figures to set are `uGivre` in `js/rendu.js`.
- `js/roues.js`: the four mecanum wheels, redrawn: the mesh of the build file is too crumpled and flickers in motion.
  They follow the moves listed in `DEPLACE` (`robot/3d-builds/coque/source/dispo.py`), which come with `robot.bin`.
- `js/fiches.js`: the text, price and seller of each component.
- `robot.bin`: the printed parts, cables and motors, exported from the 3D of the shell version.
- `fils.json`: the 116 wires, from `liaisons.csv`.
- `vendor/three.js`: three.js 0.188, MIT.

## After a change of the 3D

```bash
(cd robot/3d-builds/coque/source && ./run.sh ../../../../prototype/source/exporte.py)   # robot.bin, about 12 s
python3 prototype/source/donnees.py                                                     # fils.json
```

Loads, currents and lengths are calculated, not measured. Prices were read on 31 December 2026
(`robot/cout/bom-prototype.csv`). When one of them changes, `js/fiches.js` follows by hand.

To keep it smooth: nothing casts a shadow on the floor, see-through parts are blended and never dithered, the plain parts
of the electronics are drawn in two calls per link, and the sheets of shadows are redone only when what is shown changes.
A computer that cannot keep up gets a less sharp picture while it moves, full size again at rest.

For a check without clicking: `?mode=nue|elec`, `?pose=0`, `?station=1`, `?zone=socle`, `?c=pi`.
