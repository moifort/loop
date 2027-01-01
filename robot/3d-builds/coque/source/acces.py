"""Hands and tools in the base once the shell is off, before and after the moves of dispo.py. ./run.sh acces.py   Solids only, nothing is measured.
For each part: the ways it can leave in a straight line; for each screw: a 7 mm screwdriver, 90 mm long; for each terminal: 15 mm above its levers."""
from formes import *
import formes, dispo
from concurrent.futures import ThreadPoolExecutor
MOU = ('cable', 'faisceau', 'colliers_socle', 'gaine')
PIECES_ = ['batterie', 'fusible_f1', 'fusibles_fils', 'porte_fusibles', 'convertisseur_5v', 'cartes_servo', 'relais_roues', 'relais', 'borne_12v', 'calculateur', 'prise_charge', 'cassette_avant', 'cassette_arriere', 'arret_urgence', 'lidar', 'support_avant_gauche', 'carte_protection']
AVEC = {'batterie': ('sangles',), 'calculateur': ('vis_platine', 'cables_recepteur'), 'cartes_servo': ('vis_platine', 'convertisseur_5v'), 'convertisseur_5v': ('vis_platine',), 'relais_roues': ('vis_platine',), 'relais': ('vis_platine',), 'porte_fusibles': ('vis_platine', 'diode_frein'), 'arret_urgence': ('support_arret', 'visserie_socle'),
        'lidar': ('vis_lidar', 'adaptateur_lidar'), 'support_avant_gauche': ('prise_charge', 'bornes_charge', 'visserie_socle'), 'cassette_avant': ('visserie_socle', 'camera_avant'), 'cassette_arriere': ('visserie_socle',), 'carte_protection': ('vis_recepteur', 'cables_recepteur')}      # what goes first, or with it
LEVE = {'convertisseur_5v': 2.5, 'cartes_servo': 4., 'calculateur': 4.}                       # first lifted by as much, over its lip or out of its clips
VERS = {'haut': (0, 0, 1), 'gauche': (0, 1, 0), 'droite': (0, -1, 0), 'avant': (1, 0, 0), 'arrière': (-1, 0, 0)}
def loin(a, b): return any(a[i] > b[i + 3] or b[i] > a[i + 3] for i in range(3))
def etat(get):
    K = {n: get(n, Q0).simplify(.03) for n in uses if (lien(n) == 'chassis' or n.startswith('roue_') and len(n.split('_')) == 3)}; B = {n: k.bounding_box() for n, k in K.items()}; o = {}
    def gene(k, sauf, mou, seuil=3.):
        b = k.bounding_box(); return [(n, round(v)) for n, q in K.items() if n not in sauf and n.startswith(MOU) == mou and not loin(b, B[n]) and (v := (k ^ q).volume()) > seuil]
    def sort_(t):
        n, d = t; k = K[n].translate([0, 0, LEVE.get(n, 0)]); r = {}; base = {m for m, v in gene(k, {n}, False, .5) + gene(k, {n}, True, .5)}      # what already touches it at rest: its plugs, its seat
        for p in (2, 5, 9, 14, 20, 28, 38, 50, 65):
            q = k.translate([p * x for x in VERS[d]])
            for m, v in gene(q, {n, *AVEC.get(n, ())}, False) + gene(q, {n, *AVEC.get(n, ()), *base}, True): r.setdefault(m, p)
        return n, d, r
    def vis(t):
        n, i, q = t; b = np.array(q.bounding_box()); e = b[3:] - b[:3]; a = int(np.argmax(e)); best = None
        if e[a] < 4: return None
        c = (b[:3] + b[3:]) / 2; z = np.eye(3)[a]; aire = []
        for s in (1, -1):                                                # the head is at the thicker end
            w = b.copy(); w[a if s < 0 else a + 3] += 0; lo, hi = b[:3].copy(), b[3:].copy()
            if s > 0: lo[a] = hi[a] - 1.
            else: hi[a] = lo[a] + 1.
            aire.append((q ^ m3.Manifold.cube((hi - lo + .02).tolist()).translate((lo - .01).tolist())).volume())
        R_ = []
        for s in (1, -1):                                                # a stud or a screw with no clear head: the easier end
            if max(aire) > 1.1 * min(aire) and s != (1 if aire[0] >= aire[1] else -1): continue
            p = c + z * s * (e[a] / 2 + .3); R = {0: [0, 90 * s, 0], 1: [-90 * s, 0, 0], 2: [0, 0 if s > 0 else 180, 0]}[a]; k = m3.Manifold.cylinder(90, 3.5, 3.5, 24).rotate(R).translate(p.tolist()); R_.append((gene(k, {n, 'sangles'}, False), gene(k, {n}, True), s))
        f, m, s = min(R_, key=lambda x: (sum(v for _, v in x[0]), sum(v for _, v in x[1])))
        return n, i, np.round(c).astype(int).tolist(), 'xyz'[a] + '-+'[s > 0], f, m
    def borne(t):
        n, i, q = t; b = q.bounding_box(); k = dispo.bte(b[0], b[3], b[1], b[4], b[5] + .3, b[5] + 15); v = k.volume(); return n, i, round(sum(x for _, x in gene(k, {n}, False)) / v, 2), round(sum(x for _, x in gene(k, {n}, True)) / v, 2)
    with ThreadPoolExecutor(5) as ex:
        o['sort'] = {(n, d): r for n, d, r in ex.map(sort_, [(n, d) for n in PIECES_ for d in VERS])}
        o['vis'] = [v for v in ex.map(vis, [(n, i, q) for n in ('visserie_socle', 'vis_platine', 'vis_recepteur') if n in K for i, q in enumerate(K[n].decompose())]) if v]
        o['borne'] = list(ex.map(borne, [(n, i, q) for n in ('bornes', 'borne_12v', 'bornes_charge') for i, q in enumerate(K[n].decompose())]))
    return o
if __name__ == '__main__':
    avant, apres = etat(formes._M), etat(M_)
    print('SORTIES : par où chaque pièce sort tout droit. Entre parenthèses, les fils à écarter')
    for n in PIECES_:
        t = []
        for o in (avant, apres):
            l = [d + (f" ({', '.join(f)})" if (f := [m for m in r if m.startswith(MOU)]) else '') for d in VERS for r in [o['sort'][n, d]] if not [m for m in r if not m.startswith(MOU)]]; t.append(' | '.join(l) or 'aucune : ' + str({d: dict(list(o['sort'][n, d].items())[:3]) for d in ('haut', 'gauche', 'droite')}))
        print(f'{n:22s} avant {t[0]}\n{"":22s} après {t[1]}')
    for nom, o in (('avant', avant), ('après', apres)):
        v = [x for x in o['vis'] if x[4]]; w = [x for x in o['vis'] if x[5] and not x[4]]; print(f'TOURNEVIS {nom} : {len(o["vis"])} vis, {len(v)} gênées par une pièce, {len(w)} par un fil seulement'); [print('  ', x) for x in v + w]
    print('BORNES, part occupée 15 mm au-dessus (pièces, fils)'); print('  avant', avant['borne']); print('  après', apres['borne'])
