# One, the prototype in 3D

The robot as it will be built, in the browser: with its shell, without it, or with only its electronics. Open
`http://localhost:8767/prototype/` with the `deck` server. The page is marked `noindex` and no other page links to it.

- `index.html`, `prototype.css`, `js/page.js`: the page, the camera, the cards, the wire table.
- `js/rendu.js`: the renderer. A plain picture while it moves, then a photo built from 256 samples (120 on a phone).
- `js/composants.js`: the components, redrawn from the makers' photos at their real size and place.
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

For a check without clicking: `?mode=nue|elec`, `?pose=0`, `?station=1`, `?zone=socle`, `?c=pi`.
