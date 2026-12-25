"""Hands and tools on the new base, from geo.pkl (cables.py): contacts over the full travel, removal of every part, screwdriver, fingers, bends.
./run.sh controle.py      about 20 s, exit 1 on a fault"""
from geo import *
from pathlib import Path
D = pickle.load(open('geo.pkl', 'rb')); S = lambda d: {f'{h}.{a}.{i}': man(trimesh.Trimesh(v, f, process=False)) for h, l in D[d].items() for i, (a, v, f, c) in enumerate(l)}
PG, PH = S('G'), S('H'); bad = []; q = lambda d, *n: {k: v for k, v in d.items() if k.split('.')[0] in n}; sans = lambda d, *n: {k: v for k, v in d.items() if k.split('.')[0] not in n}
def note(ok, t): print('ok ' if ok else '!! ', t); bad.extend([] if ok else [t])
def heurts(A, B, seuil=1.):
    out = []
    for a, k in A.items():
        kb = k.bounding_box()
        for n, o in B.items():
            if bbx(kb, o.bounding_box()):
                v = (k ^ o).volume()
                if v > seuil: out.append((a, n, round(v)))
    return out
# 1. full travel: S folded, unfolding, J1 alone, arm lowered
mobiles = [n for n in uses if n not in FIX and n not in ANCIEN and not n.startswith('coque')]; REP = {**dict(POSES['replie']), 'j4': -131}; poses = [('plié', REP)]
poses += [(f'dépliage {i} %', {k: REST[k] + (REP.get(k, REST[k]) - REST[k]) * (1 - i / 100) for k in REST}) for i in range(10, 101, 10)] + [(f'J1 {a}°', {**REST, 'j1': a}) for a in range(-15, 181, 15) if a <= 180]
tot = []; vus = 0
for n, p in poses:
    Q = pose(p); m = {}
    for u in mobiles:
        if u not in Q: continue
        k = M_(u, Q)
        if not k.is_empty() and k.bounding_box()[2] < 170: m[u] = k
    vus += len(m); tot += [(n, *h) for h in heurts(m, {**PG, **PH}, 2.) if not h[0].startswith(('cables_socle', 'prise_s1', 'gaine_s1'))]
note(not tot, f'débattement : {len(poses)} positions, {vus} pièces basses contrôlées, contacts {tot[:6]}')
gap = {}
for n, p in (poses[0], poses[-13], *poses[-6:]):
    Q = pose(p)
    for u in mobiles:
        if u not in Q or u.startswith(('cables_socle', 'prise_s1', 'gaine_s1')): continue
        k = M_(u, Q)
        if k.is_empty() or k.bounding_box()[2] > 170: continue
        for c, o in {**PG, **PH}.items():
            if bbx(k.bounding_box(), o.bounding_box(), 6): gap[(u, c)] = min(gap.get((u, c), 9), k.min_gap(o, 6))
pire = min(gap.items(), key=lambda x: x[1]) if gap else ('aucune pièce mobile à moins de 6 mm', 6); note(pire[1] >= 3, f'jeu avec ce qui bouge : {pire[0]} {pire[1]:.1f} mm')
L_ = FIX['lidar'].bounding_box(); haut_ = max((k.bounding_box()[5], n) for n, k in {**PG, **PH}.items()); note(haut_[0] < L_[5] - 20, f'champ du LiDAR : sommet {L_[5]:.0f} mm, point le plus haut des pièces neuves {haut_[1]} {haut_[0]:.0f} mm')
# 2. removal: what goes out, along what, after what
def sort(nom, A, B, d, L, pas=3.):
    h = []
    for t in np.arange(pas, L + .1, pas): h += [(round(t), *x) for x in heurts({k: v.translate([t * c for c in d]) for k, v in A.items()}, B, 3.)]
    note(not h, f'dépose {nom} : {L} mm' + (f' HEURTE {h[:4]}' if h else ''))
fx = lambda *s: {k: v for k, v in FIX.items() if k not in s}; cartes = ('carte_mere', 'calculateur')
fiches = {k: v for k, v in PH.items() if '.prises.' in k}; haut = {k: v for k, v in fiches.items() if k.split('.')[0] in ('energie', 'charge', 's_tronc', 'arret')}
haut = {f'{k}.{i}': m for k, v in haut.items() for i, m in enumerate(v.decompose()) if abs(m.bounding_box()[2] - 90.3) < .5 and m.bounding_box()[1] < -80}
sort('fiches du haut vers le haut', haut, {**fx(), **PG}, Z, 12);
bout = {k: U([m for m in v.decompose() if m.bounding_box()[1] < -99]) for k, v in fiches.items() if k.split('.')[0] in ('avant', 'arriere')}; AV = {k: v for k, v in bout.items() if k.startswith('avant')}; AR = {k: v for k, v in bout.items() if k.startswith('arriere')}
sort('fiche avant de la carte, vers soi', AV, {**fx(), **PG}, NY, 24, 2.); sort('fiche arrière de la carte, vers l’arrière', AR, {**fx(), **PG}, NX, 24, 2.); bas = {**AV, **AR}
sort('carte et calculateur, vis ôtées', {k: v for k, v in q(PG, *cartes).items() if 'bloc' not in k and '.pads.' not in k}, {**fx(), **q(PG, 'mur_froid', 'joint_mur', 'carte_avant', 'carte_arriere')}, NY, 60)
S1 = {n: M_(n, Q0) for n in mobiles if n in Q0 and not M_(n, Q0).is_empty() and M_(n, Q0).bounding_box()[2] < 340}
bloc_ = {**q(PG, 'mur_froid', 'joint_mur', 'pads_mur', *cartes), 'vis_mur': PG['vis_mur.corps.0'] - cy((*VM, 30), Z, 40, 4)}; tige = {**fx('visserie_socle'), 'tige M6': FIX['visserie_socle'] - b(-182, -150, -90, -56, 49, 70) + cy((-167, -72, 40), Z, 23, 3), **q(PG, 'carte_avant', 'carte_arriere'), **q(PH, 'cassette_avant', 'cassette_arriere')}
sort('mur, carte et calculateur d’un bloc, une M4 et un écrou M6 ôtés', bloc_, {**tige, **S1}, Z, 90)
tours = {'batterie': FIX['batterie']}; reste = {**fx('batterie', 'sangles'), **PG, **sans(PH, 'energie'), **S1}
sort('batterie, sangles et énergie ôtées, vers le haut', tours, reste, Z, 33); sort('batterie, puis vers la gauche', {'batterie': FIX['batterie'].translate([0, 0, 33])}, reste, Y, 150, 5.)
for n in ('avant', 'arriere'): sort(f'carte {n}, fiches ôtées', q(PG, f'carte_{n}'), {**fx(), **q(PG, 'mur_froid')}, Z, 45)
# 3. screwdriver, 7 x 90 mm in front of each head
def tourne(nom, p, d, B, L=90): h = heurts({nom: cy(np.array(p) + np.array(d) * .3, d, L, 3.5)}, B, 2.); note(not h, f'tournevis {nom}' + (f' HEURTE {h[:4]}' if h else ''))
for x, z in PIH: tourne(f'M2,5 ({x:.0f}, {z:.0f})', (x, YC - 8.7, z), NY, {**fx(), **PG, **PH})
for x, z in VG: tourne(f'M3 ({x:.0f}, {z:.0f})', (x, YP - EC - 2.5, z), NY, {**fx(), **PG, **PH})
tourne('M4 du mur dans le lest, carte et calculateur en place', (*VM, ZL + EP + 4.8), Z, {**fx(), **PG, **sans(PH, 'energie', 'charge', 's_tronc', 'arret')}, 110)
h = heurts({'clé': cy((-167, -72, 58.5), Z, 60, 8)}, {**fx('visserie_socle'), **q(PG, 'mur_froid')}, 2.); note(not h, f'clé à pipe M6 arrière {h[:3]}')
# 4. fingers: 15 mm clear on two opposite sides of each plug
tout = {**fx(), **PG, **sans(PH)}
for k, m in {**haut, **bas}.items():
    if k in AR: continue
    x0, y0, z0, x1, y1, z1 = m.bounding_box(); autres = {n: v for n, v in tout.items() if n.split('.')[0] != k.split('.')[0]}; dz = (z0, z1) if z0 > 80 else (z0 - 3, z1 - 3)
    if k in AV: continue
    for cote, (a, c) in (('dehors', (y0 - 15, y0 - .3)), ('dedans', (y1 + .3, y1 + 15))):
        boite = b(x0 + 1, x1 - 1, a, c, *dz); pris = sum((boite ^ v).volume() for v in autres.values() if bbx(boite.bounding_box(), v.bounding_box())) / boite.volume(); note(pris < .12, f'doigts {k} {cote} : {100 * pris:.0f} % occupé')
for k, m in bas.items():                                                   # the two plugs on the face and on the end of the board: thumb and finger left and right, or above and below
    B_ = m.bounding_box(); axes = (0, 2) if k in AV else (1, 2); libre = {}
    for a in axes:
        p = []
        for lo, hi in ((B_[a] - 15, B_[a] - .3), (B_[a + 3] + .3, B_[a + 3] + 15)): c = [B_[0] + 1, B_[1] + 1, B_[2] + 1, B_[3] - 1, B_[4] - 1, B_[5] - 1]; c[a], c[a + 3] = lo, hi; bo = m3.Manifold.cube([c[i + 3] - c[i] for i in range(3)]).translate(c[:3]); p.append(sum((bo ^ v).volume() for n, v in tout.items() if n.split('.')[0] != k.split('.')[0] and bbx(bo.bounding_box(), v.bounding_box())) / bo.volume())
        libre['xyz'[a]] = max(p)
    note(min(libre.values()) < .12, f'doigts {k} : ' + ', '.join(f'{a} {100 * v:.0f} %' for a, v in libre.items()) + ' occupé')
# 4b. the induction receiver of the charging study (its own solids) still fits in the rear bay, and still goes in from above
R_ = Path(__file__).resolve().parents[2] / 'recharge/station/solides.npz'
if R_.exists():
    z = np.load(R_); RES = {n: m3.Manifold(m3.Mesh(z[n + '|v'], z[n + '|f'])) for n in ('bobine_receptrice', 'support_recepteur', 'circuit_recepteur', 'cables_recepteur')}
    h = heurts(RES, {**PG, **PH}, .5); note(not h, f'récepteur de recharge en place {h[:4]}'); sort('récepteur de recharge', {'circuit': RES['circuit_recepteur']}, {**PG, **sans(PH, 'clips_cables')}, Z, 80)
# 5. bends and gaps already drawn: every sheath at 2.8 D or more, the motor lead at 2.2 D
for n, (P, dd) in D['TR'].items():
    r = rayon(reech(P, 2.5)).min() / dd
    if r < (2.1 if dd == 3.2 else 2.75): note(False, f'rayon {n} {r:.1f} D')
print(f'{time.time() - t0:.0f} s', 'ÉCHEC' if bad else 'OK', len(bad)); sys.exit(bool(bad))
