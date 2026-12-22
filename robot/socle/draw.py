"""Generate the black and white B01 plates. See README for the wheel input."""

import sys
from math import cos, radians, sin, tan

import cadquery as cq
import numpy as np
from frame import ROOT, axes, parts
from OCP.BRepLib import BRepLib
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from running_gear import paths
from running_gear import project as trace
from shapely import MultiLineString, line_merge, polygons, union_all

from gen_blueprints import servo

INK = "#111"
OUT = ROOT.parent / "nano-bom.html"


def points(path):
    return " ".join(f"{a:.2f},{b:.2f}" for a, b in path)


def group(keys, yaw=27, pitch=30, scale=1, shift=(0, 0), moves=None, tint="#fff"):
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
        + label(x + dx, b[1] + 21, note, side, "#444", 12.5)
    )


def dimension(x1, x2, y, text):
    return f'<path d="M{x1} {y - 5}v10m0 -5H{x2}m0 -5v10" stroke="#111"/>' + label(
        (x1 + x2) / 2, y - 6, text, "middle", "#111", 12
    )


def project(x, y, z, offset=(435, 318), factor=1.04):
    a, b = radians(27), radians(30)
    return (
        round(offset[0] + factor * (x * cos(a) + y * sin(a)), 1),
        round(offset[1] + factor * (sin(b) * (x * sin(a) - y * cos(a)) - cos(b) * z), 1),
    )


def section_path(x_axis):
    import trimesh
    from shapely import Polygon, box

    mesh = trimesh.load(ROOT.parent / "s1/s1-petg.stl")
    if x_axis:
        section = mesh.section([1, 0, 0], [124, 0, 0])
        bounds = box(-60, 100, 60, 220)
    else:
        section = mesh.section([0, 1, 0], [0, 0, 0])
        bounds = box(0, 100, 213, 280)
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
<path fill="#eee" fill-rule="evenodd" d="{section_path(True)}"/>
<rect x="-114" y="28" width="228" height="4" fill="#fff"/>
<rect x="-80" y="32" width="160" height="17" fill="#ddd"/>
<rect x="-108" y="112" width="216" height="6" fill="#fff"/>
<rect x="-22" y="118" width="44" height="60.4" fill="#fff"/>
<path d="M-22 130H22M-22 167H22" stroke-dasharray="3 2"/>'''
    for sign in (-1, 1):
        art += f"""<g transform="scale({sign} 1)">
<path d="M56.5 118H82.5V123H61.5V225H56.5Z" fill="#fff"/>
<path d="M33 193H56V215H33Z" fill="#ddd" fill-opacity=".85" stroke="#111" stroke-dasharray="2 1"/>
<rect x="86" y="62" width="20" height="50" fill="#fff"/>
<rect x="107" y="33" width="20" height="30" fill="#ddd"/>
<path d="M86 32H106V62H86Z M88 34H104V60H88Z" fill="#fff" fill-rule="evenodd"/>
<rect x="91" y="32" width="10" height="30" fill="#ccc"/>
<path d="M93 28H99V126H93Z M90 28V24H102V28Z M90 118V123H102V118Z" fill="#111"/>
<path d="M69 106H75V127H69Z M66 107H78V112H66Z M66 123H78V128H66Z" fill="#111"/>
<path d="M96 21V132M72 102V132" stroke-width=".35" stroke-dasharray="5 2"/>
</g>"""
    art += """<rect x="-56.5" y="198.28" width="113" height="12" fill="#111"/>
<path d="M-65 201.28H69V207.28H-65Z M-67 198H-61V210H-67Z M61 198H66V210H61Z" fill="#fff"/>
<path d="M-79 204.28H79" stroke-width=".4" stroke-dasharray="7 2 1 2"/>
<path d="M-144 0H144" stroke="#777"/></g>"""
    art += lead((309, 117), (223, 62), 150, "Vis M6", "traversante")
    art += lead((364, 131), (237, 154), 150, "Renfort S1", "à ajouter")
    art += lead((295, 277), (218, 231), 150, "Retour de joue", "vis sur pont")
    art += lead((248, 343), (199, 306), 150, "Entretoise", "20 × 20 × 50")
    art += lead((238, 422), (184, 404), 150, "Longeron", "douille interne")
    art += lead((488, 106), (594, 60), 726, "Douille", "L 113 · Ø 12")
    art += lead((557, 170), (622, 148), 726, "Joue", "ép. 5")
    art += lead((479, 247), (591, 193), 726, "Selle", "jeu à caler")
    art += lead((540, 296), (681, 310), 726, "Pont", "ép. 6")
    art += lead((631, 362), (684, 382), 726, "Tirant", "M6 proposé")
    art += lead((586, 444), (673, 490), 726, "Plaque de lest", "ép. 17")
    art += lead((680, 420), (706, 436), 726, "Barre de lest", "20 × 30")
    art += dimension(327, 553, 32, "113 entre joues")
    art += dimension(248, 632, 510, "192 entre axes")
    return art


def foot():
    keys = ["bridge", "saddle", "cheek-1", "cheek1", "bush124", "bush168"]
    moves = {"cheek-1": (0, -42, 0), "cheek1": (0, 42, 0), "bridge": (0, 0, -28)}
    art = group(keys, yaw=40, pitch=22, scale=1.36, shift=(65, 392), moves=moves, tint="#fff")
    art += lead((134, 191), (109, 59), 95, "Joue", "ép. 5")
    art += lead((194, 174), (266, 62), 278, "Douille", "Ø 12 / 6,6")
    art += lead((248, 277), (363, 337), 373, "Selle", "R 309,5")
    art += lead((175, 372), (99, 386), 76, "Pont", "ép. 6")
    # Centre section at Y=0, using the actual lattice rather than a full ring.
    path = section_path(False)
    art += '<g transform="translate(357 561) scale(1.79 -1.79)" stroke-width=".66">'
    art += f'<path fill="#eee" fill-rule="evenodd" d="{path}"/>'
    art += '<path d="M112 112H188V118H112Z" fill="#fff"/>'
    art += '<path d="M114 118H178V208.81A309.5 309.5 0 0 0 114 174.27Z" fill="#fff"/>'
    art += '<rect x="126" y="130" width="40" height="37" rx="8" fill="white"/>'
    art += '<path d="M112 118H188V245L170 251L112 219Z" stroke="#111" fill="#fff" fill-opacity=".29" stroke-dasharray="3 2"/></g>'
    for x, z in axes:
        a, b = 357 + 1.79 * x, 561 - 1.79 * z
        art += (
            f'<circle cx="{a}" cy="{b}" r="11" fill="white"/><circle cx="{a}" cy="{b}" r="5.6" fill="#fff"/>'
        )
        art += f'<path d="M{a - 17} {b}h34M{a} {b - 17}v34" stroke-width=".7"/>'
    art += dimension(579, 658, 42, "44 sur X")
    art += lead((676, 185), (750, 80), 759, "S1", "Coupe Y = 0")
    art += lead((580, 195), (538, 49), 509, "M6", "2 axes")
    art += lead((666, 283), (746, 251), 762, "Selle", "R 309,5")
    art += lead((664, 356), (717, 379), 736, "Pont", "76 × 216")
    return art


def figure(title, h, svg):
    return f'''<figure class="figure inline-zoom base-study">
<div class="viewport"><svg viewBox="0 0 880 {h}" role="img" aria-label="{title}" fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round" font-family="ui-monospace,monospace">
{svg}
</svg></div></figure>'''


VIEWS = {}


def view(name, x, y, k, weight=0.66):
    art = "".join(
        f'<path stroke-width="{(weight + i * 0.32) / k:.3f}" d="{d}"/>' for i, d in enumerate(VIEWS[name])
    )
    return f'<g transform="translate({x} {y}) scale({k})">{art}</g>'


def line(d, axis=False):
    style = ' stroke-dasharray="9 3 2 3"' if axis else ""
    return f'<path d="{d}" stroke="#555" stroke-width=".75"{style}/>'


def vertical(x, a, b, t):
    return f'<g transform="translate({x} {b}) rotate(-90)">{dimension(0, b - a, 0, t)}</g>'


def main():
    s = view("main", 440, 320, 1.14)

    def p(x, y, z):
        return project(x, y, z, (440, 320), 1.14)

    return (
        s
        + lead(p(-250, 102, 93), (155, 55), 135, "R01", "Ø 96")
        + lead(p(-260, -38, 64), (136, 125), 108, "R02", "ST-3215")
        + lead(p(5, 69, 49), (388, 63), 355, "B07 · Lest", "plaque")
        + lead(p(168, 0, 230.54), (696, 40), 717, "Pied S1", "2 vis M6")
        + lead(p(171, -94, 119), (714, 106), 739, "Pont", "4 tirants")
        + lead(p(-235, -120, 48), (179, 397), 151, "Galet", "axe à 45°")
        + lead(p(-110, -96, 62), (292, 446), 265, "Longeron", "30 × 20 × 2")
        + lead(p(20, -127, 48), (449, 473), 420, "B07 · Barre", "2 × 1,4 kg")
        + lead((725, 366), (762, 420), 781, "Plancher", "ép. 4")
        + lead(p(250, 71, 61), (758, 143), 777, "R04", "palier")
    )


def ortho():
    s = view("top", 440, 192, 1.15) + dimension(152.5, 727.5, 26, "500 · entraxe longitudinal")
    s += line("M152.5 31V353M727.5 31V353M75 74.7H834M75 309.3H834M440 43V348M75 192H811", True)
    s += vertical(833, 74.7, 309.3, "204") + vertical(59, 61, 323, "228") + line("M55 61H206M55 323H206")
    s += (
        dimension(212.3, 667.7, 358, "396")
        + dimension(92.7, 212.3, 358, "104")
        + dimension(667.7, 787.3, 358, "104")
    )
    s += line("M92.7 285V363M212.3 325V363M667.7 325V363M787.3 285V363")
    s += label(440, 161, "B07", "middle") + label(440, 226, "+X vers S1 →", "middle")
    s += view("side", 292, 608, 0.79) + view("end", 716, 608, 0.79)
    s += line("M38 608H546M613 608H819M716 393V614M40 570H540M614 570H821", True)
    s += vertical(36, 532, 608, "Ø 96") + vertical(849, 409.7, 608, "251")
    s += dimension(94.5, 489.5, 637, "500") + dimension(635.4, 796.6, 637, "204")
    s += label(52, 407, "Profil longitudinal") + label(587, 407, "Bout · côté S1")
    return s


def stack():
    s = view("stack", 437, 392, 1.00, 0.78)
    s += lead((549, 111), (454, 44), 408, "Joues", "2 × 5")
    s += lead((595, 77), (675, 53), 701, "Douilles", "Ø 12 / 6,6")
    s += lead((580, 218), (729, 178), 750, "Pont", "76 × 216")
    s += lead((569, 351), (725, 266), 751, "Piliers", "4 × 50")
    s += lead((320, 190), (174, 79), 134, "Lest B07", "acier")
    s += lead((307, 313), (158, 269), 120, "Tube", "Y positif")
    s += lead((356, 403), (215, 398), 129, "Tube", "Y négatif")
    s += lead((311, 439), (236, 502), 150, "Barre B07", "2 × 1,4 kg")
    s += lead((540, 480), (545, 546), 575, "Tôle découpée", "604 × 228 × 4")
    for x in (124, 176):
        for y in (-96, 96):
            a = 437 + x * cos(radians(22)) + y * sin(radians(22))
            b = 392 + (x * sin(radians(22)) - y * cos(radians(22))) * sin(radians(23))
            s += line(f"M{a} {b - 183}v250", True)
    return s


def underside():
    s = view("bottom", 440, 232, 1.12, 0.86)
    for x in (-174, -60, 54, 124, 176):
        a = 440 + x * 1.12
        s += line(f"M{a} 60V356", True)
    for y in (124.48, 339.52):
        s += line(f"M202 {y}H692", True)
    for a, b in [(-174, -60), (-60, 54), (54, 124), (124, 176)]:
        s += dimension(440 + a * 1.12, 440 + b * 1.12, 59, str(b - a))
    s += dimension(101.76, 778.24, 402, "604") + line("M101.76 324V406M778.24 324V406")
    s += vertical(62, 145, 319, "156") + line("M61 145H99M61 319H99")
    s += vertical(823, 124.48, 339.52, "192") + line("M697 124.48H823M697 339.52H823")
    s += lead((253, 160), (278, 213), 291, "4 × Ø 6,6", "lest · 334 × 128")
    s += lead((579, 124), (565, 174), 553, "10 × Ø 6,6", "longerons")
    for i in (-1, 1):
        for j in (-1, 1):
            x = 440 + i * 280
            y = 232 + j * 76.16
            # Proposed bracket and two servo clamps on each extension.
            for dx, dy in ((-19, 68), (19, 68), (-37.415, 36), (17.185, 36)):
                u, v = x + i * dx * 1.12, 232 + j * dy * 1.12
                s += f'<circle cx="{u}" cy="{v}" r="5" stroke-dasharray="2 2"/>' + line(
                    f"M{u - 8} {v}h16m-8 -8v16"
                )
            s += line(f"M{x} {y}v{-j * 53}", True)
    s += lead((699, 308), (640, 266), 562, "2 ancrages", "palier R04")
    s += lead((141, 272), (231, 296), 259, "2 brides", "servo R02")
    s += label(440, 452, "Pointillés · fixations proposées sur les quatre extensions", "middle", size=13)
    return s


def transmission():
    s = view("train", 44, 430, 2.67, 0.76)
    s += line("M32 311L837 171", True)
    return (
        s
        + lead((108, 283), (92, 175), 69, "R02", "25T")
        + lead((232, 273), (252, 137), 229, "Manchon", "25T / Ø 8")
        + lead((386, 249), (365, 91), 339, "Roulements", "2 par palier")
        + lead((470, 249), (461, 116), 491, "R04", "support")
        + lead((682, 112), (758, 32), 776, "R01", "10 galets")
        + lead((124, 399), (152, 459), 187, "Cale", "ép. 3,635")
        + lead((327, 260), (344, 402), 367, "Arbre", "Ø 8")
        + lead((572, 225), (577, 416), 598, "Bride", "4 fixations")
        + lead((809, 191), (795, 358), 783, "Vis de roue", "carré 16")
    )


def mount():
    s = view("mount", 300, 229, 3.2, 0.82)
    s += lead((98, 212), (53, 123), 70, "Bride", "Ø 30")
    s += lead((165, 165), (192, 48), 166, "Palier", "sur semelle")
    s += lead((331, 118), (335, 24), 368, "Brides servo", "2 points")
    s += lead((267, 276), (308, 326), 340, "Plancher", "ép. 4")
    s += f'<g transform="translate(735 177) scale(6.6)">{servo(False)}</g>'
    s += line("M477 177H823M735 62V285M503 88V44M802 88V44M652.7 93V75", True)
    s += (
        dimension(503, 802, 47, "45,23") + dimension(652.7, 735, 83, "12,5") + vertical(836, 95, 259, "24,73")
    )
    s += lead((742, 189), (727, 322), 705, "Sortie 25T", "taraudage M3")
    s += label(440, 396, "Face arrière · deux prises de bus", "middle")
    s += '<g transform="translate(403 465)"><rect x="-45" y="-38" width="90" height="76" rx="4"/><path d="M-45 0H45"/>'
    for y in (-19, 19):
        s += f'<rect x="-39" y="{y - 14}" width="78" height="28"/><path d="M-11 {y - 14}v4h22v-4"/>'
        for x in (-24, 0, 24):
            s += f'<rect x="{x - 2}" y="{y - 2}" width="4" height="4" fill="#111"/>'
    s += "</g>"
    s += lead((379, 446), (292, 446), 269, "Bus TTL", "signal · alimentation · masse")
    s += lead((427, 484), (512, 484), 537, "Deuxième prise", "vers le servo suivant")
    return s


def cut():
    # Axial section, horizontal coordinate |Y|, vertical Z. Local origin at the wheel axis.
    s = '<g transform="translate(-65 283) scale(7 -7)" stroke-width=".16">'

    def rect(x, z, w, h, fill="white"):
        return f'<rect x="{x}" y="{z}" width="{w}" height="{h}" fill="{fill}"/>'

    s += rect(14, -20, 64, 4, "#eee") + rect(18.25, -16, 38, 3.635)
    s += rect(23.1, -12.365, 29, 24.73) + rect(19, -3, 4.1, 6) + rect(52.1, -2.95, 3.4, 5.9)
    s += '<path d="M33.25 -12.365V12.365M46.25 -12.365V12.365M49.5 -1.5H55.5V1.5H49.5" />'
    s += rect(60, -4, 31, 8, "#eee") + rect(59, -16, 19, 4) + rect(91, -15, 4.986, 30)
    for sign in (-1, 1):
        s += f'<g transform="scale(1 {sign})">'
        s += '<path d="M52.6 2.95H60V4H66V7H52.6Z" fill="#ddd"/>'
        s += rect(68, 8, 14, 5 if sign == 1 else 4, "#eee")
        s += rect(82, 4, 9, 1) + rect(74, 4, 2, 1)
        for y in (69, 76):
            s += rect(y, 4, 5, 1.15) + rect(y, 6.9, 5, 1.1)
            s += f'<circle cx="{y + 2.5}" cy="6.025" r=".875" fill="#ddd"/>'
        s += rect(95.986, 7, 6, 9, "#ddd") + rect(101.986, 16, 6, 5, "#eee")
        s += rect(91, 9.31, 11, 4) + rect(102, 7.91, 3, 6.8)
        s += rect(105, 13.4, 3, 2.6, "#eee")
        s += '<path d="M88 11.31H108" stroke-width=".09" stroke-dasharray="1 .5"/>'
        s += "</g>"
    s += "</g>"
    s += line("M29 283H807", True) + line("M323.5 212V54M516 76V54M665 130V54")
    s += dimension(323.5, 516, 61, "27,5 disponibles") + dimension(516, 665, 61, "≈ 13 en retrait")
    s += vertical(820, 283, 395, "16") + line("M709 283H829M488 395H829")
    s += lead((195, 200), (103, 134), 77, "R02", "servo")
    s += lead((350, 237), (282, 89), 261, "Accouplement", "25T → Ø 8")
    s += lead((445, 240), (457, 146), 445, "Roulements", "8 × 16 × 5")
    s += lead((484, 196), (531, 100), 540, "Palier", "largeur 14")
    s += lead((637, 215), (739, 136), 760, "Noyau", "R01")
    s += lead((179, 382), (131, 475), 101, "Cale", "3,635")
    s += lead((414, 384), (338, 459), 306, "Semelle", "52 × 19 × 4")
    s += lead((538, 283), (527, 469), 495, "Arbre", "Ø 8")
    s += lead((589, 356), (628, 483), 651, "Bride de roue", "4 trous sur carré de 16")
    s += line("M516 67V422", True)
    return s


def rim():
    s = view("rim", 201, 438, 2.72, 0.72)
    s += line("M20 358L853 160", True)
    s += lead((63, 326), (45, 196), 64, "4 écrous", "de flasque")
    s += lead((174, 280), (173, 100), 142, "Flasque", "intérieur")
    s += lead((339, 272), (312, 161), 276, "Noyau", "alésage Ø 14")
    s += lead((472, 178), (423, 59), 397, "10 galets", "pas de 36°")
    s += lead((677, 134), (681, 43), 722, "Flasque", "extérieur")
    s += lead((794, 240), (777, 355), 747, "4 vis", "d’assemblage")
    s += lead((498, 348), (486, 462), 461, "Roulements", "2 par galet")
    return s


def roller():
    s = view("roller", 640, 116, 3.43, 0.83)
    s += line("M19 194L861 87", True)
    s += lead((138, 181), (105, 82), 81, "Axe", "Ø 3")
    s += lead((339, 154), (273, 244), 251, "Bandage", "70A")
    s += lead((447, 138), (416, 56), 380, "Arrêt", "circlip")
    s += lead((490, 135), (501, 233), 531, "Rondelle", "de calage")
    s += lead((639, 113), (610, 32), 577, "Noyau", "nervuré")
    s += lead((750, 103), (787, 184), 757, "Roulement", "3 × 7 × 3")
    s += label(440, 305, "Même montage aux deux extrémités du galet", "middle")
    s += '<g transform="translate(440 412)" stroke-width="1.1">'
    s += '<path d="M-205 -51Q0 -111 205 -51V51Q0 111 -205 51Z M-205 -43Q0 -95 205 -43V43Q0 95 -205 43Z" fill="#ddd" fill-rule="evenodd"/>'
    for d in (-1, 1):
        s += f'<g transform="scale({d},1)"><path d="M0 -20H162V-35H192V-46M0 20H162V35H192V46"/>'
        for q in (-1, 1):
            s += f'<g transform="scale(1,{q})"><rect x="162" y="15" width="30" height="5"/><rect x="162" y="30" width="30" height="5"/><circle cx="177" cy="25" r="5"/><rect x="192" y="15" width="6" height="9"/><rect x="198" y="11" width="6" height="17"/></g>'
        s += "</g>"
    s += '<rect x="-223" y="-15" width="446" height="30" fill="#eee"/></g>'
    s += line("M185 412H695", True)
    s += lead((263, 437), (177, 475), 145, "Bague", "extérieure")
    s += lead((617, 396), (719, 342), 748, "Bague", "intérieure")
    s += lead((639, 435), (710, 480), 741, "Retenue", "axiale")
    return s


def components():
    s = view("cards", 439, 318, 1.02)
    s += lead((344, 258), (238, 121), 187, "P01 · Batterie", "220 × 140 × 75")
    s += lead((466, 184), (391, 48), 345, "Retenue", "2 sangles")
    s += lead((308, 328), (381, 455), 410, "C02", "calculateur")
    s += lead((208, 305), (129, 188), 108, "V05", "LiDAR C1")
    s += lead((570, 212), (726, 80), 741, "Pont", "sur piliers")
    s += lead((615, 275), (734, 361), 754, "Piliers", "× 4")
    s += lead((505, 321), (560, 465), 590, "Longeron", "côté accès")
    s += lead((238, 395), (133, 464), 107, "R02", "traction")
    return s


def network():
    s = ""
    for i in (-1, 1):
        for j in (-1, 1):
            x = 440 + i * 287.5
            y = 185 - 42.84 * j
            if i < 0:
                s += '<g stroke-dasharray="3 3" stroke-width=".7">'
            s += f'<g transform="translate({x} {y}) scale({i * 1.15} {-j * 1.15})"><rect x="-32.73" y="-14.15" width="45.23" height="29" rx="1"/><path d="M-32.73 -4H12.5M-32.73 9H12.5M-3 15V18.25H3V15M-16 -14V-18H-8V-14"/><circle cx="-10" cy="0" r="3"/></g>'
            if i < 0:
                s += "</g>"
    s += view("bare", 440, 185, 1.15)
    s += lead((141, 185), (89, 49), 65, "V05", "C1")
    s += lead((266, 174), (196, 27), 160, "C02", "76 × 94")
    s += lead((607, 146), (652, 30), 679, "C04 · Bras", "70 × 45")
    s += lead((619, 233), (682, 339), 712, "C04 · Roues", "70 × 45")
    s += lead((447, 208), (486, 337), 510, "P01", "sur isolant")
    s += lead((155, 231), (158, 336), 119, "R02", "× 4")
    s += label(440, 402, "Liaisons fonctionnelles · affectation des ports à confirmer", "middle", size=13)
    for x, y, w, t in [
        (29, 442, 138, "P01 · BMS"),
        (29, 518, 138, "P06 · Coupure"),
        (220, 442, 134, "P09 · 5 V"),
        (220, 518, 134, "C02 · Pi 5"),
        (220, 598, 134, "V05 · C1"),
        (425, 442, 128, "C04 · Bras"),
        (425, 518, 128, "C04 · Roues"),
        (702, 442, 147, "J1 à J7"),
        (702, 518, 147, "R02 · 7 à 10"),
    ]:
        s += f'<rect x="{x}" y="{y}" width="{w}" height="38" rx="4"/>' + label(
            x + w / 2, y + 24, t, "middle", size=13
        )
    s += line(
        "M98 480V518M167 537H194V461H220M287 480V518M235 480V495H207V617H220M194 537V667H778V556M656 667V545Q644 537 656 529V497H778V480"
    )
    s += '<path d="M287 556V598M354 537H425M389 537V461H425M553 461H702M553 537H702" stroke-dasharray="5 4"/>'
    s += (
        label(606, 451, "TTL", "middle", size=12)
        + label(606, 527, "TTL", "middle", size=12)
        + label(364, 504, "USB", "middle", size=12)
    )
    s += label(331, 582, "UART", "middle", size=12)
    s += label(450, 659, "Alimentation actionneurs · distribution protégée", "middle", size=12)
    return s


def scanner_sheet():
    s = view("lidar", 211, 548, 2.77, 0.88)
    s += label(16, 28, "A · Montage sur plancher")
    s += lead((162, 124), (117, 67), 91, "C1", "55,6 × 55,6")
    s += lead((276, 171), (326, 104), 347, "Optique", "rotative")
    s += lead((130, 260), (94, 319), 72, "4 vis", "M2,5")
    s += lead((256, 356), (312, 307), 334, "Support", "ajouré")
    s += lead((189, 461), (127, 522), 97, "Pied", "2 ancrages")
    s += dimension(120, 302, 572, "66 · platine")
    s += line("M438 12V576M459 278H860")
    s += label(464, 28, "B · Coupe longitudinale")
    # Roof outline only, through the scanner centre. No external casing is fitted here.
    s += """<g transform="translate(647 516) scale(2.6 -2.6)" stroke-width=".4">
<path d="M-65 104V123A46 46 0 0 0 -19 169H50Q65 169 79 166.2" stroke-dasharray="2 1.5"/>
<path d="M-65 145H-43M-65 162H-43" stroke-dasharray="1 1"/>
<path d="M-59.40 145A46 46 0 0 0 -43.39 162" stroke-width="1.6"/>
<rect x="-33" y="120.2" width="66" height="3" fill="#ddd"/>
<path d="M-22 104V120.2H22V104M-15 104V106Q-15 112 -9 112H9Q15 112 15 106V104"/>
<rect x="-27.8" y="123.2" width="55.6" height="23.1" rx="1.6"/>
<path d="M-25.25 146.3V161.9L-22.65 164.5H22.65L25.25 161.9V146.3Z"/>
<path d="M-25.25 147H25.25V161.4H-25.25Z" fill="#eee"/>
<path d="M0 104V178M-72 153H77" stroke-dasharray="4 1 1 1"/>
</g>"""
    s += lead((506, 117), (468, 239), 484, "Bande", "optique")
    s += lead((697, 88), (740, 53), 758, "Z 164,5")
    s += lead((720, 118), (746, 158), 761, "Z 153", "faisceau")
    s += lead((720, 196), (745, 230), 760, "Z 123,2", "embase")
    s += label(464, 309, "C · Faisceau horizontal vers S1")
    # Project actual angular extents of the seat and flanged cheeks to an enlarged sector.
    for a, b in [(-9.387, -7.188), (-3.366, 3.366), (7.188, 9.387)]:
        s += f'<path d="M492 432L827 {432 + 335 * tan(radians(a))}V{432 + 335 * tan(radians(b))}Z" fill="#ccc" stroke-width=".7"/>'
    s += line("M472 432H844", True)
    s += '<circle cx="492" cy="432" r="13" fill="white"/><circle cx="492" cy="432" r="3" fill="#111"/>'
    s += label(492, 465, "V05", "middle")
    s += lead((775, 392), (737, 348), 715, "Joue")
    s += lead((689, 427), (672, 395), 647, "Selle")
    s += lead((759, 470), (691, 509), 661, "Joue")
    s += label(652, 558, "Gris · secteurs masqués par le pied", "middle", size=13)
    return (
        """<details id="v05">
<summary><b>V05</b><span>LiDAR de navigation · RPLIDAR C1</span></summary>
<p>V05 mesure les distances autour du socle pour repérer les obstacles et cartographier la pièce. Son support se fixe entre les deux moteurs, à l’opposé de S1. Les quatre vis M2,5 sont espacées de 43 mm en carré. Limiter la pénétration à 4 mm dans le boîtier.</p>
<section class="base-plate"><h4>V05 · Implantation du LiDAR</h4>"""
        + figure("V05 · Support, coupe et secteurs masqués", 592, s)
        + """
<p>Le sommet du C1 reste sous le profil de 169 mm. Une bande optique sombre suit le contour à hauteur du faisceau. À Z 153 mm, les joues et la selle masquent ensemble 11,1° dans les deux poses, avec une bande supposée transparente au laser.</p></section>
<p>Prévoir un passage optique partout où le faisceau traverse le profil, y compris vers S1. Vérifier la transmission, les reflets et les masques pendant le pliage. Le branchement UART et l’alimentation 5 V passent sous la platine.</p>
<p><a href="nano-ai-perception.html">03 · Perception</a> · Agrandir les échos du C1 ou les distances de chaque V06. Comparer les montages à 4, 6 ou 8 capteurs. Les <a href="nano-ai-perception.html#studies">essais du jumeau</a> comparent neuf implantations du C1. À X −260, le faisceau à 135 mm détecte la porte ouverte de 140 mm. Le plan de référence reste à 153 mm.</p>
<p><a href="#sheet-B01">Planche 12 · Implantation des composants</a> · <a href="https://wiki.slamtec.com/download/attachments/83066883/SLAMTEC_rplidar_datasheet_C1_v1.0_en.pdf?api=v2&amp;download=true&amp;modificationDate=1700531479533&amp;version=1#page=18">Plan SLAMTEC · p. 18</a></p>
</details>"""
    )


SHEETS = [
    (
        "Châssis roulant",
        512,
        main,
        "Les quatre modules de traction se fixent aux extrémités du plancher. Deux longerons relient les roues au pont de S1. Le lest de 10,8 kg occupe le fond du châssis et le flanc des longerons.",
    ),
    (
        "Dessus, profil et vue en bout",
        660,
        ortho,
        "Les axes de roue restent à 48 mm du sol. Les galets supérieurs dessinent un X vu de dessus. Les roues de même orientation se montent en diagonale.",
    ),
    (
        "Plancher, longerons et pont",
        586,
        stack,
        "Deux tubes de 380 × 20 × 30, épaisseur 2. Quatre entretoises de 20 × 20 × 50 portent le pont de 76 × 216 × 6. Le lest compte une plaque de 8 kg et deux barres de 300 × 20 × 30, 1,4 kg chacune. La plaque est décalée dans l’éclaté.",
    ),
    (
        "Dessous et points de fixation",
        473,
        underside,
        "Dix passages pour les vis M6 des longerons, dont quatre pour les tirants du pont. Quatre fixations indépendantes pour la plaque de lest. Les deux barres se vissent sur le côté des longerons, trois vis M6 par barre. Les ancrages des paliers et des brides sont à confirmer.",
    ),
    (
        "Transmission d’une roue",
        510,
        transmission,
        "Le servo entraîne le manchon, l’arbre puis la bride de roue. Les efforts de la roue passent par les deux roulements du palier et sa semelle vissée au plancher. Montage proposé aux quatre coins.",
    ),
    (
        "Servo de traction et support",
        533,
        mount,
        "Feetech ST-3215-C018. Deux brides maintiennent le servo sur sa cale. La cale place son axe à 32 + 3,635 + 12,365 = 48 mm. Connecteurs représentés de principe, sans ordre de broches.",
    ),
    (
        "Coupe axiale du palier R04",
        525,
        cut,
        "Chaque servo recule de 20 mm vers le centre. Le passage entre sortie et enveloppe de roue passe de 7,5 à 27,5 mm. La bride entre dans le creux de la roue. À vérifier sur pièces, notamment l’engagement 25T et la retenue axiale.",
    ),
    (
        "Roue Mecanum R01",
        515,
        rim,
        "goBILDA 3213-3606-0002. Les deux flasques retiennent dix galets inclinés à 45°. Les quatre vis d’assemblage de la roue sont distinctes des fixations de la bride R04.",
    ),
    (
        "Galet et roulements",
        530,
        roller,
        "Un axe, un noyau, un bandage et deux roulements par galet. En haut, les pièces du modèle fabricant. En bas, une coupe de principe des appuis et des arrêts. Le châssis comporte 40 galets et 80 roulements de galets.",
    ),
    (
        "Pied de S1 et selle",
        423,
        foot,
        "Les deux joues de 5 mm encadrent la selle. À droite, la coupe du pied actuel montre les cavités aux deux axes prévus. Ajouter des bossages reliés aux nervures de S1 avant de percer.",
    ),
    (
        "Coupe au premier tirant",
        540,
        through,
        "Coupe à X = 124 mm. Les vis M6 traversent des douilles métalliques. Les joues se fixent au pont. Les quatre tirants du pont traversent les entretoises, les tubes renforcés et le plancher. Les renforts de S1 sont en pointillés.",
    ),
    (
        "Implantation des composants",
        522,
        components,
        "V05 se loge entre les moteurs, à l’opposé du pied de S1. Le LiDAR reste sous le profil du socle. Le calculateur et la batterie occupent le centre. Deux cartes sous le pont pilotent le bras et les roues.",
    ),
    (
        "Cartes et raccordements",
        689,
        network,
        "Pont déposé. Les traits pleins indiquent les alimentations principales, les pointillés les données. Le bus de traction dessert les servos 7 à 10. Les faisceaux, protections, masses et connecteurs restent à dimensionner.",
    ),
]


def write():
    sections = [
        """<div class="base-study-head"><b>Ossature · B1</b><a href="socle/ossature.pdf" download>13 planches et V05 · PDF</a></div>
<p>Étude 02 · Cotes en mm · Châssis aluminium, selle en PETG. Variante de traction à valider.</p>"""
    ]
    # Lead with the populated chassis and retain the drawing numbers used in the PDF.
    for n in [12, *range(1, 12), 13]:
        title, h, fn, caption = SHEETS[n - 1]
        if n == 12:
            caption += ' <a href="#v05">Détail V05</a>'
        sections.append(
            f'<section class="base-plate"><h4>{n:02} · {title}</h4>\n'
            + figure(title, h, fn())
            + f"\n<p>{caption}</p></section>"
        )
    sections.append("""<p><b>Limites de l’étude.</b> Le jumeau conserve l’implantation initiale. La flexion calculée au pied atteint 22,0 N·m sous le seul effet du poids. La résistance du châssis, les fixations, la fatigue et les efforts de freinage restent à vérifier.</p>
<div class="links base-files"><a href="https://www.gobilda.com/content/step_files/3213-3606-0002.zip">R01 · Modèle goBILDA</a><a href="feetech/fiches/ST-3215-C018.pdf#page=6">R02 · Plan Feetech</a><a href="socle/charges.csv" download>Efforts au pied · CSV</a></div>""")
    page = OUT.read_text()
    before, template = page.split('<template id="base-design">')
    _, after = template.split("</template>", 1)
    before_v05, rest = after.split("<!-- V05:start -->")
    _, end = rest.split("<!-- V05:end -->")
    after = before_v05 + "<!-- V05:start -->\n" + scanner_sheet() + "\n<!-- V05:end -->" + end
    OUT.write_text(before + '<template id="base-design">\n' + "\n".join(sections) + "\n</template>" + after)


if __name__ == "__main__":

    def save(name, *args):
        print(name)
        VIEWS[name] = trace(*args)

    paths(sys.argv[1], save)
    write()
