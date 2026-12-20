"""Generate the three open chassis views for nano-bom.html (all coordinates in mm).

uv run --with shapely --with cadquery-ocp==8.0.1.1 python gen_chassis.py "3606-0000-0096 assembly.STEP"
Use the same goBILDA archive as gen_blueprints.py. The model follows driveTray() in nano-s.html.
"""

import math
import sys
from pathlib import Path

from gen_blueprints import dim, line, outline, read_step, text, visible_edges
from OCP.BRep import BRep_Builder
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Compound

PAGE = Path(__file__).with_name("nano-bom.html")
YAW, PITCH = map(math.radians, (28, 34))
C, S = math.cos(YAW), math.sin(YAW)
U, V = math.cos(PITCH), math.sin(PITCH)
VIEWS = {
    "oblique": ((S * U, -C * U, V), (C, S, 0)),
    "top": ((0, 0, 1), (1, 0, 0)),
    "side": ((0, -1, 0), (1, 0, 0)),
}


def chassis(wheel):
    builder = BRep_Builder()
    shape = TopoDS_Compound()
    builder.MakeCompound(shape)

    def block(x, y, z, w, d, h, radius=0):
        origin = gp_Pnt(x - w / 2, y - d / 2, z)
        solid = BRepPrimAPI_MakeBox(origin, w, d, h).Shape()
        if radius:
            fillet = BRepFilletAPI_MakeFillet(solid)
            edges = TopExp_Explorer(solid, TopAbs_EDGE)
            while edges.More():
                fillet.Add(radius, TopoDS.Edge(edges.Current()))
                edges.Next()
            solid = fillet.Shape()
        builder.Add(shape, solid)

    def boss(x, y, z, r, h, direction=(0, 0, 1)):
        axis = gp_Ax2(gp_Pnt(x, y, z), gp_Dir(*direction))
        builder.Add(shape, BRepPrimAPI_MakeCylinder(axis, r, h).Shape())

    def board(x, y, w, d):
        block(x, y, 32, w, d, 5)
        block(x, y, 37, w - 2, d - 2, 2)
        block(x + 6, y, 39, 24, 23, 5)
        for sy in (-1, 1):
            block(x - w / 2 + 10, y + sy * d * 0.21, 39, 14, d * 0.31, 11)
            for sx in (-1, 1):
                boss(x + sx * (w / 2 - 5), y + sy * (d / 2 - 5), 39, 2, 2)
        for j in range(-2, 3):
            block(x + w / 2 - 9, y + j * 6, 39, 6, 3, 7)

    # X points left in plan. The battery and boards are reserved volumes, without ballast.
    block(0, 0, 24, 396, 228, 8)
    block(0, 0, 32, 220, 140, 75, 4)
    for sign in (-1, 1):
        block(73 * sign, 0, 107, 11, 132, 1)
        block(0, 20 * sign, 107, 34, 2, 0.8)
        board(154, sign * 31, 70, 45)
    board(-154, 0, 76, 94)

    for sx in (-1, 1):
        x = sx * 250
        block(x, 0, 24, 104, 156, 8)
        for sy in (-1, 1):
            # Centre the STEP on its axle, turning the first roller up. Mirror
            # opposite hands so that the upper roller axes form an X in plan.
            hand = sx * sy
            t = gp_Trsf()
            t.SetValues(0, hand, 0, x - hand * 15.30044, 0, 0, 1, sy * 102 - 3.19654, 1, 0, 0, 48 + 49.45409)
            builder.Add(shape, BRepBuilderAPI_Transform(wheel, t).Shape())

            # ST-3215 envelope, 3.635 shim, and provisional hub from the simulation.
            mx = x - sx * (45.23 / 2 - 12.5)
            block(mx, sy * 57.25, 32, 49, 38, 3.635)
            # Cover seams and shaft shoulders from the ST-3215 profile.
            for lo, hi in [(-14.85, -9), (-9, 4), (4, 14.15)]:
                block(mx, sy * (57.25 - (lo + hi) / 2), 35.635, 45.23, hi - lo, 24.73, 0.65)
            for sign in (-1, 1):
                start = 14.85 if sign == 1 else 14.15
                for r, stop in [(11.8, 15.9), (6.5, 17.5), (2.95, 18.25)]:
                    boss(x, sy * (57.25 + sign * start), 48, r, stop - start, (0, sy * sign, 0))
                    start = stop
            block(mx, sy * 57.25, 60.365, 28, 13, 0.4)
            boss(x, sy * 75.5, 48, 12, 7.5, (0, sy, 0))
            boss(x, sy * 83, 48, 8, 11, (0, sy, 0))
    BRepMesh_IncrementalMesh(shape, 0.045, False, 0.14, True)
    return shape


def projection(shape, view):
    lines = visible_edges(shape, *VIEWS[view])
    detail, main = [], []
    for edge in lines.geoms:
        if edge.length > 0.18:
            target = main if edge.length > 35 else detail
            target.append("M" + " ".join(f"{x:g},{y:g}" for x, y in edge.simplify(0.07).coords))
    return f'<path d="{"".join(detail)}"/>\n<path stroke-width=".89" d="{"".join(main)}"/>'


def ref(code, label, x, y, align="middle"):
    url = "nano-feetech.html#speed" if code == "R02" else f"#p-{code}"
    return f'<a href="{url}">{text(x, y, label, align=align)}</a>'


def oblique():
    def callout(point, end, code, name, note):
        x, y, z = point
        a, b = round(C * x + S * y, 2), round(V * (S * x - C * y) - U * z, 2)
        u, v = end
        sign = 1 if u > a else -1
        align = "start" if sign > 0 else "end"
        tx = u + sign * 18
        return (
            f'<path class="leader" d="M{a} {b}L{u} {v}h{sign * 12}"/>'
            f'<circle cx="{a}" cy="{b}" r="2" fill="#111" stroke="white" stroke-width=".6"/>'
            + ref(code, f"{code} · {name}", tx, v - 1, align)
            + text(tx, v + 13, note, style="note", align=align)
        )

    return (
        callout((-250, 102, 91), (-243, -206), "R01", "Mecanum", "10 galets à 45°")
        + callout((0, 38, 107), (69, -196), "P01", "Batterie", "220 × 140 × 75")
        + callout((154, 31, 44), (197, -129), "C04", "Cartes TTL", "2 × (70 × 45)")
        + callout((-154, 0, 44), (-200, 45), "C02", "Calculateur", "76 × 94")
        + callout((23, -114, 28), (-78, 114), "B01", "Plateau", "396 × 228 × 8")
        + callout((250, 56, 60), (260, 100), "R02", "Traction", "ST-3215")
    )


def top():
    # Project the two wall boundaries as a reference only. The cover is removed.
    s = '<g class="cover">'
    for d in (0, 8):
        s += f'<rect x="{d - 325}" y="{d - 135}" width="{650 - 2 * d}" height="{270 - 2 * d}" rx="{42 - d}"/>'
    s += "</g>"
    s += dim(-325, 325, -95, -190, "650") + dim(-250, 250, -102, -159, "500")
    s += dim(-135, 135, -283, -362, "270", True) + dim(-102, 102, 250, 359, "204", True)
    s += dim(-198, 198, 114, 165, "396")
    s += dim(-302, -198, 78, 165, "104") + dim(198, 302, 78, 165, "104")
    s += dim(-70, 70, 76, 52, "140", True) + dim(-110, 110, 70, 92, "220")
    s += dim(-114, 114, -113, -93, "228", True) + dim(-78, 78, 272, 286, "156", True)
    for x in (-250, 250):
        for y in (-102, 102):
            s += line(x - 53, y, x + 53, y, "axis") + line(x, y - 25, x, y + 25, "axis")
            s += ref("R02", "R02", x * 0.96, y * 0.56 + 4)
    s += ref("P01", "P01", 0, 4) + ref("C02", "C02", -154, 4)
    for y in (-31, 31):
        s += ref("C04", "C04", 154, y + 4)
    return s + text(-320, 165, "← +X", align="end") + text(320, 165, "+Y ↑", align="start")


def profile():
    shell = " ".join(f"{x:.2f},{-z:.2f}" for x, z in outline("B01").exterior.coords)
    s = f'<polygon class="cover" points="{shell}"/>'
    s += line(-336, 0, 336, 0)
    for x in (-250, 250):
        s += line(x, -102, x, 6, "axis") + line(x - 55, -48, x + 55, -48, "axis")
    s += dim(-250, 250, -48, 34, "500")
    s += dim(-96, 0, -250, -352, "Ø 96", True) + dim(-48, 0, 250, 349, "48", True)
    s += dim(-107, -32, 110, 87, "75", True)
    s += dim(-24, 0, -10, 0, "24", True)
    s += '<path class="leader" d="M-250 -89L-222 -129h12"/><circle cx="-250" cy="-89" r="1.8" fill="#111"/>'
    s += ref("R01", "Galet 41 × Ø 16,11", -205, -127, "start")
    # Angular pitch between the upper roller and the next one.
    s += '<path class="measure" d="M250 -96V-119M279.4 -88.45L291.73 -105.44M250 -112A64 64 0 0 1 287.62 -99.78"/>'
    s += text(274, -118, "36°")
    return s


def figures(paths):
    for view, box, title, caption, notes in [
        (
            "oblique",
            "-400 -235 800 400",
            "Trois quarts",
            "Socle sans capot · Implantation sans lest",
            oblique,
        ),
        ("top", "-400 -218 800 403", "Dessus", "Montage en X · Encombrement de la coque en pointillés", top),
        ("side", "-400 -194 800 250", "Profil", "Axes à 48 mm du sol · Garde au sol de 24 mm", profile),
    ]:
        yield f'''<figure class="figure inline-zoom chassis-view">
<div class="viewport"><svg class="art" role="img" aria-label="Ossature du socle · {title}" viewBox="{box}" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#151515" stroke-width=".59" stroke-linejoin="round" stroke-linecap="round">
<g id="frame-{view}">
{paths[view]}
</g>
{notes()}
</svg></div>
<figcaption class="cap"><span><strong>{title}</strong> · {caption}</span><button data-zoom aria-label="Agrandir · Socle · {title}">Agrandir</button></figcaption>
</figure>'''


def write_views(paths):
    before, rest = PAGE.read_text().split("<!-- chassis:start -->")
    _, after = rest.split("<!-- chassis:end -->")
    PAGE.write_text(
        before + "<!-- chassis:start -->\n" + "\n".join(figures(paths)) + "\n<!-- chassis:end -->" + after
    )


if __name__ == "__main__":
    shape = chassis(read_step(sys.argv[1]))
    write_views({view: projection(shape, view) for view in VIEWS})
