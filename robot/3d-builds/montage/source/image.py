"""Pictures of a gesture. scene(plotter, ...) draws S3, the drawer, the tool and the hand in the drawer frame."""
import pickle, numpy as np, pyvista as pv
from mains import *
ZP = pickle.load(open('zone.pkl', 'rb')); pv.OFF_SCREEN = True
def pd(v, f): return pv.PolyData(np.asarray(v, float), np.c_[np.full(len(f), 3), f].ravel())
def cyl(x0, x1, r, y=0, z=22.5, n=48): return pv.Cylinder(((x0 + x1) / 2, y, z), (1, 0, 0), r, x1 - x0, n)
def tournevis(p, x=0., tour=0.): p.add_mesh(cyl(5 + x, 75 + x, 2), color='#9aa1a8', smooth_shading=True, split_sharp_edges=True); [p.add_mesh(m, color='#1f6fd6', smooth_shading=True, split_sharp_edges=True) for m in (cyl(75 + x, 80 + x, 9), cyl(80 + x, 170 + x, 12, n=8).rotate_x(np.degrees(tour), point=(0, 0, 22.5)))]
def corps(p, tiroir=0., vis=0., op=1., cam=True):
    for n, c in (('s3_1', '#e9c98f'), ('s3_2', '#d9b878'), ('autres', '#5d6b7a')): p.add_mesh(pd(*ZP[n]), color=c, opacity=op, smooth_shading=False, ambient=.15)
    for n, c in (('tiroir', '#e0672f'),) + ((('camera', '#30343a'), ('vis_dos', '#8a9099')) if cam else ()): p.add_mesh(pd(*ZP[n]).translate((tiroir, 0, 0)), color=c)
    if vis is not None: p.add_mesh(pd(*ZP['vis']).translate((vis, 0, 0)), color='#c81e1e')
def main_(p, M, q, col='#e3b495', op=1., touche=(), rouge='#2f9e44', h=2.2):
    v, f = peau(M, q, h); m = pd(v, f); p.add_mesh(m, color=col, smooth_shading=True, opacity=op, specular=.1)
    _, _, _, Pad, _ = M.spheres(q[None])
    for d in touche: p.add_mesh(pv.Sphere(3.2, Pad[d][0]), color=rouge)
def vue(p, d, foc=(20, 0, 10), z=170): p.camera.focal_point = foc; d = np.array(d, float); d /= np.linalg.norm(d); p.camera.position = np.array(foc) + 700 * d; p.camera.up = (0, 0, -1); p.enable_parallel_projection(); p.camera.parallel_scale = z
