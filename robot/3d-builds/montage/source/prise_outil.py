"""Finds the natural screwdriver grip on the tool alone (no robot): butt in the palm, thumb and index near the blade, other fingers wrapped."""
import sys; from gestes import *; from image import *
def cherche(M, k=12, it=35):
    R = []; rng = np.random.default_rng(5); h = Cyl(*MAN); dep = departs(rng, k, (100, 0, YV), -X, 130, .5); dep[:, 13:] = MANCHE[13:]
    for s in (1, -1):
        for ai in (110, 145, 180):
            for am in (150, 195, 240):
                if am < ai: continue
                C = [(d, np.array([x, 12 * np.cos(r_(a)), YV + 12 * np.sin(r_(a))]), np.array([0, np.cos(r_(a)), np.sin(r_(a))])) for d, x, a in (('pouce', 95, 0), ('index', 90, s * ai), ('majeur', 108, s * am))]
                P = Prise(M, C, [Cyl(5, 75, 2.)], [h], jeu=1., coude=False, repos=MANCHE, paume=(np.array([MAN[1] - 2, 0, YV]), .25)); Q, f = P.resoudre(dep, it); b = P.bilan(Q[0]); R.append((not bon(b), f[0], s * ai, s * am, Q[0], b, P))
    R.sort(key=lambda t: t[:2]); return R
if __name__ == '__main__':
    M = Main(sys.argv[1]); R = cherche(M)
    for r in R[:5]: q, P = r[4], r[6]; _, _, _, Pad, Dir = M.spheres(q[None]); print('ok' if not r[0] else 'no', 'cost %.0f' % r[1], 'index %d middle %d' % r[2:4], {a: round(v, 1) if isinstance(v, float) else v for a, v in r[5].items()}, 'tilt', {d: round(float(np.degrees(np.arccos(np.clip(-Dir[d][0] @ n, -1, 1))))) for d, _, n in P.C})
    p = pv.Plotter(shape=(2, 3), window_size=(1500, 1000), off_screen=True)
    for i, r in enumerate(R[:3]):
        for j, d in enumerate(((.25, 1, -.35), (.3, -1, .4))): p.subplot(j, i); p.background_color = 'white'; tournevis(p); main_(p, M, r[4]); vue(p, d, (120, 0, 30), 130); p.add_text(f'{r[2]} / {r[3]} cost {r[1]:.0f}', font_size=9, color='black')
    p.screenshot('out/prise.png')
