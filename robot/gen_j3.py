"""Section of the J3 drive unit in the plane of its axis, for nano-j3.html.

Every outline is cut from the meshes of the 3D plan. Same environment as gen_plan_3d.py.
"""
import re
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely import box
from shapely.ops import unary_union

import gen_plan_3d as plan
import nano_harness as kit
from nano_arm import upper_arm

HERE = Path(__file__).parent
K, X0, Y0 = 6.2, 330, 385  # Pixels per mm, then the J3 axis on the sheet.
WINDOW = box(-46, -60, 112, 60)
INK = {"S3": "#e7e2d6", "arm": "#f3f1ea", "gear": "#cfd8dd", "motor": "#e3e9ec", "kit": "#b9c4ca"}


def cut(mesh):
    """Outlines of a mesh at Z0, arm along +X and the axis of J3 along Y. Slightly off, clear of coplanar faces."""
    out = []
    for piece in mesh.split(only_watertight=False):
        line = piece.section(plane_origin=[0, 0, 0.35], plane_normal=[0, 0, 1])
        if line is None:
            continue
        flat, to3d = line.to_2D()
        assert np.allclose(np.abs(to3d[2, 2]), 1)
        for p in flat.polygons_full:
            ring = lambda c: (np.column_stack([c, np.zeros(len(c)), np.ones(len(c))]) @ to3d.T)[:, :2]
            shape = type(p)(ring(np.array(p.exterior.coords)), [ring(np.array(h.coords)) for h in p.interiors])
            out.append(shape.buffer(0).intersection(WINDOW))
    return [p for p in out if not p.is_empty]


def path(shape):
    d = ""
    for poly in getattr(shape, "geoms", [shape]):
        if poly.geom_type != "Polygon":
            continue
        for ring in (poly.exterior, *poly.interiors):
            d += "M" + "L".join(f"{X0 + K * x:.1f} {Y0 - K * y:.1f}" for x, y in ring.simplify(0.03).coords[:-1]) + "Z"
    return d


def dim(a, b, at, text, vertical=False):
    """Dimension between two values of an axis, drawn at a value of the other."""
    if vertical:
        x, p, q = X0 + K * at, Y0 - K * a, Y0 - K * b
        line, ticks = f"M{x:.1f} {p:.1f}V{q:.1f}", "".join(f"M{x - 5:.1f} {v + 5:.1f}l10-10" for v in (p, q))
        label = f'<text transform="translate({x - 7:.1f} {(p + q) / 2:.1f}) rotate(-90)">{text}</text>'
    else:
        y, p, q = Y0 - K * at, X0 + K * a, X0 + K * b
        line, ticks = f"M{p:.1f} {y:.1f}H{q:.1f}", "".join(f"M{v - 5:.1f} {y + 5:.1f}l10-10" for v in (p, q))
        label = f'<text x="{(p + q) / 2:.1f}" y="{y - 7:.1f}">{text}</text>'
    return f'<path class="dim" d="{line}"/><path class="tick" d="{ticks}"/>{label}'


def main():
    arm = upper_arm()
    unit = plan.place(plan.drive_unit(whole=True), [[-1, 0, 0], [0, -1, 0], [0, 0, 1]], [0, 41, 0])
    fixed, moving = kit.shoulder_kit()
    fixed.apply_translation([0, 0, -1245])
    # Cheeks of S3 as in the plan: 15 mm of print from Y ±41 to ±56, bored for the pivot.
    cheeks = [box(-46, 41, 44, 56), box(-46, -56, 44, -41).difference(box(-12.4, -47, 12.4, -41))]
    shaft = [box(-8, -56, 8, -34)]
    art = []
    for name, shapes in (
        ("S3", cheeks),
        ("arm", cut(arm)),
        ("motor", shaft),
        ("gear", cut(unit)),
        ("kit", cut(fixed) + cut(moving)),
    ):
        art += [f'<path d="{path(s)}" fill="{INK[name]}"/>' for s in sorted(shapes, key=lambda s: -s.area)]
    centre = f'<path class="axis" d="M{X0} {Y0 - K * 62:.1f}V{Y0 + K * 62:.1f}M{X0 - K * 50:.1f} {Y0}H{X0 + K * 112:.1f}"/>'
    dims = dim(-41, 41, -51, "82", True) + dim(-56, 56, -58, "112", True)
    dims += dim(-33.9, 41, 99, "74,9", True) + dim(-37.4, 37.4, 61, "Ø 74,8")
    marks = [
        ("1", (30, 48.5), (62, 53)), ("2", (13, 36), (70, 45)), ("3", (27.5, 27), (78, 37)),
        ("4", (30, -5), (62, -46)), ("5", (52, 24), (86, 28)), ("6", (10, -44.5), (24, -64)),
        ("7", (-19.5, -48), (-30, -64)),
    ]
    call = "".join(
        f'<path class="dim" d="M{X0 + K * a[0]:.1f} {Y0 - K * a[1]:.1f}L{X0 + K * b[0]:.1f} {Y0 - K * b[1]:.1f}"/>'
        f'<circle cx="{X0 + K * a[0]:.1f}" cy="{Y0 - K * a[1]:.1f}" r="3"/>'
        f'<circle class="bubble" cx="{X0 + K * b[0]:.1f}" cy="{Y0 - K * b[1]:.1f}" r="14"/>'
        f'<text x="{X0 + K * b[0]:.1f}" y="{Y0 - K * b[1] + 5.5:.1f}">{n}</text>'
        for n, a, b in marks
    )
    svg = "\n".join(["".join(art), centre, dims, call])
    page = HERE / "nano-j3.html"
    text, count = re.subn(r"(<g id=\"cut\">).*?(</g>)", lambda m: m[1] + svg + m[2], page.read_text(), flags=re.S)
    assert count == 1
    page.write_text(text)
    spans = [unary_union(cut(m)).bounds for m in (arm, unit)]
    print("arm and unit in section (mm)", np.round(spans, 1).tolist())


if __name__ == "__main__":
    main()
