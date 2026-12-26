"""The house of the home page: modelled here, then lit for real with Cycles.

    python maison.py out/            # model, lightmap UVs, maison.bin (a few seconds)
    python maison.py out/ --bake     # the light maps too (Metal or CUDA, a few minutes)
    python maison.py out/ --vue      # a quick look

Needs Python 3.13 with `bpy` (Blender 5.3 as a module), numpy and pillow. Frame of the site, in mm: x right, y away from the visitor, z up.
"""
import json, math, os, random, struct, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
BAKE, VUE = '--bake' in sys.argv, '--vue' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
rnd = random.Random(4)

# ---------- colours (sRGB) ----------
OAK, WHITE, WALL, BLUEW, CREAM = '#d8b487', '#f3f0ea', '#f1ece3', '#cfdaf0', '#ece3d4'
SOFA, STEEL, GREEN, ORANGE, CLAY = '#4467c4', '#c3c8cf', '#6d8a62', '#ff7a35', '#d59a78'
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
rgb = lambda h: tuple(lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
def shade(h, k): return '#' + ''.join('%02x' % max(0, min(255, round(int(h[i:i + 2], 16) * k))) for i in (1, 3, 5))

OBJ = []      # (blender object, colour, delay 0..1, pivot in mm, mode, how fine its light must be)
FIN = 1.
def add(me, col, delay, piv=None, mode=0, smooth=False):
    o = bpy.data.objects.new('o', me); S.collection.objects.link(o)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    bb = np.array([v.co for v in me.vertices]) * 1000
    lo, hi = bb.min(0), bb.max(0)
    OBJ.append([o, col, delay, piv or [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]], mode, FIN]); return o

def mesh(bm):
    me = bpy.data.meshes.new('m'); bm.normal_update(); bm.to_mesh(me); bm.free(); return me

def box(x0, x1, y0, y1, z0, z1, col, delay, r=0, seg=2, drop='', rot=0, **k):
    """drop: faces nobody sees, among x X y Y z Z (small letter: the low side)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=((x1 - x0) / 1e3, (y1 - y0) / 1e3, (z1 - z0) / 1e3), verts=bm.verts)
    bm.normal_update()
    kill = [f for f in bm.faces if any(f.normal['xyz'.index(c.lower())] * (1 if c.isupper() else -1) > .9 for c in drop)]
    if r: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r / 1e3, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    if drop and r:
        bm.normal_update(); d = [(1 if c.isupper() else -1, 'xyz'.index(c.lower())) for c in drop]
        half = [(x1 - x0) / 2e3, (y1 - y0) / 2e3, (z1 - z0) / 2e3]
        kill = [f for f in bm.faces if any(f.normal[a] * s > .99 and abs(f.calc_center_median()[a] * s - half[a]) < 1e-5 for s, a in d)]
    if drop: bmesh.ops.delete(bm, geom=kill, context='FACES')
    if rot: bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.radians(rot), 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2e3, (y0 + y1) / 2e3, (z0 + z1) / 2e3), verts=bm.verts)
    return add(mesh(bm), col, delay, smooth=bool(r) and seg > 2, **k)

def rond(p, k=5):      # a thrown pot: the same profile, with no corner
    q = [p[0]] + p + [p[-1]]; o = []
    for i in range(len(p) - 1):
        for j in range(k): t = j / k; o.append(tuple(max(0, .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for a, b, c, d in zip(*q[i:i + 4])))
    return o + [p[-1]]
def lathe(x, y, prof, col, delay, n=40, z=0, **k):
    bm = bmesh.new(); rings = []
    for r, h in prof:
        rings.append([bm.verts.new(((x + r * math.cos(2 * math.pi * i / n)) / 1e3, (y + r * math.sin(2 * math.pi * i / n)) / 1e3, (z + h) / 1e3)) for i in range(n)] if r > 0 else [bm.verts.new((x / 1e3, y / 1e3, (z + h) / 1e3))])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            q = [a[i % len(a)], a[(i + 1) % len(a)], b[(i + 1) % len(b)], b[i % len(b)]]; u = []
            for v in q:
                if v not in u: u.append(v)
            if len(u) > 2: bm.faces.new(u)
    o = add(mesh(bm), col, delay, smooth=True, **k)
    m = o.modifiers.new('e', 'EDGE_SPLIT'); m.split_angle = math.radians(38); return o

def tube(pts, r, col, delay, n=12, **k):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r / 1e3; c.bevel_resolution = max(1, n // 4 - 1); c.use_fill_caps = True; c.resolution_u = 6
    s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.order_u = min(4, len(pts)); s.use_endpoint_u = True
    for p, q in zip(s.points, pts): p.co = (q[0] / 1e3, q[1] / 1e3, q[2] / 1e3, 1)
    o = bpy.data.objects.new('t', c); S.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    return add(me, col, delay, smooth=True, **k)

def pillow(cx, cy, cz, w, d, h, col, delay, rx=0, ry=0, rz=0, p=.42, n=18, creux=0, **k):
    """a cushion: a flat grid blown up, thin at its seams"""
    bm = bmesh.new(); V = {}
    for s in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = 2 * i / n - 1, 2 * j / n - 1; bord = abs(u) == 1 or abs(v) == 1
                if s < 0 and bord: V[s, i, j] = V[1, i, j]; continue
                e = ((1 - abs(u) ** 2.6) * (1 - abs(v) ** 2.6)) ** p; pinch = 1 - .06 * (u * u) * (v * v) * 4 * .5
                c = 1 - creux * math.exp(-((u) ** 2 + (v) ** 2) * 3) if s > 0 else 1
                V[s, i, j] = bm.verts.new((u * w / 2e3 * pinch, v * d / 2e3 * pinch, s * e * c * h / 2e3))
    for s in (1, -1):
        for i in range(n):
            for j in range(n):
                q = [V[s, i, j], V[s, i + 1, j], V[s, i + 1, j + 1], V[s, i, j + 1]]; bm.faces.new(q if s > 0 else q[::-1])
    bmesh.ops.transform(bm, matrix=Matrix.Translation((cx / 1e3, cy / 1e3, cz / 1e3)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X'), verts=bm.verts)
    return add(mesh(bm), col, delay, smooth=True, **k)

# ---------- the room: x -3200 to 2900, y -1400 to 1900 ----------
X0, X1, Y0, Y1, HM, EP = -3200, 2900, -1400, 1900, 2600, 120
FEN = (-1350, 450, 350, 2150)
# floor: planks, each one an object (they lay themselves out from Nano), over a dark slab
larg, y, i = 165, Y0, 0
while y < Y1 - 1:
    x = X0 - rnd.choice([0, 350, 700, 1050])
    while x < X1:
        l = rnd.choice([1250, 1450, 1650, 1850]); a, b = max(x, X0), min(x + l, X1); x += l
        if b - a < 60: continue
        me = bpy.data.meshes.new('l'); e = 1.1
        me.from_pydata([((a + e) / 1e3, (y + e) / 1e3, 0), ((b - e) / 1e3, (y + e) / 1e3, 0), ((b - e) / 1e3, (y + larg - e) / 1e3, 0), ((a + e) / 1e3, (y + larg - e) / 1e3, 0)], [], [(0, 1, 2, 3)])
        d = math.hypot((a + b) / 2 * .9, y + larg / 2) / 3600
        t = rnd.uniform(-1, 1); c = '#%02x%02x%02x' % (int(214 + 9 * t), int(180 + 10 * t + 3 * rnd.uniform(-1, 1)), int(138 + 11 * t))
        add(me, c, .02 + .34 * d, piv=[(a + b) / 2, y + larg / 2, 0], mode=1)
    y += larg; i += 1
FIN = .08; box(X0 - EP, X1, Y0, Y1 + EP, -110, -4, '#e9e4db', .3, mode=1, piv=[0, 0, 0], drop='zYx'); FIN = 1.

# walls, with what is seen of their thickness
a, b, c, d = FEN
mur = dict(mode=2)
for q in [(X0, a, 0, HM), (b, X1, 0, HM), (a, b, 0, c), (a, b, d, HM)]:
    box(q[0], q[1], Y1, Y1 + EP, q[2], q[3], WALL, .26, drop='Yz' + ('x' if q[0] == X0 or q[0] == b and q[2] else '') + ('Z' if q[3] == c else ''), piv=[0, Y1, 0], **mur)
box(X0 - EP, X0, Y0, Y1 + EP, 0, HM, BLUEW, .3, drop='xYz', piv=[X0, 0, 0], **mur)
box(X0, a - 0, Y1 - 14, Y1, 0, 90, WHITE, .4, r=3, drop='Yzx', **mur); box(b, 1300, Y1 - 14, Y1, 0, 90, WHITE, .4, r=3, drop='Yz', **mur); box(a, b, Y1 - 14, Y1, 0, 90, WHITE, .4, r=3, drop='Yz', **mur)
box(X0, X0 + 14, Y0, Y1, 0, 90, WHITE, .4, r=3, drop='xz', **mur)
# window: two leaves, oak
W = dict(mode=2, piv=[0, Y1, 0]); f = 42
box(a - 0, b + 0, Y1 + 10, Y1 + 80, c - 20, c + f, OAK, .36, r=5, **W); box(a, b, Y1 + 10, Y1 + 80, d - f, d, OAK, .36, r=5, **W)
for x, l in [(a, f), (b - f, f), (-450 - 35, 70)]: box(x, x + l, Y1 + 10, Y1 + 80, c + f, d - f, OAK, .36, r=5, **W)
box(a - 60, b + 60, Y1 - 55, Y1 + 30, c - 28, c, OAK, .38, r=6, **W)
# curtains, pleated linen, and their rail
def rideau(x0, x1, delay):
    bm = bmesh.new(); n, m = 90, 10; G = []
    for i in range(n + 1):
        u = i / n; row = []
        for j in range(m + 1):
            v = j / m; amp = 15 + 7 * v; ph = u * 2 * math.pi * 5 + .5 * math.sin(v * 3 + x0)
            row.append(bm.verts.new(((lerp(x0, x1, u) + 4 * math.sin(ph * 2)) / 1e3, (Y1 - 70 + amp * math.sin(ph)) / 1e3, (2330 - v * 2318) / 1e3)))
        G.append(row)
    for i in range(n):
        for j in range(m): bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
    return add(mesh(bm), '#f3ece0', delay, smooth=True, mode=3, piv=[(x0 + x1) / 2, Y1 - 70, 2330])
lerp = lambda a, b, t: a + (b - a) * t
FIN = .5; rideau(-1640, -1330, .55); rideau(470, 760, .57); FIN = 1.
tube([(-1720, Y1 - 70, 2340), (-450, Y1 - 70, 2340), (820, Y1 - 70, 2340)], 11, OAK, .5, n=8)

# rug
def tapis(cx, cy, l, p, r, z, col, delay, k=12):
    bm = bmesh.new(); P = []
    for sx, sy, a0 in [(1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)]:
        for i in range(k + 1): t = math.radians(a0 + 90 * i / k); P.append((cx + sx * (l / 2 - r) + r * math.cos(t), cy + sy * (p / 2 - r) + r * math.sin(t)))
    h = [bm.verts.new((x / 1e3, y / 1e3, z / 1e3)) for x, y in P]; bas = [bm.verts.new((x / 1e3, y / 1e3, 0)) for x, y in P]; bm.faces.new(h)
    for i in range(len(P)): bm.faces.new((bas[i], bas[(i + 1) % len(P)], h[(i + 1) % len(P)], h[i]))
    return add(mesh(bm), col, delay, mode=1, piv=[cx, cy, 0])
FIN = .3; tapis(-1250, -120, 2060, 1560, 120, 6, '#e6d9c4', .5); FIN = 1.; tapis(-1250, -120, 1980, 1480, 90, 7.5, '#f0e8da', .5)

# sofa, against the left wall, looking to the right
sx, D = X0 + 40, .52
box(sx, sx + 880, -700, 1160, 110, 290, SOFA, D, r=36, seg=4, drop='z'); box(sx + 4, sx + 210, -676, 1136, 250, 760, SOFA, D + .02, r=60, seg=5, drop='z')
for y0 in (-700, 1000): box(sx, sx + 880, y0, y0 + 160, 250, 590, SOFA, D + .03, r=58, seg=5, drop='z')
for j, y0 in enumerate((-530, 235)):
    pillow(sx + 560, y0 + 380, 375, 660, 770, 215, SOFA, D + .05, p=.24, creux=.05); pillow(sx + 250, y0 + 380, 640, 470, 740, 230, SOFA, D + .07, ry=78, p=.3)
pillow(sx + 390, -330, 610, 400, 400, 170, ORANGE, D + .1, ry=68, rz=-14); pillow(sx + 400, 740, 600, 400, 400, 170, CREAM, D + .11, ry=66, rz=12)
for x in (sx + 90, sx + 790):
    for y0 in (-610, 1070): lathe(x, y0, [(0, 0), (16, 0), (24, 112)], OAK, D, n=14)
# a throw over the arm, a book left open on the seat
def plaid(delay):
    bm = bmesh.new(); n, m = 44, 16; G = []
    path = [(sx + 470, -742, 300), (sx + 470, -736, 470), (sx + 470, -716, 585), (sx + 470, -620, 602), (sx + 470, -535, 590), (sx + 470, -505, 520), (sx + 470, -500, 440)]
    L = [0]
    for p, q in zip(path, path[1:]): L.append(L[-1] + math.dist(p, q))
    for i in range(n + 1):
        s = L[-1] * i / n; k = max(j for j in range(len(L)) if L[j] <= s); k = min(k, len(path) - 2); t = (s - L[k]) / (L[k + 1] - L[k]); p = [lerp(path[k][c], path[k + 1][c], t) for c in range(3)]
        G.append([bm.verts.new(((p[0] + (j / m - .5) * 420 + 6 * math.sin(i * .5 + j)) / 1e3, (p[1] - (3 + 4 * math.sin(j * 1.3 + i * .12)) * (1 if i < n / 2 else -1) * (0 if 14 < i < 30 else 1)) / 1e3, (p[2] + 7 + 3 * math.sin(j * .9 + i * .2)) / 1e3)) for j in range(m + 1)])
    for i in range(n):
        for j in range(m): bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
    return add(mesh(bm), '#f2e3cc', delay, smooth=True)
plaid(D + .13)
# the picture on the wall: Nano's own ring
fx = X0
box(fx, fx + 26, -190, 650, 1180, 2020, OAK, .66, r=4, drop='x'); box(fx + 20, fx + 28, -168, 628, 1202, 1998, '#fbf7f0', .66, drop='x')
def anneau(cy, cz, R, r, col, delay, x):
    bm = bmesh.new(); n = 64; A = [[bm.verts.new((x / 1e3, (cy + q * math.cos(2 * math.pi * i / n)) / 1e3, (cz + q * math.sin(2 * math.pi * i / n)) / 1e3)) for i in range(n)] for q in (R, r) if q] + ([[bm.verts.new((x / 1e3, cy / 1e3, cz / 1e3))]] if not r else [])
    for i in range(n):
        q = [A[0][i], A[0][(i + 1) % n], A[1][(i + 1) % len(A[1])], A[1][i % len(A[1])]]; u = []
        for v in q:
            if v not in u: u.append(v)
        bm.faces.new(u)
    return add(mesh(bm), col, delay, piv=[x, 230, 1180])
anneau(200, 1590, 240, 166, '#1f5bff', .67, fx + 29); anneau(455, 1405, 42, 0, ORANGE, .68, fx + 29.5)

# floor lamp, behind the sofa
lx, ly = -2760, 1590
lathe(lx, ly, [(0, 0), (150, 0), (150, 14), (12, 20), (9, 24), (9, 1480), (0, 1482)], '#efece6', .6, n=36)
lathe(lx, ly, [(205, 1330), (207, 1332), (150, 1560), (30, 1580), (28, 1576), (146, 1554), (203, 1332), (205, 1330)], '#fbf8f2', .62, n=44, piv=[lx, ly, 1450])
# side table and books
lathe(-2700, 1235 + 40, [(0, 0), (120, 0), (120, 12), (16, 18), (16, 440), (190, 446), (190, 466), (0, 466)], WHITE, .6, n=44)
for k, (w, c0, r0) in enumerate([(190, '#e8c9a8', 8), (175, '#3f62c4', -6), (160, '#f4efe6', 14)]): box(-2700 - w / 2, -2700 + w / 2, 1275 - 70, 1275 + 70, 466 + k * 24, 466 + k * 24 + 23, c0, .7 + .01 * k, r=2, rot=r0)

# round table, pedestal, two chairs
tx, ty = 1650, -250; T = .6
lathe(tx, ty, [(0, 690), (470, 690), (494, 700), (500, 710), (494, 720), (0, 720)], OAK, T + .02, n=72, piv=[tx, ty, 0])
lathe(tx, ty, [(0, 0), (240, 0), (240, 14), (70, 34), (46, 90), (40, 360), (52, 640), (120, 688), (0, 690)], WHITE, T, n=48)
def chaise(cx, cy, a, delay):
    n0 = len(OBJ)
    box(-205, 205, -200, 200, 432, 456, OAK, delay, r=11, seg=3)
    for x, y0 in [(-170, -165), (170, -165), (-180, 165), (180, 165)]: lathe(x, y0, [(0, 0), (11, 0), (16, 434)], OAK, delay, n=12)
    for x in (-180, 180): tube([(x, 178, 440), (x, 196, 620), (x * .98, 218, 800)], 12, OAK, delay)
    tube([(-178, 214, 780), (-90, 246, 790), (90, 246, 790), (178, 214, 780)], 26, OAK, delay, n=16)
    M = Matrix.Translation((cx / 1e3, cy / 1e3, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z')
    for r in OBJ[n0:]: r[0].data.transform(M); r[3] = [cx, cy, 0]
chaise(2130, -640, -128, T + .06); chaise(2080, 230, -42, T + .1)
# a vase and its branches
vx, vy = 1770, -170
lathe(vx, vy, [(0, 720)] + rond([(38, 720), (62, 762), (57, 822), (26, 866), (21, 892), (27, 906)]) + [(21, 904), (18, 870), (0, 860)], CLAY, T + .14, n=36, piv=[vx, vy, 720])
def feuille(p, dirv, l, w, col, delay, piv, pli=.35):
    dirv = Vector(dirv).normalized(); side = dirv.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > .1 else Vector((1, 0, 0)); up = side.cross(dirv)
    bm = bmesh.new(); n = 7; A = []
    for i in range(n + 1):
        u = i / n; q = Vector(p) + dirv * l * u - up * (pli * l * u * u); e = w * math.sin(math.pi * u ** .8) * .5
        A.append([bm.verts.new((q + side * e * s + up * abs(s) * e * .25) / 1e3) for s in (-1, 0, 1)])
    for i in range(n):
        for j in range(2):
            try: bm.faces.new((A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return add(mesh(bm), col, delay, smooth=True, piv=piv)
for k, (dx, dy, h) in enumerate([(120, 60, 330), (-90, 110, 380), (30, -90, 290)]):
    p1 = (vx + dx, vy + dy, 900 + h); tube([(vx, vy, 800), (vx + dx * .25, vy + dy * .25, 960), (vx + dx * .6, vy + dy * .6, 900 + h * .6), p1], 2.6, '#8a7a5a', T + .15, n=8, piv=[vx, vy, 720])
    for q in range(5):
        t = .4 + .15 * q; a0 = q * 2.4 + k; b0 = [vx + dx * t * .95, vy + dy * t * .95, 900 + h * t]
        feuille(b0, (math.cos(a0), math.sin(a0), .55), 78, 34, GREEN if q % 2 else '#7f9a70', T + .16, [vx, vy, 720])

# the plant
px, py = 960, 1650
lathe(px, py, [(0, 0), (118, 0), (150, 250), (152, 262), (140, 262), (136, 240), (0, 236)], '#e9e2d6', .64, n=44)
for k in range(5):
    a0 = k * 1.26 + .4; h = 760 + 150 * k; r = 90 + 34 * (k % 3); top = (px + r * math.cos(a0), py - 30 + r * math.sin(a0) * .55, h)
    tube([(px + 12 * math.cos(a0), py + 12 * math.sin(a0), 230), (px + r * .3 * math.cos(a0), py + r * .2 * math.sin(a0), h * .55), top], 5, '#7a6a48', .67, n=8, piv=[px, py, 240])
    for q in range(5):
        t = .5 + .125 * q; b0 = (lerp(px, top[0], t), lerp(py, top[1], t), lerp(230, h, t)); a1 = a0 + q * 2.3
        feuille(b0, (math.cos(a1), math.sin(a1) * .6 - .18, .5 + .1 * q), 235 - 14 * q, 128 - 8 * q, ['#557a50', '#63885a', '#4c6f49'][q % 3], .68 + .012 * q, [px, py, 240])

# kitchen, along the back wall
kx0, kx1, K = 1300, X1, .62
box(kx0 + 10, kx1, 1370, Y1, 0, 80, '#cfc8bc', K, drop='zYXZ'); box(kx0, kx1, 1335, Y1, 80, 868, '#f0ebe1', K, drop='YZXz')
for k in range(4): box(kx0 + 4 + k * 400, kx0 + 400 + k * 400 - 3, 1312, 1336, 84, 836, '#f7f3ea', K + .03 + .015 * k, r=4, drop='Y')
ev = (2130, 2530, 1420, 1760)      # the sink
top = dict(r=5, drop='Y')
for q in [(kx0 - 14, ev[0], 1294, Y1), (ev[1], kx1, 1294, Y1)]: box(q[0], q[1], q[2], q[3], 868, 900, OAK, K + .1, piv=[2100, 1600, 868], r=5, drop='Yz')
box(ev[0], ev[1], 1294, ev[2], 868, 900, OAK, K + .1, piv=[2100, 1600, 868], drop='xXYz'); box(ev[0], ev[1], ev[3], Y1, 868, 900, OAK, K + .1, piv=[2100, 1600, 868], drop='xXYz')
def cuve():
    bm = bmesh.new(); x0, x1, y0, y1 = [v / 1e3 for v in ev]; V = lambda x, y, z: bm.verts.new((x, y, z)); r = .02
    A = [V(x0, y0, .9), V(x1, y0, .9), V(x1, y1, .9), V(x0, y1, .9)]; B = [V(x0 + r, y0 + r, .75), V(x1 - r, y0 + r, .75), V(x1 - r, y1 - r, .75), V(x0 + r, y1 - r, .75)]
    bm.faces.new(B)
    for i in range(4): bm.faces.new((A[i], B[i], B[(i + 1) % 4], A[(i + 1) % 4])[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.faces[0].normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return add(mesh(bm), STEEL, K + .1, piv=[2100, 1600, 868])
cuve()
tube([(2330, 1815, 900), (2330, 1815, 1120), (2330, 1812, 1230), (2330, 1700, 1250), (2330, 1630, 1190), (2330, 1628, 1150)], 13, STEEL, K + .14, n=16, piv=[2330, 1815, 900]); lathe(2330, 1815, [(0, 900), (27, 900), (27, 912), (14, 918)], STEEL, K + .14, n=24, piv=[2330, 1815, 900])
# the breakfast things already put away: a stack of plates, a bowl, on a cloth
box(1560, 2010, 1400, 1680, 900, 903, '#dfe6f4', K + .16, r=1, drop='z')
for k in range(3): lathe(1655, 1590, [(0, 903 + 9 * k), (62, 903 + 9 * k), (106, 916 + 9 * k), (108, 919 + 9 * k), (100, 917 + 9 * k), (60, 909 + 9 * k), (0, 908 + 9 * k)], WHITE, K + .18 + .01 * k, n=44, piv=[1655, 1590, 903])
lathe(1655, 1590, [(0, 930), (34, 930), (60, 958), (70, 986), (66, 986), (56, 960), (0, 938)], '#86a3dd', K + .21, n=44, piv=[1655, 1590, 903])
# shelf and what stands on it
box(1480, 2760, 1700, Y1, 1480, 1510, OAK, K + .12, r=4, drop='Y')
et = 1510
for x, prof, c0 in [(1580, [(0, 0)] + rond([(47, 0), (52, 12), (52, 122), (42, 148), (40, 168)]) + [(34, 170), (0, 170)], '#e9dfcf'), (1705, [(0, 0)] + rond([(39, 0), (44, 10), (44, 86), (35, 107), (31, 112)]) + [(0, 112)], '#86a3dd'), (2250, [(0, 0)] + rond([(30, 0), (58, 28), (74, 84)]) + rond([(70, 84), (54, 34), (0, 12)]), WHITE), (2430, [(0, 0)] + rond([(50, 0), (66, 58), (42, 146), (18, 190), (20, 214)]) + [(14, 212), (0, 180)], CLAY)]:
    lathe(x, 1795, prof, c0, K + .2, n=36, z=et, piv=[x, 1795, et])
for k, (w, h, c0) in enumerate([(34, 215, '#3f62c4'), (26, 190, '#f4efe6'), (40, 230, '#e2a276'), (30, 200, '#d8dee9'), (24, 210, '#f0e4cf')]): x = 1880 + sum([34, 26, 40, 30, 24][:k]) + k * 2; box(x, x + w, 1730, 1880, et, et + h, c0, K + .2 + .01 * k, r=2, drop='z')
lathe(2620, 1795, [(0, 0), (52, 0), (62, 92), (56, 92), (0, 84)], WHITE, K + .2, n=32, z=et, piv=[2620, 1795, et])
for q in range(9): a1 = q * 2.4; feuille((2620, 1795, et + 84), (math.cos(a1), math.sin(a1) - .2, .9 + .1 * (q % 3)), 130 + 12 * (q % 3), 40, GREEN if q % 2 else '#7f9a70', K + .22, [2620, 1795, et])

# the toy basket. Its place is the one Nano reaches while folded, see accueil.js
bx, by = -1822, -80
lathe(bx, by, [(0, 0), (128, 0), (150, 30), (166, 214), (172, 224), (166, 230), (158, 222), (142, 36), (0, 12)], '#cfa877', .62, n=48)

# ---------- one mesh ----------
dg = bpy.context.evaluated_depsgraph_get()
ALL = []
for o, col, delay, piv, mode, fin in OBJ:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
    n = len(me.vertices); c = me.attributes.new('coul', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.tile([*rgb(col), 1], n).astype('f4'))
    p = me.attributes.new('piv', 'FLOAT_VECTOR', 'POINT'); p.data.foreach_set('vector', np.tile(piv, n).astype('f4'))
    d = me.attributes.new('del', 'FLOAT_VECTOR', 'POINT'); d.data.foreach_set('vector', np.tile([delay, mode, fin], n).astype('f4'))
    q = bpy.data.objects.new('p', me); S.collection.objects.link(q); ALL.append(q); bpy.data.objects.remove(o)
for q in ALL: q.select_set(True)
bpy.context.view_layer.objects.active = ALL[0]; bpy.ops.object.join(); M = bpy.context.view_layer.objects.active; M.name = 'maison'
print('objects', len(ALL), 'vertices', len(M.data.vertices), 'faces', len(M.data.polygons))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0018, area_weight=0, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
me = M.data; uvl = me.uv_layers.active.data; q = np.empty(len(me.loops) * 2, 'f4'); uvl.foreach_get('uv', q); v = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', v); f = np.empty(len(me.vertices) * 3, 'f4'); me.attributes['del'].data.foreach_get('vector', f)
uvl.foreach_set('uv', (q.reshape(-1, 2) * f.reshape(-1, 3)[v, 2:3]).ravel().astype('f4'))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0017, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')

# ---------- export: position (mm, 16 bits), normal, light UV, colour, pivot, delay and mode ----------
me = M.data; me.calc_loop_triangles(); nl = len(me.loops)
co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) * 1000
vi = np.empty(nl, 'i4'); me.loops.foreach_get('vertex_index', vi)
# the window frame goes 12 mm into the wall all around: no slit of sky. Moved here, after the UVs, so that the light maps stay good
k = (co[:, 1] > Y1 + 9) & (co[:, 1] < Y1 + 81) & (co[:, 0] > FEN[0] - 1) & (co[:, 0] < FEN[1] + 1); co[k & (co[:, 2] > FEN[3] - 6), 2] += 12; co[k & (co[:, 0] < FEN[0] + 6), 0] -= 12; co[k & (co[:, 0] > FEN[1] - 6), 0] += 12
no = np.array([n.vector for n in me.corner_normals], 'f4'); uv = np.empty(nl * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
def att(n, k, w): a = np.empty(len(me.vertices) * w, 'f4'); me.attributes[n].data.foreach_get(k, a); return a.reshape(-1, w)
cl, pv, dl = att('coul', 'color', 4)[:, :3], att('piv', 'vector', 3), att('del', 'vector', 3)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
R = np.hstack([np.round(co[vi] * 4), np.round(no * 127), np.round(uv * 65535), np.round(srgb(cl[vi]) * 255), np.round(pv[vi]), np.round(dl[vi][:, :2] * [1000, 1])]).astype('i4')
U, inv = np.unique(R, axis=0, return_inverse=True); inv = inv.ravel()
tri = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('loops', tri); ix = inv[tri]
assert len(U) < 65536, len(U)
nv = len(U); head = json.dumps({'nv': nv, 'ni': len(ix)}).encode(); head += b' ' * (-len(head) % 4)
with open(f'{OUT}/maison.bin', 'wb') as f:
    f.write(struct.pack('<I', len(head)) + head)
    for a, t in [(np.hstack([U[:, 0:3], U[:, 13:14] * 0]), '<i2'), (U[:, 6:8], '<u2'), (np.hstack([U[:, 11:14], U[:, 14:15]]), '<i2'), (np.hstack([U[:, 3:6], U[:, 15:16]]), 'i1'), (np.hstack([U[:, 8:11], U[:, 10:11] * 0]), 'u1'), (ix.reshape(-1, 1), '<u2')]:
        f.write(a.astype(t).tobytes())
print('maison.bin', nv, 'vertices', len(ix) // 3, 'triangles', os.path.getsize(f'{OUT}/maison.bin') // 1024, 'KB')

# ---------- light ----------
mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear()
bs, at, oo = nt.nodes.new('ShaderNodeBsdfDiffuse'), nt.nodes.new('ShaderNodeAttribute'), nt.nodes.new('ShaderNodeOutputMaterial'); at.attribute_name = 'coul'; nt.links.new(at.outputs['Color'], bs.inputs['Color']); nt.links.new(bs.outputs[0], oo.inputs[0])
me.materials.clear(); me.materials.append(mt); me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), 'i4'))
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
for t in ('METAL', 'OPTIX', 'CUDA'):
    try: pr.compute_device_type = t; pr.get_devices(); [setattr(d, 'use', d.type == t) for d in pr.devices]; S.cycles.device = 'GPU'; break
    except TypeError: pass
world = bpy.data.worlds.new('w'); S.world = world; world.use_nodes = True; fond = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND'); fond.inputs[0].default_value = (1, 1, 1, 1)
# what the sun does not go through although nobody sees it: a ceiling, a wall on the right
def cache(v, f): m = bpy.data.meshes.new('c'); m.from_pydata([[c / 1e3 for c in p] for p in v], [], f); m.materials.append(blanc); o = bpy.data.objects.new('c', m); S.collection.objects.link(o); return o
blanc = bpy.data.materials.new('b'); blanc.use_nodes = True
plafond = cache([(X0 - EP, Y0, HM), (X1, Y0, HM), (X1, Y1 + EP, HM), (X0 - EP, Y1 + EP, HM), (X1, Y0, 0), (X1, Y1 + EP, 0)], [(0, 1, 2, 3), (1, 4, 5, 2)])
sun = bpy.data.lights.new('s', 'SUN'); sun.angle = math.radians(1.5); so = bpy.data.objects.new('s', sun); S.collection.objects.link(so)
lamp = bpy.data.lights.new('l', 'POINT'); lamp.shadow_soft_size = .06; lo = bpy.data.objects.new('l', lamp); lo.location = (lx / 1e3, ly / 1e3, 1.44); S.collection.objects.link(lo)
# azimuth and height of the sun at 8, 11, 15 and 19 h: the same as SOLEILS in accueil.js
SOLEILS = [(135, 25), (103, 44), (74, 35), (60, 13)]
def etat(sky=0, soleil=None, lampe=0):
    fond.inputs[1].default_value = sky; so.hide_render = soleil is None; plafond.hide_render = soleil is None and not lampe; lo.hide_render = not lampe; sun.energy = math.pi; lamp.energy = lampe
    if soleil is not None: a, e = map(math.radians, SOLEILS[soleil]); so.rotation_euler = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()

if VUE:
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; cd.sensor_width = 36; cd.lens = 50; cd.clip_end = 100
    S.render.resolution_x, S.render.resolution_y = 1280, 720; S.cycles.samples = 96; S.cycles.use_denoising = True; S.view_settings.view_transform = 'AgX'; S.render.film_transparent = True
    for n, pos, vers, l, e in [('large', (1.2, -9.5, 3.4), (-.1, .2, .95), 46, dict(sky=.55, soleil=0)), ('cuisine', (.1, -3.4, 1.6), (1.7, .6, .85), 32, dict(sky=.55, soleil=0)), ('salon', (.9, -3.6, 1.7), (-1.6, .6, .7), 30, dict(sky=.5, soleil=2)), ('nuit', (1.2, -9.5, 3.4), (-.1, .2, .95), 46, dict(sky=.03, lampe=60))]:
        etat(**e); sun.energy = 9; cam.location = pos; cam.rotation_euler = (Vector(vers) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = l
        S.render.filepath = f'{OUT}/vue-{n}.png'; bpy.ops.render.render(write_still=True)

if BAKE:
    from PIL import Image
    N = 1536; img = bpy.data.images.new('cuit', N, N, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img; nt.nodes.active = tn
    bpy.ops.object.select_all(action='DESELECT'); M.select_set(True); bpy.context.view_layer.objects.active = M; S.render.bake.margin = 6; S.render.bake.use_clear = True
    S.cycles.use_denoising = False; S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 6
    # what each map is worth at 255 (the page multiplies by it): stored as a square root, so the dark parts keep their detail
    for n, e, f, smp, ech, cote in [('ciel', dict(sky=1), {'DIRECT', 'INDIRECT'}, 700, 1.25, 1536), *[(f'soleil{i}', dict(soleil=i), {'INDIRECT'}, 900, .5, 1024) for i in range(4)], ('lampe', dict(lampe=10), {'DIRECT', 'INDIRECT'}, 700, 1., 1024)]:
        etat(**e); S.cycles.samples = smp; bpy.ops.object.bake(type='DIFFUSE', pass_filter=f)
        a = np.empty(N * N * 4, 'f4'); img.pixels.foreach_get(a); a = a.reshape(N, N, 4)[::-1, :, :3]; np.save(f'{OUT}/{n}.npy', a.astype('f2'))
        print(n, 'max', a.max().round(2), 'p99', np.percentile(a, 99).round(3), 'mean', a.mean().round(3), flush=True)
