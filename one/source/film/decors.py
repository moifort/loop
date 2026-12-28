"""The opening film: the five things One carries, and the white rooms that stand around it, one at a time.

    python decors.py out/            # film.bin
    python decors.py out/ --vue      # and a picture of each

Needs Python 3.13 with `bpy` (Blender 5.3 as a module) and numpy. In mm: x where One is heading, y away from the visitor, z up. In each set, 0 is where One is
halfway through its shot (in the kitchen: where it stops). One rolls along y = 0 and its arm works on the visitor's side: nothing stands between y = -900 and 300.
"""
import gzip, json, math, os, random, struct, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); VUE = '--vue' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; rnd = random.Random(4)
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
rgb = lambda h: tuple(lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
lerp = lambda a, b, t: a + (b - a) * t
W, W1, W2, W3, W4 = '#f5f4f1', '#eae9e6', '#dddcd9', '#cbcac8', '#8f8f90'      # the letters' white, and its shades
OBJ = []      # [blender object, colour, delay in s, pivot in mm]
def add(me, col, delay=0, piv=None, smooth=False):
    o = bpy.data.objects.new('o', me); S.collection.objects.link(o)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    OBJ.append([o, col, delay, piv or (0, 0, 0)]); return o
def groupe(n0, M=None, piv=None, d=None):      # the pieces made since n0 move, and come in, as one
    for r in OBJ[n0:]:
        if M is not None: r[0].data.transform(M)
        if piv: r[3] = tuple(piv)
        if d is not None: r[2] = d
def pose(x, y, z=0, a=0, k=1): return Matrix.Translation((x / 1e3, y / 1e3, z / 1e3)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Scale(k, 4)
def tourne(o, x, y, z, a, axe): o.data.transform(Matrix.Translation((x / 1e3, y / 1e3, z / 1e3)) @ Matrix.Rotation(math.radians(a), 4, axe)); return o

def mesh(bm):
    me = bpy.data.meshes.new('m'); bm.normal_update(); bm.to_mesh(me); bm.free(); return me

def box(x0, x1, y0, y1, z0, z1, col, delay=0, r=0, seg=2, drop='', rot=0, **k):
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
def lathe(x, y, prof, col, delay=0, n=40, z=0, **k):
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

def tube(pts, r, col, delay=0, n=12, **k):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r / 1e3; c.bevel_resolution = max(1, n // 4 - 1); c.use_fill_caps = True; c.resolution_u = 6
    s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.order_u = min(4, len(pts)); s.use_endpoint_u = True
    for p, q in zip(s.points, pts): p.co = (q[0] / 1e3, q[1] / 1e3, q[2] / 1e3, 1)
    o = bpy.data.objects.new('t', c); S.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    return add(me, col, delay, smooth=True, **k)

def pillow(cx, cy, cz, w, d, h, col, delay=0, rx=0, ry=0, rz=0, p=.42, n=18, creux=0, **k):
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

# ---------- what One carries. 0 is where its fingers close, z up ----------
OR, CR = '#ff5a14', '#fff1e2'
def peint(me, f):      # a colour for each corner
    a = me.color_attributes.new('peint', 'FLOAT_COLOR', 'CORNER')
    for p in me.polygons:
        c = (*rgb(f(p.center * 1000, p.normal)), 1)
        for l in p.loop_indices: a.data[l].color = c
def balle(R=34):
    prof = [(R * math.sin(a), -R * math.cos(a)) for a in sorted({*[math.pi * i / 30 for i in range(31)], math.radians(72), math.radians(108), math.radians(72) - .012, math.radians(108) + .012})]
    o = lathe(0, 0, prof, OR, 0, n=56); peint(o.data, lambda c, nn: CR if abs(c.z) < R * math.cos(math.radians(72)) else OR); o.data.transform(Matrix.Rotation(math.radians(58), 4, 'X')); return [o]
def chaussure(fin=1):
    """a small sneaker, toe towards +x, held around the ankle"""
    n, m, P = (26, 9, []) if fin else (14, 5, [])
    L0, L1 = -62, 128      # heel and toe
    larg = lambda s: 31 * (1 - .10 * math.exp(-((s - .3) / .16) ** 2)) * (1 + .13 * math.exp(-((s - .7) / .2) ** 2)) * max(0, 1 - max(0, (s - .74) / .26) ** 2.6) ** .5 * max(0, 1 - max(0, (.12 - s) / .12) ** 2.4) ** .5
    haut = lambda s: 26 + 46 * (1 - sm01((s - .3) / .42)) + 8 * math.exp(-((s - .02) / .1) ** 2) - 9 * max(0, (s - .82) / .18) ** 2
    ouv = lambda s: sm01((.62 - s) / .16) * (1 if s < .62 else 0)      # how open the top is
    bm = bmesh.new(); G = []
    for i in range(n + 1):
        s = .004 + .992 * i / n; w, h, o = larg(s), haut(s), ouv(s); row = []
        for j in range(2 * m + 1):
            t = (j - m) / m; lim = 1 - .43 * o; a = t * lim * math.pi / 2; e = .72      # t: -1 and 1 at the top on each side, going down to the sole and up: two walls
            row.append((s, t, w, h, o))
        G.append(row)
    def coupe(s, t):      # t from -1 (right side, at the sole) over the top to 1
        w, h, o = larg(s), haut(s), ouv(s); lim = 1 - .36 * o; u = (1 - abs(t)) * lim; a = u * math.pi / 2
        y = w * math.cos(a) ** .62 * (1 - .06 * math.sin(a)); z = h * math.sin(a) ** .8
        return (lerp(L0, L1, s), math.copysign(y, t) if t else 0, z - 44)
    V = [[None] * (2 * m + 2) for _ in range(n + 1)]
    for i in range(n + 1):
        s = .004 + .992 * i / n; op = ouv(s) > .02
        for j in range(m + 1):
            t = 1 - j / m
            V[i][j] = bm.verts.new([c / 1e3 for c in coupe(s, t if j < m else 1e-6)])
            V[i][2 * m + 1 - j] = bm.verts.new([c / 1e3 for c in coupe(s, -t if j < m else -1e-6)]) if j < m or op else V[i][m]
    for i in range(n):
        for j in range(2 * m + 1):
            if j == m and (ouv(.004 + .992 * i / n) > .02): continue
            q = []
            for v in (V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]):
                if v not in q: q.append(v)
            if len(q) > 2:
                try: bm.faces.new(q[::-1])
                except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    up = add(mesh(bm), OR, 0, smooth=True); k = up.modifiers.new('s', 'SOLIDIFY'); k.thickness = .0045; k.offset = -1; k = up.modifiers.new('d', 'SUBSURF'); k.levels = fin
    # the sole, all around, a little wider; and the inside
    def semelle(g, z0, z1, col, bev=5):
        N = 44 if fin else 16; bm = bmesh.new(); H = []
        for z, e in [(z0, -bev), (z0 + bev * .3, -bev * .3), (z0 + bev, 0), (z1 - bev, 0), (z1 - bev * .3, -bev * .3), (z1, -bev)]:
            ring = []
            for i in range(2 * N):
                a = 2 * math.pi * i / (2 * N); s = .5 - .5 * math.cos(a) if a <= math.pi else .5 - .5 * math.cos(a); y = (larg(min(.9999, max(.0001, s))) + g + e) * (1 if a <= math.pi else -1); x = lerp(L0 - g - e, L1 + g + e, s)
                ring.append(bm.verts.new((x / 1e3, y / 1e3 if 0 < s < 1 else 0, (z + 5 * max(0, (s - .72) / .28) ** 2) / 1e3)))
            H.append(ring)
        for a, b in zip(H, H[1:]):
            for i in range(2 * N): bm.faces.new((a[i], a[(i + 1) % (2 * N)], b[(i + 1) % (2 * N)], b[i]))
        bm.faces.new(H[0][::-1]); bm.faces.new(H[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = add(mesh(bm), col, 0, smooth=True); k = o.modifiers.new('e', 'EDGE_SPLIT'); k.split_angle = math.radians(50); return o
    L = [up, semelle(3.4, -60, -41, CR, 4), semelle(-3, -42, -38, '#c93f08', 1)]
    # tongue and laces
    bm = bmesh.new(); A = []
    for i in range(9):
        u = i / 8; s = lerp(.68, .34, u); z = haut(s) - 44 - 3 + 15 * u ** 2; w = 13 + 3 * u
        A.append([bm.verts.new((lerp(L0, L1, s) / 1e3, y * w / 1e3, (z - 3.5 * abs(y) ** 2) / 1e3)) for y in (-1, -.5, 0, .5, 1)])
    for i in range(8):
        for j in range(4): bm.faces.new((A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j])[::-1])
    o = add(mesh(bm), CR, 0, smooth=True); k = o.modifiers.new('s', 'SOLIDIFY'); k.thickness = .004; L.append(o)
    for q in range(4):
        s = .63 - .062 * q; x = lerp(L0, L1, s); z = haut(s) - 44; w = 15 + 1.5 * q
        L.append(tube([(x + 3, -w, z - 5), (x, -w * .6, z + 1.5), (x - 2, 0, z + 3.5), (x, w * .6, z + 1.5), (x + 3, w, z - 5)], 2.6, CR, 0, n=8 if fin else 4))
    return L
sm01 = lambda u: (lambda c: c * c * (3 - 2 * c))(max(0, min(1, u)))
def serviette(l=218, R=37, tours=3.1, e=8.6, n=96):
    """a towel, rolled, along x"""
    bm = bmesh.new(); A = []
    r = lambda u: R - e / 2 - (1 - u) * tours * e * 1.06
    for i in range(n + 1):
        u = i / n; a = -tours * 2 * math.pi * (1 - u) + 1.9; q = max(2.2, r(u)); A.append([bm.verts.new((x / 1e3, q * math.cos(a) / 1e3, q * math.sin(a) / 1e3)) for x in np.linspace(-l / 2, l / 2, 15)])
    for i in range(n):
        for j in range(14): bm.faces.new((A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j]))
    me = mesh(bm); o = add(me, OR, 0, smooth=True)
    peint(me, lambda c, nn: CR if 60 < abs(c.x) < 74 else OR)
    k = o.modifiers.new('s', 'SOLIDIFY'); k.thickness = e * .94 / 1e3; k.offset = 0; k = o.modifiers.new('b', 'BEVEL'); k.width = .0026; k.segments = 2; k.limit_method = 'ANGLE'; k.angle_limit = math.radians(60); return [o]
def telecommande(L=196, H=52, E=21):
    """a remote control, held by its lower end, its keys towards the visitor"""
    x0 = -24; o = box(x0, x0 + L, -E / 2, E / 2, -H / 2, H / 2, OR, r=8, seg=5); K = [o]
    def touche(f, x, z): f.data.transform(Matrix.Translation((x / 1e3, -E / 2e3, z / 1e3)) @ Matrix.Rotation(math.radians(90), 4, 'X')); K.append(f)
    rond_ = lambda r, e=3: lathe(0, 0, [(0, -2), (r, -2), (r, e - 1), (r - 1, e), (0, e)], CR, n=28)
    touche(tore(15.5, 3.4, CR, n=44, m=12), x0 + 128, 0); touche(rond_(7.5), x0 + 128, 0); touche(rond_(5.5), x0 + 176, 13)
    for z in (-13, 13): o = box(-15, 15, -5.5, 5.5, -2, 3, CR, r=2.4, seg=3); touche(o, x0 + 85, z)
    for o in K: o.data.transform(Matrix.Translation((0, -.0195, 0)))      # flat against the finger that does not move
    return K
def tasse(R=36, H=92, z0=-46, ext=OR, inn=CR):
    p = [(0, 0), (R - 6, 0), (R - 2, 1.4), (R, 6), (R, H - 3), (R - .7, H - .8), (R - 2, H), (R - 3.3, H - .8), (R - 4, H - 3), (R - 4, 13), (R - 7, 7), (R - 13, 5), (0, 5)]
    o = lathe(0, 0, p, ext, 0, n=56, z=z0); peint(o.data, lambda c, nn: inn if math.hypot(c.x, c.y) < R - 1.9 and c.z > z0 + 4 else ext)
    a = tube([(math.cos(math.radians(t)) * 25 + R - 3, 0, z0 + H * .52 + 27 * math.sin(math.radians(t))) for t in range(-84, 85, 12)], 5.6, ext, 0, n=16); a.data.transform(Matrix.Rotation(math.radians(-38), 4, 'Z')); return [o, a]
FORMES = dict(balle=balle, chaussure=chaussure, serviette=serviette, telecommande=telecommande, tasse=tasse)
def reprend(f, x, y, z, a, col, clair, **k):      # the same thing again, as part of a set, in white
    n0 = len(OBJ); f(**k); groupe(n0, pose(x, y, z, a))
    for r in OBJ[n0:]:
        c = r[0].data.color_attributes.get('peint')
        if c: r[0].data.color_attributes.remove(c)
        r[1] = clair if r[1] == CR else col
def ell(x, y, z, a, b, c, col, n=28):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2 + 2, radius=1); bmesh.ops.transform(bm, matrix=Matrix.Translation((x / 1e3, y / 1e3, z / 1e3)) @ Matrix.Diagonal((a / 1e3, b / 1e3, c / 1e3, 1)), verts=bm.verts); return add(mesh(bm), col, smooth=True)
def tore(R, r, col, n=40, m=14):
    bm = bmesh.new(); A = [[bm.verts.new(((R + r * math.cos(2 * math.pi * j / m)) * math.cos(2 * math.pi * i / n) / 1e3, (R + r * math.cos(2 * math.pi * j / m)) * math.sin(2 * math.pi * i / n) / 1e3, r * math.sin(2 * math.pi * j / m) / 1e3)) for j in range(m)] for i in range(n)]
    for i in range(n):
        for j in range(m): bm.faces.new((A[i][j], A[(i + 1) % n][j], A[(i + 1) % n][(j + 1) % m], A[i][(j + 1) % m]))
    return add(mesh(bm), col, smooth=True)
def disque(r, ep, col, n=72, z=0): return lathe(0, 0, [(0, 0), (r - 2, 0), (r, 2), (r, ep - 2), (r - 2, ep), (0, ep)], col, n=n, z=z)

# ---------- the sets ----------
def jouets():
    # a tent
    n0 = len(OBJ); R, h, N = 600, 1560, 6; P = [(R * math.cos(math.radians(60 * i)), .8 * R * math.sin(math.radians(60 * i))) for i in range(N)]
    for x, y in P: tube([(x, y, 0), (x * .5, y * .5, h * .5), (-x * .16, -y * .16, h * 1.16)], 14, W2, n=10)
    q = 12
    def pt(i, u, v): a, b = P[i], P[(i + 1) % N]; p = [lerp(a[k], b[k], u) * (1 - v * .97) for k in (0, 1)]; s = 104 * u * (1 - u) * 4 * v * (1 - v); m = math.hypot(*p) or 1; return ((p[0] - p[0] / m * s) / 1e3, (p[1] - p[1] / m * s) / 1e3, (12 + (h - 12) * v) / 1e3)
    for i in range(N):
        bm = bmesh.new(); pans = [(0, .5), (1, .5)] if i == 4 else [(0, 1)]      # the side that looks at the visitor is open: two flaps
        for a, b in pans:
            G = [[bm.verts.new(pt(i, lerp(a, b if i != 4 else lerp(a, .5, .3 + .7 * min(1, j / q / .66) ** 1.4), t / 6), j / q)) for t in range(7)] for j in range(q + 1)]
            for j in range(q):
                for t in range(6): bm.faces.new((G[j][t], G[j][t + 1], G[j + 1][t + 1], G[j + 1][t]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add(mesh(bm), W if i % 2 else W1, smooth=True)
    pillow(30, -20, 80, 460, 380, 150, W2, p=.3); groupe(n0, pose(860, 900, 0, 6, .88), (860, 900, 0), .1)
    # a bear
    n0 = len(OBJ); ell(0, 0, 118, 88, 78, 112, W); ell(0, -10, 285, 82, 74, 76, W); ell(0, -76, 268, 36, 26, 28, W1); ell(0, -99, 278, 12, 9, 9, W4)
    for s in (-1, 1): ell(62 * s, 0, 350, 32, 20, 32, W); ell(62 * s, -14, 350, 19, 10, 19, W2); ell(30 * s, -74, 304, 8, 6, 9, W4); ell(82 * s, -56, 38, 42, 80, 40, W); ell(82 * s, -132, 40, 27, 8, 27, W2); ell(100 * s, -22, 165, 34, 38, 66, W)
    groupe(n0, pose(40, 660, 0, 8, 1.6), (40, 660, 0), .28)
    # blocks
    for i, (x, y, z, a, s, c) in enumerate([(1560, 700, 0, 14, 124, W), (1712, 720, 0, -9, 124, W2), (1636, 708, 124, 27, 124, W1), (1640, 710, 248, 5, 96, W), (450, 430, 0, 32, 110, W1)]): n0 = len(OBJ); box(-s / 2, s / 2, -s / 2, s / 2, 0, s, c, r=10, seg=3); groupe(n0, pose(x, y, z, a), (x, y, z), .18 + .07 * i)
    # a train
    n0 = len(OBJ)
    for i, (x, c) in enumerate([(0, W1), (-215, W), (-410, W2)]):
        box(x - 88, x + 88, -46, 46, 34, 62, c, r=8)
        for u in (-54, 54):
            for v in (-50, 50): tourne(lathe(0, 0, [(0, -8), (28, -8), (31, -5), (31, 5), (28, 8), (0, 8)], W3, n=24), x + u, v, 31, 90, 'X')
        if i: box(x - 74, x + 74, -38, 38, 62, 128 if i == 1 else 100, W, r=8)
        else: tourne(lathe(0, 0, [(0, 0), (34, 0), (36, 4), (36, 112), (32, 118), (0, 118)], W, n=28), x - 36, 0, 98, 90, 'Y'); box(x - 88, x - 22, -44, 44, 62, 176, W, r=8); lathe(x + 52, 0, [(0, 120), (12, 120), (12, 150), (20, 172), (0, 172)], W3, n=20)
    groupe(n0, pose(2020, -330, 0, 10, 1.3), (2020, -330, 0), .36)

def entree():
    # the door, on its own
    n0 = len(OBJ); L, h = 900, 2060
    for a, b, c, d in [(-L / 2 - 80, -L / 2, 0, h + 80), (L / 2, L / 2 + 80, 0, h + 80), (-L / 2, L / 2, h, h + 80)]: box(a, b, -60, 60, c, d, W, r=8)
    box(-L / 2 + 4, L / 2 - 4, -24, 24, 8, h - 4, W, r=5)
    for a, b, c, d in [(-370, -30, 170, 760), (30, 370, 170, 760), (-370, -30, 850, 1250), (30, 370, 850, 1250)]: box(a, b, -36, -18, c, d, W, r=9, seg=3)
    tourne(tore(205, 17, W), 0, -24, 1620, 90, 'X'); tourne(disque(200, 6, W3), 0, -22, 1620, 90, 'X'); box(-90, 90, -46, -36, 1030, 1078, W3, r=4); ell(-392, -78, 1000, 34, 30, 34, W2); tourne(lathe(0, 0, [(12, 0), (12, 60)], W2, n=16), -392, -20, 1000, 90, 'X')
    groupe(n0, pose(330, 960, 0, -4), (330, 960, 0), .1); n0 = len(OBJ); box(-370, 370, -210, 210, 0, 16, W2, r=6); groupe(n0, pose(300, 610, 0, -4), (300, 610, 0), .3)
    # the bench, and the pairs under it. The twin of the shoe One carries is there, alone
    n0 = len(OBJ); a, b = 1010, 2150; box(a, b, 700, 1060, 420, 452, W, r=8); box(a + 20, b - 20, 720, 1050, 90, 112, W, r=5); [box(x - 14, x + 14, 716, 1054, 0, 424, W, r=5) for x in (a + 26, b - 26)]; pillow((a + b) / 2, 880, 488, 1110, 350, 96, W1, p=.2); groupe(n0, None, ((a + b) / 2, 880, 0), .14)
    for i, (x, c) in enumerate([(1140, W3), (1390, W), (1900, W2)]):
        n0 = len(OBJ); [reprend(chaussure, x + 47 * s, 850, 172, -90 + 3 * s, c, W1, fin=0) for s in (-1, 1)]; groupe(n0, None, (x, 850, 112), .3 + .06 * i)
    n0 = len(OBJ); chaussure(0); groupe(n0, pose(1600, 850, 172, -88), (1600, 850, 112), .52)
    # umbrellas
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (112, 0), (124, 460), (116, 460), (105, 12), (0, 12)], W1, n=40)
    for x, y, t, c in [(-30, -10, -7, W3), (32, 20, 8, W)]: n1 = len(OBJ); lathe(0, 0, [(0, 60), (6, 60), (46, 150), (54, 560), (30, 640), (12, 690), (12, 800)], c, n=10); tube([(0, 0, 780), (0, 0, 880), (0, 0, 930), (40, 0, 960), (72, 0, 930), (72, 0, 890)], 13, W2, n=12); groupe(n1, pose(x, y) @ Matrix.Rotation(math.radians(t), 4, 'Y'))
    groupe(n0, pose(-390, 880), (-390, 880, 0), .36)

def linge():
    # the bath, foam, a duck
    n0 = len(OBJ); bm = bmesh.new(); N = 72; H = []
    for z, a, b in [(26, 560, 215), (22, 590, 235), (40, 640, 268), (200, 720, 318), (430, 790, 356), (560, 836, 382), (582, 856, 398), (594, 852, 394), (596, 838, 380), (586, 822, 366), (560, 806, 352), (420, 760, 326)]: H.append([bm.verts.new((a * math.copysign(abs(math.cos(t)) ** .72, math.cos(t)) / 1e3, b * math.copysign(abs(math.sin(t)) ** .72, math.sin(t)) / 1e3, z / 1e3)) for t in [2 * math.pi * i / N for i in range(N)]])
    for p, q in zip(H, H[1:]):
        for i in range(N): bm.faces.new((p[i], p[(i + 1) % N], q[(i + 1) % N], q[i]))
    bm.faces.new(H[-1]); add(mesh(bm), W, smooth=True); [ell(x, y, 22, 40, 40, 34, W2, 18) for x in (-480, 480) for y in (-160, 160)]
    for q in range(40): a = q * 2.4; r = (q / 40) ** .5; ell(690 * r * math.cos(a), 262 * r * math.sin(a), 520 + 16 * (q % 3) + 40 * (1 - r), 86 + 22 * (q % 4), 70 + 18 * (q % 3), 62 + 14 * (q % 3), '#fbfaf8', 12)
    groupe(n0, pose(430, 860), (430, 860, 0), .1)
    n0 = len(OBJ); ell(0, 0, 38, 62, 46, 40, W1); ell(38, 0, 96, 34, 32, 34, W1); ell(74, 0, 92, 18, 16, 8, W3); ell(-58, 0, 58, 22, 24, 16, W1); ell(54, -26, 106, 5, 4, 6, W4, 12); groupe(n0, pose(-40, 640, 588, -40, 1.3), (-40, 640, 588), .42)
    # its tap, standing on the floor
    n0 = len(OBJ); [tube([(x, 0, 0), (x, 0, 500), (x, 0, 820)], 13, W3, n=14) for x in (-30, 30)]; tube([(0, 0, 800), (0, 0, 960), (0, 0, 1030), (-60, 0, 1060), (-160, 0, 1050), (-185, 0, 990)], 16, W3, n=16); box(-60, 60, -18, 18, 790, 826, W3, r=10, seg=3); lathe(0, 0, [(0, 0), (76, 0), (76, 10), (20, 16)], W3, n=36); [ell(x, -30, 808, 24, 14, 24, W3, 16) for x in (-40, 40)]; groupe(n0, pose(1400, 860), (1400, 860, 0), .22)
    # rolled towels on their stool, room for one more
    n0 = len(OBJ); lathe(0, 0, [(0, 404), (212, 404), (222, 412), (222, 424), (212, 432), (0, 432)], W1, n=56); [tube([(165 * math.cos(a), 165 * math.sin(a), 0), (140 * math.cos(a), 140 * math.sin(a), 200), (118 * math.cos(a), 118 * math.sin(a), 408)], 13, W1, n=10) for a in (.6, 2.2, 3.7, 5.3)]; groupe(n0, pose(1800, 700), (1800, 700, 0), .16)
    for i, (y, z, c) in enumerate([(-78, 37, W2), (0, 37, W), (78, 37, W3), (-39, 101, W1)]): n0 = len(OBJ); reprend(serviette, 1800, 700 + y, 432 + z, 0, c, W, l=300, n=36); groupe(n0, None, (1800, 700, 432), .32 + .06 * i)

def feuille(bm, M, L, W, pli=.22, chute=.35, n=7, bout=.8):
    """one leaf along +x, folded along its middle and bending down"""
    A = []
    for i in range(n + 1):
        u = i / n; l = W / 2 * max(.03, math.sin(math.pi * min(1, u ** bout * .97 + .03))) ** .8; a = chute * 1.6 * u
        x, z = L * u * (1 - .22 * chute * u * u), -L * chute * u * u * .8
        A.append([bm.verts.new(M @ Vector(((x - math.sin(a) * -pli * abs(s) * l) / 1e3, s * l / 1e3, (z + pli * abs(s) * l * math.cos(a)) / 1e3))) for s in (-1, 0, 1)])
    for p, q in zip(A, A[1:]):
        for k in (0, 1): bm.faces.new((p[k], q[k], q[k + 1], p[k + 1]))
def pot(r, h, col):      # and its soil
    lathe(0, 0, [(0, 0), (r * .74, 0), (r * .78, 6), (r, h - 6), (r - 3, h), (r - 12, h), (r - 15, h - 26)], col, n=48); lathe(0, 0, [(0, h - 24), (r - 14, h - 24)], W4, n=36)
def tige(x, y, z, a, e): return Matrix.Translation((x / 1e3, y / 1e3, z / 1e3)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-math.radians(e), 4, 'Y')      # out of (x, y, z), turned by a, e degrees above the horizontal
def coussin(col, clair, c=390, h=150, n=14):
    """a white cushion, standing, x across it"""
    bm = bmesh.new(); V = {}
    def pt(i, j, s): u, v = 2 * i / n - 1, 2 * j / n - 1; return (u * c / 2e3 * (1 - .075 * (1 - v * v) * u * u), s * ((1 - abs(u) ** 2.4) * (1 - abs(v) ** 2.4)) ** .5 * h / 2e3, (c / 2 + v * c / 2 * (1 - .075 * (1 - u * u) * v * v)) / 1e3)      # the corners stick out a little
    for s in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1): V[s, i, j] = V[1, i, j] if s < 0 and (i in (0, n) or j in (0, n)) else bm.verts.new(pt(i, j, s))
    for s in (1, -1):
        for i in range(n):
            for j in range(n): q = [V[s, i, j], V[s, i + 1, j], V[s, i + 1, j + 1], V[s, i, j + 1]]; bm.faces.new(q[::-1] if s > 0 else q)
    add(mesh(bm), col, smooth=True); tube([[k * 1e3 for k in pt(i, j, 1)] for i, j in [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(n - i, n) for i in range(n)] + [(0, n - j) for j in range(n + 1)]], 4.2, clair, n=4)
def salon():
    # the rug, and the sofa
    n0 = len(OBJ); box(-1130, 1130, -640, 640, 0, 12, W1, r=5); groupe(n0, pose(1000, 1010))
    n0 = len(OBJ); L, P = 940, 410      # half its length, half its depth
    [lathe(x, y, [(0, 0), (17, 0), (24, 110), (0, 110)], W3, n=20) for x in (-L + 90, L - 90) for y in (-P + 80, P - 80)]
    box(-L + 30, L - 30, -P + 16, P - 10, 100, 300, W1, r=34, seg=4); box(-L + 60, L - 60, P - 200, P, 120, 790, W, r=70, seg=5)
    for s in (-1, 1): box(*sorted((s * L, s * (L - 190))), -P, P - 4, 100, 590, W, r=74, seg=5); k = (L - 184) / 2 * s; pillow(k, -70, 350, L - 180, 690, 210, W, p=.16, n=20); pillow(k, 170, 610, L - 190, 430, 230, W, rx=76, p=.24, n=20)
    groupe(n0, pose(1000, 1080))
    # its cushions
    for x, a, b, c in [(390, 9, -16, W2), (1590, -12, -15, W1), (1330, 7, -24, W3)]: n0 = len(OBJ); coussin(c, W); groupe(n0, pose(x, 1030 - (90 if c == W3 else 0), 440, a) @ Matrix.Rotation(math.radians(b), 4, 'X'))
    # a lamp
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (150, 0), (154, 5), (150, 16), (20, 24), (12, 40), (12, 1300), (0, 1300)], W2, n=48); lathe(0, 0, [(205, 1130), (140, 1430), (136, 1430), (201, 1130), (205, 1130)], W, n=64); groupe(n0, pose(-420, 1010))
    # a low table, and its vase
    n0 = len(OBJ); lathe(0, 0, [(0, 392), (228, 392), (240, 400), (240, 414), (230, 422), (0, 422)], W, n=60); lathe(0, 0, [(0, 0), (150, 0), (150, 10), (26, 22), (20, 60), (20, 392)], W1, n=48)
    lathe(-60, 30, rond([(0, 0), (44, 0), (66, 60), (52, 130), (24, 176), (30, 200)]), W2, n=40, z=422); groupe(n0, pose(2190, 640))
    # a palm
    n0 = len(OBJ); pot(230, 360, W); F = 13
    for c in (W, W1, W2):
        bm = bmesh.new()
        for i in range(F):
            if i % 3 != (W, W1, W2).index(c): continue
            a = i * 2.4 + .4; e = 84 - 46 * (i / F) ** .8; L = lerp(1500, 1050, i / F); P = []
            for k in range(25): u = k / 24; b = math.radians(e) - 1.55 * u ** 1.7 * (.55 + .45 * i / F); P.append((P[-1][0] + L / 24 * math.cos(b), P[-1][1] + L / 24 * math.sin(b), b) if P else (18, 340, b))
            tube([(q * math.cos(a), q * math.sin(a), z) for q, z, _ in P[::4]], 6, W3, n=6)
            for k in range(8, 25):
                q, z, b = P[k]; u = (k - 8) / 16; l = 330 * math.sin(math.pi * (.18 + .74 * u)) ** .8
                for s in (-1, 1): feuille(bm, tige(q * math.cos(a), q * math.sin(a), z, a, math.degrees(b)) @ Matrix.Rotation(s * lerp(1.05, .5, u), 4, 'Z'), l, 34, pli=.35, chute=.5, n=4, bout=.6)
        add(mesh(bm), c, smooth=True)
    groupe(n0, pose(2330, 1560))

def vaisselle():
    # the island and its sink, in front of One. The door on its side opens (veille.js): it stands apart, its hinges on the right, and the cupboard behind it is hollow
    n0 = len(OBJ); x0, x1, y0, y1, H, e = 352, 1400, -420, 700, 900, 40; ev = (512, 880, -205, 205); FD = 806
    box(x0 + 30, x1 - 30, y0 + 30, y1 - 30, 0, 70, W2, drop='zZ'); u = (x1 - x0 - 40) / 3; g = x0 + 18 + u - 2      # g: the hinges
    box(x0 + 12, x0 + 28, y0 + 12, y1 - 12, 70, H - e, W1, r=5, drop='Zz'); box(ev[1] + 6, x1 - 12, y0 + 12, y1 - 12, 70, H - e, W1, r=5, drop='Zz'); box(g - 8, ev[1] + 8, y0 + 12, y0 + 30, 70, H - e, W1, drop='Zz'); box(x0 + 26, ev[1] + 8, y1 - 30, y1 - 12, 70, H - e, W1, drop='Zz')
    for a, b, c, d, f, h in [(g - 16, g - 6, y0 + 13, 70, 70, 800), (x0 + 26, g - 6, 60, 70, 70, 800), (x0 + 26, g - 6, y0 + 14, 60, 70, 90), (x0 + 26, g - 6, y0 + 14, 60, 780, 800), (x0 + 26, g - 6, y0 + 13, y0 + 30, 780, H - e)]: box(a, b, c, d, f, h, W1)      # under the basin
    def porte(k): a = x0 + 18 + k * (u + 2); box(a, a + u - 2, y0 - 4, y0 + 14, 78, H - e - 10, W, r=5); m = a + u / 2; tube([(m - 60, y0 - 4, 790), (m - 58, y0 - 38, 790), (m + 58, y0 - 38, 790), (m + 60, y0 - 4, 790)], 6, W3, n=10)
    porte(1); porte(2)
    for a, b, c, d, f in [(x0, ev[0], y0 - 10, y1, 'zX'), (ev[1], x1, y0 - 10, y1, 'zx'), (ev[0], ev[1], y0 - 10, ev[2], 'zxX'), (ev[0], ev[1], ev[3], y1, 'zxX')]: box(a, b, c, d, H - e, H, W, drop=f)
    bm = bmesh.new(); r = 29      # the basin, rounded
    def bord(d, z): return [bm.verts.new((x / 1e3, y / 1e3, z / 1e3)) for cx, cy, a0 in [(ev[1] - r, ev[3] - r, 0), (ev[0] + r, ev[3] - r, 90), (ev[0] + r, ev[2] + r, 180), (ev[1] - r, ev[2] + r, 270)] for x, y in [(cx + (r - d) * math.cos(math.radians(a0 + 18 * i)), cy + (r - d) * math.sin(math.radians(a0 + 18 * i))) for i in range(6)]]
    V = [bord(-16, H + .6), bord(0, H + .6), bord(3, H - 3), bord(5, FD + 60), bord(6, FD + 16), bord(11, FD + 5), bord(21, FD)]
    for p, q in zip(V, V[1:]):
        for i in range(24): bm.faces.new((p[i], p[(i + 1) % 24], q[(i + 1) % 24], q[i]))
    bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    add(mesh(bm), W1, smooth=True).modifiers.new('e', 'EDGE_SPLIT').split_angle = math.radians(50); lathe(800, 110, [(0, 3), (24, 3), (28, 0)], W3, z=FD, n=28); groupe(n0, None, (840, 140, 0), 0)
    n0 = len(OBJ); porte(0); groupe(n0, None, (g, y0 - 4, 0), .5)
    n0 = len(OBJ); tube([(0, 0, 0), (0, 0, 220), (0, 0, 340), (-30, -18, 410), (-100, -54, 430), (-170, -92, 400), (-188, -102, 340), (-190, -103, 300)], 14, W3, n=16); lathe(0, 0, [(0, 0), (30, 0), (30, 10), (15, 18)], W3, n=28); tube([(0, 0, 60), (30, 12, 66), (72, 30, 82)], 7, W3, n=10); groupe(n0, pose(985, 262, H), (985, 262, H), .22)
    # bread, a bowl of fruit, cups
    n0 = len(OBJ); box(-200, 200, -120, 120, 0, 20, W2, r=8, seg=3); ell(-30, 0, 66, 130, 72, 56, W); [box(66 + 26 * k, 78 + 26 * k, -50, 50, 20, 100 - 4 * k, W1, r=5) for k in range(3)]; groupe(n0, pose(1110, -260, H, 16), (1110, -260, H), .3)
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (60, 0), (70, 10), (130, 70), (150, 96), (144, 100), (122, 74), (62, 18), (0, 14)], W1, n=52); [ell(62 * math.cos(a), 62 * math.sin(a), 74, 42, 42, 40, W, 22) for a in (.3, 1.9, 3.4, 4.9)]; ell(0, 0, 122, 42, 42, 40, W, 22); groupe(n0, pose(1200, 480, H), (1200, 480, H), .36)

# ---------- one mesh for each: position, normal, colour and its own shade, pivot and delay ----------
SCENES, NOM = dict(jouets=jouets, entree=entree, linge=linge, salon=salon, vaisselle=vaisselle), 'film'
if '--cartes' in sys.argv: NOM, ici = 'cartes', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../cartes/decors.py'); exec(compile(open(ici).read(), ici, 'exec'))      # the rooms and the tools of the cards instead
seul = next((a[7:].split(',') for a in sys.argv if a.startswith('--seul=')), None)
if seul: FORMES, SCENES = ({k: v for k, v in d.items() if k in seul} for d in (FORMES, SCENES))
S.render.engine = 'CYCLES'; S.cycles.use_denoising = False; w = bpy.data.worlds.new('w'); S.world = w; S.render.bake.target = 'VERTEX_COLORS'
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
head, blob, TOUS = [], b'', []
sol = bpy.data.meshes.new('sol'); sol.from_pydata([(x, y, 0) for x, y in [(-6, -6), (6, -6), (6, 6), (-6, 6)]], [], [(0, 1, 2, 3)]); sol = bpy.data.objects.new('sol', sol); S.collection.objects.link(sol)
for nom, f in [*FORMES.items(), *SCENES.items()]:
    decor = nom in SCENES; OBJ.clear(); f(); dg = bpy.context.evaluated_depsgraph_get(); Q = []
    for o, col, d, piv in OBJ:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n = len(me.loops); a = np.tile([*rgb(col), 1], n).astype('f4'); p = me.color_attributes.get('peint')
        if p: p.data.foreach_get('color', a); me.color_attributes.remove(p)
        me.attributes.new('coul', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', a); me.attributes.new('piv', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.tile([*piv, d * 1000], n).astype('f4')); me.color_attributes.new('ombre', 'FLOAT_COLOR', 'CORNER')
        me.materials.clear(); me.materials.append(bpy.data.materials.new('m')); q = bpy.data.objects.new('p', me); S.collection.objects.link(q); Q.append(q); bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in Q]; bpy.context.view_layer.objects.active = Q[0]; bpy.ops.object.join() if len(Q) > 1 else 0; o = bpy.context.view_layer.objects.active; me = o.data
    sol.hide_render = not decor; S.cycles.samples = 256; w.light_settings.distance = .5 if decor else .06; me.color_attributes.active_color = me.color_attributes['ombre']; bpy.ops.object.bake(type='AO'); me.calc_loop_triangles(); n = len(me.loops)
    def att(k): a = np.empty(n * 4, 'f4'); me.attributes[k].data.foreach_get('color', a); return a.reshape(-1, 4)
    co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); vi = np.empty(n, 'i4'); me.loops.foreach_get('vertex_index', vi); no = np.array([x.vector for x in me.corner_normals], 'f4'); ech = .5 if decor else .01 if abs(co).max() < .32 else .02; P = np.round(co.reshape(-1, 3)[vi] * 1e3 / ech)
    om = att('ombre')[:, 0]; _, iv = np.unique(np.hstack([P, np.round(no * 40)]).astype('i4'), axis=0, return_inverse=True); iv = iv.ravel(); om = (np.bincount(iv, om) / np.bincount(iv))[iv][:, None]      # evened out between the corners that meet
    pv = np.round(att('piv')); PV, part = np.unique(pv, axis=0, return_inverse=True); part = part.ravel()
    if decor: P = P - 2 * pv[:, :3]
    R = np.hstack([part[:, None], P, np.round(no * 127), np.round(srgb(att('coul')[:, :3]) * 255), np.round(np.clip(.42 + .58 * om, 0, 1) * 255)]).astype('i4'); U, inv = np.unique(R, axis=0, return_inverse=True); inv = inv.ravel(); tri = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('loops', tri); tri = tri.reshape(-1, 3); tri = tri[np.argsort(part[tri[:, 0]], kind='stable')]; ix = inv[tri].ravel(); assert len(U) < 65536, (nom, len(U))
    n_ = np.bincount(part[tri[:, 0]], minlength=len(PV)) * 3; i_ = np.concatenate([[0], np.cumsum(n_)[:-1]]); head.append(dict(n=nom, nv=len(U), ni=len(ix), e=ech, p=[[*map(int, p), int(a), int(b)] for p, a, b in zip(PV, i_, n_)])); z = U[:, :1] * 0
    blob += np.hstack([U[:, 1:4], z]).astype('<i2').tobytes() + np.hstack([U[:, 4:7], z]).astype('i1').tobytes() + U[:, 7:11].astype('u1').tobytes() + ix.astype('<u2').tobytes() + b'\0' * (-(len(ix) * 2) % 4)
    print(nom, len(PV), 'parts', len(U), 'vertices', len(ix) // 3, 'triangles', flush=True); TOUS.append((nom, o)); o.hide_render = True
def ecrit(nom, tetes, corps): h = json.dumps(tetes).encode(); h += b' ' * (-len(h) % 4); z = gzip.compress(struct.pack('<I', len(h)) + h + corps, 9, mtime=0); open(f'{OUT}/{nom}.bin', 'wb').write(z); print(nom + '.bin', len(z) // 1024, 'KB')
if NOM == 'film': ecrit(NOM, head, blob)
else:      # the cards: each room and each tool is a file, fetched when it is wanted
    q = 0
    for t in head: n = t['nv'] * 16 + t['ni'] * 2; n += -n % 4; ecrit(t['n'], [t], blob[q:q + n]); q += n

if VUE:
    mt = bpy.data.materials.new('v'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); bs, at, oo = nt.nodes.new('ShaderNodeBsdfDiffuse'), nt.nodes.new('ShaderNodeAttribute'), nt.nodes.new('ShaderNodeOutputMaterial'); at.attribute_name = 'coul'; nt.links.new(at.outputs['Color'], bs.inputs['Color']); nt.links.new(bs.outputs[0], oo.inputs[0])
    w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.7, .7, .72, 1); sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 1.6; sun.angle = .1; so = bpy.data.objects.new('s', sun); so.rotation_euler = (.6, -.45, 0); S.collection.objects.link(so)
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; cd.lens = 50; cd.clip_end = 100; S.render.resolution_x, S.render.resolution_y = 960, 540; S.cycles.samples = 48; S.cycles.use_denoising = True; S.view_settings.view_transform = 'Khronos PBR Neutral'; sol.data.materials.append(mt); sol.data.attributes.new('coul', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', [.8, .8, .8, 1] * 4)
    for nom, o in TOUS:
        d = nom in SCENES; o.hide_render = False; sol.hide_render = not d; me = o.data; me.materials.clear(); me.materials.append(mt); me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), 'i4')); vers = Vector((.35 if nom != 'vaisselle' else .6, .4, .85)) if d else Vector((.01, 0, -.02)); A, E_ = math.radians(-78), math.radians(12 if d else 22)
        cam.location = vers + (6.6 if d else .62) * Vector((math.cos(A) * math.cos(E_), math.sin(A) * math.cos(E_), math.sin(E_))); cam.rotation_euler = (vers - cam.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = f'{OUT}/vue-{nom}.png'; bpy.ops.render.render(write_still=True); o.hide_render = True
