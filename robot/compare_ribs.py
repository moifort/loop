"""Small-strain plane stress comparison for open Nano coupons only.
uv run --with shapely --with triangle --with scipy python compare_ribs.py
"""

import numpy as np
import triangle
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from shapely import Polygon, contains_xy

from nano_ribs import designs, lattice, point


def stiffness(poly, area, core_fraction):
    # Constant strain triangles. E=1 and unit thickness cancel in ratios.
    vertices, segments, holes = [], [], []
    for i, ring in enumerate([poly.exterior, *poly.interiors]):
        start = len(vertices)
        vertices.extend(list(ring.coords)[:-1])
        segments.extend((j, j + 1 if j + 1 < len(vertices) else start) for j in range(start, len(vertices)))
        if i:
            holes.append(Polygon(ring).representative_point().coords[0])
    # Assign core elements by their centroids. Four nominal 0.4 mm tracks.
    inner = poly.buffer(-1.6).simplify(0.015)
    mesh = triangle.triangulate({"vertices": vertices, "segments": segments, "holes": holes}, f"pq28a{area}")
    xy, t = mesh["vertices"], mesh["triangles"]
    p = xy[t]
    d = np.roll(p, -1, axis=1) - np.roll(p, 1, axis=1)
    twice = d[:, 1, 0] * d[:, 2, 1] - d[:, 1, 1] * d[:, 2, 0]
    assert np.min(twice) > 0 and abs(twice.sum() / 2 - poly.area) < 0.01
    B = np.zeros((len(t), 3, 6))
    B[:, 0, ::2] = B[:, 2, 1::2] = d[:, :, 1]
    B[:, 1, 1::2] = B[:, 2, ::2] = -d[:, :, 0]
    nu = 0.35
    D = np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]]) / (1 - nu**2)
    ke = (B.transpose(0, 2, 1) @ D @ B) / (2 * twice[:, None, None])
    ke[contains_xy(inner, *p.mean(axis=1).T)] *= core_fraction
    ix = (2 * t[:, :, None] + [0, 1]).reshape(-1, 6)
    K = coo_matrix(
        (ke.ravel(), (ix.repeat(6, 1).ravel(), np.tile(ix, (1, 6)).ravel())), shape=(2 * len(xy),) * 2
    ).tocsr()
    theta = np.degrees(np.arctan2(xy[:, 1], xy[:, 0]))
    free = np.repeat(theta > -17.625 + 1e-6, 2)
    end = np.flatnonzero(abs(theta - 17.625) < 1e-6)
    end = end[np.argsort(xy[end, 0])]
    ds = np.linalg.norm(np.diff(xy[end], axis=0), axis=1)
    assert abs(ds.sum() - 96) < 0.01
    load = np.zeros_like(xy)
    load[end] = np.outer((np.r_[ds, 0] + np.r_[0, ds]) / (2 * ds.sum()), point(1, 17.625))
    f = load.ravel()[free]
    u = spsolve(K[free, :][:, free], f)
    return 1 / (f @ u)


for size, fraction in [(0.15, 0.115), (0.06, 0.115), (0.025, 0.115), (0.06, 0.02)]:
    k = {key: stiffness(lattice(-17.625, 17.625, *args), size, fraction) for key, args in designs.items()}
    print(size, fraction, {key: round(float(100 * v / k["straight"]), 1) for key, v in k.items()}, flush=True)
