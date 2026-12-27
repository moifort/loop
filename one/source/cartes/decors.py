"""The rooms and the tools of the cards, one file each. Run by film/decors.py, whose helpers it uses: python film/decors.py ../cartes --cartes [--seul=vitre,lingette]

In mm, One stands at 0 and looks towards +x; its base ends at x = 325, y = -135 to 135. Its shoulder is above 0, 1245 mm high once unfolded, and its hand reaches 880 mm from there.
The tools: +x goes out of the hand, except those of the magnet.
"""
def plaque(o, x, y, z, axe='X', a=90): return tourne(o, x, y, z, a, axe)

# ---------- the tools ----------
# held by a magnet on the flat of the gripper, the lid of its motor: 0 is the middle of that flat, +x goes to the fingertips, +z out of it, to what is wiped
def aimant(): box(-26, 26, -17, 17, 0, 6, CR, r=5, seg=3)
def lingette(R=76):      # it wipes at z = 27
    aimant(); lathe(0, 0, [(0, 6), (R - 16, 6), (R - 10, 8), (R - 10, 14), (0, 14)], CR, n=72); lathe(0, 0, [(0, 12), (R - 9, 12), (R - 3, 14), (R, 19), (R - 2, 24), (R - 7, 27), (0, 27)], OR, n=72)
    for i in range(52): a = 2 * math.pi * i / 52; ell((R - 1.5) * math.cos(a), (R - 1.5) * math.sin(a), 19 + 2 * math.sin(5 * i), 4.6, 4.6, 7, OR, 10)
def plumeau():      # a long one, that goes 19 cm further than the fingers. It wipes at z = 34, from x = 100 to 300
    aimant(); box(-22, 296, -12, 12, 6, 13, CR, r=3); rd = random.Random(7)
    for c, k in ((OR, 0), ('#ff7a3d', 1), ('#ee4a08', 2)):
        bm = bmesh.new()
        for i in range(k, 520, 3):
            h = i / 519; a = i * 2.39996; L = (33 if h < .93 else 30) * rd.uniform(.86, 1.1); e = lerp(84, 58, h ** 4) + rd.uniform(-10, 10)
            feuille(bm, Matrix.Translation((lerp(92, 292, h) / 1e3, 0, .012)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(-math.radians(e), 4, 'Y'), L, 15, pli=.5, chute=.25, n=4, bout=.8)
        for v in bm.verts: v.co.z = min(v.co.z, .034 - rd.uniform(0, .0015)); v.co.z = max(v.co.z, -.004)
        add(mesh(bm), c, smooth=True)
def linge_(R=122):      # a square towel fresh out of the drum, picked up by its middle, its corners hanging. +x is down
    n, m = 168, 30; bm = bmesh.new(); V = []
    for i in range(m + 1):
        s = i / m; row = []
        for j in range(n):
            t = 2 * math.pi * j / n; c = math.cos(4 * t + .6); pli = math.sin(6 * t + 1.6 * math.sin(2 * t) + 1.2 * s) + .35 * math.sin(11 * t + 2 + 2 * s); r = R * s * (1 + .10 * c + .05 * math.sin(3 * t + 1)) * (1 - .05 * pli * s)
            row.append(bm.verts.new(((-20 * math.exp(-(s / .15) ** 2) - 2 + (74 + 15 * c) * s ** 2 + 16 * pli * s ** 1.1 * (1 - .3 * s)) / 1e3, r * math.cos(t) / 1e3, .86 * r * math.sin(t) / 1e3)))
        V.append(row)
    for i in range(m):
        for j in range(n): bm.faces.new((V[i][j], V[i][(j + 1) % n], V[i + 1][(j + 1) % n], V[i + 1][j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); add(mesh(bm), OR, smooth=True)
    k = OBJ[-1][0].modifiers.new('s', 'SOLIDIFY'); k.thickness = .007; k = OBJ[-1][0].modifiers.new('b', 'BEVEL'); k.width = .0025; k.segments = 2; k.limit_method = 'ANGLE'; k.angle_limit = math.radians(60)

# ---------- the rooms ----------
# small things only, lying about, and the basket they go into: wide, low and nearly empty, its bottom can be seen
def panier(x, y, r0=162, r1=190, h=126, n=7, vide=False):      # coiled rope, two handles
    n0 = len(OBJ); e = h / n; p = [(0, 0), (r0 - 8, 0)]
    for i in range(n): r = lerp(r0, r1, (i / (n - 1)) ** .8); p += [(r - 7 + 9 * math.sin(math.radians(a)), e * i + e / 2 - e / 2 * math.cos(math.radians(a))) for a in (30, 70, 110, 150)]
    lathe(0, 0, p + [(r1 - 10, h + 1), (r1 - 18, h - 6), (r0 - 16, 14), (0, 12)], W1, n=60)
    for s in (-1, 1): tube([(s * (r1 - 2), -46, h - 30), (s * (r1 + 4), -44, h + 6), (s * (r1 + 5), -24, h + 34), (s * (r1 + 5), 24, h + 34), (s * (r1 + 4), 44, h + 6), (s * (r1 - 2), 46, h - 30)], 7, W3, n=12)
    if not vide: n1 = len(OBJ); box(-27, 27, -27, 27, 0, 54, W, r=6, seg=3); groupe(n1, pose(-40, 104, 12, 24)); n1 = len(OBJ); tore(30, 10, W2, 30, 10); groupe(n1, pose(48, 100, 22))
    groupe(n0, pose(x, y, 0, 14))
def jouets():
    panier(470, -470); rd = random.Random(5)
    n0 = len(OBJ); ell(0, 0, 118, 88, 78, 112, W); ell(0, -10, 285, 82, 74, 76, W); ell(0, -76, 268, 36, 26, 28, W1, 18); ell(0, -99, 278, 12, 9, 9, W4, 12)      # a bear, as in the film, but a small one
    for s in (-1, 1): ell(62 * s, 0, 350, 32, 20, 32, W, 16); ell(62 * s, -14, 350, 19, 10, 19, W2, 16); ell(30 * s, -74, 304, 8, 6, 9, W4, 8); ell(82 * s, -56, 38, 42, 80, 40, W, 16); ell(82 * s, -132, 40, 27, 8, 27, W2, 16); ell(100 * s, -22, 165, 34, 38, 66, W, 16)
    groupe(n0, pose(610, 300, 0, 12, .62))
    n0 = len(OBJ); disque(62, 12, W2); lathe(0, 0, [(0, 12), (9, 12), (9, 150), (0, 150)], W1, n=20); ell(0, 0, 158, 19, 19, 19, W, 16)      # rings on a stick
    for i, c in enumerate((W, W3, W, W2)): n1 = len(OBJ); tore(44 - 6 * i, 15.5 - 1.2 * i, c, 32, 10); groupe(n1, pose(0, 0, 28 + 29 * i))
    groupe(n0, pose(-560, 260))
    n0 = len(OBJ); ell(0, 0, 37, 54, 38, 37, W); ell(-50, 0, 58, 17, 15, 12, W, 16); ell(33, 0, 88, 27, 26, 26, W); ell(62, 0, 84, 14, 13, 6, W3, 16)      # a duck
    for s in (-1, 1): ell(46, 19 * s, 96, 4, 4, 4, W4, 8); ell(-8, 34 * s, 42, 28, 9, 17, W1, 16)
    groupe(n0, pose(-480, -300, 0, -30))
    n0 = len(OBJ); box(-78, 78, -35, 35, 16, 50, W, r=12, seg=4); box(-46, 34, -30, 30, 44, 80, W1, r=13, seg=4)      # a car
    for u in (-46, 46):
        for v in (-34, 34): tourne(lathe(0, 0, [(0, -7), (17, -7), (20, -4), (20, 4), (17, 7), (0, 7)], W3, n=28), u, v, 20, 90, 'X')
    groupe(n0, pose(840, -240, 0, -32))
    for x, y, z, a, s, c in ((860, 330, 0, 18, 66, W), (944, 360, 0, -12, 66, W2), (898, 344, 66, 40, 66, W1), (-250, -560, 0, 28, 58, W)): n0 = len(OBJ); box(-s / 2, s / 2, -s / 2, s / 2, 0, s, c, r=6, seg=3); groupe(n0, pose(x, y, z, a))
    n0 = len(OBJ); tube([(0, 150, 0), (0, 90, 0), (0, 40, 0), (6, 6, 0), (44, 0, 0), (92, -4, 0)], 34, W, n=16); ell(92, -4, 0, 40, 34, 34, W2, 18); ell(8, 10, 0, 36, 36, 34, W2, 18); tube([(0, 176, 0), (0, 132, 0)], 38, W2, n=16); groupe(n0, pose(-620, -520, 14, -70) @ Matrix.Diagonal((1, 1, .4, 1)))      # a sock
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.041)      # a sheet of paper, crumpled
    for v in bm.verts: v.co *= rd.uniform(.8, 1.08)
    add(mesh(bm), W); groupe(len(OBJ) - 1, pose(-690, -60, 36))
    for x, y, a, c in ((800, -560, 24, W3), (860, -536, -16, W2)): n0 = len(OBJ); tourne(lathe(0, 0, [(0, -64), (6, -64), (6, 48), (1.6, 66), (0, 66)], c, n=6), 0, 0, 6, 90, 'Y'); groupe(n0, pose(x, y, 0, a))      # pencils

def fenetre(x0, x1, z0, z1, y, e=54, croix=True):      # a frame, its glass, seen from the room
    for a, b, c, d in [(x0 - e, x1 + e, z1, z1 + e), (x0 - e, x1 + e, z0 - e, z0), (x0 - e, x0, z0, z1), (x1, x1 + e, z0, z1)]: box(a, b, y - 8, y + 70, c, d, W, r=7)
def vitre():      # its glass is clean: the haze on it is laid by the page, which wipes it off
    x0, x1, z0, z1, y = -420, 860, 560, 2120, 520; fenetre(x0, x1, z0, z1, y); m = 220; box(m - 30, m + 30, y - 4, y + 60, z0, z1, W, r=7); box(x0 - 110, x1 + 110, y - 120, y + 40, z0 - 100, z0 - 54, W, r=9)
    n0 = len(OBJ)
    for a, b in ((x0, m - 30), (m + 30, x1)):
        bm = bmesh.new(); V = [[bm.verts.new((x / 1e3, (y + 22) / 1e3, lerp(z0, z1, i / 24) / 1e3)) for x in (a, b)] for i in range(25)]; [bm.faces.new((p[0], p[1], q[1], q[0])) for p, q in zip(V, V[1:])]
        o = add(mesh(bm), W); peint(o.data, lambda c, nn: '#%02x%02x%02x' % tuple(round(lerp(p, q, (c.z - z0) / (z1 - z0))) for p, q in zip((253, 254, 255), (226, 238, 249))))
    groupe(n0, None, None, 9)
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
    rd = random.Random(5)      # crumbs, in small heaps along the way of the cloth (TABLE, in cartes.js): each goes away under it
    for k in range(2):
        for i in range(7):
            n0 = len(OBJ); r0 = 985 - 140 * k; a0 = math.radians(lerp(13, -9, (i + .5) / 7)); x, y = -261 + r0 * math.cos(a0), r0 * math.sin(a0)
            for _ in range(7): a, q = rd.uniform(0, 6.283), 44 * rd.uniform(0, 1) ** .6; ell(x + q * math.cos(a), y + q * math.sin(a), 742, *([rd.uniform(3.5, 8)] * 2), 4, rd.choice((W3, W4, '#b9b7b3')), 10)
            groupe(n0, None, (round(x), round(y), 740), .1 * (7 * k + i + 1))
def cuve(ev, FD, H, col=W1):      # a basin, its corners rounded, under a hole of the worktop
    bm = bmesh.new(); r = 42
    def bord(d, z): return [bm.verts.new((x / 1e3, y / 1e3, z / 1e3)) for cx, cy, a0 in [(ev[1] - r, ev[3] - r, 0), (ev[0] + r, ev[3] - r, 90), (ev[0] + r, ev[2] + r, 180), (ev[1] - r, ev[2] + r, 270)] for x, y in [(cx + (r - d) * math.cos(math.radians(a0 + 15 * i)), cy + (r - d) * math.sin(math.radians(a0 + 15 * i))) for i in range(7)]]
    V = [bord(-18, H + .6), bord(0, H + .6), bord(3, H - 3), bord(6, FD + 60), bord(8, FD + 18), bord(14, FD + 5), bord(27, FD)]; N = len(V[0])
    for p, q in zip(V, V[1:]):
        for i in range(N): bm.faces.new((p[i], p[(i + 1) % N], q[(i + 1) % N], q[i]))
    bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    add(mesh(bm), col, smooth=True).modifiers.new('e', 'EDGE_SPLIT').split_angle = math.radians(50)
def assiette(R=118, col=W): lathe(0, 0, [(0, 0), (66, 0), (70, 3), (R - 6, 17), (R, 20), (R - 6, 22), (70, 8), (0, 6)], col, n=52)
def lave_vaisselle():      # as in the simulator of the bench (robot/nano-s.html, Remplir le lave-vaisselle): the sink in front of the axis of J2, at (315, -154), the dishwasher on its left, open, its lower rack out
    H, e, yf, yb, r = 900, 40, 570, 1160, 22; x0, x1, X0, X1 = -640, -40, -690, 740; ev = (72, 558, 612, 1010); FD = 750
    for a, b, c, d, f in [(X0, ev[0], yf - 40, yb, 'zX'), (ev[1], X1, yf - 40, yb, 'zx'), (ev[0], ev[1], yf - 40, ev[2], 'zxX'), (ev[0], ev[1], ev[3], yb, 'zxX')]: box(a, b, c, d, H - e, H, W, drop=f)
    cuve(ev, FD, H); lathe(315, 900, [(0, 3), (30, 3), (34, 0)], W3, z=FD, n=32)
    n0 = len(OBJ); tube([(0, 0, 0), (0, 0, 180), (0, 0, 290), (0, -20, 352), (0, -90, 372), (0, -158, 346), (0, -168, 296), (0, -168, 262)], 14, W3, n=16); lathe(0, 0, [(0, 0), (30, 0), (30, 10), (15, 18)], W3, n=28); tube([(0, 0, 56), (32, 0, 62), (78, 0, 82)], 7, W3, n=10); groupe(n0, pose(196, 1084, H))
    for a, b, c, d, z0, z1 in [(X0, x0, yf, yb, 0, H - e), (x1, x1 + 24, yf, yb, 0, H - e), (X1 - 24, X1, yf, yb, 0, H - e), (x1, X1, yb - 20, yb, 0, H - e)]: box(a, b, c, d, z0, z1, W1, r=2)      # the cupboard under the sink, its two doors
    box(x0, X1 - 10, yf + 40, yb, 0, 84, W3); u = (X1 - x1 - 8) / 2
    for k in (0, 1): a = x1 + 4 + k * u; box(a + 2, a + u - 2, yf - 20, yf, 90, H - e - 8, W, r=6); m = a + u / 2; tube([(m - 60, yf - 20, 790), (m - 58, yf - 42, 790), (m + 58, yf - 42, 790), (m + 60, yf - 20, 790)], 6, W3, n=10)
    for a, b, c, d, z0, z1 in [(x0, x0 + r, yf, yb, 84, H - e), (x1 - r, x1, yf, yb, 84, H - e), (x0, x1, yb - r, yb, 84, H - e), (x0, x1, yf, yb, H - e - 14, H - e), (x0, x1, yf, yb, 84, 84 + r)]: box(a, b, c, d, z0, z1, W2, r=2)      # the dishwasher, and its door, down
    box(x0 + 3, x1 - 3, -26, yf - 4, 76, 116, W, r=9, seg=3); box(x0 + 34, x1 - 34, 14, yf - 24, 115, 122, W2, r=5)
    def rayon(y0, y1, z, h, a=x0 + 56, b=x1 - 56):
        for zz in (z, z + h): tube([(a, y0, zz), (b, y0, zz)], 4.5, W3, n=8); tube([(a, y1, zz), (b, y1, zz)], 4.5, W3, n=8); tube([(a, y0, zz), (a, y1, zz)], 4.5, W3, n=8); tube([(b, y0, zz), (b, y1, zz)], 4.5, W3, n=8)
        for i in range(15): x = lerp(a, b, i / 14); [tube([(x, y, z), (x, y, z + h)], 2.4, W3, n=6) for y in (y0, y1)]; tube([(x, y0, z), (x, y1, z)], 2.6, W3, n=6)
        for i in range(1, 11): y = lerp(y0, y1, i / 11); [tube([(x, y, z), (x, y, z + h)], 2.4, W3, n=6) for x in (a, b)]
    rayon(70, 556, 234, 92); rayon(yf + 14, yb - 50, 552, 80)
    for x in (x0 + 62, x1 - 62):
        for y in (150, 480): tourne(lathe(0, 0, [(0, -8), (27, -8), (30, -5), (30, 5), (27, 8), (0, 8)], W2, n=32), x, y, 152, 90, 'Y'); tube([(x, y, 152), (x, y, 234)], 5, W3, n=8)
    for i in range(5): n0 = len(OBJ); assiette(col=(W, W1)[i % 2]); groupe(n0, Matrix.Translation((-.5 + .036 * i, .43, .352)) @ Matrix.Rotation(math.radians(82), 4, 'Y'))      # plates standing at the back, and room for the mug in front
    for i in range(5): x, y, c = [(-540, 700, W), (-440, 690, W2), (-340, 700, W1), (-240, 690, W), (-140, 700, W2)][i]; lathe(x, y, [(34, 0), (38, 0), (36, 104), (31, 110), (0, 110)], c, n=36, z=556)
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (40, 0), (44, 5), (80, 58), (84, 66), (79, 66), (42, 12), (0, 9)], W, n=48); groupe(n0, pose(462, 815, FD))
    lathe(640, 1050, [(0, 0), (36, 0), (40, 6), (40, 128), (26, 150), (13, 158), (13, 176), (0, 176)], W1, n=40, z=H); tube([(640, 1050, H + 174), (640, 1050, H + 196), (640, 1036, H + 204), (640, 1000, H + 200)], 6, W3, n=10)
def machine(x, y, ouvre):      # its front is at y, on the visitor's side, its door hung on the right, open by so many degrees
    L, H, P, zc, R = 298, 850, 580, 420, 172; n0 = len(OBJ); n = 64
    # the front, in one piece, with its round hole
    A = sorted({*[2 * math.pi * i / n for i in range(n)], *[math.atan2(z - zc, x) % (2 * math.pi) for x in (-L, L) for z in (62, H)]}); n2 = len(A); bord = lambda t: min(L / max(abs(math.cos(t)), 1e-9), (H - zc if math.sin(t) > 0 else zc - 62) / max(abs(math.sin(t)), 1e-9))
    bm = bmesh.new(); C1 = [[bm.verts.new((q * math.cos(t) / 1e3, 0, (zc + q * math.sin(t)) / 1e3)) for t in A for q in [lerp(R, bord(t), u)]] for u in (0, .12, .34, .66, 1)]
    for a, b in zip(C1, C1[1:]):
        for i in range(n2): bm.faces.new((a[i], a[(i + 1) % n2], b[(i + 1) % n2], b[i]))
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y > 0]; add(mesh(bm), W).modifiers.new('s', 'SOLIDIFY').thickness = .012
    box(-L, L, 0, 22, 0, 60, W1, r=3); box(-L + 6, L - 6, -1.4, 1, 712, 715, W2)
    for a, b, c, d, e, f in [(-L, -L + 18, 10, P, 0, H), (L - 18, L, 10, P, 0, H), (-L, L, 10, P, H - 18, H), (-L, L, P - 18, P, 0, H)]: box(a, b, c, d, e, f, W, r=3)
    n1 = len(OBJ); lathe(0, 0, [(R, 0), (R - 8, 14), (R - 6, 40), (212, 60), (218, 330), (0, 334)], W2, n=64); groupe(n1, Matrix.Translation((0, 0, zc / 1e3)) @ Matrix.Rotation(math.radians(-90), 4, 'X')); tourne(tore(R + 8, 13, W2, n=72), 0, -2, zc, 90, 'X')
    n1 = len(OBJ); tore(R + 4, 20, W, n=72); lathe(0, 0, rond([(0, -52), (60, -48), (120, -26), (150, 0)]) + [(150, 6), (0, 6)], '#d5dbe1', n=56); [r[0].data.transform(Matrix.Translation((-(R + 24) / 1e3, 0, 0))) for r in OBJ[n1:]]      # the door, hung at 0
    groupe(n1, Matrix.Translation(((R + 24) / 1e3, -.012, zc / 1e3)) @ Matrix.Rotation(math.radians(ouvre), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X'))
    box(-262, -120, -5, 4, 752, 818, W1, r=4); plaque(lathe(0, 0, [(0, 0), (31, 0), (31, 16), (28, 20), (0, 20)], W2, n=40), 0, 0, 785); box(120, 262, -4, 4, 760, 810, '#3a3a3d', r=4); [box(136 + 24 * i, 150 + 24 * i, -5.4, -3, 780, 790, OR if i < 3 else '#6a6a6e') for i in range(5)]
    groupe(n0, pose(x, y))
def buanderie():      # as in the simulator of the bench (robot/nano-s.html, Vider la machine à laver): the axis of J2 at (261, 0), the front 705 mm from it, the basket on its left
    machine(261, 705, 150); rd = random.Random(2)
    [pillow(261 + x, 860 + y, z, w, 190, h, c, rz=a, rx=b, p=.3, n=12) for x, y, z, w, h, c, a, b in ((-50, 20, 244, 200, 70, W, 20, 6), (62, 30, 250, 190, 74, W1, -30, -8), (0, 90, 270, 230, 90, W2, 70, 0))]
    n0 = len(OBJ); [box(-150, 150, -110, 110, 36 * k, 36 * k + 33, (W1, W, W2)[k % 3], r=15, seg=4) for k in range(3)]; groupe(n0, pose(290, 1000, 850, 7))
    n0 = len(OBJ); panier(0, 0, 168, 192, 176, 9, vide=True); [pillow(66 * math.cos(2.1 * i), 60 * math.sin(2.1 * i), 60 + 8 * i, 200, 180, 84, (W, W2, W1)[i], rz=50 * i, p=.3, n=12) for i in range(3)]; groupe(n0, pose(-222, 405, 0, 40))
def lancer():      # one machine, facing One: it comes to press its button
    x, L, H, P = 640, 298, 850, 580; box(x, x + P, -L, L, 0, H, W, r=12, seg=3)
    def face(o, y, z): tourne(o, x, y, z, -90, 'Y'); return o      # +z of the piece looks at One
    face(tore(178, 17, W1, n=80), 0, 400); face(lathe(0, 0, [(0, -14), (166, -14), (166, 2), (0, 2)], W3, n=72), 0, 400); face(lathe(0, 0, rond([(0, 40), (70, 36), (130, 18), (164, 2)]) + [(164, -12), (0, -12)], '#d9dfe5', n=64), 0, 400)
    box(x - 1.5, x + 4, -L + 6, L - 6, 696, 699, W2); face(lathe(0, 0, [(0, 0), (34, 0), (34, 20), (31, 24), (0, 24)], W2, n=44), 190, 775)
    box(x - 4, x + 3, -250, -96, 742, 808, '#2c2c2f', r=5, seg=3); [box(x - 5.6, x - 3, -236 + 22 * i, -222 + 22 * i, 768, 782, OR if i < 4 else '#5d5d62', r=1) for i in range(6)]
    face(tore(30, 4.5, OR, n=56, m=12), 0, 775); face(lathe(0, 0, [(0, 0), (25, 0), (25, 5), (23, 7), (0, 7)], CR, n=40), 0, 775)
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (150, 0), (190, 300), (196, 306), (182, 306), (144, 10), (0, 10)], W1, n=56); [pillow(60 * math.cos(2 * i), 60 * math.sin(2 * i), 270 + 22 * i, 230, 200, 100, (W, W2, W)[i], rz=50 * i, p=.3, n=12) for i in range(3)]; groupe(n0, pose(860, 580)); n0 = len(OBJ); lathe(0, 0, [(0, 0), (52, 0), (56, 6), (56, 170), (30, 200), (30, 236), (0, 236)], W1, n=40); groupe(n0, pose(860, 150, H)); n0 = len(OBJ); [box(-150, 150, -110, 110, 36 * k, 36 * k + 33, (W, W1, W2)[k % 3], r=15, seg=4) for k in range(3)]; groupe(n0, pose(900, -110, H, 80))
def garde():
    disque(330, 18, W, n=96, z=1980); n0 = len(OBJ); lathe(0, 0, [(0, 0), (30, 0), (34, 6), (62, 10), (70, 22), (70, 44), (62, 50), (0, 50)], W1, n=64); lathe(0, 0, [(40, 8), (42, 5), (44, 8)], W3, n=48); lathe(0, 0, [(0, -3), (8, -3), (10, 1), (0, 1)], OR, n=24); groupe(n0, pose(0, 0, 1930)); groupe(0, pose(680, 0))
def placard():      # its left door is open: a part of its own, around its hinge
    x0, x1, y0, y1, H, e = 430, 1310, 260, 660, 2060, 22; m = (x0 + x1) / 2
    for a, b, c, d, z0, z1 in [(x0, x0 + e, y0, y1, 0, H), (x1 - e, x1, y0, y1, 0, H), (x0, x1, y1 - e, y1, 0, H), (x0, x1, y0, y1, H - e, H), (x0, x1, y0, y1, 60, 60 + e), (m - 11, m + 11, y0 + 4, y1, 60, H)]: box(a, b, c, d, z0, z1, W1, r=2)
    def poignee(x): box(x - 6, x + 6, -46, -34, 980, 1180, W3, r=5); [box(x - 5, x + 5, -38, -20, z, z + 12, W3) for z in (1000, 1148)]
    box(x0 + 10, x1 - 10, y0 + 30, y1, 0, 60, W3); n0 = len(OBJ); box(2, x1 - m - 2, -22, -1, 66, H - 4, W, r=4); poignee(38); groupe(n0, pose(m, y0))
    n0 = len(OBJ); box(2, m - x0 - 2, -22, -1, 66, H - 4, W, r=4); poignee(m - x0 - 38); groupe(n0, pose(x0, y0, 0, -50), (x0, y0, 0), .1)
    [box(x0 + e, m - 10, y0 + 16, y1 - e, z - 18, z, W, r=2) for z in (420, 780, 1140, 1500, 1800)]
    def pile(x, z, k, r=100):
        for i in range(k): lathe(x, 440, [(0, 10 * i), (.55 * r, 10 * i), (.95 * r, 10 * i + 15), (r, 10 * i + 18), (.95 * r, 10 * i + 20), (0, 10 * i + 8)], (W, W2)[i % 2], n=48, z=z)
    pile(740, 1500, 7); pile(740, 1140, 4, 104); [reprend(tasse, x, y, 1186, a, c, W) for x, y, a, c in ((560, 400, 30, W2), (590, 520, 0, W1))]; [lathe(x, y, [(0, 0), (34, 0), (38, 130), (33, 130), (30, 8), (0, 8)], c, n=36, z=1500) for x, y, c in ((520, 380, W2), (600, 380, W), (520, 480, W), (600, 480, W2))]
    n0 = len(OBJ); lathe(0, 0, [(0, 0), (60, 0), (70, 10), (120, 80), (130, 100), (122, 100), (62, 18), (0, 14)], W, n=52); lathe(0, 0, [(0, 30), (60, 30), (70, 40), (116, 110), (126, 128), (118, 128), (0, 50)], W2, n=52); groupe(n0, pose(720, 430, 780)); lathe(540, 430, [(0, 0), (54, 0), (58, 5), (58, 170), (50, 178), (0, 178)], W1, n=40, z=780); [box(500 + 58 * i, 552 + 58 * i, 330, 560, 420, 660 - 26 * (i % 3), (W, W2, W1)[i % 3], r=4) for i in range(6)]; pile(720, 1800, 3, 110)
def canape():      # as in the simulator of the bench (robot/nano-s.html, Canapé, approche latérale): 12 cm under it, its front 323 mm from the axis of J2, which ends at (0, 0). Seen from its end
    n0 = len(OBJ); x0, x1, y0, y1 = 323, 1123, -330, 1390      # its front is at x0, its near end at y0
    [lathe(x, y, [(0, 0), (15, 0), (22, 122), (0, 122)], W3, n=24) for x in (x0 + 62, x1 - 62) for y in (y0 + 62, y1 - 62)]
    box(x0 + 12, x1 - 8, y0 + 14, y1 - 14, 120, 300, W1, r=26, seg=4); box(x1 - 210, x1, y0 + 30, y1 - 30, 128, 800, W, r=70, seg=5)
    for a, b in ((y0, y0 + 190), (y1 - 190, y1)): box(x0, x1 - 6, a, b, 120, 590, W, r=74, seg=5)
    k = (y1 - y0 - 380) / 2
    for i in (0, 1): y = y0 + 190 + k * (i + .5); pillow(x0 + 300, y, 350, k - 4, 640, 210, W, rz=90, p=.16, n=20); pillow(x1 - 250, y, 610, k - 8, 430, 230, W, rx=76, rz=-90, p=.24, n=20)
    for y, a, b, c in ((y0 + 330, -80, -16, W2), (y1 - 330, -98, -14, W3)): n1 = len(OBJ); coussin(c, W); groupe(n1, pose(x1 - 350, y, 440, a) @ Matrix.Rotation(math.radians(b), 4, 'X'))
def tapis():      # the front door, and the mat: three pairs, and one of them waits for its other shoe. That one goes to (300, -444)
    n0 = len(OBJ); L, h = 900, 2060
    for a, b, c, d in [(-L / 2 - 80, -L / 2, 0, h + 80), (L / 2, L / 2 + 80, 0, h + 80), (-L / 2, L / 2, h, h + 80)]: box(a, b, -60, 60, c, d, W, r=8)
    box(-L / 2 + 4, L / 2 - 4, -24, 24, 8, h - 4, W, r=5)
    for a, b, c, d in [(-370, -30, 170, 760), (30, 370, 170, 760), (-370, -30, 850, 1250), (30, 370, 850, 1250)]: box(a, b, -36, -18, c, d, W, r=9, seg=3)
    tourne(tore(205, 17, W), 0, -24, 1620, 90, 'X'); tourne(disque(200, 6, W3), 0, -22, 1620, 90, 'X'); box(-90, 90, -46, -36, 1030, 1078, W3, r=4); ell(-392, -78, 1000, 34, 30, 34, W2); tourne(lathe(0, 0, [(12, 0), (12, 60)], W2, n=16), -392, -20, 1000, 90, 'X')
    groupe(n0, pose(980, 700, 0, -4)); box(200, 1000, -620, -330, 0, 1.5, W2)
    n0 = len(OBJ); chaussure(0); groupe(n0, pose(300 + 104, -444, 61.5, -90))
    for x, c in ((585, W), (845, W3)): [reprend(chaussure, x + 49 * s, -440, 61.5, -90 + 3 * s, c, W1, fin=0) for s in (-1, 1)]
def bibliotheque():      # its front is at y = 400. One dusts the books of the fourth shelf, 1236 mm high, from the axis of J2 at (600, -466), 128 mm under the next one
    x0, x1, y0, y1, H, e = 150, 1050, 400, 690, 2010, 24; Z = [90, 394, 698, 1002, 1390, 1700]; rd = random.Random(9)
    for a, b, c, d, p, q in [(x0, x0 + e, y0, y1, 0, H), (x1 - e, x1, y0, y1, 0, H), (x0, x1, y1 - 12, y1, 0, H), (x0, x1, y0, y1, H - e, H), (x0 + e, x1 - e, y0 + 16, y1, 0, Z[0] - e)]: box(a, b, c, d, p, q, W, r=2)
    [box(x0 + e, x1 - e, y0 + 4, y1 - 12, z - e, z, W, r=2) for z in Z]
    def livres(x, fin, z, h0, h1, pen=0):      # a row of them, the last one leaning
        while True:
            w = rd.uniform(22, 46)
            if x + w > fin: break
            n0 = len(OBJ); h, p = rd.uniform(h0, h1), rd.uniform(150, 190); c = rd.choice((W, W, W1, W2, W2, W3)); box(0, w, 0, p, 0, h, c, r=2.5); dos = rd.random()
            if dos < .6: box(3, w - 3, -.8, 1, h * .74, h * .82, (W3, W)[c in (W2, W3)])
            groupe(n0, pose(x, y0 + 26, z)); x += w + 1.2
        if pen: n0 = len(OBJ); box(0, 28, 0, 170, 0, h1 - 6, W1, r=2.5); groupe(n0, pose(x + 2, y0 + 26, z) @ Matrix.Rotation(math.radians(-12), 4, 'Y')); x += 90
        return x
    livres(x0 + e + 2, x1 - e - 2, 1002, 226, 234)
    livres(x0 + e + 2, 560, 1390, 190, 262, 1); lathe(790, 540, rond([(0, 0), (56, 0), (84, 70), (66, 150), (30, 190), (40, 214)]), W1, n=48, z=1390); lathe(930, 560, rond([(0, 0), (46, 0), (58, 40), (50, 92), (34, 130), (40, 150)]), W2, n=44, z=1390)
    [box(200 + 300 * i, 470 + 300 * i, y0 + 24, y1 - 30, 1700, 1900, (W1, W, W2)[i % 3], r=16, seg=4) for i in range(2)]; livres(830, x1 - e - 2, 1700, 200, 250)
    livres(x0 + e + 2, 760, 698, 190, 256, 1); n0 = len(OBJ); [box(-105, 105, -80, 80, 34 * k, 34 * k + 32, (W2, W, W1)[k], r=3) for k in range(3)]; groupe(n0, pose(935, 530, 698, 4))
    lathe(290, 530, [(0, 0), (60, 0), (74, 60), (70, 62), (56, 8), (0, 8)], W2, n=44, z=394); livres(420, x1 - e - 2, 394, 190, 256)
    [box(190 + 285 * i, 455 + 285 * i, y0 + 20, y1 - 30, 90, 330, (W2, W1, W)[i], r=16, seg=4) for i in range(3)]
    for k in range(17):      # the dust on them, in small heaps: each goes away under the duster
        n0 = len(OBJ); a = math.radians(90 + lerp(19, -17, (k + .5) / 17) + rd.uniform(-.5, .5)); r = 981 + rd.uniform(-66, 30); x, y = 600 + r * math.cos(a), -466 + r * math.sin(a)
        for _ in range(34): b, q = rd.uniform(0, 6.283), rd.uniform(0, 1) ** .6; ell(x + 23 * q * math.cos(b), y + 74 * q * math.sin(b), 1235, rd.uniform(1.6, 5), rd.uniform(1.6, 5), rd.uniform(2, 3.4), rd.choice((W4, '#a3a19d', '#b9b7b3')), 6)
        groupe(n0, None, (round(x), round(y), 1236), .1 * (k + 1))
def chemise(col, l=640, pl=0):      # a tee-shirt on its hanger, facing y, the hook at 0
    n, m = 20, 27; bm = bmesh.new(); V = {}; Z = [(0, 62), (26, 96), (58, 176), (84, 226), (110, 246), (262, 262), (268, 208), (l, 214)]
    def large(z): i = max(1, next(k for k, p in enumerate(Z) if p[0] >= z - 1e-6)); (a, b), (c, d) = Z[i - 1], Z[i]; return lerp(b, d, (z - a) / (c - a))
    for i in range(m + 1):
        z = l * i / m; w = large(z)
        for j in range(n + 1):
            u = 2 * j / n - 1; x = u * w; pli = (z / l) ** 1.2 * (11 * math.sin(x / 27 + pl) + 7 * math.sin(x / 15 + 2 * pl + z / 210)); e = (16 - 6 * z / l) * math.sqrt(max(0, 1 - u ** 4))
            for k in ((0, 1) if abs(u) < 1 else (0,)): V[k, i, j] = bm.verts.new((x / 1e3, (pli + (e, -e)[k]) / 1e3, (-70 - z) / 1e3))
    v = lambda k, i, j: V.get((k, i, j)) or V[0, i, j]
    for i in range(m):
        for j in range(n): bm.faces.new((v(1, i, j), v(1, i + 1, j), v(1, i + 1, j + 1), v(1, i, j + 1))); bm.faces.new((v(0, i, j), v(0, i, j + 1), v(0, i + 1, j + 1), v(0, i + 1, j)))
    add(mesh(bm), col, smooth=True); tube([(0, 0, -62), (0, 0, -26), (12, 0, -10), (10, 0, 8), (-4, 0, 12), (-14, 0, 2)], 2.6, W3, n=8)
def sale():      # the bin of the dirty washing, a tall basket, nearly full: a part of its own (d = .1), on which the page drops the sock (tissu.js). Its middle is at (690, 15), its rim 540 mm high. Behind it, a rail of clothes
    n0 = len(OBJ); H = 540; panier(0, 0, 164, 188, H, 20, vide=True)
    for x, y, z, w, d, h, c, a, b in ((-10, 10, 490, 320, 300, 130, W2, 20, 0), (-76, -48, 532, 190, 190, 86, W, 34, 8), (72, 50, 536, 200, 180, 92, W1, -28, -9), (64, -80, 528, 170, 150, 84, W3, 12, 10), (-56, 84, 532, 190, 150, 80, W1, 70, -6)): pillow(x, y, z, w, d, h, c, rz=a, rx=b, p=.3, n=16)
    n1 = len(OBJ); bm = bmesh.new(); V = []      # a sleeve, hanging over the rim
    for i in range(22):
        t = i / 21; r, z = [(120 + 82 * min(1, t / .3), 566 - 6 * t / .3), (204 + 8 * math.sin((t - .3) * 4), 560 - 230 * (t - .3))][t > .3]
        V.append([bm.verts.new(((r + 5 * math.sin(9 * v + 6 * t)) / 1e3, v * lerp(74, 58, t) / 1e3, (z - 16 * v * v * (t < .34)) / 1e3)) for v in (2 * k / 12 - 1 for k in range(13))])
    for p, q in zip(V, V[1:]):
        for k in range(12): bm.faces.new((p[k], p[k + 1], q[k + 1], q[k]))
    add(mesh(bm), W, smooth=True); k = OBJ[-1][0].modifiers.new('s', 'SOLIDIFY'); k.thickness = .009; groupe(n1, pose(0, 0, 0, -128)); groupe(n0, pose(690, 15), (690, 15, 0), .1)
    n0 = len(OBJ); L, h = 430, 1560
    for s in (-1, 1): tube([(s * L, 0, 30), (s * L, 0, h)], 12, W2, n=16); tube([(s * L, -210, 14), (s * L, 210, 14)], 13, W2, n=14); [ell(s * L, y, 14, 15, 15, 15, W3, 14) for y in (-212, 212)]
    tube([(-L - 40, 0, h), (L + 40, 0, h)], 12, W2, n=16); tube([(-L, 0, 170), (L, 0, 170)], 9, W2, n=12)
    for i, (x, c, l) in enumerate(((-300, W, 640), (-205, W2, 700), (-95, W1, 620), (0, W3, 680), (110, W, 720), (215, W2, 640), (310, W1, 690))): n1 = len(OBJ); chemise(c, l, 1.7 * i); groupe(n1, pose(x, 0, h + 4, 78 + 9 * math.sin(2.3 * i)))
    groupe(n0, pose(700, 620, 0, -24))
def portee():      # a table 75 cm high, 90 cm across, its edge at x = 165. The axis of J2 is at 0, One stands along it. The mug waits at (965, 0)
    box(165, 1065, -580, 820, 722, 750, W, r=9, seg=3); box(215, 1015, -530, 770, 664, 722, W1, r=4)
    for x in (222, 1008):
        for y in (-523, 763): tube([(x, y, 700), (x, y, 0)], 24, W, n=20)
    chaise(1330, 420, -96, W1)
    n0 = len(OBJ); lathe(0, 0, rond([(0, 0), (54, 0), (150, 62), (146, 66), (52, 8), (0, 8)]), W1, n=64)
    for x, y, z, R in ((-46, 10, 50, 41), (42, -34, 48, 39), (34, 52, 50, 40), (-6, 4, 98, 38)): ell(x, y, z, R, R, R * .93, W3, 24)
    groupe(n0, pose(700, 480, 750))
FORMES = dict(lingette=lingette, plumeau=plumeau, linge=linge_)
def connecte():      # what One speaks to: the blind of a window, a lamp, a speaker on its stool. Parts of their own: the cloth of the blind (.1), its bar (.2), both from the top of the window, and the shade of the lamp (.3)
    x0, x1, z0, z1, y = 330, 820, 760, 1840, 560; fenetre(x0, x1, z0, z1, y); m = (x0 + x1) / 2; box(m - 18, m + 18, y - 4, y + 56, z0, z1, W, r=6); box(x0 - 80, x1 + 80, y - 90, y + 40, z0 - 96, z0 - 54, W, r=9)
    for a, b in ((x0, m - 18), (m + 18, x1)): n0 = len(OBJ); o = box(a, b, y + 20, y + 24, z0, z1, W); peint(o.data, lambda c, nn: '#%02x%02x%02x' % tuple(round(lerp(p, q, (c.z - z0) / (z1 - z0))) for p, q in zip((253, 254, 255), (222, 235, 247)))); groupe(n0, None, None, 9)
    box(x0 - 30, x1 + 30, y - 84, y - 14, z1 - 10, z1 + 62, W1, r=16, seg=4); n0 = len(OBJ); box(x0 - 12, x1 + 12, y - 92, y - 88, z0 - 20, z1 + 30, W); groupe(n0, None, (x0, y, z1 + 30), .1); n0 = len(OBJ); box(x0 - 14, x1 + 14, y - 100, y - 80, z1 - 26, z1, W2, r=8, seg=3); groupe(n0, None, (x0, y, z1), .2)
    x, y = -640, 330; lathe(x, y, rond([(0, 0), (138, 0), (146, 8), (138, 18), (16, 24)], 4), W1, n=64); lathe(x, y, [(9, 20), (9, 1400)], W2, n=20); n0 = len(OBJ); lathe(x, y, [(196, 1270), (150, 1570), (146, 1570), (192, 1270)], W, n=72); lathe(x, y, [(0, 1560), (147, 1560)], W, n=48); groupe(n0, None, None, .3)
    x, y = 740, -250; lathe(x, y, rond([(0, 452), (168, 452), (180, 464), (180, 474), (168, 484), (0, 484)], 4), W, n=72)
    for i in range(3): a = 2 * math.pi * i / 3 + .5; tube([(x + 96 * math.cos(a), y + 96 * math.sin(a), 456), (x + 158 * math.cos(a), y + 158 * math.sin(a), 0)], 12, W1, n=16)
    lathe(x, y, rond([(0, 484), (56, 484), (76, 512), (80, 570), (72, 628), (50, 650), (0, 652)], 6), W2, n=64); lathe(x, y, [(0, 653), (34, 653), (34, 650)], W4, n=40)
SCENES = dict(jouets=jouets, lave_vaisselle=lave_vaisselle, buanderie=buanderie, table=table, garde=garde, lancer=lancer, vitre=vitre, placard=placard, canape=canape, tapis=tapis, bibliotheque=bibliotheque, sale=sale, portee=portee, connecte=connecte)
