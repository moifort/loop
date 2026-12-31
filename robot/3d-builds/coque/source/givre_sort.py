"""Robot and shell to one file for givre_rendu.py. ./run.sh givre_sort.py out.npz [robot.npz already written]"""
from formes import *
HAUT, PLI = dict(REST, j3=66, j4=-100, j5=20), dict(REST, j1=180, j2=0, j3=112.5, j4=-131.5, j5=-100, j6=-65, j7=0)
def famille(n):
    if n.startswith(('cable', 'gaine', 'faisceau')): return 'cable'
    if n == 'arret_urgence': return 'rouge'
    if n == 'lidar' or n.startswith('gant'): return 'noir'
    if n.startswith('roue') or 'roue_' in n: return 'roue'
    if n.startswith(('moteur', 'mecanisme', 'batterie', 'carte', 'calculateur', 'convertisseur', 'relais', 'hub', 'camera', 'platine', 'porte_fus', 'resistance', 'bobine', 'circuit', 'ecran', 'thermostat', 'diode', 'borne', 'prise')): return 'sombre'
    if n.startswith(('chassis', 'equerre', 'lest', 'barre', 'pivot', 'embase', 'axes', 'cassette', 'palier', 'lien', 'support_av', 'plots')): return 'metal'
    return 'corps'
def ajoute(o, nom, fam, lien_, k):
    t = tri(k); o[f'v|{nom}|{fam}|{lien_}'] = np.asarray(t.vertices, np.float32); o[f'f|{nom}|{fam}|{lien_}'] = np.asarray(t.faces, np.uint32)
if __name__ == '__main__':
    o = {}
    if len(sys.argv) > 2 and os.path.exists(sys.argv[2]): o = dict(np.load(sys.argv[2]))
    else:
        for n in uses:
            if n.startswith(('cables_j', 'vis')): continue
            l = lien(n); l = n if n.startswith('roue_') else l; ajoute(o, n, famille(n), l, M_(n, Q0).simplify(.03))
        if len(sys.argv) > 2: np.savez(sys.argv[2], **o)
    for n, (l, k) in coques().items():
        f = json.load(open(f'{PIECES}/{n}.json'))
        if 'bague' in f: w = arc(f['centre'], *sorted(f['bague']), box(-60, -70, 60, 70)); ajoute(o, n + '_bague', 'orange', l, k ^ w); k = k - w
        ajoute(o, n, 'blanc' if f.get('filament') == 'blanc' else 'coque', l, k)
    L = {c.split('|')[3] for c in o if '|' in c}
    for nom, q in (('haut', HAUT), ('pli', PLI)):
        Q = pose(q)
        for l in L: o[f'M_{nom}_{l}'] = Q[l] @ np.linalg.inv(Q0[l]) if l in Q and l in Q0 else np.eye(4)
    np.savez(sys.argv[1], **o); print(len(L), sorted(L))
