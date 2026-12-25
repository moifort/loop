from scene34 import charge
P=charge()
for n,m in P.items(): print(n,m.bounds.round(1).tolist(),round(abs(m.volume)/1e3,1))
import numpy as np
for n in('cables_s3_usb','cables_s3_bus','cables_s3_puissance'):
    for i,c in enumerate(P[n].split(only_watertight=False)):
        v=c.vertices;print(n,i,[ (int(x),v[abs(v[:,0]-x)<6].mean(0).round(1).tolist()) for x in range(-30,215,25) if (abs(v[:,0]-x)<6).any()])
