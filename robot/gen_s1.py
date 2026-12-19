"""S1 concept model, in mm. Generate the mesh and the three orthographic views.

uv run --python 3.13 --with numpy --with scipy --with trimesh --with scikit-image --with fast-simplification --with bpy==5.3.1 --with mapbox-earcut --with shapely --with networkx --with rtree python robot/gen_s1.py
"""

from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

HERE = Path(__file__).parent
RADIUS = 261
START = np.deg2rad(-76)
LENGTH = RADIUS * np.deg2rad(165)
PERIMETER = 360  # Developed length of the rounded section at mid-wall.


def smooth_max(a, b, radius):
    return np.maximum(a, b) + np.maximum(radius - np.abs(a - b), 0) ** 2 / (4 * radius)


def cells():
    """Rounded Voronoi openings on a periodic strip. No seam along the inner arc."""
    rng = np.random.default_rng(42)
    seeds = []
    for i, s in enumerate(np.linspace(55, LENGTH - 55, 10)):
        for j in range(6):
            seeds.append((s + rng.uniform(-17, 17), (j + (i % 2) / 2) * 60 + rng.uniform(-17, 17)))
    seeds = np.vstack([np.asarray(seeds) + (0, shift) for shift in (-PERIMETER, 0, PERIMETER)])
    s, t = np.mgrid[0 : np.ceil(LENGTH) + 1, 0:PERIMETER]
    points = np.stack((s, t), axis=-1)
    distances, index = cKDTree(seeds).query(points, k=8)
    # Distances to the bisectors of the closest seed. Blend the corners so
    # several webs merge into a single flared node instead of a sharp V.
    neighbors = seeds[index]
    separation = np.linalg.norm(neighbors[..., 1:, :] - neighbors[..., :1, :], axis=-1)
    margin = (distances[..., 1:] ** 2 - distances[..., :1] ** 2) / (2 * separation)
    return 8 * np.log(np.exp(-margin / 8).sum(axis=-1)) + 4.7


def model():
    # Coordinates are arc length, radial offset, and distance from the mid-plane.
    # Work in short slabs to keep the implicit surface sampling bounded in memory.
    step = 0.8
    u, v = np.mgrid[-52:52.1:step, -60:60.1:step]
    table = cells()
    t = np.arctan2(v / 56, u / 48) * PERIMETER / (2 * np.pi) % PERIMETER
    j = np.floor(t).astype(int) % PERIMETER
    f = t - np.floor(t)
    wall = smooth_max(abs(u) - 48, abs(v) - 56, 32)
    samples = np.arange(-4, LENGTH + 5, step)
    field = np.empty((len(samples), *u.shape), dtype=np.float32)
    for k, s in enumerate(samples):
        i = np.clip(s, 0, LENGTH)
        row = table[int(i)] * (1 - i % 1) + table[int(i) + 1] * (i % 1)
        web = row[j] * (1 - f) + row[(j + 1) % PERIMETER] * f
        end = -np.sin(min(s, LENGTH - s) / RADIUS) * (RADIUS + u)
        # Keep the saddle contact patch and leave both joint interfaces closed.
        seat = smooth_max(abs(s - 65) - 45, 20 - u, 18)
        windows = smooth_max(web, end + 37, 19)
        windows = smooth_max(windows, -seat, 16)
        cavity = smooth_max(wall + 11, end + 13, 14)
        cavity = smooth_max(cavity, -seat - 12, 14)
        outer = smooth_max(wall, end, 18)
        shell = smooth_max(outer, -cavity, 5)
        field[k] = smooth_max(shell, -windows, 9)
    vertices, faces, _, _ = marching_cubes(field, 0, spacing=(step,) * 3, allow_degenerate=False)
    s, u, v = vertices.astype(float).T - np.array([[4], [52], [60]])
    angle = START + s / RADIUS
    xyz = np.column_stack(((RADIUS + u) * np.cos(angle), v, (RADIUS + u) * np.sin(angle)))
    mesh = trimesh.Trimesh(xyz, faces)
    if mesh.volume < 0:
        mesh.invert()
    assert mesh.is_volume and mesh.body_count == 1
    topology = mesh.euler_number
    mesh = mesh.simplify_quadric_decimation(face_count=155000)
    assert mesh.is_volume and mesh.body_count == 1 and mesh.euler_number == topology
    print("S1 bounds", mesh.bounds, "size", mesh.extents, "genus", 1 - topology // 2, flush=True)
    return mesh


def render(mesh, folder, scale=2, samples=8):
    """Render the same solid at the same scale, including the hidden sides of the cells."""
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 2
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.quality = 97
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (0.115, 0.12, 0.13)
    data = bpy.data.meshes.new("S1")
    data.from_pydata((mesh.vertices * 0.001).tolist(), [], mesh.faces.tolist())
    data.polygons.foreach_set("use_smooth", np.ones(len(data.polygons), dtype=bool))
    obj = bpy.data.objects.new("PETG", data)
    scene.collection.objects.link(obj)
    material = bpy.data.materials.new("White PETG")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    surface = nodes.get("Principled BSDF")
    surface.inputs["Base Color"].default_value = (0.64, 0.66, 0.68, 1)
    surface.inputs["Roughness"].default_value = 0.46
    data.materials.append(material)

    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 0.624
    for name, direction, width in [
        ("face", (0, -1, 0), 328),
        ("profil", (1, 0, 0), 136),
        ("trois-quarts", (-1.06, -1, 0.42), 392),
    ]:
        rotation = Vector(direction).to_track_quat("Z", "Y")
        cam.rotation_euler = rotation.to_euler()
        projected = mesh.vertices @ np.array(rotation.to_matrix())
        low, high = projected.min(axis=0), projected.max(axis=0)
        assert high[0] - low[0] < width and high[1] - low[1] < 624
        center = rotation @ Vector((low + high) * 0.0005)
        cam.location = center + rotation @ Vector((0, 0, 2))
        lamps = []
        for pos, power, size in [
            ((-0.65, 0.42, 0.55), 8.6, 0.55),
            ((0.58, -0.26, 0.36), 2.8, 0.45),
            ((0.12, 0.75, -0.5), 3, 0.4),
        ]:
            bpy.ops.object.light_add(type="AREA", location=center + rotation @ Vector(pos))
            lamp = bpy.context.object
            lamp.rotation_euler = (center - lamp.location).to_track_quat("-Z", "Y").to_euler()
            lamp.data.energy = power
            lamp.data.size = size
            lamps.append(lamp)
        scene.render.resolution_x = width * scale
        scene.render.resolution_y = 624 * scale
        scene.render.filepath = str(folder / f"s1-{name}.webp")
        bpy.ops.render.render(write_still=True)
        for lamp in lamps:
            bpy.data.objects.remove(lamp, do_unlink=True)


def sample(mesh):
    """One radial slice for checking the lattice before designing the joints."""
    for side in (-1, 1):
        angle = np.deg2rad(17.625 * side)
        normal = [np.sin(angle) * side, 0, -np.cos(angle) * side]
        mesh = mesh.slice_plane([0, 0, 0], normal, cap=True, engine="earcut")
    mesh.apply_translation(-mesh.bounds[0])
    return mesh


if __name__ == "__main__":
    folder = HERE / "s1"
    folder.mkdir(exist_ok=True)
    full = model()
    for name, part in [("s1-petg", full), ("s1-essai", sample(full))]:
        path = folder / f"{name}.stl"
        part.export(path)
        check = trimesh.load(path)
        print(name, check.extents, check.is_volume, check.body_count, flush=True)
        assert check.is_volume and check.body_count == 1
    render(full, folder, scale=3, samples=16)
