"""Sheathed harnesses of the base. Every sheath is found by routeur.trace, every wire end sits in a plug."""
from geo import *
ROUES = [cy((sx * 250, sy * 102 - 21.5, 48), Y, 43, 51, 48) for sx in (1, -1) for sy in (1, -1)]       # turning wheels, 3 mm of air around them
g = Grille([k for n, k in FIX.items() if not n.startswith('roue')] + ROUES + solides_neufs() + [U(l) for l in mal.values()] + [CAV[2], CAR[2]])
print('   batterie', [round(v, 1) for n in FIX if 'batterie' in n for v in FIX[n].bounding_box()]); print(f'grille {time.time() - t0:.0f} s'); H = {}; TR = {}
def pose_gaine(h, P, D, col, coul=GRAPH, jeu=0.): 
    k = tube(P, D / 2); H.setdefault(h, []).append(('gaine', k, coul)); H[h] += [('reperes', bague(P, D / 2, 4) + bague(P, D / 2, -4), col)]; TR[f'{h}.{len(TR)}'] = (P, D); g.ajoute([k]); return P
def eventail(h, ps, dp, qs, dq, d, coul, k=.8):
    L = max(([hermite(p, dp, q, dq, k * f) for p, q in zip(ps, qs)] for f in (1, .8, .9, 1.15, 1.3, 1.5)), key=lambda l: min(rayon(reech(x, 1.5)).min() for x in l)); H.setdefault(h, []).append(('fils', U([tube(x, d / 2, 8) for x in L]), coul)); ra = min(rayon(reech(x, 1.5)).min() for x in L); print(f"   {'ok' if ra >= 2.4 * d else '!!'} fils {h:18s} Ø{d} {len(L)} brins  rayon {ra:.1f} / {3 * d:.1f}"); return L
def prise(h, k, coul=JAUNE): H.setdefault(h, []).append(('prises', k, coul)); g.ajoute([k])
rond = lambda c, u, v, r, n: [tuple(np.array(c) + r * (np.cos(a) * np.array(u) + np.sin(a) * np.array(v))) for a in np.arange(n) * 2 * np.pi / n + .4]
prise('energie', b(XT['batterie'][0], XT['batterie'][1], YP, YP + 9, 90.3, 101)); prise('energie', b(-64, -48, 77, 93, 84, 111)); XB = sum(XT['batterie']) / 2
prise('charge', b(XT['charge'][0], XT['charge'][1], YP, YP + 9, 90.3, 100)); prise('s_tronc', b(*XT['s1'], YP, YP + 9, 90.3, 100) + b(*XT['s2'], YP, YP + 9, 90.3, 100))
prise('avant', b(XAV[0] + .5, XAV[1] - .5, YPE - 19.8, YPE - 10, 70.4, 79.6) + CAV[2]); prise('arriere', b(-121.8, -112, YPE - 9.6, YPE - .4, ZAR[0] + .5, ZAR[1] - .5) + CAR[2])
usb = b(PX0 + 88.4, PX0 + 98, YC + 1, YC + 15, 91.5, 104.5); prise('usb', usb)
yq = YP + 4.5
# ---- energy : battery to board, over the wall
P = trace(g, (XB, -63, 133.5), Y, (XB, 34, 133.5), Y, 8.5, jeu=1., R=25, bout=(6, 6), libre=(4, 4), nom='énergie'); pose_gaine('energie', P, 8.5, ROUGE)
fuse = b(XB - 8, XB + 8, 40, 66, 128.8, 140); H['energie'].append(('fusible', fuse, ROUGE)); g.ajoute([fuse]); eventail('energie', [(XB - 2, 34, 133.5), (XB + 2, 34, 133.5)], Y, [(XB - 2.4, 41, 133.5), (XB + 2.4, 41, 133.5)], Y, 3.5, ROUGE)      # 20 A, right at the battery
eventail('energie', [(XB - 2.4, yq, 101), (XB + 2.4, yq, 101)], Z, [(XB - 2, -63, 133.5), (XB + 2, -63, 133.5)], Y, 3.5, ROUGE, 1.15); eventail('energie', [(XB - 2.4, 66, 133.5), (XB + 2.4, 66, 133.5)], Y, [(XB - 2.4, 85, 111), (XB + 2.4, 85, 111)], NZ, 3.5, ROUGE, 1.)
g.ajoute([b(-111, 111, -71, 70, 127, 165)])      # nothing but the energy harness above the battery: it lifts out alone
# ---- S trunk : two sheaths, one per plug, in the slot between the board and the wall
for n, (x0, x1), z, zf, pr in (('s2', XT['s2'], 114.6, 106.5, 'b'), ('s1', XT['s1'], 130, 135.5, 'a')):
    xm = (x0 + x1) / 2; xs = xm + (34 if pr == 'b' else 38); P = trace(g, (xs, yq, z), X, (130, -72.5, zf), X, 7., jeu=1., R=22.5, bout=(4, 4), libre=(4, 4), nom=f'S, prise {pr}'); pose_gaine('s_tronc', P, 7., ROUGE)
    eventail('s_tronc', [(xm - 5, yq, 100), (xm + 5, yq, 100)], Z, [(xs, yq, z + 1.6), (xs, yq, z - 1.6)], X, 3., ROUGE); eventail('s_tronc', [(xm - 1, yq, 100), (xm + 1, yq, 100)], Z, [(xs, yq - 2, z), (xs, yq + 2, z)], X, 1.4, BLEU)
    eventail('s_tronc', [(130, -74.2, zf), (130, -70.8, zf)], X, [(143, -77.5, zf), (143, -67.5, zf)], X, 3., ROUGE); eventail('s_tronc', [(130, -72.5, zf + 1.8), (130, -72.5, zf - 1.8)], X, [(143, -73.5, zf + 1), (143, -71.5, zf - 1)], X, 1.4, BLEU)
# ---- manual charge and main switch : through the two windows of the foot brackets, behind the wall
pont = lambda x, y, z1=95: max([g.lo[2] + (i + 1) * g.h for i in np.nonzero(g.occ[int((x - g.lo[0]) / g.h), int((y - g.lo[1]) / g.h), :int((z1 - g.lo[2]) / g.h)])[0]] + [32.])
zc, za = pont(152, 0), pont(172, -20); print('   tablier de la cassette', round(zc, 1), round(za, 1));
P = trace(g, (163, 84, 107), (0, -1, -.7), (4, -75.9, 118.5), (-1, 0, 0), 5.5, jeu=1., R=17, via=[(152, 52, zc + 6), (152, 0, zc + 4), (152, -52, max(zc + 5, 78)), (128, -75, 89), (102, -76, 112), (60, -75.9, 118.5)], bout=(8, 8), libre=(6, 6), nom='charge et interrupteur'); pose_gaine('charge', P, 5.5, VIOLET)
eventail('charge', [(158, 109.4, 119), (162, 109.4, 119)], NY, [(162, 84, 107), (164, 84, 107)], (0, -1, -.7), 2.3, ROUGE); eventail('charge', [(171, 109.4, 119), (174, 109.4, 119)], NY, [(163, 84.8, 108.1), (163, 83.2, 105.9)], (0, -1, -.7), 1.4, BLEU)
xc = sum(XT['charge']) / 2; eventail('charge', [(4, -76.7, 118.5), (4, -75.1, 118.5)], (-1, 0, 0), [(xc - 5, yq, 100), (xc + 5, yq, 100)], NZ, 2.3, ROUGE, 1.5); eventail('charge', [(4, -75.9, 119.7), (4, -75.9, 117.3)], (-1, 0, 0), [(xc - 1, yq, 100), (xc + 1, yq, 100)], NZ, 1.4, BLEU, 1.5)
# ---- emergency stop : its own sheath from the button to the board, no live wire beside it
xa = sum(XT['arret']) / 2; prise('arret', b(xa - 4, xa + 4, YP, YP + 9, 90.3, 100))
P = trace(g, (252, -11, 109), NZ, (xa + 13, -76.6, 108.5), (-1, -.25, 0), 4., jeu=.8, R=13, via=[(196, -16, 74), (150, -52, 70), (128, -74, 78), (108, -76, 102), (84, -76, 108.5), (54, -76, 109)], bout=(6, 5), libre=(8, 4), nom="arrêt d'urgence"); pose_gaine('arret', P, 4., ORANGE, ORANGE)
eventail('arret', rond((xa + 13, -76.6, 108.5), Y, Z, .9, 4), (-1, -.25, 0), [(xa + e, yq + f, 100) for e, f in ((1.5, 1.5), (-1.5, 1.5), (-1.5, -1.5), (1.5, -1.5))], NZ, 1.3, ORANGE, 1.2)
# ---- USB of the S
P = trace(g, (PX0 + 93, YC + 8, 104.5), Z, (146, -72.5, 121), X, 4., jeu=.8, R=12, bout=(4, 4), libre=(5, 5), nom='USB du S'); pose_gaine('usb', P, 4., GRIS)
# ---- front and rear harnesses : power and data in two sheaths; the front one lies in the slot of the ballast, the rear one flies straight above it
DG = (4.6, 5.4); QUOI = (('puissance', 0, ROUGE), ('données', 1, BLEU))
for n, s, C, npin in (('avant', 1, CAV, 4), ('arriere', -1, CAR, 5)):
    ym = C[3]; ypin = [ym - (npin - 1) * 1.5 + 3 * i for i in range(npin)]; best = None; ya = YPE - 5
    for u in ((0, 1), (1, 0)):
        for zp, zd in ((73.4, 82), (82, 73.4)):
            for ordre in ((0, 1), (1, 0)):
                occ = g.occ.copy(); L_ = {}; sc = 0
                for i in ordre:
                    zf = (zp, zd)[i]; a, da = (((55, (-100.6, -90.6)[u[i]], 37.2), X) if s > 0 else ((-136, ya, 85 + (4.6, -4.6)[u[i]]), NX))
                    P = trace(g, a, da, (s * 196.6, -72, zf), (s * .25, 1, 0), DG[i], jeu=.7, R=3 * DG[i], bout=(6, 4), libre=(4, 6), nom=f"{n}, {('puissance', 'données')[i]}"); L_[i] = (P, a, zf); sc += min(rayon(P).min() / (3 * DG[i]), 1); g.ajoute([tube(P, DG[i] / 2)])
                g.occ = occ; g.d = None
                if best is None or sc > best[0] + .01: best = (sc, L_)
                if sc >= 1.95: break
            if best[0] >= 1.95: break
        if best[0] >= 1.95: break
    for q, i, col in QUOI:
        P, a, zf = best[1][i]; pose_gaine(n, P, DG[i], col); d = 1.8 if i == 0 else 1.3; m = 2 if i == 0 else 4 if s > 0 else 5
        if s > 0:                                                          # out of the board, down in front of it, into the slot
            H.setdefault(n, []).append(('fils', U([tube(np.vstack([hermite(p, NY, q_, (.3, .75, -1), .95), hermite(q_, (.3, .75, -1), e, X, .95)[1:]]), d / 2, 8) for p, q_, e in zip([(XAV[0] + 3.15 + 3 * k, YPE - 19.8, 73.5 if i else 76.5) for k in ((2, 3) if i == 0 else range(4))], [((27 + 2.4 * k, -110.5 + 1.6 * k, 59.5) if i == 0 else (15 + 2.4 * k, -108.5 + 1.6 * k, 58.5)) for k in range(m)], rond(a, Y, Z, 1.4, m))]), col)); g.ajoute([H[n][-1][1]])
        else:
            zs = [ZAR[0] + 3.15 + 3 * k for k in range(5)]; haut = a[2] > 85; zq = (zs[-2:] if haut else zs[:2]) if i == 0 else zs
            eventail(n, [(-121.8, ya + (2.3 if (i == 0) else -2.3), z) for z in zq], NX, [(a[0], a[1] + 1.4 * np.cos(t), a[2] + 1.4 * np.sin(t)) for t in np.linspace(-1.2, 1.2, m)], NX, d, col, 1.)
        eventail(n, rond((s * 196.6, -72, zf), X, Z, 1.5, m), (s * .25, 1, 0), [(s * 204.5, v, 73.9 if i == 0 else 78.3) for v in (ypin if i else ypin[-2:])], (s, 0, 0), d, col, 1.)
# ---- cassettes
SO = {'coin_g': lambda s: ((s * 303, 113, 69), (-s, -1, 0)), 'coin_d': lambda s: ((s * 303, -113, 69), (-s, 1, 0)), 'centre': lambda s: ((s * 301.5, 0, 69), (-s, 0, 0)), 'laterale_g': lambda s: ((s * 165, 119.5, 70), NY), 'laterale_d': lambda s: ((s * 165, -119.5, 70), Y)}
VIA = {'laterale_g': lambda s: [(s * 199, 45, 47), (s * 204, 0, 43)], 'coin_g': lambda s: [(s * 291, 84, 60), (s * 288, 40, 47), (s * 288, 5, 47)]}      # down in the open channels, resting on the plate
for n, s in (('avant', 1), ('arriere', -1)):
    h = f'cassette_{n}'; H[h] = [('prises', U(mal[n]), JAUNE)]
    bouts = [b(*sorted((s * 235, s * 241)), y0, y0 + 5, z - 2, z + 2) for y0, z in ((-18, 46.5), (13, 53.5))] + [cy(SO[q](s)[0], SO[q](s)[1], 4.5, 2.2) for q in SO]
    bouts += [b(174, 182.5, 31, 39, 61.4, 65)] if s > 0 else [b(-227, -222, 3, 13, 124.6, 129.4)]; H[h].append(('prises', U(bouts), JAUNE))
    # one cable per wheel motor: plugged in the hand, it follows its motor out of the cassette
    p, d = T[n]['moteur_g']; P = trace(g, (s * 238, 13.4, 53.5), NY, p, d, 3.2, jeu=.6, R=9.6, via=[(s * 232, -30, 90)] if s > 0 else [(-226, -8, 66)], bout=(3, 6), libre=(8, 6), nom=f'{n}, moteur gauche'); pose_gaine(h, P, 3.2, ROUGE)
    p, d = T[n]['moteur_d']; P = trace(g, (s * 238, -13.4, 46.5), Y, p, d, 3.2, jeu=.6, R=7., via=[(s * 243, 1, 60)], bout=(3, 3), libre=(8, 6), nom=f'{n}, moteur droit'); pose_gaine(h, P, 3.2, ROUGE)
    for q in ('centre', 'coin_g', 'coin_d', 'laterale_g', 'laterale_d'):
        a, da = SO[q](s); p, d = T[n][q]; P = trace(g, a, da, p, d, 2.8, jeu=.7, R=8.4, via=VIA.get(q, lambda s: [])(s), bout=(5, 5), libre=(9, 6), nom=f'{n}, sonde {q}'); pose_gaine(h, P, 2.8, BLEU)
p, d = T['avant']['centrale']; pose_gaine('cassette_avant', trace(g, (182.5, 35, 63.2), (1, 0, .1), p, d, 2.8, jeu=.7, R=8.4, bout=(5, 5), libre=(8, 6), nom='avant, centrale'), 2.8, BLEU)
p, d = T['arriere']['lidar']; pose_gaine('cassette_arriere', trace(g, (-222, 8, 127), X, p, d, 3.2, jeu=.7, R=9.6, bout=(5, 5), libre=(8, 6), nom='arrière, LiDAR'), 3.2, BLEU)
# ---- printed clips : combs in the ballast slot, saddles on the edge of the wall
def a_x(h, x):
    out = []
    for q, (P, D) in TR.items():
        if q.startswith(h) and P[:, 0].min() < x < P[:, 0].max() and D > 4.5: i = np.argmin(abs(P[:, 0] - x)); out.append((P[i], D))
    return out
clips = []
for x, h in ((62, 'avant'), (122, 'avant')):
    k = b(x - 4, x + 4, -106.7, -84.3, 32.2, 43)
    for p, D in a_x(h, x): k = k - cy((x - 6, p[1], p[2]), X, 12, D / 2 + .15) - b(x - 6, x + 6, p[1] - D / 2 + .6, p[1] + D / 2 - .6, p[2], 50)
    clips.append(k)
x = 70; PC, DC = a_x('charge', x)[0]; PS, DS = max(a_x('s_tronc', x), key=lambda q: q[0][2]); print('   attache du mur : charge', PC.round(1), 'S', PS.round(1))
zb, zh = min(PC[2] - 4, 118), max(128.4, PS[2] - DS / 2 - .4); fente = b(x - 6, x + 6, YM - .1, YM + EP + .1, 60, 126); ym = YM + EP / 2
k = b(x - 5, x + 5, YM - 2.2, YM + EP + 2.2, zb, zh)
for p, D in ((PC, DC), (PS, DS)): y0, y1 = sorted((p[1], ym)); k += cy((x - 5, p[1], p[2]), X, 10, D / 2 + 1.8) + b(x - 5, x + 5, y0, y1, p[2] - D / 2 - 1.8, p[2] - D / 2 + 1)
for p, D in ((PC, DC), (PS, DS)): k = k - cy((x - 6, p[1], p[2]), X, 12, D / 2 + .15) - b(x - 6, x + 6, p[1] - D / 2 + .7, p[1] + D / 2 - .7, p[2], p[2] + 9)
k = k - fente - U([tube(P, D / 2 + .3) for P, D in TR.values()]); seul(k, 'attache du mur'); clips.append(k)
jeu_ = U([tube(P, D / 2 + .6) for P, D in TR.values()]); H['clips_cables'] = [('corps', U(clips[:-1]) - jeu_ + clips[-1], None)]
# ---- contact check : harnesses against everything, and against each other
tout = {**FIX, **{f'{h}.{a}': k for h, l in G.items() for a, k, _ in l}}; HU = {h: {} for h in H}
for h, l in H.items():
    for a, k, _ in l: HU[h][a] = HU[h][a] + k if a in HU[h] else k
bad = 0; noms = list(H)
for i, h in enumerate(noms):
    for a, k in HU[h].items():
        kb = k.bounding_box()
        for n, o in list(tout.items()) + [(f'{q}.{c}', o) for q in noms[i + 1:] for c, o in HU[q].items()]:
            if not bbx(kb, o.bounding_box()): continue
            v = k ^ o; w = v.volume()
            if w > 1 and not (n.startswith('carte_') and 'prises' in n and a == 'prises'): print(f'  CONTACT {h}.{a} x {n} {w:.1f}', [round(t) for t in v.bounding_box()]); bad += 1
print('contacts', bad)
pickle.dump(dict(H={h: [(a, tri_(k).vertices, tri_(k).faces, c) for a, k, c in l] for h, l in H.items()}, G={h: [(a, tri_(k).vertices, tri_(k).faces, c) for a, k, c in l] for h, l in G.items()}, M={n: (tri_(k).vertices, tri_(k).faces) for n, k in modifie().items()}, TR=TR), open('geo.pkl', 'wb')); print(f'{time.time() - t0:.0f} s')
