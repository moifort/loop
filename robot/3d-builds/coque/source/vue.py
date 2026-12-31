"""Pictures of the shell on the robot. ./run.sh vue.py out.png socle|cote|avant|dessous|tout|dos|eclate|plie"""
from formes import *
import pyvista as pv
def scene(pl, S=None, Q=Q0, robot_=True, ecl=0., coul='#eef0f2', op=1., nus=()):
    if robot_:
        for n in uses:
            if n.startswith('cables_j') or 'vis' in n: continue
            t = tri(M_(n, Q)); c = '#d8d3c6' if re.match(r's\d_|bras|avant|poignet|paume|doigt', n) else '#e07b2a' if 'cable' in n or 'gaine' in n or 'faisceau' in n else '#c62828' if n == 'arret_urgence' else '#3a3d42'; pl.add_mesh(pv.wrap(t), color=c, smooth_shading=False)
    for n, (l, k) in (S or {}).items():
        T = Q[l] @ np.linalg.inv(Q0[l]); d = np.zeros(3)
        if ecl:
            b = np.array(k.bounding_box()).reshape(2, 3).mean(0); d = {'chassis': np.array([0, np.sign(b[1]) * 1.6, 0]) if n.startswith('socle') else np.array([b[0] - 0, 0, b[2] - C1]) / 261}.get(l, np.array([b[0], 0, b[2] - C2]) / 261 if l in ('s2_1', 's3_1') and 'joue' not in n else np.array([0, np.sign(b[1]), 0]) if 'joue' in n else np.array([0.6, 0, .35]) * (1 if n.endswith('_1') else -1))
            if 'ventre' in n or 'talon' in n: d = -d
            d = d * ecl
        t = tri(k); t.apply_transform(T); t.apply_translation(d); g = pv.wrap(t); pl.add_mesh(g, color=coul, opacity=op, specular=.25, **(dict(smooth_shading=False) if n.startswith('socle') else dict(smooth_shading=True, split_sharp_edges=True, feature_angle=35)))
def image(f, S, dir_=(.35, -1, .25), centre=(30, 0, 660), taille=(1100, 1400), larg=1500, **k):
    pl = pv.Plotter(off_screen=True, window_size=taille); pl.set_background('#f4f4f2'); scene(pl, S, **k); d = np.array(dir_, float); d /= np.linalg.norm(d); c = np.array(centre, float); pl.camera_position = [tuple(c + d * 4000), tuple(c), (0, 0, 1)]; pl.camera.parallel_projection = True; pl.camera.parallel_scale = larg / 2; pl.enable_anti_aliasing('ssaa'); pl.screenshot(f); pl.close()
if __name__ == '__main__':
    S = coques(); o = sys.argv[1]; k = sys.argv[2]; base = {n: q for n, q in S.items() if n.startswith(('socle', 's1'))}
    if k == 'socle': image(o, base, (.55, -1, .45), (0, 0, 130), (1300, 800), 430)
    if k == 'cote': image(o, base, (0, -1, 0.0001), (0, 0, 150), (1300, 700), 380)
    if k == 'avant': image(o, base, (1, -.0, 0.12), (0, 0, 150), (700, 700), 380)
    if k == 'dessous': image(o, {n: q for n, q in S.items() if n.startswith('socle')}, (.3, -.8, -.5), (0, 0, 90), (1300, 700), 430)
    if k == 'tout': image(o, S, (.45, -1, .22), (40, 0, 640), (1000, 1500), 1500)
    if k == 'dos': image(o, S, (-.7, -1, .22), (40, 0, 640), (1000, 1500), 1500)
    if k == 'eclate': image(o, S, (.45, -1, .22), (60, 0, 660), (1400, 1500), 1750, ecl=130.)
    if k == 'plie': image(o, S, (.45, -1, .22), (0, 0, 400), (1000, 1000), 950, Q=pose(dict(REST, j1=180, j2=0, j3=112.5, j4=-131.5, j5=-100, j6=-65, j7=0)))
