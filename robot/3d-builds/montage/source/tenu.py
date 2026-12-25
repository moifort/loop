"""Does every part STAY where it was put? The other checks prove that a part can come out; this one proves that it does not come out alone.
./run.sh tenu.py [names]      robot complete, exact solids -> out/tenu.json ; exit 1 when something is loose
1 parts    each rigid body is pushed 26 ways: it may move 2 mm at most before it meets something. A glued or taped body is declared in the step that sticks it (`colle=[...]`): it must touch what it is stuck to, already there at that step
2 blocks   the same for each block mounted at the table (`poser`), moved in one piece
3 screws   the point of each screw bites in something (hole smaller than the thread, or a nut), and no screw goes through a circuit board
4 falls    a block set down before its screws stands by itself (centre of gravity above what carries it), or the step says who holds it (`deux_mains`, `maintien`)"""
import os, sys, json, multiprocessing as mp
PAS = (.3, .6, 1, 1.5, 2, 3, 5, 10, 20, 40); JEU = 2.
ECROUS = {f'visserie_socle#{i}' for i in range(14, 20)}
CARTES = ('hub_usb', 'lidar', 'convertisseur_5v')                      # a screw through one of these is a mistake; the Pi and the cameras are meant to be screwed through their own holes
LIBRES = {          # body -> why this check does not apply to it: what holds it is bought with it, or is not drawn
    'boutons_pied': 'vissé sur son axe, le filet n’est pas dessiné', 'mecanisme_j1#8': 'vis centrale du servo, livrée avec lui', 'mecanisme_j2#4': 'vis centrale du servo, livrée avec lui',
    'prise_pied_mobile': 'poignée enfichée, broches non dessinées', 'prise_s1#0': 'soudée au capteur Hall, qui est collé', 'prise_s2#2': 'soudée au capteur Hall, qui est collé', 'prise_s1#1': 'fiche verrouillée dans le servo', 'prise_s2#0': 'fiche verrouillée dans le servo',
    'bloc plaque': 'elle repose sur ses deux cales'}
INSERTS = {'vis_tiroir#2': 'insert laiton M4 posé à chaud dans S3-1, trou de 5,8 mm', 'vis_hub#0': 'insert laiton M3 posé à chaud dans S3-1', 'vis_hub#1': 'insert laiton M3 posé à chaud dans S3-1'}          # screws that bite in a brass insert the drawing leaves out
ACHAT = ('essieu_',)                                                    # tapped in the bought hub, drawn with a clearance hole so that the bodies stay apart: the hub is body #0
def _E():
    global At, E, SQ, V, MORD
    import atelier as At, verifie as V, sequence as SQ; E = At.Etat('.*'); MORD = json.load(open('out/mord.json')) if os.path.exists('out/mord.json') else {}          # screw -> the part its thread bites in: the two move together
def cg(k):
    import numpy as np
    g = k.to_mesh(); v = np.array(g.vert_properties)[:, :3].astype(float); f = np.array(g.tri_verts); a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; w = np.einsum('ij,ij->i', a, np.cross(b, c)) / 6; return ((a + b + c) / 4 * w[:, None]).sum(0) / w.sum()
def jeu(L, sangle=False):
    """largest free move, its direction, and what stops the others"""
    L = [*L, *(v for v, m in MORD.items() if m in L)]; k = At._solide(E, L); h = set(L); s = max(.6, min(3., k.volume() * .0004)); touche = lambda q: {**At.heurte(E, q, h, .2), **({n: v for n, v in At.heurte(E, q, h, .2, True).items() if n.startswith('sangles')} if sangle else {})}; v0 = touche(k); R = []; par = set()
    for d in At.DIR26:
        t = 0
        for p in PAS:
            x = {n: v for n, v in touche(k.translate(d * p)).items() if v > v0.get(n, 0) + s}
            if x: par |= set(x); break
            t = p
        R.append((t, At.NOMD(d)))
    R.sort(key=lambda r: -r[0]); return dict(jeu=R[0][0], vers=R[0][1], libres=sum(t > JEU for t, _ in R), par=sorted(par)[:6])
def colle(n):
    """a stuck body: largest face, mm2, that finds something within the thickness of the glue (0.6 mm) or of the tape (1.2 mm)"""
    k = E.sol(n); G = (0, .2, .5, .8, 1.1) if n.startswith(RUBAN) else (0, .2, .5); v = lambda d, g: sum(At.heurte(E, k.translate([x * g for x in d]), {n}, .02).values()); return round(max(v(d, g + .1) - v(d, g) for d in At.DIR26[:6] for g in G) / .1, 1)
RUBAN = ('adaptateur_lidar', 'hub_usb', 'pads_mur', 'plots_moteurs', 'ruban')
def au_cable(n):
    """a plug or a mark moulded on a cable: a tenth of it is inside the cable"""
    k = E.sol(n); return sum(v for m, v in At.heurte(E, k, {n}, .1, True).items() if At.est_souple(m)) > .1 * k.volume()
def un(a):
    if 'At' not in globals(): _E()
    g, n, L = a
    if g == 'vis': return a[:2], vis(n)
    if g == 'piece' and au_cable(n): return a[:2], dict(jeu=0, cable=True)
    if g == 'colle': tout, E.n = E.n, L; x = colle(n); E.n = tout; return a[:2], dict(aire=x)          # with only what is there at that step: glued to a part that comes later is glued to nothing
    return a[:2], jeu(L, any(x.startswith('batterie') for x in L))
def vis(n):
    """how many mm of the thread run in material, for each neighbour: a thin ring just outside the thread, so that a clearance hole counts for nothing"""
    R = []
    for v in At.vis_de(E, n):
        r = max(v.tige, v.m if v.tige < v.m else 0) / 2 + .06; k = At.C0.cylindre(v.p, v.d, v.L, r, 48) - At.C0.cylindre(v.p - v.d, v.d, v.L + 2, r - .05, 48); s = k.volume() / v.L; b = {m: round(float(x / s), 1) for m, x in At.heurte(E, k, {v.nom}, .02).items() if x / s > .4}
        R.append(dict(nom=v.nom, m=v.m, L=round(float(v.L), 1), ecrou=bool(v.ecrou), mord=b, carte={m: float(x) for m, x in At.heurte(E, v.k, {v.nom}, 1.).items() if m.startswith(CARTES)}))
    return R
def tombe(e, avant, mob, apres):
    """a block set down on the robot, screws not yet in: how far its centre of gravity is outside what carries it, mm"""
    import numpy as np; from scipy.spatial import ConvexHull
    F = At.Etat(['a^'], e.get('pose', 'deplie')); F.n = avant; dur = [n for n in mob if not At.est_souple(n)]; k = At._solide(F, dur); M = 0; C = np.zeros(3)
    for n in mob: g = At.masse(n); M += g; C += g * cg(F.sol(n))
    C /= M; P = []; q = k.translate([0, 0, -.8])
    for n in avant:
        if At.est_souple(n): continue
        x = q ^ F.sol(n); x = x - (k ^ F.sol(n))
        if x.volume() > .3: P.append(np.array(x.to_mesh().vert_properties)[:, :2])
    if not P: return dict(masse=round(M), dehors=999., cg=C.round().tolist())
    P = np.concatenate(P); H = ConvexHull(P); return dict(masse=round(M), dehors=round(float((H.equations[:, :2] @ C[:2] + H.equations[:, 2]).max()), 1), cg=C.round().tolist())
if __name__ == '__main__':
    _E(); a = sys.argv[1:]; colles = {n for e in SQ.ETAPES for n in At.TAB(e.get('colle', []))}
    T = [n for n in At.TOUT if not At.est_souple(n)]; VISSES = {m for e in SQ.ETAPES for m in At.TAB(e.get('vis', []))}; corps = [n for n in T if n not in VISSES and not At.est_vis(n) and not n.startswith('visserie') and At.nu(n) not in LIBRES and n not in LIBRES]
    J = [('piece', n, [n]) for n in corps if n not in colles] + [('colle', n, ap) for e, av, mob, v, ap in V.etats(SQ.ETAPES) for n in At.TAB(e.get('colle', []))] + [('vis', n, None) for n in T if n in VISSES]
    B = {}
    for e, av, mob, v, ap in V.etats(SQ.ETAPES):
        if e.get('poser') and not e.get('banc') and f"bloc {e['poser']}" not in LIBRES: J.append(('bloc', e['poser'], [n for n in mob if not At.est_souple(n)])); B[e['id']] = (e, av, mob, ap)
    if a: J = [j for j in J if any(x in j[1] for x in a)]
    J.sort(key=lambda j: -(len(j[2] or []))); R = {}; N = int(os.environ.get('N', 4))
    for lot in ([j for j in J if j[0] == 'vis'], [j for j in J if j[0] != 'vis']):          # screws first: what they bite in moves with them
        with mp.get_context('spawn').Pool(N) as P:
            for (g, n), r in P.imap_unordered(un, lot, chunksize=2): R[f'{g} {n}'] = r
        if not a and lot and lot[0][0] == 'vis': json.dump({v['nom']: v['nom'].split('#')[0] + '#0' if v['nom'].startswith(ACHAT) else max(v['mord'], key=v['mord'].get) for k, r in R.items() for v in r if v['mord'] or v['nom'].startswith(ACHAT)}, open('out/mord.json', 'w'))
    a or json.dump(R, open('out/tenu.json', 'w'), indent=1, ensure_ascii=False); mal = []
    for k, r in sorted(R.items()):
        g = k.split(' ')[0]
        if g in ('piece', 'bloc') and r['jeu'] > JEU: mal.append(f"{k} : bouge de {r['jeu']} mm vers {r['vers']} ({r['libres']} sens libres)")
        if g == 'colle' and r['aire'] < 8: mal.append(f"{k} : collé sur {r['aire']} mm2 seulement")
        if g == 'vis':
            for v in r:
                if not v['ecrou'] and v['nom'] not in ECROUS and v['nom'] not in INSERTS and not v['nom'].startswith(ACHAT) and max(v['mord'].values(), default=0) < .6 * v['m']: mal.append(f"vis {v['nom']} M{v['m']} : filet pris sur {max(v['mord'].values(), default=0)} mm seulement {v['mord']}")
                if v['carte']: mal.append(f"vis {v['nom']} : traverse {v['carte']}")
    for i, (e, av, mob, ap) in ([] if a else B.items()):
        t = tombe(e, av, mob, ap)
        if t['dehors'] > -3 and not e.get('deux_mains') and not e.get('maintien'): mal.append(f"{i} {e['titre'][:60]} : lâché, il tombe ({t['masse']} g, {t['dehors']} mm hors de l’appui)")
    print(f'{len(R)} essais, {len(mal)} défauts'); print('\n'.join('PB ' + m for m in mal) or 'OK : chaque pièce reste en place'); sys.exit(bool(mal))
