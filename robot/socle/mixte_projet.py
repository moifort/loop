"""Install the hybrid base in a copy of the Nano S 3D Builds project: aluminium and steel parts in Partdown,
printed parts from mixte.py. Run: python3 socle/mixte_projet.py <project copy> <mixte.py output>
"""
import json, re, shutil, sys
from pathlib import Path

D, H = map(Path, sys.argv[1:3])
VOL = json.loads((H / "volumes.json").read_text())
O = "  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n"
ALU = '  material "5083-H111" (density: 2660 kg/m3, modulus: 71 GPa, yield: 125 MPa)\n'
# flat plate: hardened alloy, twice the yield; the brackets are bent, so they stay in 5083
T6 = '  material "6082-T6" (density: 2700 kg/m3, modulus: 70 GPa, yield: 250 MPa)\n'
frames = "".join(re.findall(r"  frame .*\n", (D / "chassis.part.txt").read_text()))


def write(name, body):
    (D / f"{name}.part.txt").write_text(f"partdown 2\n{body}}}\n")


write("chassis", f'''part "Socle · plaque alu 4 mm" {{
{T6}  made by laser then drill then thread
  color "#b9bec5"

  param epaisseur: length = 4 in 3..6 "Épaisseur"

  // Découpe plate : large entre les roues, étroite entre les moteurs
  sketch contour on xy(28) {{
    large = rect(390, 260, corner: 6)
    long = rect(592, 160, corner: 6)
    contour = round(large + long, 5)
  }}
  plaque = extrude(contour, epaisseur)
  // Quatre M6 traversent le lest et serrent les équerres du pied, deux serrent le lest à l’arrière
  vis_lest = hole(plaque.bottom, at: [[128, 72], [176, 72], [128, -72], [176, -72], [-167, 72], [-167, -72]], d: 6.6, countersink_d: 12.6)
  // Une M6 à chaque bout de barre
  vis_barres = hole(plaque.bottom, at: [[141, 117], [-141, 117], [141, -117], [-141, -117]], d: 6.6, countersink_d: 12.6)
  // Deux M4 par palier de roue, de part et d’autre de l’axe
  vis_roues = hole(plaque.top, at: [[234, 74], [266, 74], [234, -74], [266, -74], [-234, 74], [-266, 74], [-234, -74], [-266, -74]], thread: "M4")

{frames}''')

write("equerre_pied", f'''part "Socle · équerre alu du pied du S" {{
{ALU}  made by laser then bend
  or made by machine, material "6061-T6"
  color "#b9bec5"

  param epaisseur: length = 4 in 3..6 "Épaisseur"

  // Aile verticale contre le S, inclinée comme lui
  sketch silhouette on xz(-57.2 - epaisseur) {{
    aile = polygon([[113, 49], [191, 49], [191, 110], [186, 232], [175, 244], [160, 244], [118, 222], [110, 208], [113, 150]], corner: [0, 0, 20, 8, 8, 8, 8, 8, 20])
    jour = rect(29, 95, center: [152.5, 104.5], corner: 9)
    contour = aile - jour
  }}
  aile = extrude(silhouette, epaisseur)
  // Semelle tournée vers l’extérieur, serrée sur le lest et la plaque
  sketch semelle_plan on xy(49) {{ semelle = rect(78, 26.8, center: [152, 70.6]) }}
  semelle = extrude(semelle_plan, epaisseur)
  // Pliage : rayon intérieur 4, extérieur 8
  pli_dedans = fillet(edges(semelle.top, aile, concave), 4)
  pli_dehors = fillet(edges(aile.end, semelle.bottom), 4 + epaisseur)
  vis = hole(semelle.top, at: [[128, 72], [176, 72]], d: 6.6)
  // Les deux axes M6 du S ; l’entretoise de 12 mm bute contre l’aile
  sketch axes_plan on xz(-57.2 - epaisseur) {{ trous = repeat(circle(d: 6.4), at: [[124, 204.3], [168, 230.5]]) }}
  axes = cut(axes_plan)
  // Fente où la cassette avant s’encliquette
  sketch fente_plan on xz(-57.2 - epaisseur) {{ fente = rect(12.6, 4.4, center: [124.3, 60]) }}
  fente = cut(fente_plan)

{O}''')

write("lest", f'''part "Lest acier 10,8 kg" {{
  material "1018 steel"
  made by saw then drill
  color "#7b828a"
  // Posé à plat sur la plaque alu ; perçages débouchants de 6,6, aucun taraudage
  mass 10800 g

  sketch plaque_plan on xy(32) {{ plaque = rect(375, 160, corner: 4) }}
  plaque = extrude(plaque_plan, 17)
  sketch barres_plan on xy(32) {{ barres = repeat(rect(300, 20), at: [[0, 117], [0, -117]]) }}
  barres = extrude(barres_plan, 30)
  vis_plaque = hole(plaque.top, at: [[128, 72], [176, 72], [128, -72], [176, -72], [-167, 72], [-167, -72]], d: 6.6)
  sketch vis_barres_plan on xy(62) {{ trous = repeat(circle(d: 6.6), at: [[141, 117], [-141, 117], [141, -117], [-141, -117]]) }}
  vis_barres = cut(vis_barres_plan, depth: 30)

{O}''')
write("palier_roue", f'''part "Palier de roue alu" {{
{T6}  made by saw then drill
  color "#b9bec5"

  param largeur: length = 40 in 36..50 "Largeur"

  // Méplat du commerce 40 x 12, coupé à 35 ; symétrique, donc impossible à monter à l’envers
  sketch profil on xz(-6) {{ bloc = rect(largeur, 35, center: [0, 17.5]) }}
  bloc = extrude(profil, 12)
  // Alésage traversant de 16 pour les deux roulements 688, collés
  sketch alesage_plan on xz(-6) {{ alesage = circle(d: 16, center: [0, 16]) }}
  alesage = cut(alesage_plan)
  // Deux M4 traversantes, serrées dans la plaque
  sketch vis_plan on xy(35) {{ trous = repeat(circle(d: 4.3), at: [[-16, 0], [16, 0]]) }}
  vis = cut(vis_plan)

{O}''')
FOOT = "[[128, 72], [176, 72], [128, -72], [176, -72]]"
REAR = "[[-167, 72], [-167, -72]]"
BARS = "[[141, 117], [-141, 117], [141, -117], [-141, -117]]"
WHEEL = "[[234, 74], [266, 74], [234, -74], [266, -74], [-234, 74], [-266, 74], [-234, -74], [-266, -74]]"
rows = [
    ("tiges_pied", 28, 35, "circle(d: 6)", FOOT), ("tiges_arriere", 28, 35, "circle(d: 6)", REAR), ("tiges_barres", 28, 41, "circle(d: 6)", BARS),
    ("ecrous_pied", 53, 6, "ngon(6, across: 10)", FOOT), ("ecrous_arriere", 49, 6, "ngon(6, across: 10)", REAR), ("ecrous_barres", 62, 6, "ngon(6, across: 10)", BARS),
    ("tiges_roues", 28.5, 39.5, "circle(d: 3.3)", WHEEL), ("rondelles_roues", 67.1, 0.9, "circle(d: 12) - circle(d: 3.3)", WHEEL), ("tetes_roues", 68, 4, "circle(d: 7) - ngon(6, across: 3)", WHEEL),
]
B = "".join(f"  sketch {n}_plan on xy({z}) {{\n    un = {s}\n    tous = repeat(un, at: {p})\n  }}\n  {n} = extrude({n}_plan, {h})\n" for n, z, h, s, p in rows)
B += "".join(f"  sketch {n}_plan on xy(28) {{ tous = repeat(circle(d: 12), at: {p}) }}\n  {n} = extrude({n}_plan, 3, draft: 45 deg)\n" for n, p in (("tetes_pied", FOOT), ("tetes_arriere", REAR), ("tetes_barres", BARS)))
write("visserie_socle", f'''part "Visserie du socle : 10 M6 et 8 M4" {{
  material "304 stainless"
  bought
  color "#7b828a"
  // M6 fraisées par-dessous (6 x 35, 4 x 40) et écrous à embase ; huit M4 x 40 à rondelle large serrent les paliers et tiennent les cassettes
  mass 125 g

{B}
{O}''')


def printed(name, stl, title, note, walls, infill, frames=O):
    grams = VOL[stl] / 1e3 * {100: 1.24, 50: 1.0}.get(infill, 0.8)
    write(name, f'''part "{title}" {{
  material "PETG"
  made by print(walls: {walls}, infill: {infill})
  color "#e8e4da"
  // {note}
  mass {grams:.0f} g

  corps = import("{name}.stl")

{frames}''')
    shutil.copy(H / f"{stl}.stl.txt", D / f"{name}.stl.txt")


TURN = "  frame retourne = place(origin: [0, 0, 0], z: [0, 0, 1], x: [-1, 0, 0])\n"
printed("cassette_avant", "cassette_avant", "Cassette avant", "Deux roues, cinq sondes, arrêt d’urgence, prises du S, centrale inertielle ; tenue par les vis des paliers", 6, 50)
printed("cassette_arriere", "cassette_arriere", "Cassette arrière", "Deux roues, cinq sondes, LiDAR, calculateur, carte bus ; tenue par les vis des paliers", 5, 25)
printed("flanc_socle", "flanc", "Flanc · goulotte et boîtiers", "Coiffe la barre, guide les câbles, cale la batterie ; pris sous les cassettes, sans vis", 3, 15, O + TURN)
for n in ("sondes", "energie", "sangles", "cables_socle_bus", "cables_socle_capteurs", "cables_socle_puissance", "cables_socle_usb"):
    shutil.copy(H / f"{n}.stl.txt", D / f"{n}.stl.txt")
for n in ("boutons_pied", "axes_pied", "essieu_roue"):
    shutil.copy(H / f"{n}.stl.txt", D / f"{n}.stl.txt")
for n in ("socle_arriere.part", "socle_arriere.stl", "socle_avant.stl", "cartouche_roue.part", "cartouche_roue.stl", "lest.stl", "visserie_socle.stl"):
    (D / f"{n}.txt").unlink(missing_ok=True)

a = (D / "main.asm.txt").read_text()
NEW = [("equerre_gauche", "equerre_pied", ""), ("equerre_droite", "equerre_pied", ", mirror: xz"), ("cassette_avant", "cassette_avant", ""), ("cassette_arriere", "cassette_arriere", "")]
a = a.replace('  use socle_arriere = part("socle_arriere.part")\n', "".join(f'  use {n} = part("{p}.part"{m})\n' for n, p, m in NEW))
a = a.replace("  joint pose_socle_arriere = fixed(chassis.o, socle_arriere.o, same_way: true)\n", "".join(f"  joint pose_{n} = fixed(chassis.o, {n}.o, same_way: true)\n" for n, _, _ in NEW))
a = re.sub(r"  (use|joint) (pose_)?cartouche_\w+ = .*\n", "", a)
assert a.count("equerre_droite") == 3, a.count("equerre_droite")
if "palier_roue" not in a:
    PAL = [(f"palier_{x}_{y}", sx * 250, sy * 74) for x, sx in (("avant", 1), ("arriere", -1)) for y, sy in (("gauche", 1), ("droite", -1))]
    a = a.replace('  use cassette_arriere = part("cassette_arriere.part")\n', '  use cassette_arriere = part("cassette_arriere.part")\n' + "".join(f'  use {n} = part("palier_roue.part")\n' for n, _, _ in PAL))
    j = "  joint pose_cassette_arriere = fixed(chassis.o, cassette_arriere.o, same_way: true)\n"
    a = a.replace(j, j + "".join(f"  joint pose_{n} = fixed(chassis.o, {n}.o, same_way: true, offset_a: place(origin: [{x}, {y}, 32], z: [0, 0, 1], x: [1, 0, 0]))\n" for n, x, y in PAL))
(D / "main.asm.txt").write_text(a)
# Simulation: the wheel cradles are gone, the cassettes stay out of the contact shapes like they did
t = (D / "try_it.tab.txt").read_text()
t, n = re.subn(r'"cartouche_\w+":\s*\[\],?\s*', "", t)
assert n in (0, 4), n  # 0 when the project already has the cassettes
if n:
    t = re.sub(r'("standIns":\s*\{)', r'\1"cassette_avant":[],"cassette_arriere":[],', t, count=1)
if '"palier_avant_gauche"' not in t:
    t = re.sub(r'("standIns":\s*\{)', r'\1' + "".join(f'"palier_{x}_{y}":[],' for x in ("avant", "arriere") for y in ("gauche", "droite")), t, count=1)
json.loads(t)
(D / "try_it.tab.txt").write_text(t)
