"""The two cheeks against every other part while J1 and J2 turn (arm folded, then at rest)."""
from scene import *; from commun import *; from scene import LOC
import variante as v
Ti = np.linalg.inv(Q0['s3_1']); C = v.Jr; pire = {}
G = {n: K(n) for n in uses if not n.startswith(('coque', 'cables_j', 'gaine', 's3', 'tiroir_gemini', 'camera_scene', 'vis_tiroir', 'cables_s3'))}
for nom, base in (('folded arm', dict(POSES['replie'], j4=-131)), ('arm at rest', REST)):
    for j1 in range(0, 181, 30):
        for j2 in range(-110, 111, 22):
            Q = pose(dict(base, j1=j1, j2=j2)); c = C.transform((Q['s3_1'] @ Ti)[:3]); b = c.bounding_box()
            for n in G:
                k = M_(n, Q)
                if bbx(k.bounding_box(), b, 15):
                    g = k.min_gap(c, 15)
                    if g < pire.get(nom, (15, 0))[0]: pire[nom] = (round(g, 1), n, j1, j2)
print('J1 and J2 sweep, closest under 15 mm:', pire or 'none')
