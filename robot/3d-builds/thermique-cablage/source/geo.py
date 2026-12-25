"""New electrical layout of the base: one aluminium wall carrying one board, sheathed harnesses. Robot frame, mm.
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
ANCIEN = {'flanc_droit', 'tiroir_calcul', 'tiroir_energie', 'carte_mere', 'calculateur', 'convertisseur', 'nappe_calcul', 'faisceau_convertisseur', 'faisceau_batterie', 'nappe_avant', 'nappe_arriere', 'nappe_tronc', 'usb_pied', 'cables_cassettes', 'carte_avant', 'carte_arriere', 'vis_plateaux'}
FIX = {n: M_(n, Q0) for n in uses if n not in ANCIEN and not n.startswith(('coque', 'cables_j', 'gaine', 's2', 's3', 'bras', 'avant_bras', 'main'))}
FIX = {n: k for n, k in FIX.items() if not k.is_empty() and k.bounding_box()[2] < 168}
FIX['arret_urgence'] = FIX['arret_urgence'] - b(234.5, 242.6, -22.5, 22.5, 69.2, 112) - b(214, 252, -39, -9, 60, 70)      # two leftovers of the old power board
for n in list(FIX):                                                    # the four side probes: a 6 mm hole behind each one, for its cable
    if n.startswith('support_a'): xs, ys = (1 if 'avant' in n else -1), (1 if 'gauche' in n else -1); FIX[n] = FIX[n] - cy((xs * 165, ys * 100, 70), (0, ys, 0), 20.5, 3)
def seul(k, n):                                                        # one printed or cut part = one solid
    q = [x for x in k.decompose() if x.volume() > 1]
    if len(q) > 1: print(f'  !! {n} : {len(q)} morceaux', [round(x.volume()) for x in q])
    return max(q, key=lambda x: x.volume())
G = {}                                                                 # part -> [(alias, solid, colour)]
# ------------------------------------------------------------------ cold wall, 3 mm aluminium, one bend per foot
YM, EP = -84.6, 3.; ZL = 49.
XM = 112; SEUIL = (-68, 26, 87)                                        # low sill: every top plug can be gripped from both sides
mur = b(-182, XM, YM, YM + EP, ZL, 126)
for x, z in ((-182, 126), (XM, 126)): s = 1 if x < 0 else -1; mur -= b(min(x, x + s * 8), max(x, x + s * 8), YM - 1, YM + EP + 1, z - 8, z + 1) - cy((x + s * 8, YM - 2, z - 8), Y, EP + 4, 8, 48)
mur -= m3.Manifold.hull(b(SEUIL[0], SEUIL[1], YM - 1, YM + EP + 1, SEUIL[2], 127) + b(SEUIL[0] - 6, SEUIL[1] + 6, YM - 1, YM + EP + 1, 126, 127))
mur -= b(-112, -88, YM - 1, YM + EP + 1, ZL - 1, 66)                    # way for the charging receiver harness
mur -= b(94, 113, YM - 1, YM + EP + 1, 98, 127)                          # front corner: way for the S, charge and stop sheaths
for x in (-154, -45, 3): mur -= b(x, x + 2, YM - 1, YM + EP + 1, ZL - 1, ZL + EP + 4)      # bend reliefs
def conge(x0, x1, s_):                                                  # inside bend radius, 2 mm
    y = YM if s_ < 0 else YM + EP; return b(x0, x1, min(y, y + s_ * 2), max(y, y + s_ * 2), ZL + EP, ZL + EP + 2) - cy((x0 - 1, y + s_ * 2, ZL + EP + 2), X, x1 - x0 + 2, 2, 40)
pattes = b(-182, -154, YM, -58, ZL, ZL + EP) + b(-43, 3.01, -123, YM + EP, ZL, ZL + EP) + b(3, 48.01, -123, -108, ZL, ZL + EP) + b(48, 112, -123, YM + EP, ZL, ZL + EP) + conge(-182, -154, 1) + conge(-43, 3, -1) + conge(48, 112, -1)
VM = (-.7, -115)                                                       # the only M4 under the wall: in the open in front of the board, so the wall comes and goes with the board and the computer on it
pattes -= cy((-167, -72, ZL - 1), Z, 9, 3.3) + cy((*VM, ZL - 1), Z, 9, 2.25)
# rubber edging where harnesses cross the aluminium
def joint(x0, x1, z, ouvert=1): return b(x0, x1, YM - 1.2, YM + EP + 1.2, z - 4, z + 1.2) - b(x0 - 1, x1 + 1, YM - .02, YM + EP + .02, z - 5, z)
bord = joint(SEUIL[0] + 1, SEUIL[1] - 1, SEUIL[2]) + joint(95.3, 111.5, 98) + b(90, 95.2, YM - 1.2, YM + EP + 1.2, 99.3, 119) - b(89, 94, YM - .02, YM + EP + .02, 98, 127)
# ------------------------------------------------------------------ the board and the computer
YP = YM - 13.7; EC = 1.6; ZB0, ZB1 = 64, 125
PX0 = 26; PIH = [(PX0 + 3.5, 73.5), (PX0 + 61.5, 73.5), (PX0 + 3.5, 122.5), (PX0 + 61.5, 122.5)]; CX, CZ = PX0 + 31, 98; BZ = (84, 109)
VG = [(-107.5, 120.5), (-107.5, 68.5)]
pcb = b(-112, 94, YP - EC, YP, ZB0, ZB1) - b(-66, 24.5, YP - 9, YP + 9, 86, 140) - b(CX - 16, CX + 16, YP - 9, YP + 9, CZ - 16, CZ + 16)
for x, z in PIH + VG: pcb -= cy((x, YP - 9, z), Y, 18, 1.4 if (x, z) in PIH else 1.7)
YC = YP - EC - 11; pi = b(PX0, PX0 + 85, YC - 1.5, YC, 70, 126); nvme = b(PX0, PX0 + 65, YC - 6.5, YC - 5, 70, 126) + b(PX0 + 8, PX0 + 56, YC - 8.8, YC - 6.5, 87, 109)
for x, z in PIH: pi -= cy((x, YC - 9, z), Y, 18, 1.4); nvme -= cy((x, YC - 9, z), Y, 18, 1.4)
barrette = b(PX0 + 7, PX0 + 58.5, YC, YP - EC, 71, 76) - U([cy((x, YC - 1, z), Y, 13, 2.6) for x, z in PIH])
ports = b(PX0 + 70, PX0 + 88, YC, YC + 16, 72, 86) + b(PX0 + 70, PX0 + 88, YC, YC + 16, 91, 105) + b(PX0 + 68, PX0 + 88, YC, YC + 13.5, 108, 124)
puce = b(CX - 9, CX + 9, YC, YC + 2.4, CZ - 9, CZ + 9)
pads = b(CX - 13, CX + 13, YC + 2.4, YC + 3.1, *BZ) + (b(CX - 15, CX + 15, YM - .8, YM, *BZ) - cy((CX, YM - 2, CZ), Y, 4, 2))
bloc = b(CX - 15, CX + 15, YC + 3.1, YM - .8, *BZ) - cy((CX, YM - 7.8, CZ), Y, 8, 1.5)
# standoffs: six stay on the wall, four are soldered on the board, four sit under the SSD board. Nothing loose.
ent = U([cy((x, YP, z), Y, 13.7, 2.5) - cy((x, YP - 1, z), Y, 16, 1.25) for x, z in PIH]) + U([cy((x, YP, z), Y, 13.7, 3) - cy((x, YP - 1, z), Y, 16, 1.5) for x, z in VG])
ent2 = U([(cy((x, YC, z), Y, 11, 2.5) - cy((x, YC - 1, z), Y, 13, 1.35)) + (cy((x, YC - 5, z), Y, 3.5, 2.5) - cy((x, YC - 6, z), Y, 5, 1.35)) for x, z in PIH])
vis = U([cy((x, YC - 6.5, z), Y, 25, 1.25) + cy((x, YC - 8.7, z), Y, 2.2, 2.25) for x, z in PIH]) + U([cy((x, YP - EC - 2.5, z), Y, 2.5, 2.75) + cy((x, YP - EC, z), Y, 8, 1.5) for x, z in VG])
vis += cy((*VM, ZL + EP), Z, .8, 4.5) + cy((*VM, ZL + EP + .8), Z, 4, 3.5) + cy((*VM, ZL - 8.2), Z, 12, 2) + cy((CX, YM + EP, CZ), Y, 1.7, 2.75) + cy((CX, YM - 7, CZ), Y, 7 + EP, 1.5)
mur -= U([cy((x, YM - 1, z), Y, 6, 1.25 if (x, z) in PIH else 1.5) for x, z in PIH + VG]) + cy((CX, YM - 1, CZ), Y, 6, 1.6)
conv = b(-106, -72, YP, YM - .8, 73, 110); mos = b(-40, -30, YP, YP + 4, 64.5, 75) + b(-27, -17, YP, YP + 4, 64.5, 75); frein = b(-14, 2, YP, YP + 6, 64.5, 75)
padc = b(-106, -72, YM - .8, YM, 73, 110) + b(-41, -16, YP + 4, YM, 64.5, 75) + b(-14, 2, YP + 6, YM, 64.5, 75)
buck = b(-74, -48.6, YP - EC - 9.5, YP - EC, 64.5, 85.5); bus = b(-99, -88, YP - EC - 6, YP - EC, 68, 95) + b(-87, -76, YP - EC - 6, YP - EC, 68, 95)
cond = U([cy((x, YP - EC - 5.3, 101), Z, 20, 5, 28) + b(x - 5, x + 5, YP - EC - 5.3, YP - EC, 101, 121) for x in (-92, -79)])
fus = U([b(x, x + 6.5, YP - EC - 18, YP - EC, 65.5, 84.5) for x in (-42, -32, -22, -12)])
XT = dict(batterie=(-64, -48), charge=(-45, -28), s1=(-25, -8), s2=(-5, 12), arret=(14, 22.5)); ZE = (75.6, 89.6)
emb = U([b(x0, x1, YP, YP + 9, *ZE) for x0, x1 in XT.values()])
SIN = (-104, -94); XAV, ZAR, YPE = (4.35, 19.65), (75.85, 94.15), YP - EC      # front plug 2 x 4 faces out, rear plug 2 x 5 faces the back: both can be gripped on a finished robot
emb2 = b(*SIN, YP + .6, YP + 10.6, 62, 73) + b(*XAV, YPE - 10, YPE, 70, 80) + b(-112, -102, YPE - 10, YPE, *ZAR)
G['mur_froid'] = [('corps', mur + pattes, None)]; G['joint_mur'] = [('corps', bord, None)]
G['pads_mur'] = [('corps', padc, None)]
G['carte_mere'] = [('circuit', pcb, VERT), ('convertisseur', conv, NOIR), ('modules', buck + mos + bus + frein, BLEU), ('condensateurs', cond, '#5b6470'), ('fusibles', fus, ROUGE), ('prises', emb + emb2, JAUNE), ('entretoises', ent, ALU)]
G['calculateur'] = [('carte', pi, VERT), ('puce', puce + barrette, NOIR), ('prises', ports, ALU), ('stockage', nvme, '#14513a'), ('entretoises', ent2, '#cfd4da'), ('bloc', bloc, ALU), ('pads', pads, '#9fb4d8')]
G['vis_mur'] = [('corps', vis, None)]
# ------------------------------------------------------------------ junction boards, flat plugs on the edges
def carte(s, y0, y1, n_princ, bas):
    x = lambda a, c: (min(s * a, s * c), max(s * a, s * c)); L = n_princ * 3 + 3.3; ym = (y0 + y1) / 2 + bas
    c = b(*x(212, 262), y0, y1, 69.5, 71.1) - b(*x(225, 245.6), y0 - .1, y0 + 4, 69, 71.08 + .1); soc = b(*x(213.5, 223.5), ym - L / 2, ym + L / 2, 71.1, 81); pr = b(*x(204.5, 213.5), ym - L / 2 + .5, ym + L / 2 - .5, 71.6, 80.6); return c, soc, pr, ym, L
CAV = carte(1, -64, -40.5, 4, 0); CAR = carte(-1, -64, -38.5, 5, 0)
S_IN = dict(avant=[('centrale', 229, 8.3), ('laterale_g', 238.3, 8.3), ('moteur_d', 248.3, 10)], arriere=[('lidar', 229.5, 9.5), ('laterale_g', 239.2, 8.3), ('moteur_d', 249, 10)])
T = {'avant': {}, 'arriere': {}}; fem = {'avant': [], 'arriere': []}; mal = {'avant': [], 'arriere': []}
for nom, s, (y0, y1) in (('avant', 1, (-64, -40.5)), ('arriere', -1, (-64, -38.5))):
    for n, x, w in S_IN[nom]:
        h, pr = (6.5, 7) if n == 'moteur_d' else (4.6, 6.2)                      # motors: 9 x 6.2 mm, probes and data: 7.3 x 4.3, one never enters the other
        fem[nom].append(b(s * x - w / 2, s * x + w / 2, y1 - pr, y1, 71.1, 71.1 + h)); mal[nom].append(b(s * x - w / 2 + .5, s * x + w / 2 - .5, y1, y1 + 6, 71.3, 71 + h)); T[nom][n] = ((s * x, y1 + 6, 71.1 + h / 2), NY)
    for n, y in (('coin_g', y1 - 3.6), ('centre', y0 + 3.9)):
        fem[nom].append(b(*sorted((s * 255, s * 262)), y - 3.9, y + 3.9, 71.1, 75.7)); mal[nom].append(b(*sorted((s * 262, s * 268)), y - 3.6, y + 3.6, 71.3, 75.5)); T[nom][n] = ((s * 268, y, 73.4), (-s, 0, 0))
    for n, xx in (('laterale_d', s * 229.6), ('coin_d', s * 241)): fem[nom].append(b(xx - 4.1, xx + 4.1, y0 + 4, y0 + 10.2, 71.1, 75.7)); mal[nom].append(b(xx - 3.6, xx + 3.6, y0 - 2, y0 + 4, 71.3, 75.5)); T[nom][n] = ((xx, y0 - 2, 73.4), Y)
for nom, s in (('avant', 1), ('arriere', -1)):                          # left motor: upright socket, its plug goes in from above, board in place
    x = s * 231; y = -50.2; fem[nom].append(b(x - 4.5, x + 4.5, y - 3.1, y + 3.1, 71.1, 77.5)); mal[nom].append(b(x - 4.5, x + 4.5, y - 3.1, y + 3.1, 77.5, 84)); T[nom]['moteur_g'] = ((x, y, 84), NZ)
for nom, C in (('avant', CAV), ('arriere', CAR)):
    s = 1 if nom == 'avant' else -1; xs = sorted((s * 236, s * 246)); G[f'carte_{nom}'] = [('circuit', C[0], VERT), ('prises', C[1] + U(fem[nom]), JAUNE), ('puce', b(*xs, C[3] - .6, C[3] + 4.4, 71.1, 72.6), NOIR)]
def lie():                                                             # sockets must not share the same place, the union would hide it
    for q, C in (('avant', CAV), ('arriere', CAR)):
        l = fem[q] + [C[1]] + [G[f'carte_{q}'][2][1]]
        for i, u in enumerate(l):
            for v in l[i + 1:]:
                if (u ^ v).volume() > .5: print('  !! prises qui se chevauchent', q, [round(t, 1) for t in (u ^ v).bounding_box()])
    l = [('conv', conv), ('mos', mos), ('frein', frein), ('emb', emb), ('emb2', emb2), ('ent', ent), ('bloc', bloc), ('fus', fus), ('buck', buck), ('bus', bus), ('cond', cond), ('pcb', pcb), ('pi', pi), ('nvme', nvme), ('ports', ports), ('barrette', barrette), ('ent2', ent2), ('puce', puce)]
    for i, (a, u) in enumerate(l):
        for c, v in l[i + 1:]:
            if (u ^ v).volume() > .5: print('  !! carte mère', a, 'x', c, [round(t, 1) for t in (u ^ v).bounding_box()])
    for n in ('mur_froid',): seul(G[n][0][1], n)
lie(); PLOTS = [(s * 239, y) for s in (1, -1) for y in (36.8, -36.8)]
G['plots_moteurs'] = [('corps', U([b(x - 15.5, x + 15.5, y - 12, y + 12, 32, 35.3) for x, y in PLOTS]), None)]

# ------------------------------------------------------------------ what changes on the neighbours
def butees(s):
    """stops printed with the cassette: the board cannot slide when its big plug is pulled"""
    x = lambda a, c: (min(s * a, s * c), max(s * a, s * c)); y1 = -40.5 if s > 0 else -38.5; k = b(*x(206.8, 211.8), -64.4, -60.2, 66, 70.6) + b(*x(206.8, 211.8), y1 - 3.4, y1, 66, 70.6); return k if s > 0 else k + b(-222, -215, -38.3, -35.8, 66, 70.6)
def fentes(s):
    """the window of each cassette probe is open upwards: the probe goes down with its cable already plugged"""
    R = [b(296, 302.4, -2.8, 2.8, 68, 99)] + [b(-6, 2.4, -2.8, 2.8, 68, 99).rotate([0, 0, 45 * t]).translate([301.45, 111.45 * t, 0]) for t in (1, -1)]; return U(R if s > 0 else [k.mirror([1, 0, 0]) for k in R])
def modifie():
    poche = U([b(x - 16.1, x + 16.1, y - 12.6, y + 12.6, 30, 36.2) for x, y in PLOTS]); trous = cy((*VM, ZL - 8), Z, 9, 2)
    boite = b(-182, -150, -90, -56, ZL - .01, 90); v = FIX['visserie_socle']; ecrou = v ^ boite
    return dict(cassette_avant=seul(FIX['cassette_avant'] - poche - fentes(1) + butees(1), 'cassette avant'), cassette_arriere=seul(FIX['cassette_arriere'] - poche - fentes(-1) + butees(-1), 'cassette arrière'), lest=FIX['lest'] - trous, arret_urgence=FIX['arret_urgence'], **{n: k for n, k in FIX.items() if n.startswith('support_a')}, visserie_socle=(v - boite) + ecrou.translate([0, 0, EP]) + (ecrou ^ cy((-167, -72, 40), Z, 20, 3.05)))
MOD = modifie()
for n, k in MOD.items(): FIX[n] = k
def solides_neufs(): return [k for l in G.values() for _, k, _ in l]
if __name__ == '__main__':
    def controle(noms):
        bad = 0
        for a in noms:
            for al, k, _ in G[a]:
                kb = k.bounding_box()
                for n, o in FIX.items():
                    if not bbx(kb, o.bounding_box()): continue
                    q = k ^ o; v = q.volume()
                    if v > .5: print(f'  CONTACT {a}.{al:12s} x {n:22s} {v:8.1f} mm3', [round(t, 1) for t in q.bounding_box()]); bad += 1
                for c in G:
                    if c <= a: continue
                    for bl, o, _ in G[c]:
                        if not bbx(kb, o.bounding_box()): continue
                        q = k ^ o; v = q.volume()
                        if v > .5: print(f'  entre {a}.{al} x {c}.{bl} {v:.1f}', [round(t, 1) for t in q.bounding_box()]); bad += 1
        print('contacts', bad, f'{time.time() - t0:.0f} s')
    seul(mur + pattes, 'mur'); controle(sorted(G)); print('mur', round((mur + pattes).volume() * 2.7e-3), 'g ; appuis cm2', [round(x, 1) for x in (28 * 26.6 / 100, 46 * 21.4 / 100, 64 * 16 / 100)])
