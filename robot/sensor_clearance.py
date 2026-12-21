"""Camera sight lines and horizontal LiDAR occlusion in the two Nano S assembly poses.

Use the same Python environment as gen_views.py. Coordinates follow the drawing
(+X right, Z up). No optical noise, moving cables, covers or furniture.
"""
from math import atan2, cos, degrees, radians, sin, tan

import numpy as np
import trimesh
from numba import njit, prange
from scipy.spatial import cKDTree
from shapely import LineString, union_all

from gen_s1 import smooth_max
from gen_views import arm, build

V01_THETA = 135.0  # Degrees on S3 inner arc (origin at J2-level arc centre Z=984).
V01_RECESS = 8.0   # mm behind inner skin R213 -> lens plane at R221, body R221..R251.
V01_PITCH = 180.0 - V01_THETA  # Natural inward normal of the inner arch (45° down).


@njit(parallel=True)
def _ray_distances(triangles, origins, dirs):
    """Nearest two-sided Möller–Trumbore intersection distance per ray."""
    n_rays = origins.shape[0]
    n_tris = triangles.shape[0]
    out = np.full(n_rays, np.inf)
    for r in prange(n_rays):
        ox, oy, oz = origins[r, 0], origins[r, 1], origins[r, 2]
        dx, dy, dz = dirs[r, 0], dirs[r, 1], dirs[r, 2]
        best = np.inf
        for i in range(n_tris):
            ax, ay, az = triangles[i, 0, 0], triangles[i, 0, 1], triangles[i, 0, 2]
            ux, uy, uz = triangles[i, 1, 0] - ax, triangles[i, 1, 1] - ay, triangles[i, 1, 2] - az
            vx, vy, vz = triangles[i, 2, 0] - ax, triangles[i, 2, 1] - ay, triangles[i, 2, 2] - az
            hx = dy * vz - dz * vy
            hy = dz * vx - dx * vz
            hz = dx * vy - dy * vx
            det = ux * hx + uy * hy + uz * hz
            if abs(det) < 1e-10:
                continue
            inv = 1.0 / det
            rx, ry, rz = ox - ax, oy - ay, oz - az
            f = (rx * hx + ry * hy + rz * hz) * inv
            if f < 0.0 or f > 1.0:
                continue
            qx = ry * uz - rz * uy
            qy = rz * ux - rx * uz
            qz = rx * uy - ry * ux
            g = (dx * qx + dy * qy + dz * qz) * inv
            if g < 0.0 or f + g > 1.0:
                continue
            t = (vx * qx + vy * qy + vz * qz) * inv
            if t > 0.0 and t < best:
                best = t
        out[r] = best
    return out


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


def scene_fit():
    """Verify flush S3 inner-arch housing fit and 90° stereo cone clearance."""
    vs = np.linspace(0.0, 56.0, 561)
    u_front = -48.0 + V01_RECESS
    width_at_front = 2.0 * vs[smooth_max(abs(u_front) - 48.0, vs - 56.0, 32.0) <= 0].max()
    back_gap = 37.0 - (u_front + 30.0)  # To inner face of outer 11 mm wall (u=+37).
    # Extreme 45° stereo ray from outer IR aperture edge (baseline 50 mm, aperture r=4.5 mm -> Y=29.5 mm).
    us = np.linspace(-48.0, 0.0, 481)
    exit_y = 0.0
    for du in np.linspace(0.0, V01_RECESS, 81):
        u_ray = u_front - du
        y_ray = 29.5 + du * tan(radians(45.0))
        skin_u = us[smooth_max(np.abs(us) - 48.0, y_ray - 56.0, 32.0) <= 0].min()
        if u_ray <= skin_u:
            exit_y = y_ray
            break
    print(
        f"V01 fit  recess={V01_RECESS:.0f} mm  S3 width={width_at_front:.1f} mm (body 90 mm)  "
        f"back gap={back_gap:.0f} mm  90° cone width={2 * exit_y:.1f} mm (window 80 mm)"
    )


def scene_sight(body_deployed, arcs_folded):
    """Check V01 RGB/Depth FOV clearance in deployed pose and arm clearance when folded."""
    tris = np.ascontiguousarray(body_deployed.triangles, dtype=np.float64)
    th = radians(V01_THETA)
    # Start rays 5 mm ahead of the inner skin R213 on the optical axis.
    skin = np.array([213.0 * cos(th), 0.0, 984.0 + 213.0 * sin(th)])
    p = radians(V01_PITCH)
    fwd = np.array([cos(p), 0.0, -sin(p)])
    right = np.array([0.0, -1.0, 0.0])
    up = np.cross(right, fwd)
    for label, hfov, vfov in [("RGB 86x55", 86.0, 55.0), ("Depth 90x65", 90.0, 65.0)]:
        us = np.linspace(-tan(radians(hfov / 2)), tan(radians(hfov / 2)), 19)
        vs = np.linspace(-tan(radians(vfov / 2)), tan(radians(vfov / 2)), 13)
        dirs = np.array([fwd + uu * right + vv * up for vv in vs for uu in us], dtype=np.float64)
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        dists = _ray_distances(tris, skin + dirs * 5.0, dirs)
        clear = 100.0 * (dists > 1500.0).mean()
        near = 100.0 * (dists < 180.0).mean()
        print(f"V01 {label:11s}  clear {clear:5.1f}%  S3 self-clip {near:4.1f}%")

    # Folded clearance from the flush window (80 mm wide at R213) to the stowed arm.
    links_fld, _ = arm(True)
    fold_tf = trimesh.transformations.rotation_matrix(radians(180.0), [1, 0, 0], [0, 0, 723])
    for link in links_fld:
        link.apply_transform(fold_tf)
    stowed_arm = trimesh.util.concatenate(links_fld)
    z_fld = 1446.0 - skin[2]
    pts = np.array([[skin[0], y, z_fld] for y in np.linspace(-40.0, 40.0, 17)])
    arm_gap = cKDTree(stowed_arm.vertices).query(pts)[0].min()
    s12_gap = cKDTree(np.vstack([arcs_folded[0].vertices, arcs_folded[1].vertices])).query(pts)[0].min()
    print(f"V01 folded ({skin[0]:.1f}, 0, {z_fld:.1f})  gap to arm {arm_gap:.1f} mm  gap to S1/S2 {s12_gap:.1f} mm")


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


def scanner_gap(stowed, x, seat=152.2):
    """Lower bound on vertical clearance during J1 rotation with J2 neutral."""
    # X is invariant. Include entire triangles touching the 55.6 mm strip.
    # Max radius occurs at a vertex. The C1 top is 41.3 mm above its seat.
    triangles = stowed.triangles
    xs = triangles[:, :, 0]
    strip = (xs.min(axis=1) <= x + 27.8) & (xs.max(axis=1) >= x - 27.8)
    points = triangles[strip].reshape(-1, 3)
    radius = np.hypot(points[:, 1], points[:, 2] - 723)
    return 723 - radius.max() - (seat + 41.3)


def section(body, height):
    # V01 is flush inside S3's R213/R309 x 112 envelope: no external protrusion at the scan plane.
    return trimesh.intersections.mesh_plane(body, [0, 0, 1], [0, 0, height])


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


def recessed_scan():
    """Horizontal beam at Z153 through an ideal, unobstructed optical band."""
    # The B1 cheeks and the seat replace the old simulator saddle at this height.
    footprints = [(112, 188, 56.5, 61.5), (112, 188, -61.5, -56.5), (114, 178, -22, 22)]
    walls = []
    for a, b, c, d in footprints:
        loop = [(a, c, 153), (b, c, 153), (b, d, 153), (a, d, 153), (a, c, 153)]
        walls.extend(zip(loop, loop[1:]))
    for pose in ("deployed", "folded"):
        body, _, _ = build(pose, include_saddle=False)
        edges = np.concatenate((section(body, 153), np.array(walls)))
        print("V05", pose, "blocked", shadow(edges, -260))
        if pose == "folded":
            print("J1 vertical gap", scanner_gap(body, -260, 123.2))


if __name__ == "__main__":
    recessed_scan()
    scene_fit()
    deployed, joints_dep, _ = build("deployed")
    folded, _, arcs_fld = build("folded")
    scene_sight(deployed, arcs_fld)
    grip_sight(deployed, joints_dep)
    print(f"J1 sweep, X=-275 mm: vertical gap >= {scanner_gap(folded, -275):.2f} mm")
    for pose, body in [("deployed", deployed), ("folded", folded)]:
        edges = section(body, 182)
        for x in (-275, -245, -200, 245):
            lo, hi, total = shadow(edges, x)
            print(f"{pose:8} X={x:+d} mm  {lo:+.1f}° … {hi:+.1f}°  blocked {total:.1f}°")
