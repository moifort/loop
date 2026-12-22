"""Assembly of Nano S in its deployed and folded poses, shared by the drawing scripts.

gen_plan_3d.py exports it to the 3D view of nano-bom.html. gen_capteurs.py and
sensor_clearance.py reuse the arm, the body and the hidden-line camera.
"""

import base64
import json
import math
import pathlib
import re

import numpy as np
import trimesh
from numba import njit
from scipy.spatial.transform import Rotation
from shapely import Polygon

HERE = pathlib.Path(__file__).parent
HUB_HALF = {"J01": 31, "J02": 31, "J03": 56, "J04": 33, "J05": 32}


def so_links():
    """Decode Nano's adapted SO-101 links, each in the frame of its own joint."""
    source = (HERE / "nano-s.html").read_text()
    encoded = json.loads(re.search(r"const soMeshes=(.*?);", source, re.DOTALL)[1])
    assert len(encoded) == 10
    for data in encoded:
        words = np.frombuffer(base64.b64decode(data), dtype="<i2")
        end = 1 + 3 * words[0]
        yield words[1:end].reshape(-1, 3) / 64, words[end:].reshape(-1, 3)


def arm(folded, angles=None):
    """Place the links as links() and toolPose() do in nano-s.html.

    angles: absolute angles of the arm, forearm and hand, to replace those of the pose.
    """
    a, b = (-68.3, -194.65) if folded else (-160, -154)
    tool = b + (-94 if folded else 57)
    if angles:
        a, b, tool = angles
    shoulder = np.array([0.0, 0.0, 1245.0])

    def spin(angle):
        return Rotation.from_euler("y", -angle, degrees=True)

    elbow = shoulder + spin(a).apply([380, 0, 0])
    wrist = elbow + spin(b).apply([340, 0, 0])
    pivots = [shoulder, elbow, wrist]
    links = []
    for i, (v, faces) in enumerate(so_links()):
        if i == 9 and not folded:
            hinge = np.array([84.5, 15.74488, 21.09095])
            jaw = Rotation.from_rotvec(np.radians(24) * np.array([0, -0.9988154, -0.0486603]))
            v = hinge + jaw.apply(v - hinge)
        if i >= 7 and folded:
            offset = np.array([0, -2.05, 0])
            v = offset + Rotation.from_euler("x", -90, degrees=True).apply(v - offset)
        group = 0 if i < 2 else 1 if i < 5 else 2
        v = pivots[group] + spin([a, b, tool][group]).apply(v)
        v[:, 0] *= -1  # +X in the simulator points left on the sheet.
        links.append(trimesh.Trimesh(v, faces, process=False))
    return links, [(-x, z) for x, _, z in pivots]


def parts(pose, *, include_saddle=True, angles=None):
    """Every solid of the assembly, placed: fixed ones, then moving ones."""
    folded = pose == "folded"
    links, pivots = arm(folded, angles)
    joints = dict(zip(HUB_HALF, [(0, 723), (-261, 984), *pivots]))
    arcs = [trimesh.load(HERE / key / f"{key}-petg.stl") for key in ("s1", "s2", "s3")]
    for arc, height in zip(arcs, (462, 984, 984)):
        arc.apply_translation([0, 0, height])

    def pin(a, b, r):
        return trimesh.creation.cylinder(radius=r, segment=[a, b], sections=80)

    # Joint envelopes and saddle from the simulator. The two moving arcs and
    # arm turn as a unit about X at J1, including the wrist's depth offset.
    moving = [*arcs[1:], *links, pin([-261, 0, 975], [-261, 0, 993], 31), pin([0, -56, 1245], [0, 56, 1245], 8)]
    for sign in (-1, 1):
        moving.append(pin([0, sign * 55, 1245], [0, sign * 56.12, 1245], 26))
    if folded:
        fold = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0], [0, 0, 723])
        for part in moving:
            part.apply_transform(fold)
        joints = {key: (x, 1446 - z) for key, (x, z) in joints.items()}
    x = np.linspace(102, 190, 36)
    roof = 137 + np.where(x < 150, 20 * (x / 150) ** 3, 32 - (210 - x) ** 2 / 300)
    seat = Polygon([*zip(x, 462 - np.sqrt(309**2 - x**2)), *zip(x[::-1], roof[::-1])])
    saddle = trimesh.creation.extrude_polygon(seat, 104, engine="earcut")
    saddle.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
    saddle.apply_translation([0, 52, 0])
    fixed = ([saddle] if include_saddle else []) + [arcs[0], pin([-10, 0, 723], [10, 0, 723], 31)]
    return fixed, moving, joints, arcs


def build(pose, *, include_saddle=True):
    fixed, moving, joints, arcs = parts(pose, include_saddle=include_saddle)
    return trimesh.util.concatenate(fixed + moving), joints, arcs


@njit(cache=True)
def raster(points, faces, width, height):
    """Orthographic depth test across all triangles, including the inside of the lattice."""
    z = np.full((height, width), -1e5, np.float32)
    for i, j, k in faces:
        ax, ay, az = points[i]
        bx, by, bz = points[j]
        cx, cy, cz = points[k]
        det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(det) < 1e-9:
            continue
        for y in range(math.floor(min(ay, by, cy)), math.ceil(max(ay, by, cy)) + 1):
            for x in range(math.floor(min(ax, bx, cx)), math.ceil(max(ax, bx, cx)) + 1):
                u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / det
                v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / det
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1.000001:
                    z[y, x] = max(z[y, x], u * az + v * bz + (1 - u - v) * cz)
    return z


class Camera:
    def __init__(self, yaw, pitch):
        y, p = math.radians(yaw), math.radians(pitch)
        self.e = np.array([math.cos(p) * math.sin(y), -math.cos(p) * math.cos(y), math.sin(p)])
        r = np.cross([0, 0, 1], self.e)
        self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.e, self.r)

    def project(self, P):
        P = np.asarray(P, float)
        return np.stack([P @ self.r, P @ self.u, -(P @ self.e)], axis=-1)

    def xy(self, P):
        return float(np.dot(P, self.r)), float(np.dot(P, self.u))


def f2(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def section_marks(arcs, folded):
    # Snap each leader to a rib on the near face rather than the centre of a window.
    marks = {}
    for i, (arc, x, z) in enumerate(zip(arcs, [285, -236, -236], [462, 822, 1146]), 1):
        if folded and i > 1:
            z = 1446 - z
        near = arc.vertices[arc.vertices[:, 1] < -54]
        marks[f"S0{i}"] = near[np.argmin(np.linalg.norm(near - [x, -56, z], axis=1))]
    return marks
