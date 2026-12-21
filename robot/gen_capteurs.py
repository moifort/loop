"""Generate high-detail technical sensor views (upper section + detailed gripper)
with true 3D-projected FOV cones across Face, Profil and Trois quarts, and build
robot/nano-capteurs.html.

Run from robot/:
uv run --python 3.13 --with numpy --with scipy --with shapely --with scikit-image \
    --with trimesh --with numba --with mapbox-earcut python gen_capteurs.py
"""
import base64
import json
import math
import pathlib
import re

import numpy as np
import trimesh
from scipy.spatial.transform import Rotation
from shapely import LineString, MultiPoint
from skimage.measure import find_contours

from gen_s1_plan import trace
from gen_views import Camera, arm, f2, raster
from sensor_clearance import V01_PITCH, V01_RECESS, V01_THETA

HERE = pathlib.Path(__file__).parent
BOM_PAGE = HERE / "nano-bom.html"
OUT_PAGE = HERE / "nano-capteurs.html"

# V02 compact RGB module (OV9732 32x32 mm + M12 lens) in tool-local frame:
# +X along tool (0 at J5, 145 at grasp), +Y lateral cheek side, +Z jaw opening plane.
V02_AXIAL = 40.0
V02_LATERAL = -48.0  # Near cheek (-Y) so V02 is unobstructed in Face and Trois quarts
V02_GRASP = 145.0
V02_FOV = (100.0, 68.0)  # Horizontal x Vertical RGB FOV (deg), ~110 deg diagonal
V01_FOV_RGB = (86.0, 55.0)
V01_FOV_DEPTH = (90.0, 65.0)

BLUE = "#075ca8"
TEAL = "#0b7a75"


def mesh_svg_paths(mesh, cam, ox, oy, scale, px=4.0, step_mm=1.5):
    """Hidden-line CAD silhouette + interior rims matching gen_views.py / gen_s1_plan.py."""
    p = cam.project(mesh.vertices) * [1, -1, -1]
    x0, y0 = p[:, :2].min(0) - 2
    p[:, :2] = (p[:, :2] - [x0, y0]) * px
    w, h = np.ceil(p[:, :2].max(0)).astype(int) + 8
    depth = raster(p, mesh.faces, w, h)
    mask = depth > -1e4
    outlines = []
    for loop in find_contours(mask, 0.5):
        line = LineString(loop[:, ::-1] / px).simplify(0.32)
        if line.length > 2.5:
            outlines.append("M" + " ".join(f"{u:.1f},{v:.1f}" for u, v in line.coords) + "Z")
    # Temporarily match trace's PX & STEP scaling by reusing gen_s1_plan.trace with scaled coordinates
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
    """Return 4 base corners [TL, TR, BR, BL] and center point of a 3D rectangular FOV pyramid."""
    fwd = np.asarray(fwd, float)
    fwd /= np.linalg.norm(fwd)
    right = np.asarray(right, float)
    right = right - np.dot(right, fwd) * fwd
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    up /= np.linalg.norm(up)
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
    """Project a true 3D rectangular vision cone into a 2D SVG group."""
    corners, center = cone_corners(apex, fwd, right, hfov, vfov, length)
    ap2 = proj_pt(cam, apex, ox, oy, scale)
    c2 = [proj_pt(cam, c, ox, oy, scale) for c in corners]
    mid2 = proj_pt(cam, center, ox, oy, scale)

    hull = MultiPoint([ap2, *c2]).convex_hull
    out = ['<g class="cone">']
    if hasattr(hull, "exterior"):
        hpts = list(hull.exterior.coords)[:-1]
        out.append(f'<path d="{poly_path(hpts)}" fill="{color}" fill-opacity="{fill_opacity}" stroke="none"/>')
    # Pyramid edges from apex to 4 corners
    rays = "".join(f"M{f2(ap2[0])} {f2(ap2[1])}L{f2(p[0])} {f2(p[1])}" for p in c2)
    out.append(f'<path d="{rays}" stroke="{color}" stroke-width="{edge_w}" opacity=".78" fill="none"/>')
    # Base rectangle (if not edge-on)
    base_area = abs(sum(c2[i][0] * c2[(i + 1) % 4][1] - c2[(i + 1) % 4][0] * c2[i][1] for i in range(4)))
    if base_area > 8:
        out.append(f'<path d="{poly_path(c2)}" stroke="{color}" stroke-width="{edge_w * 0.9:.2f}" '
                   f'stroke-dasharray="{dash_base}" opacity=".62" fill="none"/>')
    else:
        # Edge-on base line connecting extreme corners
        dmax = max(((a, b) for i, a in enumerate(c2) for b in c2[i + 1:]),
                   key=lambda pair: math.hypot(pair[0][0] - pair[1][0], pair[0][1] - pair[1][1]))
        out.append(f'<path d="M{f2(dmax[0][0])} {f2(dmax[0][1])}L{f2(dmax[1][0])} {f2(dmax[1][1])}" '
                   f'stroke="{color}" stroke-width="{edge_w * 0.9:.2f}" stroke-dasharray="{dash_base}" opacity=".62" fill="none"/>')
    if draw_axis:
        out.append(f'<path d="M{f2(ap2[0])} {f2(ap2[1])}L{f2(mid2[0])} {f2(mid2[1])}" '
                   f'stroke="{color}" stroke-width="1.35" stroke-dasharray="8 5" opacity=".9" fill="none"/>')
    out.append("</g>")
    return "\n".join(out)


def box_faces_svg(cam, ox, oy, scale, center, fwd, right, dx, dy, dz,
                  fill="#eaf4ff", stroke=BLUE, sw=1.4, dash=None, front_pill=False, lenses=None):
    """Draw a clean 3D oriented box (painter's order front faces) + optional optical pill & lenses."""
    fwd = np.asarray(fwd, float); fwd /= np.linalg.norm(fwd)
    right = np.asarray(right, float); right = right - np.dot(right, fwd) * fwd; right /= np.linalg.norm(right)
    up = np.cross(right, fwd); up /= np.linalg.norm(up)
    c = np.asarray(center, float)
    hx, hy, hz = dx / 2.0, dy / 2.0, dz / 2.0
    # 8 corners: x along fwd (+front, -back), y along right, z along up
    verts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                verts.append(c + sx * hx * fwd + sy * hy * right + sz * hz * up)
    verts = np.array(verts)
    # 6 quad faces with outward normals
    faces = [
        ([4, 6, 7, 5],  fwd,   True),   # +fwd front optical face
        ([0, 1, 3, 2], -fwd,   False),  # -fwd back
        ([2, 3, 7, 6],  right, False),  # +right
        ([0, 4, 5, 1], -right, False),  # -right
        ([1, 5, 7, 3],  up,    False),  # +up
        ([0, 2, 6, 4], -up,    False),  # -up
    ]
    out = []
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    visible_faces = []
    for idxs, nrm, is_front in faces:
        facing = float(np.dot(nrm, cam.e))
        if facing >= -0.02 or dash:
            depth = float(np.mean(verts[idxs] @ cam.e))
            visible_faces.append((depth, idxs, is_front, facing))
    visible_faces.sort(key=lambda t: t[0])
    for _, idxs, is_front, facing in visible_faces:
        pts = [proj_pt(cam, verts[i], ox, oy, scale) for i in idxs]
        f_col = ("#12263d" if (is_front and front_pill and facing > 0.08) else fill) if not dash else "none"
        out.append(f'<path d="{poly_path(pts)}" fill="{f_col}" stroke="{stroke}" stroke-width="{sw}"{ds}/>')
        if is_front and lenses and facing > 0.08:
            # Draw each circular aperture projected as an 18-gon on the front face
            for ly, lz, lr in lenses:
                ring = [
                    proj_pt(cam, c + hx * fwd + (ly + lr * math.cos(a)) * right + (lz + lr * math.sin(a)) * up,
                            ox, oy, scale)
                    for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)
                ]
                out.append(f'<path d="{poly_path(ring)}" fill="{stroke}" stroke="#cfe6ff" stroke-width="0.9"/>')
    return "\n".join(out)


def cylinder_svg(cam, ox, oy, scale, p0, p1, radius, fill="#12263d", stroke=BLUE, sw=1.3):
    """Project a crisp 3D cylinder (e.g. M12 lens barrel) onto the drawing."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    axis = p1 - p0
    L = np.linalg.norm(axis)
    if L < 1e-6:
        return ""
    axis /= L
    ref = np.array([0.0, 0.0, 1.0]) if abs(axis[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(axis, ref); u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    angles = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    r0 = [proj_pt(cam, p0 + radius * (math.cos(a) * u + math.sin(a) * v), ox, oy, scale) for a in angles]
    r1 = [proj_pt(cam, p1 + radius * (math.cos(a) * u + math.sin(a) * v), ox, oy, scale) for a in angles]
    hull = MultiPoint(r0 + r1).convex_hull
    out = []
    if hasattr(hull, "exterior"):
        out.append(f'<path d="{poly_path(list(hull.exterior.coords)[:-1])}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    if float(np.dot(axis, cam.e)) > 0.05:
        out.append(f'<path d="{poly_path(r1)}" fill="#0b1726" stroke="#9ec9f5" stroke-width="1"/>')
        r_in = [proj_pt(cam, p1 + radius * 0.45 * (math.cos(a) * u + math.sin(a) * v), ox, oy, scale) for a in angles]
        out.append(f'<path d="{poly_path(r_in)}" fill="{stroke}" stroke="none"/>')
    return "\n".join(out)


def dim_line_svg(a, b, off_px, label, color="#444", text_color="#171717", size=14):
    """Clean architectural dimension with 45-degree ticks."""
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
    """Planche 01: Upper section (S3 + full deployed arm + gripper) with V01 & V02 + 3D FOV cones
    in Face, Profil, and Trois quarts."""
    s3 = trimesh.load(HERE / "s3" / "s3-petg.stl")
    s3.apply_translation([0, 0, 984])
    links, pivots = arm(False)
    # Add J3 shoulder pins (matching gen_views.py)
    pins = [
        trimesh.creation.cylinder(radius=8, segment=[[0, -56, 1245], [0, 56, 1245]], sections=48),
        trimesh.creation.cylinder(radius=26, segment=[[0, -56.12, 1245], [0, -55, 1245]], sections=48),
        trimesh.creation.cylinder(radius=26, segment=[[0, 55, 1245], [0, 56.12, 1245]], sections=48),
    ]
    upper_mesh = trimesh.util.concatenate([s3, *links, *pins])

    # Exact 3D sensor frames in gen_views.py coordinates (+X right, +Z up, -Y toward viewer)
    # V01: S3 inner arch at theta = 150° -> X = 213*cos(150°) = -184.5, Z = 984 + 213*sin(150°) = 1090.5
    th = math.radians(V01_THETA)
    p30 = math.radians(V01_PITCH)
    v01_fwd = np.array([math.cos(p30), 0.0, -math.sin(p30)])  # aims right & 30 deg down
    v01_right = np.array([0.0, -1.0, 0.0])
    v01_skin = np.array([213.0 * math.cos(th), 0.0, 984.0 + 213.0 * math.sin(th)])
    v01_lens_apex = v01_skin - V01_RECESS * v01_fwd  # R=221 inside S3
    v01_body_center = v01_lens_apex - 15.0 * v01_fwd  # 30 mm deep body

    # V02: mounted on wrist (pivots[2] = (662.7, 0, 966.0)), tool points 83° down from +X!
    wx, wz = pivots[2]
    wrist = np.array([wx, 0.0, wz])
    t_ang = math.radians(83.0)
    tool_ax = np.array([math.cos(t_ang), 0.0, -math.sin(t_ang)])
    tool_side = np.array([0.0, 1.0, 0.0])  # +Y side
    grasp_pt = wrist + V02_GRASP * tool_ax
    v02_pos = wrist + V02_AXIAL * tool_ax + V02_LATERAL * tool_side
    v02_fwd = grasp_pt - v02_pos
    v02_fwd /= np.linalg.norm(v02_fwd)
    # Camera right perpendicular to v02_fwd and tool_side -> roughly in XZ plane across fingers
    v02_right = np.cross(v02_fwd, tool_side)
    v02_right /= np.linalg.norm(v02_right)
    v02_lens_tip = v02_pos + 18.0 * v02_fwd

    # V01 5 optical apertures on front face (y along right, z along up, r in mm)
    v01_lenses = [(-25, 0, 4.5), (-11, 0, 1.8), (0, 0, 3.2), (10, 0, 4.0), (25, 0, 4.5)]

    # Three cameras matching gen_views.py conventions:
    # FACE: looking along +Y (arm extends right)
    # PROFIL: looking from right (-X) toward the front of S3 & arm -> Camera(90, 0) looks from +X toward -X!
    # ISO: 3/4 view looking cleanly into the S3 arch AND showing the arm + wrist camera!
    # Let's check Camera(38, 22): e = (cos22*sin38, -cos22*cos38, sin22) = (+0.57, -0.73, +0.37) -> looks from front-right-above into S3 inner arch!
    C_FACE = Camera(0, 0)
    C_SIDE = Camera(90, 0)
    C_ISO = Camera(36, 20)

    K = 0.43
    # Layout x origins for Face, Profil, Trois quarts inside a 1380 x 545 canvas
    oy = 612.0  # world Z=0 reference -> Z=1293 sits at 612 - 1293*0.43 = 56.0!
    views = [
        ("Face",         C_FACE,  188.0, oy,        340.0, 140.0),
        ("Profil",       C_SIDE,  695.0, oy,        310.0, 140.0),
        ("Trois quarts", C_ISO,  1000.0, oy + 76.0, 340.0, 140.0),
    ]

    parts = [
        '<svg role="img" aria-label="Section haute de Nano S : V01 dans l’intrados de S3, V02 RGB au poignet et cônes de vision en face, profil et trois quarts" '
        'viewBox="0 10 1380 535" fill="none" stroke="#151515" stroke-width="1.35" stroke-linejoin="round" stroke-linecap="round">'
    ]

    for vname, cam, ox, oy_v, l_v01, l_v02 in views:
        parts.append(f'<g data-view="{vname}">')
        # 1. Depth cone (subtle dotted outer contour) & RGB cone for V01
        parts.append(draw_cone_svg(cam, ox, oy_v, K, v01_lens_apex, v01_fwd, v01_right,
                                   *V01_FOV_DEPTH, l_v01 + 20.0, BLUE, fill_opacity=0.04, edge_w=0.8,
                                   dash_base="2 4", draw_axis=False))
        parts.append(draw_cone_svg(cam, ox, oy_v, K, v01_lens_apex, v01_fwd, v01_right,
                                   *V01_FOV_RGB, l_v01, BLUE, fill_opacity=0.10, edge_w=1.15,
                                   dash_base="6 4", draw_axis=True))

        # 2. V02 RGB wide-angle cone at wrist
        parts.append(draw_cone_svg(cam, ox, oy_v, K, v02_lens_tip, v02_fwd, v02_right,
                                   *V02_FOV, l_v02, TEAL, fill_opacity=0.12, edge_w=1.1,
                                   dash_base="4 3", draw_axis=True))

        # 3. Real CAD hidden-line vector mesh of S3 + arm + gripper
        tx, ty, out_d, rims_d = mesh_svg_paths(upper_mesh, cam, ox, oy_v, K, px=4.0, step_mm=1.6)
        parts.append(f'<g transform="translate({f2(tx)} {f2(ty)}) scale({K})">')
        parts.append(f'<path class="outline" fill="white" fill-rule="evenodd" stroke="#151515" stroke-width="2.6" d="{out_d}"/>')
        parts.append(f'<path class="rims" fill="none" stroke="#151515" stroke-width="1.45" d="{rims_d}"/>')
        parts.append("</g>")

        # 4. V01 detailed recessed box (dashed internal housing) + flush optical pill on front skin
        parts.append(box_faces_svg(cam, ox, oy_v, K, v01_body_center, v01_fwd, v01_right,
                                   30.0, 90.0, 25.0, fill="none", stroke=BLUE, sw=1.1, dash="4 3"))
        parts.append(box_faces_svg(cam, ox, oy_v, K, v01_lens_apex, v01_fwd, v01_right,
                                   6.0, 80.0, 25.0, fill="#eaf4ff", stroke=BLUE, sw=1.45,
                                   front_pill=True, lenses=v01_lenses))

        # 5. V02 compact 32x32 RGB module + printed bracket + M12 lens barrel at wrist
        b0 = proj_pt(cam, wrist + (V02_AXIAL - 8) * tool_ax - 22 * tool_side, ox, oy_v, K)
        b1 = proj_pt(cam, v02_pos - 6 * v02_fwd, ox, oy_v, K)
        parts.append(f'<path d="M{f2(b0[0])} {f2(b0[1])}L{f2(b1[0])} {f2(b1[1])}" stroke="{TEAL}" stroke-width="3.2"/>')
        parts.append(box_faces_svg(cam, ox, oy_v, K, v02_pos, v02_fwd, v02_right,
                                   16.0, 34.0, 34.0, fill="#e6f5f4", stroke=TEAL, sw=1.4))
        parts.append(cylinder_svg(cam, ox, oy_v, K, v02_pos + 8 * v02_fwd, v02_lens_tip,
                                  7.0, fill="#12263d", stroke=TEAL, sw=1.2))

        # 6. Grasp target crosshair
        gp = proj_pt(cam, grasp_pt, ox, oy_v, K)
        parts.append(f'<circle cx="{f2(gp[0])}" cy="{f2(gp[1])}" r="4.5" fill="none" stroke="{TEAL}" stroke-width="1.35"/>')
        parts.append(f'<path d="M{f2(gp[0]-7)} {f2(gp[1])}H{f2(gp[0]+7)}M{f2(gp[0])} {f2(gp[1]-7)}V{f2(gp[1]+7)}" stroke="{TEAL}" stroke-width="1.1"/>')

        parts.append("</g>")

    # Dimensions & callouts on Face
    f_v01 = proj_pt(C_FACE, v01_lens_apex, 188.0, oy, K)
    f_v02 = proj_pt(C_FACE, v02_pos, 188.0, oy, K)
    f_top = proj_pt(C_FACE, [0, 0, 1293], 188.0, oy, K)
    f_s3bot = proj_pt(C_FACE, [-213, 0, 984], 188.0, oy, K)
    parts.append(dim_line_svg((f_s3bot[0], f_s3bot[1]), (f_s3bot[0], f_top[1]), (-50, 0), "309", size=13))
    parts.append(pin_svg(f_v01, (f_v01[0] - 42, f_v01[1] - 48), (f_v01[0] - 72, f_v01[1] - 48), "V01", "nano-bom.html#p-V01", BLUE))
    parts.append(pin_svg(f_v02, (f_v02[0] + 28, f_v02[1] - 42), (f_v02[0] + 54, f_v02[1] - 42), "V02", "nano-bom.html#p-V02", TEAL))
    # Cone angle annotations on Face
    parts.append(f'<text x="276" y="256" fill="{BLUE}" font-family="var(--mono)" font-size="13" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">55° V RGB · 65° prof.</text>')
    parts.append(f'<text x="242" y="160" fill="{BLUE}" font-family="var(--mono)" font-size="12.5" '
                 f'stroke="#fff" stroke-width="3.5" paint-order="stroke" text-anchor="middle">30°</text>')
    parts.append(f'<text x="478" y="346" fill="{TEAL}" font-family="var(--mono)" font-size="12.5" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">100° × 68°</text>')

    # Dimensions & cone angle on Profil (YZ)
    s_l = proj_pt(C_SIDE, [0, -56, 1293], 695.0, oy, K)
    s_r = proj_pt(C_SIDE, [0, 56, 1293], 695.0, oy, K)
    parts.append(dim_line_svg(s_l, s_r, (0, -24), "112", size=13))
    parts.append(f'<text x="695" y="355" fill="{BLUE}" font-family="var(--mono)" font-size="13" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">86° H RGB · 90° prof.</text>')

    # Labels on Trois quarts (keep V02 cleanly inside viewBox!)
    i_v01 = proj_pt(C_ISO, v01_lens_apex, 1000.0, oy + 76.0, K)
    i_v02 = proj_pt(C_ISO, v02_pos, 1000.0, oy + 76.0, K)
    parts.append(pin_svg(i_v01, (i_v01[0] - 26, i_v01[1] - 58), (i_v01[0] - 50, i_v01[1] - 58), "V01", "nano-bom.html#p-V01", BLUE))
    parts.append(pin_svg(i_v02, (i_v02[0] + 24, i_v02[1] - 46), (i_v02[0] + 44, i_v02[1] - 46), "V02", "nano-bom.html#p-V02", TEAL))

    # View captions at bottom
    for vx, lbl in [(275, "Face · ouverture verticale"), (695, "Profil · ouverture horizontale"), (1115, "Trois quarts · volumes 3D")]:
        parts.append(f'<text x="{vx}" y="520" text-anchor="middle" fill="#171717" stroke="none" '
                     f'font-family="system-ui,sans-serif" font-size="14" font-weight="550">{lbl}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def build_gripper_detail_svg():
    """Planche 02: High-detail SO-101 wrist & gripper (Face, Dessus/Profil, Trois quarts)
    with compact V02 RGB 32x32 module + M12 lens + V03 finger pressure pads + V04 6-axis option
    and true 3D-projected V02 FOV cone on all three views."""
    # Decode raw tool meshes (indices 5..9 in nano-s.html soMeshes) in clean tool-local coordinates:
    # +X from J5 (0) to fingertips (+166), +Y lateral (V02 on +Y), +Z jaw-opening plane.
    source = (HERE / "nano-s.html").read_text()
    encoded = json.loads(re.search(r"const soMeshes=(.*?);", source, re.DOTALL)[1])
    tool_links = []
    for i in range(5, 10):
        words = np.frombuffer(base64.b64decode(encoded[i]), dtype="<i2")
        end = 1 + 3 * words[0]
        v = words[1:end].reshape(-1, 3) / 64.0
        if i == 9:
            # Open moving jaw by 24 deg (same as deployed drawing)
            hinge = np.array([84.5, 15.74488, 21.09095])
            jaw_rot = Rotation.from_rotvec(math.radians(24.0) * np.array([0, -0.9988154, -0.0486603]))
            v = hinge + jaw_rot.apply(v - hinge)
        tool_links.append(trimesh.Trimesh(v, words[end:].reshape(-1, 3), process=False))

    # Add a clean cylinder at J5 axis (x=0, y=-24..+24, z=0) and J6 roll collar (x=61)
    j5_pin = trimesh.creation.cylinder(radius=6.5, segment=[[0, -24, 0], [0, 24, 0]], sections=40)
    gripper_mesh = trimesh.util.concatenate([*tool_links, j5_pin])

    # V02 RGB 32x32 mm (OV9732) in tool-local coordinates:
    # Center at (40, +48, 0), aimed toward grasp point (145, 0, 0)
    grasp = np.array([V02_GRASP, 0.0, 0.0])
    v02_pos = np.array([V02_AXIAL, V02_LATERAL, 0.0])
    v02_fwd = grasp - v02_pos
    v02_dist = float(np.linalg.norm(v02_fwd))
    v02_fwd /= v02_dist
    v02_right = np.array([0.0, 0.0, 1.0])  # vertical across jaw opening
    # Wait: make horizontal FOV (100°) lie in XY plane (covering grasp laterally) and vertical (68°) across Z, OR vice versa!
    # In XY plane, right vector perpendicular to v02_fwd and Z is cross(Z, fwd)
    v02_h_right = np.cross([0.0, 0.0, 1.0], v02_fwd)
    v02_h_right /= np.linalg.norm(v02_h_right)
    v02_lens_front = v02_pos + 18.0 * v02_fwd

    # V03 finger pressure pads (thin strips inside fixed jaw & moving jaw near fingertips)
    # Fixed finger inner contact face: x=118..156, y=-8..+8, z=-4
    pad_fixed = np.array([[118, -6, -3.5], [156, -6, -3.5], [156, 6, -3.5], [118, 6, -3.5]])
    # Moving jaw inner face (rotated 24° around hinge):
    hinge = np.array([84.5, 15.74488, 21.09095])
    jaw_rot = Rotation.from_rotvec(math.radians(24.0) * np.array([0, -0.9988154, -0.0486603]))
    pad_mov_raw = np.array([[118, -6, 10.5], [156, -6, 10.5], [156, 6, 10.5], [118, 6, 10.5]])
    pad_mov = hinge + jaw_rot.apply(pad_mov_raw - hinge)

    # V04 optional 6-axis force/torque wafer between J5 and J6 (at x=58, radius 19, thickness 9 mm)
    v04_p0, v04_p1 = np.array([54.0, -2.0, 0.0]), np.array([62.0, -2.0, 0.0])

    # Three clean orthographic/isometric views of the gripper:
    # 1. Face (side elevation XZ): Camera(0, 0) looks along +Y -> shows open jaws, V03 pads, V04 wafer, V02 pod on near cheek, vertical 68° cone!
    # 2. Dessus / Profil (top plan XY): Camera looking from +Z down toward -Z! Let's build a custom top-down Camera(yaw=0, pitch=89.9)
    #    Wait: Camera(0, 89.99) has e ≈ (0, 0, +1), r = (+1, 0, 0), u = (0, +1, 0) -> X right, Y UP!
    # 3. Trois quarts: Camera(-32, 26) -> looks from front-side-above onto the +Y cheek where V02 sits!
    class TopCam:
        def __init__(self):
            self.e = np.array([0.0, 0.0, 1.0])
            self.r = np.array([1.0, 0.0, 0.0])
            self.u = np.array([0.0, 1.0, 0.0])  # -Y goes DOWN on sheet so V02 (Y=-48) sits cleanly below the wrist!
        def project(self, P):
            P = np.asarray(P, float)
            return np.stack([P @ self.r, P @ self.u, -(P @ self.e)], axis=-1)
        def xy(self, P):
            return float(np.dot(P, self.r)), float(np.dot(P, self.u))

    class IsoCheekCam:
        def __init__(self):
            # Look from front-near(-Y)-above so V02 at Y=-48 sits cleanly in front of the wrist!
            e = np.array([0.36, -0.78, 0.51]); e /= np.linalg.norm(e)
            self.e = e
            r = np.array([1.0, 0.40, 0.0]); r = r - np.dot(r, e) * e; r /= np.linalg.norm(r)
            self.r = r
            self.u = np.cross(self.e, self.r)
        def project(self, P):
            P = np.asarray(P, float)
            return np.stack([P @ self.r, P @ self.u, -(P @ self.e)], axis=-1)
        def xy(self, P):
            return float(np.dot(P, self.r)), float(np.dot(P, self.u))

    C_FACE = Camera(0, 0)
    C_TOP = TopCam()
    C_ISO = IsoCheekCam()
    K = 1.50

    views = [
        ("Face",         C_FACE,   92.0, 222.0),
        ("Profil",       C_TOP,   548.0, 212.0),
        ("Trois quarts", C_ISO,  1025.0, 212.0),
    ]

    parts = [
        '<svg role="img" aria-label="Plans détaillés de la pince SO-101 avec V02 RGB 32×32 mm, V03 pression des doigts, V04 effort et cône de vision en face, profil et trois quarts" '
        'viewBox="0 0 1380 492" fill="none" stroke="#151515" stroke-width="1.35" stroke-linejoin="round" stroke-linecap="round">'
    ]

    for vname, cam, ox, oy_v in views:
        parts.append(f'<g data-view="{vname}">')
        # 1. V02 FOV cone (100° H x 68° V), length 112 mm (reaches right past the grasp point 115.5 mm!)
        parts.append(draw_cone_svg(cam, ox, oy_v, K, v02_lens_front, v02_fwd, v02_h_right,
                                   *V02_FOV, 112.0, TEAL, fill_opacity=0.12, edge_w=1.15,
                                   dash_base="5 3", draw_axis=True))

        # 2. High-res hidden-line CAD mesh of the SO-101 wrist + roll + gripper (PX = 6 px/mm!)
        tx, ty, out_d, rims_d = mesh_svg_paths(gripper_mesh, cam, ox, oy_v, K, px=6.0, step_mm=1.1)
        parts.append(f'<g transform="translate({f2(tx)} {f2(ty)}) scale({K})">')
        parts.append(f'<path class="outline" fill="white" fill-rule="evenodd" stroke="#151515" stroke-width="1.05" d="{out_d}"/>')
        parts.append(f'<path class="rims" fill="none" stroke="#151515" stroke-width="0.62" d="{rims_d}"/>')
        parts.append("</g>")

        # 3. V04 optional 6-axis force/torque ring between J5 & J6
        parts.append(cylinder_svg(cam, ox, oy_v, K, v04_p0, v04_p1, 18.5, fill="#eaf4ff", stroke=BLUE, sw=1.25))

        # 4. V03 pressure sensor films on both fingers
        for pad in (pad_fixed, pad_mov):
            p2 = [proj_pt(cam, pt, ox, oy_v, K) for pt in pad]
            parts.append(f'<path d="{poly_path(p2)}" fill="{BLUE}" fill-opacity=".28" stroke="{BLUE}" stroke-width="1.6"/>')

        # 5. Sleek printed cheek bracket + V02 32x32x16 mm housing + M12 lens barrel + flexible USB cable
        sy = -1.0 if V02_LATERAL < 0 else 1.0
        b_pts = [
            proj_pt(cam, [22, sy * 24, 0], ox, oy_v, K),
            proj_pt(cam, [36, sy * 44, 0], ox, oy_v, K),
            proj_pt(cam, [45, sy * 44, 0], ox, oy_v, K),
            proj_pt(cam, [34, sy * 24, 0], ox, oy_v, K),
        ]
        parts.append(f'<path d="{poly_path(b_pts)}" fill="#e6f5f4" stroke="{TEAL}" stroke-width="1.3"/>')
        cab = [proj_pt(cam, pt, ox, oy_v, K) for pt in ([31, sy * 52, 0], [12, sy * 48, 0], [-10, sy * 34, 0], [-22, sy * 18, 0])]
        parts.append(f'<path d="M{f2(cab[0][0])} {f2(cab[0][1])}Q{f2(cab[1][0])} {f2(cab[1][1])} {f2(cab[2][0])} {f2(cab[2][1])}T{f2(cab[3][0])} {f2(cab[3][1])}" '
                     f'stroke="{TEAL}" stroke-width="2" stroke-dasharray="5 3" fill="none"/>')
        parts.append(box_faces_svg(cam, ox, oy_v, K, v02_pos, v02_fwd, v02_h_right,
                                   16.0, 34.0, 34.0, fill="#e6f5f4", stroke=TEAL, sw=1.55))
        parts.append(cylinder_svg(cam, ox, oy_v, K, v02_pos + 8.0 * v02_fwd, v02_lens_front,
                                  7.0, fill="#12263d", stroke=TEAL, sw=1.3))

        # 6. Grasp target crosshair at x=145
        gp = proj_pt(cam, grasp, ox, oy_v, K)
        parts.append(f'<circle cx="{f2(gp[0])}" cy="{f2(gp[1])}" r="5.5" fill="none" stroke="{TEAL}" stroke-width="1.5"/>')
        parts.append(f'<path d="M{f2(gp[0]-9)} {f2(gp[1])}H{f2(gp[0]+9)}M{f2(gp[0])} {f2(gp[1]-9)}V{f2(gp[1]+9)}" stroke="{TEAL}" stroke-width="1.2"/>')
        parts.append("</g>")

    # Dimensions & callouts on Face (XZ)
    f_j5 = proj_pt(C_FACE, [0, 0, 0], 92.0, 222.0, K)
    f_gp = proj_pt(C_FACE, grasp, 92.0, 222.0, K)
    f_v02 = proj_pt(C_FACE, v02_pos, 92.0, 222.0, K)
    f_v03 = proj_pt(C_FACE, pad_mov[1], 92.0, 222.0, K)
    f_v04 = proj_pt(C_FACE, [58, 0, 18.5], 92.0, 222.0, K)
    parts.append(dim_line_svg(f_j5, f_gp, (0, -118), "145 (J5 → prise)", size=13))
    parts.append(pin_svg(f_v02, (f_v02[0] - 26, f_v02[1] + 74), (f_v02[0] - 54, f_v02[1] + 74), "V02", "nano-bom.html#p-V02", TEAL))
    parts.append(pin_svg(f_v04, (f_v04[0] - 12, f_v04[1] - 58), (f_v04[0] - 42, f_v04[1] - 58), "V04", "nano-bom.html#p-V04", BLUE))
    parts.append(pin_svg(f_v03, (f_v03[0] + 22, f_v03[1] - 46), (f_v03[0] + 46, f_v03[1] - 46), "V03", "nano-bom.html#p-V03", BLUE))
    parts.append(f'<text x="315" y="294" fill="{TEAL}" font-family="var(--mono)" font-size="13" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">68° V</text>')

    # Dimensions on Profil / Dessus (XY)
    t_j5 = proj_pt(C_TOP, [0, 0, 0], 548.0, 212.0, K)
    t_ax = proj_pt(C_TOP, [V02_AXIAL, 0, 0], 548.0, 212.0, K)
    t_v02 = proj_pt(C_TOP, v02_pos, 548.0, 212.0, K)
    t_gp = proj_pt(C_TOP, grasp, 548.0, 212.0, K)
    parts.append(dim_line_svg(t_j5, t_ax, (0, -76), "40", size=13))
    parts.append(dim_line_svg(t_j5, (t_j5[0], t_v02[1]), (-48, 0), "48", size=13))
    parts.append(f'<text x="{f2((t_v02[0]+t_gp[0])/2 + 12)}" y="{f2((t_v02[1]+t_gp[1])/2 + 24)}" '
                 f'fill="{TEAL}" font-family="var(--mono)" font-size="12.5" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">115,5 · 24,6°</text>')
    parts.append(f'<text x="775" y="138" fill="{TEAL}" font-family="var(--mono)" font-size="13" font-weight="600" '
                 f'stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">100° H</text>')

    # Pins on Trois quarts
    i_v02 = proj_pt(C_ISO, v02_pos, 1025.0, 212.0, K)
    i_v03 = proj_pt(C_ISO, pad_mov[1], 1025.0, 212.0, K)
    parts.append(pin_svg(i_v02, (i_v02[0] - 26, i_v02[1] + 68), (i_v02[0] - 54, i_v02[1] + 68), "V02", "nano-bom.html#p-V02", TEAL))
    parts.append(pin_svg(i_v03, (i_v03[0] + 18, i_v03[1] - 52), (i_v03[0] + 44, i_v03[1] - 52), "V03", "nano-bom.html#p-V03", BLUE))

    # View captions
    for vx, lbl in [(225, "Face · ouverture des doigts (68° V)"), (690, "Profil dessus · déport V02 (100° H)"), (1135, "Trois quarts · pince et cône 3D")]:
        parts.append(f'<text x="{vx}" y="476" text-anchor="middle" fill="#171717" stroke="none" '
                     f'font-family="system-ui,sans-serif" font-size="14" font-weight="550">{lbl}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def extract_from_bom():
    """Extract reusable high-detail SVG fragments from nano-bom.html (or existing nano-capteurs.html
    once #capteurs has been moved out of nano-bom.html)."""
    bom = BOM_PAGE.read_text(encoding="utf-8")
    src = bom if 'id="v01-detail"' in bom else OUT_PAGE.read_text(encoding="utf-8")
    v01_m = re.search(r'(<article class="sensor-sheet" id="v01-detail">.*?</article>)', src, re.S)
    assert v01_m, "v01-detail not found"
    v01_html = v01_m.group(1).replace('href="#p-', 'href="nano-bom.html#p-')

    base_m = re.search(r'(<article class="sensor-sheet">\s*<figure class="figure inline-zoom">\s*<div class="viewport">\s*<svg role="img" aria-label="Capteurs du socle.*?</article>)', src, re.S)
    assert base_m, "base sensor sheet not found"
    base_html = base_m.group(1).replace('href="#p-', 'href="nano-bom.html#p-')

    def extract_g(text, gid):
        start = text.find(f'<g id="{gid}"')
        assert start >= 0, f"{gid} not found"
        depth = 0
        i = start
        while i < len(text):
            if text.startswith("<g", i) and text[i + 2] in " >":
                depth += 1
                i += 2
            elif text.startswith("</g>", i):
                depth -= 1
                i += 4
                if depth == 0:
                    return text[start:i]
            else:
                i += 1
        raise RuntimeError(f"Unclosed {gid}")

    frame_top = extract_g(bom, "frame-top")
    frame_side = extract_g(bom, "frame-side")
    face_dep = extract_g(bom, "face-deployed")
    tray_face = extract_g(bom, "tray-face")

    ev_m = re.search(r'(<section id="essais-vision".*?</section>)', src, re.S)
    assert ev_m, "essais-vision not found"
    ev_html = ev_m.group(1)

    return v01_html, base_html, ev_html, frame_top, frame_side, face_dep, tray_face


def build_page():
    print("Generating Planche 01 (upper section + V01/V02 + 3D cones)...", flush=True)
    upper_svg = build_upper_section_svg()
    print("Generating Planche 02 (detailed gripper + V02/V03/V04 + 3D cone)...", flush=True)
    gripper_svg = build_gripper_detail_svg()
    v01_html, base_html, ev_html, frame_top, frame_side, face_dep, tray_face = extract_from_bom()

    # Retitle v01_html & base_html sequentially (03 and 04)
    v01_html = v01_html.replace("<h3>02 · V01 · Intégration dans S3</h3>", "<h3>03 · V01 · Intégration dans S3</h3>")
    base_html = base_html.replace("<h3>03 · Navigation et appuis</h3>", "<h3>04 · Socle · Navigation et appuis</h3>")
    # Update essais-vision text to mention compact RGB option on V02
    ev_html = ev_html.replace(
        "V02 au poignet garde la cible en vue pour la vaisselle, le linge et les chaussures.",
        "V02 au poignet (module RGB 32 × 32 mm, 100° × 68°, ou D405 en option profondeur) garde la cible en vue pour la vaisselle, le linge et les chaussures."
    )

    page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="only light">
<style>:root{{color-scheme:only light;background:#fff}}</style>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nano S · Capteur</title>
<style>
:root{{color-scheme:only light;--text:#171717;--muted:#595959;--line:#dedede;--soft:#f6f6f6;--ink:#075ca8;--teal:#0b7a75;--mono:ui-monospace,SFMono-Regular,Consolas,monospace;font:15px/1.48 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-variant-numeric:tabular-nums;color:var(--text);scroll-padding-top:60px}}
*{{box-sizing:border-box}}
body,h1,h2,h3,p,figure,dl,dd{{margin:0}}
body{{background:#fff}}
a,button{{color:inherit;font:inherit}}
a{{text-underline-offset:3px;text-decoration-color:#999}}
button,summary{{cursor:pointer}}
button{{border:0;background:none;padding:0}}
button:hover,a:hover,summary:hover{{color:#000;text-decoration:underline;text-underline-offset:4px}}
:focus-visible{{outline:2px solid #222;outline-offset:3px}}
main,.site-nav{{max-width:1280px;margin:auto;padding:0 clamp(16px,4vw,56px)}}
header.site-header{{position:sticky;top:0;background:#fff;z-index:20;border-bottom:1px solid var(--line)}}
.site-nav,.bar{{display:flex;align-items:center;gap:16px}}
.site-nav{{height:54px;gap:22px;font-size:14px;white-space:nowrap;overflow-x:auto;scrollbar-width:none}}
.site-nav a{{text-decoration:none;color:var(--muted);padding:16px 0 14px;border-bottom:2px solid transparent;line-height:22px;font-weight:450}}
.site-nav a:hover{{color:var(--text);text-decoration:none}}
.site-nav .brand{{font-size:20px;font-weight:650;letter-spacing:-.7px;margin-right:auto;color:var(--text);padding:0;border:0}}
.site-nav .cur,.site-nav [aria-current=page]{{color:var(--text);border-bottom-color:#111;font-weight:600}}
section{{padding:28px 0}}
section>.bar{{padding-bottom:10px;border-bottom:1px solid var(--line);justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;margin-bottom:16px}}
h2,h3{{font-weight:600;letter-spacing:-.03em;line-height:1.2}}
h2{{font-size:clamp(22px,2.2vw,28px)}}
h3{{font-size:20px;margin:0 0 12px}}
.bar span,p,summary{{font-size:14px;color:var(--muted)}}
p{{margin-top:8px;max-width:96ch}}
strong,b{{font-weight:600;color:var(--text)}}
.specs{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:14px;overflow:hidden;margin:16px 0 6px}}
.specs>div{{display:flex;flex-direction:column;gap:4px;padding:12px 14px;background:#fff}}
.specs span{{font-size:11.5px;text-transform:uppercase;letter-spacing:.03em;color:var(--muted)}}
.specs b{{font-size:14.5px;font-weight:600}}
.specs .c-blue{{color:var(--ink)}}
.specs .c-teal{{color:var(--teal)}}
@media (max-width:680px){{.specs{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
.plate{{padding:26px 0 30px;border-bottom:1px solid var(--line);break-inside:avoid}}
.plate-head{{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px 18px;margin-bottom:10px}}
.plate-head h3{{margin:0}}
.plate-head span{{font-size:13.5px;color:var(--muted)}}
.legend{{display:flex;flex-wrap:wrap;gap:8px 20px;margin:10px 0 0;font-size:13px;color:var(--muted)}}
.legend b{{font:600 13px var(--mono)}}
.legend .b-blue{{color:var(--ink)}}
.legend .b-teal{{color:var(--teal)}}
.figure svg{{display:block;width:100%;height:auto}}
.inline-zoom{{position:relative}}
.inline-zoom .viewport{{overflow:hidden;touch-action:pan-x pan-y}}
.inline-zoom .viewport>svg{{display:block;transform-origin:0 0}}
.inline-zoom.zoomed .viewport{{cursor:grab}}
.inline-zoom.dragging .viewport{{cursor:grabbing;user-select:none}}
.zoombar{{position:absolute;top:8px;right:8px;z-index:2;display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:6px;box-shadow:0 1px 4px #00000029;overflow:hidden}}
.zoombar button{{display:grid;place-items:center;width:30px;height:30px;padding:0;border:0;background:none;color:#111;font:400 19px/1 -apple-system,BlinkMacSystemFont,sans-serif;cursor:pointer}}
.zoombar button+button{{border-top:1px solid var(--line)}}
.zoombar button:hover:not(:disabled){{background:var(--soft);text-decoration:none}}
.zoombar button:disabled{{color:#c8c8c8;cursor:default}}
.zoombar [data-step="0"]{{display:none}}
.inline-zoom.zoomed .zoombar [data-step="0"]{{display:grid}}
.sensor-sheet{{display:grid;grid-template-columns:minmax(0,1.58fr) minmax(320px,1fr);align-items:center;gap:clamp(22px,4vw,56px);padding:30px 0;border-bottom:1px solid var(--line);break-inside:avoid}}
.sensor-sheet h3{{font-size:20px;margin-bottom:16px}}
.sensor-sheet dd{{white-space:normal;font-weight:400}}
.sensor-sheet dt{{color:var(--text);font-weight:600;line-height:1.35}}
.sensor-sheet dt a{{font:600 14px var(--mono);color:var(--ink);margin-right:7px;text-decoration-color:currentColor}}
.sensor-sheet dd,.sensor-sheet figcaption{{font-size:14px;line-height:1.48;color:var(--muted);margin:4px 0 14px}}
.sensor-sheet dd:last-child{{margin:4px 0 0}}
.sensor-sheet figcaption{{font-size:13px;margin:10px auto 0;text-align:center;max-width:65ch}}
.sensor-sheet .instrument,.sensor-sheet use:not([href^="#face-"],[href^="#frame-"]){{fill:var(--ink);stroke:var(--ink)}}
.sensor-sheet .sight{{stroke:var(--ink);stroke-width:1.5;stroke-dasharray:6 5}}
.sensor-sheet .pins{{stroke:var(--ink);stroke-width:1.4}}
.sensor-sheet text{{font:16px var(--mono);text-anchor:middle;stroke:none;fill:#171717}}
.sensor-sheet .guide{{stroke:#666;stroke-width:1}}
.sensor-sheet .pins text{{paint-order:stroke;stroke:white;stroke-width:5;fill:var(--ink);font-weight:650;text-decoration:underline;text-underline-offset:3px}}
.sensor-sheet a:hover text{{fill:black}}
.sensor-sheet .footprint{{fill:#875515}}
#essais-vision{{padding:28px 0 18px;break-inside:avoid}}
#essais-vision .bar a,#essais-vision summary{{font-size:14px;color:var(--ink)}}
.vision-plans{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px;margin:16px 0 18px}}
.vision-plans svg{{display:block;width:100%;height:auto}}
.vision-plans .aim,.vision-plans .sweep{{fill:none;stroke:var(--ink);stroke-width:2}}
.vision-plans .aim{{stroke-dasharray:7 5}}
.vision-plans .lens{{fill:var(--ink);stroke:white;stroke-width:1}}
.vision-plans .wash{{fill:var(--ink);opacity:.11}}
.vision-plans text{{font:600 19px var(--mono);fill:var(--ink);text-anchor:middle;paint-order:stroke;stroke:white;stroke-width:5}}
.vision-plans figcaption{{display:flex;align-items:baseline;justify-content:space-between;gap:6px;border-top:1px solid var(--line);padding-top:10px;font-size:14px}}
.vision-plans strong{{font:600 16px var(--mono);color:var(--ink);white-space:nowrap}}
details{{margin-top:12px}}
summary{{width:fit-content;color:var(--text)}}
details[open] summary{{margin-bottom:8px}}
footer{{padding:18px 0 32px;font-size:13px;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px}}
@media screen and (max-width:900px){{
 .sensor-sheet{{grid-template-columns:minmax(0,1fr)}}
 .vision-plans{{grid-template-columns:1fr;gap:18px}}
 .vision-plans figure{{width:100%;max-width:440px;margin:auto}}
 .zoombar{{position:static;float:right;flex-direction:row;margin:6px 0 0 10px;box-shadow:none}}
 .zoombar button+button{{border:0;border-left:1px solid var(--line)}}
 .viewport{{clear:both}}
}}
@media screen and (max-width:560px){{
 .site-nav{{gap:10px;font-size:13px}}
 .site-nav .brand{{font-size:17px}}
}}
@media print{{
 header,footer,.zoombar{{display:none!important}}
 .inline-zoom .viewport>svg{{transform:none!important}}
}}
</style>
</head>
<body>
<header class="site-header"><nav class="site-nav" aria-label="Navigation principale">
<a class="brand" href="index.html">Nano S</a>
<a href="index.html">Suivi</a>
<a href="nano-bom.html">Plans</a>
<a class="cur" href="nano-capteurs.html" aria-current="page">Capteur</a>
<a href="nano-bom.html#bom">BOM</a>
<a href="nano-s.html#simulation">Simulateur</a>
<a href="nano-feetech.html">Essais</a>
<a href="nano-ai.html">AI Lab</a>
</nav></header>

<!-- Shared SVG defs used by base & trial sheets -->
<svg style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true"><defs>
{tray_face}
{face_dep}
{frame_top}
{frame_side}
</defs></svg>

<main>
<section id="capteurs-top">
<div class="bar">
<h2>Capteurs · implantation et champs de vision</h2>
<span>Cotes en mm · liens vers la <a href="nano-bom.html#bom">nomenclature</a></span>
</div>
<div class="specs">
<div><span>V01 · Scène (intrados S3)</span><b class="c-blue">Orbbec Gemini 335 · 86° × 55°</b></div>
<div><span>V02 · Poignet (prise)</span><b class="c-teal">RGB 32 × 32 mm · 100° × 68°</b></div>
<div><span>V03 / V04 · Pince</span><b>2 films pression · effort opt.</b></div>
<div><span>V05 / V06 · Socle</span><b>RPLIDAR C1 + 6 ToF VL53L5CX</b></div>
</div>

<article class="plate" id="section-haute">
<div class="plate-head">
<h3>01 · Section haute · V01, V02 et cônes de vision</h3>
<span>Face · Profil · Trois quarts — géométrie S3 et bras SO-101</span>
</div>
<figure class="figure inline-zoom">
<div class="viewport">
{upper_svg}
</div>
</figure>
<div class="legend">
<span><b class="b-blue">V01</b> Gemini 335 encastrée à 150° dans S3 (0 mm de saillie, axe à 30°) · cône 86° × 55° RGB (90° × 65° prof. en pointillé)</span>
<span><b class="b-teal">V02</b> Module RGB 32 × 32 mm sur le flanc du poignet · cône 100° × 68° centré sur la prise</span>
</div>
</article>

<article class="plate" id="pince-detail">
<div class="plate-head">
<h3>02 · Pince et poignet · détail des capteurs</h3>
<span>Face · Profil dessus · Trois quarts — échelle agrandie</span>
</div>
<figure class="figure inline-zoom">
<div class="viewport">
{gripper_svg}
</div>
</figure>
<div class="legend">
<span><b class="b-teal">V02</b> Carte USB OV9732 (32 × 32 mm, ~15 g) + objectif M12 réglé à 115,5 mm, déport 40 × 48 mm, câble hors J6 (option D405 profondeur)</span>
<span><b class="b-blue">V03</b> Deux films de pression sous patins démontables</span>
<span><b class="b-blue">V04</b> Anneau effort 6 axes (option vitre, entre J5 et J6)</span>
</div>
</article>

{v01_html}

{base_html}

{ev_html}
</section>
</main>

<footer>
<span>Nano S · Plans capteurs — implantation proposée, cotes à valider avant perçage.</span>
<span><a href="nano-bom.html">Plans mécaniques</a> · <a href="nano-bom.html#bom">Nomenclature</a> · <a href="camera-trials.csv" download>camera-trials.csv</a></span>
</footer>

<script>
const all=s=>[...document.querySelectorAll(s)];
function inlineZoom(fig){{
  const view=fig.querySelector('.viewport'),art=view.querySelector('svg'),MAX=8;
  const bar=document.createElement('div');
  bar.className='zoombar';
  bar.setAttribute('aria-label','Zoom · '+(art.getAttribute('aria-label')||'Plan'));
  bar.innerHTML='<button type="button" data-step="1" title="Zoomer">+</button><button type="button" data-step="-1" title="Dézoomer">−</button><button type="button" data-step="0" title="Réinitialiser">0</button>';
  fig.prepend(bar);
  let s=1,x=0,y=0;
  const apply=()=>{{
    const w=view.clientWidth,h=view.clientHeight;
    s=Math.min(MAX,Math.max(1,s));
    x=Math.min(0,Math.max(w-w*s,x));y=Math.min(0,Math.max(h-h*s,y));
    art.style.transform=s>1?`translate(${{x}}px,${{y}}px) scale(${{s}})`:'';
    fig.classList.toggle('zoomed',s>1);
    bar.querySelector('[data-step="-1"]').disabled=s<=1;
    bar.querySelector('[data-step="1"]').disabled=s>=MAX;
  }};
  const point=(cx,cy)=>{{const r=view.getBoundingClientRect();return[cx-r.left,cy-r.top]}};
  const zoomAt=(px,py,next)=>{{next=Math.min(MAX,Math.max(1,next));x=px-(px-x)*next/s;y=py-(py-y)*next/s;s=next;apply()}};
  bar.addEventListener('click',e=>{{
    const b=e.target.closest('[data-step]');if(!b)return;
    const step=+b.dataset.step;
    if(!step){{s=1;x=y=0;apply();return}}
    zoomAt(view.clientWidth/2,view.clientHeight/2,s*(step>0?1.6:1/1.6));
  }});
  view.addEventListener('wheel',e=>{{if(!e.ctrlKey)return;e.preventDefault();zoomAt(...point(e.clientX,e.clientY),s*Math.exp(-e.deltaY*.01))}},{{passive:false}});
  let drag=null;
  view.addEventListener('pointerdown',e=>{{if(e.pointerType==='touch'||e.button||s<=1||e.target.closest('a'))return;drag={{x:e.clientX-x,y:e.clientY-y}};view.setPointerCapture(e.pointerId);fig.classList.add('dragging')}});
  view.addEventListener('pointermove',e=>{{if(drag){{x=e.clientX-drag.x;y=e.clientY-drag.y;apply()}}}});
  const stop=()=>{{drag=null;fig.classList.remove('dragging')}};
  view.addEventListener('pointerup',stop);view.addEventListener('pointercancel',stop);
  view.addEventListener('dblclick',e=>{{e.preventDefault();zoomAt(...point(e.clientX,e.clientY),s*2)}});
  new ResizeObserver(apply).observe(view);
  apply();
}}
all('.inline-zoom').forEach(inlineZoom);
</script>
</body>
</html>
"""
    OUT_PAGE.write_text(page, encoding="utf-8")
    print(f"Wrote {OUT_PAGE} ({len(page)//1024} kB)", flush=True)


if __name__ == "__main__":
    build_page()
