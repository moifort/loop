"""Generate high-detail technical sensor views (upper section + sculpted
gripper with flush-inlaid V02) with true 3D-projected FOV cones across Face,
Profil and Trois quarts, and update the sensor sheets in robot/nano-bom.html.

Run from robot/:
uv run --python 3.13 --with numpy --with scipy --with shapely --with scikit-image \
    --with trimesh --with numba --with mapbox-earcut --with manifold3d python gen_capteurs.py
"""
import csv
import math
import pathlib

import numpy as np
import trimesh
from scipy.spatial.transform import Rotation
from shapely import LineString, MultiPoint
from skimage.measure import find_contours

import sensor_details as details
import nano_arm as hand
from nano_arm import loft_superellipse
from gen_s1_plan import trace
from gen_views import Camera, arm, f2, raster
from sensor_clearance import V01_PITCH, V01_RECESS, V01_THETA

HERE = pathlib.Path(__file__).parent
OUT_PAGE = HERE / "nano-bom.html"

# Proposed RGB module envelope. The lens and near focus require bench tests.
V02_PALM_POS = hand.PALM_LENS
V02_GRASP = np.array([hand.GRASP_X, 0.0, 0.0])
V02_FOV = (100.0, 68.0)                     # Horizontal x Vertical RGB FOV (deg)
V01_FOV_RGB = (86.0, 55.0)
V01_FOV_DEPTH = (90.0, 65.0)

BLUE = "#075ca8"
TEAL = "#0b7a75"


def palm_right():
    axis = np.cross([0, 0, 1], V02_GRASP - V02_PALM_POS)
    return axis / np.linalg.norm(axis)


# Frozen geometry for the historical camera trials and MuJoCo benchmarks.
def sculpted_finger(upper=False, opening=23):
    """Sleek tapered luxury finger with smooth organic cross-sections and subtle inner pad."""
    if not upper:
        st = [
            (74.0,  0.0, -14.2, 19.5, 8.2, 3.0),
            (85.0,  0.0, -16.8, 17.6, 7.2, 2.8),
            (100.0, 0.0, -16.5, 15.2, 6.3, 2.6),
            (116.0, 0.0, -14.2, 13.0, 5.4, 2.4),
            (132.0, 0.0, -11.0, 11.2, 4.6, 2.3),
            (148.0, 0.0,  -7.6,  9.8, 3.9, 2.2),
            (159.0, 0.0,  -5.3,  8.2, 3.1, 2.1),
            (164.5, 0.0,  -4.2,  5.8, 2.2, 2.0),
            (166.5, 0.0,  -3.8,  2.6, 1.2, 2.0),
        ]
    else:
        st = [
            (74.0,  0.0,  15.2, 19.5, 8.0, 3.0),
            (85.0,  0.0,  17.4, 17.6, 7.0, 2.8),
            (100.0, 0.0,  17.0, 15.2, 6.2, 2.6),
            (116.0, 0.0,  14.6, 13.0, 5.3, 2.4),
            (132.0, 0.0,  11.4, 11.2, 4.5, 2.3),
            (148.0, 0.0,   7.9,  9.8, 3.8, 2.2),
            (159.0, 0.0,   5.6,  8.2, 3.0, 2.1),
            (164.5, 0.0,   4.5,  5.8, 2.1, 2.0),
            (166.5, 0.0,   4.0,  2.6, 1.2, 2.0),
        ]
    m = loft_superellipse(st, n_ring=52)
    if upper:
        hinge = np.array([84.5, 0.0, 15.5])
        rot = Rotation.from_euler("y", -opening, degrees=True)
        m.vertices = hinge + rot.apply(m.vertices - hinge)
    return m


def reference_parts(opening):
    """Monolithic sculpted Nano S gripper (J5 at X=0, J6 collar at X=56, flush V02 in palm at X=94,
    grasp center at X=145, fingertips at X=166.5)."""
    # 1. Satin-smooth tapered wrist cuff enclosing J5 & J6 drive (zero exposed screws)
    wrist = loft_superellipse([
        (-18.0, 0.0, 0.0, 14.0, 12.0, 2.4),
        (-13.0, 0.0, 0.0, 22.0, 17.5, 2.8),
        ( -4.0, 0.0, 0.0, 25.5, 19.8, 3.2),
        ( 18.0, 0.0, 0.0, 26.0, 20.4, 3.2),
        ( 42.0, 0.0, 0.0, 25.0, 20.0, 3.0),
        ( 51.5, 0.0, 0.0, 23.5, 19.3, 2.6),
        ( 53.5, 0.0, 0.0, 21.4, 18.0, 2.3),
    ], 64)

    # 2. Precision recessed anodized collar ring at J6 (Leica-style fine parting bezel)
    collar = loft_superellipse([
        (53.5, 0.0, 0.0, 20.6, 17.4, 2.1),
        (54.8, 0.0, 0.0, 23.4, 19.6, 2.2),
        (59.2, 0.0, 0.0, 23.4, 19.6, 2.2),
        (60.5, 0.0, 0.0, 20.8, 17.6, 2.1),
    ], 64)

    # 3. Sculpted monolithic teardrop palm (width 56 mm, height 48 mm) housing J7 + flush V02
    palm = loft_superellipse([
        (60.5, 0.0,  0.4, 22.8, 19.4, 2.5),
        (64.0, 0.0,  0.8, 27.0, 22.6, 3.0),
        (74.0, 0.0,  1.2, 28.0, 24.0, 3.2),
        (84.5, 0.0,  1.6, 25.8, 22.4, 3.0),
        (91.0, 0.0,  2.1, 21.0, 17.8, 2.8),
        (94.0, 0.0,  2.5, 15.5, 12.2, 2.6),
    ], 64)

    # 4. Flush machined pivot medallions at J5 (Y = +-26.5) and subtle J7 pivot bosses
    caps = [
        trimesh.creation.cylinder(radius=11.0, segment=[[0, -26.5, 0], [0, -24.5, 0]], sections=48),
        trimesh.creation.cylinder(radius=11.0, segment=[[0,  24.5, 0], [0,  26.5, 0]], sections=48),
        trimesh.creation.cylinder(radius=5.2,  segment=[[84.5, -24.0, 15.5], [84.5, -21.0, 15.5]], sections=36),
        trimesh.creation.cylinder(radius=5.2,  segment=[[84.5,  21.0, 15.5], [84.5,  24.0, 15.5]], sections=36),
    ]

    f_low = sculpted_finger(upper=False)
    f_up = sculpted_finger(upper=True, opening=opening)
    return (trimesh.util.concatenate([wrist, collar, *caps[:2]]),
            trimesh.util.concatenate([palm, *caps[2:], f_low]), f_up)


def gripper_parts(opening):
    moving = hand.jaw()
    rotation = Rotation.from_euler("y", -opening, degrees=True)
    moving.vertices = hand.HINGE + rotation.apply(moving.vertices - hand.HINGE)
    return hand.wrist(), hand.palm(), moving


def build_luxury_gripper_mesh():
    return trimesh.util.concatenate(gripper_parts(23))


def mesh_svg_paths(mesh, cam, ox, oy, scale, px=4.0, step_mm=1.5, tolerance=0.28):
    """Hidden-line CAD silhouette + interior rims matching gen_views.py / gen_s1_plan.py."""
    p = cam.project(mesh.vertices) * [1, -1, -1]
    x0, y0 = p[:, :2].min(0) - 2
    p[:, :2] = (p[:, :2] - [x0, y0]) * px
    w, h = np.ceil(p[:, :2].max(0)).astype(int) + 8
    depth = raster(p, mesh.faces, w, h)
    mask = depth > -1e4
    outlines = []
    for loop in find_contours(mask, 0.5):
        line = LineString(loop[:, ::-1] / px).simplify(tolerance)
        if line.length > 2.0:
            outlines.append("M" + " ".join(f"{u:.1f},{v:.1f}" for u, v in line.coords) + "Z")
    import gen_s1_plan
    old_px, old_step = gen_s1_plan.PX, gen_s1_plan.STEP
    gen_s1_plan.PX, gen_s1_plan.STEP = px, step_mm
    try:
        rims = trace(depth, interior=True)
    finally:
        gen_s1_plan.PX, gen_s1_plan.STEP = old_px, old_step
    tx, ty = ox + x0 * scale, oy + y0 * scale
    return tx, ty, "".join(outlines), rims


def proj_pt(cam, P, ox, oy, scale):
    x, y = cam.xy(P)
    return (ox + x * scale, oy - y * scale)


def poly_path(pts, close=True):
    s = "M" + "L".join(f"{f2(x)} {f2(y)}" for x, y in pts)
    return s + ("Z" if close else "")


def cone_corners(apex, fwd, right, hfov_deg, vfov_deg, length):
    fwd = np.asarray(fwd, float); fwd /= np.linalg.norm(fwd)
    right = np.asarray(right, float); right = right - np.dot(right, fwd) * fwd; right /= np.linalg.norm(right)
    up = np.cross(right, fwd); up /= np.linalg.norm(up)
    hw = length * math.tan(math.radians(hfov_deg / 2.0))
    hh = length * math.tan(math.radians(vfov_deg / 2.0))
    center = apex + fwd * length
    corners = [
        center - hw * right + hh * up,
        center + hw * right + hh * up,
        center + hw * right - hh * up,
        center - hw * right - hh * up,
    ]
    return corners, center


def draw_cone_svg(cam, ox, oy, scale, apex, fwd, right, hfov, vfov, length, color,
                  fill_opacity=0.10, edge_w=1.15, dash_base="5 3", draw_axis=True):
    corners, center = cone_corners(apex, fwd, right, hfov, vfov, length)
    ap2 = proj_pt(cam, apex, ox, oy, scale)
    c2 = [proj_pt(cam, c, ox, oy, scale) for c in corners]
    mid2 = proj_pt(cam, center, ox, oy, scale)
    hull = MultiPoint([ap2, *c2]).convex_hull
    out = ['<g class="cone">']
    if hasattr(hull, "exterior"):
        out.append(f'<path d="{poly_path(list(hull.exterior.coords)[:-1])}" fill="{color}" fill-opacity="{fill_opacity}" stroke="none"/>')
    rays = "".join(f"M{f2(ap2[0])} {f2(ap2[1])}L{f2(p[0])} {f2(p[1])}" for p in c2)
    out.append(f'<path d="{rays}" stroke="{color}" stroke-width="{edge_w}" opacity=".78" fill="none"/>')
    base_area = abs(sum(c2[i][0] * c2[(i + 1) % 4][1] - c2[(i + 1) % 4][0] * c2[i][1] for i in range(4)))
    if base_area > 8:
        out.append(f'<path d="{poly_path(c2)}" stroke="{color}" stroke-width="{edge_w * 0.9:.2f}" '
                   f'stroke-dasharray="{dash_base}" opacity=".62" fill="none"/>')
    else:
        dmax = max(((a, b) for i, a in enumerate(c2) for b in c2[i + 1:]),
                   key=lambda pair: math.hypot(pair[0][0] - pair[1][0], pair[0][1] - pair[1][1]))
        out.append(f'<path d="M{f2(dmax[0][0])} {f2(dmax[0][1])}L{f2(dmax[1][0])} {f2(dmax[1][1])}" '
                   f'stroke="{color}" stroke-width="{edge_w * 0.9:.2f}" stroke-dasharray="{dash_base}" opacity=".62" fill="none"/>')
    if draw_axis:
        out.append(f'<path d="M{f2(ap2[0])} {f2(ap2[1])}L{f2(mid2[0])} {f2(mid2[1])}" '
                   f'stroke="{color}" stroke-width="1.3" stroke-dasharray="8 5" opacity=".9" fill="none"/>')
    out.append("</g>")
    return "\n".join(out)


def box_faces_svg(cam, ox, oy, scale, center, fwd, right, dx, dy, dz,
                  fill="#eaf4ff", stroke=BLUE, sw=1.4, dash=None, front_pill=False, lenses=None):
    fwd = np.asarray(fwd, float); fwd /= np.linalg.norm(fwd)
    right = np.asarray(right, float); right = right - np.dot(right, fwd) * fwd; right /= np.linalg.norm(right)
    up = np.cross(right, fwd); up /= np.linalg.norm(up)
    c = np.asarray(center, float)
    hx, hy, hz = dx / 2.0, dy / 2.0, dz / 2.0
    verts = np.array([
        c + sx * hx * fwd + sy * hy * right + sz * hz * up
        for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)
    ])
    faces = [
        ([4, 6, 7, 5],  fwd,   True),
        ([0, 1, 3, 2], -fwd,   False),
        ([2, 3, 7, 6],  right, False),
        ([0, 4, 5, 1], -right, False),
        ([1, 5, 7, 3],  up,    False),
        ([0, 2, 6, 4], -up,    False),
    ]
    out = []
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    visible = []
    for idxs, nrm, is_front in faces:
        facing = float(np.dot(nrm, cam.e))
        if facing >= -0.02 or dash:
            visible.append((float(np.mean(verts[idxs] @ cam.e)), idxs, is_front, facing))
    visible.sort(key=lambda t: t[0])
    for _, idxs, is_front, facing in visible:
        pts = [proj_pt(cam, verts[i], ox, oy, scale) for i in idxs]
        f_col = ("#12263d" if (is_front and front_pill and facing > 0.08) else fill) if not dash else "none"
        out.append(f'<path d="{poly_path(pts)}" fill="{f_col}" stroke="{stroke}" stroke-width="{sw}"{ds}/>')
        if is_front and lenses and facing > 0.08:
            for ly, lz, lr in lenses:
                ring = [
                    proj_pt(cam, c + hx * fwd + (ly + lr * math.cos(a)) * right + (lz + lr * math.sin(a)) * up,
                            ox, oy, scale)
                    for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)
                ]
                out.append(f'<path d="{poly_path(ring)}" fill="{stroke}" stroke="#cfe6ff" stroke-width="0.9"/>')
    return "\n".join(out)


def flush_pill_svg(cam, ox, oy, scale, center, fwd, right, w_mm, h_mm, r_lens, accent=TEAL):
    """Draw an Apple-style flush chamfered dark-glass optical pill with concentric sapphire lens ring."""
    fwd = np.asarray(fwd, float); fwd /= np.linalg.norm(fwd)
    right = np.asarray(right, float); right = right - np.dot(right, fwd) * fwd; right /= np.linalg.norm(right)
    up = np.cross(right, fwd); up /= np.linalg.norm(up)
    c = np.asarray(center, float)
    facing = float(np.dot(fwd, cam.e))

    def oval_pts(rw, rh, p_exp=2.8, n=32, off_f=0.0):
        ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
        ca, sa = np.cos(ang), np.sin(ang)
        e = 2.0 / p_exp
        return [
            proj_pt(cam, c + off_f * fwd + rw * np.sign(ca[i]) * (abs(ca[i]) ** e) * right
                    + rh * np.sign(sa[i]) * (abs(sa[i]) ** e) * up, ox, oy, scale)
            for i in range(n)
        ]

    out = []
    if facing > 0.04:
        # Outer anodized chamfer bezel + deep obsidian optical glass + concentric sapphire pupil
        out.append(f'<path d="{poly_path(oval_pts(w_mm/2 + 1.6, h_mm/2 + 1.4, 3.2))}" fill="#eef5f4" stroke="{accent}" stroke-width="1.35"/>')
        out.append(f'<path d="{poly_path(oval_pts(w_mm/2, h_mm/2, 3.0, off_f=0))}" fill="#101c28" stroke="{accent}" stroke-width="1.2"/>')
        out.append(f'<path d="{poly_path(oval_pts(r_lens, r_lens, 2.0, off_f=0))}" fill="#163547" stroke="#8ad2cc" stroke-width="1.05"/>')
        out.append(f'<path d="{poly_path(oval_pts(r_lens*0.46, r_lens*0.46, 2.0, off_f=0))}" fill="#071018" stroke="none"/>')
        # Subtle specular glint
        glint = proj_pt(cam, c - r_lens * 0.28 * right + r_lens * 0.28 * up, ox, oy, scale)
        out.append(f'<circle cx="{f2(glint[0])}" cy="{f2(glint[1])}" r="1.4" fill="#d8f3f0" stroke="none"/>')
    else:
        # Edge-on view (Face or Top): draw sleek flush optical band right on the palm contour
        out.append(f'<path d="{poly_path(oval_pts(w_mm/2, h_mm/2, 3.0))}" fill="#101c28" stroke="{accent}" stroke-width="2.0"/>')
    return "\n".join(out)


def dim_line_svg(a, b, off_px, label, color="#444", text_color="#171717", size=13):
    ax, ay = a; bx, by = b; ox, oy = off_px
    a2, b2 = (ax + ox, ay + oy), (bx + ox, by + oy)
    L = math.hypot(b2[0] - a2[0], b2[1] - a2[1])
    if L < 1:
        return ""
    ux, uy = (b2[0] - a2[0]) / L, (b2[1] - a2[1]) / L
    ol = math.hypot(ox, oy) or 1.0
    nx, ny = ox / ol, oy / ol
    out = []
    for p, q in ((a, a2), (b, b2)):
        out.append(f'<path d="M{f2(p[0]+nx*4)} {f2(p[1]+ny*4)}L{f2(q[0]+nx*6)} {f2(q[1]+ny*6)}" stroke="#999" stroke-width="0.9"/>')
        out.append(f'<path d="M{f2(q[0]-4.5*(ux-uy))} {f2(q[1]-4.5*(uy+ux))}L{f2(q[0]+4.5*(ux-uy))} {f2(q[1]+4.5*(uy+ux))}" stroke="{color}" stroke-width="1.8"/>')
    out.append(f'<path d="M{f2(a2[0])} {f2(a2[1])}L{f2(b2[0])} {f2(b2[1])}" stroke="{color}" stroke-width="1"/>')
    ang = math.degrees(math.atan2(uy, ux))
    if ang > 90.1: ang -= 180
    elif ang < -89.9: ang += 180
    mx, my = (a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2
    tnx, tny = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
    tx, ty = mx + tnx * 8, my + tny * 8
    out.append(f'<text transform="translate({f2(tx)} {f2(ty)}) rotate({f2(ang)})" '
               f'font-size="{size}" fill="{text_color}" stroke="#fff" stroke-width="4" paint-order="stroke" '
               f'text-anchor="middle" font-family="var(--mono)">{label}</text>')
    return "\n".join(out)


def pin_svg(pt, elbow, end, text, href, color=BLUE):
    return (
        f'<a href="{href}">'
        f'<circle cx="{f2(pt[0])}" cy="{f2(pt[1])}" r="3" fill="{color}" stroke="#fff" stroke-width="1"/>'
        f'<path d="M{f2(pt[0])} {f2(pt[1])}L{f2(elbow[0])} {f2(elbow[1])}L{f2(end[0])} {f2(end[1])}" '
        f'fill="none" stroke="{color}" stroke-width="1.35"/>'
        f'<text x="{f2(end[0] + (6 if end[0] >= elbow[0] else -6))}" y="{f2(end[1] + 5)}" '
        f'text-anchor="{"start" if end[0] >= elbow[0] else "end"}" fill="{color}" '
        f'stroke="#fff" stroke-width="4.5" paint-order="stroke" font-size="14.5" font-weight="650" '
        f'font-family="var(--mono)" style="text-decoration:underline;text-underline-offset:3px">{text}</text></a>'
    )


def build_upper_section_svg():
    """Planche 01: Upper section (S3 + arm + sculpted gripper) with flush V01 & flush V02
    + true 3D FOV cones across Face, Profil, and Trois quarts."""
    s3 = trimesh.load(HERE / "s3" / "s3-petg.stl")
    s3.apply_translation([0, 0, 984])
    links, pivots = arm(False)
    # Keep upper arm & forearm (links[:5]) + replace wrist/gripper with our sculpted gripper!
    lux = build_luxury_gripper_mesh()
    wx, wz = pivots[2]
    wrist = np.array([wx, 0.0, wz])
    # In deployed pose, tool axis points 83° down from +X (same as gen_views.py)
    t_ang = math.radians(83.0)
    tool_x = np.array([math.cos(t_ang), 0.0, -math.sin(t_ang)])
    tool_y = np.array([0.0, 1.0, 0.0])
    tool_z = np.cross(tool_x, tool_y)  # jaw opening plane perpendicular to tool_x
    R_tool = np.column_stack([tool_x, tool_y, tool_z])
    lux.vertices = (lux.vertices @ R_tool.T) + wrist

    pins = [
        trimesh.creation.cylinder(radius=8, segment=[[0, -56, 1245], [0, 56, 1245]], sections=48),
        trimesh.creation.cylinder(radius=26, segment=[[0, -56.12, 1245], [0, -55, 1245]], sections=48),
        trimesh.creation.cylinder(radius=26, segment=[[0, 55, 1245], [0, 56.12, 1245]], sections=48),
    ]
    upper_mesh = trimesh.util.concatenate([s3, *links[:5], lux, *pins])

    # V01 in S3 inner arch at theta = 135°
    th = math.radians(V01_THETA)
    pitch = math.radians(V01_PITCH)
    v01_fwd = np.array([math.cos(pitch), 0.0, -math.sin(pitch)])
    v01_right = np.array([0.0, -1.0, 0.0])
    v01_skin = np.array([213.0 * math.cos(th), 0.0, 984.0 + 213.0 * math.sin(th)])
    v01_lens_apex = v01_skin - V01_RECESS * v01_fwd
    v01_body_center = v01_lens_apex - 15.0 * v01_fwd
    v01_lenses = [(-25, 0, 4.5), (-11, 0, 1.8), (0, 0, 3.2), (10, 0, 4.0), (25, 0, 4.5)]

    # V02 flush-inlaid in palm (Y=+5 mm)
    v02_world = wrist + R_tool @ V02_PALM_POS
    grasp_world = wrist + R_tool @ V02_GRASP
    v02_fwd = grasp_world - v02_world
    v02_fwd /= np.linalg.norm(v02_fwd)
    v02_right = R_tool @ palm_right()  # Horizontal 100° across Y, Vertical 68° across jaw opening!

    C_FACE, C_SIDE, C_ISO = Camera(0, 0), Camera(90, 0), Camera(36, 20)
    K = 0.43
    oy = 612.0
    views = [
        ("Face",         C_FACE,  188.0, oy,        340.0, 105.0),
        ("Profil",       C_SIDE,  695.0, oy,        310.0, 105.0),
        ("Trois quarts", C_ISO,  1000.0, oy + 76.0, 340.0, 105.0),
    ]

    parts = [
        '<svg role="img" aria-label="Section haute de Nano S : V01 dans l’intrados de S3, V02 incrustée dans la pince et cônes de vision en face, profil et trois quarts" '
        'viewBox="0 10 1380 535" fill="none" stroke="#151515" stroke-width="1.35" stroke-linejoin="round" stroke-linecap="round">'
    ]

    for vname, cam, ox, oy_v, l_v01, l_v02 in views:
        parts.append(f'<g data-view="{vname}">')
        # 1. V01 cones (depth dotted + RGB solid)
        parts.append(draw_cone_svg(cam, ox, oy_v, K, v01_lens_apex, v01_fwd, v01_right,
                                   *V01_FOV_DEPTH, l_v01 + 20.0, BLUE, fill_opacity=0.04, edge_w=0.8,
                                   dash_base="2 4", draw_axis=False))
        parts.append(draw_cone_svg(cam, ox, oy_v, K, v01_lens_apex, v01_fwd, v01_right,
                                   *V01_FOV_RGB, l_v01, BLUE, fill_opacity=0.10, edge_w=1.15,
                                   dash_base="6 4", draw_axis=True))

        # 2. V02 palm cone (100° H x 68° V)
        parts.append(draw_cone_svg(cam, ox, oy_v, K, v02_world, v02_fwd, v02_right,
                                   *V02_FOV, l_v02, TEAL, fill_opacity=0.13, edge_w=1.1,
                                   dash_base="4 3", draw_axis=True))

        # 3. Hidden-line CAD mesh (S3 + arm + gripper)
        tx, ty, out_d, rims_d = mesh_svg_paths(upper_mesh, cam, ox, oy_v, K, px=4.0, step_mm=1.6)
        parts.append(f'<g transform="translate({f2(tx)} {f2(ty)}) scale({K})">')
        parts.append(f'<path class="outline" fill="white" fill-rule="evenodd" stroke="#151515" stroke-width="2.6" d="{out_d}"/>')
        parts.append(f'<path class="rims" fill="none" stroke="#151515" stroke-width="1.45" d="{rims_d}"/>')
        parts.append("</g>")

        # 4. V01 recessed housing + flush optical window
        parts.append(box_faces_svg(cam, ox, oy_v, K, v01_body_center, v01_fwd, v01_right,
                                   30.0, 90.0, 25.0, fill="none", stroke=BLUE, sw=1.1, dash="4 3"))
        parts.append(box_faces_svg(cam, ox, oy_v, K, v01_lens_apex + 4 * v01_fwd, v01_fwd, v01_right,
                                   8.0, 80.0, 25.0, fill="#eaf4ff", stroke=BLUE, sw=1.45,
                                   front_pill=True, lenses=v01_lenses))

        # 5. V02 flush dark-glass optical bezel inlaid in palm center (0 mm protrusion!)
        parts.append(box_faces_svg(cam, ox, oy_v, K, wrist + R_tool @ [81, 0, -5.5], tool_x, tool_y,
                                   1.6, 24.0, 14.0, fill="none", stroke=TEAL, sw=1.0, dash="3 2.5"))
        parts.append(flush_pill_svg(cam, ox, oy_v, K, v02_world, tool_x, tool_y, 16.0, 12.0, 4.8, TEAL))

        # 6. Grasp target crosshair
        gp = proj_pt(cam, grasp_world, ox, oy_v, K)
        parts.append(f'<circle cx="{f2(gp[0])}" cy="{f2(gp[1])}" r="4.5" fill="none" stroke="{TEAL}" stroke-width="1.35"/>')
        parts.append(f'<path d="M{f2(gp[0]-7)} {f2(gp[1])}H{f2(gp[0]+7)}M{f2(gp[0])} {f2(gp[1]-7)}V{f2(gp[1]+7)}" stroke="{TEAL}" stroke-width="1.1"/>')
        parts.append("</g>")

    # Dimensions & callouts on Face
    f_v01 = proj_pt(C_FACE, v01_lens_apex, 188.0, oy, K)
    f_v02 = proj_pt(C_FACE, v02_world, 188.0, oy, K)
    f_top = proj_pt(C_FACE, [0, 0, 1293], 188.0, oy, K)
    f_s3bot = proj_pt(C_FACE, [-213, 0, 984], 188.0, oy, K)
    parts.append(dim_line_svg((f_s3bot[0], f_s3bot[1]), (f_s3bot[0], f_top[1]), (-50, 0), "309", size=13))
    parts.append(pin_svg(f_v01, (f_v01[0] - 42, f_v01[1] - 48), (f_v01[0] - 72, f_v01[1] - 48), "V01", "nano-bom.html#p-V01", BLUE))
    parts.append(pin_svg(f_v02, (f_v02[0] + 28, f_v02[1] - 46), (f_v02[0] + 54, f_v02[1] - 46), "V02", "nano-bom.html#p-V02", TEAL))
    parts.append(f'<text x="276" y="256" fill="{BLUE}" font-family="var(--mono)" font-size="13" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">55° V RGB · 65° prof.</text>')
    parts.append(f'<text x="242" y="160" fill="{BLUE}" font-family="var(--mono)" font-size="12.5" '
                 f'stroke="#fff" stroke-width="3.5" paint-order="stroke" text-anchor="middle">{V01_PITCH:.0f}°</text>')
    parts.append(f'<text x="480" y="314" fill="{TEAL}" font-family="var(--mono)" font-size="12.5" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">100° × 68°</text>')

    # Profil (YZ)
    s_l = proj_pt(C_SIDE, [0, -56, 1293], 695.0, oy, K)
    s_r = proj_pt(C_SIDE, [0, 56, 1293], 695.0, oy, K)
    parts.append(dim_line_svg(s_l, s_r, (0, -24), "112", size=13))
    parts.append(f'<text x="695" y="355" fill="{BLUE}" font-family="var(--mono)" font-size="13" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">86° H RGB · 90° prof.</text>')

    # Trois quarts
    i_v01 = proj_pt(C_ISO, v01_lens_apex, 1000.0, oy + 76.0, K)
    i_v02 = proj_pt(C_ISO, v02_world, 1000.0, oy + 76.0, K)
    parts.append(pin_svg(i_v01, (i_v01[0] - 26, i_v01[1] - 58), (i_v01[0] - 50, i_v01[1] - 58), "V01", "nano-bom.html#p-V01", BLUE))
    parts.append(pin_svg(i_v02, (i_v02[0] + 24, i_v02[1] - 46), (i_v02[0] + 44, i_v02[1] - 46), "V02", "nano-bom.html#p-V02", TEAL))

    for vx, lbl in [(275, "Face · ouverture verticale"), (695, "Profil · ouverture horizontale"), (1115, "Trois quarts · volumes 3D")]:
        parts.append(f'<text x="{vx}" y="520" text-anchor="middle" fill="#171717" stroke="none" '
                     f'font-family="system-ui,sans-serif" font-size="14" font-weight="550">{lbl}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def build_gripper_detail_svg():
    """Planche 02: Sculpted Nano S gripper with flush-inlaid V02 micro-camera in the palm
    (Face, Profil dessus, Trois quarts avant) + true 3D FOV cone."""
    gripper_mesh = build_luxury_gripper_mesh()

    v02_pos = V02_PALM_POS.copy()
    grasp = V02_GRASP.copy()
    v02_fwd = grasp - v02_pos
    v02_fwd /= np.linalg.norm(v02_fwd)
    v02_h_right = palm_right()

    pad_low = np.array([[x,y,-3.4] for x,y in [(113,-6),(133,-6),(133,6),(113,6)]])

    class TopCam:
        def __init__(self):
            self.e = np.array([0.0, 0.0, 1.0])
            self.r = np.array([1.0, 0.0, 0.0])
            self.u = np.array([0.0, 1.0, 0.0])
        def project(self, P):
            P = np.asarray(P, float)
            return np.stack([P @ self.r, P @ self.u, -(P @ self.e)], axis=-1)
        def xy(self, P):
            return float(np.dot(P, self.r)), float(np.dot(P, self.u))

    class FrontThreeQuarterCam:
        """Front-3/4 view looking cleanly INTO the sculpted palm throat between the two jaws
        so the flush dark-glass optical pill of V02 gleams directly at the viewer!"""
        def __init__(self):
            e = np.array([0.74, -0.58, 0.34]); e /= np.linalg.norm(e)
            self.e = e
            r = np.array([0.62, 0.78, 0.0]); r = r - np.dot(r, e) * e; r /= np.linalg.norm(r)
            self.r = r
            self.u = np.cross(self.e, self.r)
        def project(self, P):
            P = np.asarray(P, float)
            return np.stack([P @ self.r, P @ self.u, -(P @ self.e)], axis=-1)
        def xy(self, P):
            return float(np.dot(P, self.r)), float(np.dot(P, self.u))

    C_FACE = Camera(0, 0)
    C_TOP = TopCam()
    C_ISO = FrontThreeQuarterCam()
    K = 1.62

    views = [
        ("Face",         C_FACE,   92.0, 224.0),
        ("Profil",       C_TOP,   548.0, 224.0),
        ("Trois quarts", C_ISO,  1065.0, 228.0),
    ]

    parts = [
        '<svg role="img" aria-label="Pince courte Nano S avec caméra V02 intégrée à la paume et cône de vision en face, profil dessus et trois quarts" '
        'viewBox="0 0 1380 486" fill="none" stroke="#151515" stroke-width="1.35" stroke-linejoin="round" stroke-linecap="round">'
    ]

    for vname, cam, ox, oy_v in views:
        parts.append(f'<g data-view="{vname}">')
        # 1. Nominal V02 FOV cone (100° H x 68° V) from palm center through open fingers (length 98 mm)
        parts.append(draw_cone_svg(cam, ox, oy_v, K, v02_pos, v02_fwd, v02_h_right,
                                   *V02_FOV, (60 if vname == "Trois quarts" else 96), TEAL, fill_opacity=0.12, edge_w=1.15,
                                   dash_base="5 3", draw_axis=True))

        # 2. High-detail hidden-line CAD mesh of the monolithic sculpted gripper (PX = 7 px/mm!)
        tx, ty, out_d, rims_d = mesh_svg_paths(gripper_mesh, cam, ox, oy_v, K, px=7.0, step_mm=0.95)
        parts.append(f'<g transform="translate({f2(tx)} {f2(ty)}) scale({K})">')
        parts.append(f'<path class="outline" fill="white" fill-rule="evenodd" stroke="#151515" stroke-width="1.05" d="{out_d}"/>')
        parts.append(f'<path class="rims" fill="none" stroke="#151515" stroke-width="0.58" d="{rims_d}"/>')
        parts.append("</g>")

        # 3. Subtle surface lines: J6 precision collar parting rings + recessed inner grip pads
        for rx in (54.8, 59.2):
            ring = [
                proj_pt(cam, [rx, 23.4 * math.cos(a), 19.6 * math.sin(a)], ox, oy_v, K)
                for a in np.linspace(0, 2 * math.pi, 48)
                if np.dot([0, math.cos(a), math.sin(a)], cam.e) >= -0.05
            ]
            if len(ring) >= 2:
                # Draw contiguous visible arcs
                segs = []
                cur = [ring[0]]
                for pt in ring[1:]:
                    if math.hypot(pt[0] - cur[-1][0], pt[1] - cur[-1][1]) < 18:
                        cur.append(pt)
                    else:
                        if len(cur) > 1: segs.append(poly_path(cur, close=False))
                        cur = [pt]
                if len(cur) > 1: segs.append(poly_path(cur, close=False))
                parts.append(f'<path d="{"".join(segs)}" stroke="#555" stroke-width="0.95" fill="none"/>')

        # Inner grip pad only drawn on front-3/4 view where lower inner face is directly visible
        if vname == "Trois quarts":
            p2 = [proj_pt(cam, pt, ox, oy_v, K) for pt in pad_low]
            parts.append(f'<path d="{poly_path(p2)}" fill="#151515" fill-opacity=".08" stroke="#666" stroke-width="0.85"/>')

        # 4. Internal recessed micro-PCB (24x14 mm) + hidden internal cable routed along J6->J5 axis
        parts.append(box_faces_svg(cam, ox, oy_v, K, [81, 0, -5.5], [1, 0, 0], [0, 1, 0],
                                   1.6, 24.0, 14.0, fill="#e6f5f4", stroke=TEAL, sw=1.0, dash="3.5 2.5"))
        cab = [proj_pt(cam, pt, ox, oy_v, K) for pt in ([81, 0, -5.5], [58, 0, 0], [32, 0, 0], [0, 0, 0], [-16, 0, 0])]
        parts.append(f'<path d="{poly_path(cab, close=False)}" stroke="{TEAL}" stroke-width="1.5" stroke-dasharray="5 3" fill="none" opacity=".82"/>')

        # Proposed lens barrel and CMOS seat inside the palm.
        for center, depth, width in [([82.9, 5, -5], 2.2, 10), ([88.6, 5, -5], 9.2, 12)]:
            parts.append(box_faces_svg(cam, ox, oy_v, K, center, [1, 0, 0], [0, 1, 0],
                                       depth, width, width, fill="none", stroke=TEAL, sw=.9, dash="3 2"))
        # 5. Flush Apple-style dark-glass optical pill inlaid in the palm throat (0 mm protrusion!)
        parts.append(flush_pill_svg(cam, ox, oy_v, K, v02_pos, [1, 0, 0], [0, 1, 0], 16.0, 12.0, 4.8, TEAL))

        # 6. Grasp target crosshair at the projected load centre
        gp = proj_pt(cam, grasp, ox, oy_v, K)
        parts.append(f'<circle cx="{f2(gp[0])}" cy="{f2(gp[1])}" r="5.5" fill="none" stroke="{TEAL}" stroke-width="1.45"/>')
        parts.append(f'<path d="M{f2(gp[0]-9)} {f2(gp[1])}H{f2(gp[0]+9)}M{f2(gp[0])} {f2(gp[1]-9)}V{f2(gp[1]+9)}" stroke="{TEAL}" stroke-width="1.15"/>')
        parts.append("</g>")

    # Dimensions & callouts on Face (XZ)
    f_j5 = proj_pt(C_FACE, [0, 0, 0], 92.0, 224.0, K)
    f_v02 = proj_pt(C_FACE, v02_pos, 92.0, 224.0, K)
    f_gp = proj_pt(C_FACE, grasp, 92.0, 224.0, K)
    f_j6 = proj_pt(C_FACE, [36, 0, 20], 92.0, 224.0, K)
    parts.append(dim_line_svg(f_j5, f_gp, (0, -126), "123 (J5 → prise)", size=13))
    parts.append(dim_line_svg((f_v02[0], f_gp[1]), f_gp, (0, 108), "29 sur X", color=TEAL, text_color=TEAL, size=13))
    parts.append(pin_svg(f_v02, (f_v02[0] - 28, f_v02[1] + 68), (f_v02[0] - 58, f_v02[1] + 68), "V02", "nano-bom.html#p-V02", TEAL))
    parts.append(f'<text x="{f2(f_j6[0])}" y="{f2(f_j6[1] - 24)}" fill="#555" font-family="var(--mono)" font-size="11.5" text-anchor="middle">J6</text>')
    parts.append(f'<text x="{f2(f_j5[0])}" y="{f2(f_j5[1] + 54)}" fill="#555" font-family="var(--mono)" font-size="11.5" text-anchor="middle">J5</text>')
    parts.append(f'<text x="355" y="132" fill="{TEAL}" font-family="var(--mono)" font-size="13" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">68° V</text>')

    # Dimensions on Profil dessus (XY) — offset optic
    t_pl = proj_pt(C_TOP, [74, -27, 0], 548.0, 224.0, K)
    t_pr = proj_pt(C_TOP, [74,  27, 0], 548.0, 224.0, K)
    t_v02 = proj_pt(C_TOP, v02_pos, 548.0, 224.0, K)
    parts.append(dim_line_svg(t_pl, t_pr, (-188, 0), "54", size=13))
    parts.append(pin_svg(t_v02, (t_v02[0] - 28, t_v02[1] + 74), (t_v02[0] - 58, t_v02[1] + 74), "V02", "nano-bom.html#p-V02", TEAL))
    parts.append(f'<text x="742" y="86" fill="{TEAL}" font-family="var(--mono)" font-size="13" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">100° H · visée oblique</text>')
    parts.append(f'<text x="645" y="348" fill="{TEAL}" font-family="var(--mono)" font-size="12" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">Passage du câble à valider</text>')

    # Pin on Trois quarts avant (gleaming inlaid lens right between fingers!)
    i_v02 = proj_pt(C_ISO, v02_pos, 1065.0, 228.0, K)
    parts.append(pin_svg(i_v02, (i_v02[0] - 46, i_v02[1] - 88), (i_v02[0] - 78, i_v02[1] - 88), "V02", "nano-bom.html#p-V02", TEAL))

    for vx, lbl in [
        (225, "Face · profil sculpté (68° V)"),
        (695, "Dessus · Y = +5 mm (100° H)"),
        (1150, "Trois quarts avant · optique affleurante"),
    ]:
        parts.append(f'<text x="{vx}" y="470" text-anchor="middle" fill="#171717" stroke="none" '
                     f'font-family="system-ui,sans-serif" font-size="14" font-weight="550">{lbl}</text>')

    parts.append("</svg>")
    return "\n".join(parts)



def working_view(window):
    """Side sections through the two recorded arm poses, with the drawing's +X convention."""
    # Adapted 500 g trajectories from audit.cjs --vision. Both have J1, J2, J6 at 0.
    if window:  # Window, t=8.00 s. The base has backed up by 267.4 mm.
        a, b, tool, jaw = -132.8513, -229.1999, -179.9599, 0
        wall = 380 + 267.4
        title, key = 'Vitre · montée de la pince', 'glass'
    else:  # Table to counter, t=0.00 s.
        a, b, tool, jaw = -189.2304, -148.8311, -90, 43
        title, key = 'Table · approche du verre', 'table'
    k, ox, oy = .395, 142, 590
    cam = Camera(0, 0)

    def xy(x, z):
        return np.array([ox+x*k, oy-z*k])

    def spin(angle):
        return Rotation.from_euler('y', angle, degrees=True)

    shoulder = np.array([0, 0, 1245.])
    elbow = shoulder + spin(a).apply([-380, 0, 0])
    wrist = elbow + spin(b).apply([-340, 0, 0])
    links, pivots = arm(False)
    for i, link in enumerate(links[:5]):
        index = 0 if i < 2 else 1
        x, z = pivots[index]
        angle = (a+160, b+154)[index]
        link.vertices = spin(angle).apply(link.vertices-[x, 0, z]) + (shoulder, elbow)[index]
    gripper = trimesh.util.concatenate(gripper_parts(jaw))
    tool_rot = spin(180+tool)
    gripper.vertices = wrist + tool_rot.apply(gripper.vertices)
    arc = trimesh.load(HERE / 's3' / 's3-petg.stl')
    arc.apply_translation([0, 0, 984])
    mesh = trimesh.util.concatenate([arc, *links[:5], gripper])
    tx, ty, outline, rims = mesh_svg_paths(mesh, cam, ox, oy, k, px=3.0, step_mm=1.6)
    eye = wrist + tool_rot.apply(V02_PALM_POS)
    close = xy(eye[0], eye[2])
    pitch = math.radians(V01_PITCH)
    theta = math.radians(V01_THETA)
    main = xy(213*math.cos(theta) - V01_RECESS*math.cos(pitch),
              984 + 213*math.sin(theta) + V01_RECESS*math.sin(pitch))

    def cone(center, angle, field, color, depth=False):
        def ray(deg):
            rad = math.radians(deg)
            return center + 860*np.array([math.cos(rad), math.sin(rad)])
        upper, lower = ray(angle-field/2), ray(angle+field/2)
        if depth:
            return f'<path d="{poly_path([upper,center,lower],False)}" stroke="{color}" stroke-width="1" stroke-dasharray="4 4"/>'
        return f'''<path d="{poly_path([center,upper,lower])}" fill="{color}" fill-opacity="{.13 if color==BLUE else .24}" stroke="{color}"/>
<path d="{poly_path([center,ray(angle)],False)}" stroke="{color}" stroke-dasharray="7 5"/>'''

    if window:
        stop = xy(wall,0)[0]
        clip = f'M12 54H{stop}V376H12Z'
        top = main[1]+(stop-main[0])*math.tan(math.radians(V01_PITCH-V01_FOV_RGB[1]/2))
        limit_cm = round((oy-top)/k/10)
        height_m = f"{eye[2]/1000:.2f}".replace(".", ",")
        limit_m = f"{limit_cm/100:.2f}".replace(".", ",")
        furniture = f'''<g transform="translate({stop} 0)">
<rect x="0" y="46" width="12" height="330" fill="#ecf4fa"/><path d="M5 46V376M12 46H28V376H12M18 46V376"/>
<path d="M0 248H28V277H0Z" fill="#f3f4f4"/><path d="M0 253H28M0 273H28"/>
<path d="M-14 189l-22 31m19 -18 -9 14" stroke="#9eacb9"/>
<path d="M-2 {top}h34M-2 {close[1]}h34" stroke="#6b7280"/>
<text x="77" y="{close[1]+5}">{height_m} m</text><text x="77" y="{top+5}">{limit_m} m</text>
<path d="M-1 {close[1]-19}v38" stroke="{TEAL}" stroke-width="3"/><path d="M-1 {top}V376" stroke="{BLUE}" stroke-width="3"/>
</g>'''
        caption = f"Le champ couleur de V01 s’arrête à {limit_cm} cm du sol. V02 se trouve à {height_m} m. Le cône ne tient pas compte des doigts."
    else:
        edge, table = xy(580,750)
        glass = xy(645.81,750)[0]
        clip = f'M12 54H545V{table}H{edge}V376H12Z'
        furniture = f'''<g transform="translate({edge} {table})">
<path d="M402 0H4Q0 0 0 4V14Q0 18 4 18H402M10 18V79M29 18V79M29 26H403" fill="#fafafa"/>
<path d="M3 5H169M16 20V77" stroke="#c5c6c6"/>
<path d="M-7 0H-62" stroke="#6b7280"/><text x="-89" y="5">75 cm</text>
</g>
<g transform="translate({glass} {table})">
<path d="M-13 -34H13L10 -3Q10 0 7 0H-7Q-10 0 -10 -3Z" fill="white" fill-opacity=".72"/>
<path d="M-11 -20H11L9 -3H-9Z" fill="#b9dded" stroke="none"/><path d="M-9 -29L-7 -8M-10 -4H10" stroke="#9aafb9"/>
</g>'''
        caption = "Table à 75 cm du sol. Pose historique du bras, sans correction de trajectoire pour les doigts courts."

    def pointer(pt, delta, label, color):
        p = pt + delta
        sign = np.sign(delta[0])
        return f'''<circle cx="{pt[0]}" cy="{pt[1]}" r="4.3" fill="{color}" stroke="white"/>
<path d="{poly_path([pt,p,p+[sign*14,0]],False)}" stroke="{color}"/>
<text x="{p[0]+sign*35}" y="{p[1]+5}" style="fill:{color};font-weight:650">{label}</text>'''

    return f'''<figure class="figure inline-zoom detail scene" style="color:#222">
<div class="viewport"><svg viewBox="0 0 560 390" role="img" aria-label="{title}, champs de V01 et V02 en vue de côté" fill="none" stroke="#292929" stroke-width="1.25" stroke-linejoin="round">
<text class="label" x="14" y="26">{title}</text>
<defs><clipPath id="cut-{key}"><path d="{clip}"/></clipPath></defs>
<g clip-path="url(#cut-{key})">
{cone(main, V01_PITCH, V01_FOV_DEPTH[1], BLUE, True)}
{cone(main, V01_PITCH, V01_FOV_RGB[1], BLUE)}
{cone(close, 180+tool-math.degrees(math.atan2(5,29)), V02_FOV[1], TEAL)}
</g>
{furniture}
<g transform="translate({tx} {ty}) scale({k})">
<path d="{outline}" fill="white" fill-rule="evenodd" stroke-width="3.3"/><path d="{rims}" stroke-width="1.9"/>
</g>
{pointer(main,(-24,-62),"V01",BLUE)}
{pointer(close,(-27,-39) if window else (27,-39),"V02",TEAL)}
</svg></div><figcaption>{caption}</figcaption></figure>'''


def check_results():
    """Keep summary claims tied to the checked-in trials."""
    def rows(path):
        with (HERE / path).open() as f:
            return list(csv.reader(f, delimiter=";"))[1:]

    assert V01_THETA == 135 and V01_PITCH == 45 and list(V02_PALM_POS) == [94, 5, -5]
    control = {(a, arm): (int(n), int(ok)) for a, arm, n, _, ok, _ in rows("ai/camera-holdout.csv")}
    assert control["135", "Relevé"] == (128, 95) and control["150", "Relevé"] == (128, 12)
    coverage = rows("camera-coverage.csv")
    assert len(coverage) == 30
    for phase, count in (("Approche", 240), ("Transport", 5988), ("Passe", 1740), ("Voisinage", 1740)):
        records = [row for row in coverage if row[1] == phase]
        assert sum(int(row[2]) for row in records) == count
        assert all(int(row[4]) == (0 if phase == "Passe" else int(row[2])) for row in records)


def touch_sheet():
    """Axial section through the tongue, front face and end-of-stroke clearance."""
    assert (hand.TOUCH_SEAT,hand.TIP_X,hand.TOUCH_X,hand.TOUCH_Z,hand.TOUCH_RADIUS)==(135,139,143,-8.2,4)
    d=dim_line_svg
    # Use the same retaining grooves in both axial sections as on the 3D key.
    def key_path(x0, y0, scale, reverse=False):
        profile = hand.tongue_profile()
        if reverse:
            profile.reverse()
        return " ".join(f"L{x0+(x-hand.TOUCH_SEAT)*scale:.2f} {y0-z*scale:.2f}" for x,z in profile)

    def axial_section(x0, y0, scale, back, compression=0):
        """Trace both materials at Y=0, including the nominal button stroke."""
        def project(rings):
            points = []
            for sign in (1, -1):
                for x, _, z, _, height, _ in (rings if sign == 1 else reversed(rings)):
                    dx = x - hand.TOUCH_SEAT
                    dx -= compression * max(0, x - hand.TIP_X) / (hand.TOUCH_X - hand.TIP_X)
                    points.append(f"{x0+dx*scale:.2f} {y0-(z+sign*height-hand.TOUCH_Z)*scale:.2f}")
            return points

        cap = hand.touch_sections()
        base = [r for r in hand.fixed_sections() if r[0] < hand.TOUCH_SEAT
                and x0 + (r[0] - hand.TOUCH_SEAT)*scale >= back]
        stem = project(base + [cap[0]])
        n = len(stem) // 2
        top = "L".join(stem[:n])
        bottom = "L".join(stem[n:])
        upper_y, lower_y = stem[0].split()[1], stem[-1].split()[1]
        hard = f"M{back} {upper_y}L{top}{key_path(x0,y0,scale)}L{bottom}L{back} {lower_y}"
        soft = "M" + "L".join(project(cap)) + key_path(x0,y0,scale,True) + "Z"
        return (f'<path d="{hard}" fill="url(#a06-hatch)"/>'
                f'<path d="{soft}" fill="#313131"/>')

    # Draw the front elevation from the union of the projected sections.
    front=Camera(90,0)
    tx,ty,outer,_=mesh_svg_paths(hand.touch_insert(),front,535,168+hand.TOUCH_Z*16,16,px=36,tolerance=0.04)
    return f"""<h4 id="doigt-tactile">Embout tactile amovible · Doigt fixe</h4>
<figure id="touch-detail" aria-label="Embout tactile en 3D">
<div class="tip-views" role="group" aria-label="Vues de l’embout"></div>
<div class="tip-stage"><canvas role="img" tabindex="0" aria-describedby="tip-keys"></canvas></div>
<div class="tip-bar">
<span id="tip-keys">Glisser pour tourner</span>
<label class="tip-fit" hidden><span class="tip-min">Assemblé</span><input type="range" min="0" max="12" step="0.1" value="0" aria-label="Écarter l’embout du doigt"><span class="tip-max">Séparé</span></label>
<div class="tip-tools"><button type="button" class="tip-reset">Vue initiale</button><button type="button" data-mag="-1" aria-label="Réduire">−</button><button type="button" data-mag="1" aria-label="Agrandir">+</button></div>
</div>
<figcaption class="tip-description" aria-live="polite"></figcaption>
</figure>
<h4>Cotes de l’embout · mm</h4>
<figure class="figure inline-zoom"><div class="viewport">
<svg role="img" aria-label="Embout en silicone conducteur, coupe du tenon, face de contact et bouton enfoncé" viewBox="0 0 1110 340" fill="none" stroke="#181818" stroke-width="1.45" stroke-linejoin="round" stroke-linecap="round" font-family="ui-monospace,monospace">
<defs><pattern id="a06-hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><path d="M0 0V7" stroke="#999" stroke-width="1"/></pattern></defs>
<path d="M370 12V324M706 12V324" stroke="#ddd" stroke-width="1"/>
{axial_section(168,169,18,26)}
<path d="M28 169H335" stroke="#999" stroke-dasharray="10 4 2 4" stroke-width=".9"/>
<g fill="#111" stroke="none" font-size="15" text-anchor="middle">
<text x="88" y="156" stroke="white" stroke-width="6" paint-order="stroke">Tenon</text>
<text x="88" y="184" stroke="white" stroke-width="6" paint-order="stroke">6 × 3</text>
</g>
{d((168,97),(312,97),(0,-54),"8",size=15)}
{d((240,250),(312,250),(0,32),"4",size=15)}
<g transform="translate({tx} {ty}) scale(16)"><path d="{outer}" fill="#f3f3f3" stroke-width=".105"/></g>
<circle cx="535" cy="168" r="{hand.TOUCH_NECK*16:g}" fill="#555"/>
<circle cx="535" cy="168" r="64" fill="#1e1e1e" stroke="white" stroke-width="1"/>
<path d="M535 85V256M394 168H684" stroke="#aaa" stroke-width=".9" stroke-dasharray="8 4 2 4"/>
{d((471,168),(599,168),(0,-125),"Ø 8",size=15)}
<path d="M876 37V72H997V37M876 298V264H997V298" fill="url(#a06-hatch)"/>
<rect x="900" y="80" width="60" height="176" rx="6" fill="#fafafa"/>
<path d="M876 80V256" stroke-dasharray="6 4" stroke="#999"/>
<path d="M960 168H973L978 146L988 190L998 146L1008 190L1013 168H1027M1027 118V218"/>
{axial_section(780,168,16,726,0.5)}
<path d="M725 168H957" stroke="#999" stroke-dasharray="8 4 2 4" stroke-width=".9"/>
{d((844,96),(876,96),(0,-53),"2",size=15)}
{d((876,256),(900,256),(0,30),"1,5",size=15)}
{d((997,72),(997,264),(68,0),"Ø 12",size=15)}
<g font-size="15" fill="#111" stroke="none" text-anchor="middle">
<text x="185" y="321">Coupe · Embout amovible</text>
<text x="535" y="321">Face · Contact plat</text>
<text x="906" y="321">Bouton · Fin de course</text>
</g></svg></div></figure>
<div class="specs motor">
<div><span>Face active</span><b>Ø 8 mm</b></div>
<div><span>Dépassement</span><b>4 mm</b></div>
<div><span>Appui depuis J5</span><b>X 143 · Z −8,2 mm</b></div>
<div><span>Prise</span><b>X 123 mm</b></div>
<div class="wide"><span>Remplacement sans colle</span><b>Pince ouverte et moteurs coupés, saisir le bord large et tirer dans l’axe. Enfiler le nouvel embout jusqu’en butée. Vérifier qu’il reste en place sous une légère traction.</b></div>
<div class="wide"><span>Retenue à valider</span><b>Deux bourrelets de 0,35 mm se logent dans les rainures du tenon. La géométrie a été vérifiée sur 81 positions. Mesurer l’effort d’arrachement à sec, mouillé et après usure.</b></div>
<div class="wide"><span>Bouton mécanique</span><b>Pince fermée, approche de face. Pour une ouverture de 12 mm, une course de 1,5 mm et un écrasement supposé de 0,5 mm, il reste 2 mm entre les parties rigides et le panneau. À ±1 mm sur les deux axes, le jeu radial minimal passe de 0,09 à 0,34 mm avec le col affiné, sans gonflement du silicone.</b></div>
<div class="wide"><span>Écran capacitif</span><b>Silicone conducteur à bords arrondis. Tester le couplage sur batterie, avec et sans électrode interne isolée. La détection reste à vérifier sur chaque appareil. <a href="https://www.st.com/resource/en/application_note/an4316-how-to-tune-touch-sensing-applications-on-stm32-mcus-stmicroelectronics.pdf#page=6">Doigt de référence ST · AN4316</a></b></div>
<div class="wide"><span>Prise avec embout</span><b>Les deux profils passent les 27 trajets du mug sec dans MuJoCo, à masse égale. À 650 g, J5 atteint 0,969 N·m pour une limite de 0,981 N·m. La marge reste faible.</b></div>
<div class="wide"><span>Commande envisagée</span><b>Repérer la cible avant l’approche. V02 ne voit pas le contact final. Surveiller l’effort du bras avec V04, retirer le doigt puis vérifier la réponse de l’appareil avec V01.</b></div>
</div>"""


def hand_sheet():
    """Dimensioned orthographic views of the current A06 solids."""
    # The dimension lines below are laid out in the closed J5 frame.
    assert (hand.GRASP_X, hand.TIP_X, hand.PAD_SLOPE) == (123, 139, 0.08)
    assert list(hand.HINGE) == [93.5, 0, 15.5]
    face, top, iso = Camera(0, 0), Camera(0, 90), Camera(58, 18)
    closed = gripper_parts(0)
    elements = [
        """<template id="hand-design">
<figure class="figure orbit" id="grip-plan">
<div class="zoombar" role="group" aria-label="Zoom · Pince en 3D"><button type="button" data-step="1" aria-label="Zoomer">+</button><button type="button" data-step="-1" aria-label="Dézoomer">−</button><button type="button" data-step="0" aria-label="Revenir à la vue de départ" title="Vue de départ"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 5.5A5.6 5.6 0 1 1 2.4 9M2.6 2v3.8h3.8"/></svg></button></div>
<div class="viewport" tabindex="0" role="application" aria-label="Pince A06 en 3D · glisser pour tourner, pincer pour zoomer"><canvas aria-hidden="true"></canvas><svg class="art" fill="none" stroke="#151515" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round" aria-label="Cotes et repères"></svg></div>
<div class="panel">
<div class="views" role="group" aria-label="Ouverture"><button type="button" data-opening="0">Fermée</button><button type="button" data-opening="28">Ouverte 28°</button><button type="button" data-opening="60">Ouverte 60°</button></div>
<div class="views" role="group" aria-label="Vue"><button type="button" data-view="side">Profil</button><button type="button" data-view="top">Dessus</button><button type="button" data-view="face">Face</button><button type="button" data-view="iso" aria-label="Trois quarts" title="Trois quarts">3/4</button></div>
<div class="views layers" role="group" aria-label="Afficher"><button type="button" data-layer="sensors" aria-pressed="true">Capteur</button><button type="button" data-layer="motors" aria-pressed="false">Moteurs</button><button type="button" data-layer="frame" aria-pressed="true">Coques</button><button type="button" data-layer="marks" aria-pressed="true">Références</button><button type="button" data-layer="dims" aria-pressed="true">Cotes</button></div>
</div>
</figure>
<figure class="figure inline-zoom"><div class="viewport">
<svg role="img" aria-label="Pince courte A06, implantation de J7 et cotes des doigts" viewBox="0 0 1110 640" fill="none" stroke="#151515" stroke-linecap="round" stroke-linejoin="round" font-family="ui-monospace,monospace">
<path d="M578 14V613M16 321H1092" stroke="#ddd"/>"""
    ]

    def view(mesh, cam, x, y, scale):
        tx, ty, contours, lines = mesh_svg_paths(mesh, cam, x, y, scale, px=9, step_mm=0.6, tolerance=0.1)
        paths = f'<path fill="white" fill-rule="evenodd" stroke-width="{1.4 / scale}" d="{contours}"/><path stroke-width="{0.87 / scale}" d="{lines}"/>'
        elements.append(f'<g transform="translate({tx} {ty}) scale({scale})">{paths}</g>')

    def tip(cam, x, y, scale):
        tx, ty, contour, _ = mesh_svg_paths(hand.touch_insert(), cam, x, y, scale, px=18, tolerance=0.08)
        elements.append(f'<g transform="translate({tx} {ty}) scale({scale})"><path d="{contour}" fill="#303030" stroke-width=".14"/></g>')

    def label(x, y, msg, anchor="middle", size=14):
        elements.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" stroke="white" stroke-width="4" paint-order="stroke" fill="#171717">{msg}</text>'
        )

    def callout(x, y, u, v, end, msg):
        elements.append(
            f'<circle cx="{x}" cy="{y}" r="2.4" fill="black"/><path d="M{x} {y}L{u} {v}H{end}"/>'
        )
        label(end + 5 if end > u else end - 5, v + 5, msg, "start" if end > u else "end")

    def dim(a, b, offset, msg):
        elements.append(dim_line_svg(a, b, offset, msg, size=14))

    view(trimesh.util.concatenate(closed), face, 100, 152, 3)
    tip(face, 100, 152, 3)
    elements.append(
        '<path d="M33 152H547M100 121V183M469 132V172" stroke="#888" stroke-dasharray="8 3 2 3"/>'
    )
    for x, y in [(100, 152), (380.5, 105.5)]:
        elements.append(f'<circle cx="{x}" cy="{y}" r="10"/><circle cx="{x}" cy="{y}" r="4"/>')
    dim((100, 152), (469, 152), (0, -114), "123")
    dim((100, 152), (529, 152), (0, 108), "143")
    callout(380.5, 105.5, 348, 69, 301, "J7")
    callout(100, 152, 69, 219, 57, "J5")
    callout(395, 191, 432, 226, 456, "Racine")
    label(290, 303, "Profil fermé")
    view(trimesh.util.concatenate(closed), top, 100, 468, 3)
    tip(top, 100, 468, 3)
    elements.append('<path d="M33 468H547" stroke="#888" stroke-dasharray="8 3 2 3"/>')
    dim((380.5, 468), (469, 468), (0, -114), "29,5")
    dim((469, 441), (469, 495), (75, 0), "18")
    callout(259, 478, 222, 582, 186, "Bague")
    callout(421, 530, 438, 579, 464, "Fourche")
    label(290, 621, "Dessus")
    view(trimesh.util.concatenate(gripper_parts(28)), iso, 730, 116, 3.55)
    tip(iso, 730, 116, 3.55)
    elements.append(
        '<g style="filter:grayscale(1)">'
        + flush_pill_svg(iso, 730, 116, 3.55, V02_PALM_POS, [1, 0, 0], [0, 1, 0], 16, 12, 4.8, "#111")
        + "</g>"
    )
    px, py = proj_pt(iso, V02_PALM_POS, 730, 116, 3.55)
    callout(px, py, 989, 117, 1018, "V02")
    label(842, 303, "Trois quarts · J7 à 28°")
    # Magnify the working faces in the same projection as the closed profile.
    elements.append("""<defs><clipPath id="pad-cut"><rect x="630" y="376" width="424" height="224"/></clipPath></defs>
<g clip-path="url(#pad-cut)">""")
    view(trimesh.util.concatenate(closed[1:]), face, 838 - 123 * 9, 470, 9)
    tip(face, 838 - 123 * 9, 470, 9)
    elements.append("""<path d="M748 432.2L928 446.6M748 500.6H928" stroke-width="3"/>
<path d="M635 470H1030M838 392V547" stroke="#888" stroke-dasharray="8 3 2 3"/></g>""")
    dim((748, 432), (928, 432), (0, -74), "20")
    dim((838, 439.4), (838, 500.6), (223, 0), "6,8")
    callout(902, 444, 946, 382, 997, "4,6°")
    label(842, 621, "Détail des appuis · profil fermé")
    elements.append("""</svg></div></figure>
<div class="specs motor">
<div><span>Prise depuis J5</span><b>123 mm</b></div>
<div><span>Pivot J7 depuis J5</span><b>93,5 mm sur X</b></div>
<div><span>Appuis</span><b>20 × 18 mm · 4,6°</b></div>
<div><span>Jeu central à 0°</span><b>6,8 mm</b></div>
<div class="wide"><span>Étude A06</span><b>Coque d’un seul volume autour de J7 et de V02. Leviers encastrés, fondus dans le doigt mobile. Appuis, pivot et caméra inchangés.</b></div>
<div class="wide"><span>Contrôle géométrique</span><b>Les neuf insertions dans l’anse du mug passent avec 1,9 mm de marge simulée. Aucun contact avec la paume sur les 61 positions de J7 à vide. <a href="nano-a06.html">Pince sans embout · 137 essais</a></b></div>
<div class="wide"><span>Références</span><b><a href="#pince-detail">Caméra V02</a> · <a href="nano-profiles.html">Essais du prototype à pivot de 84,5 mm</a></b></div>
</div>""")
    elements.extend([touch_sheet(),"</template>"])
    return "\n".join(elements)


def build_page():
    check_results()
    print("Generating Planche 01 (upper section + gripper + 3D cones)...", flush=True)
    upper_svg = build_upper_section_svg()
    print("Generating Planche 02 (sculpted gripper + flush V02 + 3D cone)...", flush=True)
    gripper_svg = build_gripper_detail_svg()

    sheets = f"""{hand_sheet()}
<details id="vision">
<summary><b>V01 / V02</b><span>Vision · Caméras de scène et de prise</span></summary>
<nav aria-label="Dans la section Vision"><a href="#section-haute">Plans</a><a href="#pince-detail">Pince</a><a href="#champs">Champs de vision</a><a href="#optique">Optique et électronique</a><a href="#ia">Compatibilité et IA</a></nav>
<div class="specs">
<div><span>V01 · Scène (intrados S3)</span><b class="c-blue">Orbbec Gemini 335 · 135° sur S3 · visée à 45° vers le bas</b></div>
<div><span>V02 · Paume de la pince</span><b class="c-teal">Micro RGB · prise à 29 mm devant la fenêtre</b></div>
</div>

<article class="plate" id="section-haute">
<div class="plate-head">
<h3>Implantation dans le haut du S</h3>
<span>Face · Profil · Trois quarts</span>
</div>
<figure class="figure inline-zoom">
<div class="viewport">
{upper_svg}
</div>
</figure>
<div class="legend">
<span><b class="b-blue">V01</b> Couleur 86° × 55° · profondeur 90° × 65° en pointillé</span>
<span><b class="b-teal">V02</b> Couleur 100° × 68° visés · cônes théoriques avant masquage</span>
</div>
</article>

<article class="plate" id="pince-detail">
<div class="plate-head">
<h3>Pince courte · intégration de V02</h3>
<span>Face · Dessus · Trois quarts</span>
</div>
<figure class="figure inline-zoom">
<div class="viewport">
{gripper_svg}
</div>
</figure>
<div class="legend">
<span><b class="b-teal">V02</b> Après J6 · X 94 mm · Y +5 mm · Z −5 mm · cible à 123 mm de J5</span>
<a href="#sheet-A06">Cotes de la pince A06</a>
</div>
</article>

<article class="plate" id="champs">
<div class="plate-head"><h3>Champs de vision en situation</h3><span>Coupe de côté · deux poses du simulateur</span></div>
<div class="legend"><span><b class="b-blue">V01</b> Vue de scène · profondeur en pointillé</span><span><b class="b-teal">V02</b> Vue de la pince</span><span>Traits d’axe en tirets · champs théoriques</span></div>
<div class="pair">
{working_view(False)}
{working_view(True)}
</div>
<div class="pair">
<figure class="figure">{details.field_masks(gripper_parts, V02_PALM_POS, V02_GRASP, V02_FOV, palm_right())}
<figcaption class="legend">En gris, les parties de l’image cachées par les doigts avant le plan de prise. La croix marque la cible à 30 mm. Visée simulée vers la cible, à 13,7° de l’axe X. Orientation et netteté à confirmer.</figcaption></figure>
<div class="readout">
<h4>Essais précédents · pince à 145 mm</h4>
<p>Sur les 9 trajets de vaisselle, de linge et de chaussures, V02 voit le point de prise pendant la dernière seconde d’approche puis tout le transport.</p>
<p>Sur les 6 passes de nettoyage, V02 voit au moins un repère à 5 cm du doigt. Il faudra mesurer la pression séparément.</p>
<p>Ces chiffres restent à recalculer pour la prise à 123 mm. Les essais précédents portent sur 240 poses d’approche et 7 728 poses de travail. Ils vérifient la visibilité de points. La netteté, les reflets et la reconnaissance des objets restent à tester.</p>
<a href="camera-coverage.csv" download>Résultats des 15 gestes · CSV</a>
</div>
</div>
</article>

<article class="plate" id="optique">
<div class="plate-head"><h3>Optique et électronique</h3><span>Schémas de principe · cotes en mm</span></div>
<div class="pair">
{details.scene_details(BLUE)}
</div>
<p><b>V01 · Orbbec Gemini 335.</b> Le processeur MX6800 calcule la profondeur à partir des deux images infrarouges. Le projecteur ajoute des motifs sur les surfaces unies. Le télémètre laser (LRM) complète la mesure de près. Le capteur RGB fournit la couleur.</p>
<div class="pair">
{details.palm_details(TEAL)}
</div>
<p><b>V02 · Module RGB à sélectionner.</b> Carte de 24 × 14 mm, profondeur visée de 14 mm. Vérifier la netteté à 30 mm, le dégagement du moteur J7 et la flexion du câble au passage de J6. Le dessin de la carte reste à confirmer.</p>
<p><b>Alimentation.</b> V01 peut demander près de 1,3 A à 5 V. Le Pi 5 partage 1,6 A entre ses ports USB avec une alimentation 5 V / 5 A reconnue. Mesurer la consommation des deux caméras et des autres périphériques avant de choisir un concentrateur alimenté.</p>
<div class="actions"><a href="https://www.orbbec.com/wp-content/uploads/2025/06/Gemini-330-series-Datasheet-V1.6.pdf#page=10">Fiche Orbbec</a><a href="https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply">Alimentation du Pi 5</a></div>
</article>

<article class="plate" id="ia">
<div class="plate-head"><h3>Compatibilité avec XLeRobot et usage pour l’IA</h3></div>
<p>La <a href="https://github.com/Vector-Wangel/XLeRobot/blob/main/software/src/robots/xlerobot/config_xlerobot.py">configuration de XLeRobot</a> donne des exemples pour la tête et le poignet, désactivés par défaut. Pour Nano S, il faut configurer les deux flux, adapter la commande du bras unique et tester leur acquisition simultanée sur le Pi 5.</p>
<div class="pair">
<div class="readout">
<h4>V01 · Repérer en 3D</h4>
<p>Relier le <a href="https://github.com/orbbec/pyorbbecsdk">SDK Python Orbbec</a> à LeRobot pour recevoir la couleur et la profondeur alignées. Sur la table, repérer le verre en couleur et estimer sa position à partir du plateau et des angles de J1 et J2.</p>
</div>
<div class="readout">
<h4>V02 · Ajuster la prise</h4>
<p>Choisir une caméra USB UVC lisible par <a href="https://huggingface.co/docs/lerobot/en/cameras">OpenCV dans LeRobot</a>. L’image rapprochée doit permettre de corriger les derniers centimètres avant de fermer les doigts. Sur une vitre, suivre le cadre puis un repère proche des doigts. Les reflets peuvent fausser la profondeur de V01.</p>
</div>
</div>
<p><b>Déjà testé.</b> Dans l’exercice 01B, un détecteur repère un disque rouge et le réseau commande le bras. Sur 128 cibles de contrôle, bras relevé, V01 à 135° sur S3 permet d’en atteindre 95, contre 12 à 150°. Ce test simulé utilise uniquement V01.</p>
<p><b>Prochain essai.</b> Calibrer V01 sur S3 et V02 après J6. Synchroniser les images avec les angles, l’ouverture de la pince et les commandes. Entraîner le modèle par démonstration et comparer V01 seule au duo sur des objets inédits. Mesurer les prises réussies et les pertes de vue.</p>
<div class="actions"><a href="nano-ai-vision.html">Exercice 01B</a><a href="ai/camera-placement.csv" download>11 positions · CSV</a><a href="ai/camera-holdout.csv" download>Contrôle · CSV</a></div>
<div class="note-text" id="inspection-hauteur">
<h4>Note de conception · Inspection en hauteur</h4>
<p>Pour examiner une lampe ou le haut d’une vitre, réorienter le S sans ajouter de troisième caméra. Bras dégagé, pince vide, J2 à −90°, les bascules de J1 à 90°, 120° et 135° donnent des visées de +45°, +75° et +90°. Les 81 points d’une cible de 20 × 20 cm à 2,40 m, recentrée sur chaque axe, restent visibles en simulation.</p>
<p>Il reste à mémoriser la cible en 3D puis à retrouver sa position après le mouvement du S. Vérifier la portée et le masquage par le plumeau. <a href="README.md" download>Notes et limites des essais</a></p>
</div>
</article>
</details>

<details id="v03">
<summary><b>V03</b><span>Capteur de pression virtuel</span></summary>
<p>Le courant et le ralentissement de <b>J7</b> indiquent une résistance. Une pince bloquée à vide peut imiter une prise. V03 estime la force de serrage en newtons. La pression sur chaque doigt reste inconnue. <a href="nano-efforts.html#v03">Rejouer les 24 essais de pince</a> · <a href="nano-control.html#v03">Vérifier la prise avec V02</a> · <a href="nano-domestic.html#objets">Comparer les prises sur huit objets</a> · <a href="nano-special.html">Comparer V01, V02 et V03 sur les anses, le verre et le linge</a> · <a href="nano-recovery.html">Rejouer les reprises automatiques</a> · <a href="nano-adaptive.html">Comparer les prises par objet</a> · <a href="nano-motion.html">Vérifier l’entrée des doigts et les couples J1 à J6</a> · <a href="nano-profiles.html">Comparer les faces d’appui et les prises à 123 et 145 mm</a></p>
</details>

<details id="v04">
<summary><b>V04</b><span>Capteur virtuel d’effort au poignet</span></summary>
<p>Le jumeau compare les couples de <b>J3 à J5</b> avec et sans appui sur la vitre. Les courants sont simulés. Le roulis J6 et l’étalonnage restent à vérifier. <a href="nano-efforts.html#v04">Rejouer les 36 essais sur vitre</a> · <a href="nano-control.html#v04">Réguler l’appui</a> · <a href="nano-domestic.html#approche">Approche du bras</a></p>
</details>"""
    page = OUT_PAGE.read_text(encoding="utf-8")
    start = "<!-- BEGIN GENERATED SENSORS -->"
    end = "<!-- END GENERATED SENSORS -->"
    if page.count(start) != 1 or page.count(end) != 1:
        raise ValueError("Missing or repeated sensor markers in nano-bom.html")
    before, rest = page.split(start)
    _, after = rest.split(end)
    OUT_PAGE.write_text(f"{before}{start}\n{sheets}\n{end}{after}", encoding="utf-8")
    print(f"Updated sensor sheets in {OUT_PAGE}", flush=True)


if __name__ == "__main__":
    build_page()
