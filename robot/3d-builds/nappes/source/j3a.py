from outils import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
N=W/'neuf/project'
P=solid(LIVE,'pivot_j3').rotate([0,0,0]);A=lambda k:k.scale([-1,1,1])
def dess(ax,k,plan,v,c,lab=None):
    # plan 'y' : coupe a Y=v, axes X,Z ; plan 'z' : coupe a Z=v axes X,Y
    m=tri(k)
    s=m.section(plane_normal=[0,1,0] if plan=='y' else [0,0,1],plane_origin=[0,v,0] if plan=='y' else [0,0,v])
    if s is None:return
    for e in s.discrete:ax.plot(e[:,0],e[:,2 if plan=='y' else 1],c,lw=1)
def arm(k): # repere bras -> S3 (bras a 0)
    t=tri(k);t.vertices=np.c_[-t.vertices[:,0],t.vertices[:,1],1245-t.vertices[:,2]];return man(t)
Pa=arm(P);C=solid(LIVE,'capot_j3');S=solid(N,'s3_2');D=solid(LIVE,'verrou_j3_doigt');E=arm(solid(LIVE,'embase_j3'));V=arm(solid(LIVE,'vis_tambours_bras'))
f,ax=plt.subplots(2,4,figsize=(26,13))
for a,y in zip(ax.flat,(-55,-53,-50.5,-48.5,-46,-43,-40)):
    for k,c in((Pa,'b'),(C,'orange'),(S,'gray'),(D,'r'),(E,'g')):dess(a,k,'y',y,c)
    a.set_title(f'Y {y}');a.set_aspect('equal');a.set_xlim(-60,40);a.set_ylim(1200,1285)
a=ax.flat[7]
for k,c in((Pa,'b'),(C,'orange'),(S,'gray'),(D,'r'),(E,'g')):dess(a,k,'z',1245,c)
a.set_xlim(-60,40);a.set_ylim(-62,-30);a.set_aspect('equal');a.set_title('Z 1245')
plt.tight_layout();plt.savefig('j3a.png',dpi=60)
