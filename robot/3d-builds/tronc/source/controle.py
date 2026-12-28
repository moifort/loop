"""./run.sh controle.py : contacts, clearances and masses of the example. The bodies come from the last project, unfolded and folded."""
import sys, numpy as np
from commun import *; from geometrie import *
def vis_bouts():
    """screws of the two joints that stay; the one in the middle is gone"""
    return m3.Manifold.batch_boolean([q for q in M_('vis_s1', Q0).decompose() if not A0 + 5 < np.degrees(np.arctan2(q.bounding_box()[2] - 462, q.bounding_box()[0])) < A1 - 5], m3.OpType.Add)
T, B, A, P = tronc([M_('s1_1', Q0), M_('s1_4', Q0), vis_bouts()]), [bras(a) for a in APPUIS[1:-1]], aimants(), plaques(); (F, Z), (F2, _), Jc = tissu(), tissu(False), joncs()
tr = T[0] + T[1]; br = m3.Manifold.batch_boolean(B, m3.OpType.Add); pl = m3.Manifold.batch_boolean(list(P.values()), m3.OpType.Add); jo = m3.Manifold.batch_boolean(Jc, m3.OpType.Add)
def deplace(n):
    k = M_(n, Q0); g = k.to_mesh(); return m3.Manifold(m3.Mesh(ecarte(np.array(g.vert_properties)[:, :3]).astype(np.float32), g.tri_verts))
G = deplace('gaine_s1'); v = lambda a, b: round((a ^ b).volume(), 1)
print('gaine', G.status(), 'contre tronc', v(G, tr), 'bras', v(G, br), 'plaques', v(G, pl), 'tissu', v(G, F), 'joncs', v(G, jo), 'mm3 ; jeu gaine-tronc', round(G.min_gap(tr, 30), 1), 'gaine-plaque', round(G.min_gap(pl, 30), 1))
print('plaques contre tronc', v(pl, tr), 'bras', v(pl, br), '; tissu contre tronc', v(F, tr), 'bras', v(F, br), 'joncs', v(F, jo), '; joncs contre bras', v(jo, br), '(serrés dans les coins)')
for n in ('s1_1', 's1_4', 'moteur_j1', 'couvercle_j1', 'vis_s1'):
    k = M_(n, Q0)
    if n == 'vis_s1': k = vis_bouts()
    print(n, 'contre tronc', v(k, tr), 'plaques', v(k, pl), 'tissu', v(k, F))
plie = pose(dict(REST, j1=180, j2=0, j3=113, j4=-129.2, j5=-100, j6=-80, j7=0)); an = M_('s1_2', Q0) + M_('s1_3', Q0)
mob = [(n, M_(n, plie)) for n in uses if n.startswith(('s2_', 's3_', 'bras', 'avant_bras', 'poignet', 'paume', 'doigt', 'gant', 'capot', 'couvercle', 'moteur', 'support_hub', 'tiroir')) and n not in ('couvercle_j1', 'moteur_j1')]
def loin(a, b): a, b = np.array(a).reshape(2, 3), np.array(b).reshape(2, 3); return np.linalg.norm(np.maximum(0, np.maximum(a[0] - b[1], b[0] - a[1])))
for nom, X in (('aujourd’hui', an), ('plaques', pl + tr), ('tissu sur joncs', F + tr), ('tissu seul', F2 + tr)):
    best = (60, '')
    for d, n, k in sorted(((loin(k.bounding_box(), X.bounding_box()), n, k) for n, k in mob), key=lambda q: q[0]):
        if d < best[0]: best = min(best, (round(k.min_gap(X, best[0]), 1), n))
    print('plié, plus proche pièce mobile,', nom, best)
g = lambda m: m.volume() / 1000 * 1.25
an_ = 282 + float(re.search(r'mass ([\d.]+) g', open(f'{PROJ}/s1_3.part.txt').read())[1]); k = an_ / g(an)
print(f'aujourd’hui {an_:.0f} g imprimés ({k:.0%} du plein) ; même remplissage : tronc {g(tr)*k:.0f}, trois jeux de bras {g(br)*k:.0f}, plaques pleines {g(pl):.0f}, joncs {g(jo):.0f}, tissu à 300 g/m² {F.volume()/P_T/1e6*300:.0f} g')
