"""Plays one gesture with one hand size: gestes.py <gesture> <size>. Writes out/<gesture>-<size>.pkl and prints the verdict."""
import sys, pickle, time, os
from solveur import *
S, T, K, F_ = Champ(FIXE), Champ(TIROIR), Champ(CAMERA), Champ(FERME); YV = 22.5; os.makedirs('out', exist_ok=True); X, Y_, Z_ = np.eye(3); SORT = 45.
MOL = Cyl(6.6, 19.6, 8.); JOUES = [Bloc(6.6, 16, 45.1, 47.7, -8, 8), Bloc(6.6, 16, -47.7, -45.1, -8, 8)]     # variants: tall knurled screw, two 9 mm cheeks at the ends of the drawer
def tour(h, xs, doigts, r): return lambda th: [(d, np.array([xs, r * np.cos(th + a), YV + r * np.sin(th + a)]), np.array([0, np.cos(th + a), np.sin(th + a)])) for d, a in doigts]
def meilleur(P, dep, n=60):
    Q, f = P.resoudre(dep, n); B = [P.bilan(q) for q in Q[:8]]; i = next((i for i, b in enumerate(B) if bon(b)), 0); return Q[i], f[i], B[i]
def coude(M, q): c, *_ = M.spheres(q[None]); return (c[0, -1] + c[0, -17]) / 2
def visser(M, h, r, doigts, obst, rng, recul, **o):
    """doigts: (finger, x, angle). Best start angle, then the arc in 10 degree steps with the same fingers on the same spots and the elbow still, then the way out"""
    C = lambda th: [(d, np.array([x, r * np.cos(th + a), YV + r * np.sin(th + a)]), np.array([0, np.cos(th + a), np.sin(th + a)])) for d, x, a in doigts]; mk = lambda th, **p: Prise(M, C(th), obst, [h], **o, **p); R = []
    from scipy.spatial.transform import Rotation as Ro; L = Prise(M, C(0), obst[1:], [h], coude=False, **o); dep = departs(rng, 24, (doigts[0][1], 0, YV), -X, 130, .5); dep[:, 13:] = L.rep[13:]; dep = dep if 'paume' in o else np.concatenate([dep[:12], autour(Prise(M, C(0), [], [h], coude=False), rng, 12)]); Q, f = L.resoudre(dep, 40); c0 = np.array([0, 0, YV])
    def tourne(q, th): q = q.copy(); T_ = Ro.from_rotvec(X * th); q[:3] = c0 + T_.apply(q[:3] - c0); q[3:6] = (T_ * Ro.from_rotvec(q[3:6])).as_rotvec(); return q
    for th in np.arange(0, 2 * np.pi, np.pi / 4): q, f, b = meilleur(mk(th), np.array([tourne(p, th) for p in Q[:3]]), 30); R.append((not bon(b), f, th, q, b))
    R.sort(key=lambda t: t[:2]); _, f, th0, q0, b0 = R[0]; arc = {0: (q0, b0)}; stop = []; e0 = coude(M, q0)
    for sg in (1, -1):
        q = q0
        for k in range(1, 8):
            P = mk(th0 + sg * k * r_(10), coude0=e0); Q, _ = P.resoudre(np.array([q, tourne(q, sg * r_(10))]), 25); b = P.bilan(Q[0]); dj = np.abs(Q[0][6:] - q[6:]).max()
            if not bon(b) or dj > r_(35): stop.append((sg * k * 10, 'joint jump %.0f°' % np.degrees(dj) if bon(b) else {a: round(v, 1) if isinstance(v, float) else v for a, v in b.items()})); break
            q = Q[0]; arc[sg * k] = (q, b)
    c, rr, *_ = M.spheres(q0[None]); out = [float((obst[0](c[0] + X * d) - rr).min()) for d in range(0, recul + 1, 5)]
    return dict(ok=bon(b0) and len(arc) > 6, th0=th0, q=q0, bilan=b0, arc=arc, degres=10 * (len(arc) - 1), stop=stop, sortie=min(out), essais=[(round(np.degrees(t[2])), not t[0], round(t[1])) for t in R])
MANCHE = REPOS.copy(); MANCHE[13:] = r_(np.array([0, 40, 45, 25, 0, 55, 60, 35, 0, 62, 70, 40, 0, 65, 72, 42]))
MAN = (75, 170, 12.)                      # handle: from, to, radius
def g_tournevis(M, rng): return visser(M, Cyl(*MAN), MAN[2], (('pouce', 95, 0), ('index', 90, r_(-145)), ('majeur', 108, r_(-195))), [F_, Cyl(5, 75, 2.)], rng, 100, paume=(np.array([MAN[1] - 2, 0, YV]), .25), repos=MANCHE)
def g_molette(M, rng): return visser(M, MOL, 8., (('pouce', 16.5, 0), ('index', 16.5, r_(180))), [F_] + JOUES, rng, 0, axe=(-X, 3))
def g_saisir(M, rng):
    """where a fingertip can touch the closed drawer, and whether friction there can pull it out"""
    import trimesh; v, f = pickle.load(open('zone.pkl', 'rb'))['tiroir']; m = trimesh.Trimesh(v, f, process=False); p, i = trimesh.sample.sample_surface(m, 20000, seed=2); n = m.face_normals[i]; r = M.rayon('index')
    R = {}
    for mu in (.4, .6, .8):
        c = p + n * (r + .3); libre = np.minimum(S(c), np.minimum(T(c), K(c))) > r - 1.2; devant = c[:, 0] > -2
        for x in (15, 40, 80): libre_x = np.minimum(S(c + X * x), T(c + X * x)) > r - 1.2; devant &= libre_x                       # finger comes straight in
        k = libre & devant; tire = k & (n[:, 0] < np.sin(np.arctan(mu))); a = m.area / len(p); R[mu] = (round(k.sum() * a), round(tire.sum() * a), p[tire], n[tire])
    big = R[.6]; return dict(ok=big[1] > 60, surfaces={mu: v[:2] for mu, v in R.items()}, ou=big[2][:400], nn=big[3][:400])
def g_pousser(M, rng):
    """index hooked behind the drawer, through any window: pushes it out"""
    best = None
    for nom, vers, cible in (('fenêtre du bas', (-.6, 0, -.8), (-20, 0, 50)), ('côté câbles', (-.3, -1, -.1), (-34, 40, 10)), ('treillis du dos', (1, 0, 0), (-60, 0, 0)), ('côté fermé', (-.2, 1, 0), (-34, -40, 0))):
        for y, z in ((22.5, 9), (-22.5, 9), (22.5, -9), (0, 5)):
            p = np.array([-34. if y else -31., y, z]); P = Prise(M, [('index', p, -X)], [Champ(np.minimum(FIXE, CAMERA))], [T], jeu=1., coude='dos' not in nom); q, f, b = meilleur(P, departs(rng, 10, cible, vers, 150, .35), 45)
            if best is None or (not bon(b), f) < best[:2]: best = (not bon(b), f, nom, (y, z), q, b)
    return dict(ok=not best[0], par=best[2], point=best[3], q=best[4], bilan=best[5])
def g_languette(M, rng): return g_debrancher(M, rng, Bloc(SORT - 30, SORT - 20, 45.75, 66, -1, 1), 57, 1.)        # variant: 20 mm fabric pull tab on the plug
def g_debrancher(M, rng, tab=None, y0=41, e=6.):
    """drawer 45 mm out, left hand holds it, right hand pulls the USB-C plug sideways"""
    t = X * SORT; D = [S, Champ(TIROIR, t), Champ(CAMERA, t)]; DO = Champ(OUVERT(SORT)); pr = Bloc(SORT - 29, SORT - 21, 35.25, 45.75, -6, 6); col = Cyl(-4, SORT - 29, 3., 41, 0)
    G = Main(M.nom, True); xb = SORT - 2; Pg = Prise(G, [('pouce', np.array([xb, -30, 15.5]), Z_), ('index', np.array([xb, -30, -15.5]), -Z_)], [S, D[2], pr, col], [D[1]], axe=(np.array([-.5, .8, 0]), 3)); qg, fg, bg = meilleur(Pg, autour(Pg, rng))
    cg, rg, *_ = G.spheres(qg[None]); dur = (cg[0][::2], rg[::2]); C = [('pouce', np.array([SORT - 25, y0, e]), Z_), ('index', np.array([SORT - 25, y0, -e]), -Z_)]; best = None
    for sw in (1, -1):
        Cc = [(d, p * [1, 1, sw], n * sw) for d, p, n in C]; P = Prise(M, Cc, [DO, col, lambda p: DO(p + Y_ * 8), lambda p: DO(p + Y_ * 16)], [pr] + ([tab] if tab else []), jeu=1., axe=(np.array([-.5, -.85, 0]), 3), dur=dur); q, f, b = meilleur(P, autour(P, rng)); c, r, *_ = M.spheres(q[None]); b['autre_main'] = float((np.linalg.norm(c[0][:, None] - dur[0][None], axis=-1) - r[:, None] - dur[1]).min())
        s = min(float((DO(c[0] + Y_ * d) - r).min()) for d in (3, 6, 9, 14, 20)); b['sortie'] = s
        if best is None or (not bon(b), f) < best[:2]: best = (not bon(b), f, q, b)
    return dict(ok=bon(bg) and not best[0] and best[3]['autre_main'] > -2 and best[3]['sortie'] > -1.5, q=best[2], bilan=best[3], qg=qg, bilan_g=bg)
def g_tirer(M, rng):
    """variant: thumb and middle finger on the two cheeks; both ways round, then the way out with the drawer"""
    best = None
    for s in (1, -1):
        P = Prise(M, [('pouce', np.array([11, -47.7 * s, 0]), -Y_ * s), ('majeur', np.array([11, 47.7 * s, 0]), Y_ * s)], [F_], JOUES, jeu=1., axe=(-X, 3)); q, f, b = meilleur(P, np.concatenate([autour(P, rng, 12), departs(rng, 20, (11, 0, 0), -X, 120, .5)]), 45)
        if best is None or (not bon(b), f) < best[:2]: best = (not bon(b), f, q, b)
    return dict(ok=not best[0], q=best[2], bilan=best[3])
if __name__ == '__main__':
    g, t = sys.argv[1:3]; T0 = time.time(); r = globals()['g_' + g](Main(t), np.random.default_rng(7)); pickle.dump(r, open(f'out/{g}-{t}.pkl', 'wb'))
    print(g, t, 'PASSE' if r['ok'] else 'ÉCHEC', {k: ({a: round(b, 1) if isinstance(b, float) else b for a, b in v.items()} if k.startswith('bilan') else v) for k, v in r.items() if k in ('bilan', 'bilan_g', 'degres', 'stop', 'sortie', 'surfaces', 'par', 'point', 'essais')}, round(time.time() - T0), 's')
