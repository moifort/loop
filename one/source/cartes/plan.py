"""The map of the Android phone, images/plan.webp: what the LiDAR of One would draw of a made-up flat, worked out ray by ray.
   python plan.py ../../images        needs numpy and Pillow. Prints the points of the last turn of the LiDAR, for index.html
A flat of 8.4 x 9.2 m, seen at 12 cm from the floor: the legs of the tables and the chairs, not their tops. 1 unit of the drawing (384 x 420) is 21.9 mm."""
import sys, numpy as np
from PIL import Image

rng, L, H, PAS, C = np.random.default_rng(7), 8.4, 9.2, .01, .05      # metres. PAS: the flat, C: a cell of the map
plan = np.zeros((round(H / PAS), round(L / PAS)), bool); Y, X = np.mgrid[:plan.shape[0], :plan.shape[1]] * PAS + PAS / 2
def bloc(x0, y0, x1, y1, plein=True): plan[(X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)] = plein
def rond(x, y, r): plan[(X - x) ** 2 + (Y - y) ** 2 < r * r] = True
def pieds(x0, y0, x1, y1, r=.03):
    for x in (x0, x1):
        for y in (y0, y1): rond(x, y, r)

# the walls, then the ways through
for b in [(0, 0, L, .12), (0, H - .12, L, H), (0, 0, .12, H), (L - .12, 0, L, H), (3.6, 0, 3.72, H), (0, 3.2, 3.6, 3.32), (0, 5.4, 3.6, 5.52), (3.72, 4.7, L, 4.82)]: bloc(*b)
for b in [(3.6, 1.2, 3.72, 2.5), (3.6, 3.62, 3.72, 4.5), (1.9, 3.2, 2.75, 3.32), (.75, 5.4, 1.6, 5.52), (4.1, 4.7, 4.95, 4.82)]: bloc(*b, False)
bloc(7.5, 4.0, L, 4.7); bloc(0, 0, .75, .62)      # a duct, a column
# kitchen
bloc(.75, .12, 3.0, .68); bloc(.12, .62, .7, 2.5); pieds(1.75, 1.6, 2.75, 2.35); pieds(1.95, 1.2, 2.3, 1.45, .018); pieds(2.2, 2.5, 2.55, 2.75, .018)
# living room: the sofa, a low table, the television, a plant, an armchair, the bookcase
bloc(7.25, 1.0, 8.15, 3.1); pieds(5.75, 1.55, 6.55, 2.55); bloc(4.75, .12, 6.5, .5); rond(7.75, .55, .2); bloc(5.3, 3.75, 6.1, 4.45); bloc(3.72, 2.75, 4.02, 3.5)
# hall: the shoes, a stool. Bathroom: the bath, the basin, the toilet, the washing machine
bloc(.12, 3.32, .45, 4.6); rond(3.2, 5.1, .16); bloc(.12, 7.35, .92, H); bloc(2.95, 6.2, 3.6, 7.0); bloc(2.95, 7.6, 3.6, 8.0); bloc(2.5, 8.45, 3.15, H)
# bedroom: the bed, its two tables, the wardrobe, a chair
bloc(5.35, 7.15, 6.95, H); bloc(4.75, 8.7, 5.15, H); bloc(7.15, 8.7, 7.55, H); bloc(7.75, 5.2, L, 7.3); pieds(4.05, 7.0, 4.42, 7.4, .02)

def tour(x, y, n=720, bruit=.011):      # one turn of the LiDAR: how far each ray goes
    a = np.arange(n) * 2 * np.pi / n + rng.uniform(0, .01); d = np.arange(.12, 9, PAS); ix = ((x + np.outer(np.cos(a), d)) / PAS).astype(int); iy = ((y + np.outer(np.sin(a), d)) / PAS).astype(int)
    dehors = (ix < 0) | (iy < 0) | (ix >= plan.shape[1]) | (iy >= plan.shape[0]); t = plan[np.clip(iy, 0, plan.shape[0] - 1), np.clip(ix, 0, plan.shape[1] - 1)] | dehors
    k = t.argmax(1); return a, d[k] + rng.normal(0, bruit, n)
# where One has been, room by room
route = [[(.95, 4.95), (1.5, 4.2), (2.3, 3.9), (2.35, 2.95), (1.35, 2.75), (1.2, 1.1), (3.15, 1.0), (3.15, 2.0), (4.4, 1.9), (4.5, 1.0), (6.9, .85), (6.85, 3.4), (4.6, 3.4), (4.5, 2.2), (4.75, 1.35), (5.35, 1.12)], [(3.2, 4.1), (4.5, 4.1), (4.5, 5.4), (7.3, 5.5), (7.3, 6.7), (4.6, 6.5), (4.6, 8.2)], [(1.2, 4.9), (1.2, 6.3), (2.6, 5.9), (2.2, 7.4), (1.4, 8.7), (1.3, 7.0)]]
n, m = round(H / C), round(L / C); libre, touche = np.zeros((n, m)), np.zeros((n, m))
for r in route:
    for (x0, y0), (x1, y1) in zip(r, r[1:]):
        for u in np.arange(0, 1, .09 / np.hypot(x1 - x0, y1 - y0)):
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; a, d = tour(x, y); x += rng.normal(0, .006); y += rng.normal(0, .006); a = a + rng.normal(0, .0016)
            for s in np.arange(.1, 9, C * .8):
                q = s < d - .03; i, j = ((y + np.sin(a[q]) * s) / C).astype(int), ((x + np.cos(a[q]) * s) / C).astype(int); ok = (i >= 0) & (j >= 0) & (i < n) & (j < m); np.add.at(libre, (i[ok], j[ok]), 1)
            i, j = ((y + np.sin(a) * d) / C).astype(int), ((x + np.cos(a) * d) / C).astype(int); ok = (i >= 0) & (j >= 0) & (i < n) & (j < m); np.add.at(touche, (i[ok], j[ok]), 1)

# the picture, twice the size of the drawing, on a transparent ground: the floor by room, the walls and the edges of the furniture as they were hit
E = (840, 768); grand = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((E[1], E[0]), Image.BICUBIC)); pas = lambda a, s, l: np.clip((a - s) / l + .5, 0, 1)
mur = pas(grand(np.minimum(1, touche / (.16 * libre + 2.5))), .56, .2); sol = pas(grand(np.minimum(1, (libre + touche) / 3)), .5, .3); yy, xx = np.mgrid[:E[0], :E[1]]; xx = xx / E[1] * L; yy = yy / E[0] * H
MUR = (92, 107, 128); rvb = np.zeros(E + (3,)); d = xx > 3.66
for ou, c in [(d & (yy < 4.76), (255, 211, 188)), (~d & (yy < 3.26), (207, 225, 246)), (~d & (yy >= 3.26) & (yy < 5.46), (226, 222, 244)), (~d & (yy >= 5.46), (205, 234, 228)), (d & (yy >= 4.76), (222, 228, 237))]: rvb[ou] = c      # living room, kitchen, hall, bathroom, bedroom
rvb = rvb * (1 - mur[..., None]) + np.array(MUR) * mur[..., None]; al = np.maximum(sol, mur)
Image.fromarray(np.dstack([rvb, al * 255]).round().astype(np.uint8), 'RGBA').save(sys.argv[1] + '/plan.webp', quality=84, method=6)
print('surface', round((libre > 2).sum() * C * C, 1), 'm2')
S = 384 / L; x, y = route[0][-1]; a, d = tour(x, y, 200, .014); print('points', ''.join(f'M{(x + np.cos(p) * q) * S:.0f} {(y + np.sin(p) * q) * S:.0f}h0' for p, q in zip(a, d)))
def rond_(l, r=.16):      # a way, its corners rounded
    l = np.array(l) * S; r *= S; s = 'M%.0f %.0f' % tuple(l[0])
    for a, b, c in zip(l, l[1:], l[2:]): u, v = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); k = min(r * 2, np.hypot(*(a - b)) / 2, np.hypot(*(c - b)) / 2); s += 'L%.0f %.0fQ%.0f %.0f %.0f %.0f' % (*(b + u * k), *b, *(b + v * k))
    return s + 'L%.0f %.0f' % tuple(l[-1])
for r in route: print('chemin', rond_(r))
print('trajet', rond_([(.95, 4.95), (1.5, 4.1), (4.3, 4.06), (4.45, 2.4), (4.75, 1.35), (5.35, 1.12)]))
