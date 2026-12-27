"""The rooms and the tools of the cards, one file each. Run by film/decors.py, whose helpers it uses: python film/decors.py ../cartes --cartes [--seul=wc,brosse]

In mm, One stands at 0 and looks towards +x; its base ends at x = 325, y = -135 to 135. Its shoulder is above 0, 1245 mm high once unfolded, and its hand reaches 880 mm from there.
The tools: 0 is where the fingers close, +x goes out of the hand.
"""
def anneaux(H, col, ferme=True, arete=42, **k):      # a skin over rings of points, all with the same count
    bm = bmesh.new(); V = [[bm.verts.new([c / 1e3 for c in p]) for p in r] for r in H]; N = len(H[0])
    for a, b in zip(V, V[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
    if ferme: bm.faces.new(V[0][::-1]); bm.faces.new(V[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = add(mesh(bm), col, smooth=True, **k); o.modifiers.new('e', 'EDGE_SPLIT').split_angle = math.radians(arete); return o
def oeuf(w, av, ar, z, n=56, y=0): return [(w * math.cos(t), y + (ar if math.sin(t) > 0 else av) * math.sin(t), z) for t in [2 * math.pi * i / n for i in range(n)]]      # av: towards the visitor
def plaque(o, x, y, z, axe='X', a=90): return tourne(o, x, y, z, a, axe)

# ---------- the tools ----------
def brosse():
    lathe(0, 0, [(0, 60), (9, 58), (12, 48), (10, 20), (9, -60), (8, -200), (13, -226), (13, -236), (0, -236)], OR, n=24)
    lathe(0, 0, [(0, -318), (24, -314), (37, -300), (40, -276), (36, -250), (24, -236), (0, -234)], CR, n=28)
    for i in range(170):
        a, h = i * 2.39996, i / 169; e = lerp(-72, 38, h); z = lerp(-298, -250, h); r = 30 * math.cos(math.radians(e * .5)); d = 17
        p = (r * math.cos(a), r * math.sin(a), z); q = (p[0] + d * math.cos(math.radians(e)) * math.cos(a), p[1] + d * math.cos(math.radians(e)) * math.sin(a), max(-322, z + d * math.sin(math.radians(e)))); tube([p, q], 1.5, CR, n=4)
    for r in OBJ: r[0].data.transform(Matrix.Rotation(math.radians(-90), 4, 'Y'))      # the brush goes out of the hand, along +x
def raclette():
    tourne(lathe(0, 0, [(0, -66), (10, -64), (13, -52), (11, 0), (12, 60), (9, 104), (9, 118), (0, 118)], OR, n=26), 0, 0, 0, 90, 'Y')
    box(112, 136, -11, 11, -150, 150, OR, r=6, seg=4); box(132, 152, -2.4, 2.4, -156, 156, CR, r=1)
def chiffon(L=132, l=104, plis=3):      # a cloth folded in four, its middle pinched in the hand. Flat side at x = 26
    for k in range(plis):
        bm = bmesh.new(); n = 26; V = []
        for i in range(n + 1):
            row = []
            for j in range(n + 1):
                u, v = 2 * i / n - 1, 2 * j / n - 1; r = math.hypot(u * L, v * l); bosse = 40 * math.exp(-(r / 34) ** 2); s = 1 - .05 * (u * v) ** 2
                pli = (2.4 * math.sin(5.2 * u + 1.3 * k) * math.sin(3.7 * v + k) + 5 * math.sin(3 * math.atan2(v, u) + k)) * min(1, r / 70) * math.exp(-(r / 120) ** 2)
                row.append(bm.verts.new(((26 - 7.4 * k - bosse * (1 + .12 * k) - abs(pli)) / 1e3, (u * L * s - 3 * k) / 1e3, (v * l * s + 3 * k) / 1e3)))
            V.append(row)
        for i in range(n):
            for j in range(n): bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
        o = add(mesh(bm), OR if k else CR, smooth=True); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .0052; m = o.modifiers.new('b', 'BEVEL'); m.width = .002; m.segments = 2; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(50)
def eponge():
    box(-8, 40, -62, 62, -36, 36, OR, r=9, seg=4); box(38, 50, -62, 62, -36, 36, CR, r=4, seg=3)
def plumeau_():
    tourne(lathe(0, 0, [(0, -70), (9, -68), (12, -56), (10, 0), (9, 90), (14, 104), (14, 112), (0, 112)], CR, n=24), 0, 0, 0, 90, 'Y'); rd = random.Random(7)
    for c, k in ((OR, 0), ('#ff7a3d', 1), ('#ee4a08', 2)):
        bm = bmesh.new()
        for i in range(k, 210, 3):
            h = i / 209; a = i * 2.39996; e = lerp(6, 78, h ** .8) + rd.uniform(-7, 7); L = lerp(205, 92, h) * rd.uniform(.9, 1.06)
            M = Matrix.Translation(((108 + 62 * (1 - h)) / 1e3 - .05 * (1 - h), 0, 0)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(-math.radians(e), 4, 'Y'); feuille(bm, M, L, 34, pli=.5, chute=.3, n=6, bout=.7)
        add(mesh(bm), c, smooth=True)
def assiette(R=118):      # a dinner plate held by its rim, its middle under the hand
    o = lathe(0, 0, [(0, 0), (66, 0), (70, 3), (R - 6, 17), (R, 20), (R - .5, 23), (R - 5, 22), (70, 8), (64, 6), (0, 6)], OR, n=72); peint(o.data, lambda c, nn: CR if 86 < math.hypot(c.x, c.y) < 93 and nn.z > .3 else OR); o.data.transform(Matrix.Translation(((R - 16) / 1e3, 0, 0)) @ Matrix.Translation((0, 0, -.018)))
def linge_():      # a towel hanging from the fingers, along +x
    n, m = 44, 30; bm = bmesh.new(); V = []
    for i in range(m + 1):
        v = i / m; w = 16 + 150 * min(1, v * 1.5) ** .75; A = 26 * min(1, v * 2.4) * (1 - .25 * v); row = []
        for j in range(n + 1): u = 2 * j / n - 1; row.append(bm.verts.new(((-22 + 470 * v + 16 * math.sin(u * 2.4 + 1) * v + 26 * abs(u) ** 2 * v) / 1e3, (u * w + 7 * math.sin(4 * v + u)) / 1e3, (A * math.sin(u * 7.6 + .5 + .9 * v) + 9 * v * math.sin(2.2 * u - 1)) / 1e3)))
        V.append(row)
    for i in range(m):
        for j in range(n): bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
    o = add(mesh(bm), OR, smooth=True); peint(o.data, lambda c, nn: CR if 376 < c.x < 398 or 408 < c.x < 416 else OR); k = o.modifiers.new('s', 'SOLIDIFY'); k.thickness = .005; k = o.modifiers.new('b', 'BEVEL'); k.width = .002; k.segments = 2; k.limit_method = 'ANGLE'; k.angle_limit = math.radians(60)

# ---------- the rooms ----------
# small things only, lying about, and the basket they go into. Here 0 is where One is when the ball has just left the floor, at (11, -570): it rolls along y = 0, from x = -512 to 709
def panier(x, y, r0=148, r1=176, h=172, n=9):      # coiled rope, two handles
    n0 = len(OBJ); e = h / n; p = [(0, 0), (r0 - 8, 0)]
    for i in range(n): r = lerp(r0, r1, (i / (n - 1)) ** .8); p += [(r - 7 + 9 * math.sin(math.radians(a)), e * i + e / 2 - e / 2 * math.cos(math.radians(a))) for a in (30, 70, 110, 150)]
    lathe(0, 0, p + [(r1 - 10, h + 1), (r1 - 18, h - 6), (r0 - 16, 14), (0, 12)], W1, n=60)
    for s in (-1, 1): tube([(s * (r1 - 2), -46, h - 30), (s * (r1 + 4), -44, h + 6), (s * (r1 + 5), -24, h + 34), (s * (r1 + 5), 24, h + 34), (s * (r1 + 4), 44, h + 6), (s * (r1 - 2), 46, h - 30)], 7, W3, n=12)
    def cube(a, b, c, s, col, rz, rx, ry): n1 = len(OBJ); box(-s / 2, s / 2, -s / 2, s / 2, -s / 2, s / 2, col, r=6, seg=3); groupe(n1, pose(a, b, c, rz) @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y'))
    pillow(0, 0, 84, 262, 262, 96, W2, p=.3)      # what is under them, out of sight
    cube(-84, 34, 134, 62, W, 20, 24, 12); cube(72, 74, 130, 62, W2, -34, -18, 20); cube(8, -98, 124, 56, W, 50, 30, -8); reprend(balle, 92, -36, 138, 0, W, W2); reprend(balle, -70, -66, 130, 40, W3, W1); n1 = len(OBJ); tore(34, 11, W, 30, 10); groupe(n1, pose(-6, 96, 142, 0) @ Matrix.Rotation(math.radians(38), 4, 'X'))
    groupe(n0, pose(x, y, 0, 14))
def jouets():
    panier(1090, -522); rd = random.Random(5)
    n0 = len(OBJ); ell(0, 0, 118, 88, 78, 112, W); ell(0, -10, 285, 82, 74, 76, W); ell(0, -76, 268, 36, 26, 28, W1, 18); ell(0, -99, 278, 12, 9, 9, W4, 12)      # a bear, as in the film, but a small one
    for s in (-1, 1): ell(62 * s, 0, 350, 32, 20, 32, W, 16); ell(62 * s, -14, 350, 19, 10, 19, W2, 16); ell(30 * s, -74, 304, 8, 6, 9, W4, 8); ell(82 * s, -56, 38, 42, 80, 40, W, 16); ell(82 * s, -132, 40, 27, 8, 27, W2, 16); ell(100 * s, -22, 165, 34, 38, 66, W, 16)
    groupe(n0, pose(560, 470, 0, 10, .62))
    n0 = len(OBJ); disque(62, 12, W2); lathe(0, 0, [(0, 12), (9, 12), (9, 150), (0, 150)], W1, n=20); ell(0, 0, 158, 19, 19, 19, W, 16)      # rings on a stick
    for i, c in enumerate((W, W3, W, W2)): n1 = len(OBJ); tore(44 - 6 * i, 15.5 - 1.2 * i, c, 32, 10); groupe(n1, pose(0, 0, 28 + 29 * i))
    groupe(n0, pose(-150, 430))
    n0 = len(OBJ); ell(0, 0, 37, 54, 38, 37, W); ell(-50, 0, 58, 17, 15, 12, W, 16); ell(33, 0, 88, 27, 26, 26, W); ell(62, 0, 84, 14, 13, 6, W3, 16)      # a duck
    for s in (-1, 1): ell(46, 19 * s, 96, 4, 4, 4, W4, 8); ell(-8, 34 * s, 42, 28, 9, 17, W1, 16)
    groupe(n0, pose(-420, -520, 0, -24))
    n0 = len(OBJ); box(-78, 78, -35, 35, 16, 50, W, r=12, seg=4); box(-46, 34, -30, 30, 44, 80, W1, r=13, seg=4)      # a car
    for u in (-46, 46):
        for v in (-34, 34): tourne(lathe(0, 0, [(0, -7), (17, -7), (20, -4), (20, 4), (17, 7), (0, 7)], W3, n=28), u, v, 20, 90, 'X')
    groupe(n0, pose(1330, 300, 0, -28))
    for x, y, z, a, s, c in ((900, 560, 0, 18, 66, W), (984, 590, 0, -12, 66, W2), (938, 574, 66, 40, 66, W1), (-230, -640, 0, 28, 58, W)): n0 = len(OBJ); box(-s / 2, s / 2, -s / 2, s / 2, 0, s, c, r=6, seg=3); groupe(n0, pose(x, y, z, a))
    n0 = len(OBJ); tube([(0, 150, 0), (0, 90, 0), (0, 40, 0), (6, 6, 0), (44, 0, 0), (92, -4, 0)], 34, W, n=16); ell(92, -4, 0, 40, 34, 34, W2, 18); ell(8, 10, 0, 36, 36, 34, W2, 18); tube([(0, 176, 0), (0, 132, 0)], 38, W2, n=16); groupe(n0, pose(360, -610, 14, -58) @ Matrix.Diagonal((1, 1, .4, 1)))      # a sock
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.041)      # a sheet of paper, crumpled
    for v in bm.verts: v.co *= rd.uniform(.8, 1.08)
    add(mesh(bm), W); groupe(len(OBJ) - 1, pose(620, -360, 36))
    for x, y, a, c in ((690, -640, 24, W3), (750, -616, -16, W2)): n0 = len(OBJ); tourne(lathe(0, 0, [(0, -64), (6, -64), (6, 48), (1.6, 66), (0, 66)], c, n=6), 0, 0, 6, 90, 'Y'); groupe(n0, pose(x, y, 0, a))      # pencils
    n0 = len(OBJ); box(-150, 150, -104, 104, 0, 5, W2, r=2)      # a book, left open
    for s in (-1, 1):
        q = [(s * 146 * i / 14, 6 + 21 * math.sin(math.pi * min(1, .06 + i / 14 * .94)) ** .55 * (1 - .35 * i / 14)) for i in range(15)]; bm = bmesh.new(); V = [[bm.verts.new((a / 1e3, y / 1e3, z / 1e3)) for a, z in q + [(s * 146, 5), (0, 5)]] for y in (-99, 99)]
        for i in range(17): bm.faces.new((V[0][i], V[0][(i + 1) % 17], V[1][(i + 1) % 17], V[1][i]))
        [bm.faces.new(v) for v in V]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add(mesh(bm), W, smooth=True).modifiers.new('e', 'EDGE_SPLIT').split_angle = math.radians(40)
    groupe(n0, pose(190, 520, 0, -18))
def wc():
    n0 = len(OBJ)
    anneaux([oeuf(*r) for r in [(116, 128, 236, 0), (122, 134, 240, 8), (120, 136, 236, 60), (118, 146, 230, 150), (140, 190, 228, 250), (174, 238, 228, 338), (186, 252, 230, 380), (186, 252, 230, 394), (180, 246, 224, 401), (146, 204, 152, 401), (139, 196, 146, 394), (134, 188, 142, 366), (122, 166, 132, 300), (92, 118, 108, 236), (56, 70, 70, 204), (30, 40, 40, 198)]], W)
    bm = [oeuf(w, a, r, z) for w, a, r, z in [(130, 186, 128, 403), (180, 246, 196, 403), (190, 256, 204, 408), (190, 256, 204, 418), (180, 246, 196, 426), (140, 198, 138, 426), (130, 186, 128, 420), (130, 186, 128, 403)]]; anneaux(bm, W1, ferme=False)
    n1 = len(OBJ); anneaux([[(x, y - 206, z) for x, y, z in oeuf(w, a, 206 - g, h)] for w, a, g, h in [(180, 246, 8, 0), (188, 254, 2, 5), (188, 254, 2, 12), (180, 246, 8, 18)]], W, arete=20); [o[0].data.transform(Matrix.Translation((0, .206, .432)) @ Matrix.Rotation(math.radians(-99), 4, 'X')) for o in OBJ[n1:]]      # its lid, up
    box(-196, 196, 262, 440, 398, 800, W, r=26, seg=4); box(-204, 204, 254, 446, 800, 830, W1, r=10, seg=3); lathe(0, 350, [(0, 830), (30, 830), (30, 838), (27, 841), (0, 841)], W3, n=36); box(-110, 110, 220, 300, 40, 398, W, r=14)
    groupe(n0, pose(600, 40, 0, 6))

def fenetre(x0, x1, z0, z1, y, e=54, croix=True):      # a frame, its glass, seen from the room
    for a, b, c, d in [(x0 - e, x1 + e, z1, z1 + e), (x0 - e, x1 + e, z0 - e, z0), (x0 - e, x0, z0, z1), (x1, x1 + e, z0, z1)]: box(a, b, y - 8, y + 70, c, d, W, r=7)
def vitre():
    x0, x1, z0, z1, y = -420, 860, 560, 2120, 520; fenetre(x0, x1, z0, z1, y); m = 220; box(m - 30, m + 30, y - 4, y + 60, z0, z1, W, r=7); box(x0 - 110, x1 + 110, y - 120, y + 40, z0 - 100, z0 - 54, W, r=9)
    n0 = len(OBJ)
    for a, b in ((x0, m - 30), (m + 30, x1)):
        bm = bmesh.new(); V = [[bm.verts.new((x / 1e3, (y + 22) / 1e3, lerp(z0, z1, i / 24) / 1e3)) for x in (a, b)] for i in range(25)]; [bm.faces.new((p[0], p[1], q[1], q[0])) for p, q in zip(V, V[1:])]
        o = add(mesh(bm), W); peint(o.data, lambda c, nn: '#%02x%02x%02x' % tuple(round(lerp(p, q, (c.z - z0) / (z1 - z0))) for p, q in zip((229, 232, 235), (201, 207, 213))))
    rd = random.Random(4)
    for i in range(46): x, z, h = rd.choice((rd.uniform(x0 + 20, m - 40), rd.uniform(m + 50, x1 - 20))), rd.uniform(z0 + 260, z1 - 40), rd.uniform(20, 210); box(x - 2, x + 2, y + 18, y + 21, z - h, z, '#f1f4f7', r=1); ell(x, y + 19, z - h, 5, 3, 8, '#fbfcfd', 10)
    groupe(n0, None, None, 9)
def miroir():      # the mirror's own disc is laid by the pictures' script: here its rim, and the basin under it
    y = 520; tourne(tore(430, 15, W, n=96, m=16), 420, y, 1560, 90, 'X')
    n0 = len(OBJ); box(-420, 420, -250, 200, 806, 846, W, r=8); box(-400, 400, -236, 196, 560, 806, W1, r=6)
    for s in (-1, 1): box(s * 200 - 194, s * 200 + 194, -246, -230, 570, 796, W, r=5); box(s * 200 - 60, s * 200 + 60, -262, -246, 742, 754, W3, r=4)
    lathe(0, 0, [(0, 846), (96, 846), (110, 852), (196, 950), (206, 976), (200, 980), (188, 962), (104, 870), (0, 862)], W, n=72); tube([(0, 172, 846), (0, 172, 1060), (0, 172, 1130), (0, 120, 1150), (0, 40, 1130), (0, 30, 1090)], 12, W3, n=16); lathe(0, 172, [(0, 846), (26, 846), (26, 854), (13, 862)], W3, n=28)
    lathe(300, 40, [(0, 846), (36, 846), (40, 852), (40, 960), (36, 966), (14, 972), (14, 1000), (0, 1000)], W2, n=36); tube([(300, 40, 1000), (300, 40, 1030), (300, 20, 1036), (300, -20, 1028)], 6, W3, n=10)
    lathe(-300, 40, [(0, 846), (40, 846), (44, 950), (38, 950), (35, 856), (0, 856)], W1, n=36); [tube([(-300 + a, 40, 860), (-300 + 2.1 * a, 40 + b, 1020)], 5, c, n=8) for a, b, c in ((-9, 8, W3), (10, -6, W2))]
    groupe(n0, pose(420, y - 204))
def chaise(x, y, a, c=W):
    n0 = len(OBJ); box(-215, 215, -205, 205, 430, 456, c, r=11, seg=3)
    for u, v in ((-180, -170), (180, -170), (-180, 170), (180, 170)): tube([(u, v, 432), (u * 1.12, v * 1.14, 0)], 13, c, n=12)
    for u in (-180, 180): tube([(u, 180, 440), (u, 196, 640), (u * .96, 232, 850)], 13, c, n=12)
    n1 = len(OBJ); box(-190, 190, -9, 9, 0, 170, c, r=8, seg=3); groupe(n1, Matrix.Translation((0, .212, .69)) @ Matrix.Rotation(math.radians(-10), 4, 'X')); groupe(n0, pose(x, y, 0, a))
def table():
    n0 = len(OBJ); lathe(0, 0, [(0, 706), (560, 706), (584, 716), (590, 728), (584, 740), (0, 740)], W, n=112); lathe(0, 0, [(0, 0), (250, 0), (258, 6), (250, 18), (70, 34), (44, 70), (40, 660), (90, 700), (90, 706)], W1, n=64); groupe(n0, pose(980, 120))
    chaise(1210, 880, -14); chaise(1800, 60, -96, W1)
    n0 = len(OBJ); lathe(0, 0, rond([(0, 0), (50, 0), (78, 70), (60, 160), (28, 214), (36, 250)]), W1, n=48); bm = bmesh.new(); rd = random.Random(3)
    for i in range(9):
        a, e, L = i * 2.4, rd.uniform(58, 84), rd.uniform(200, 330); M = tige(0, 0, 236, a, e); q = M @ Vector((L / 1e3, 0, 0)); tube([(0, 0, 236), tuple(1e3 * c for c in M @ Vector((L / 2e3, 0, .012))), tuple(1e3 * c for c in q)], 2.6, W3, n=6)
        for k in range(4): feuille(bm, tige(*[1e3 * c for c in M @ Vector((L * (.45 + .18 * k) / 1e3, 0, .006))], a + (1 if k % 2 else -1) * 1.1, 38), 74, 40, chute=.4, n=5)
    add(mesh(bm), W2, smooth=True); groupe(n0, pose(1140, 330, 740))
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (66, 0), (70, 3), (112, 17), (118, 20), (112, 22), (70, 8), (0, 6)], W, n=64); reprend(tasse, 10, 0, 52, 40, W1, W1); groupe(n0, pose(1240, -90, 740))
    rd = random.Random(5)      # crumbs, along the arc the cloth goes through, in eight bunches from one end to the other: each goes away as the cloth passes
    for k in range(8):
        n0 = len(OBJ); a0 = -17 + 3 * k
        for _ in range(7): a = math.radians(a0 + rd.uniform(-1.6, 1.6)); q = rd.gauss(975, 42); ell(-261 + q * math.cos(a), q * math.sin(a), 742, *([rd.uniform(3.5, 8)] * 2), 4, rd.choice((W3, W4, '#b9b7b3')), 10)
        groupe(n0, None, (round(-261 + 975 * math.cos(math.radians(a0))), round(975 * math.sin(math.radians(a0))), 740), .1 * (k + 1))
def evier():
    vaisselle(); rd = random.Random(8)
    n0 = len(OBJ)
    for i in range(560): a = rd.uniform(0, 6.283); r = rd.uniform(0, 1) ** .5; s = rd.uniform(4, 13) * (1.25 - .5 * r); ell(696 + 158 * r * math.cos(a), -12 + 168 * r * math.sin(a), 818 + 46 * (1 - r * r) + rd.uniform(-8, 8), s, s, s * .9, rd.choice(('#ffffff', '#fbfcfd', '#f3f6f9')), 10)
    groupe(n0, None, None, .5)
    lathe(795, 159, [(0, 812), (15, 812), (9, 840), (8, 1000), (8.5, 1202), (0, 1202)], '#e4eef6', n=18)
def lave_vaisselle():
    x0, x1, yf, H, r = 352, 952, 40, 820, 22; yb = yf + 580
    box(x0 - 20, x1 + 760, yf - 22, yb + 20, H, H + 40, W, r=6)
    for a, b, c, d, e, f in [(x0, x0 + r, yf, yb, 0, H), (x1 - r, x1, yf, yb, 0, H), (x0, x1, yb - r, yb, 0, H), (x0, x1, yf, yb, H - r, H), (x0, x1, yf, yb, 60, 60 + r)]: box(a, b, c, d, e, f, W2, r=2)
    box(x0, x1, yf + 40, yb, 0, 60, W3); box(x0 + 3, x1 - 3, yf - 700, yf - 4, 84, 112, W, r=9, seg=3); box(x0 + 40, x1 - 40, yf - 660, yf - 30, 111, 118, W2, r=5)      # its door, down
    for k in (0, 1): a = x1 + 8 + k * 372; box(a, a + 364, yf, yb, 60, H, W1, r=4); box(a + 4, a + 360, yf - 18, yf + 2, 70, H - 8, W, r=6); tube([(a + 122, yf - 18, 748), (a + 124, yf - 40, 748), (a + 240, yf - 40, 748), (a + 242, yf - 18, 748)], 6, W3, n=10)
    def panier(y0, y1, z, h):
        a, b = x0 + 48, x1 - 48
        for zz in (z, z + h): tube([(a, y0, zz), (b, y0, zz)], 4, W3, n=8); tube([(a, y1, zz), (b, y1, zz)], 4, W3, n=8); tube([(a, y0, zz), (a, y1, zz)], 4, W3, n=8); tube([(b, y0, zz), (b, y1, zz)], 4, W3, n=8)
        for i in range(13): x = lerp(a, b, i / 12); [tube([(x, y, z), (x, y, z + h)], 2.4, W3, n=6) for y in (y0, y1)]; tube([(x, y0, z), (x, y1, z)], 2.4, W3, n=6)
        for i in range(1, 11): y = lerp(y0, y1, i / 11); [tube([(x, y, z), (x, y, z + h)], 2.4, W3, n=6) for x in (a, b)]
    panier(yf - 520, yf - 20, 142, 120); panier(yf - 8, yf + 500, 470, 90)
    for i in range(8):      # plates standing in the lower rack, one slot free
        if i == 2: continue
        n0 = len(OBJ); lathe(0, 0, [(0, 0), (66, 0), (70, 3), (112, 17), (118, 20), (112, 22), (70, 8), (0, 6)], W if i % 2 else W1, n=52); groupe(n0, Matrix.Translation((.450 + .034 * i, (yf - 330) / 1e3, .272)) @ Matrix.Rotation(math.radians(62), 4, 'Z') @ Matrix.Rotation(math.radians(82), 4, 'X'))
    for i in range(6): n0 = len(OBJ); lathe(0, 0, [(34, 0), (38, 0), (36, 110), (31, 116), (0, 116)], (W, W1, W2)[i % 3], n=36); groupe(n0, pose(790 + 84 * (i % 2), yf - 440 + 150 * (i // 2), 150))
    n0 = len(OBJ); [lathe(0, 0, [(0, 9 * k), (66, 9 * k), (112, 9 * k + 17), (118, 9 * k + 20), (112, 9 * k + 22), (0, 9 * k + 8)], (W, W1)[k % 2], n=52) for k in range(6)]; groupe(n0, pose(1120, 260, H + 40)); n0 = len(OBJ); [reprend(tasse, 100 * k, 30 * (k % 2), 46, 30 * k, c, W) for k, c in enumerate((W1, W, W2))]; groupe(n0, pose(1330, 250, H + 40))
def machine(x, cote, sechoir=False):      # cote: the side its door is hung on. The front is at y = 0, the visitor's side
    L, H, P, zc, R = 298, 850, 580, 420, 172; n0 = len(OBJ); n = 64
    # the front, with its round hole
    for s in (-1, 1): box(*sorted((s * L, s * 236)), 0, 22, 60, 716, W, drop='')
    bm = bmesh.new(); bord = lambda t: 1 / max(abs(math.cos(t)) / 238, abs(math.sin(t)) / 298); C1 = [[bm.verts.new((q * math.cos(t) / 1e3, 0, (zc + q * math.sin(t)) / 1e3)) for t in [2 * math.pi * i / n for i in range(n)] for q in [lerp(R, bord(t), u)]] for u in (0, .34, .6, 1)]
    for a, b in zip(C1, C1[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y > 0]; o = add(mesh(bm), W); o.modifiers.new('s', 'SOLIDIFY').thickness = .022
    box(-L, L, 0, 22, 0, 62, W1, r=3); box(-L, L, 0, 22, 714, H, W, r=3); box(-240, 240, .5, 20, 60, 124, W)
    for a, b, c, d, e, f in [(-L, -L + 18, 10, P, 0, H), (L - 18, L, 10, P, 0, H), (-L, L, 10, P, H - 18, H), (-L, L, P - 18, P, 0, H)]: box(a, b, c, d, e, f, W, r=3)
    n1 = len(OBJ); lathe(0, 0, [(R, 0), (R - 8, 14), (R - 6, 40), (212, 60), (218, 330), (0, 334)], W3 if sechoir else W2, n=64); groupe(n1, Matrix.Translation((0, 0, zc / 1e3)) @ Matrix.Rotation(math.radians(-90), 4, 'X')); tourne(tore(R + 8, 13, W2, n=72), 0, -2, zc, 90, 'X')
    n1 = len(OBJ); tore(R + 4, 20, W, n=72); lathe(0, 0, rond([(0, -52), (60, -48), (120, -26), (150, 0)]) + [(150, 6), (0, 6)], '#d5dbe1', n=56); [r[0].data.transform(Matrix.Translation((-(R + 24) / 1e3, 0, 0))) for r in OBJ[n1:]]      # the door, hung at 0
    a = 104 if cote > 0 else 76; groupe(n1, Matrix.Translation((cote * (R + 24) / 1e3, -.012, zc / 1e3)) @ Matrix.Rotation(math.radians(a if cote > 0 else 180 - a), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X'))
    box(-262, -120, -5, 4, 752, 818, W1, r=4); plaque(lathe(0, 0, [(0, 0), (31, 0), (31, 16), (28, 20), (0, 20)], W2, n=40), 0, 0, 785); box(120, 262, -4, 4, 760, 810, '#3a3a3d', r=4); [box(136 + 24 * i, 150 + 24 * i, -5.4, -3, 780, 790, OR if i < 3 else '#6a6a6e') for i in range(5)]
    groupe(n0, pose(x, 70)); return n0
def machines():
    machine(660, -1); machine(1290, 1, True); rd = random.Random(2)
    for x, c in ((660, 9), (1290, 7)): [pillow(x + rd.uniform(-100, 100), 210 + rd.uniform(-60, 90), 300 + 26 * i, 230, 200, 90, (W, W1, W2)[i % 3], rx=rd.uniform(-30, 30), ry=rd.uniform(-25, 25), rz=rd.uniform(0, 180), p=.3, n=12) for i in range(4 if c == 9 else 3)]
    n0 = len(OBJ); [box(-150, 150, -110, 110, 36 * k, 36 * k + 33, (W1, W, W2)[k % 3], r=15, seg=4) for k in range(5)]; groupe(n0, pose(1390, 340, 850, 7)); n0 = len(OBJ); lathe(0, 0, [(0, 0), (52, 0), (56, 6), (56, 170), (30, 200), (30, 236), (0, 236)], W1, n=40); groupe(n0, pose(1080, 360, 850)); n0 = len(OBJ); lathe(0, 0, [(0, 0), (150, 0), (190, 300), (196, 306), (182, 306), (144, 10), (0, 10)], W1, n=56); [pillow(60 * math.cos(2 * i), 60 * math.sin(2 * i), 270 + 22 * i, 230, 200, 100, (W, W2, W)[i], rz=50 * i, p=.3, n=12) for i in range(3)]; groupe(n0, pose(1790, -30))
def lancer():      # one machine, facing One: it comes to press its button
    n0 = machine(0, 1); [bpy.data.objects.remove(r[0]) for r in OBJ[n0:]]; del OBJ[n0:]
    x, L, H, P = 640, 298, 850, 580; box(x, x + P, -L, L, 0, H, W, r=12, seg=3)
    def face(o, y, z): tourne(o, x, y, z, -90, 'Y'); return o      # +z of the piece looks at One
    face(tore(178, 17, W1, n=80), 0, 400); face(lathe(0, 0, [(0, -14), (166, -14), (166, 2), (0, 2)], W3, n=72), 0, 400); face(lathe(0, 0, rond([(0, 40), (70, 36), (130, 18), (164, 2)]) + [(164, -12), (0, -12)], '#d9dfe5', n=64), 0, 400)
    box(x - 1.5, x + 4, -L + 6, L - 6, 696, 699, W2); face(lathe(0, 0, [(0, 0), (34, 0), (34, 20), (31, 24), (0, 24)], W2, n=44), 190, 775)
    box(x - 4, x + 3, -250, -96, 742, 808, '#2c2c2f', r=5, seg=3); [box(x - 5.6, x - 3, -236 + 22 * i, -222 + 22 * i, 768, 782, OR if i < 4 else '#5d5d62', r=1) for i in range(6)]
    face(tore(30, 4.5, OR, n=56, m=12), 0, 775); face(lathe(0, 0, [(0, 0), (25, 0), (25, 5), (23, 7), (0, 7)], CR, n=40), 0, 775)
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (150, 0), (190, 300), (196, 306), (182, 306), (144, 10), (0, 10)], W1, n=56); [pillow(60 * math.cos(2 * i), 60 * math.sin(2 * i), 270 + 22 * i, 230, 200, 100, (W, W2, W)[i], rz=50 * i, p=.3, n=12) for i in range(3)]; groupe(n0, pose(860, 580)); n0 = len(OBJ); lathe(0, 0, [(0, 0), (52, 0), (56, 6), (56, 170), (30, 200), (30, 236), (0, 236)], W1, n=40); groupe(n0, pose(860, 150, H)); n0 = len(OBJ); [box(-150, 150, -110, 110, 36 * k, 36 * k + 33, (W, W1, W2)[k % 3], r=15, seg=4) for k in range(3)]; groupe(n0, pose(900, -110, H, 80))
def placard():
    x0, x1, y0, y1, H, e = 430, 1310, 260, 660, 2060, 22; m = (x0 + x1) / 2
    for a, b, c, d, z0, z1 in [(x0, x0 + e, y0, y1, 0, H), (x1 - e, x1, y0, y1, 0, H), (x0, x1, y1 - e, y1, 0, H), (x0, x1, y0, y1, H - e, H), (x0, x1, y0, y1, 60, 60 + e), (m - 11, m + 11, y0 + 4, y1, 60, H)]: box(a, b, c, d, z0, z1, W1, r=2)
    def poignee(x): box(x - 6, x + 6, -46, -34, 980, 1180, W3, r=5); [box(x - 5, x + 5, -38, -20, z, z + 12, W3) for z in (1000, 1148)]
    box(x0 + 10, x1 - 10, y0 + 30, y1, 0, 60, W3); n0 = len(OBJ); box(2, x1 - m - 2, -22, -1, 66, H - 4, W, r=4); poignee(38); groupe(n0, pose(m, y0))
    n0 = len(OBJ); box(2, m - x0 - 2, -22, -1, 66, H - 4, W, r=4); poignee(m - x0 - 38); groupe(n0, pose(x0, y0, 0, -50), (x0, y0, 0), .1)      # this door turns: a part of its own, around its hinge
    [box(x0 + e, m - 10, y0 + 16, y1 - e, z - 18, z, W, r=2) for z in (420, 780, 1140, 1500, 1800)]
    def pile(x, z, k, r=100):
        for i in range(k): lathe(x, 440, [(0, 10 * i), (.55 * r, 10 * i), (.95 * r, 10 * i + 15), (r, 10 * i + 18), (.95 * r, 10 * i + 20), (0, 10 * i + 8)], (W, W2)[i % 2], n=48, z=z)
    pile(740, 1500, 7); pile(740, 1140, 4, 104); [reprend(tasse, x, y, 1186, a, c, W) for x, y, a, c in ((560, 400, 30, W2), (590, 520, 0, W1))]; [lathe(x, y, [(0, 0), (34, 0), (38, 130), (33, 130), (30, 8), (0, 8)], c, n=36, z=1500) for x, y, c in ((520, 380, W2), (600, 380, W), (520, 480, W), (600, 480, W2))]
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (60, 0), (70, 10), (120, 80), (130, 100), (122, 100), (62, 18), (0, 14)], W, n=52); lathe(0, 0, [(0, 30), (60, 30), (70, 40), (116, 110), (126, 128), (118, 128), (0, 50)], W2, n=52); groupe(n0, pose(720, 430, 780)); lathe(540, 430, [(0, 0), (54, 0), (58, 5), (58, 170), (50, 178), (0, 178)], W1, n=40, z=780); [box(500 + 58 * i, 552 + 58 * i, 330, 560, 420, 660 - 26 * (i % 3), (W, W2, W1)[i % 3], r=4) for i in range(6)]; pile(720, 1800, 3, 110)
def etagere():
    x0, x1, y0, y1, H = 400, 1330, 40, 330, 1980
    for x in (x0, x1): [box(x - 13, x + 13, y - 13, y + 13, 0, H, W, r=5) for y in (y0 + 14, y1 - 14)]
    Z = [180, 560, 940, 1310, 1700]; [box(x0 - 12, x1 + 12, y0, y1, z - 26, z, W, r=6) for z in Z]; rd = random.Random(12)
    def livres(x, z, n, pen=0):
        for i in range(n): e, h = rd.uniform(26, 46), rd.uniform(200, 262); n0 = len(OBJ); box(0, e, 0, 170, 0, h, rd.choice((W, W1, W2, W2, W3)), r=3); groupe(n0, pose(x, 90, z) @ (Matrix.Rotation(math.radians(-13), 4, 'Y') if pen and i == n - 1 else Matrix())); x += e + 2 + (0 if not (pen and i == n - 2) else 4)
        return x
    lathe(590, 170, rond([(0, 0), (56, 0), (84, 70), (66, 150), (30, 190), (40, 214)]), W1, n=48, z=1310); lathe(760, 180, rond([(0, 0), (46, 0), (58, 40), (50, 92), (34, 130), (40, 150)]), W2, n=44, z=1310); livres(960, 1310, 8, 1)
    n0 = len(OBJ); box(-90, 90, -9, 9, 0, 240, W, r=4); box(-70, 70, -12, -8, 20, 220, W2); groupe(n0, pose(520, 200, 940) @ Matrix.Rotation(math.radians(-8), 4, 'X')); livres(690, 940, 9, 1); lathe(1210, 180, [(0, 0), (60, 0), (74, 60), (70, 62), (56, 8), (0, 8)], W2, n=44, z=940)
    livres(440, 560, 7, 1); n0 = len(OBJ); box(-150, 150, -110, 110, 0, 190, W1, r=16, seg=4); box(-46, 46, -114, -108, 118, 150, W3, r=6); groupe(n0, pose(1120, 180, 560)); [box(440 + 390 * i, 780 + 390 * i, 66, 310, 180, 420, (W1, W)[i], r=18, seg=4) for i in (0, 1)]
    n0 = len(OBJ); pot(84, 130, W1); bm = bmesh.new()
    for i in range(15): a = i * 2.4; L = rd.uniform(170, 300); P = [(12 * math.cos(a) + q * L * math.cos(a), 12 * math.sin(a) + q * L * .6 * math.sin(a), 122 + 100 * q * 1.6 - 300 * q * q) for q in (0, .33, .66, 1)]; tube(P, 2.4, W3, n=5); [feuille(bm, tige(*P[k], a + s * .7, 10 - 40 * k), 70, 44, chute=.5, n=5) for k in (1, 2, 3) for s in (-1, 1)]
    add(mesh(bm), W, smooth=True); groupe(n0, pose(1160, 180, 1700)); n0 = len(OBJ); [box(-130, 130, -90, 90, 30 * k, 30 * k + 28, (W2, W)[k], r=4) for k in (0, 1)]; groupe(n0, pose(900, 180, 1700, 6))
def garde():
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (30, 0), (34, 6), (62, 10), (70, 22), (70, 44), (62, 50), (0, 50)], W, n=64); [lathe(0, 0, [(40, 8), (42, 5), (44, 8)], W3, n=48)]; lathe(26, -40, [(0, 4), (5, 4), (5, 9), (0, 9)], OR, n=16); groupe(n0, pose(930, 0, 1900))
FORMES = dict(brosse=brosse, raclette=raclette, chiffon=chiffon, eponge=eponge, plumeau=plumeau_, assiette=assiette, serviette=linge_)
SCENES = dict(jouets=jouets, wc=wc, vitre=vitre, miroir=miroir, table=table, evier=evier, lave_vaisselle=lave_vaisselle, machines=machines, lancer=lancer, placard=placard, etagere=etagere, garde=garde)
