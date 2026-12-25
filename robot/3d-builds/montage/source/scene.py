"""Work zone round the head camera drawer, in its own frame: x = out, towards the user, y = cable side, z = down. mm.
scene.py  -> writes zone.npz: distance fields (positive outside) of S3 and neighbours, drawer, camera, screw."""
import sys, numpy as np, manifold3d as m3
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, map_coordinates
R = np.array([[.7071068, 0, -.7071068], [0, -1, 0], [-.7071068, 0, -.7071068]]); O = np.array([-156.27, 0, 1140.27])
LOC = np.c_[R, -R @ O]                      # robot (S unfolded) -> drawer frame
H = 1.25; LO = np.array([-120., -110, -110]); N = np.array([176, 176, 200])
UP = lambda l: m3.Manifold.batch_boolean([k for k in l if not k.is_empty()], m3.OpType.Add)
box = lambda x0, x1, y0, y1, z0, z1: m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def cylx(x0, x1, y, z, d, n=48): return m3.Manifold.cylinder(x1 - x0, d / 2, d / 2, n).transform(np.array([[0, 0, 1, x0], [1, 0, 0, y], [0, 1, 0, z]], float))
def occ(k):
    """occupancy on the grid, one cross-section per z"""
    V = np.zeros(N[::-1], bool); Z = 4                   # drawn 4 times finer, kept where half of the cell is covered
    for i in range(N[2]):
        im = Image.new('L', (int(N[0]) * Z, int(N[1]) * Z), 0); d = ImageDraw.Draw(im); P = k.slice(LO[2] + i * H + 1e-3).to_polygons()
        A = [(.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)), p) for p in P if len(p) > 2]
        for a, p in sorted(A, key=lambda t: -abs(t[0])): d.polygon([tuple(q) for q in ((p - LO[:2]) / H + .5) * Z - .5], fill=int(a > 0))
        V[i] = np.array(im).reshape(N[1], Z, N[0], Z).mean((1, 3)) >= .5
    return V.transpose(2, 1, 0)
def sdf(k): v = occ(k); return ((edt(~v) - .5) * (~v) - (edt(v) - .5) * v).astype(np.float32) * H
def lire(F, p, LO=LO, H=H, N=N):
    """trilinear distance; outside the grid: value at the edge + distance to the edge"""
    q = (p - LO) / H; c = np.clip(q, 0, N - 1.001); i = c.astype(int); f = c - i; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1): r = r + F[i[..., 0] + a, i[..., 1] + b, i[..., 2] + d] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if d else 1 - f[..., 2])
    return r + np.linalg.norm(q - c, axis=-1) * H
def pieces():
    from commun import M_, Q0, uses, bbx
    L = {}; bb = (*LO, *(LO + N * H))
    for n in uses:
        if n.startswith(('coque', 'cables_j', 'gaine')): continue
        k = M_(n, Q0).transform(LOC)
        if not k.is_empty() and bbx(k.bounding_box(), bb): L[n] = k
    return L
if __name__ == '__main__':
    import time, pickle, trimesh; t = time.time(); L = pieces(); print({n: round(k.volume()) for n, k in L.items()})
    mob = ['tiroir_gemini', 'camera_scene', 'vis_tiroir']; V = sorted(L['vis_tiroir'].decompose(), key=lambda k: -k.volume())
    G = dict(fixe=UP([k for n, k in L.items() if n not in mob]), tiroir=L['tiroir_gemini'], camera=L['camera_scene'], vis=V[0], vis_dos=UP(V[1:]))
    np.savez_compressed('zone.npz', **{n: sdf(k) for n, k in G.items()})
    pickle.dump({n: (np.array(k.to_mesh().vert_properties)[:, :3], np.array(k.to_mesh().tri_verts)) for n, k in {**{'s3_1': L['s3_1'], 's3_2': L['s3_2'], 'autres': UP([k for n, k in L.items() if n not in mob + ['s3_1', 's3_2']])}, **G}.items()}, open('zone.pkl', 'wb'))
    F = np.load('zone.npz')
    for n, k in G.items():
        g = trimesh.Trimesh(*[np.array(a) for a in (k.to_mesh().vert_properties[:, :3], k.to_mesh().tri_verts)], process=False); p = g.sample(3000, seed=1)[0] if isinstance(g.sample(5), tuple) else g.sample(3000); p = p[np.all((p > LO + 2) & (p < LO + N * H - 4), 1)]
        e = lire(F[n], p); w = p[abs(e) > 2.5]; print(n, 'off by more than 2.5 mm:', len(w), w[:4].round(0).tolist(), 'distance read on the surface: mean %.2f, 95 %% %.2f mm' % (e.mean(), np.percentile(abs(e), 95)))
    print(round(time.time() - t), 's')
