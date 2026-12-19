"""Nano sections in mm. Generate full meshes and print samples. gen_s1_plan.py draws the views.

uv run --python 3.13 --with numpy --with scipy --with trimesh --with scikit-image --with fast-simplification --with mapbox-earcut --with shapely --with networkx --with rtree python robot/gen_s1.py s1 s2 s3
"""

import argparse
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

HERE = Path(__file__).parent
RADIUS = 261
# Front drawing coordinates, mirrored about Z relative to the BOM angles.
# Start, end, rows of windows, centre of the 35.25° print sample.
SECTIONS = {"s1": (-76, 89, 10, 0), "s2": (-179, -91, 6, -135), "s3": (80, 179, 4, 115)}
FORK_ROOT = 115  # 65° in the BOM, between the bridge and the two cheeks.
PERIMETER = 360  # Developed length of the rounded section at mid-wall.


def smooth_max(a, b, radius):
    return np.maximum(a, b) + np.maximum(radius - np.abs(a - b), 0) ** 2 / (4 * radius)


def cells(start, end, rows):
    """Rounded Voronoi openings on a periodic strip. No seam along the inner arc."""
    rng = np.random.default_rng(42)
    seeds = []
    for i, s in enumerate(np.linspace(start + 55, end - 55, rows)):
        for j in range(6):
            seeds.append((s + rng.uniform(-17, 17), (j + (i % 2) / 2) * 60 + rng.uniform(-17, 17)))
    seeds = np.vstack([np.asarray(seeds) + (0, shift) for shift in (-PERIMETER, 0, PERIMETER)])
    s, t = np.mgrid[0 : np.ceil(end) + 1, 0:PERIMETER]
    points = np.stack((s, t), axis=-1)
    distances, index = cKDTree(seeds).query(points, k=8)
    # Distances to the bisectors of the closest seed. Blend the corners so
    # several webs merge into a single flared node instead of a sharp V.
    neighbors = seeds[index]
    separation = np.linalg.norm(neighbors[..., 1:, :] - neighbors[..., :1, :], axis=-1)
    margin = (distances[..., 1:] ** 2 - distances[..., :1] ** 2) / (2 * separation)
    return 8 * np.log(np.exp(-margin / 8).sum(axis=-1)) + 4.7


def model(section):
    start, end_angle, rows, _ = SECTIONS[section]
    length = RADIUS * np.deg2rad(end_angle - start)
    # S3 has a lattice only on its bridge. Leave solid cheeks around J3.
    root = RADIUS * np.deg2rad(FORK_ROOT - start) if section == "s3" else 0
    # Coordinates are arc length, radial offset, and distance from the mid-plane.
    # Work in short slabs to keep the implicit surface sampling bounded in memory.
    step = 0.8
    u, v = np.mgrid[-52:52.1:step, -60:60.1:step]
    table = cells(root, length, rows)
    t = np.arctan2(v / 56, u / 48) * PERIMETER / (2 * np.pi) % PERIMETER
    j = np.floor(t).astype(int) % PERIMETER
    f = t - np.floor(t)
    wall = smooth_max(abs(u) - 48, abs(v) - 56, 32)
    samples = np.arange(-4, length + 5, step)
    field = np.empty((len(samples), *u.shape), dtype=np.float32)
    for k, s in enumerate(samples):
        i = np.clip(s, 0, length)
        row = table[int(i)] * (1 - i % 1) + table[int(i) + 1] * (i % 1)
        web = row[j] * (1 - f) + row[(j + 1) % PERIMETER] * f
        end = -np.sin(min(s, length - s) / RADIUS) * (RADIUS + u)
        # Close both ends of the hollow span, including the root of the fork.
        span_end = -np.sin(min(s - root, length - s) / RADIUS) * (RADIUS + u) if root else end
        windows = smooth_max(web, span_end + 37, 19)
        cavity = smooth_max(wall + 11, span_end + 13, 14)
        if section == "s1":
            seat = smooth_max(abs(s - 65) - 45, 20 - u, 18)
            windows = smooth_max(windows, -seat, 16)
            cavity = smooth_max(cavity, -seat - 12, 14)
        outer = smooth_max(wall, end, 18)
        shell = smooth_max(outer, -cavity, 5)
        if section == "s3":
            # Remove the central 82 mm to leave two 15 mm cheeks.
            slot = np.maximum(np.sin((s - root) / RADIUS) * (RADIUS + u), abs(v) - 41)
            shell = smooth_max(shell, -slot, 5)
        field[k] = smooth_max(shell, -windows, 9)
    vertices, faces, _, _ = marching_cubes(field, 0, spacing=(step,) * 3, allow_degenerate=False)
    s, u, v = vertices.astype(float).T - np.array([[4], [52], [60]])
    angle = np.deg2rad(start) + s / RADIUS
    xyz = np.column_stack(((RADIUS + u) * np.cos(angle), v, (RADIUS + u) * np.sin(angle)))
    mesh = trimesh.Trimesh(xyz, faces)
    if mesh.volume < 0:
        mesh.invert()
    assert mesh.is_volume and mesh.body_count == 1
    topology = mesh.euler_number
    mesh = mesh.simplify_quadric_decimation(face_count=155000 if section == "s1" else 90000)
    assert mesh.is_volume and mesh.body_count == 1 and mesh.euler_number == topology
    print(section, "bounds", mesh.bounds, "size", mesh.extents, "genus", 1 - topology // 2, flush=True)
    return mesh


def sample(mesh, center):
    """One radial slice for checking the lattice before designing the joints."""
    mesh = mesh.copy()
    mesh.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(center), [0, 1, 0]))
    for side in (-1, 1):
        angle = np.deg2rad(17.625 * side)
        normal = [np.sin(angle) * side, 0, -np.cos(angle) * side]
        mesh = mesh.slice_plane([0, 0, 0], normal, cap=True, engine="earcut")
    mesh.apply_translation(-mesh.bounds[0])
    return mesh


def generate(section):
    folder = HERE / section
    folder.mkdir(exist_ok=True)
    full = model(section)
    for name, part in [("petg", full), ("essai", sample(full, SECTIONS[section][3]))]:
        path = folder / f"{section}-{name}.stl"
        part.export(path)
        check = trimesh.load(path)
        print(path.name, check.extents, check.volume / 1000, check.volume * .00128, flush=True)
        assert check.is_volume and check.body_count == 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sections", nargs="*", metavar="SECTION")
    sections = parser.parse_args().sections or ["s1"]
    if not set(sections) <= SECTIONS.keys():
        parser.error("expected s1, s2 or s3")
    for section in sections:
        generate(section)
