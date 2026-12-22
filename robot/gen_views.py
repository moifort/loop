"""Generate Nano's deployed and folded assembly drawings in nano-bom.html.

uv run --python 3.13 --with numpy --with scipy --with shapely --with scikit-image --with trimesh --with numba --with mapbox-earcut python gen_views.py
Add --with cadquery-ocp==8.0.1.1 and pass the goBILDA assembly STEP from
gen_chassis.py to regenerate the tray. Otherwise retain its SVG projections.
"""

import base64
import itertools
import json
import math
import pathlib
import re
import sys

import numpy as np
import trimesh
from numba import njit
from scipy.spatial.transform import Rotation
from shapely import LineString, MultiPoint, Polygon, union_all
from skimage.measure import find_contours

from gen_blueprints import outline, paint, place, servo, shoulder_drive
from gen_s1_plan import PX, trace

HERE = pathlib.Path(__file__).parent
PAGE = HERE / "nano-bom.html"
K = 0.36
BASE_HALF, WHEEL_Y = 135, 102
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


def render(view, mesh):
    cam = view.cam
    name = {FACE: "face", SIDE: "side", ISO: "iso"}[cam]
    # Show the chassis underneath the dashed outline of the removable cover.
    view.s.add(f'<g transform="translate({f2(view.ox)} {f2(view.oy)}) scale({K})">')
    view.s.add(f'<use href="#tray-{name}"/>')
    shell = np.array(outline("B01").exterior.coords)
    rings = []
    for angle in np.linspace(-np.pi / 2, np.pi / 2, 20):
        y = 93 * np.sign(angle) + 42 * np.sin(angle)
        ring = np.column_stack(
            (shell[:, 0] * (283 + 42 * np.cos(angle)) / 325, np.full(len(shell), y), shell[:, 1])
        )
        rings.append(cam.project(ring)[:, :2] * [1, -1])
    envelope = union_all(
        [Polygon(r).buffer(0) for r in rings]
        + [
            MultiPoint([a[i], a[i + 1], b[i], b[i + 1]]).convex_hull
            for a, b in itertools.pairwise(rings)
            for i in range(len(shell) - 1)
        ]
    ).simplify(0.45)
    view.s.add('<g stroke-dasharray="10 7">' + paint(envelope, "none", "#747474", 2.4) + "</g></g>")

    p = cam.project(mesh.vertices) * [1, -1, -1]
    x, y = p[:, :2].min(0) - 2
    p[:, :2] = (p[:, :2] - [x, y]) * PX
    width, height = np.ceil(p[:, :2].max(0)).astype(int) + 8
    depth = raster(p, mesh.faces, width, height)
    mask = depth > -1e4
    # White silhouette masks the tray where the robot overlaps it in projection.
    paths = []
    for loop in find_contours(mask, 0.5):
        line = LineString(loop[:, ::-1] / PX).simplify(0.4)
        if line.length > 3:
            paths.append("M" + " ".join(f"{u:.1f},{v:.1f}" for u, v in line.coords) + "Z")
    view.s.add(f'<g transform="translate({f2(view.ox + x * K)} {f2(view.oy + y * K)}) scale({K})">')
    view.s.add(f'<path class="outline" fill="white" fill-rule="evenodd" stroke-width="3.1" d="{"".join(paths)}"/>')
    view.s.add(f'<path class="rims" stroke-width="1.85" d="{trace(depth, interior=True)}"/></g>')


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


# ---------------------------------------------------------------- drawing
def f2(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def fr(v):
    return f"{v:,.1f}".replace(",", " ").replace(".", ",").removesuffix(",0")


class Sheet:
    def __init__(self):
        self.out = []

    def add(self, s):
        self.out.append(s)

    def line(self, a, b, color="#666", w=1, dash="none"):
        self.add(
            f'<path d="M{f2(a[0])} {f2(a[1])}L{f2(b[0])} {f2(b[1])}" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
        )

    def text(self, p, s, size=15, anchor="middle", rot=0, pid=None):
        extra = f' data-id="{pid}"' if pid else ""
        self.add(
            f'<text transform="translate({f2(p[0])} {f2(p[1])}) rotate({f2(rot)})" font-size="{size}" fill="#111" '
            f'stroke="none" font-weight="570" text-anchor="{anchor}"{extra}>{s}</text>'
        )


class View:
    """One projected view placed on a sheet: world mm -> sheet px."""

    def __init__(self, sheet, cam, ox, oy):
        self.s, self.cam, self.ox, self.oy = sheet, cam, ox, oy

    def p(self, P):
        x, y = self.cam.xy(P)
        return (self.ox + x * K, self.oy - y * K)

    def dim(self, A, B, off, value=None, text_side=1):
        """Aligned dimension between world points A and B, offset by the world vector off."""
        A, B, off = (np.array(v, float) for v in (A, B, off))
        a, b = self.p(A), self.p(B)
        a2, b2 = self.p(A + off), self.p(B + off)
        L = math.dist(a2, b2)
        if L < 1:
            return
        u = ((b2[0] - a2[0]) / L, (b2[1] - a2[1]) / L)
        o = (a2[0] - a[0], a2[1] - a[1])
        ol = math.hypot(*o) or 1
        on = (o[0] / ol, o[1] / ol)
        for p, q in ((a, a2), (b, b2)):
            gap = (p[0] + on[0] * 4, p[1] + on[1] * 4)
            self.s.line(gap, (q[0] + on[0] * 6, q[1] + on[1] * 6), "#999", 0.9)
            self.s.line(
                (q[0] - 5 * (u[0] - u[1]), q[1] - 5 * (u[1] + u[0])),
                (q[0] + 5 * (u[0] - u[1]), q[1] + 5 * (u[1] + u[0])),
                "#666",
                1.8,
            )
        self.s.line(a2, b2)
        ang = math.degrees(math.atan2(u[1], u[0]))
        if ang > 90.1:
            ang -= 180
        elif ang < -89.9:
            ang += 180
        m = ((a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2)
        nrm = (math.sin(math.radians(ang)), -math.cos(math.radians(ang)))
        L3 = float(np.linalg.norm(B - A))
        value = value if value is not None else fr(round(L3) if abs(L3 - round(L3)) < 0.2 else L3)
        self.s.text(
            (
                m[0] + nrm[0] * 6 * text_side - (0 if text_side > 0 else nrm[0] * 12),
                m[1] + nrm[1] * 6 * text_side + (0 if text_side > 0 else -nrm[1] * 12),
            ),
            value,
            15,
            "middle",
            ang,
        )

    def label(self, P, dx, dy, s, pid):
        x, y = self.p(P)
        self.s.add(f'<circle cx="{f2(x)}" cy="{f2(y)}" r="2.6" fill="#111" stroke="none"/>')
        self.s.line((x, y), (x + dx, y + dy), "#151515", 1)
        anchor = "start" if dx >= 0 else "end"
        self.s.text((x + dx + (4 if dx >= 0 else -4), y + dy + (5 if dy >= 0 else -3)), s, 16, anchor, pid=pid)

    def centre(self, P, size=34):
        x, y = self.p(P)
        self.s.line((x - size / 2, y), (x + size / 2, y), "#777", 0.8, "10 3 2 3")
        self.s.line((x, y - size / 2), (x, y + size / 2), "#777", 0.8, "10 3 2 3")

    def axis(self, A, B):
        self.s.line(self.p(A), self.p(B), "#777", 0.8, "14 4 2 4")


FACE, SIDE, ISO = Camera(0, 0), Camera(90, 0), Camera(38, 22)


def extent(mesh, cam):
    corners = [[x, y, z] for x in (-325, 325) for y in (-135, 135) for z in (0, 169)]
    projected = cam.project(np.vstack((mesh.vertices, corners)))
    x, y = projected[:, :2].T
    return x.min(), x.max(), y.min(), y.max()


SECTIONS = {"S01": "S1", "S02": "S2", "S03": "S3", "B01": "B1"}


def section_marks(arcs, folded):
    # Snap each leader to a rib on the near face rather than the centre of a window.
    marks = {}
    for i, (arc, x, z) in enumerate(zip(arcs, [285, -236, -236], [462, 822, 1146]), 1):
        if folded and i > 1:
            z = 1446 - z
        near = arc.vertices[arc.vertices[:, 1] < -54]
        marks[f"S0{i}"] = near[np.argmin(np.linalg.norm(near - [x, -56, z], axis=1))]
    return marks


def arm_detail(view, joints, folded):
    # Project the two removable covers from cover() in nano-s.html.
    # Their dashed envelopes leave the bare SO-101 links visible.
    for a, b, x0, x1, slope, h, depth in [
        ("J03", "J04", 26, 340, 0.074, 24, 33),
        ("J04", "J05", 40, 281, -0.0153, 22, 29),
    ]:
        start = np.array(joints[a])
        axis = np.array(joints[b]) - start
        axis /= np.linalg.norm(axis)
        normal = np.array([axis[1], -axis[0]]) * (-1 if folded else 1)
        radius = h - 3
        ring = LineString([(x0 + radius, 0), (x1 - radius, 0)]).buffer(radius)
        points = []
        for u, v in ring.exterior.coords:
            x, z = start + axis * u + normal * (v + u * slope)
            for y in (-depth, depth):
                points.append(view.p((x, y, z)))
        view.s.add(
            '<g stroke-dasharray="3 2">' + paint(MultiPoint(points).convex_hull, "none", "#686868", 0.78) + "</g>"
        )

    # The proposed Feetech installation is a cutaway, as on the arm sheet.
    # Map each axial drawing into the front plane of the corresponding joint.
    for joint, previous in [("J03", None), ("J04", "J03"), ("J05", "J04")]:
        x, z = joints[joint]
        if previous:
            prev_x, prev_z = joints[previous]
            angle = math.degrees(math.atan2(prev_z - z, x - prev_x))
            art = place(servo(joint == "J04"), 0, 0, 1, angle)
        else:
            art = place(shoulder_drive(), -125, -152)
        art = art.replace('stroke-width=".32"', 'stroke-width="1.25"')
        u, v = view.p((x, -HUB_HALF[joint], z))
        dx, dy = view.cam.xy((1, 0, 0))
        _, up = view.cam.xy((0, 0, 1))
        sy = -1 if folded and not previous else 1
        view.s.add(f'<g transform="matrix({dx * K} {-dy * K} 0 {up * K * sy} {u} {v})">{art}</g>')


def sheet(pose):
    mesh, J, arcs = build(pose)
    marks_s = section_marks(arcs, pose == "folded")
    top = max(arcs, key=lambda arc: arc.bounds[1, 2])
    zmax = round(top.bounds[1, 2])
    top_pt = top.vertices[top.vertices[:, 2].argmax()]
    fx0, fx1, _, _ = extent(mesh, FACE)
    xmax = fx1
    sh = Sheet()
    ix0, ix1, iy0, iy1 = extent(mesh, ISO)
    ground = 88 + max(zmax, iy1 - iy0 - 20) * K
    gap = 85

    # Face
    face = View(sh, FACE, 110 - fx0 * K, ground)
    sh.add(f'<g id="face-{pose}">')
    render(face, mesh)
    arm_detail(face, J, pose == "folded")
    sh.add("</g>")
    sh.line((face.ox + (fx0 - 130) * K, ground), (face.ox + (fx1 + 40) * K, ground), "#151515", 1.6)
    face.axis((0, 0, -20), (0, 0, zmax + 30))
    for x, z in J.values():
        face.centre((x, 0, z))
    face.dim((-325, 0, 0), (325, 0, 0), (0, 0, -75))
    face.dim((-250, 0, 48), (250, 0, 48), (0, 0, -48 - 150))
    xl = min(fx0, -325)
    face.dim((xl, 0, 0), (xl, 0, zmax), (-160, 0, 0))
    sh.line(face.p((xl - 74, 0, zmax)), face.p(top_pt), "#999", 0.9)
    if pose == "deployed":
        face.dim((-325, 0, zmax), (xmax, 0, zmax), (0, 0, 132))
        face.dim((J["J03"][0], 0, J["J03"][1]), (J["J04"][0], 0, J["J04"][1]), (40, 0, 95))
        face.dim((J["J04"][0], 0, J["J04"][1]), (J["J05"][0], 0, J["J05"][1]), (60, 0, 115))
        face.dim((xmax + 60, 0, 0), (xmax + 60, 0, J["J01"][1]), (0, 0, 0))
        face.dim((xmax + 140, 0, 0), (xmax + 140, 0, J["J03"][1]), (0, 0, 0))
        face.label((0, -31, 723), 60, -40, "J1", "J01")
        face.label((-261, -31, J["J02"][1]), 48, -22, "J2", "J02")
        face.label((-16, -56, 1258), -58, -16, "J3", "J03")
        face.label((J["J04"][0] + 14, -40, J["J04"][1] - 20), 28, 40, "J4", "J04")
        face.label((J["J05"][0] + 14, -31, J["J05"][1] - 20), 30, 36, "J5", "J05")
        face.label((690, -14, 850), -60, 60, "J6 / J7", "J06")
        face_s = {"S01": (40, 30), "S02": (-30, 30), "S03": (-30, -30), "B01": (-76, -35)}
    else:
        face.dim((xmax + 200, 0, 0), (xmax + 200, 0, J["J01"][1]), (0, 0, 0))
        face.label((0, -31, 723), 60, -30, "J1", "J01")
        face.label((-261, -31, J["J02"][1]), -22, -35, "J2", "J02")
        face.label((16, -56, 188), 70, 10, "J3", "J03")
        face.label((J["J04"][0] - 16, -40, J["J04"][1] + 16), -16, -84, "J4", "J04")
        face.label((J["J05"][0] + 16, -31, J["J05"][1] + 16), 50, -30, "J5", "J05")
        face_s = {"S01": (34, 30), "S02": (-30, -30), "S03": (-42, 18), "B01": (-87, -8)}
        # Outer diameter of the closed ring, drawn across it at 45 degrees.
        r, cx, cz = 309, 0, 462
        c45 = math.cos(math.radians(45))
        a, b = face.p((cx - r * c45, 0, cz - r * c45)), face.p((cx + r * c45, 0, cz + r * c45))
        sh.line(a, b, "#151515", 1)
        for q in (a, b):
            sh.line((q[0] - 6, q[1]), (q[0] + 6, q[1]), "#666", 1.8)
        t = face.p((cx + r * c45 * 0.45, 0, cz + r * c45 * 0.45))
        sh.text((t[0] - 5, t[1] - 5), f"Ø {fr(round(2 * r))}", 15, "middle", -45)
    for pid, (dx, dy) in face_s.items():
        face.label(marks_s.get(pid, (-110, -70, 82)), dx, dy, SECTIONS[pid], pid)
    face.label((261, -102, 69), 30, -44, "R1", "R01")
    a, b = J["J03"], J["J04"]
    arm_mid = ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)
    if pose == "deployed":
        face.label(arm_mid, 24, 55, "A", "ARM")
    else:
        face.label((a[0] * 0.7 + b[0] * 0.3, 0, a[1] * 0.7 + b[1] * 0.3), 34, -28, "A", "ARM")
    face_right = face.ox + (fx1 + (230 if pose == "deployed" else 260)) * K
    sh.text(((face.ox + (fx0 + fx1) / 2 * K), ground + 200 * K + 40), "Face", 16)

    # Profile, seen from the right
    sx0, sx1, _, _ = extent(mesh, SIDE)
    side = View(sh, SIDE, face_right + gap - sx0 * K, ground)
    render(side, mesh)
    sh.line((side.ox + (sx0 - 60) * K, ground), (side.ox + (sx1 + 60) * K, ground), "#151515", 1.6)
    side.axis((0, 0, -20), (0, 0, zmax + 30))
    for jid, (x, z) in J.items():
        h = HUB_HALF[jid]
        side.axis((0, -h - 14, z), (0, h + 14, z))
    side.dim((0, -BASE_HALF, 0), (0, BASE_HALF, 0), (0, 0, -75))
    side.dim((0, -WHEEL_Y, 0), (0, WHEEL_Y, 0), (0, 0, -140))
    side.dim((0, -BASE_HALF, 0), (0, -BASE_HALF, zmax), (0, -60, 0))
    side.dim((0, -56, zmax), (0, 56, zmax), (0, 0, 75))
    # Leaders on the right, spread so labels never overlap.
    marks = [(side.p((0, HUB_HALF[j], J[j][1])), j) for j in J]
    marks += [(side.p((0, 56, marks_s[pid][2])), pid) for pid in ("S01", "S02", "S03")]
    marks.append((side.p((0, 54, 74)), "B01"))
    marks.sort(key=lambda m: -m[0][1])
    ys = [m[0][1] for m in marks]
    for _ in range(50):
        for i in range(1, len(ys)):
            if ys[i - 1] - ys[i] < 24:
                mid = (ys[i - 1] + ys[i]) / 2
                ys[i - 1], ys[i] = mid + 12, mid - 12
    lx = side.ox + (BASE_HALF + 70) * K
    for ((x, y), j), ly in zip(marks, ys):
        sh.add(f'<circle cx="{f2(x)}" cy="{f2(y)}" r="2.6" fill="#111" stroke="none"/>')
        sh.line((x, y), (lx - 14, ly), "#151515", 1)
        sh.line((lx - 14, ly), (lx, ly), "#151515", 1)
        sh.text((lx + 4, ly + 5), SECTIONS.get(j, "J" + j[2]), 16, "start", pid=j)
    sh.text((side.ox + (sx0 + sx1) / 2 * K, ground + 200 * K + 40), "Profil", 16)
    side_right = side.ox + (sx1 + 260) * K

    # 3/4 view
    iso = View(sh, ISO, side_right + gap - ix0 * K + 40, ground - 20 + iy0 * K)
    render(iso, mesh)
    arm_detail(iso, J, pose == "folded")
    iso.dim((-325, -BASE_HALF, 0), (325, -BASE_HALF, 0), (0, -110, 0))
    iso.dim((325, -BASE_HALF, 0), (325, BASE_HALF, 0), (110, 0, 0))
    iso.dim((-325, -BASE_HALF, 0), (-325, -BASE_HALF, zmax), (-165, 0, 0))
    iso.s.line(iso.p((-325, -BASE_HALF, zmax)), iso.p(top_pt), "#999", 0.9)
    labels = {
        "deployed": {"J01": (-52, 23), "J02": (48, -12), "J03": (-40, -36), "J04": (36, -40), "J05": (40, -30)},
        "folded": {"J01": (55, -34), "J02": (-23, 24), "J03": (85, 10), "J04": (-42, -94), "J05": (55, -65)},
    }[pose]
    for jid, (dx, dy) in labels.items():
        x, z = J[jid]
        iso.label((x, -HUB_HALF[jid], z), dx, dy, "J" + jid[2], jid)
    iso_s = {
        "deployed": {"S01": (50, 20), "S02": (-50, 10), "S03": (-50, -10), "B01": (-91, -34)},
        "folded": {"S01": (50, 20), "S02": (-50, -10), "S03": (-40, 23), "B01": (-91, -34)},
    }[pose]
    for pid, (dx, dy) in iso_s.items():
        iso.label(marks_s.get(pid, (-85, -70, 89)), dx, dy, SECTIONS[pid], pid)
    iso.label(arm_mid, *((18, 54) if pose == "deployed" else (24, 21)), "A", "ARM")
    iso.label((250, 102, 48), 66, -33, "R1", "R01")
    sh.text((iso.ox + (ix0 + ix1) / 2 * K, ground + 200 * K + 40), "Trois quarts", 16)
    width = iso.ox + ix1 * K + 104
    height = ground + 200 * K + 60
    return sh, width, height, zmax


def figure(pose, title):
    sh, w, h, zmax = sheet(pose)
    body = "\n".join(sh.out)
    return zmax, (
        f'<figure class="figure inline-zoom">\n<div class="zoombar" role="group" aria-label="Zoom · {title}">'
        f'<button type="button" data-step="1" aria-label="Zoomer">+</button>'
        f'<button type="button" data-step="-1" aria-label="Dézoomer">−</button>'
        f'<button type="button" data-step="0" aria-label="Revenir au plan entier" title="Plan entier">'
        f'<svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.6">'
        f'<path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4"/></svg></button></div>\n<div class="viewport">'
        f'<svg class="art" role="img" aria-label="{title} · face, profil et 3/4 cotés" '
        f'viewBox="0 15 {f2(w)} {f2(h - 15)}" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#151515" '
        f'stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">\n{body}\n</svg></div>\n</figure>'
    )


def base_views(filename):
    from gen_chassis import chassis, read_step, visible_edges

    shape = chassis(read_step(filename))
    for name, cam in [("face", FACE), ("side", SIDE), ("iso", ISO)]:
        edges = visible_edges(shape, cam.e, cam.r)
        main, detail = [], []
        for edge in edges.geoms:
            if edge.length > 0.65:
                lines = main if edge.length > 26 else detail
                lines.append("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in edge.simplify(0.18).coords))
        yield f'<g id="tray-{name}" stroke="#161616" fill="none" stroke-width="1.25"><path d="{"".join(detail)}"/><path stroke-width="2.3" d="{"".join(main)}"/></g>'


def main():
    html = PAGE.read_text()
    if len(sys.argv) > 1:
        trays = "\n".join(base_views(sys.argv[1]))
    else:
        trays = re.search(r"<!-- trays:start -->(.*?)<!-- trays:end -->", html, re.DOTALL)[1]
    assert trays.count('id="tray-') == 3
    high, deployed = figure("deployed", "Déployé")
    low, folded = figure("folded", "Replié")
    html, count = re.subn(
        r"<span>Hauteur(?: du plan| du S)?</span><b>[0-9 /]+ mm</b>",
        f"<span>Hauteur du S</span><b>{fr(low)} / {fr(high)} mm</b>",
        html,
    )
    assert count == 1
    # The orbit view is written in the page itself, its meshes come from gen_plan_3d.py.
    orbit = re.search(r"<!-- orbit:start -->.*?<!-- orbit:end -->", html, re.DOTALL)[0]
    section = (
        '<section id="ensemble">\n<div class="bar"><h2>Plan</h2><a href="#capteurs">Capteurs ↓</a></div>\n'
        "<!-- Adapted SO-101 projections from nano-s.html. TheRobotStudio, SO-ARM100, Apache 2.0. See nano-s.html for source and license. -->\n"
        f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><!-- trays:start -->{trays}<!-- trays:end --></defs></svg>\n'
        + deployed
        + "\n"
        + orbit
        + "\n"
        + folded
        + "\n</section>"
    )
    block = f"<!-- views:start -->\n{section}\n<!-- views:end -->"
    html, n = re.subn(r"<!-- views:start -->.*?<!-- views:end -->", lambda m: block, html, flags=re.DOTALL)
    assert n == 1
    PAGE.write_text(html)


if __name__ == "__main__":
    main()
