"""The S as it is drawn in the Nano S 3D model: pieces, load-bearing covers of J1 and J2, hubs, mounts and screws.

The STL files of corps/ are in the frame of the robot, S open. corps/exporter.py makes them.
"""

import re
from pathlib import Path

import numpy as np
import trimesh

CORPS = Path(__file__).resolve().parent / "corps"
SECTIONS = {
    "S1": ("s1_1", "s1_2", "s1_3", "s1_4", "couvercle_j1"),
    "S2": ("s2_1", "s2_2", "couvercle_j2"),
    "S3": ("s3_1", "s3_2"),
}
# Name on the plan, files, frame (0 fixed, 1 turning about J1), most triangles kept.
# S: seen from outside. K: seen through the shells.
VIEW = [
    *((f"{s}.{i}", (f,), int(s != "S1"), 9000) for s, names in SECTIONS.items() for i, f in enumerate(names, 1)),
    ("P1", ("moyeu_j1", "vis_j1s2"), 0, 3000),
    ("P4", ("moyeu_j2", "vis_j2s3"), 1, 4000),
    ("KS1", ("vis_s1",), 0, 5000),
    ("KS2", ("vis_s2",), 1, 5000),
    ("KS3", ("vis_s3",), 1, 5000),
    ("K1", ("mecanisme_j1",), 0, 8000),
    ("K2", ("mecanisme_j2",), 1, 8000),
]
REPLACED = re.compile(r"S\d\.\d|KS\d|P[14]|K[12]|ML[12]")


def load(*names):
    return trimesh.util.concatenate([trimesh.load(CORPS / f"{n}.stl") for n in names])


def section(key):
    """One section with its cover, in the frame of the robot."""
    return load(*SECTIONS[key.upper()])


def meshes():
    for name, files, frame, faces in VIEW:
        mesh = load(*files)
        if len(mesh.faces) > faces:
            mesh = mesh.simplify_quadric_decimation(face_count=faces)
        yield name, mesh, frame


def marks():
    """A point of each side of S1, S2 and S3 for its leader, on the skin and away from the openings."""
    out = {}
    for key, x, z in (("S1", 285, 462), ("S2", -236, 822), ("S3", -236, 1146)):
        points = trimesh.sample.sample_surface(section(key), 60000, seed=0)[0]
        out["S0" + key[1]] = [
            near[np.argmin(np.linalg.norm(near - [x, side * 56, z], axis=1))]
            for side in (-1, 1)
            for near in [points[points[:, 1] * side > 54]]
        ]
    return out
