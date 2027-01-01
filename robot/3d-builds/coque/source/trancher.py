"""Real mass and time of the base of the shell, with Bambu Studio. ./run.sh trancher.py [name]   Nothing is written in the project.
Clear PETG, 0.20 mm layers, 4 walls, 15 % gyroid, tree supports where needed; the slicer chooses how each part lies."""
import sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI / '../../..'))
import slice_sections as s, trimesh, json, numpy as np
s.FILAMENT = next((n for n in ('Bambu PETG Translucent @BBL X2D 0.4 nozzle', 'Bambu PETG Translucent @BBL X2D', s.FILAMENT) if (s.PROFILES / 'filament' / f'{n}.json').exists()))
s.OPTIONS = {'wall_loops': '4', 'sparse_infill_density': '15%', 'sparse_infill_pattern': 'gyroid', 'top_shell_layers': '4', 'bottom_shell_layers': '4', 'enable_support': '1', 'support_type': 'tree(auto)', 'brim_type': 'no_brim'}
def une(a):
    work, f = a; t = trimesh.load(f); L = []
    T, _ = trimesh.bounds.oriented_bounds(t); t.apply_transform(T); rot = trimesh.transformations.rotation_matrix
    for R in (np.eye(4), rot(np.pi / 2, [1, 0, 0]), rot(-np.pi / 2, [1, 0, 0]), rot(np.pi / 2, [0, 1, 0]), rot(-np.pi / 2, [0, 1, 0]), rot(np.pi, [1, 0, 0])):
        for w in (0, 45):
            q = t.copy(); q.apply_transform(rot(np.radians(w), [0, 0, 1]) @ R); n = q.face_normals[:, 2]; z = q.triangles_center[:, 2] - q.bounds[0, 2]; porte = q.area_faces[(n < -.72) & (z > 1)].sum(); pose = q.area_faces[(n < -.99) & (z < 1)].sum()
            if (q.extents <= [s.PLATE, s.PLATE, 255]).all(): L.append((round(porte - .5 * pose), w, q))      # the least to hold up, the most on the plate
    for k, (_, w, q) in enumerate(sorted(L, key=lambda x: x[:2])):
        q.apply_translation(-q.bounds[0]); p = work / f'{f.stem}-{k}.stl'; q.export(p)
        try: g, h = s.slice_part(work, p)
        except RuntimeError as e: continue
        return f.stem, g, h, q.extents
    return f.stem, None, None, t.extents
if __name__ == '__main__':
    F = sorted((ICI / '../pieces').glob(f"{sys.argv[1] if len(sys.argv) > 1 else 'socle'}*.stl")); print('filament', s.FILAMENT); M = T = 0
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as ex:
        w = Path(tmp); s.profiles(w)
        for n, g, h, e in ex.map(une, [(w, f) for f in F]):
            c = json.load(open(ICI / f'../pieces/{n}.json'))['masse']
            if g is None: print(f'{n:16s} ne tient pas droit sur le plateau', e.round()); continue
            M += g; T += h; print(f'{n:16s} {g:5.0f} g avec supports, {c:5.0f} g dessinés, {h / 3600:4.1f} h  {e.round()}', flush=True)
    print(f'total {M:.0f} g, {T / 3600:.0f} h')
