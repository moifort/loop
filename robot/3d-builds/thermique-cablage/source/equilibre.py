# /// script
# requires-python = ">=3.13"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Tipping margins with the electronics at their real place: the bench counts 0.4 kg at the centre, the drawing says otherwise.
uv run --no-project 3d-builds/thermique-cablage/source/equilibre.py"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'banc'))
import numpy as np, banc, sante
V = 's1=1.077, s2=1.037, s3=1.046, masse_bras=0.287, masse_avant_bras=0.162, j4=0.21, j5=0.0745, pince=0.278, couple_j5=1.57'
#                 kg, x, y, z of the centre of mass, from the parts of the CAD project
CAS = {'banc, 0,4 kg au centre': (.4, 0, 0, 43), 'ancien socle dessiné': (1.014, -27.4, -57.1, 85.9), 'nouveau socle': (.802, 2.5, -73.9, 84.9), 'nouveau socle et cale': (.802 + float(sys.argv[1]), *[(a * .802 + b * float(sys.argv[1])) / (.802 + float(sys.argv[1])) for a, b in zip((2.5, -73.9, 84.9), map(float, sys.argv[2:5]))]) if len(sys.argv) > 4 else None}
def balance(data, p, moving_mass, r, kg, heavy, ballast=None):
    b = p['ballast'] if ballast is None else ballast; s1 = data['model']['centers'][0]; m = moving_mass * heavy; e = ICI
    parts = [(p['s1'], s1[0], 0, s1[1]), (p['j1'], 0, 0, data['axis']), (p['chassis'], 0, 0, 75), (p['battery'], 0, 0, 69.5), e, (p['wheels'] + p['drive'], 0, 0, data['wheelR']), (b, 0, 0, p['ballastHeight'])]
    load = r['held'] * kg; total = m + load + sum(k[0] for k in parts); M = r['com'] * 1000 * m + r['load'] * 1000 * load[:, None]
    for i in range(3): M[:, i] += sum(k[0] * k[1 + i] for k in parts)
    c = M / total[:, None]; room = np.minimum(p['wheelbase'] / 2 - abs(c[:, 0]), p['track'] / 2 - abs(c[:, 1])); return total, c, room, room - data['braking'] * c[:, 2]
banc.balance = balance; base = banc.defaults(banc.load_reference()); p = banc.parse_variant('x: ' + V, base)[1]
for n, e in CAS.items():
    if e is None: continue
    ICI = e; f = sante.figures(banc.evaluate((n, p))); bon = f['marge_arret'] >= 20 and f['marge_freinage'] >= 10; print(f"{'OK    ' if bon else 'ÉCHEC '}{n:26s} marge à l'arrêt {f['marge_arret']} mm (≥ 20), au freinage {f['marge_freinage']} mm (≥ 10)")
sys.exit(not bon)
