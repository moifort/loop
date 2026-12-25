"""Voltage drop, heat and fuse margin of every base harness. Lengths come from geo.pkl (router), currents are ESTIMATED except the fuses."""
import json, pickle
RHO = {14: 8.6, 16: 13.7, 18: 21.8, 20: 34.6, 22: 55., 26: 139., 28: 221.}      # mohm/m at 20 C, copper
AMP = {14: 32, 16: 22, 18: 16, 20: 11, 22: 7, 26: 2.2, 28: 1.4}                  # A, chassis wiring, silicone, one or two pairs in a sheath
TR = pickle.load(open('geo.pkl', 'rb'))['TR']; import numpy as np
L = lambda *k: max(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() for q, (P, D) in TR.items() if any(q.startswith(x) for x in k)) / 1000
# name, sheath route, extra length for the fans and slack (m), gauge, mean / 10 min / peak current (A), fuse (A), rail (V)
T = [('Battery to board', ('energie',), .16, 14, .8, 2.0, 11, 20, 24), ('Board to S, J1 and J2', ('s_tronc',), .09, 16, 2.0, 5, 10, 15, 11.5), ('Board to S, J3 to J7', ('s_tronc',), .09, 16, 1.0, 3, 8, 15, 11.5),
     ('Board to front wheels', ('avant',), .10, 20, .6, 1.8, 5.4, 7.5, 11.5), ('Board to rear wheels', ('arriere',), .10, 20, .6, 1.8, 5.4, 7.5, 11.5), ('Manual charge', ('charge',), .10, 18, 0, 0, 5, 7.5, 29.2), ('Emergency stop, one channel', ('arret',), .08, 26, .02, .02, .02, 1, 5)]
if __name__ == '__main__':
    out = []; print(f"{'harness':24s} length  AWG  drop at peak      heat mean/10 min/peak   wire/fuse")
    for n, k, x, a, i0, i1, i2, f, v in T:
        l = L(*k) + x; r = 2 * l * RHO[a] / 1e3; out.append(dict(nom=n, longueur=l, awg=a, chute=r * i2, chute_pct=100 * r * i2 / v, watts=[r * i * i for i in (i0, i1, i2)], fil=AMP[a], fusible=f))
        print(f"{n:24s} {l * 1000:4.0f} mm  {a}   {r * i2 * 1e3:4.0f} mV {100 * r * i2 / v:4.1f} %   {r * i0 ** 2:5.2f} / {r * i1 ** 2:5.2f} / {r * i2 ** 2:5.2f} W   {AMP[a]} A / {f} A {'ok' if AMP[a] > f else 'TOO THIN'}")
    json.dump(out, open('../faisceaux.json', 'w'), indent=1)
