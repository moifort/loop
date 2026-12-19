"""Draw the S1 technical views from s1/s1-petg.stl and write them into nano-bom.html.

uv run --python 3.13 --with numpy --with trimesh --with shapely --with scikit-image --with bpy==5.3.1 python robot/gen_s1_plan.py

Same orthographic views and framing as the renders in gen_s1.py, at 1 unit per mm. A depth buffer of the
whole mesh gives the lines: wherever the depth jumps between neighbouring pixels (outline, rims of the
openings, walls seen edge-on), thinned to one pixel and traced into polylines.
"""

import re
from pathlib import Path

import bpy  # noqa: F401  (provides mathutils)
import numpy as np
import trimesh
from mathutils import Vector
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


def view(mesh, direction, width):
    rotation = Vector(direction).to_track_quat("Z", "Y")
    local = mesh.vertices @ np.array(rotation.to_matrix())
    center = (local.min(axis=0) + local.max(axis=0)) / 2
    # Drawing coordinates: x right, y down, z toward the viewer, origin at the frame corner.
    p = np.column_stack(
        (local[:, 0] - center[0] + width / 2, center[1] - local[:, 1] + HEIGHT / 2, local[:, 2])
    )
    z = depth_buffer(p * (PX, PX, 1), mesh.faces, width * PX, HEIGHT * PX)
    z[~np.isfinite(z)] = z[np.isfinite(z)].min() - 500
    # A line wherever the depth jumps between neighbouring pixels: outline, rims and walls seen edge-on.
    # It is drawn on the nearer pixel, so a rim stays on the surface that hides the one behind.
    edge = np.zeros(z.shape, bool)
    for axis in (0, 1):
        d = np.diff(z, axis=axis)
        jump = np.abs(d) > STEP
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


if __name__ == "__main__":
    mesh = trimesh.load(HERE / "s1" / "s1-petg.stl")
    paths = []
    for name, direction, width, x in VIEWS:
        d = view(mesh, direction, width)
        print(name, len(d) // 1024, "kB", flush=True)
        paths.append(f'<path transform="translate({x} {TOP})" d="{d}"/>')
    block = '<g class="lines" fill="none" stroke="#111" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round">\n'
    block += "\n".join(paths) + "\n</g>"
    html = PAGE.read_text()
    html, n = re.subn(
        r"<!-- s1:start -->.*?<!-- s1:end -->",
        f"<!-- s1:start -->{block}<!-- s1:end -->",
        html,
        flags=re.DOTALL,
    )
    assert n == 1
    PAGE.write_text(html)
