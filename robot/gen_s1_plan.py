"""Draw technical views from the Nano section STL files and write them into nano-bom.html.

uv run --python 3.13 --with numpy --with trimesh --with shapely --with scikit-image --with bpy==5.3.1 python robot/gen_s1_plan.py s1 s2 s3

Orthographic views, at 1 unit per mm. A depth buffer of the
whole mesh gives the lines: wherever the depth jumps between neighbouring pixels (outline, rims of the
openings, walls seen edge-on), thinned to one pixel and traced into polylines.
"""

import argparse
import re
from pathlib import Path

import numpy as np
import trimesh
from shapely import MultiLineString, line_merge
from skimage.morphology import closing, disk, skeletonize

HERE = Path(__file__).parent
PAGE = HERE / "nano-bom.html"
VIEWS = [  # name, direction to the camera, frame width, frame x in the page drawing
    ("face", (0, -1, 0), 328, 85),
    ("profil", (1, 0, 0), 136, 510),
    ("trois-quarts", (-1.06, -1, 0.42), 392, 736),
]
TOP, HEIGHT, PX = 12, 624, 4  # frame top and height in the drawing; depth buffer pixels per mm
STEP = 1.5  # mm of depth between neighbouring pixels that makes a line


def depth_buffer(points, faces, width, height):
    """Nearest z per pixel, rasterising each triangle over its bounding box."""
    z = np.full((height, width), -np.inf)
    tri = points[faces]
    lo = np.floor(tri[:, :, :2].min(axis=1)).astype(int)
    hi = np.ceil(tri[:, :, :2].max(axis=1)).astype(int)
    for t, (x0, y0), (x1, y1) in zip(tri, lo, hi):
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, width - 1), min(y1, height - 1)
        if x0 > x1 or y0 > y1:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-9:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
        w2 = 1 - w0 - w1
        inside = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        depth = np.where(inside, w0 * az + w1 * bz + w2 * cz, -np.inf)
        block = z[y0 : y1 + 1, x0 : x1 + 1]
        np.maximum(block, depth, out=block)
    return z


def view(mesh, direction, width, height):
    import bpy  # noqa: F401  (provides mathutils)
    from mathutils import Vector

    rotation = Vector(direction).to_track_quat("Z", "Y")
    local = mesh.vertices @ np.array(rotation.to_matrix())
    center = (local.min(axis=0) + local.max(axis=0)) / 2
    # Drawing coordinates: x right, y down, z toward the viewer, origin at the frame corner.
    p = np.column_stack(
        (local[:, 0] - center[0] + width / 2, center[1] - local[:, 1] + height / 2, local[:, 2])
    )
    z = depth_buffer(p * (PX, PX, 1), mesh.faces, width * PX, height * PX)
    z[~np.isfinite(z)] = z[np.isfinite(z)].min() - 500
    return trace(z)


def trace(z, interior=False):
    # A line wherever the depth jumps between neighbouring pixels: outline, rims and walls seen edge-on.
    # It is drawn on the nearer pixel, so a rim stays on the surface that hides the one behind.
    edge = np.zeros(z.shape, bool)
    for axis in (0, 1):
        d = np.diff(z, axis=axis)
        jump = np.abs(d) > STEP
        if interior:
            jump &= np.abs(d) < 1e4  # Assembly silhouettes are drawn separately.
        near_first = jump & (d < 0)
        near_second = jump & (d > 0)
        if axis == 0:
            edge[:-1] |= near_first
            edge[1:] |= near_second
        else:
            edge[:, :-1] |= near_first
            edge[:, 1:] |= near_second
    skeleton = skeletonize(closing(edge, disk(1)))
    ys, xs = np.nonzero(skeleton)
    on = set(zip(ys.tolist(), xs.tolist()))
    segments = []
    for y, x in on:
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            if (y + dy, x + dx) in on and not (dy and dx and ((y, x + dx) in on or (y + dy, x) in on)):
                segments.append(((x / PX, y / PX), ((x + dx) / PX, (y + dy) / PX)))
    lines = line_merge(MultiLineString(segments))
    return "".join(
        "M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in line.simplify(0.35).coords)
        for line in getattr(lines, "geoms", [lines])
        if line.length > 2.5
    )


def drawing(section, mesh):
    views, height = VIEWS, HEIGHT
    if section != "s1":
        # Look at the outside of the bend on S2 and into the fork on S3.
        side = -1 if section == "s2" else 1
        height = 380
        views = [
            ("face", (0, -1, 0), 380, 65),
            ("profil", (side, 0, 0), 136, 488),
            ("trois-quarts", (side * .92, -1, .62), 400, 660),
        ]
    paths = []
    for name, direction, width, x in views:
        d = view(mesh, direction, width, height)
        print(section, name, len(d) // 1024, "kB", flush=True)
        paths.append(f'<path transform="translate({x} {TOP})" d="{d}"/>')
    block = '<g class="lines" fill="none" stroke="#111" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round">\n'
    block += "\n".join(paths) + "\n</g>"
    if section != "s1":
        w, depth, h = map(round, mesh.extents)
        left, right = 255 - w // 2, 255 + w // 2
        top, bottom = 202 - h // 2, 202 + h // 2
        # Extend the dimension lines up to the nearest tangent on the curved outline.
        x, _, z = (mesh.vertices - mesh.bounds.mean(axis=0)).T
        x, y = 255 + x, 202 - z
        xt = round(x[y < y.min() + 1].min()) - 6
        xb = round(x[y > y.max() - 1].min()) - 6
        yl = round(y[x < x.min() + 1].max()) + 6
        yr = round(y[x > x.max() - 1].max()) + 6
        if section == "s3":
            block += """
<g fill="none" stroke="#333" stroke-width="1.6">
<path stroke="#aaa" d="M515 28V62M597 28V62"/>
<path d="M515 36H597"/>
<path stroke-width="2.6" d="M507 44l16 -16M589 44l16 -16"/>
</g>
<text x="556" y="25">82</text>"""
        block += f"""
<g fill="none" stroke="#333" stroke-width="1.6">
<path stroke="#aaa" d="M37 {top}H{xt}M37 {bottom}H{xb}M{left} {yl}V424M{right} {yr}V424M500 {bottom+6}V424M612 {bottom+6}V424"/>
<path d="M45 {top}V{bottom}M{left} 414H{right}M500 414H612"/>
<path stroke-width="2.6" d="M36 {top+9}l18 -18M36 {bottom+9}l18 -18M{left-9} 423l18 -18M{right-9} 423l18 -18M491 423l18 -18M603 423l18 -18"/>
</g>
<text transform="translate(30 202) rotate(-90)">{h}</text>
<text x="255" y="403">{w}</text><text x="556" y="403">{depth}</text>
<g class="views"><text x="255" y="476">Face</text><text x="556" y="476">Profil</text><text x="860" y="476">Trois quarts</text></g>"""
    return block


def measurements(html, section, mesh):
    sample = trimesh.load(HERE / section / f"{section}-essai.stl")

    def size(part):
        return " × ".join(str(round(v)) for v in part.extents)

    # A single connected cavity with N windows has genus N - 1.
    windows = 2 - mesh.euler_number // 2
    tag = (f'<template id="{section}-views" data-size="{size(mesh)}" data-windows="{windows}" '
           f'data-volume="{round(mesh.volume / 1000)}" data-mass="{round(mesh.volume * .00128)}" '
           f'data-sample-size="{size(sample)}" data-sample-volume="{round(sample.volume / 1000)}">')
    html, count = re.subn(f'<template id="{section}-views"[^>]*>', tag, html)
    assert count == 1
    return html


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sections", nargs="*", metavar="SECTION")
    html = PAGE.read_text()
    sections = parser.parse_args().sections or ["s1"]
    if not set(sections) <= {"s1", "s2", "s3"}:
        parser.error("expected s1, s2 or s3")
    for section in sections:
        mesh = trimesh.load(HERE / section / f"{section}-petg.stl")
        html = measurements(html, section, mesh)
        start, end = f"<!-- {section}:start -->", f"<!-- {section}:end -->"
        html, n = re.subn(start + ".*?" + end, start + drawing(section, mesh) + end, html, flags=re.DOTALL)
        assert n == 1
    PAGE.write_text(html)
