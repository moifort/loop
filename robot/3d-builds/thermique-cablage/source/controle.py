"""Hands and tools on the base in off-the-shelf parts, from geo.pkl (cables.py): contacts over the full travel, removal of every part, screwdriver, fingers, bends.
./run.sh controle.py      four parts in parallel, under a minute, exit 1 on a fault"""
from geo import *
from pathlib import Path
import base64, subprocess
D = pickle.load(open('geo.pkl', 'rb')); S = lambda d: {f'{h}.{a}.{i}': man(trimesh.Trimesh(v, f, process=False)) for h, l in D[d].items() for i, (a, v, f, c) in enumerate(l)}
PG, PH = S('G'), S('H'); q = lambda d, *n: {k: v for k, v in d.items() if k.split('.')[0] in n}; sans = lambda d, *n: {k: v for k, v in d.items() if k.split('.')[0] not in n}
fx = lambda *s: {k: v for k, v in FIX.items() if k not in s}; BASE = ('mur_froid', 'joint_mur', 'pads_mur', 'convertisseur', 'convertisseur_5v', 'cadre_pi', 'platine', 'calculateur', 'bloc_puce', 'cartes_servo', 'porte_fusibles', 'relais', 'borne_moins')
FAISC = ('energie', 'mur', 's_tronc', 'usb', 'usb_roues', 'usb_bras', 'usb_alim', 'clips_cables')                      # the harnesses that stay on the wall
SOUPLES = ('cables_socle', 'prise_s1', 'gaine_s1'); mobiles = [n for n in uses if n not in FIX and n not in ANCIEN and not n.startswith('coque')]
S1 = {n: M_(n, Q0) for n in mobiles if n in Q0 and not M_(n, Q0).is_empty() and M_(n, Q0).bounding_box()[2] < 340}
R = []
def note(ok, t): R.append((bool(ok), t))
def heurts(A, B, seuil=1.):
    out = []
    for a, k in A.items():
        kb = k.bounding_box()
        for n, o in B.items():
            if bbx(kb, o.bounding_box()):
                v = (k ^ o).volume()
                if v > seuil: out.append((a, n, round(v)))
    return out
def sort(nom, A, B, d, L, pas=3.):
    h = []
    for t in np.arange(pas, L + .1, pas): h += [(round(t), *x) for x in heurts({k: v.translate([t * c for c in d]) for k, v in A.items()}, B, 3.)]
    note(not h, f'dépose {nom} : {L} mm' + (f' HEURTE {len(h)} {h[:5]}' if h else ''))
def monte(A, z): return {k: v.translate([0, 0, z]) for k, v in A.items()}
def tourne(nom, p, d, B, L=90, r=3.5): h = heurts({nom: cy(np.array(p, float) - np.array(d, float) * (L + .3), d, L, r)}, B, 2.); note(not h, f'outil {nom}' + (f' HEURTE {h[:4]}' if h else ''))
# ---- 1. full travel : S folded, unfolding, J1 alone, arm lowered
REP = {**dict(POSES['replie']), 'j4': -131}; poses = [('plié', REP)]
poses += [(f'dépliage {i} %', {k: REST[k] + (REP.get(k, REST[k]) - REST[k]) * (1 - i / 100) for k in REST}) for i in range(10, 101, 10)] + [(f'J1 {a}°', {**REST, 'j1': a}) for a in range(-15, 181, 15)]
def une(np_):
    n, p = np_; Q = pose(p); tot, gap, vus = [], {}, 0
    for u in mobiles:
        if u not in Q or u.startswith(SOUPLES): continue
        k = M_(u, Q)
        if k.is_empty() or k.bounding_box()[2] >= 170: continue
        vus += 1; tot += [(n, *h) for h in heurts({u: k}, {**PG, **PH}, 2.)]
        for c, o in {**PG, **PH}.items():
            if bbx(k.bounding_box(), o.bounding_box(), 6): gap[(u, c, n)] = k.min_gap(o, 6)
    return tot, gap, vus
def debattement(res):
    tot = [h for t, _, _ in res for h in t]; gap = {k: v for _, g_, _ in res for k, v in g_.items()}; note(not tot, f'débattement : {len(poses)} positions, {sum(v for *_, v in res)} pièces basses contrôlées, contacts {tot[:6]}')
    pire = min(gap.items(), key=lambda x: x[1]) if gap else ('aucune pièce mobile à moins de 6 mm', 6); note(pire[1] >= 3, f'jeu avec ce qui bouge : {pire[0]} {pire[1]:.1f} mm')
    zl = FIX['lidar'].bounding_box()[5] - 11.5; haut_ = max((k.bounding_box()[5], n) for n, k in {**PG, **PH}.items() if not n.startswith('lidar')); note(haut_[0] < zl - 6, f'champ du LiDAR : faisceau à {zl:.1f} mm (fiche Slamtec : 29,8 mm au-dessus de la base), point le plus haut des pièces neuves {haut_[1]} {haut_[0]:.0f} mm, 6 mm de garde pour l’inclinaison')
# ---- 2. removal : what goes out, along what, after what
def batterie():
    A = {**q(PG, 'batterie', 'ruban_batterie'), **q(PH, 'batterie')}; B = {**fx(), **sans(PG, 'batterie', 'ruban_batterie', 'sangles'), **sans(PH, 'batterie'), **S1}
    sort('batterie, sangles ouvertes : levée', A, B, Z, 5, 1.); sort('batterie, puis vers la gauche', monte(A, 5), B, Y, 190, 4.)
def mur():
    reste = {f'vis{i}': m for i, m in enumerate(PG['vis_mur.corps.0'].decompose()) if m.bounding_box()[2] > 45}                      # all but the M4 in the ballast
    LIBRES = ('charge', 'arret', 'lidar', 'roues_avant', 'roues_arriere')                                             # unplugged, lifted out of the open clips and laid aside
    A = {**q(PG, *BASE), **{k: v - b(100, 180, -95, -50, 95, 150) if k.startswith(('s_tronc', 'usb.')) else v for k, v in q(PH, *FAISC).items()},      # the soft end by the foot follows its plug outwards
         **reste}; pied = {'prise du pied': FIX['prise_pied_fixe']}; tige = {**fx('visserie_socle', 'prise_pied_fixe'), 'tige M6': FIX['visserie_socle'] - b(-182, -150, -90, -56, 49, 70) + cy((-167, -72, 40), Z, 23, 3), **sans(PG, 'vis_mur', *BASE), **sans(PH, *FAISC, *LIBRES)}
    sort('mur d’un bloc avec ses faisceaux, une M4 et un écrou M6 ôtés, prises débranchées, fusibles et prises de la tablette décliqués', A, {k: v for k, v in {**tige, **S1}.items()} | {'berceau_batterie.corps.0': PG['berceau_batterie.corps.0'] ^ b(-200, 200, -200, 200, 0, ZTAB + 8)}, Z, 90)
    sort('prise du pied, poignée du S ôtée, crochets écartés', pied, {k: v for k, v in {**tige, **S1}.items() if k not in ('equerre_droite', 'prise_pied_mobile')}, NY, 30); sort('prise du pied, avec le mur', {k: v.translate([0, -30, 0]) for k, v in pied.items()}, tige, Z, 90)
def cartes():
    US = ('usb_roues', 'usb_bras', 'usb_alim', 'usb', 'lidar'); H_ = {k: v for k, v in sans(PH, *US).items()}
    pi = q(PG, 'calculateur'); sort('Raspberry Pi, quatre vis et ses prises ôtées', pi, {**fx(), **sans(PG, 'calculateur', 'pads_mur', 'vis_mur'), **{k: v - boite_capteurs for k, v in H_.items()}}, NY, 60)
    sd = {'microSD': b(PX0 - 14, PX0 + 1, YC - 3, YC - 1.5, 92, 104)}; h = heurts(sd, {**fx(), **sans(PG, 'calculateur'), **PH}, 1.); note(not h, f'carte microSD, vers l’arrière, tout en place {h[:3]}')
    for i, n in enumerate(('roues', 'bras')):
        A = {k: v for k, v in q(PG, 'cartes_servo').items() if k.split('.')[1] == n}; fils = {k: v for k, v in PH.items() if k.split('.')[0] not in US + ('s_tronc', 'mur', 'roues_avant', 'roues_arriere')}
        sort(f'carte Waveshare {n}, prises ôtées, crochets écartés', A, {**fx(), **{k: v for k, v in PG.items() if k not in A and not k.startswith('platine')}, **fils}, NY, 40)
    sort('relais et embase, crochets écartés', q(PG, 'relais'), {**fx(), **sans(PG, 'relais', 'platine'), **sans(PH, 'energie')}, NY, 45); sort('porte-fusibles, deux M4 ôtées', q(PG, 'porte_fusibles'), {**fx(), **sans(PG, 'porte_fusibles', 'vis_mur'), **sans(PH, 'mur', 's_tronc')}, NY, 45)
    fus = {'fusibles 12 V': b(FBX[0] + 14, FBX[1] - 14, YPL - 34 - 32, YPL - 33.2, FBZ[0] + 10, FBZ[1] - 12)}; h = heurts(fus, {**fx(), **PG, **PH}, 2.); note(not h, f'fusibles du 12 V à la pince, 32 mm devant {h[:3]}')
    fus = {f'fusible 24 V {i}': b(x + 1, x + 12, y + 13, y + 37, ZTAB + 11.2, ZTAB + 45) for i, (x, y) in enumerate(FUS)}; h = heurts(fus, {**fx(), **PG, **PH, **S1}, 2.); note(not h, f'fusibles du 24 V par le dessus {h[:3]}')
    sort('adaptateur du LiDAR, glissé vers la gauche', q(PG, 'adaptateur_lidar'), {**fx(), **sans(PG, 'adaptateur_lidar'), **sans(PH, 'lidar')}, Y, 60)
    R_ = Path(__file__).resolve().parents[2] / 'recharge/station/solides.npz'
    if R_.exists():                                                      # the induction receiver of the charging study: its own solids still fit in the rear bay and go in from above
        z = np.load(R_); RES = {n: m3.Manifold(m3.Mesh(z[n + '|v'], z[n + '|f'])) for n in ('bobine_receptrice', 'support_recepteur', 'circuit_recepteur')}
        h = heurts(RES, {**PG, **PH}, .5); note(not h, f'récepteur de recharge en place {h[:4]}'); sort('récepteur de recharge, batterie et berceau ôtés', {'circuit': RES['circuit_recepteur']}, {**sans(PG, 'berceau_batterie', 'batterie', 'sangles', 'ruban_batterie'), **sans(PH, 'clips_cables', 'batterie', 'energie', 'charge', 'roues_arriere')}, Z, 80)
boite_capteurs = b(PX0 + 28, PX0 + 60, YC - 5, YM - 2.5, 68, 80)                       # the sensor plug leaves the header first, its thin wires bend aside
# ---- 3. tools, 7 x 90 mm shaft in front of each head, and 15 mm for the fingers on two opposite sides of each plug
def outils_():
    T = {**fx(), **PG, **PH}
    for x, z in PIH: tourne(f'M2,5 du Pi ({x:.0f}, {z:.0f})', (x, YC - 3.7, z), Y, T)
    tourne('M4 du mur dans le lest, tout en place', (*VM, ZL + EP + 4.8), NZ, T, 110); h = heurts({'clé': cy((-167, -72, 58.5), Z, 60, 8)}, {**fx('visserie_socle'), **PG, **PH}, 2.); note(not h, f'clé à pipe de 10 sur l’écrou M6 {h[:3]}')
    E = {**PG, **q(PH, *FAISC)}; E = {k: v for k, v in E.items() if k.split('.')[0] in BASE + FAISC}                    # wall on the bench, everything on it
    for x, z in VB: tourne(f'M4 du porte-fusibles, fils débranchés ({x:.0f}, {z:.0f})', (x, YPL - 8, z), Y, {**fx(), **PG, **sans(PH, 'mur', 's_tronc')})
    nu = {k: v for k, v in E.items() if k.split('.')[0] in BASE}; tourne('M3 de la platine', (VP[0], YPL - 2.5, VP[1]), Y, q(PG, 'mur_froid', 'platine', 'joint_mur', 'convertisseur'))
    for x, z in VK: tourne(f'M4 du 12 V, mur à l’établi ({x:.0f}, {z:.0f})', (x, YK + 7, z), NY, nu)
    for x, z in VF: tourne(f'M3 du 5 V, mur à l’établi ({x:.0f}, {z:.0f})', (x, YI + 5, z), NY, nu)
    tourne('M3 du bloc de la puce, mur à l’établi', (CX, YI + 1.7, CZ), NY, nu)
APRES = {'usb': ('usb_bras', 'lidar'), 'usb_roues': ('usb_bras', 'lidar'), 'usb_alim': ('s_tronc',)}                 # stacked USB plugs: the outer two leave first
VOLANTES = {'arret': 25}                                                # in-line plug: lifted out of its clip, both halves in the hands
ETABLI = {'s_tronc': 'capteurs J1 et J2 : prise du connecteur du Pi, débranchée le Pi en main', 'roues_avant': 'côté moteur', 'roues_arriere': 'côté moteur'}
def occupe(c, h, T):
    bo = m3.Manifold.cube([c[j + 3] - c[j] for j in range(3)]).translate(c[:3]); return sum((bo ^ v).volume() for n, v in T.items() if n.split('.')[0] != h and bbx(bo.bounding_box(), v.bounding_box())) / bo.volume()
def doigts():
    T0_ = {**fx(), **PG, **PH, **S1}; vus = 0
    for k, m in PH.items():
        h = k.split('.')[0]
        if '.prises.' not in k or h in ('mur', 'lien_avant', 'lien_arriere', 'energie'): continue                       # on the bench, or sockets held by the shelf
        T = {n: v for n, v in T0_.items() if n.split('.')[0] not in APRES.get(h, ())}
        for i, p in enumerate(m.translate([0, 0, VOLANTES.get(h, 0)]).decompose()):
            B_ = p.bounding_box(); L = [B_[a + 3] - B_[a] for a in range(3)]; mil = [round((B_[j] + B_[j + 3]) / 2) for j in range(3)]
            if min(L) < 3 or h in ('roues_avant', 'roues_arriere') and B_[2] < 60 or h == 's_tronc' and mil[2] < 80: continue
            usb = h in ('usb', 'usb_roues', 'usb_bras', 'lidar') and mil[0] > 100; lib = {}
            if h == 'usb_bras' and usb: B_ = (B_[3] - 14, *B_[1:])                                                       # straight plug: held by its end, past the elbows
            for a in range(3):
                for s_, lo, hi in (('-', B_[a] - 15, B_[a] - .3), ('+', B_[a + 3] + .3, B_[a + 3] + 15)): c = [B_[0] + 1, B_[1] + 1, B_[2] + 1, B_[3] - 1, B_[4] - 1, B_[5] - 1]; c[a], c[a + 3] = lo, hi; lib['xyz'[a] + s_] = occupe(c, h, T)
            axe = min(max(lib[a + '-'], lib[a + '+']) for a in 'xyz'); coin = max(min(lib['y-'], lib['y+']), min(lib['z-'], lib['z+'])); vus += 1       # two opposite sides, or for a stacked USB plug the free corner of the stack
            note(axe < .2 or usb and coin < .2, f'doigts {k}#{i} {mil} : ' + ('coin libre, ' if usb and axe >= .2 else '') + ', '.join(f'{a} {100 * v:.0f} %' for a, v in lib.items()) + ' occupé')
    note(vus > 8, f'{vus} prises contrôlées ; à l’établi : ' + ' ; '.join(f'{a} ({t})' for a, t in ETABLI.items()))
def rayons():
    for n, (P, dd) in D['TR'].items():                                  # static bends: 2.75 D for a sheath, 2.35 D for one soft silicone wire or a flat servo lead
        r = rayon(reech(P, 2.5)).min() / dd
        if r < (2.7 if dd >= 5 else 2.35): note(False, f'rayon {n} Ø{dd} : {r:.2f} D')
    note(True, f"{len(D['TR'])} câbles : rayons relus")
TACHES = dict(batterie=batterie, mur=mur, cartes=cartes, outils=outils_, doigts=doigts, rayons=rayons)
LOTS = [['pose:0', 'batterie', 'rayons'], ['pose:1', 'mur'], ['pose:2', 'cartes'], ['pose:3', 'outils', 'doigts']]      # one process each: the solid library does not survive a fork
if __name__ == '__main__':
    if len(sys.argv) > 1:
        res = []
        for t in sys.argv[1:]:
            if t.startswith('pose:'): res += [une(p) for p in poses[int(t[5:])::len(LOTS)]]
            else: TACHES[t]()
            print(t, f'{time.time() - t0:.0f} s', file=sys.stderr, flush=True)
        sys.stdout.write('\n@@' + base64.b64encode(pickle.dumps((res, R))).decode()); sys.exit()
    P = [subprocess.Popen([sys.executable, __file__, *l], stdout=subprocess.PIPE, text=True) for l in LOTS]; L = [pickle.loads(base64.b64decode(p.communicate()[0].split('@@')[-1])) for p in P]
    debattement([x for r, _ in L for x in r]); tout = R + [x for _, r in L for x in r]
    for ok, t in tout: print('ok ' if ok else '!! ', t)
    bad = [t for ok, t in tout if not ok]; print(f'{time.time() - t0:.0f} s', 'ÉCHEC' if bad else 'OK', len(bad)); sys.exit(bool(bad))
