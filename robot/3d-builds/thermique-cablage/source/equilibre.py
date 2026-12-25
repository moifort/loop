# /// script
# requires-python = ">=3.13"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Tipping margins with the battery and the electronics at their real place: the bench counts 2 kg and 0.4 kg at the centre, the drawing says otherwise.
uv run --no-project 3d-builds/thermique-cablage/source/equilibre.py            fails under 20 mm at rest or 10 mm while braking
./run.sh masses.py  prints the masses and centres below, from geo.pkl"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'banc'))
import numpy as np, banc, sante
V = 's1=1.077, s2=1.052, s3=1.029, masse_bras=0.284, masse_avant_bras=0.162, j4=0.21, j5=0.0745, pince=0.278, couple_j5=1.57'
#                                                    kg, x, y, z of the centre of mass, from the parts of the CAD project
CAS = {'banc, tout au centre': dict(), 'carte sur mesure (24/12)': dict(boards=(.802, 2.5, -73.9, 84.9)),
       'pièces du commerce': dict(battery=(2.958, -.3, 30.9, 89.9), boards=(1.545, -40.8, -62.7, 87.), ballast=(10.603, 0, 0, 42))}
def balance(data, p, moving_mass, r, kg, heavy, ballast=None):
    b = p['ballast'] if ballast is None else ballast; s1 = data['model']['centers'][0]; m = moving_mass * heavy
    parts = [(p['s1'], s1[0], 0, s1[1]), (p['j1'], 0, 0, data['axis']), (p['chassis'], 0, 0, 75), ICI.get('battery', (p['battery'], 0, 0, 69.5)), ICI.get('boards', (p['boards'], 0, 0, 43)), (p['wheels'] + p['drive'], 0, 0, data['wheelR']), ICI.get('ballast', (b, 0, 0, p['ballastHeight']))]
    load = r['held'] * kg; total = m + load + sum(k[0] for k in parts); M = r['com'] * 1000 * m + r['load'] * 1000 * load[:, None]
    for i in range(3): M[:, i] += sum(k[0] * k[1 + i] for k in parts)
    c = M / total[:, None]; room = np.minimum(p['wheelbase'] / 2 - abs(c[:, 0]), p['track'] / 2 - abs(c[:, 1])); return total, c, room, room - data['braking'] * c[:, 2]
banc.balance = balance; base = banc.defaults(banc.load_reference()); p = banc.parse_variant('x: ' + V, base)[1]
for n, ICI in CAS.items():
    f = sante.figures(banc.evaluate((n, p))); bon = f['marge_arret'] >= 20 and f['marge_freinage'] >= 10; print(f"{'OK    ' if bon else 'ÉCHEC '}{n:26s} marge à l'arrêt {f['marge_arret']} mm (≥ 20), au freinage {f['marge_freinage']} mm (≥ 10)")
sys.exit(not bon)
