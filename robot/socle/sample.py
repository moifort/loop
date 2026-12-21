# /// script
# requires-python = ">=3.12"
# dependencies = ["trimesh", "mapbox-earcut", "networkx", "scipy", "shapely", "rtree"]
# ///
"""Print a short foot from the unchanged, unbored S1 study mesh."""

from pathlib import Path

import numpy as np
import trimesh

root = Path(__file__).parent
full = trimesh.load(root.parent / "s1/s1-petg.stl")
angle = np.radians(45)
part = full.slice_plane([0, 0, 0], [-np.sin(angle), 0, -np.cos(angle)], cap=True, engine="earcut")
assert part.is_volume and part.body_count == 1
# Compare against the nominal saddle at the bearing area, in assembly coordinates.
grid = np.mgrid[114:179:2, -22:23:2].reshape(2, -1).T
origins = np.column_stack((grid, np.full(len(grid), -400)))
points, ids, _ = part.ray.intersects_location(
    origins, np.tile([0, 0, 1.0], (len(grid), 1)), multiple_hits=False
)
assert len(set(ids)) == len(grid)
gap = points[:, 2] + np.sqrt(309.5**2 - points[:, 0] ** 2)
print("Vertical gap (mm), samples:", gap.min(), gap.max(), len(gap))
assert gap.min() > 0
# Place the radial cut on the build surface. No scaling, tabs or fastener holes.
part.apply_transform(trimesh.transformations.rotation_matrix(3 * np.pi / 4, [0, 1, 0]))
part.apply_translation(-part.bounds[0])
path = root / "pied-s1.stl"
part.export(path)
check = trimesh.load(path)
print("Dimensions (mm)", check.extents, "volume (cm3)", check.volume * 0.001)
assert check.is_volume and check.body_count == 1 and max(check.extents) < 256
