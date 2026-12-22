"""Generate the Nano S cutaway and Mecanum drawings embedded in nano-bom.html.

uv run --with shapely --with cadquery-ocp==8.0.1.1 python gen_blueprints.py "3606-0000-0096 assembly.STEP"
The goBILDA assembly is in https://www.gobilda.com/content/step_files/3213-3606-0002.zip.
Omit the STEP argument to retain the three wheel projections already in the page.
"""

import math
import re
import sys
from pathlib import Path

from nano_ribs import designs, lattice
from shapely import MultiLineString, Polygon, box, line_merge, union_all
from shapely.affinity import affine_transform, translate

HERE = Path(__file__).parent
BLUE, INK, LIGHT = "#111", "#111", "#fff"


def read_step(filename):
    from OCP.STEPControl import STEPControl_Reader

    step = STEPControl_Reader()
    step.ReadFile(filename)
    assert step.TransferRoots()
    shape = step.OneShape()
    return shape


def visible_edges(shape, direction, right):
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.HLRBRep import HLRBRep_PolyAlgo, HLRBRep_PolyHLRToShape
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS

    algo = HLRBRep_PolyAlgo()
    algo.Load(shape)
    axis = gp_Ax2(gp_Pnt(), gp_Dir(*direction), gp_Dir(*right))
    algo.Projector(HLRAlgo_Projector(axis))
    algo.Update()
    edges = HLRBRep_PolyHLRToShape()
    edges.Update(algo)
    cast_edge = TopoDS.Edge if hasattr(TopoDS, "Edge") else TopoDS.Edge_s
    lines = set()
    for comp in [edges.VCompound(), edges.OutLineVCompound()]:
        if comp.IsNull():
            continue
        it = TopExp_Explorer(comp, TopAbs_EDGE)
        while it.More():
            curve = BRepAdaptor_Curve(cast_edge(it.Current()))
            a, b = [curve.Value(t) for t in (curve.FirstParameter(), curve.LastParameter())]
            pair = sorted((round(p.X(), 2), round(-p.Y(), 2)) for p in (a, b))
            if pair[0] != pair[1]:
                lines.add(tuple(pair))
            it.Next()
    return line_merge(MultiLineString(sorted(lines)))


def wheel_projections(filename):
    from OCP.BRepMesh import BRepMesh_IncrementalMesh

    shape = read_step(filename)
    BRepMesh_IncrementalMesh(shape, 0.045, False, 0.14, True)
    for direction, right in [((0, 0, 1), (1, 0, 0)), ((1, 0, 0), (0, 0, -1)), ((0.78, 0.48, 1), (1, 0, -0.78))]:
        merged = visible_edges(shape, direction, right)
        x, y, u, v = merged.bounds
        yield "".join(
            "M" + " ".join(f"{a - (x + u) / 2:.2f},{b - (y + v) / 2:.2f}" for a, b in c.simplify(0.05).coords)
            for c in merged.geoms
            if c.length > 0.15
        )


def line(x, y, u, v, style="measure"):
    return f'<path class="{style}" d="M{x:g} {y:g}L{u:g} {v:g}"/>'


def text(x, y, label, angle=0, style="value", align="middle"):
    return f'<text class="{style}" transform="translate({x:g} {y:g}) rotate({angle})" text-anchor="{align}">{label}</text>'


def dim(a, b, base, offset, label, vertical=False):
    def xy(x, y):
        return (y, x) if vertical else (x, y)

    side = 1 if offset > base else -1
    s = line(*xy(a, offset), *xy(b, offset))
    for p in (a, b):
        s += line(*xy(p, base), *xy(p, offset + side * 6), "extension")
        s += line(*xy(p - 4, offset + 4), *xy(p + 4, offset - 4), "tick")
    return s + text(*xy((a + b) / 2, offset - 8), label, -90 if vertical else 0)


def leader(x, y, u, v, label):
    sign = 1 if u > x else -1
    return (
        f'<circle cx="{x}" cy="{y}" r="2.7" fill="{BLUE}"/>'
        + line(x, y, u, v)
        + line(u, v, u + sign * 12, v)
        + text(u + sign * 17, v + 5, label, 0, "note", "start" if sign == 1 else "end")
    )


def panel(name, title, content, h=422):
    return f'''<figure class="figure blueprint">
<svg role="img" aria-label="{name} · {title}" viewBox="0 0 380 {h}" fill="none" stroke-linejoin="round" stroke-linecap="round">
{content}
</svg>
<figcaption class="cap"><span>{title}</span><button data-zoom aria-label="Agrandir · {name} · {title}">Agrandir</button></figcaption>
</figure>'''


def wheel(paths):
    views = []
    for i, (path, title) in enumerate(zip(paths, ["Face", "Profil", "Trois quarts"])):
        s = f'<g transform="translate(190 205) scale(2.94)"><path class="step" id="mecanum-{i}" d="{path}"/></g>'
        if i < 2:
            s += line(190, 44, 190, 360, "axis") + line(
                30 if not i else 105, 205, 350 if not i else 275, 205, "axis"
            )
        if i == 0:
            s += dim(48.88, 331.12, 205, 40, "Ø 96")
            s += text(190, 383, "10 galets · pas de 36°", style="note")
        elif i == 1:
            s += dim(135.32, 244.68, 142, 40, "≈ 37,2")
            s += dim(134.14, 245.86, 300, 362, "38")
            s += text(190, 390, "Encombrement réservé", style="note")
        else:
            s += leader(252, 90, 286, 45, "45°")
            s += text(190, 383, "207 g par roue", style="note")
        views.append(panel("Roue Mecanum", title, s, 412))
    return "\n".join(views)


def outline(code):
    svg = (HERE / "nano-front.svg").read_text()
    pts = re.search(rf'<polygon points="([^"]*)" fill="white" data-id="{code}"', svg)[1]
    return Polygon(
        [((x - 228) / 0.398, (571 - y) / 0.398) for x, y in (map(float, p.split(",")) for p in pts.split())]
    )


def polar(z, r, a):
    a = math.radians(a)
    return r * math.cos(a), z + r * math.sin(a)


def sector(z, start, end):
    return Polygon([(0, z)] + [polar(z, 400, start + i * (end - start) / 60) for i in range(61)])


def truss(poly, z, start, end, n):
    # Keep the original skins around the interfaces. Four 35.25° bays on the
    # fixed arc, two 32° bays on the moving arc, mirrored into the front view.
    voids = []
    step = (end - start - 24) / n
    for i in range(n):
        a = start + 12 + i * step
        plate = lattice(a, a + step, *designs["stiff"])
        voids.extend(translate(Polygon(hole), 0, z) for hole in plate.interiors)
    assert all(poly.contains(hole) for hole in voids)
    return poly.difference(union_all(voids))


def paint(geom, fill, stroke=INK, width=1.3):
    d = ""
    for p in getattr(geom, "geoms", [geom]):
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        for ring in [p.exterior, *p.interiors]:
            d += "M" + " ".join(f"{x:.2f},{y:.2f}" for x, y in ring.coords) + "Z"
    return f'<path d="{d}" fill-rule="evenodd" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def extrude(poly, depth, fill):
    # Sweep the projected boundaries back along the depth axis, then occlude
    # rear edges with the front face. Keep the true section at the near plane.
    poly = poly.buffer(0).simplify(0.025)
    shift = depth * 0.16, -depth * 0.075
    sides = []
    for ring in [poly.exterior, *poly.interiors]:
        for a, b in zip(ring.coords, list(ring.coords)[1:]):
            sides.append(
                Polygon([a, b, (b[0] + shift[0], b[1] + shift[1]), (a[0] + shift[0], a[1] + shift[1])])
            )
    shape = union_all([poly, *[s for s in sides if s.is_valid and s.area > 0.0001]])
    return paint(shape, fill) + paint(poly, "#fff")


def frame():
    fixed, tilt, fork = [outline(f"S0{i}") for i in range(1, 4)]
    ribs1 = truss(fixed, 462, -76, 89, 4)
    ribs2 = truss(tilt, 984, -179, -91, 2)
    # Front projection. The axes of the Nano front sheet are mirrored relative to the BOM.
    project = lambda p: affine_transform(p, [0.31, 0, 0, -0.31, 191, 435])
    face = paint(project(ribs1), LIGHT) + paint(project(ribs2), LIGHT)
    face += paint(project(fork), LIGHT)
    face += line(191, 19, 191, 405, "axis") + line(78, 130, 220, 130, "axis") + line(163, 292, 306, 292, "axis")
    for x, z, label, dx, dy in [(0, 1245, "J3", 44, 16), (-261, 984, "J2", 43, -30), (0, 723, "J1", 46, -32)]:
        x, y = 191 + x * 0.31, 435 - z * 0.31
        face += f'<circle cx="{x}" cy="{y}" r="6" fill="white" stroke="{INK}" stroke-width="1.5"/>'
        face += leader(x, y, x + dx, y + dy, label)
    face += dim(49.05, 210.87, 183, 36, "522", True)

    face += leader(269, 237, 297, 213, "R309") + leader(237, 339, 186, 355, "R213")
    face += text(191, 408, "Rayon médian 261", style="note")

    # Right projection, with the two cheeks and the opening of the fork.
    profile = ""
    for shape in [fixed, tilt]:
        profile += paint(box(84.64, 435 - shape.bounds[3] * 0.31, 119.36, 435 - shape.bounds[1] * 0.31), LIGHT)
    bridge = fork.intersection(sector(984, 115, 179))
    top = 435 - fork.bounds[3] * 0.31
    profile += paint(
        box(84.64, top, 119.36, 435 - fork.bounds[1] * 0.31).difference(
            box(89.29, top - 1, 114.71, 435 - bridge.bounds[3] * 0.31)
        ),
        LIGHT,
    )
    profile += line(102, 18, 102, 400, "axis")
    profile += dim(84.64, 119.36, 378, 401, "112")
    for z in [723, 984, 1245]:
        y = 435 - z * 0.31
        profile += line(65, y, 139, y, "axis")
    profile += leader(116.9, 48, 165, 27, "Joue de 15")
    profile += leader(102, 57, 165, 83, "Ouverture 82")
    detail = lattice(-17.625, 17.625, *designs["stiff"])
    detail = affine_transform(detail, [1.22, 0, 0, -1.22, -47, 254])
    profile += text(261, 122, "TRONÇON · 35,25°", style="note")
    profile += paint(detail, LIGHT, INK, 1)
    profile += leader(328, 248, 303, 197, "3,2")
    profile += leader(266, 216, 192, 201, "2")
    profile += leader(306, 357, 256, 372, "R10")
    profile += text(259, 397, "Section 96 × 112", style="note")

    # Oblique projection of the through openings and the fork.
    iso = ""
    proj = lambda p: affine_transform(p, [0.263, 0, 0.062, -0.306, 175, 422])
    for core in [ribs1, ribs2]:
        iso += extrude(proj(core), 112, "#fff")
    iso += extrude(translate(proj(fork), 97 * 0.16, -97 * 0.075), 15, "#fff")
    iso += extrude(translate(proj(bridge), 15 * 0.16, -15 * 0.075), 82, "#fff")
    iso += extrude(proj(fork), 15, "#fff")
    iso += leader(156, 44, 205, 27, "Fourche")
    iso += leader(245, 287, 194, 269, "Nervure 2")
    iso += leader(210, 371, 175, 385, "Appui")
    views = [
        panel("Ossature", t, s) for t, s in [("Face", face), ("Profil droit", profile), ("Trois quarts", iso)]
    ]
    return "\n".join(views)


def servo(large, side=False):
    # Local origin on output axis for face views, centre of overall depth for profiles.
    # Trace the envelopes and shaft shoulders from page 6 of each Feetech drawing.
    if side:
        if large:
            body = """<rect x="-22.5" y="-15" width="48" height="30" rx=".7"/>
<path d="M-20.5 -15V15M-18 -15V15M-2.5 -15V15M17 -15V15M25.5 -4H26.9V4H25.5M26.9 -3H29.9V3H26.9M-22.5 -8H-23.4V8H-22.5"/>
<path d="M-23.4 -3.8H-29.9V3.8H-23.4M-29.9 -2.6H-23.4M-29.9 -1.3H-23.4M-29.9 0H-23.4M-29.9 1.3H-23.4M-29.9 2.6H-23.4"/>"""
        else:
            body = """<rect x="-14.85" y="-12.365" width="29" height="24.73" rx="1"/>
<path d="M-14.85 -12H-16.5V12H-14.85M-14.85 -6.5H-17.5V6.5H-14.85M-9 -12V12M4 -12V12M14.15 -12H15.9V12H14.15M15.9 -9H17.5V9H15.9M14.15 -3H18.25V3H14.15M-14.85 -2.95H-18.25V2.95H-14.85M-18.25 -2H-14.85M-18.25 -1H-14.85M-18.25 0H-14.85M-18.25 1H-14.85M-18.25 2H-14.85"/>"""
    else:
        if large:
            body = """<rect x="-49.1" y="-15" width="65" height="30" rx="2.8"/>
<path d="M-49.1 -9H-45Q-43 -9 -43 -11V-15M-49.1 9H-45Q-43 9 -43 11V15M15.9 -9H11Q9 -9 9 -11V-15M15.9 9H11Q9 9 9 11V15" fill="none"/>"""
            for x, y in [(-34.1, -12), (-34.1, 12), (-46.1, 0)]:
                body += f'<circle cx="{x}" cy="{y}" r="1.25"/>'
        else:
            body = """<path d="M-35.115 -12.365H6Q10.115 -12.365 10.115 -8V8Q10.115 12.365 6 12.365H-35.115Z"/>
<rect x="-30" y="-5.5" width="16" height="11" rx=".6"/>
<path d="M-35 -7H-9L-6 -10V-12.365M-35 7H-9L-6 10V12.365M-9 -7Q-15 0 -9 7" fill="none"/>"""
            for x in (-29, -8.2):
                for y in (-10.2, 10.2):
                    body += f'<circle cx="{x}" cy="{y}" r=".85"/>'
        for x in (-46.1, 12.9) if large else (-32.8, 7.3):
            for y in (-12, 12) if large else (-9.8, 9.8):
                body += f'<circle cx="{x}" cy="{y}" r="1.7"/><path d="M{x - 1} {y}h2M{x} {y - 1}v2"/>'
        teeth, r = (15, 3.8) if large else (25, 2.95)
        body += f'<circle r="{8 if large else 5.3}" fill="white"/><circle r="{r}" fill="{LIGHT}"/><circle r="1.5" fill="white"/>'
        for i in range(teeth):
            body += f'<path transform="rotate({360 * i / teeth:.2f})" d="M0 -{r}v.45"/>'
    return f'<g stroke="{INK}" fill="{LIGHT}" stroke-width=".32">{body}</g>'


def place(content, x, y, k=1, angle=0):
    return f'<g transform="translate({x:g} {y:g}) rotate({angle}) scale({k:g})">{content}</g>'


def motor_sheet(large):
    k, w, h, d, x = (4, 65, 30, 59.8, 16.6) if large else (5.15, 45.23, 24.73, 36.5, 12.5)
    y = 129
    axis = 190 + x * k
    s = place(servo(large), axis, y, k) + place(servo(large, True), 190, 305, k)
    s += line(32, y, 350, y, "axis") + line(axis, 54, axis, 208, "axis") + line(45, 305, 335, 305, "axis")
    s += dim(190 - w * k / 2, 190 + w * k / 2, y - h * k / 2 - 3, 37, "65" if large else "45,23")
    s += dim(y - h * k / 2, y + h * k / 2, 190 - w * k / 2 - 3, 34, "30" if large else "24,73", True)
    s += dim(190, axis, y + 3, 218, "16,6" if large else "12,5")
    s += line(190, 55, 190, 195, "axis")
    s += dim(190 - d * k / 2, 190 + d * k / 2, 310, 399, "59,8" if large else "36,5")
    return panel("Feetech", "ST-3200-C001" if large else "ST-3215-C018", s)


def traction():
    # 3 px/mm, with the Nano 38 mm reservation centred over the STEP wheel.
    s = '<use href="#mecanum-1" transform="translate(119 211) scale(3)"/>'
    s += place(servo(False, True), 253.25, 211, 3)
    s += '<path d="M176 202H198.5V220H176Z" fill="#fff" stroke="#111" stroke-dasharray="3 3"/>'
    s += line(34, 211, 343, 211, "axis")
    s += leader(187, 203, 220, 128, "7,5") + dim(198.5, 308, 170, 75, "36,5")
    s += dim(67, 355, 58, 33, "Ø 96", True)
    s += leader(190, 219, 218, 285, "Moyeu")
    s += text(190, 395, "Adaptateur à définir", style="note")
    return panel("Traction", "Roue et moteur", s)


def shoulder_drive():
    # J3 offset and belt routing are illustrative. Draw pitch circles at a 3 mm pitch.
    s = place(servo(True), 69, 152, 1, 90)
    for x, n in [(69, 24), (125, 48)]:
        r = n * 3 / (2 * math.pi)
        s += f'<circle cx="{x}" cy="152" r="{r}" fill="white" stroke="{INK}" stroke-width="1.3"/><circle cx="{x}" cy="152" r="{r - 2}" stroke="{BLUE}" stroke-width="3" stroke-dasharray="1.4 1.6"/><circle cx="{x}" cy="152" r="5" stroke="{INK}"/>'
    s += '<path d="M66.65 140.78L120.31 129.56M66.65 163.22L120.31 174.44" stroke="#111" stroke-width="2"/>'
    return s


def arm():
    from shapely.affinity import rotate

    # Return the front-view shells to the straight reference configuration.
    s = ""
    for code, x, z, a, along in [("A01", 0, 1245, 20, 0), ("A02", 357.1, 1115, 26, 380)]:
        shape = rotate(translate(outline(code), -x, -z), a, origin=(0, 0))
        s += paint(affine_transform(shape, [1, 0, 0, -1, 125 + along, 152]), "#fff")
    s += """<g stroke="#111" stroke-width="1.4" fill="#fff">
<path d="M845 133H895L905 136V130Q906 122 913 122H945Q953 122 953 130V149L939 150L936 170L922 176L908 175L905 169H895L889 167H845Z"/>
<path d="M920 158L942 159L955 156L978 155.4L980 156.2V163.2L978 163.4H958L945 171L920 175Z"/>
<path d="M980 156.2L984 155.7H987.5Q988 155.7 988 156.2V164.2Q988 164.7 987.5 164.7H984L980 163.2Z" fill="#303030" stroke-width=".5"/>
<path d="M938.5 127Q944 127 948 131H960L978 141Q984 142 984 146Q984 150 978 149.4L958 147.8L957 142H946Q939 151 931 143Q924 131 938.5 127Z"/>
<circle cx="125" cy="152" r="31"/><circle cx="505" cy="152" r="27"/><circle cx="845" cy="152" r="21"/>
</g>"""
    s += place(servo(True), 505, 152) + place(servo(False), 845, 152)
    s += place(servo(False, True), 881, 152, 1, 180) + place(servo(False), 938.5, 136.5)
    s += shoulder_drive()
    s += line(24, 152, 1050, 152, "axis")
    for x in [125, 505, 845, 968]:
        s += line(x, 86, x, 201, "axis")
    for x, u, label in [(125, 505, "380"), (505, 845, "340"), (845, 968, "123")]:
        s += dim(x, u, 107, 70, label)
    s += dim(125, 968, 56, 30, "843")
    s += leader(125, 152, 85, 223, "J3") + leader(505, 152, 478, 222, "J4") + leader(845, 152, 815, 228, "J5")
    s += leader(880, 159, 862, 254, "J6") + leader(938.5, 136.5, 968, 219, "J7")
    s += text(288, 226, "Épaule · 24 / 48 dents", style="note") + text(648, 226, "Coude · direct", style="note")
    s += text(1001, 98, "Prise", style="note")
    return f"""<figure class="figure blueprint chain">
<svg role="img" aria-label="Bras déployé, axes J3 à J7 et position des moteurs" viewBox="0 0 1080 278" fill="none" stroke-linejoin="round" stroke-linecap="round">{s}</svg>
<figcaption class="cap"><span>Bras à plat · implantation proposée</span><button data-zoom>Agrandir</button></figcaption>
</figure>"""


def motors():
    return (
        arm()
        + '<div class="plates">'
        + motor_sheet(True)
        + motor_sheet(False)
        + traction()
        + "</div>"
    )


if __name__ == "__main__":
    page = HERE / "nano-bom.html"
    html = page.read_text()
    paths = (
        list(wheel_projections(sys.argv[1]))
        if len(sys.argv) > 1
        else re.findall(r'<path class="step" [^>]*d="([^"]+)"', html.split("<!-- wheel:start -->")[1])
    )
    assert len(paths) == 3
    frame_svg = frame()
    drawings = {"frame": frame_svg, "motors": motors(), "wheel": wheel(paths)}
    for key, value in drawings.items():
        html, n = re.subn(
            f"<!-- {key}:start -->.*?<!-- {key}:end -->",
            f"<!-- {key}:start -->{value}<!-- {key}:end -->",
            html,
            flags=re.DOTALL,
        )
        assert n == 1
    page.write_text(html)
