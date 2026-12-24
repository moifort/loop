from pieces34 import *
import sys
k=sys.argv[1]
if k in('J3','J4'):
    A=range(-80,113,6) if k=='J3' else range(-140,51,5)
    fixe=G['s3'] if k=='J3' else [n for n in D if n not in G['av'] and n not in G['s3']]
    X=U(*[D[n] for n in fixe if n!='doigt_verrou_j3']);o=[]
    for a in A:
        p=pose(a,0) if k=='J3' else pose(0,a);t=X^U(*[p[n] for n in p if n not in G['s3'] and n not in fixe]);o.append((a,round(t.volume(),2)))
    print('CTL',k,'pire',max(x[1] for x in o),[x for x in o if x[1]>.05])
if k=='pli':
    for nm,a,b in(('replié',111.7,-126.35),('repos',60,-120),('levé',-80,0)):
        p=pose(a,b);print('CTL',nm,'avant-bras contre S3',round((U(*[p[n] for n in G['av']])^U(*[p[n] for n in G['s3']])).volume(),2))
if k=='bob':
    for nm,ri,ro,co in(('J3',RI3,RO3,192),('J4',RI4,RO4,190)):
        for u in(0,.25,.5,.75,1):
            th,r_,e,g=bobine(ri,ro,co,u,0);rr=lambda t:np.interp(t,th,r_,left=np.nan,right=np.nan);d=np.nanmin(rr(th[th<th[-1]-2*np.pi])-rr(th[th<th[-1]-2*np.pi]+2*np.pi)) if th[-1]>2*np.pi else np.nan
            print('CTL',nm,'course %.0f %%'%(100*u),'tours %.2f'%(th[-1]/2/np.pi),'écart longueur %.1f'%e,'entre spires %.1f (USB 2,8)'%d)
if k=='vue':
    rng=np.random.default_rng(1);uu=rng.normal(size=(150,3));uu/=np.linalg.norm(uu,axis=1)[:,None]
    a3,a4=float(sys.argv[2]),float(sys.argv[3]);p=pose(a3,a4);T=trimesh.util.concatenate([trimesh.Trimesh(*mesh(m),process=False) for m in p.values()])
    R=lambda P,a:np.c_[P[:,0]*np.cos(np.radians(a))+P[:,2]*np.sin(np.radians(a)),P[:,1],-P[:,0]*np.sin(np.radians(a))+P[:,2]*np.cos(np.radians(a))]
    for n,c,d,P in c3+C4:
        P=P[2:-2:4]
        if n=='j3':Q=np.where((P[:,0]>12)[:,None]&(P[:,1]<FL3)[:,None],P,R(P,a3))
        else:
            f=(P[:,0]<-411)|((P[:,0]<-392)&(P[:,1]<FL4));q=P+[380,0,0];Q=R(np.where(f[:,None],R(q,a4),q)-[380,0,0],a3)
        Q=Q[(P[:,0]<112)&(P[:,0]>-625)];O=np.repeat(Q,150,0);h=T.ray.intersects_any(O,np.tile(uu,(len(Q),1))).reshape(len(Q),150);f=1-h.mean(1);print('CTL vue',a3,a4,n,c,'pire %.0f %%'%(100*f.max()),'exposés %d/%d'%((f>.02).sum(),len(f)),Q[f.argmax()].round() if f.max()>.02 else '')
