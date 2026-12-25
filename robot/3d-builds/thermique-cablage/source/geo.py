"""Electrical layout of the base, off-the-shelf parts only, as close to LeKiwi / XLeRobot as Nano allows: one aluminium wall prepared on the bench. Robot frame, mm.
Wall, outside: 12 V fuse block, two Waveshare servo adapters, Raspberry Pi 5. Inside: 24 to 12 V and 24 to 5 V converters. Shelf behind the battery: its plug, the fuses of the charger and of the logic.
Run: PROJ=<project folder> ./run.sh geo.py   -> geo.pkl (parts, colours) and a route report"""
import os, sys, pickle, time
W = '/Users/thibaut/Code/loop/robot/archives/thermique-20261225/w'; sys.path.insert(0, W)
from commun import *
from routeur import *
t0 = time.time()
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); NX, NY, NZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
GRAPH, NOIR, ROUGE, BLEU, ORANGE, JAUNE, VERT, GRIS, ALU, VIOLET = '#3a3f47', '#2b2f36', '#c8443a', '#3f6fd0', '#d9480f', '#e8b21e', '#1f7a4c', '#8f969e', '#b9bec4', '#7a52b8'
def b(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def cy(p, d, L, r, n=32): return cylindre(p, d, L, r, n)
def tube(P, r, n=14):
    P = reech(P, 1.5); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t[0], [0, 0, 1.]); u = u if np.linalg.norm(u) > .1 else np.cross(t[0], [0, 1., 0]); u /= np.linalg.norm(u); R = []
    for q, d in zip(P, t): u = u - d * (u @ d); u /= np.linalg.norm(u); w = np.cross(d, u); R += [q + r * (np.cos(a) * u + np.sin(a) * w) for a in np.arange(n) * 2 * np.pi / n]
    m = len(P); V = np.vstack([np.array(R), P[:1], P[-1:]]); f = []
    for i in range(m - 1):
        for j in range(n): a, c = i * n + j, i * n + (j + 1) % n; f += [[a, c, c + n], [a, c + n, a + n]]
    for j in range(n): f += [[m * n, (j + 1) % n, j], [m * n + 1, (m - 1) * n + j, (m - 1) * n + (j + 1) % n]]
    return man(trimesh.Trimesh(V, np.array(f), process=False))
def hermite(p, dp, q, dq, k=1., n=40):
    """wire leaving p along dp, arriving in q along dq"""
    p, q, dp, dq = (np.array(v, float) for v in (p, q, dp, dq)); L = np.linalg.norm(q - p) * k * 1.3; t = np.linspace(0, 1, n)[:, None]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * p + (t ** 3 - 2 * t ** 2 + t) * L * dp / np.linalg.norm(dp) + (-2 * t ** 3 + 3 * t ** 2) * q + (t ** 3 - t ** 2) * L * dq / np.linalg.norm(dq)
def bague(P, r, s, l=7):
    """coloured mark, s mm from the start (negative: from the end)"""
    Q = reech(P, 1.); i = int(s) if s >= 0 else len(Q) + int(s) - l; i = min(max(i, 1), len(Q) - l - 2); return tube(Q[i:i + l + 1], r + .45)

# ------------------------------------------------------------------ what leaves the base
ANCIEN = {'flanc_droit', 'tiroir_calcul', 'tiroir_energie', 'carte_mere', 'calculateur', 'convertisseur', 'nappe_calcul', 'faisceau_convertisseur', 'faisceau_batterie', 'nappe_avant', 'nappe_arriere', 'nappe_tronc', 'usb_pied', 'cables_cassettes', 'carte_avant', 'carte_arriere', 'vis_plateaux',
          'batterie', 'sangles', 'sondes', 'imu', 'support_avant_droite', 'support_arriere_droite', 'support_arriere_gauche'}      # the ten probes, the inertial unit and the three supports of the shell: nothing in LeRobot reads or needs them, they come back with the shell
FIX = {n: M_(n, Q0) for n in uses if n not in ANCIEN and not n.startswith(('coque', 'cables_j', 'gaine', 's2', 's3', 'bras', 'avant_bras', 'main'))}
FIX = {n: k for n, k in FIX.items() if not k.is_empty() and k.bounding_box()[2] < 168}
FIX['arret_urgence'] = FIX['arret_urgence'] - b(234.5, 242.6, -22.5, 22.5, 69.2, 112) - b(214, 252, -39, -9, 60, 70)      # two leftovers of the old power board
FIX['vis_carrosserie'] = FIX['vis_carrosserie'] ^ b(0, 300, 0, 200, 0, 200)          # the front left support stays: it carries the charging socket and the switch
def seul(k, n):                                                        # one printed or cut part = one solid
    q = [x for x in k.decompose() if x.volume() > 1]
    if len(q) > 1: print(f'  !! {n} : {len(q)} morceaux', [round(x.volume()) for x in q])
    return max(q, key=lambda x: x.volume())
def loge(l, w, h, t=1.4, o=.9, jeu=.25, fond=0., croc=(), ouvert=()):
    """pocket opening upwards for a body l x w x h set in the corner (0, 0, 0): thin walls, snap hooks (side, middle, length), openings (side, from, to)"""
    j = jeu; k = b(-j - t, l + j + t, -j - t, w + j + t, -fond, h) - b(-j, l + j, -j, w + j, -.001 if fond else -1, h + 1)
    for c, u, v in ouvert:
        k -= {'x0': b(-9, 0.5, u, v, -fond if not fond else 0, h + 9), 'x1': b(l - .5, l + 9, u, v, 0, h + 9), 'y0': b(u, v, -9, .5, 0, h + 9), 'y1': b(u, v, w - .5, w + 9, 0, h + 9)}[c]
    for c, m, L in croc:                                                # hook: 45 degrees on top, flat below
        p = m3.CrossSection([[(-j - t, h - .5), (-j, h - .5), (-j, h + .15), (o - j, h + .15), (o - j, h + .55), (-j - t + .2, h + 1.9 + o), (-j - t, h + 1.9 + o)]]).extrude(L).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -L / 2], [0, 1, 0, 0]], float))      # on the side x0, along y
        k += {'x0': p.translate([0, m, 0]), 'x1': p.mirror([1, 0, 0]).translate([l, m, 0]), 'y0': p.rotate([0, 0, 90]).mirror([1, 0, 0]).translate([m, 0, 0]), 'y1': p.rotate([0, 0, 90]).mirror([1, 0, 0]).mirror([0, 1, 0]).translate([m, w, 0])}[c]
    return k
MUR_ = lambda x, z: np.array([[1, 0, 0, x], [0, 0, -1, YPL], [0, 1, 0, z]], float)                         # local pocket -> outer face of the wall: opening towards -Y
G = {}                                                                 # part -> [(alias, solid, colour)]
# ------------------------------------------------------------------ battery 24 V 10 Ah LiFePO4 in the case every maker sells, 181 x 77 x 167, laid flat, terminals to the left
BX, BY, BZ_ = (-90.5, 90.5), (-54, 113), (51, 128); XB_ = (-76, 76); ZT = 108
bat = b(*BX, *BY, *BZ_); bornes = U([b(x - 6, x + 6, BY[1], BY[1] + 5, ZT - 6, ZT + 6) for x in XB_]); XS = (-48, 48)
G['batterie'] = [('corps', bat, '#c98a3d'), ('bornes', bornes, ALU)]
G['sangles'] = [('corps', U([(b(x - 11.5, x + 11.5, BY[0] - 1.8, BY[1] + 1.8, 49.2, BZ_[1] + 1.8) - b(x - 12, x + 12, BY[0] - .2, BY[1] + .2, 40, BZ_[1] + .2)) for x in XS]), None)]
G['ruban_batterie'] = [('corps', b(-12.5, 12.5, *BY, BZ_[1] + .05, BZ_[1] + 1.05) + b(-12.5, 12.5, BY[0] - 1.05, BY[0] - .05, 55, BZ_[1] + 1.05) + b(-12.5, 12.5, BY[1] + .05, BY[1] + 1.05, 80, BZ_[1] + 1.05), ORANGE)]
# cradle: 2 mm of insulation under the battery, a wedge at each end, a shelf behind. It drops on the ballast, two tabs in it, the straps clamp the lot
ZTAB = 98; TX0 = -144.4; TY = (-4, 101)
ber = b(-109.6, 109.6, *BY, 49, 51) + U([b(x0, x1, BY[0] - 3, BY[0] - .4, 49, 72) + b(x0, x1, BY[0] - 3, BY[0], 49, 51) for x0, x1 in ((14, 35), (61, 88))])
for x0, x1 in ((-93, -90.8), (-109.6, -107.4), (90.8, 93), (107.4, 109.6)): ber += b(x0, x1, -50, 79 if x0 < 0 else 109, 49, 95 if x0 < 0 else 78)
for x0, x1, zz in ((-109.6, -90.8, 95), (90.8, 109.6, 78)): ber += U([b(x0, x1, y - 1, y + 1, 49, zz) for y in ((-49, -10, 30, 78) if x0 < 0 else (-49, -10, 30, 70, 108))])
ber += U([b(x0, x1, BY[1] + .4, BY[1] + 2.6, 49, 55) + b(x0, x1, BY[1], BY[1] + 2.6, 49, 51) for x0, x1 in ((-34, 34), (62, 88), (-88, -62))])          # low lip: lift the battery 5 mm, pull
ber += U([b(x - 12.7, x + 12.7, 74.4, 78.5, 42, 51) for x in (-60, 60)])                                                       # the two tabs, in the slots the first straps used
ber += b(TX0, -90.8, *TY, ZTAB - 3, ZTAB) - b(-112.4, -90, 79, 102, 90, 100) + U([m3.Manifold.hull(b(-109.6, -107.6, y - 1.2, y + 1.2, 74, ZTAB - 2) + b(TX0 + 2, TX0 + 4, y - 1.2, y + 1.2, ZTAB - 4, ZTAB - 2)) for y in (-2.8, 30, 77.8)])                    # nothing under the battery plug: thumb above, finger below
FUS = [(-127.8, 60), (-142.6, 60)]; XT60, XT30 = (-111.7, 58), (-142, -2)                                # shelf: two sealed ATO holders 13 x 38 x 14, both wires at the same end, and the two sockets
for x, y in FUS: ber += loge(13, 38, 11, croc=(('x0', 19, 12), ('x1', 19, 12)), ouvert=(('y0', 1, 12),)).translate([x, y, ZTAB])
ber += loge(16, 20, 8.4, croc=(('x0', 10, 9), ('x1', 10, 9)), ouvert=(('y0', 1.5, 14.5), ('y1', 1.2, 14.8))).translate([*XT60, ZTAB]) + loge(17, 14, 8.4, croc=(('x0', 7, 7), ('x1', 7, 7)), ouvert=(('y0', 1.2, 15.8), ('y1', 1.5, 15.5))).translate([*XT30, ZTAB])
G['berceau_batterie'] = [('corps', seul(ber, 'berceau'), '#d97757')]
fus24 = U([b(x, x + 13, y, y + 38, ZTAB, ZTAB + 11) for x, y in FUS]); xt = b(XT60[0], XT60[0] + 16, XT60[1], XT60[1] + 20, ZTAB, ZTAB + 8.4); xt30 = b(XT30[0], XT30[0] + 17, XT30[1], XT30[1] + 14, ZTAB, ZTAB + 8.4)      # they belong to the 24 V harness
# ------------------------------------------------------------------ cold wall, 3 mm aluminium, one bend per foot
YM, EP = -84.6, 3.; ZL = 49.; YI = YM + EP                               # YI: inner face, towards the battery
XM = 112; SEUIL = (-40.5, 24, 108)                                       # low sill: the wires of the servo adapters cross towards the battery side
mur = b(-182, XM, YM, YM + EP, ZL, 126)
for x, z in ((-182, 126), (XM, 126)): s = 1 if x < 0 else -1; mur -= b(min(x, x + s * 8), max(x, x + s * 8), YM - 1, YM + EP + 1, z - 8, z + 1) - cy((x + s * 8, YM - 2, z - 8), Y, EP + 4, 8, 48)
mur -= m3.Manifold.hull(b(SEUIL[0], SEUIL[1], YM - 1, YM + EP + 1, SEUIL[2], 127) + b(SEUIL[0] - 4, SEUIL[1] + 4, YM - 1, YM + EP + 1, 126, 127))
mur -= b(94, 113, YM - 1, YM + EP + 1, 98, 127)                          # front corner: way for the S, charge and stop sheaths
for x in (-154, -45, 3): mur -= b(x, x + 2, YM - 1, YM + EP + 1, ZL - 1, ZL + EP + 4)      # bend reliefs
def conge(x0, x1, s_):                                                  # inside bend radius, 2 mm
    y = YM if s_ < 0 else YM + EP; return b(x0, x1, min(y, y + s_ * 2), max(y, y + s_ * 2), ZL + EP, ZL + EP + 2) - cy((x0 - 1, y + s_ * 2, ZL + EP + 2), X, x1 - x0 + 2, 2, 40)
pattes = b(-182, -154, YM, -61, ZL, ZL + EP) + b(-43, 3.01, -123, YM + EP, ZL, ZL + EP) + b(3, 48.01, -123, -108, ZL, ZL + EP) + b(48, 112, -123, YM + EP, ZL, ZL + EP) + conge(-182, -154, 1) + conge(-43, 3, -1) + conge(48, 112, -1)
VM = (-.7, -115)                                                       # the only M4 under the wall: in the open in front of the boards, so the wall comes and goes with everything on it
pattes -= cy((-167, -72, ZL - 1), Z, 9, 3.3) + cy((*VM, ZL - 1), Z, 9, 2.25)
def joint(x0, x1, z): return b(x0, x1, YM - 1.2, YM + EP + .75, z - 4, z + 1.2) - b(x0 - 1, x1 + 1, YM - .02, YM + EP + .02, z - 5, z)      # rubber edging where harnesses cross the aluminium
bord = joint(SEUIL[0] + 1, SEUIL[1] - 1, SEUIL[2]) + joint(95.3, 111.5, 98) + b(90, 95.2, YM - 1.2, YM + EP + 1.2, 99.3, 119) - b(89, 94, YM - .02, YM + EP + .02, 98, 127)
# ------------------------------------------------------------------ inside the wall: 24 to 12 V 30 A potted converter 110 x 70 x 23, 24 to 5 V 5 A converter 63 x 27 x 14 with its USB-C lead
KX, KZ = (-140, -30), (51, 121); YK = YI + .8; VK = [(-136, 104), (-34, 68)]
conv = b(*KX, YK, YK + 3, *KZ) + b(KX[0] + 8, KX[1] - 8, YK, YK + 23, *KZ) - U([cy((x, YK - 1, z), Y, 5, 2.2) for x, z in VK])
FX_, FZ_ = (36, 99), (54, 81); VF = [(39.5, 67.5), (95.5, 67.5)]
conv5 = b(*FX_, YI, YI + 2.5, *FZ_) + b(FX_[0] + 7, FX_[1] - 7, YI, YI + 14, *FZ_) - U([cy((x, YI - 1, z), Y, 5, 1.65) for x, z in VF])
# ------------------------------------------------------------------ Raspberry Pi 5, chip towards the wall, microSD, four USB-A towards the front
PX0 = 30; PIH = [(PX0 + 3.5, 73.5), (PX0 + 61.5, 73.5), (PX0 + 3.5, 122.5), (PX0 + 61.5, 122.5)]; CX, CZ = PX0 + 31, 98; BZ = (86, 111); YC = YM - 25.5
pi = b(PX0, PX0 + 85, YC - 1.5, YC, 70, 126) + b(PX0 - 2, PX0 + 13, YC - 3, YC - 1.5, 92, 104)          # with its microSD card, taken out from the rear end
for x, z in PIH: pi -= cy((x, YC - 9, z), Y, 18, 1.4)
barrette = b(PX0 + 7, PX0 + 58.5, YC, YC + 2.5, 71, 76) + b(PX0 + 7, PX0 + 29.5, YC, YC + 8.5, 71.6, 75.4) + b(PX0 + 38.5, PX0 + 58.5, YC, YC + 8.5, 71.6, 75.4) - U([cy((x, YC - 1, z), Y, 13, 3.1) for x, z in PIH])
UX = PX0 + 88; UY = (YC + 4.4, YC + 12.2); UZ = (79, 98)                     # four USB-A: two stacks, ports 7.8 mm apart
ports = b(PX0 + 70, UX, YC, YC + 16, 72, 86) + b(PX0 + 70, UX, YC, YC + 16, 91, 105) + b(PX0 + 68, UX, YC, YC + 13.5, 108, 124) + b(PX0 + 6.7, PX0 + 15.7, YC, YC + 3.2, 119, 126.5)
puce = b(CX - 9, CX + 9, YC, YC + 2.4, CZ - 9, CZ + 9)
pads = b(CX - 13, CX + 13, YC + 2.4, YC + 3.1, *BZ) + (b(CX - 15, CX + 15, YM - .8, YM, *BZ) - cy((CX, YM - 2, CZ), Y, 4, 2))
bloc = b(CX - 15, CX + 15, YC + 3.1, YM - .8, *BZ) - cy((CX, YM - 7.8, CZ), Y, 8, 1.5)
# one printed frame instead of four loose spacers: four tubes on a 2 mm web, open for the block
cadre = b(PX0, PX0 + 65, YM - 2.2, YM, 70, 126) - b(CX - 17, CX + 17, YM - 3, YM + 1, 83, 114) - b(PX0 + 9, PX0 + 56, YM - 3, YM + 1, 116, 121.5) - b(PX0 + 9, PX0 + 56, YM - 3, YM + 1, 75, 80) + U([cy((x, YC, z), Y, YM - YC, 2.9) for x, z in PIH]) - U([cy((x, YC - 1, z), Y, 30, 1.4) for x, z in PIH]) - b(89.6, 120, YM - 2.3, -80, 97, 119.4) + U([b(x, x + 2, YM - 2.2, YM, 115.5, 122) for x in (55.7, 66.3)])
# ------------------------------------------------------------------ outside the wall: one printed plate with snap pockets
EPL = 2.4; YPL = YM - EPL; yy = lambda d0, d1: (YPL - d1, YPL - d0)
RX, RZ = -179.5, 56                                                    # relay and its socket, 26 x 51 x 26, wires upwards
FBX, FBZ = (-148, -54), (85, 129); VB = [(-143.5, 106), (-58.5, 106)]          # ATO fuse block, four ways, 94 x 44 x 33
WX = (-42.6, -6.6); WZ = 66; WL, WH = 33, 42                                 # two Waveshare Bus Servo Adapter (A), 33 x 42: wheels, arm. USB-C downwards, servo sockets and supply upwards
TX, TZ = -84, 53                                                       # 12 V minus: Wago 221-415, 18.6 x 30 x 8.3, wires from the front side
VP = (26.4, 58)                                                        # third screw of the plate
pl = b(-181.4, 29.5, YPL, YM, 52.6, 126) - b(-44, 30, YM - 9, YM + 1, 50, 54.3) - b(SEUIL[0] - 5, SEUIL[1] + 9, YM - 2.41, YM + 1, SEUIL[2] - 4.2, 128) - b(-151.8, -91.5, YM - 9, YM + 1, 118, 128) - b(-128, -74, YM - 9, YM + 1, 90, 116) - U([b(x + 5, x + 28, YM - 9, YM + 1, 74, 102) for x in WX]) - b(-175, -158, YM - 9, YM + 1, 64, 98) - b(-146, -90, YM - 9, YM + 1, 58, 80)
pl += loge(26, 51, 26, t=1.6, croc=(('x0', 14, 14), ('x1', 14, 14)), ouvert=(('y1', 1, 25), ('x0', 28, 52), ('x1', 28, 52), ('y0', 5, 21))).transform(MUR_(RX, RZ))
pl += loge(18.6, 30, 8.3, t=1.3, o=.8, croc=(('x0', 9, 7), ('x0', 21, 7)), ouvert=(('x1', 1.3, 28.7),)).transform(MUR_(TX, TZ))
for x in WX:                                                            # card pocket: four ledges 5 mm high, one hook on each long side, ends open for the sockets
    pl += loge(WL, WH, 6.6, t=1.3, o=.8, croc=(('x0', 21, 12), ('x1', 21, 12)), ouvert=(('y0', 3, 30), ('y1', 3, 30))).transform(MUR_(x, WZ)) + U([b(x + a, x + a + 2.4, *yy(-.1, 5), WZ + c, WZ + c + 5) for a in (0, WL - 2.4) for c in (0, WH - 7)])
pl -= U([cy((x, YPL - 1, z), Y, 9, 2.2) for x, z in VB]) + cy((VP[0], YPL - 1, VP[1]), Y, 9, 1.65)
relais = b(RX, RX + 26, *yy(0, 26), RZ, RZ + 23); embase = b(RX + .5, RX + 25.5, *yy(.5, 25.5), RZ + 23, RZ + 51)
fbl = b(FBX[0] + 12, FBX[1] - 12, *yy(0, 33), *FBZ) + b(*FBX, *yy(0, 4), FBZ[0] + 8, FBZ[1] - 8) - U([cy((x, YPL - 20, z), Y, 22, 2.25) for x, z in VB]); PLOT = dict(libre=-127, sa=-114, sb=-101, roues=-88, entree=-73); YB = YPL - 14; ZE12 = 122; plots12 = U([cy((x, YB, FBZ[1]), Z, 1.6, 4) for n, x in PLOT.items() if n != 'entree']) + cy((FBX[1] - 12, YB, ZE12), X, 1.6, 5)      # the input lug turns on its stud: its wire arrives from the side
wago = b(TX, TX + 18.6, *yy(0, 8.3), TZ, TZ + 30); AL = (-270, -250, -20, 20, 74.85, 82.85); adl = b(*AL)          # the USB adapter of the LiDAR lies in the hollow of its column, on two sills, held by double-sided tape
def carte_servo(x):
    c = b(x, x + WL, *yy(5, 6.6), WZ, WZ + WH); y0 = 6.6; s_ = U([b(x + a, x + a + 8.4, *yy(y0, y0 + 6), WZ + WH - 9, WZ + WH) for a in (3.2, 12.4)]) + b(x + 21.4, x + 29.8, *yy(y0, y0 + 9), WZ + WH - 9, WZ + WH)      # two servo sockets and the supply terminal on top
    return c, s_ + b(x + 12, x + 21, *yy(y0, y0 + 3.3), WZ - .6, WZ + 7), b(x + 8, x + 25, *yy(y0, y0 + 2), WZ + 14, WZ + 26)
CS = [carte_servo(x) for x in WX]
# ------------------------------------------------------------------ screws
def vis_(p, d, L, r, rt, ht): return cy(p, d, L, r) + cy(np.array(p, float) - np.array(d, float) * ht, d, ht, rt)
V_ = [vis_((x, YC - 1.5, z), Y, 30, 1.25, 2.25, 2.2) for x, z in PIH] + [vis_((x, YPL - 4, z), Y, 10, 2, 3.5, 4) for x, z in VB] + [vis_((VP[0], YPL, VP[1]), Y, 6, 1.5, 2.75, 2.5)]
V_ += [cy((*VM, ZL + EP), Z, .8, 4.5) + cy((*VM, ZL + EP + .8), Z, 4, 3.5) + cy((*VM, ZL - 8.2), Z, 12, 2)] + [vis_((CX, YI, CZ), NY, 10, 1.5, 2.75, 1.7)] + [vis_((x, YK + 3, z), NY, 8, 2, 3.5, 4) for x, z in VK] + [vis_((x, YI + 2.5, z), NY, 6, 1.5, 2.75, 2.5) for x, z in VF]
mur -= U([cy((x, YM - 1, z), Y, 6, 1.25) for x, z in PIH]) + cy((CX, YM - 1, CZ), Y, 6, 1.6) + U([cy((x, YM - 1, z), Y, 6, 2) for x, z in VB + VK]) + U([cy((x, YM - 1, z), Y, 6, 1.5) for x, z in VF + [VP]])
CLIPS = (-97, -49, 62)                                                 # the three printed clips on the edge of the wall, each snaps in a hole or behind a bar
mur -= cy((CLIPS[0], YM - 1, 121), Y, 6, 2.3); pl -= cy((CLIPS[1], YPL - 1, 121), Y, 6, 2.3)
pl -= U([cy((x, YM - 2, z), Y, 5, 2.6) for x, z in VK]); cadre -= U([cy((x, YM - 3, z), Y, 5, 2) for x, z in VF])      # the tips of the inner screws
padk = b(-130, -40, YI, YK, 56, 116) - U([cy((x, YI - 1, z), Y, 3, 3) for x, z in VB])
G['mur_froid'] = [('corps', mur + pattes, None)]; G['joint_mur'] = [('corps', bord, None)]; G['pads_mur'] = [('corps', padk + pads, None)]
G['convertisseur'] = [('corps', conv, '#4a4f57')]; G['convertisseur_5v'] = [('corps', conv5, NOIR)]
G['cadre_pi'] = [('corps', seul(cadre, 'cadre du Pi'), '#d97757')]; G['platine'] = [('corps', seul(pl, 'platine'), '#d97757')]
G['calculateur'] = [('carte', pi, VERT), ('puce', puce + barrette, NOIR), ('prises', ports, ALU)]; G['bloc_puce'] = [('corps', bloc, ALU)]
G['cartes_servo'] = [(q, U([c, s_, p]), VERT if q == 'roues' else '#14513a') for q, (c, s_, p) in zip(('roues', 'bras'), CS)]
G['porte_fusibles'] = [('corps', fbl + plots12, '#3f6fd0')]; G['relais'] = [('corps', relais, NOIR), ('embase', embase, '#5b6470')]
G['borne_moins'] = [('corps', wago, '#d9d4c6')]; G['adaptateur_lidar'] = [('corps', adl, VERT)]
G['vis_mur'] = [('corps', U(V_), None)]
PLOTS = [(s * 239, y) for s in (1, -1) for y in (36.8, -36.8)]
G['plots_moteurs'] = [('corps', U([b(x - 15.5, x + 15.5, y - 12, y + 12, 32, 35.3) for x, y in PLOTS]), None)]
# ------------------------------------------------------------------ what changes on the neighbours
def modifie():
    poche = U([b(x - 16.1, x + 16.1, y - 12.6, y + 12.6, 30, 36.2) for x, y in PLOTS]); trous = cy((*VM, ZL - 9), Z, 10, 2)
    boite = b(-182, -150, -90, -56, ZL - .01, 90); v = FIX['visserie_socle']; ecrou = v ^ boite
    L = FIX['lest'] + U([b(x - 13.2, x + 13.2, y - 2.7, y + 2.7, 37, 49) for x in (-60, 60) for y in (-76.5,)]) + U([b(x - 13.2, x + 13.2, -79.2, 79.2, 32, 37) for x in (-60, 60)])      # the straps move with the battery
    L -= U([b(x - 13, x + 13, -59.4, 120, 31, 37) + b(x - 13, x + 13, -59.4, -53.7, 30, 50) + b(x - 13, x + 13, 112.8, 120, 30, 50) for x in XS]) + trous
    ecr = lambda x: m3.CrossSection([[(7.5 / np.cos(np.pi / 6) * np.cos(a), 7.5 / np.cos(np.pi / 6) * np.sin(a)) for a in np.arange(6) * np.pi / 3 + np.pi / 6]]).extrude(3).transform(np.array([[1, 0, 0, x], [0, 0, -1, 121.4], [0, 1, 0, 119]], float)) - cy((x, 110, 119), Y, 15, 6.02)
    tab = U([m3.Manifold.hull(b(AL[0], AL[1], *sorted((s * 9, s * 18.4)), AL[4] - 2.05, AL[4] - .05) + b(AL[0], AL[1], *sorted((s * 17.9, s * 18.4)), AL[4] - 9, AL[4] - 2)) for s in (1, -1)])          # shelves for the tape of the LiDAR adapter
    return dict(cassette_avant=seul(FIX['cassette_avant'] - poche, 'cassette avant'), cassette_arriere=seul(FIX['cassette_arriere'] - poche + tab, 'cassette arrière'), lest=L, arret_urgence=FIX['arret_urgence'], vis_carrosserie=FIX['vis_carrosserie'],
                prise_charge=FIX['prise_charge'] + ecr(160) + ecr(176), visserie_socle=(v - boite) + ecrou.translate([0, 0, EP]) + (ecrou ^ cy((-167, -72, 40), Z, 20, 3.05)))
MOD = modifie()
for n, k in MOD.items(): FIX[n] = k
def solides_neufs(): return [k for l in G.values() for _, k, _ in l]
def contacts(P, Q, seuil=.5):
    out = []
    for a, k in P.items():
        for c, o in Q.items():
            if a.split('.')[0] == c.split('.')[0] or not bbx(k.bounding_box(), o.bounding_box()): continue
            q = k ^ o; v = q.volume()
            if v > seuil and not (Q is P and a > c): out.append((a, c, round(v, 1), [round(t, 1) for t in q.bounding_box()]))
    return out
VISSE = [('vis_mur', x) for x in ('mur_froid', 'platine', 'bloc_puce', 'lest')]           # threads drawn full
if __name__ == '__main__':
    P = {f'{h}.{a}': k for h, l in G.items() for a, k, _ in l}
    for c in contacts(P, FIX) + contacts(P, P): print('  CONTACT', *c)
    for n in ('mur_froid', 'platine', 'cadre_pi', 'berceau_batterie'): k = seul(G[n][0][1], n); print(f'{n:18s}', [round(v, 1) for v in k.bounding_box()], round(k.volume() / 1000, 1), 'cm3')
    print('lest', round(FIX['lest'].volume() * 7.85e-6, 2), 'kg', len(FIX['lest'].decompose()), 'morceau(x)', f'{time.time() - t0:.0f} s')
