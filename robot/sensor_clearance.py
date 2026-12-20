"""Camera sight lines and horizontal LiDAR occlusion in the two Nano S assembly poses.

Use the same Python environment as gen_views.py. Coordinates follow the drawing
(+X right, Z up). No optical noise, moving cables, covers or furniture.
"""
from math import atan2, cos, degrees, radians, sin

import numpy as np
import trimesh
from shapely import LineString, union_all

from gen_views import build


def sight_clear(triangles, origin, target):
    """Two-sided Möller–Trumbore test restricted to the open sight segment."""
    a, b, c = triangles.transpose(1, 0, 2)
    u, v = b - a, c - a
    direction = target - origin
    h = np.cross(direction, v)
    det = np.einsum("ij,ij->i", u, h)
    det[abs(det) < 1e-10] = np.nan
    r = origin - a
    f = np.einsum("ij,ij->i", r, h) / det
    q = np.cross(r, u)
    g = (q @ direction) / det
    t = np.einsum("ij,ij->i", v, q) / det
    return not np.any((f >= 0) & (g >= 0) & (f + g <= 1) & (t > 0) & (t < 1))


def grip_sight(body, joints):
    # The SO-101 tool points 83 degrees down on the deployed drawing.
    x, z = joints["J05"]
    wrist = np.array([x, 0, z])
    tool = np.array([cos(radians(83)), 0, -sin(radians(83))])
    target = wrist + 145 * tool
    x4, z4 = joints["J04"]
    forearm = np.array([x4 - x, 0, z4 - z]) / 340
    for name, axis, distance in [("forearm", forearm, 90), ("wrist", tool, 40)]:
        centre = wrist + distance * axis + [0, 60, 0]
        # Sample across the proposed viewing aperture, not calibrated lens centres.
        across = np.cross(axis, [0, 1, 0])
        visible = sum(sight_clear(body.triangles, centre + d * across, target) for d in (-10, 0, 10))
        print(f"{name:8} {np.linalg.norm(target-centre):.1f} mm  clear {visible}/3")


def scanner_gap(stowed, x):
    """Lower bound on vertical clearance during J1 rotation with J2 neutral."""
    # X is invariant. Include entire triangles touching the 55.6 mm strip.
    # Max radius occurs at a vertex. The C1 top is 41.3 mm above its seat.
    triangles = stowed.triangles
    xs = triangles[:, :, 0]
    strip = (xs.min(axis=1) <= x + 27.8) & (xs.max(axis=1) >= x - 27.8)
    points = triangles[strip].reshape(-1, 3)
    radius = np.hypot(points[:, 1], points[:, 2] - 723)
    return 723 - radius.max() - (152.2 + 41.3)


def section(body, pose, height):
    # Portrait D435i on the outside of S3. Rotate with S3 about J1.
    camera = trimesh.creation.box([25, 25, 90])
    camera.apply_transform(trimesh.transformations.rotation_matrix(radians(36), [0, 1, 0]))
    camera.apply_translation([-55, -72, 1233])
    if pose == "folded":
        camera.apply_transform(trimesh.transformations.rotation_matrix(radians(180), [1, 0, 0], [0, 0, 723]))
    return trimesh.intersections.mesh_plane(body + camera, [0, 0, 1], [0, 0, height])


def shadow(edges, x):
    # All tested scanner origins are beyond the section, on its centreline.
    sign = 1 if x < 0 else -1
    assert ((edges[:, :, 0] - x) * sign > 0).all()
    spans = []
    for edge in edges:
        a, b = [degrees(atan2(py, sign * (px - x))) for px, py, _ in edge]
        if a != b:
            spans.append(LineString([(a, 0), (b, 0)]))
    merged = union_all(spans)
    return merged.bounds[0], merged.bounds[2], merged.length


if __name__ == "__main__":
    for pose in ("deployed", "folded"):
        body, joints, _ = build(pose)
        if pose == "deployed":
            grip_sight(body, joints)
        else:
            print(f"J1 sweep, X=-275 mm: vertical gap >= {scanner_gap(body, -275):.2f} mm")
        edges = section(body, pose, 182)
        for x in (-275, -245, -200, 245):
            lo, hi, total = shadow(edges, x)
            print(f"{pose:8} X={x:+d} mm  {lo:+.1f}° … {hi:+.1f}°  blocked {total:.1f}°")
