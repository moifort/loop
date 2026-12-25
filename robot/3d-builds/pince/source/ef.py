"""Voxel finite elements for a printed part: walls solid, core at the stiffness of the infill, stress read across the layers too.
calc(solid, h, walls_mm, infill, up, fixes, loads): fixes = [(mask function on nodes, axes)], loads = [(mask, force vector)]"""
import numpy as np,scipy.sparse as sp,pyamg,time
from shapely import Polygon as SP,contains_xy
from scipy.ndimage import distance_transform_edt as edt,label
EP,NU=1900.,.38                       # PETG HF: bending modulus 2050 in the layers, 1810 across them
SXY,SZ=34.,23.                        # its tensile strengths, published
_g=1/np.sqrt(3);C=np.zeros((6,6));C[:3,:3]=NU;C[range(3),range(3)]=1-NU;C[range(3,6),range(3,6)]=(1-2*NU)/2;C/=(1+NU)*(1-2*NU)
cn=np.array([[i,j,k] for i in(0,1) for j in(0,1) for k in(0,1)]);S_=2*cn-1
def Bm(p,H):
    d=np.array([[S_[a,c]*np.prod([(1+S_[a,b]*p[b])/2 for b in range(3) if b!=c])/H for c in range(3)] for a in range(8)]);M=np.zeros((6,24))
    for a in range(8):
        x,y,z=d[a];M[:,3*a:3*a+3]=[[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
    return M
def grille(L,h):
    b=np.array([k.bounding_box() for k in L]);lo=b[:,:3].min(0)-.013;return lo,np.ceil((b[:,3:].max(0)-lo)/h).astype(int)+1
def voxels(k,h,lo=None,n=None,un=True):
    if lo is None:lo,n=grille([k],h)
    X=lo[0]+h*(np.arange(n[0])+.5);Y=lo[1]+h*(np.arange(n[1])+.5);XX,YY=np.meshgrid(X,Y,indexing='ij');V=np.zeros(n,bool)
    for i in range(n[2]):
        w=np.zeros(XX.shape,int)
        for q in k.slice(lo[2]+h*(i+.5)).to_polygons():
            if len(q)>2:
                p=SP(np.array(q));w+=np.where(contains_xy(p.buffer(0),XX,YY),1 if p.exterior.is_ccw else -1,0)
        V[:,:,i]=w>0
    if not un:return V,lo
    l,_=label(V);return l==np.argmax(np.bincount(l.ravel())[1:])+1,lo
def calc(k,h=.8,mur=1.26,rempl=15,up=(0,0,1),fixes=(),loads=(),nom='',garde=None,ignore=None,plus=(),plein=None):
    """plus: other bodies [(solid, stiffness)] bonded where they touch; plein: solid zone printed at 100 %."""
    t0=time.time();lo,n_=grille([k]+[m for m,_ in plus],h);V,_=voxels(k,h,lo,n_);d=edt(np.pad(V,1))[1:-1,1:-1,1:-1]*h-h/2;E=np.where(V,EP,0.)
    if rempl<100:
        c_=V&(d>mur)
        if plein is not None:c_&=~voxels(plein,h,lo,n_,False)[0]
        E[c_]=EP*max(.02,(rempl/100)**1.6)
    for m,e in plus:
        W=voxels(m,h,lo,n_,False)[0]&~V;E[W]=e
    l,_=label(E>0);E[l!=np.argmax(np.bincount(l.ravel())[1:])+1]=0;V=E>0
    el=np.argwhere(V);Ee=E[V];N=np.array(V.shape)+1;con=((el[:,None]+cn[None])@np.array([N[1]*N[2],N[2],1]));u,inv=np.unique(con,return_inverse=True);con=inv.reshape(con.shape)
    P=lo+h*np.c_[u//(N[1]*N[2]),(u//N[2])%N[1],u%N[2]];dof=(con[:,:,None]*3+np.arange(3)).reshape(len(el),24);nd=3*len(u)
    K=sum(Bm(p*_g,h).T@C@Bm(p*_g,h) for p in S_)*h**3/8
    A=sp.csr_matrix(((Ee[:,None,None]*K).ravel(),(np.repeat(dof,24,1).ravel(),np.tile(dof,24).ravel())),(nd,nd))
    fx=np.zeros(nd,bool)
    for m,ax in fixes:
        i=np.where(m(P))[0];assert len(i),(nom,'fix vide')
        for a in ax:fx[3*i+a]=True
    f=np.zeros((len(u),3));surf=np.bincount(con.ravel(),minlength=len(u))<8
    for m,F in loads:
        i=np.where(m(P)&surf)[0];i=i if len(i) else np.where(m(P))[0];assert len(i),(nom,'charge vide');f[i]+=np.array(F,float)/len(i)
    fr=~fx;Af=A[fr][:,fr];B=np.zeros((nd,6));Q=P-P.mean(0);B[0::3,0]=B[1::3,1]=B[2::3,2]=1;B[1::3,3]=-Q[:,2];B[2::3,3]=Q[:,1];B[0::3,4]=Q[:,2];B[2::3,4]=-Q[:,0];B[0::3,5]=-Q[:,1];B[1::3,5]=Q[:,0]
    ml=pyamg.smoothed_aggregation_solver(sp.bsr_matrix(Af) if False else Af,B=B[fr],max_coarse=300,strength=('symmetric',{'theta':.0}));x=ml.solve(f.ravel()[fr],tol=1e-6,accel='cg',maxiter=300)
    r=np.linalg.norm(Af@x-f.ravel()[fr])/np.linalg.norm(f);U=np.zeros(nd);U[fr]=x;U=U.reshape(-1,3);pet=np.unique(con[Ee<1.1*EP])
    sg=Ee[:,None]*(U.reshape(-1)[dof]@(C@Bm(np.zeros(3),h)).T);T=np.zeros((len(el),3,3));T[:,0,0],T[:,1,1],T[:,2,2]=sg[:,0],sg[:,1],sg[:,2];T[:,0,1]=T[:,1,0]=sg[:,3];T[:,1,2]=T[:,2,1]=sg[:,4];T[:,0,2]=T[:,2,0]=sg[:,5]
    w=np.linalg.eigvalsh(T)[:,2];n=np.array(up,float);z=np.einsum('i,eij,j',n,T,n);c=P[con].mean(1);q=(Ee>.9*EP)&(Ee<1.1*EP)
    if ignore is not None:q&=~ignore(c)
    pz=lambda s:np.partition(s[q],-12)[-12] if q.sum()>12 else 0          # 12th hottest element: one voxel corner is not a stress
    a,b=pz(w),pz(z);ia=c[q][np.argsort(w[q])[-12]].round(0);ib=c[q][np.argsort(z[q])[-12]].round(0)
    res=dict(nom=nom,n=len(el),traction=round(float(a),1),ou=ia.tolist(),entre_couches=round(float(b),1),ou_z=ib.tolist(),facteur=round(float(min(SXY/a,SZ/max(b,.01))),2),depl=round(float(np.linalg.norm(U[pet],axis=1).max()),2),ou_d=P[pet][np.linalg.norm(U[pet],axis=1).argmax()].round(0).tolist(),residu='%.0e'%r,s=round(time.time()-t0))
    if garde is not None:garde.update(P=P,U=U,c=c,w=w,z=z,q=q,V=V,lo=lo,h=h,el=el)
    print(res,flush=True);return res
