# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5", "trimesh", "scipy", "networkx", "rtree"]
# ///
"""First look at printed parts after a 3D change: closed solid, single body, print bed, material weight.

uv run banc/pieces.py                      S1, S2 and S3
uv run banc/pieces.py piece.stl autre.stl  any STL in millimetres
"""
from pathlib import Path
import sys

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
BED = np.array([256, 256, 256])  # Bambu Lab X2D, one part per plate
DENSITY = 1.28e-3  # PETG HF, g/mm³


def inspect(path):
    mesh = trimesh.load_mesh(path)
    bodies = mesh.split(only_watertight=False)
    size = np.sort(mesh.extents)
    # Best rotation of the footprint on the bed, for each of the three axes standing up.
    fits = False
    for up in range(3):
        flat = np.delete(mesh.vertices, up, axis=1)
        if np.ptp(mesh.vertices[:, up]) > BED[2]:
            continue
        for a in np.deg2rad(np.arange(0, 90, 3)):
            turned = flat @ np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
            fits = fits or bool((np.ptp(turned, axis=0) <= BED[:2]).all())
    problems = []
    if not mesh.is_watertight:
        problems.append("surface ouverte")
    elif not mesh.is_volume:
        problems.append("faces retournées")
    if len(bodies) > 1:
        problems.append(f"{len(bodies)} morceaux séparés")
    notes = [] if fits else ["à découper pour le plateau"]
    grams = abs(mesh.volume) * DENSITY if mesh.is_volume else None
    return size, grams, problems, notes


def main():
    paths = [Path(p) for p in sys.argv[1:]] or [ROOT / k / f"{k}-petg.stl" for k in ("s1", "s2", "s3")]
    failed = False
    for path in paths:
        size, grams, problems, notes = inspect(path)
        failed |= bool(problems)
        weight = f"{grams:6.0f} g si pleine" if grams else "masse inconnue"
        print(f"{'ÉCHEC' if problems else 'OK   '} {path.name:24} {' × '.join(f'{v:.0f}' for v in size)} mm  {weight}  "
              + ", ".join(problems + notes))
    return failed


if __name__ == "__main__":
    sys.exit(main())
