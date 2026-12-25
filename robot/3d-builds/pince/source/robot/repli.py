from commun import *
import trimesh,time,sys
from scipy.spatial import cKDTree as KD
def dans(n,r):
    while n in par and par[n]!='world':
        if n==r:return True
        n=par[n]
    return n==r
ok=lambda n:not n.startswith(('cables','nappe','faisceau','coque','vis_carro','gaine'))
H_=[n for n in uses if dans(n,'paume') and ok(n)];Wr=[n for n in uses if dans(n,'poignet') and ok(n) and n not in H_];Fo=[n for n in uses if dans(n,'avant_bras') and ok(n) and n not in H_+Wr];Br=[n for n in uses if dans(n,'bras') and ok(n) and n not in H_+Wr+Fo];St=[n for n in uses if ok(n) and n not in H_+Wr+Fo+Br]
Z=dict(POSES['replie'],j5=0,j6=0,j7=0);T=pose(Z);ref=dict(H='paume',W='poignet',F='avant_bras',B='bras',S='s1')
def nuage(l,pas,frame):
    P=[];N=[]
    for n in l:
        k=M_(n,T);m=k.to_mesh();t=trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts,process=False)
        c=max(30,int(t.area/pas**2*1.6));p,f=trimesh.sample.sample_surface(t,c,seed=1);P.append(p);N+=[n]*len(p)
    P=np.vstack(P);I=np.linalg.inv(T[frame]) if frame else np.eye(4);return P@I[:3,:3].T+I[:3,3],np.array(N)
S,SN=nuage(St,3,None);B,_=nuage(Br,3,'bras');keep=(S[:,2]>100)&(abs(S[:,0])<330);S,SN=S[keep],SN[keep]
kS,kB=KD(S),KD(B)
L={g:nuage(l,6,ref[g])[0] for g,l in dict(H=H_,W=Wr,F=Fo,B=Br).items()}
ap=lambda M,p:p@M[:3,:3].T+M[:3,3]
def ev(q,seuil=2.5):
    Q=pose(q);w={g:ap(Q[ref[g]],L[g]) for g in L};iB=np.linalg.inv(Q['bras']);o=[]
    hb=np.vstack([w['H'],w['W']])
    dB=kB.query(ap(iB,hb),distance_upper_bound=20)[0].min()
    if dB<seuil:return None
    dS=[kS.query(w[g],distance_upper_bound=20) for g in 'HWF'];m=[d[0].min() for d in dS]
    a=np.vstack(list(w.values()));return min(dB,*m),dict(B=round(float(min(dB,20)),1),H=round(float(min(m[0],20)),1),W=round(float(min(m[1],20)),1),F=round(float(min(m[2],20)),1)),a.min(0).round().astype(int),a.max(0).round().astype(int)
if __name__=='__main__':
    print({g:len(l) for g,l in L.items()},len(S));Q=pose(POSES['replie'])
    for n in ('bras','avant_bras','poignet','paume','doigt'):
        if n in Q:print(n,Q[n][:3,3].round(0))
    for q in (POSES['replie'],dict(POSES['replie'],j4=-131)):print(ev(q,0))
