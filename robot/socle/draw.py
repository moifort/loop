"""Generate the four technical plates from the B01 model, using frame.py's environment."""

from math import cos, radians, sin

import cadquery as cq
import numpy as np
from frame import ROOT, axes, parts
from OCP.BRepLib import BRepLib
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from shapely import MultiLineString, line_merge, polygons, union_all

INK = "#233343"
COPPER = "#9a571d"
BLUE = "#21618c"
OUT = ROOT.parent / "nano-bom.html"


def points(path):
    return " ".join(f"{a:.2f},{b:.2f}" for a, b in path)


def group(keys, yaw=27, pitch=30, scale=1, shift=(0, 0), moves=None, tint="#e4edf3"):
    """Orthographic outlines and hidden-line removal from the same solids as the STEP."""
    y, p = radians(yaw), radians(pitch)
    right = np.array([cos(y), sin(y), 0.0])
    view = np.array([sin(y) * cos(p), -cos(y) * cos(p), sin(p)])
    matrix = np.vstack([right, np.cross(right, view)]).T
    items = [parts[k].val().translate((moves or {}).get(k, (0, 0, 0))) for k in keys]
    solid = cq.Compound.makeCompound(items)
    h = HLRBRep_Algo()
    h.Add(solid.wrapped)
    h.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(), gp_Dir(*view), gp_Dir(*right))))
    h.Update()
    h.Hide()
    result = HLRBRep_HLRToShape(h)
    edges = []
    for part in (result.VCompound(), result.OutLineVCompound(), result.Rg1LineVCompound()):
        if part.IsNull():
            continue
        BRepLib.BuildCurves3d_s(part, 1.0e-6)
        for e in cq.Shape.cast(part).Edges():
            edges.append([(round(v.x, 3), -round(v.y, 3)) for v in e.sample(0.06)[0]])
    lines = line_merge(MultiLineString([e for e in edges if len(e) >= 2]))
    art = "".join(
        "M" + points(l.simplify(0.055).coords) for l in getattr(lines, "geoms", [lines]) if l.length > 0.12
    )
    verts, tris = solid.tessellate(0.1, 0.14)
    tri = (np.array([v.toTuple() for v in verts]) @ matrix)[np.asarray(tris)]
    a, b, c = tri.transpose(1, 0, 2)
    tri = tri[(b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) < (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) - 1e-7]
    surf = union_all(polygons(tri), grid_size=0.005).simplify(0.08)
    mask = "".join(
        "M" + points(r.coords) + "Z"
        for g in getattr(surf, "geoms", [surf])
        if g.geom_type == "Polygon"
        for r in [g.exterior, *g.interiors]
        if r.length > 2
    )
    return (
        f'<g transform="translate({shift[0]} {shift[1]}) scale({scale})">'
        f'<path fill="{tint}" fill-rule="evenodd" stroke-width="{1 / scale:.3f}" d="{mask}"/>'
        f'<path stroke-width="{0.81 / scale:.3f}" d="{art}"/></g>'
    )


def label(x, y, t, align="start", color=INK, size=14):
    return f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" stroke="none" font-size="{size}">{t}</text>'


def lead(a, b, x, name, note="", color=INK):
    side = "start" if x > b[0] else "end"
    dx = 5 if side == "start" else -5
    return (
        f'<path d="M{points([a, b])}H{x}" stroke="{color}" stroke-width=".95"/>'
        f'<circle cx="{a[0]}" cy="{a[1]}" r="2.6" fill="{color}" stroke="white" stroke-width=".8"/>'
        + label(x + dx, b[1] + 4, name, side, color)
        + label(x + dx, b[1] + 21, note, side, "#576472", 12)
    )


def dimension(x1, x2, y, text):
    return f'<path d="M{x1} {y - 5}v10m0 -5H{x2}m0 -5v10" stroke="#71808b"/>' + label(
        (x1 + x2) / 2, y - 6, text, "middle", "#485862", 12
    )


def project(x, y, z, offset=(435, 318), factor=1.04):
    a, b = radians(27), radians(30)
    return (
        round(offset[0] + factor * (x * cos(a) + y * sin(a)), 1),
        round(offset[1] + factor * (sin(b) * (x * sin(a) - y * cos(a)) - cos(b) * z), 1),
    )


def frame():
    def layer(keys, fill):
        return group(keys, shift=(435, 318), scale=1.04, tint=fill)

    art = layer([k for k in parts if k.startswith("wheel") and k.endswith("_1")], "#f6f7f8")
    art += layer(
        ["deck", "rail1", "rail-1"] + [k for k in parts if k.startswith(("spacer", "drive"))], "#dce9f2"
    )
    art += layer(["ballast"], "#b9c9d5")
    art += layer(["pack", "pi", "pad", "bus1", "bus-1"], "#edf4ef")
    art += layer([k for k in parts if k.startswith(("post", "bridge", "cheek", "bush", "saddle"))], "#dce9f2")
    art += layer([k for k in parts if k.startswith("wheel") and k.endswith("_-1")], "#f6f7f8")
    return (
        art
        + lead(project(160, -58, 211), (685, 65), 710, "Ancrage S1", "2 joues · ép. 5", BLUE)
        + lead(project(150, -100, 116), (729, 178), 750, "Pont", "ép. 6", BLUE)
        + lead(project(-157, 0, 92), (242, 87), 207, "Calculateur", "76 × 94")
        + lead(project(-23, 0, 126), (380, 102), 401, "Batterie", "220 × 140 × 75")
        + lead(project(-250, -121, 48), (114, 373), 91, "Roue", "Ø 96")
        + lead(project(-26, -106, 45), (299, 417), 264, "Longeron", "30 × 20 × 2", BLUE)
        + lead(project(96, -111, 32), (437, 469), 403, "Plancher", "ép. 4", BLUE)
        + lead(project(250, -121, 55), (705, 454), 735, "Axe de roue", "Z 48")
    )


def section_path(x_axis):
    import trimesh
    from shapely import Polygon, box

    mesh = trimesh.load(ROOT.parent / "s1/s1-petg.stl")
    if x_axis:
        section = mesh.section([1, 0, 0], [124, 0, 0])
        bounds = box(-60, 100, 60, 238)
    else:
        section = mesh.section([0, 1, 0], [0, 0, 0])
        bounds = box(0, 100, 213, 284)
    path = ""
    for loop in section.discrete:
        patch = Polygon(loop[:, [int(x_axis), 2]] + [0, 462]).buffer(0).intersection(bounds).simplify(0.25)
        for geom in getattr(patch, "geoms", [patch]):
            if not geom.is_empty and geom.geom_type == "Polygon":
                path += "M" + points(geom.exterior.coords) + "Z"
    return path


def through():
    # Transverse section at the first tie; fasteners and reinforced lands are proposals.
    art = f'''<g transform="translate(440 526) scale(2 -2)" stroke-width=".58">
<path fill="#f3ede3" fill-rule="evenodd" d="{section_path(True)}"/>
<rect x="-114" y="28" width="228" height="4" fill="#cadfeb"/>
<rect x="-80" y="32" width="160" height="17" fill="#b5c3cc"/>
<rect x="-108" y="112" width="216" height="6" fill="#cadfeb"/>
<rect x="-22" y="118" width="44" height="60.4" fill="#f5d9ad"/>
<path d="M-22 130H22M-22 167H22" stroke-dasharray="3 2"/>
<path d="M-135 24V148Q-135 155 -127 155H-65V152.6H-127Q-132.6 152.6 -132.6 148V24Z" fill="#edc58e"/>
<path d="M135 24V148Q135 155 127 155H65V152.6H127Q132.6 152.6 132.6 148V24Z" fill="#edc58e"/>'''
    for sign in (-1, 1):
        art += f"""<g transform="scale({sign} 1)">
<path d="M56.5 118H82.5V123H61.5V225H56.5Z" fill="#cee3ef"/>
<path d="M33 193H56V215H33Z" fill="#e1a961" fill-opacity=".72" stroke="#99602b" stroke-dasharray="2 1"/>
<rect x="86" y="62" width="20" height="50" fill="#e4edf3"/>
<path d="M86 32H106V62H86Z M88 34H104V60H88Z" fill="#b1cddd" fill-rule="evenodd"/>
<rect x="91" y="32" width="10" height="30" fill="#cedce7"/>
<path d="M93 28H99V126H93Z M90 28V24H102V28Z M90 118V123H102V118Z" fill="#7e98aa"/>
<path d="M69 106H75V127H69Z M66 107H78V112H66Z M66 123H78V128H66Z" fill="#7e98aa"/>
<path d="M96 21V132M72 102V132" stroke-width=".35" stroke-dasharray="5 2"/>
</g>"""
    art += """<rect x="-56.5" y="198.28" width="113" height="12" fill="#99c3dc"/>
<path d="M-65 201.28H69V207.28H-65Z M-67 198H-61V210H-67Z M61 198H66V210H61Z" fill="#e8eef2"/>
<path d="M-79 204.28H79" stroke-width=".4" stroke-dasharray="7 2 1 2"/>
<path d="M-144 0H144" stroke="#9eaab2"/></g>"""
    art += lead((309, 117), (223, 62), 150, "Vis M6", "traversante", BLUE)
    art += lead((364, 131), (237, 154), 150, "Renfort S1", "à ajouter", COPPER)
    art += lead((310, 218), (242, 192), 150, "Coque", "hors charge", COPPER)
    art += lead((248, 343), (199, 306), 150, "Entretoise", "20 × 20 × 50", BLUE)
    art += lead((238, 422), (184, 404), 150, "Longeron", "douille interne", BLUE)
    art += lead((488, 106), (594, 60), 726, "Douille", "L 113 · Ø 12")
    art += lead((557, 170), (622, 148), 726, "Joue", "ép. 5", BLUE)
    art += lead((479, 247), (591, 193), 726, "Selle", "jeu à caler", COPPER)
    art += lead((540, 296), (681, 310), 726, "Pont", "ép. 6", BLUE)
    art += lead((631, 362), (684, 382), 726, "Tirant", "M6 proposé", BLUE)
    art += lead((586, 444), (673, 463), 726, "Lest", "ép. 17")
    art += dimension(327, 553, 32, "113 entre joues")
    art += dimension(248, 632, 510, "192 entre axes")
    return art


def foot():
    keys = ["bridge", "saddle", "cheek-1", "cheek1", "bush124", "bush168"]
    moves = {"cheek-1": (0, -42, 0), "cheek1": (0, 42, 0), "bridge": (0, 0, -28)}
    art = group(keys, yaw=40, pitch=22, scale=1.36, shift=(65, 392), moves=moves, tint="#e1ecf3")
    art += lead((134, 191), (109, 59), 95, "Joue", "ép. 5", BLUE)
    art += lead((194, 174), (266, 62), 278, "Douille", "Ø 12 / 6,6", BLUE)
    art += lead((248, 277), (363, 337), 373, "Selle", "PETG HF", COPPER)
    art += lead((174, 350), (99, 386), 76, "Pont", "ép. 6", BLUE)
    # Centre section at Y=0, using the actual lattice rather than a full ring.
    path = section_path(False)
    art += '<g transform="translate(357 561) scale(1.79 -1.79)" stroke-width=".66">'
    art += f'<path fill="#e1e9ee" fill-rule="evenodd" d="{path}"/>'
    art += '<path d="M112 112H188V118H112Z" fill="#b3cee2"/>'
    art += '<path d="M114 118H178V208.81A309.5 309.5 0 0 0 114 174.27Z" fill="#f3d9b2"/>'
    art += '<rect x="126" y="130" width="40" height="37" rx="8" fill="white"/>'
    art += '<path d="M112 118H188V245L170 251L112 219Z" stroke="#21618c" fill="#bed6eb" fill-opacity=".29" stroke-dasharray="3 2"/></g>'
    for x, z in axes:
        a, b = 357 + 1.79 * x, 561 - 1.79 * z
        art += f'<circle cx="{a}" cy="{b}" r="11" fill="white"/><circle cx="{a}" cy="{b}" r="5.6" fill="#c6d6e0"/>'
        art += f'<path d="M{a - 17} {b}h34M{a} {b - 17}v34" stroke-width=".7"/>'
    art += dimension(579, 658, 42, "44 sur X")
    art += lead((676, 185), (750, 80), 759, "S1", "Coupe Y = 0")
    art += lead((580, 195), (538, 49), 509, "M6", "2 axes")
    art += lead((666, 283), (746, 251), 762, "Selle", "R 309,5", COPPER)
    art += lead((664, 356), (717, 379), 736, "Pont", "76 × 216")
    return art


def skin():
    keys = [k for k in parts if k.startswith("cover")]
    shifts = {k: ((int(k[5]) - 1) * 44, 47 if k.endswith("_1") else -47, 0) for k in keys}
    art = group(keys, yaw=21, pitch=33, scale=0.89, shift=(440, 320), moves=shifts, tint="#f7eddd")
    art += lead((526, 169), (456, 46), 436, "Panneaux centraux", "2 × 189,5 mm")
    art += lead((657, 186), (698, 94), 712, "Passage S1", "82 × 130")
    art += lead((145, 276), (165, 398), 180, "Coque PETG HF", "Paroi 2,4 mm", COPPER)
    art += lead((509, 266), (472, 450), 457, "Joint transversal", "Jeu cible 0,5 mm")
    return art


def figure(title, h, svg):
    return f'''<figure class="figure inline-zoom base-study">
<div class="viewport"><svg viewBox="0 0 880 {h}" role="img" aria-label="{title}" fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round" font-family="ui-monospace,monospace">
{svg}
</svg></div></figure>'''


if __name__ == "__main__":
    page = OUT.read_text()
    for key, title, height, draw in [
        ("frame", "Implantation du socle ouvert", 510, frame),
        ("foot", "Pied de S1 · éclaté et coupe médiane", 420, foot),
        ("through", "Coupe transversale au premier axe M6", 540, through),
        ("skin", "Coque démontable en six panneaux", 500, skin),
    ]:
        print(title)
        start, end = f"<!-- b01:{key} -->", f"<!-- /b01:{key} -->"
        assert page.count(start) == page.count(end) == 1
        before, rest = page.split(start)
        _, after = rest.split(end)
        page = before + start + "\n" + figure(title, height, draw()) + "\n" + end + after
    OUT.write_text(page)
