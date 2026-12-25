"""Voltage drop, heat and fuse margin of every base harness. Lengths come from geo.pkl (router), currents are ESTIMATED except the fuses.
./run.sh faisceaux.py          fails when a wire is thinner than its fuse allows, or a drop passes 3 %"""
import json, pickle, sys
RHO = {12: 5.4, 14: 8.6, 16: 13.7, 18: 21.8, 20: 34.6, 22: 55., 26: 139., 28: 221.}      # mohm/m at 20 C, copper
AMP = {12: 41, 14: 32, 16: 22, 18: 16, 20: 11, 22: 7, 26: 2.2, 28: 1.4}                  # A, chassis wiring, silicone, one or two pairs in a sheath
TR = pickle.load(open('geo.pkl', 'rb'))['TR']; import numpy as np
L = lambda *k: sum(np.linalg.norm(np.diff(TR[q][0], axis=0), axis=1).sum() for q in k) / 1000
# name, routes in a row, extra length for the fans and slack (m), gauge, mean / 10 min / peak current (A), fuse (A), rail (V)
T = [('Batterie, queue', ('batterie.0', 'batterie.1'), .05, 12, 3.0, 7, 16, 25, 25.6), ('24 V vers relais et convertisseur 12 V', ('energie.0', 'energie.1', 'energie.2'), .08, 12, 2.2, 5.8, 14.5, 25, 25.6),
     ('24 V vers convertisseur 5 V', ('energie.0', 'energie.4'), .08, 22, .5, .8, 1.3, 5, 25.6), ('12 V vers porte-fusibles', ('mur.0',), .04, 12, 4.2, 11.6, 28.8, 30, 12), ('S, J1 et J2', ('s_tronc.5', 's_tronc.1'), .05, 16, 2.0, 5, 10, 15, 12),
     ('S, J3 à J7', ('s_tronc.3', 's_tronc.0'), .05, 16, 1.0, 3, 8, 15, 12), ('12 V vers carte des roues', ('mur.2',), .02, 18, 1.2, 3.6, 10.8, 5, 12), ('Roues avant, câble de servo', ('roues_avant.0',), .02, 22, .6, 1.8, 5.4, 5, 12),
     ('Roues arrière, câble de servo', ('roues_arriere.0',), .02, 22, .6, 1.8, 5.4, 5, 12), ('Lien entre deux moteurs', ('lien_avant.0',), .03, 22, .3, .9, 2.7, 5, 12), ('Charge à la prise', ('charge.0',), .08, 18, 0, 0, 5, 7.5, 29.2), ("Arrêt d'urgence", ('arret.0', 'energie.5'), .1, 22, .08, .08, .1, 5, 25.6)]
if __name__ == '__main__':
    out = []; mal = 0; print(f"{'harness':40s} length  AWG  drop at peak      heat mean/10 min/peak   wire/fuse")
    for n, k, x, a, i0, i1, i2, f, v in T:
        l = L(*k) + x; r = 2 * l * RHO[a] / 1e3; ok = AMP[a] > f and 100 * r * i2 / v < 3; mal += not ok; out.append(dict(nom=n, longueur=round(l, 3), awg=a, chute=round(r * i2, 3), chute_pct=round(100 * r * i2 / v, 2), watts=[round(r * i * i, 3) for i in (i0, i1, i2)], fil=AMP[a], fusible=f))
        print(f"{n:40s} {l * 1000:4.0f} mm  {a}   {r * i2 * 1e3:4.0f} mV {100 * r * i2 / v:4.1f} %   {r * i0 ** 2:5.2f} / {r * i1 ** 2:5.2f} / {r * i2 ** 2:5.2f} W   {AMP[a]} A / {f} A {'ok' if ok else 'ÉCHEC'}")
    json.dump(out, open('../faisceaux.json', 'w'), indent=1, ensure_ascii=False); sys.exit(bool(mal))
