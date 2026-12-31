"""Shell of the S: backs (outside of the curve and both sides), inside strips, and the heel at the bottom. ./run.sh fais_s.py [s1|s2|s3]"""
from formes import *
G = np.degrees(4.5 / R0); J = np.degrees(.15 / R0)
PB = -50.6                                                              # below this angle the brackets of the base hold the outside of the S
SEG = {  # link, centre, backs (outside and both sides), strips (inside)
    's1': ('chassis', C1, [(PB, -5), (-5, 42.5), (42.5, 90 - G)], [(PB, 19.5), (19.5, 90 - G)]),
    's2': ('s2_1', C2, [(-180 + G, -135), (-135, -90 - G)], [(-180 + G, -135), (-135, -90 - G)]),
    's3': ('s3_1', C2, [(140.5, 180 - G), (103., 140.5)], [(146.5, 180 - G), (103., 146.5)])}
TOUR = {'s1': arrondi(PB, 90 - G), 's2': arrondi(-999, -90 - G), 's3': arrondi(103., 999)}      # J2 always joins two arcs of the same centre: the corners stay round there
BAGUE = {('s1', 90 - G): 1, ('s3', 180 - G): 1}                          # the end that carries the ring of J1, then of J2
PIED = m3.Manifold.cube([95.4, 200, 200]).translate([102.8, -100, 53.1])                      # the foot of the base takes over in this box
CAM = (-165.95, 1145.35)                                                                         # middle of the head camera drawer, on the inside of S3
def cles(c, a0, a1, corps, u, sens):
    """two small lugs that go into one window of the frame, against its two ends: the part cannot slide along the S"""
    band = corps ^ arc(c, a0, a1, box(*sorted((u, u - sens * 5.)), 8.) if 0 else box(min(u, u - sens * 5), -8, max(u, u - sens * 5), 8)); A = np.arange(a0 + 1, a1 - 1, .5)
    pl = [band.is_empty() or (band ^ arc(c, a, a + .5, box(min(u, u - sens * 5), -8, max(u, u - sens * 5), 8))).volume() > .5 for a in A]; best = None; i = 0
    while i < len(A):
        if pl[i]: i += 1; continue
        j = i
        while j < len(A) and not pl[j]: j += 1
        if i > 0 and j < len(A) and (j - i) * .5 * R0 * np.pi / 180 > 12 and (best is None or abs(A[i] + A[j] - a0 - a1) < abs(sum(best) - a0 - a1)): best = (A[i], A[j])
        i = j
    if best is None: return None, None
    d = np.degrees(1 / R0); x, y = best; ex = HR - EP / 2; L = []
    for s0, s1 in ((x - 2 * d, x + 4.5 * d), (y - 4.5 * d, y + 2 * d)): L.append(arc(c, s0, s1, box(*sorted((sens * ex, sens * 44.8))[:1], -6, *sorted((sens * ex, sens * 44.8))[1:], 6)))
    return union(L), best
def bout(masque, r=7.):
    """the closed end of the S, soft edge as in the teaser, same wall all over"""
    d = np.degrees(1 / R0)
    def calotte(e):
        q = r - e; b = [(-76 - q * np.sin(t) * d, q * (1 - np.cos(t)) + e) for t in np.linspace(0, np.pi / 2, 12)]
        return union([arc(C1, y1, y0 + .02, rr(HR - x1, HY - x1, max(RC - x1, 2))) for (y0, x0), (y1, x1) in zip(b, b[1:])]) + arc(C1, -76.02, -75.6 + (.5 if e else 0), rr(HR - e, HY - e, RC - e))
    return (calotte(0) - calotte(EP)) ^ arc(C1, -80, -75.5, masque)
if __name__ == '__main__':
    veut = sys.argv[1:] or list(SEG)
    for s in veut:
        l, c, D, V = SEG[s]; P = robot(l, lambda n, b: l != 'chassis' or b[5] > 245 and b[2] > 100 and not n.startswith('equerre')); sol = union([k.simplify(.02) for n, k in P.items() if not n.startswith(('cable', 'gaine', 'bornes_j'))]); fils = union([k for n, k in P.items() if n.startswith(('cable', 'gaine', 'bornes_j'))])
        gros = dilate(sol, .3) + dilate(fils, .5)
        anneau = (DEDANS - CORPS.buffer(.3)); e = np.degrees(3 / R0); m = np.degrees(20 / R0)
        for genre, seg in (('dos', D), ('ventre', V)):
            for i, (a0, a1) in enumerate(seg):
                b0, b1 = a0 + J / 2, a1 - J / 2; sens = 1 if genre == 'dos' else -1
                if genre == 'dos': k = arc(c, b0, b1, miroir(BERCEAU), rond=TOUR[s]); an = anneau & box(-22, -99, 99, 99)
                else: k = arc(c, b0, b1, miroir(BANDE)); an = anneau & box(-99, -99, -43.5, 99)
                ro = TOUR[s] if genre == 'dos' else None; vide = CORPS.buffer(.3); aj = [arc(c, x, x + e, an, rond=ro) - arc(c, x - .1, x + e + .1, vide) for x in (b0, b1 - e)];      # the ribs keep out of the windows of the frame: they would catch there when the back comes off
                og = [(a1, b1, BAGUE[s, a1])] if (s, a1) in BAGUE else []
                if og and genre == 'dos':                                                   # the ring must also pass the end of the frame when the back comes off
                    m_ = np.radians((a0 + a1) / 2); bg = bague(c, og[0][1], og[0][2], True); v0 = bg.volume(); pr = sol ^ dilate(arc(c, a1 - 7, a1 + 7, rr(80, 80, 5)), .4); bg = bg - union([pr.translate((-np.array([np.cos(m_), 0, np.sin(m_)]) * p).tolist()) for p in np.arange(0, 100, .5)]); print('   bague gardée, %', round(100 * bg.volume() / v0), [[round(x) for x in q.bounding_box()] for q in bg.decompose()]); aj += [bg]
                else: aj += [bague(c, b, q, False) for _, b, q in og]
                if genre == 'ventre':
                    pa = [pattes(c, a, -1) for a in np.linspace(b0 + m, b1 - m, 4 if a1 - a0 > 50 else 3)]; aj += pa; print('   pattes rognées par le robot, %', [round(100 * (x ^ gros).volume() / x.volume(), 1) for x in pa])
                q, w = cles(c, b0, b1, sol, sens * 47.5, sens)
                if q is not None: aj.append(q)
                k = k + (union(aj) - gros)
                if s == 's1': k = k - PIED
                if s == 's3' and genre == 'ventre':                                            # the head camera looks out; its drawer keeps its way
                    a = np.arctan2(CAM[1] - c, CAM[0]); n = -np.array([np.cos(a), 0, np.sin(a)]); y = np.array([0, 1., 0]); x = np.cross(y, n); o = np.array([CAM[0], 0, CAM[1]])
                    f = m3.Manifold.extrude(cs(rr(31.6, 49., 7)), 40.).translate([0, 0, -8]).transform(np.c_[x, y, n, o]); k = k - f
                if s == 's3' and genre == 'dos' and i == 1:                                    # roof of the shoulder, up to the drum of the arm
                    t_ = np.radians(np.linspace(0, 360, 129)[:-1]); tb = m3.Manifold.extrude(m3.CrossSection([np.c_[51.6 * np.cos(t_), 51.6 * np.sin(t_)]]), 200.).transform(np.array([[1, 0, 0, 0], [0, 0, -1, 100], [0, 1, 0, 1245]], float)); k = k + ((arc(c, 88, 103.05, BANDE) ^ m3.Manifold.cube([400, 86, 400]).translate([-200, -43, 1100])) - tb - gros)
                    from fais_bras import dehors, balayage, J3; k = k - dilate(balayage(dehors('bras'), J3, [-(q - 60) for q in (-80, -76, -72)]), 1.5)
                if s == 's3' and i == 1:
                    from fais_bras import bras_replie; k = k - bras_replie()
                k = plus_gros(k); ecrit(f'{s}_{genre}_{i + 1}', k, l, cle=None if q is None else [round(float(x), 1) for x in w], arc=[float(a0), float(a1)], centre=c, filament='transparent', **({'bague': [float(og[0][1]), float(og[0][1] + og[0][2] * np.degrees(ANNEAU / R0))]} if og else {}))
        if s == 's1':                                                                         # the heel: under PB the outside of the S is bolted to the base, so the big half comes from the inside
            b0, b1 = -76., PB - J / 2; q = None; k = arc(c, b0 + .3, b1, BERCEAU) + (union([arc(c, b1 - e, b1, anneau & box(-99, -99, 22, 99))] + ([q] if q is not None else [])) - gros)
            k = plus_gros(k + bout(box(-99, -99, COUPE - JEU / 2, 99)) - PIED); ecrit('s1_talon', k, l, cle=None if q is None else [round(float(x), 1) for x in w], arc=[b0, PB], centre=c)
            a1 = np.degrees(-np.arccos(102.8 / (R0 + 50.5))); k = arc(c, -76, a1 + 2, BANDE)      # small sole under the end of the S, behind the foot
            k = k + bout(box(COUPE + JEU / 2, -99, 99, 99)) + pattes(c, -76 + np.degrees(13 / R0)); k = plus_gros(k - PIED); ecrit('s1_semelle', k, l, arc=[-76, float(a1)], centre=c)
