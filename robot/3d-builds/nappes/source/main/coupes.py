import sys;sys.path.insert(0,'.')
from bras34 import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scene34 import *
P=charge();O={n:M(P[n]) for n in('s3_1','s3_2')}
C={n:P[n] for n in('cables_s3_usb','cables_s3_puissance','cables_s3_bus')}
f,ax=plt.subplots(3,5,figsize=(22,15))
def sec(m,x):
    return m.rotate([0,-90,0]).slice(x) if 0 else m.translate([-x,0,0]).rotate([0,-90,0]).slice(0)   # (-z?,y)
for a,x in zip(ax.flat,(70,80,90,100,110,115,120,125,130,135,140,150,160,170,180)):
    for m,c in((O['s3_2'],'#bbb'),(O['s3_1'],'#8bd'),(D['s3_2'],'none')):
        for p in m.translate([-x,0,0]).rotate([0,90,0]).slice(0).to_polygons():
            p=np.array(p);p=np.vstack([p,p[:1]]);
            if c=='none':a.plot(p[:,1],-p[:,0],'r',lw=.8)
            else:a.fill(p[:,1],-p[:,0],fc=c if len(p)>2 else c,ec='k',lw=.6,alpha=.7)
    for n,m in C.items():
        s=m.section(plane_origin=[x,0,0],plane_normal=[1,0,0])
        if s is not None:
            for d in s.discrete:a.plot(d[:,1],d[:,2],{'u':'k','p':'r','b':'g'}[n[10]])
    a.set_xlim(-60,-20);a.set_ylim(-45+max(0,(x-100)*.9),5+max(0,(x-100)*.9)+25);a.set_aspect('equal');a.set_title(x);a.grid(alpha=.3)
plt.tight_layout();plt.savefig('coupes.png',dpi=70)
