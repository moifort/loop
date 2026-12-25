from bras34 import *
from scene34 import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
P=charge();f,ax=plt.subplots(2,3,figsize=(24,18))
for a,y in zip(ax.flat,(-55,-53,-49,-44,-41.5,-39)):
    for n,c in(('s3_1','#8bd'),('s3_2','#ccc')):
        s=P[n].section(plane_origin=[0,y,0],plane_normal=[0,1,0])
        if s is None:continue
        for d in s.discrete:a.plot(d[:,0],d[:,2],'b' if n=='s3_1' else 'k',lw=1)
    for p in D['s3_2'].rotate([90,0,0]).slice(-0. if 0 else 0).to_polygons():pass
    for n in('cables_s3_usb','cables_s3_puissance','cables_s3_bus'):
        v=P[n].vertices;v=v[(v[:,0]<260)];a.plot(v[:,0],v[:,2],',',color={'u':'k','p':'r','b':'g'}[n[10]])
    a.set_xlim(20,215);a.set_ylim(-45,125);a.set_aspect('equal');a.set_title(y);a.grid(alpha=.4)
plt.tight_layout();plt.savefig('slot.png',dpi=60)
