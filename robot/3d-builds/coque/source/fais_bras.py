"""Shell of the shoulder, arm and forearm. ./run.sh fais_bras.py [bras|avant_bras|joues|cou]
A limb is drawn in (t, y, s): s along it from its first joint, y across the robot, t square to both."""
from formes import *
J3, J4, J5 = np.array([0., 1245.]), np.array([190., 915.9]), np.array([360., 1210.4])
hull = lambda p: m3.Manifold.hull_points(np.asarray(p, float))
def repere(a, b):
    d = (b - a) / np.linalg.norm(b - a); return np.c_[[d[1], 0, -d[0]], [0, 1, 0], [d[0], 0, d[1]], [a[0], 0, a[1]]]
def cyl(c, r, y0, y1, b=0., n=128):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); p = []
    for e, s in ((0, b), (b * .3, b * .3), (b, 0)) if b else ((0, 0),):
        for y in (y0 + e, y1 - e): p.append(np.c_[c[0] + (r - s) * np.cos(t), np.full(n, y), c[1] + (r - s) * np.sin(t)])
    return hull(np.vstack(p))
def sec(w, y0, y1, r, e=0.):
    q = np.array(rr(w - e, (y1 - y0) / 2 - e, r - e).exterior.coords)[:-1]; q[:, 1] += (y0 + y1) / 2; return q
def membre(S, e=0.):
    """solid through stations (s, half width, y0, y1, corner), walls set back by e"""
    P = [np.c_[sec(w, a, b, r, e), np.full(56, s)] for s, w, a, b, r in S]; return union([hull(np.vstack([p, q])) for p, q in zip(P, P[1:])])
def droit(p, s0, s1): return m3.Manifold.extrude(cs(p), s1 - s0).translate([0, 0, s0])
RT = 50.                                        # drum of the shoulder: 53 in the teaser, 3 mm less so that it clears the roof of the base once folded
LIMBES = {   # stations: (s, half width, y0, y1, corner). T0: seam. legs at s
    'bras': dict(a=J3, b=J4, S=[(20, 33, -41.8, 41.2, 11), (64, 32, -41.8, 38.5, 11), (100, 26.5, -37, 25, 14), (292, 26.5, -37, 25, 14), (314, 26, -40.4, 30.6, 14), (335, 26, -40.4, 30.6, 14)], plat=(100, 292), T0=17., coupe=160., pattes=(122, 198, 274)),
    'avant_bras': dict(a=J4, b=J5, S=[(20, 29, -45.5, 36.5, 11), (56, 28, -45.5, 36.5, 11), (98, 23, -36, 32, 14), (132, 21, -33, 23, 14), (298, 21, -33, 23, 14)], plat=(132, 298), T0=14., coupe=182., pattes=(150, 215, 280))}
def clip(L):
    """rim of the first half and legs of the second one, in the constant length of the limb"""
    s, w, y0, y1, r = next(q for q in L['S'] if q[0] == L['plat'][0]); T = L['T0']; m, h = (y0 + y1) / 2, (y1 - y0) / 2; deh, ded = rr(w, h, r), rr(w - EP, h - EP, r - EP)
    yi = h - r + np.sqrt((r - EP) ** 2 - max(0, T - 3.5 - (w - r)) ** 2)                      # inside of the skin at the foot of the rim
    a = yi - 1.5; reb = sym(Polygon([(T - 4.2, a + 1.3), (T - 3.4, a), (T - 1.5, a), (T - JEU / 2, a + .9), (T - JEU / 2, 99), (T - 4.2, 99)])) & deh
    b = a - .25; pat = sym(Polygon([(T + 4, b - 1.1), (T - 5.2, b - 1.1), (T - 5.2, b + .1), (T - 4.6, b + .9), (T - 4.2, b + .9), (T - 3.5, b), (T + 4, b)])) & rr(w - .3, h - .3, r - .3)
    f = lambda p: affinity.translate(p, 0, m); return f(reb), f(pat), f(deh), f(ded)
def pince(corps, fen, e=1.6):
    """springy fingers that follow the frame: a layer e thick laid on it, inside the windows fen"""
    q = corps ^ hull_boite(fen, 6); return union([(dilate2(q, .25 + e) - dilate2(q, .25)) ^ f for f in fen])
def hull_boite(l, m): b = union(l).bounding_box(); return m3.Manifold.cube([b[k + 3] - b[k] + 2 * m for k in range(3)]).translate([b[k] - m for k in range(3)])
def dilate2(k, e):
    v = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]; return union([k] + [k.translate((np.array(d) / np.linalg.norm(d) * e).tolist()) for d in v])
def dehors(nom):
    L = LIMBES[nom]; k = membre(L['S']).transform(repere(L['a'], L['b'])); return k + (cyl(J3, RT, -41.8, 41.8, 1.) if nom == 'bras' else cyl(J4, 37, -45.5, 36.5, 1.2))
def balayage(k, c, angles):
    """k turned round the y axis through c. A joint angle q turns by -q in (x, z)"""
    o = []
    for a in angles:
        t = np.radians(a); R = np.array([[np.cos(t), 0, -np.sin(t)], [0, 1, 0], [np.sin(t), 0, np.cos(t)]]); p = np.array([c[0], 0, c[1]]); o.append(k.transform(np.c_[R, p - R @ p]))
    return union(o)
def bras_replie():
    """the bare arm over the last degrees of the fold, for the parts of S3 it comes close to"""
    return dilate(balayage(union([M_(n, Q0).simplify(.05) for n in ('bras', 'bras_2', 'couvercles_bras')]), J3, [-(q - 60) for q in np.arange(100, 113.1, 2.6)]), .8)
if __name__ == '__main__':
    veut = sys.argv[1:] or ['bras', 'avant_bras', 'joues']
    for nom in veut:
        if nom in LIMBES:
            L = LIMBES[nom]; M = repere(L['a'], L['b']); T0 = L['T0']; P = robot(nom); inv = np.linalg.inv(np.vstack([M, [0, 0, 0, 1]]))[:3]
            I = [(s, w, a, b, r) for s, w, a, b, r in L['S']]; I[0] = (0, *I[0][1:]); I.append((I[-1][0] + 20, *I[-1][1:])); ded = membre(I, EP).transform(M)
            deh = dehors(nom); s0, s1 = L['plat']
            if nom == 'bras': ded = ded + cyl(J3, RT - EP, -60, 60)
            else: ded = ded + cyl(J4, 37 - EP, -45.5 + EP, 36.5 - EP)
            peau = deh - ded; loc = union([k.simplify(.02) for n, k in P.items()]).transform(inv); gros = dilate(loc, .3); coupe = lambda a, b: m3.Manifold.cube([b - a, 400, 700]).translate([a, -200, -100])
            reb, pat, pd, pi = clip(L); an = pi - affinity.scale(pi, .8, .8); pl = peau.transform(inv)
            A = (pl ^ coupe(-99, T0 - JEU / 2)) + (droit(reb, s0, s1) - gros); B = pl ^ coupe(T0 + JEU / 2, 99)
            for s in (s0 + 2, (s0 + s1) / 2 + 22, s1 - 2.6): A = A + (droit(an & box(-99, -99, T0 - 7, 99), s, s + 2.6) - gros)
            for s in L['pattes']:
                h = 11; q = droit(pat, s - h, s + h); w = m3.Manifold.extrude(cs(Polygon([(T0 + 9, -h), (T0 + 9, h), (T0 + 1, h), (T0 - 6, h - 6), (T0 - 6, 6 - h), (T0 + 1, -h)])), 200.).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -100], [0, 1, 0, s]], float) if 0 else np.array([[1, 0, 0, 0], [0, 0, -1, 100], [0, 1, 0, s]], float)); B = B + ((q ^ w) - gros); print('   patte rognée par le robot, %', round(100 * (q ^ w ^ gros).volume() / (q ^ w).volume(), 1))
            # what comes out of the skin near the joints: cable covers, tails of the joints
            S_, lim = L['S'][-1][0] + .5, (24 if nom == 'bras' else -40); sort = ((loc - deh.transform(inv)) + (loc ^ pl)) ^ m3.Manifold.cube([400, 400, S_ - lim]).translate([-200, -200, lim]); L_ = [q for q in sort.decompose() if q.volume() > .5]
            if nom == 'bras':                                                                    # a hood over the ramp of the cables, on the shoulder
                H = [q for q in L_ if q.bounding_box()[5] < 67 and q.bounding_box()[1] < -41.5]; L_ = [q for q in L_ if not (q.bounding_box()[5] < 67 and q.bounding_box()[1] < -41.5)]; Hc = hull(np.vstack([np.array(q.to_mesh().vert_properties)[:, :3] for q in H])); de = dilate2(Hc, .8); ho = (dilate2(Hc, 2.) - de) ^ m3.Manifold.cube([400, 400, 400]).translate([-200, -200, 39.8]); ho = ho - membre(I, EP) - cyl((0, 0), RT - EP, -60, 60).transform(np.eye(4)[:3])
                print('  capot de rampe', [round(x, 1) for x in de.bounding_box()], [round(x, 1) for x in ho.bounding_box()]); zo = lambda x: m3.Manifold.cube([T0 + 1 - x, 14, 32]).translate([x, -51, 38]); ho = ho ^ coupe(-99, T0 - JEU / 2); A, B = (A - de + ho) - zo(1 - JEU / 2), B - de + (((pl ^ coupe(-99, T0 + 1)) - de + ho) ^ zo(1 + JEU / 2))      # the joint goes round the hood: each half keeps its own side of it
            for q in L_:
                b = q.bounding_box(); g = 1.; A, B = [k - m3.Manifold.cube([b[i + 3] - b[i] + 2 * g for i in range(3)]).translate([b[i] - g for i in range(3)]) for k in (A, B)]; print('  ouverture', nom, [round(x) for x in b], round(q.volume(), 1))
            if nom == 'avant_bras':                                                             # room for the arm when the elbow turns
                Lb = LIMBES['bras']; Mb = repere(J3, J4); iv = np.linalg.inv(np.vstack([Mb, [0, 0, 0, 1]]))[:3]; bo = m3.Manifold.cube([300, 300, 200]).translate([-150, -150, 296]); pts = np.vstack([np.array((k.transform(iv) ^ bo).to_mesh().vert_properties)[:, :3] for n, k in robot('bras').items() if n in ('bras_2', 'moteur_j4', 'bague_j4', 'cables_bras')]); k = (membre(Lb['S'][2:]) + hull(pts)).transform(Mb); v = balayage(k, J4, [q + 120 for q in np.arange(-140, 50.1, 2.5)]).transform(inv); v = v.simplify(.05); A, B = A - dilate(v, 1.2), B - dilate(v, 1.2)
            if nom == 'bras':                                                                    # folded, the arm comes to rest against the end of S3: the shell opens there
                k = arc(C2, 103, 140, DEHORS) + M_("s3_2", Q0).simplify(.05); v = balayage(k, J3, [q - 60 for q in np.arange(99, 113.1, 2)]).transform(inv); A, B = A - dilate(v, .8), B - dilate(v, .8)
            if nom == 'bras':                                                                    # room for the forearm, elbow folded
                k = union([M_(n, Q0).simplify(.05) for n in ('avant_bras', 'capot_j4', 'couvercles_avant_bras')]); v = balayage(k, J4, [-(q + 120) for q in (-140, -136, -132, -128, -124, -120)]).transform(inv); A, B = A - dilate(v, 1.), B - dilate(v, 1.)
            for x, k in (('1', A), ('2', B)):
                for q in k.decompose():
                    if q.volume() > 20: print('  morceau', x, round(q.volume()), [round(v) for v in q.bounding_box()])
                # too long for a 256 mm bed: printed in two (a, b), glued on an inner strip 16 mm long
                z = L['coupe']; k = plus_gros(k); lame = union([(membre(I, g) - membre(I, EP + 1.3)) ^ m3.Manifold.cube([300, 300, 8]).translate([-150, -150, z0]) for g, z0 in ((EP - .3, z - 8), (EP + .1, z))]) ^ (coupe(-99, T0 - 6) if x == '1' else coupe(T0 + 6, 99)); lame = lame - gros; k = k + lame
                k = ecrit(f'{nom}_{x}', plus_gros(k).transform(M), nom, membre=nom).transform(inv); bas = m3.Manifold.cube([400, 400, 400]).translate([-200, -200, z - 400])
                a_ = plus_gros((k ^ bas) + (lame ^ k)); b_ = plus_gros((k - bas) - dilate(lame, .1))
                for y, q in (('a', a_), ('b', b_)): t = tri(q.transform(M)); t.export(f'{PIECES}/{nom}_{x}{y}.stl'); print('   ', f'{nom}_{x}{y}', np.round(np.sort(t.bounding_box_oriented.primitive.extents)), len(q.decompose()))
        if nom == 'joues':
            sol = union([k.simplify(.02) for n, k in robot('s3_1').items() if n in ('s3_2', 'capot_j3', 'butee_j3')]); tout = union([k.simplify(.02) for n, k in robot('s3_1').items() if k.bounding_box()[5] > 1180])
            for cote, s in (('gauche', 1), ('droite', -1)):
                yb = 43.4 if s > 0 else 51.4; ga = lambda y0, y1: m3.Manifold.cube([400, y1 - y0, 400]).translate([-200, y0 if s > 0 else -y1, 1050])
                disq = lambda r, y1, b: cyl(J3, r, *sorted((s * 30, s * y1)), b)
                deh = disq(RT, 61, 1.2) + arc(C2, 86, 103 - .03, DEHORS); ded = disq(RT - EP, 61 - EP, 0) + arc(C2, 82, 104, DEDANS); k = (deh - ded) ^ ga(yb, 70)
                fen = []
                for a in (-52, 0, 52, 116, -116):
                    t = np.radians(np.array([a - 11, a + 11])); q = [(J3[0] + r * np.cos(x), J3[1] + r * np.sin(x)) for r, x in ((26, t[0]), (50, t[0]), (50, t[1]), (26, t[1]))]; fen.append(hull([[x, y, z] for x, z in q for y in (s * 44.3, s * (61 - EP + .3))]))
                bord = pince(sol, fen) - dilate(tout, .2); k = plus_gros(k + bord); k = k - dilate(tout, .2) - bras_replie()
                ecrit(f'joue_{cote}', plus_gros(k), 's3_1', filament='blanc')
                y = 36.5 if s > 0 else 45.5; ecrit(f'disque_{cote}', cyl(J4, 35., *sorted((s * y, s * (y + .8))), .3), 'avant_bras', filament='blanc')      # white disc of the elbow, held by thin tape on half 1 only: half 2 slides out under it
