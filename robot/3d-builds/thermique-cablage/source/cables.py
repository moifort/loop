"""Harnesses of the base. Every sheath or cable is found by routeur.trace, every wire end sits in a plug, a terminal or a lug. Standard cables wherever one exists: USB, servo leads 5264-3P."""
from geo import *
ROUES = [cy((sx * 250, sy * 102 - 21.5, 48), Y, 43, 51, 48) for sx in (1, -1) for sy in (1, -1)]       # turning wheels, 3 mm of air around them
g = Grille([k for n, k in FIX.items() if not n.startswith('roue')] + ROUES + solides_neufs() + [fus24, xt, xt30]); ZMAX = 146.; g.ajoute([b(-320, 320, -135, 135, ZMAX, 167)]); print(f'grille {time.time() - t0:.0f} s'); H = {}; TR = {}; LONG = {}
def pose_gaine(h, P, D, col, coul=GRAPH, alias='gaine', rep=True):
    k = tube(P, D / 2); H.setdefault(h, []).append((alias, k, coul)); TR[f'{h}.{sum(n.startswith(h + chr(46)) for n in TR)}'] = (P, D); g.ajoute([k])
    if rep: H[h].append(('reperes', bague(P, D / 2, 4) + bague(P, D / 2, -4), col))
    return P
def brin(h, a, da, b_, db, d, coul, nom, R=None, alias='fils', autres=(), **k):
    """one routed wire or standard cable, no sheath; autres: other waypoint lists, tried in order when the first one is too tight"""
    for v in [k.pop('via', ()), *autres]:
        P = trace(g, a, da, b_, db, d, R=R or 2.6 * d, nom=nom, via=v, **{**dict(jeu=.5, bout=(4, 4), libre=(6, 6)), **k})
        if trace.ok: return pose_gaine(h, P, d, None, coul, alias, False)
    print('  !! aucun passage', nom); return pose_gaine(h, P, d, None, coul, alias, False)
def eventail(h, ps, dp, qs, dq, d, coul, k=.8):
    L = max(([hermite(p, dp, q, dq, k * f) for p, q in zip(ps, qs)] for f in (1, .8, .9, 1.15, 1.3, 1.5, 1.8)), key=lambda l: min(rayon(reech(x, 1.5)).min() for x in l)); k_ = U([tube(x, d / 2, 8) for x in L]); H.setdefault(h, []).append(('fils', k_, coul)); g.ajoute([k_]); ra = min(rayon(reech(x, 1.5)).min() for x in L); print(f"   {'ok' if ra >= 2.4 * d else '!!'} fils {h:18s} Ø{d} {len(L)} brins  rayon {ra:.1f} / {3 * d:.1f}"); return L
def prise(h, k, coul=JAUNE): H.setdefault(h, []).append(('prises', k, coul)); g.ajoute([k])
R12, R5 = 4., 2.3                                                      # outside diameter of the silicone wires: AWG 12, AWG 18
zt = ZTAB + 4.2
# ---- battery tail : it stays on the battery. Two lugs, the 25 A main fuse, the yellow plug
prise('batterie', U([cy((x, BY[1] + 5, ZT), Y, 2, 6) + cy((x, BY[1] + 7, ZT), Y, 4, 3.6) + b(x - 18, x - 6, BY[1] + 5, BY[1] + 9, ZT - 3, ZT + 3) for x in XB_]), ALU)
prise('batterie', b(XT60[0] + 1.6, XT60[0] + 14.4, XT60[1] + 20, XT60[1] + 38, ZTAB, ZTAB + 8.4)); XM_ = (XT60[0] + 8, XT60[1] + 38, zt)
f25 = b(-2, 36, BY[1] + 2, BY[1] + 16, 102, 114); prise('batterie', f25, ROUGE); yb = BY[1] + 7
brin('batterie', (XB_[1] - 18, yb, ZT), NX, (36, yb + 1, ZT), NX, R12, ROUGE, 'batterie +, fusible', R=10, bout=(2, 2))
brin('batterie', (-2, yb + 1, ZT), NX, (XM_[0] + 4, XM_[1], zt), NY, R12, ROUGE, 'fusible, prise', R=10, via=[(-60, yb + 1, 121)])
brin('batterie', (XB_[0] - 18, yb, ZT + 1.5), NX, (XM_[0] - 4, XM_[1], zt), NY, R12, NOIR, 'batterie −, prise', R=9.6, bout=(1, 3))
# ---- 24 V : from the shelf to the relay and to the two converters. Fuses 5 A (logic) and 7.5 A (charge), crimped joints under the sheath
H['energie'] = [('prises', xt + xt30, JAUNE), ('fusibles', fus24, ROUGE)]; T0 = (-107, 14, 107)
eventail('energie', [(XT60[0] + 4, XT60[1], zt), (XT60[0] + 12, XT60[1], zt)], NY, [(T0[0] - 2.2, T0[1], T0[2]), (T0[0] + 2.2, T0[1], T0[2])], NY, R12, ROUGE)
for x, y in FUS: eventail('energie', [(x + 3.5, y, ZTAB + 6), (x + 9.5, y, ZTAB + 6)], NY, [(T0[0] - 2.4, T0[1], T0[2] + 2.6), (T0[0] - 3.2, T0[1], T0[2] + .4)], NY, R5, ROUGE)
eventail('energie', [(XT30[0] + e, XT30[1] + 14, zt) for e in (3, 7, 11, 14.5)], Y, [(T0[0] + e, T0[1], T0[2] - 2.6 + f) for e, f in ((-1.5, 0), (0, -.6), (1.5, 0), (2.8, .8))], NY, 1.8, BLEU, 1.9)
T1 = (-126, -44, 126); P = trace(g, T0, NY, T1, (-.75, -1, .25), 9., jeu=1., R=25, bout=(5, 5), libre=(4, 4), nom='24 V'); pose_gaine('energie', P, 9., ROUGE)
hr = RZ + 51; yr = lambda d: YPL - d; kx, ky = KX[0] + 8, YK + 13; D1 = (-.75, -1, .25)
brin('energie', (T1[0] - 1.5, T1[1], T1[2] + 2.2), D1, (RX + 8, yr(8), hr), NZ, R12, ROUGE, '24 V, relais', R=10)
brin('energie', (RX + 8, yr(19), hr), Z, (kx, ky, 98), X, R12, ROUGE, 'relais, convertisseur', R=10)
brin('energie', (T1[0] - 1.5, T1[1], T1[2] - 2.2), D1, (kx, ky, 74), X, R12, NOIR, '24 V −, convertisseur', R=10)
P = trace(g, (-116, -72.9, 127), X, (FX_[0] + 7, YI + 7, 67.5), X, 4., jeu=.4, R=12, via=[(CLIPS[0], -72.9, 127), (CLIPS[1], -72.9, 127)], bout=(5, 5), libre=(6, 5), nom='24 V logique'); pose_gaine('energie', P, 4., ROUGE)
eventail('energie', [(T1[0] + 2, T1[1], T1[2] - 1), (T1[0] + 2.2, T1[1], T1[2] + 1)], D1, [(-116, -73.7, 127), (-116, -72.1, 127)], X, 1.6, ROUGE, 1.2)
# ---- charging socket and main switch : one sheath from the left front to the shelf, one XT30(2+2)
xs = XT30[0] + 8.5; prise('charge', b(XT30[0] + 1.6, XT30[0] + 15.4, XT30[1] - 11, XT30[1], ZTAB, ZTAB + 8.4))
pont = lambda x, y, z1=95: max([g.lo[2] + (i + 1) * g.h for i in np.nonzero(g.occ[int((x - g.lo[0]) / g.h), int((y - g.lo[1]) / g.h), :int((z1 - g.lo[2]) / g.h)])[0]] + [32.])
zc = pont(152, 0)
P = trace(g, (163, 84, 107), (0, -1, -.7), (xs, XT30[1] - 26, zt), Y, 5.5, jeu=1., R=17, via=[(152, 52, zc + 6), (152, 0, zc + 4), (152, -52, max(zc + 5, 78)), (128, -75, 89), (102, -63, 108), (CLIPS[2], -60.6, 118), (0, -60.6, 122), (CLIPS[1], -60.6, 127), (-94, -60.6, 129.5)], bout=(8, 8), libre=(6, 6), nom='charge et interrupteur'); pose_gaine('charge', P, 5.5, VIOLET)
eventail('charge', [(158, 109.4, 119), (162, 109.4, 119)], NY, [(162, 84, 107), (164, 84, 107)], (0, -1, -.7), 2.3, ROUGE); eventail('charge', [(174, 109.4, 119), (178, 109.4, 119)], NY, [(163, 84.8, 108.1), (163, 83.2, 105.9)], (0, -1, -.7), 1.6, BLEU)
eventail('charge', [(xs - 1.2, XT30[1] - 26, zt), (xs + 1.2, XT30[1] - 26, zt)], Y, [(xs - 5, XT30[1] - 11, zt), (xs + 5, XT30[1] - 11, zt)], Y, 2.3, ROUGE, 1.); eventail('charge', [(xs, XT30[1] - 26, zt - 1.2), (xs, XT30[1] - 26, zt + 1.2)], Y, [(xs - 1.4, XT30[1] - 11, zt), (xs + 1.4, XT30[1] - 11, zt)], Y, 1.6, BLEU, 1.)
# ---- emergency stop : two contacts in series with the coil of the relay
pa = b(-88, -66, -69.6, -64.6, 122, 128.4); prise('arret', pa); ya = -67.1
P = trace(g, (252, -11, 109), NZ, (-66, ya, 125.2), NX, 4., jeu=.4, R=12, via=[(196, -16, 74), (150, -52, 70), (128, -72, 80), (102, -69, 99), (CLIPS[2], ya, 112), (0, ya, 122), (CLIPS[1], ya, 125.6)], bout=(6, 5), libre=(8, 9), nom="arrêt d'urgence"); pose_gaine('arret', P, 4., ORANGE, ORANGE)
eventail('energie', [(-88, ya, 124.4), (-88, ya, 126)], NX, [(-100, ya, 125.2), (-100, ya, 126.8)], NX, 1.6, ORANGE)
brin('energie', (-100, ya, 126), NX, (RX + 18, yr(12), hr), NZ, 3., ORANGE, 'arrêt, relais', R=8, via=[(CLIPS[0], ya, 127)])
# ---- 12 V : from the converter to the fuse block and to the minus terminal
zf = FBZ[1] + 1.6; kx = KX[1] - 8; WY = YPL - 4.2; wz = lambda i: TZ + 3.4 + 5.8 * i; wx = TX + 18.6
def fiche(x): return b(x, x + 8.4, *yy(6.8, 12.4), WZ + WH, WZ + WH + 10), (x + 4.2, YPL - 9.6, WZ + WH + 10)
FI = {k: fiche(WX[i] + e) for k, i, e in (('s_tronc', 1, 12.4), ('roues_avant', 0, 12.4), ('roues_arriere', 0, 3.2))}
for k, (f_, _) in FI.items(): prise(k, f_)
def coude(yk, zk, s_): return b(UX, UX + 8, UY[yk] - 3.6, UY[yk] + 3.6, *sorted((zk - s_ * 7, zk + s_ * 7))), (UX + 4.2, UY[yk], zk + s_ * 7), (0, 0, s_)
k_, a, da = coude(1, UZ[1], 1); prise('usb', k_, GRIS); P = trace(g, a, da, (146, -72.5, 121), X, 4., jeu=.8, R=12, bout=(4, 4), libre=(5, 5), nom='USB du S'); pose_gaine('usb', P, 4., GRIS)
brin('mur', (kx, ky, 104), X, (FBX[1] - 10.4, YB, ZE12), NX, R12, JAUNE, '12 V, fusibles', R=10, via=[(-14, -80, 118), (-8, -95, 121), (-24, -107, 122)])
brin('mur', (kx, ky, 82), X, (wx, WY, wz(4)), NX, R12, NOIR, '12 V −, borne', R=9.6, via=[(-14, -82, 118)])
ka_ = b(PX0 + 5, PX0 + 17.4, YC - 3.4, YC + 6.6, 126.6, 137); prise('usb_alim', ka_, GRIS)
# ---- S trunk : two power sheaths and one for the data, to the plug of the foot
for i, (n, plot, z0, zp) in enumerate((('S-B', 'sb', 140.8, 106.5), ('S-A', 'sa', 140.8, 135.5))):
    y0 = -101 + 8.6 * i; P = trace(g, ((-40, -24)[i], y0, z0), X, (130, -72.5, zp), X, 7., jeu=.8, R=20, bout=(4, 4), libre=(4, 4), nom=f'S, prise {n}'); pose_gaine('s_tronc', P, 7., ROUGE)
    eventail('s_tronc', [(130, -74.2, zp), (130, -70.8, zp)], X, [(143, -77.5, zp), (143, -67.5, zp)], X, 3., ROUGE)
# ---- position sensors of J1 and J2 : open collector, straight on the header of the Pi
k_ = b(PX0 + 30, PX0 + 38, YC + 2.6, YC + 16.6, 71, 76); prise('s_tronc', k_, NOIR); P = trace(g, (PX0 + 38, YC + 14.5, 73.5), X, (113, -75.2, 116), X, 2.6, jeu=.5, R=7, bout=(3, 5), libre=(6, 5), nom='S, capteurs J1 et J2'); pose_gaine('s_tronc', P, 2.6, BLEU)
eventail('s_tronc', [(113, -75.2, 116.4)], X, [(143, -71.5, 134.6)], X, 1.3, BLEU, 1.); eventail('s_tronc', [(113, -75.2, 115.6)], X, [(143, -71.5, 107.5)], X, 1.3, BLEU, 1.)
sup = lambda i, k: (WX[i] + 21.4 + (2.3, 6.1)[k], YPL - 11.2, WZ + WH)
brin('mur', (PLOT['roues'], YB, zf), Z, sup(0, 0), NZ, R5, JAUNE, '12 V, carte des roues')
brin('mur', (wx, WY, wz(2)), X, sup(0, 1), NZ, R5, NOIR, '12 V −, carte des roues', via=[(-38, -106, 124)])
brin('mur', (wx, WY, wz(3)), X, sup(1, 1), NZ, 1.6, NOIR, 'masse, carte du bras')
for i, (n, plot, z0) in enumerate((('S-B', 'sb', 140.8), ('S-A', 'sa', 140.8))):
    y0 = -101 + 8.6 * i; brin('s_tronc', (PLOT[plot], YB, zf), Z, ((-40, -24)[i], y0 - .6, z0 + 1.6), X, 3., ROUGE, f'{n} +', R=7.5, libre=(5, 4), bout=(3, 5)); brin('s_tronc', (wx, WY, wz(1 - i)), X, ((-40, -24)[i], y0 + .6, z0 - 1.6), X, 3., NOIR, f'{n} −', R=7.5, libre=(6, 4))
P = trace(g, FI['s_tronc'][1], Z, (113, -78.4, 119.5), X, 3.4, jeu=.5, R=9, bout=(4, 5), libre=(6, 5), nom='S, données'); pose_gaine('s_tronc', P, 3.4, BLEU, rep=True)
eventail('s_tronc', [(113, -78.4, 120.2)], X, [(143, -73.5, 134.6)], X, 1.3, BLEU, 1.); eventail('s_tronc', [(113, -78.4, 118.8)], X, [(143, -73.5, 107.5)], X, 1.3, BLEU, 1.)
# ---- wheels : standard 5264-3P leads, the adapter feeds the right motor of each pair, the right one feeds the left one
ARR_ = [(CLIPS[0], -78.2, 127.5), (-160, -50, 110), (-205, 0, 80)]; AVANT_ = [(20, -74, 112), (128, -74, 78), (150, -52, 70), (200, -24, 76), (226, -24, 70)]      # in through the slot of the stop button, down beside the link
for n, s in (('avant', 1), ('arriere', -1)):
    p_ = FI[f'roues_{n}'][1]; e = b(*sorted((s * 235.2, s * 240.8)), -17.9, -12.9, 38.4, 47.4); prise(f'roues_{n}', e)
    e2 = b(*sorted((s * 235.2, s * 240.8)), -17.9, -12.9, 48.6, 57.6); e3 = b(*sorted((s * 235.2, s * 240.8)), 12.9, 17.9, 48.6, 57.6); prise(f'lien_{n}', e2 + e3); brin(f'lien_{n}', (s * 238, -12.9, 53), Y, (s * 238, 12.9, 53), Y, 3.2, GRAPH, f'lien {n}', R=8, alias='gaine', bout=(2, 2))
    brin(f'roues_{n}', p_, Z, (s * 238, -12.9, 43), NY, 3.2, GRAPH, f'roues {n}', R=7.8, vise=1.1 if s > 0 else 1., alias='gaine', autres=[[*AVANT_, *v] for v in (((250, -6, 62), (250, 2, 50)), ((246, -10, 63), (248, 3, 52)), ((228, -6, 62), (227, 1, 52)))] if s > 0 else [[(CLIPS[1], -80, 128), *ARR_], [(CLIPS[1], -84, 130), *ARR_], [(CLIPS[1], -90, 129), *ARR_], ARR_], via=[*AVANT_, (248, -8, 62), (249, 1, 53)] if s > 0 else [(CLIPS[1], -78.2, 127.5), *ARR_])
# ---- USB : four cables out of the Pi, 90 degree plugs, and its supply
def usbc(i): x = WX[i] + 16.5; return b(x - 5.5, x + 5.5, YPL - 11.4, YPL - 5.4, WZ - 10.5, WZ - .6), (x + 5.5, YPL - 8.4, WZ - 6.5)
xa, za = (AL[0] + AL[1]) / 2, (AL[4] + AL[5]) / 2; e = b(-227, -222, 3, 13, 124.6, 129.4); kd = b(UX, UX + 24, UY[0] - 3.6, UY[0] + 3.6, UZ[1] - 7, UZ[1] + 7)
prise('usb_roues', coude(1, UZ[0], -1)[0] + usbc(0)[0], GRIS); prise('usb_bras', kd + usbc(1)[0], GRIS); prise('lidar', coude(0, UZ[0], -1)[0] + b(xa - 5, xa + 5, AL[2] - 12, AL[2], za - 3, za + 3), GRIS); prise('lidar', b(xa - 5, xa + 5, AL[3], AL[3] + 9, za - 3, za + 3) + e)
brin('lidar', (-222, 8, 127), X, (xa, AL[3] + 9, za), NY, 3.2, GRAPH, 'LiDAR, adaptateur', R=8.5, alias='gaine', via=[(-214, 30, 108)])
_, a, da = coude(0, UZ[0], -1); brin('lidar', (xa, AL[2] - 12, za), NY, a, (0, 0, 1), 3.6, GRIS, 'USB du LiDAR', R=10.5, alias='gaine', via=[(-215, -56, 76), (-172, -96, 42), (-70, -96, 41), (-36, -108, 58)])
_, a, da = coude(1, UZ[0], -1); brin('usb_roues', a, da, usbc(0)[1], NX, 3.6, GRIS, 'USB, carte des roues', R=10.5, alias='gaine')
brin('usb_bras', (UX + 24, UY[0], UZ[1]), X, usbc(1)[1], NX, 3.6, GRIS, 'USB, carte du bras', R=10.5, via=[(154, -106, 82), (138, -112, 62)], alias='gaine')
brin('usb_alim', (FX_[1] - 7, YI + 7, 67.5), X, (PX0 + 17.4, YC + 1.6, 132), NX, 4.2, GRIS, '5 V du Pi', R=11, alias='gaine')
# ---- printed clips on the edge of the wall : the cables that ride above the converter
def a_x(x):
    out = []
    for q, (P, D) in TR.items():
        for i in np.nonzero((P[:-1, 0] - x) * (P[1:, 0] - x) <= 0)[0]:
            p = P[i]
            if YI - 1 < p[1] < -50 and 112 < p[2] < 146: out.append((q, p, D))
    return out
def attache(x, y0, bosse, z0=116.6):
    """saddle on the edge of the wall: y0 = face the outer leg touches; the inner leg stops above the converter; one open cradle per cable, one bar under them"""
    C_ = [(q, p, D) for q, p, D in a_x(x) if x > 0 or p[2] > 123.6]; zb = max(min(p[2] - D / 2 for q, p, D in C_) - 2.6, 121.6 if x < 0 else 0); yb_ = max(p[1] for q, p, D in C_); print('   attache', x, [(q, p.round(1).tolist()) for q, p, D in C_])
    k = b(x - 4, x + 4, y0 - 2, YI + 1.8, 126.05, 128) + b(x - 4, x + 4, y0 - 2, y0 - .05, z0, 127) + b(x - 4, x + 4, YI + .05, YI + 1.8, zb, 127) + b(x - 4, x + 4, YI + .05, yb_, zb, zb + 2.2) + bosse
    for q, p, D in C_: k += cy((x - 4, p[1], p[2]), X, 8, D / 2 + 1.4) + b(x - 4, x + 4, p[1] - 1.3, p[1] + 1.3, zb if p[1] > YI + 1.3 else 126.05, p[2])
    for q, p, D in C_: k = k - cy((x - 5, p[1], p[2]), X, 10, D / 2 + .15) - b(x - 5, x + 5, p[1] - D / 2 + .5, p[1] + D / 2 - .5, p[2], p[2] + D)
    l = sorted((k - U([tube(P, D / 2 + .2) for P, D in TR.values()])).decompose(), key=lambda v: -v.volume()); print('' if len(l) < 2 or l[1].volume() < 40 else f'  !! attache {x} : morceaux {[round(v.volume()) for v in l]}'); return l[0]
A_ = [attache(CLIPS[0], YM, cy((CLIPS[0], YM - .1, 121), Y, .9, 2), 118.2), attache(CLIPS[1], YPL, cy((CLIPS[1], YPL - .1, 121), Y, .9, 2)), attache(CLIPS[2], YM - 2.2, b(CLIPS[2] - 4, CLIPS[2] + 4, YM - 2.3, YM - 1, 118, 121.2) )]; H['clips_cables'] = [('corps', U(A_), None)]
# ---- contact check : harnesses against everything, and against each other
tout = {**FIX, **{f'{h}.{a}': k for h, l in G.items() for a, k, _ in l}}; HU = {h: {} for h in H}
for h, l in H.items():
    for a, k, _ in l: HU[h][a] = HU[h][a] + k if a in HU[h] else k
ka = tube(*[v for n, v in TR.items() if n.startswith('arret.')][0][:1], 2.); print('   jeu exact arrêt x charge', round(ka.min_gap(U([k for a, k, _ in H['charge']]), 5), 2), 'x mur', round(ka.min_gap(U([k for n, k in MOD.items() if 'mur' in n] + [k for a, k, _ in G['convertisseur']]), 5), 2))
bad = 0; noms = list(H)
for i, h in enumerate(noms):
    for a, k in HU[h].items():
        kb = k.bounding_box()
        for n, o in list(tout.items()) + [(f'{q}.{c}', o) for q in noms[i + 1:] for c, o in HU[q].items()]:
            if not bbx(kb, o.bounding_box()): continue
            v = k ^ o; w = v.volume()
            if w > 1: print(f'  CONTACT {h}.{a} x {n} {w:.1f}', [round(t) for t in v.bounding_box()]); bad += 1
print('contacts', bad); haut = sorted(((round(P[:, 2].max() + D / 2, 1), n) for n, (P, D) in TR.items()), reverse=True)[:4]; print('  les plus hauts', haut, '' if haut[0][0] < ZMAX + .5 else '!! champ du LiDAR')
pickle.dump(dict(H={h: [(a, tri_(k).vertices, tri_(k).faces, c) for a, k, c in l] for h, l in H.items()}, G={h: [(a, tri_(k).vertices, tri_(k).faces, c) for a, k, c in l] for h, l in G.items()}, M={n: (tri_(k).vertices, tri_(k).faces) for n, k in MOD.items()}, TR=TR), open('geo.pkl', 'wb')); print(f'{time.time() - t0:.0f} s')
