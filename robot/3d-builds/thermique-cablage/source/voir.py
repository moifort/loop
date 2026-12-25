"""renders: voir.py out.png iso,right  x0,x1,y0,y1,z0,z1  [hidden regex] [size]"""
import sys, pickle, re; from geo import *; import pyvista as pv
pv.OFF_SCREEN = True; D = pickle.load(open('geo.pkl', 'rb')); out, vues, zoom = sys.argv[1:4]; hide = sys.argv[4] if len(sys.argv) > 4 else '^$'; z = int(sys.argv[5]) if len(sys.argv) > 5 else 900; bz = [float(v) for v in zoom.split(',')]
L = []
def add(n, k, c, o=1.):
    if re.search(hide, n): return
    k = k ^ b(*bz)
    if k.is_empty(): return
    t = tri_(k); L.append((pv.PolyData(t.vertices, np.c_[np.full(len(t.faces), 3), t.faces].ravel()), c, o))
COUL = dict(cassette_avant='#e9e4d8', cassette_arriere='#e9e4d8', batterie='#5a6068', lest='#8d939b', chassis='#c4c9cf')
for n, k in FIX.items(): add(n, k, '#e2655a' if n == 'arret_urgence' else COUL.get(n, '#d8d2c4' if n.startswith('support') else '#a3a9b1'))
for d in ('G', 'H'):
    for h, l in D[d].items():
        for a, v, f, c in l: add(h, man(trimesh.Trimesh(v, f, process=False)), c or ('#cfd4da' if 'mur' in h and 'pads' not in h else '#8fb0dd'))
V = vues.split(','); nc = min(2, len(V)); nr = -(-len(V) // nc); p = pv.Plotter(shape=(nr, nc), window_size=(z * nc, int(z * .72) * nr), off_screen=True, border=False)
D_ = dict(iso=(1, -1, .7), iso2=(-1, 1, .7), iso3=(-1, -1, .6), iso4=(1, 1, .7), front=(1, 0, 0), back=(-1, 0, 0), left=(0, 1, 0), right=(0, -1, 0), top=(0, 0, 1), haut=(.15, -.5, 1), dos=(-.3, 1, .5))
for i, v in enumerate(V):
    p.subplot(i // nc, i % nc); p.background_color = 'white'
    for o, c, q in L: p.add_mesh(o, color=c, opacity=q, ambient=.3, diffuse=.75, specular=.1)
    d = np.array(D_[v], float); p.camera_position = 'xy'; p.view_vector(d, (0, 0, 1) if abs(d[2]) < .99 else (0, 1, 0)); p.enable_parallel_projection(); p.reset_camera(); p.camera.zoom(1.35)
p.screenshot(out)
