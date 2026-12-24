"""Printed parts of the hybrid base: two sensor cassettes and two identical side rails on the 4 mm aluminium plate.

Sensors clip in at the bench, cables go in the gutters, each cassette slides along the plate. A wheel comes with its
motor, axle and aluminium bearing block: it slides in from the side, two M4 clamp the block on the plate and hold the
cassette under their washers. No wheel load goes through plastic. The side rails drop on the steel bars and are caught under the cassettes, without a screw.
Aluminium and steel parts are native Partdown (see mixte_projet.py), cables come from cables_socle.py.

Run from robot/: uv run --python 3.13 --with numpy --with shapely --with trimesh --with scipy --with networkx \
  --with manifold3d python socle/mixte.py <3D Builds project folder> <output folder>
Coordinates in mm, assembly axes, Z from the floor. The plate is Z28 to Z32.
"""
import base64, io, json, sys
from pathlib import Path

import manifold3d as m3
import numpy as np
import trimesh
from shapely import box as sb, unary_union as SU, Polygon as SP
from shapely.geometry.polygon import orient

SRC, OUT = map(Path, sys.argv[1:3])
OUT.mkdir(parents=True, exist_ok=True)
Z0 = 32.0  # top of the aluminium plate
TS = 49.0  # top of the steel ballast plate
WEB = 57.2  # inner face of the aluminium foot brackets
V = {}


def U(*k):
    return m3.Manifold.batch_boolean([x for x in k if x is not None], m3.OpType.Add)


def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def ex(g, h):
    out = []
    for q in [g] if g.geom_type == "Polygon" else list(g.geoms):
        q = orient(q)
        rings = [np.array(q.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in q.interiors]
        out.append(m3.CrossSection(rings).extrude(h))
    return U(*out)


def xy(g, z0, z1):
    return ex(g, z1 - z0).translate([0, 0, z0])


def xz(g, y0, y1):
    return ex(g, y1 - y0).transform(np.array([[1, 0, 0, 0], [0, 0, -1, y1], [0, 1, 0, 0]], float))


def yz(g, x0, x1):
    return ex(g, x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def cy(x, z, r, y0, y1):
    return m3.Manifold.cylinder(y1 - y0, r, r, 40).transform(
        np.array([[1, 0, 0, x], [0, 0, 1, y0], [0, -1, 0, z]], float)
    )


def cz(x, y, r, z0, z1):
    return m3.Manifold.cylinder(z1 - z0, r, r, 40).translate([x, y, z0])


def my(k):
    return k.mirror([0, 1, 0])


def mx(k):
    return k.mirror([1, 0, 0])


def d2(k):
    return U(k, my(k))


def d2x(k):
    return U(k, mx(k))


def rd(g, r):
    return g.buffer(-r).buffer(r, 16)


def doux(g, r):
    return rd(g.buffer(r).buffer(-r, 16), r)


def hull(points):
    return m3.Manifold.hull_points(np.array(points, float))


def load(name):
    m = trimesh.load(io.BytesIO(base64.b64decode((SRC / f"{name}.stl.txt").read_text())), file_type="stl")
    m.merge_vertices()
    return m


def write_mesh(name, m):
    (OUT / f"{name}.stl.txt").write_text(base64.b64encode(trimesh.exchange.stl.export_stl(m)).decode())


def save(name, k, pieces=1):
    q = k.to_mesh()
    m = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts)
    b = trimesh.exchange.stl.export_stl(m)
    (OUT / f"{name}.stl.txt").write_text(base64.b64encode(b).decode())
    V[name] = k.volume()
    bb = np.array(k.bounding_box())
    solids = [c for c in k.decompose() if c.volume() > 1]
    print(name, round(k.volume() / 1e3, 1), "cm3", np.round(bb, 1).tolist())
    assert len(solids) == pieces, [(np.round(c.bounding_box(), 1).tolist(), round(c.volume())) for c in solids]
    size = sorted((bb[3:] - bb[:3])[:2])
    assert size[1] < 250 or (size[0] < 60 and size[1] < 300), size  # 256 mm bed, long ones diagonally


SIDE = (165, 120.6, 90)  # probe seats: middle of the board back, outward heading in degrees
CORNER = (306, 111.6, 45)
CENTRE = (302.4, 0, 0)


def seat(k, at):
    return k.rotate([0, 0, at[2]]).translate([at[0], at[1], 0])


def probe_add():
    """Slide-in seat of a 20 x 14 ranging board (Z62 to Z76): ledge, two rails, two nibs that click over the top."""
    k = box(-2.9, -0.1, -12, 12, 56, 79)
    k += hull([(-0.1, y, z) for y in (-11.9, 11.9) for z in (56, 61.8)] + [(3, y, z) for y in (-11.9, 11.9) for z in (59.4, 61.8)])
    for s in (1, -1):
        r = box(-0.1, 3, 10.2, 11.9, 60, 80) + box(1.75, 3, 8.8, 11.9, 60, 75.5)
        r += hull([(x, y, z) for x in (-0.1, 3) for y, z in ((11, 76.2), (9.3, 76.2), (9.3, 77), (10.3, 80), (11, 80))])
        k += r if s > 0 else my(r)
    return k


def probe_cut():
    k = box(-9, -0.1, -7.4, 7.4, 62, 74)  # connector and cable
    for y in (9.7, -12.6):  # frees the top of the rails, they bend to let the board in
        k += box(-9, -0.1, y, y + 2.9, 67, 82)
    return k


def half():
    """Left half of what both cassettes share, drawn at the front. Wheel axis X250 Z48."""
    X = 250.0
    k = xy(rd(sb(X - 38.4, 8, X + 16.5, 82.3), 2), Z0, 66.4)  # motor and bearing block
    k += xy(rd(sb(209.2, -4, 302, 82.3), 2), 60.9, 66.4)  # one roof from wheel to wheel, carries the torsion
    k += box(X + 16, X + 31.5, 64, 82.3, Z0, 66.4)  # front jamb of the bearing block
    k += xy(rd(sb(200.5, 60, 216, 80), 1.5), Z0, 44)  # ties the side arm to the block
    for y in (60, 77):
        k += hull([(x, y + q, z) for q in (0, 3) for x, z in ((213.5, 43), (213.5, 61), (201, 43))])
    # front bay: floor, inner wall, ribs, bumper
    k += xy(sb(280.5, -1, 300, 79), Z0, Z0 + 3) + xy(sb(207, -1, 290, 11), Z0, Z0 + 3)
    k += box(265, 299, 8, 11, Z0, 64)
    for y in (76.4, 40.5):
        k += box(281, 299, y, y + 2.6, Z0, 62) - hull([(280, q, z) for q in (y - 5, y + 8) for z in (40, 63)] + [(294, q, 63) for q in (y - 5, y + 8)])
    k += box(298.8, 302, -1, 104, Z0, 78)
    k += hull([(x, y, z) for x, y in ((298.8, 96), (302, 96), (314.4, 103.1), (312.4, 105.2), (299, 104)) for z in (Z0, 78)])
    k += box(-2.9, -0.1, -12, 12, Z0, 60).rotate([0, 0, 45]).translate([CORNER[0], CORNER[1], 0])
    k += seat(probe_add(), CORNER) + seat(probe_add(), CENTRE) ^ box(0, 400, -0.5, 200, 0, 100)
    # motor tunnel, open on the wheel side: wheel, axle, bearing block and motor slide in as one unit
    k -= box(X - 34.6, X + 12.8, 11, 90, 35.2, 60.9)
    k += box(X - 35, X - 33.1, 12, 48, 42, 44) + box(X - 35, X - 33.1, 12, 48, 52, 54)
    for x in (X - 28, X + 6):  # sliding ribs, they take up the play without catching
        k += box(x, x + 2, 12, 66, 35, 35.5) + box(x, x + 2, 12, 66, 60.55, 61)
    k += box(216, 228.5, 10, 22.7, 34, 61) + box(254, 262.8, 10, 22.7, 34, 61)  # motor stops
    # well of the aluminium block: metal on the plate, both washers overlap a ledge by 1.7 mm and hold the cassette
    k += box(X - 26, X - 20.3, 67.8, 82.3, 60.9, 67.1) + box(X + 20.3, X + 26, 67.8, 82.3, Z0, 67.1)
    k -= box(X - 20.3, X + 20.3, 67.8, 90, 31, 80)
    # windows: cooling, cables, screwdriver
    k -= box(230, 247, -2, 12, 35.2, 59) + box(262.5, 294, 5, 12, 38, 60)
    k -= U(*[xy(rd(sb(x, 15, x + 6, 35), 2.9), 60, 70) for x in (225, 237, 249)]) + xy(rd(sb(272, -30, 294, 30), 5), 60, 70) + xy(rd(sb(283, 47, 297, 90), 3), 60, 70)
    k -= box(290, 298.8, -11, 11, 60, 70) + box(296, 304, 98, 108, 70, 82)
    k -= yz(rd(sb(50, 37, 74, 55), 6), 297, 303)
    k -= seat(probe_cut(), CORNER) + seat(probe_cut(), CENTRE)
    # side arm: gutter along the steel, end wall in front of the wheel
    k += xy(sb(133.7, 80.4, 188.4, 106.7), Z0, 33.4) + xy(SU([sb(188.2, 60, 200, 106.7)]), Z0, 35)
    k += box(133.7, 188.2, 80.4, 81.8, Z0, 48.8)
    k += box(133.7, 200, 104.2, 106.7, Z0, 65.9) + box(197.4, 200, 82.8, 106.7, Z0, 63) + box(197.4, 201, 60, 83, Z0, 48)
    k += box(126.3, 152, 105.5, 110.3, 66.15, 68.6) + box(133.8, 152, 104.2, 110.3, 62.3, 68.6)  # catches the side rail
    so = xy(doux(sb(151, 105, 179, 120.5), 1.5) - rd(sb(153.5, 100, 176.5, 117.6), 2), Z0, 72)
    k += (so ^ box(100, 200, 104.2, 130, 0, 90)) + seat(probe_add(), SIDE)
    k -= seat(probe_cut(), SIDE) + xz(rd(sb(157, 49, 173, 74), 4), 100, 110)
    k -= cy(X, 48, 51.1, 80.2, 140) + box(296, 304, 80.2, 95, 37, 59)  # 3 mm around the wheel, also on its way out
    return k ^ box(0, 400, 0, 200, 0, 200)


H = half()
BASE = d2(H)
BRIDGE = box(184, 216, -18, 18, TS, 53.6)  # over the crossing cables

# ---------- front cassette: emergency stop, plugs of the S, inertial unit
A = BASE + BRIDGE
A += box(201.6, 203.4, -7.2, 7.2, 52, 72) + xz(SP([(203.3, 68.9), (204.9, 68.9), (204.9, 69.6), (203.3, 72)]), -7.2, 7.2)
for y in (-1, 1):
    lip = box(292.3, 294.8, 13, 23, 64, 71) + xz(SP([(294.8, 71), (290.8, 71), (290.8, 68.9), (294.8, 68.9)]), 13, 23)
    side = box(212, 288, 38.3, 40.3, 66, 70)
    g = box(293, 302, 35.4, 38, 60, 100) + box(293, 295, 32.6, 36, 66.4, 100) + lip + side
    A += g if y > 0 else my(g)
PR = [("xt", -33), ("xt", -11), ("usb", 9.5), ("usb", 26)]
b = xy(rd(sb(111.6, -56.6, 190, 56.6), 3), TS, 53.6)
b += box(111.6, 114, -40, 40, TS, 62)  # battery stop
b -= xy(rd(sb(124, -44, 146, -24), 6), 40, 60) + xy(rd(sb(124, 24, 146, 44), 6), 40, 60) + xy(rd(sb(124, -12, 146, 12), 6), 40, 60)
b -= d2(hull([(x, y, z) for x in (108, 195) for y, z in ((57, 40), (57, 54), (52, 40))]))  # inner bend of the bracket
r = box(150, 153, -46, 38, 50, 134)
for t, y in PR:
    a, dp = (9.0, 15.3) if t == "xt" else (6.5, 9.3)
    for q in (1, -1):
        y0, X = y + q * a, 153 + dp
        r += xy(orient(SP([(152, y0), (X + 0.1, y0), (X + 0.1, y0 - q * 0.8), (X + 2, y0 + q * 1.7), (152, y0 + q * 1.7)])), 108, 126)
r -= yz(SU([rd(sb(-40, 64, -4, 98), 5), rd(sb(4, 64, 33, 98), 5)]), 149, 154)
r += box(146, 156.5, -54, 54, 50, 61)  # beam from latch to latch, carries the pull of the plugs
for y in (-46, -1.5, 35):
    r += xz(SP([(150.5, 58), (150.5, 134), (146.5, 134), (140 + 4.5 * (y > 0), 70), (140 + 4.5 * (y > 0), 58)]), y, y + 3)  # keeps the rack upright
for y, d in ((38, 7), (-46, -7)):  # wide feet, no sharp corner where the layers would open
    r += yz(orient(SP([(y - d / 7, 60), (y + d, 60), (y + d * 0.6, 66), (y + d * 0.35, 74), (y + d * 0.15, 84), (y, 94), (y - d / 7, 94)])), 148.5, 154.5)
r += box(152.9, 156.5, -46, 38, 60, 64) - U(*[box(152, 158, q - 7, q + 7, 60, 65) for q in (-22, 18.5)])
b += r
for y in (-11.2, 8):  # ribs, in line with the inner walls of the motor blocks: pulling a plug bends the tongue
    b += xz(SP([(114, 53), (232, 50), (232, 66.4), (186, 66.4), (172, 61), (153, 61), (150, 78), (147, 61), (114, 58)]), y, y + 3.2)
# inertial unit 26 x 20, slid between two rails until the ends click
for s in (1, -1):
    i = box(13.2, 15, -10, 20, 53, 60) + box(12, 15, -10, 9, 58.9, 60.2)
    i += xy(SP([(13.5, 10.3), (12.4, 10.3), (12.4, 11), (13.5, 15)]), 55, 60)
    i -= box(13, 16, -4, 21, 40, 54.4)
    b += (i if s > 0 else mx(i)).translate([172, 35, 0])
b += box(159, 185, 22.8, 24.8, 53, 58.5)
b -= (box(12.4, 15.6, -3, 21, 40, 54.4) + box(-15.6, -12.4, -3, 21, 40, 54.4)).translate([172, 35, 0])
# latches: slide along the brackets and click into their slots, so pulling a plug does not lift the tongue
la = box(148, 155, 52, 56.4, 50, 61.6) + box(119, 150, 54.8, 56.4, 58, 61.6)
la += xy(SP([(118.9, 56), (118.9, 56.6), (123, 59.8), (129.8, 59.8), (129.8, 56)]), 58, 61.6)
A = A - d2(box(116, 148, 50, 57, 53.6, 57.9)) + d2(la)
A += b
A += box(206.6, 211.4, -61, 61, 50, 66.4) + box(211, 214, -61, 61, 58, 66.4)  # beam from ear to ear, holds the root of the tongue
save("cassette_avant", A)

# ---------- rear cassette: LiDAR tower, computer, bus card
B = mx(BASE + BRIDGE)
to = xy(rd(sb(-284, -22, -236, 22), 4) - rd(sb(-281, -19, -239, 19), 3), 64, 119.8)
to = to - xz(doux(sb(-276, 74, -244, 108), 10), -40, 40) - yz(doux(sb(-14, 74, 14, 108), 9), -300, -220)
rail = box(-291, -230, 31.3, 34, 117, 125.6)
rail += yz(SP([(31.5, 123.5), (29.9, 124.2), (31.5, 125.6), (34, 125.6), (34, 123.5)]), -291, -230)
pla = xy(rd(sb(-296, -34, -224, 34), 4) - rd(sb(-276, -14, -244, 14), 6), 117, 119.8)
evas = hull([(x, y, 107) for x in (-284, -236) for y in (-22, 22)] + [(x, y, 117.1) for x in (-296, -224) for y in (-34, 34)])
evas -= hull([(x, y, 106.9) for x in (-281, -239) for y in (-19, 19)] + [(x, y, 117.2) for x in (-293, -227) for y in (-31, 31)])
B += to + pla + evas + d2(rail) + box(-226.7, -224, -20, 2, 117, 123)
B += xz(SP([(-296, 117), (-293.3, 117), (-293.3, 120.4), (-294.5, 121.1), (-296, 121.1)]), -8, 8)
B -= d2(box(-297, -280, 8.3, 9.3, 104, 122)) + box(-279.6, -278.6, -9.3, 9.3, 104, 117.05)  # frees the LiDAR nib
ca = xy(doux(sb(-186, -52, -111.6, 52), 4), TS, 52.6) + box(-114, -111.6, -40, 40, TS, 58)
ca -= xy(rd(sb(-168, -36, -128, 36), 6), 40, 60)
for s in (1, -1):  # computer: four hooks, freed from the floor to bend more easily
    for x in (-176, -132):
        h = box(x - 4, x + 4, 47.5, 49.1, TS, 65)
        h += yz(SP([(47.7, 61.2), (46.4, 61.9), (47.7, 65), (49.1, 65), (49.1, 61.2)]), x - 4, x + 4)
        cut = box(x - 5, x + 5, 45, 47.5, 40, 60) + box(x - 5, x - 4, 45, 53, 51, 60) + box(x + 4, x + 5, 45, 53, 51, 60)
        ca = ca - (cut if s > 0 else my(cut)) + (h if s > 0 else my(h))
B += ca
# bus card on edge: groove below, post with a nib at the end
et = yz(SP([(104.3, 50), (104.3, 66), (92.8, 66), (92.8, 61.5)]), -200, -140)
et += yz(SU([sb(92.8, 65, 94.2, 68.5)]), -200, -140)
et += box(-200, -198.2, 92.8, 106.7, 62, 88) + box(-200, -198.2, 92.8, 98, 80, 112) + box(-200, -195.8, 92.8, 94.2, 62, 112)
et += box(-200, -194, 96.2, 98, 66, 114) - box(-198.1, -190, 96, 99, 66, 111.6)
et += yz(SP([(96.3, 111.6), (95.2, 111.6), (95.2, 112.4), (96.3, 114)]), -200, -196)
et -= box(-173, -157, 90, 110, 49, 64)
B += et - mx(cy(250, 48, 51.1, 80.2, 140))
save("cassette_arriere", B)

# ---------- side rail: a hat over the steel bar, a gutter against the ballast, the lip that holds the battery
hat = [sb(127.3, Z0, 129.7, 73), sb(104.2, Z0, 106.7, 66), sb(88.2, 63.4, 129.7, 65.9), sb(88.2, 63.4, 90.6, 73)]
fl = SU(hat).buffer(1.2).buffer(-1.2, 16).difference(sb(106.7, 20, 127.3, 63.4))
FL = yz(fl, -133.4, 133.4) - box(-140, -125.5, 80, 131, 65.9, 80) - box(125.5, 140, 80, 131, 65.9, 80)
FL += yz(SU([sb(80.4, Z0, 106, 33.4), sb(80.4, Z0, 81.8, 48.8)]), -133.4, 133.4)
FL += yz(SU([sb(71.8, TS + 0.1, 81.8, 50.6), sb(71.8, TS + 0.1, 73.6, 76), sb(80.4, 40, 81.8, 50.6)]), -111, 111)
FL -= d2x(cz(141, 117, 8.2, 60, 80))
for x in (-60, 60):
    FL -= box(x - 13, x + 13, 70, 75, 54, 57)  # battery straps
for x in (-90, -30, 30, 90):
    FL -= xz(rd(sb(x - 11, 59, x + 11, 70), 4), 70, 75)
for x in np.arange(-100, 101, 40):
    FL -= xz(rd(sb(x - 14, 38, x + 14, 58), 6), 120, 131)
    FL -= xy(rd(sb(x - 14, 93.5, x + 14, 102.5), 4), 60, 67)
FL -= box(-58, 84, 86, 131, 73, 80)
# bus card on edge
FL += yz(SU([sb(107, 65, 108.9, 68), sb(110.7, 65, 112.6, 80)]), -125.4, -57)
FL += (
    yz(sb(106.2, 65, 113.4, 100), -125.4, -119.8)
    - box(-122.2, -119, 108.9, 110.75, 60, 101)
    - box(-122.2, -119, 105, 109, 68, 101)
    - box(-122.2, -119, 110.7, 114, 80, 101)
)
FL += box(-125.4, -119, 110.9, 112.5, 66, 114.5) + yz(SP([(111, 111.8), (110.2, 111.8), (110.2, 112.5), (111, 114.5)]), -121.9, -119)  # card clip
FL -= box(-126, -118.5, 86, 92, 66, 80)
for a, b_ in ((-9, 35), (56, 104)):  # box straps, cable between the boxes
    FL -= box(a, b_, 126, 131, 66, 80) + box(a, b_, 86, 92, 66, 80)
save("flanc", FL)

# ---------- probes on their new seats, all from the front middle one
src = load("sondes").split(only_watertight=False)
T = next(c for c in src if c.bounds[0][0] > 302 and abs(c.bounds[0][1] + 10) < 0.2)
out = []
for sx in (1, -1):
    for at in (CENTRE, CORNER, SIDE, (CORNER[0], -CORNER[1], -45), (SIDE[0], -SIDE[1], -90)):
        c = T.copy()
        c.apply_translation([-302.4, 0, 0])
        c.apply_transform(trimesh.transformations.rotation_matrix(np.radians(at[2]), [0, 0, 1]))
        c.apply_translation([at[0], at[1], 0])
        if sx < 0:
            c.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1]))
        out.append(c)
write_mesh("sondes", trimesh.util.concatenate(out))

# ---------- power boxes and straps: the small box moves 6 mm off the cassette tab
e = load("energie").split(only_watertight=False)
for c in e:
    if c.bounds[0][0] < -125 and c.bounds[1][1] < 0:
        c.apply_translation([6, 0, 0])
write_mesh("energie", trimesh.util.concatenate(e))
sg = load("sangles")
extra = next(c for c in sg.split(only_watertight=False) if abs(c.bounds[0][0] + 33) < 0.1).copy()
v = extra.vertices
v[:, 0] = -93 + (v[:, 0] + 13) * 0.45
v[v[:, 2] > 90, 2] -= 100.1 - 88.1
write_mesh("sangles", trimesh.util.concatenate([sg, extra]))

# ---------- axle: 3 mm spacer from coupler to inner bearing, an outward pull goes to the block and not to the motor
m = load("essieu_roue")
q = [m3.Manifold(m3.Mesh(c.vertices.astype(np.float32), c.faces.astype(np.uint32))) for c in m.split(only_watertight=False)]
q = U(*q, cy(0, 48, 5.2, 65.9, 69.1)).to_mesh()
write_mesh("essieu_roue", trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts))

# ---------- knobs moved in against the aluminium, same shape
for name in ("boutons_pied", "axes_pied"):
    m = load(name)
    y = m.vertices[:, 1]
    far = np.abs(y) > 60
    y[far] -= np.sign(y[far]) * (68.2 - WEB - 4)
    y[~far] *= WEB / 56.9
    (OUT / f"{name}.stl.txt").write_text(base64.b64encode(trimesh.exchange.stl.export_stl(m)).decode())
(OUT / "volumes.json").write_text(json.dumps(V))
