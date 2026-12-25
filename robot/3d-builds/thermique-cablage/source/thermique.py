# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.5", "scipy", "matplotlib"]
# ///
"""Heat of Nano's base without a fan, with the watts corrected by the independent review (Pi 5 at full SSD, converter losses at 24 V).
uv run --no-project 3d-builds/thermique-cablage/source/thermique.py            the table, 20 s; fails when a limit or a published figure moves
uv run --no-project 3d-builds/thermique-cablage/source/thermique.py --write    refreshes thermique.json
Every watt below is an estimate: see README.md for the measurement that would settle each one."""
import json, pathlib, sys, time
from multiprocessing import Pool
from modele import *
ICI = pathlib.Path(__file__).parent.parent
#            Pi 5, microSD   24->12 at 93.5 %   24->5 V, servo cards, fuses   4 wheel servos   LiDAR    battery, 45 mohm (data sheet) + 5
W = {'station': dict(calculateur=3., convertisseur=1.2, carte=.8, roues=1.2, lidar=0., batterie=.02, induction=2.2),          # nothing sleeps with off-the-shelf boards: Pi idle, 12 V on, servos powered
     'menage': dict(calculateur=6., convertisseur=3.5, carte=2.0, roues=3.7, lidar=1.15, batterie=.4),
     'effort': dict(calculateur=7.5, convertisseur=9., carte=2.4, roues=13., lidar=1.15, batterie=2.2),
     'pointe': dict(calculateur=9.5, convertisseur=22., carte=4.0, roues=22., lidar=1.15, batterie=11.)}
W0 = {'menage': dict(calculateur=6.8, convertisseur=2.5, carte=3.3, roues=4.4, lidar=2.7, batterie=.19), 'effort': dict(calculateur=8.3, convertisseur=3.3, carte=3.8, roues=13., lidar=2.7, batterie=.47)}          # the first base, custom board, fan off
ENF = dict(aire=.0030, G=.03)       # wheel servo as today: 3.6 mm of still air under it, plastic all around
PAD = dict(aire=.0030, G=.12)       # with one soft pad 31 x 24 mm: the servo case is plastic, so 0.10 to 0.15 W/K, not the 0.4 of a metal case
MUR = dict(composants=dict(calculateur=dict(support='mur', pos=(61, 98.5), empreinte=(30, 25), interface='pad', aire=.018, haut=.056),
                           convertisseur=dict(support='mur', pos=(-85, 86), empreinte=(90, 60), interface='pad', aire=.012, haut=.07),
                           carte=dict(support=None, pos=(-49, 94), empreinte=(206, 60), interface='aucun', aire=.025, haut=.06, zone='C')),          # 5 V converter, servo cards, fuse block, relay: counted in the air
           mur=dict(ep=3., x=(-182, 112), z=(49, 126), materiau='alu1050', pattes=[(-182, -154, -84, -61), (-43, 3, -123, -85), (48, 112, -123, -85)], trous=[(-40.5, 24, 108, 126), (94, 112, 98, 126)]),
           batterie_boite=dict(x=(-90, 90), y=(-54, 113), h=77, cp=2900.), batterie_dessous=dict(ecart=2., k=.08, rayonne=False),          # 2 mm of PETG, imperfect contact
           eps_plaque=.9, eps_lest=.9, eps_equerre=.9)
LIN = dict(enveloppe=dict(materiau='lin', ep=.8, eps=.9, ouies=120.)); LIN0 = dict(enveloppe=dict(materiau='lin', ep=.8, eps=.9, ouies=0.)); NEUF = dict(moteur=PAD, **MUR)
CASES = [(f"{n}, {s} {a}", p, w[s], a) for n, p, w in (("aujourd'hui sans ventilateur", dict(moteur=ENF), W0), ('retenu nu', NEUF, W), ('retenu, housse lin', {**NEUF, **LIN}, W)) for s in ('menage', 'effort') for a in (20, 30, 35)]
CASES += [(f'{n}, station {a}', {**NEUF, **q, 'dessous': 'bouche'}, W['station'], a) for n, q in (('retenu nu', {}), ('retenu, housse lin', LIN)) for a in (20, 30, 35)]
CASES += [('retenu, housse lin, induction 10 W 30', {**NEUF, **LIN, 'dessous': 'bouche'}, {**W['station'], 'induction': 10.}, 30)]
S = lambda n, **k: (f'sensibilité, {n}', fusion(NEUF, k), W['effort'], 30)
CASES += [S('servos laissés enfermés', moteur=ENF), S('tampon 0,08 W/K', moteur=dict(aire=.003, G=.08)), S('tampon 0,20 W/K', moteur=dict(aire=.003, G=.2)), S('convection x 0,7', f_conv=.7), S('contact des pattes / 4', mur=dict(contact=625.)), S('mur de 2 mm', mur=dict(ep=2.)), S('mur en 5754', mur=dict(materiau='alu5754')), S('métal nu, sans peinture', eps_plaque=.09, eps_lest=.28, eps_equerre=.09),
          ('sensibilité, convertisseur à 90 %', NEUF, {**W['effort'], 'convertisseur': 15.}, 30),
          ('sensibilité, puissances + 30 %', NEUF, {k: v * 1.3 for k, v in W['effort'].items()}, 30), ('sensibilité, lin sans ouïes', {**NEUF, **LIN0}, W['effort'], 30)]
CLES = ('puce', 'convertisseur', 'batterie', 'lidar', 'moteur', 'mur', 'plaque', 'touche')
def un(c):
    n, p, w, a = c; r = calcule('A', None, a, dict(dict(induction=0.), **w), **p); return n, dict(watts=round(sum(w.values()), 1), **{k: round(float(r[k] or 0), 1) for k in CLES})
def pointe30(c):
    n, p, w0, w1 = c; o = fusion(fusion(CAS['A'], p), dict(ambiante=30.)); s = Socle(fusion(o, dict(watts=dict(dict(induction=0.), **w0)))); s.permanent(); T = s.T; b = Socle(fusion(o, dict(watts=dict(dict(induction=0.), **w1)))); l = {}
    for i in range(30):
        T = b.R.pas_temps(T, 10.)
        if (i + 1) * 10 in (30, 60, 300): r = b.lire(T); l[f'{(i + 1) * 10}s'] = {k: round(r[k], 1) for k in ('puce', 'convertisseur', 'moteur')}
    return n, l
if __name__ == '__main__':
    t = time.time()
    with Pool(3) as q: R = dict(q.map(un, CASES, chunksize=1)); P = dict(q.map(pointe30, [('retenu nu 30, pointe après ménage', NEUF, W['menage'], W['pointe']), ('servos enfermés 30, pointe après ménage', {**NEUF, 'moteur': ENF}, W['menage'], W['pointe'])]))
    for n, r in R.items(): print(f"{n:46s} {r['watts']:5.1f} W | puce {r['puce']:5.1f} conv {r['convertisseur']:5.1f} bat {r['batterie']:5.1f} lidar {r['lidar']:5.1f} servo {r['moteur']:5.1f} mur {r['mur']:5.1f} plaque {r['plaque']:5.1f} toucher {r['touche']:5.1f}")
    for n, l in P.items(): print(n, l)
    E = R['retenu nu, effort 30']; bad = [k for k, m in (('puce', 80), ('convertisseur', 75), ('batterie', 45), ('moteur', 65), ('mur', 55)) if E[k] > m]      # the choice holds at 30 C, bare, during a 10 min effort
    N = dict(watts=dict(retenu=W, actuel=W0), regimes=R, pointes=P); f = ICI / 'thermique.json'
    if '--write' in sys.argv: f.write_text(json.dumps(N, ensure_ascii=False, indent=1) + '\n')
    elif f.exists():
        O = json.loads(f.read_text())['regimes']; d = [(n, k) for n in O for k in O[n] if n not in R or abs(O[n][k] - R[n][k]) > .3]; bad += [f'écart avec thermique.json : {d[:4]}'] if d else []
    print(f'{time.time() - t:.0f} s', 'ÉCHEC ' + str(bad) if bad else 'OK'); sys.exit(bool(bad))
