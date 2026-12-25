"""Bodies the model draws in one piece but that are mounted one by one. Only in memory, nothing is written in the project.
lest#0 5 mm plate, lest#1 12 mm plate | visserie_socle#0-3, #10-13 M4 of the bearings, #4-9 M6 screws, #14-19 their nuts (14 rear right, on the cold wall; 15 rear left; 16-19 under the brackets), #20-23 plates of the bearings (rear right, rear left, front right, front left)
vis_carrosserie: one screw, front left support (the three others come back with the shell)
visserie_poignet #0 #1 M2 of J6 | #2 free horn J5 | #3 driven horn J5 | #4 #5 M3 of cover J5 | #6-9 M3 of horn J5
visserie_paume #0 #1 M2 of J7 | #2 horn J6 | #3-6 M3 of the palm        visserie_doigt #0 free horn J7 | #1 driven horn J7 | #2 #3 M3 right side | #4-7 M3 left side"""
import numpy as np, manifold3d as m3
RETOURNEES = {'vis_s1#5', 'vis_s1#6', 'vis_s2#3', 'vis_s2#4', 'vis_s3#0', 'vis_s3#1'}          # head outside, nut inside
ECROUS = {f'visserie_socle#{i}' for i in range(14, 20)}
B = lambda x0, x1, y0, y1, z0, z1: m3.Manifold.cube([float(x1 - x0), float(y1 - y0), float(z1 - z0)]).translate([float(x0), float(y0), float(z0)])
UA, Y = np.array([.5, 0, np.sqrt(3) / 2]), np.array([0, 1., 0])
def _refait(A, n): i = min(j for j, x in enumerate(A.TOUT) if A.nu(x) == n); A.TOUT[:] = [x for x in A.TOUT if A.nu(x) != n]; A.TOUT[i:i] = [f'{n}#{j}' for j in range(len(A._N[n]))] if len(A._N[n]) > 1 else [n]
def _palonnier(A, n, i, axe, h):
    """body i: horn and its screws; h = height of the outer face of the horn above the bottom of the body"""
    k = A.morceaux(n)[i]; M = A._mat(n, A.pose_('deplie')); w = k.transform(M); R = A.repere(-np.array(axe, float)); q = w.transform(np.c_[R, np.zeros(3)]); b = q.bounding_box(); x0 = b[0] + h; V = []
    dehors = q ^ m3.Manifold.cube([50, 400, 400], True).translate([x0 + 25.02, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2])
    for t in dehors.decompose():
        if t.volume() < 5: continue
        c = np.array(t.bounding_box()).reshape(2, 3).mean(0); bas = max(b[3] - 7., b[0]); V.append(t + m3.Manifold.cylinder(x0 + .1 - bas, 1.5, 1.5, 24).rotate([0, 90, 0]).translate([bas, c[1], c[2]]))
    p = q - dehors
    for v in V: p = p - v
    p = max(p.decompose(), key=lambda t: t.volume()); inv = np.linalg.inv(np.r_[M, [[0, 0, 0, 1]]]) @ np.r_[np.c_[R.T, np.zeros(3)], [[0, 0, 0, 1]]]; V.sort(key=lambda t: tuple(np.round(t.bounding_box()[:3], 0))); return p.transform(inv[:3]), [v.transform(inv[:3]) for v in V]
def decoupe(A):
    if 'lest' in A.TOUT: k = A.C0.K('lest'); A._N['lest'] = [k ^ B(-300, 300, -300, 300, 0, 37), k ^ B(-300, 300, -300, 300, 37, 99)]; _refait(A, 'lest')
    v = list(A.morceaux('visserie_socle')); ec = []
    bb = lambda k: k.bounding_box(); pl = [k for k in v if bb(k)[3] - bb(k)[0] > 30]; m6 = [k for k in v if abs(bb(k)[0]) < 200]; m4 = [k for k in v if bb(k)[3] - bb(k)[0] <= 30 and abs(bb(k)[0]) >= 200]; assert len(v) == 18 and len(m6) == 6 and len(m4) == 8, 'visserie_socle'; v = m4[:4] + m6 + m4[4:]
    for j in range(4, 10):
        b = v[j].bounding_box(); x, y = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2; z0 = 53 if x > 0 else 52 if y < 0 else 49; tige = m3.Manifold.cylinder(200, 3.05, 3.05, 48).translate([x, y, -50]); haut = B(x - 9, x + 9, y - 9, y + 9, z0 - .01, 99); ec.append((v[j] ^ haut) - tige); v[j] = v[j] - (haut - tige)
    A._N['visserie_socle'] = v + ec + pl; _refait(A, 'visserie_socle')
    p = list(A.morceaux('vis_carrosserie')); R = []
    if any(q.bounding_box()[2] > 51 for q in p):
        for t in [q for q in p if q.bounding_box()[2] > 51]: a = t.bounding_box(); f = min((q for q in p if q.bounding_box()[2] < 51), key=lambda q: abs(q.bounding_box()[0] - a[0]) + abs(q.bounding_box()[1] - a[1])); R.append(m3.Manifold.batch_boolean([t, f], m3.OpType.Add))
        A._N['vis_carrosserie'] = R; _refait(A, 'vis_carrosserie')
    for n, L in (('visserie_poignet', [(2, -Y, 3.06), (3, Y, 4.07)]), ('visserie_paume', [(2, UA, 4.04)]), ('visserie_doigt', [(0, -Y, 3.06), (1, Y, 4.07)])):
        base = list(A.morceaux(n)); fin = []
        for i, a, h in L: base[i], w = _palonnier(A, n, i, a, h); fin += w
        A._N[n] = base + fin; _refait(A, n)
def ergots(A):
    """the front cassette has two soft lugs that click in the windows of the brackets: taken off to try the paths"""
    k = A.C0.K('cassette_avant'); A.C0._S[A.C0.uses['cassette_avant'][0]] = k - (B(116, 130.2, 57.21, 61, 50, 66) + B(116, 130.2, -61, -57.21, 50, 66)); A._S.clear()
