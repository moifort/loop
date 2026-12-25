"""The proposed drawer: two cheeks at its ends. Checks the camera's view, the arm over its travel, and where the user has to put his eyes."""
from scene import *; from commun import *; from scene import LOC, R, O
import trimesh
L = pieces(); T = L['tiroir_gemini']
def stade(w, h): r = h / 2; return m3.CrossSection.batch_hull([m3.CrossSection.circle(r, 96).translate([s * (w / 2 - r), 0]) for s in (-1, 1)])
XF = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float); ext = lambda c, a, b: c.extrude(b - a).transform(XF).translate([a, 0, 0])
J = ext(stade(95.36, 30.9) - stade(90.16, 25.7), 2, 16) ^ (box(0, 30, 36, 60, -8, 8) + box(0, 30, -60, -36, -8, 8))       # follows the oval of the ring
N_ = T + J; print('drawer: one piece', len(N_.decompose()) == 1, 'added %.1f g solid' % ((N_.volume() - T.volume()) * 1.27e-3), 'length %.1f' % (N_.bounding_box()[3] - N_.bounding_box()[0]))
trimesh.Trimesh(*[np.array(a) for a in (N_.to_mesh().vert_properties[:, :3], N_.to_mesh().tri_verts)], process=False).export('../tiroir-joues.stl')
def champ(y, r, h, w):
    a = cylx(1.25, 1.3, y, 0, 2 * r); dh, dv = 40 * np.tan(np.radians(h / 2)), 40 * np.tan(np.radians(w / 2)); return m3.Manifold.batch_hull([a, box(41.2, 41.25, y - dh - r, y + dh + r, -dv - r, dv + r)])
for n, y, h, w in (('IR left', -25, 90, 65), ('IR right', 25, 90, 65), ('RGB', 11, 86, 55)): f = champ(y, 2, h, w); print('view', n, 'hidden by the cheeks: %.1f mm3, before %.1f' % ((f ^ N_).volume(), (f ^ T).volume()), 'gap %.1f mm' % f.min_gap(J, 20))
print('cheeks against S3: %.2f mm3' % ((J ^ (L['s3_1'] + L['s3_2'])).volume()))
bras = [n for n in uses if n.startswith(('bras', 'avant_bras', 'vis_bras', 'moteur_j4', 'couvercles', 'capot_j4', 'embase', 'poignet', 'paume', 'doigt', 'tiroir_camera'))]; pire = (99, None); Ti = np.linalg.inv(Q0['s3_1']); W_ = {}
Jr = J.transform(np.linalg.inv(np.vstack([LOC, [0, 0, 0, 1]]))[:3])
for j3 in range(-80, 113, 16):
    for j4 in range(-140, 51, 19):
        Q = pose(dict(REST, j3=j3, j4=j4))
        for n in bras:
            k = M_(n, Q)
            if bbx(k.bounding_box(), Jr.bounding_box(), 20):
                g = k.min_gap(Jr, 20)
                if g < pire[0]: pire = (g, (n, j3, j4))
for n in bras:
    k = M_(n, QR); s = Jr.transform((QR['s3_1'] @ Ti)[:3])
    if bbx(k.bounding_box(), s.bounding_box(), 20): pire = min(pire, (k.min_gap(s, 20), (n, 'folded')), key=lambda t: t[0])
print('arm to cheeks over J3 and J4: closest %s mm' % (round(pire[0], 1) if pire[1] else '> 20'), pire[1])
t = np.array([-151.6, 0, 1124.4])                                    # screw head, robot frame
for nom, eye in (('standing, eyes at 1.60 m', (450, 0, 1600)), ('leaning, 1.30 m', (400, 0, 1300)), ('sitting on a stool, 1.10 m', (450, 0, 1100)), ('kneeling, 0.95 m', (450, 0, 950))): d = np.array(eye) - t; print(nom, 'sees the screw at %.0f degrees from its axis' % np.degrees(np.arccos(d @ R[0] / np.linalg.norm(d))))
for j1 in (0, 30, 60, 90, 120, 150, 180): Q = pose(dict(REST, j1=j1, j2=0)); D = Q['s3_1'] @ Ti; a = D[:3, :3] @ R[0]; print('J1', j1, 'screw axis', a.round(2).tolist(), 'at', (D @ np.r_[t, 1])[:3].round().tolist())
