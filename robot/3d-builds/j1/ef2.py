# linear voxel FE of the J1 end of S1: far end clamped, 16.8 N.m on the motor flange about each axis
import sys;MODE,H=sys.argv[2],float(sys.argv[3]);from fk import *
import scipy.sparse as sp,scipy.sparse.linalg as sl
from shapely import contains_xy,Polygon as SP
T2=np.array([[0,0,-1,984.],[0,1,0,0],[-1,0,0,462.]]);L=lambda n:solid(mesh([n+'.stl']))[0].transform(T2)
B=[(L('s2_2'),1800.)]
if MODE!='nu':
    c=max(L('mecanisme_j2').decompose(),key=lambda q:q.volume())
if MODE=='couvercle':B.append((L('couvercle_j2'),1800.))
B.append((max(L('mecanisme_j2').decompose(),key=lambda q:q.volume()),69000.))
lo=np.array([4.4,-77.,618.])+.0137;n=np.ceil((np.array([172,68,773])-lo)/H).astype(int);E=np.zeros(n)
X=lo[0]+H*(np.arange(n[0])+.5);Y=lo[1]+H*(np.arange(n[1])+.5);XX,YY=np.meshgrid(X,Y,indexing='ij')
mo=max((solid([m])[0] for m in [trimesh.util.concatenate(mesh(['motoreducteur.stl']))]),key=lambda c:c.volume()).transform(pose(REST)['moteur_j2'][:3]).transform(T2)
mo=mo^m3.Manifold.cube([60,200,200]).translate([29.5,-100,620]);B.insert(0,(mo,20000.))
for k,e in B:
    for i in range(n[2]):
        z=lo[2]+H*(i+.5);w=np.zeros(XX.shape,int)
        for q in k.slice(z).to_polygons():
            if len(q)<3:continue
            p=SP(np.array(q));w+=np.where(contains_xy(p.buffer(0),XX,YY),1 if p.exterior.is_ccw else -1,0)
        E[:,:,i]=np.where(w>0,e,E[:,:,i])
from scipy.ndimage import label,binary_dilation
E[(E==20000.)&binary_dilation(E==1800.)]=0   # the motor does not touch the printed walls
l,_=label(E>0);big=np.argmax(np.bincount(l.ravel())[1:])+1;E[l!=big]=0
el=np.argwhere(E>0);Ee=E[E>0];print(MODE,'éléments',len(el),'mm',H,flush=True)
g=1/np.sqrt(3);nu=.36;C=np.zeros((6,6));C[:3,:3]=nu;C[range(3),range(3)]=1-nu;C[range(3,6),range(3,6)]=(1-2*nu)/2;C/=(1+nu)*(1-2*nu)
cn=np.array([[i,j,k] for i in(0,1) for j in(0,1) for k in(0,1)]);s=2*cn-1
def Bm(p):
    d=np.array([[s[a,c]*np.prod([(1+s[a,b]*p[b])/2 for b in range(3) if b!=c])/2*2/H for c in range(3)] for a in range(8)]);M=np.zeros((6,24))
    for a in range(8):
        x,y,z=d[a];M[:,3*a:3*a+3]=[[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
    return M
K=sum(Bm(p*g).T@C@Bm(p*g) for p in s)*H**3/8
N=n+1;nid=lambda c:(c[...,0]*N[1]+c[...,1])*N[2]+c[...,2]
con=nid(el[:,None,:]+cn[None]);u,inv=np.unique(con,return_inverse=True);con=inv.reshape(con.shape)
P_=lo+H*np.c_[u//(N[1]*N[2]),(u//N[2])%N[1],u%N[2]]
dof=(con[:,:,None]*3+np.arange(3)).reshape(len(el),24);nd=3*len(u)
A=sp.csr_matrix(((Ee[:,None,None]*K).ravel(),(np.repeat(dof,24,1).ravel(),np.tile(dof,24).ravel())),(nd,nd))
ang=np.degrees(np.arctan2(P_[:,2]-462,P_[:,0]));fix=ang<52.   # sleeve side, about 38 deg down the arc
free=np.repeat(~fix,3);Af=A[free][:,free];D=1/Af.diagonal();lu=sl.splu(Af.tocsc(),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,options=dict(SymmetricMode=True))
fl=np.unique(con[(Ee>2000)&(np.abs(X[el[:,0]]-34.7)<2)]);r=P_[fl]-P_[fl].mean(0)
def rot(U):  # best rigid rotation of the flange
    d=U[fl]-U[fl].mean(0);I=sum((q@q)*np.eye(3)-np.outer(q,q) for q in r);return np.linalg.solve(I,np.cross(r,d).sum(0))
I=sum((q@q)*np.eye(3)-np.outer(q,q) for q in r)
petg=Ee<2000;Bc=C@Bm(np.zeros(3));cx=P_[con].mean(1)
for nm,ax in(('torsion J1 (X)',0),('flexion avant-arrière (Y)',1),('flexion latérale (Z)',2)):
    m=np.zeros(3);m[ax]=16800.;f=np.zeros((len(u),3));f[fl]=np.cross(np.linalg.solve(I,m),r)
    b=f.ravel()[free];x=lu.solve(b);info='résidu %.0e'%(np.linalg.norm(Af@x-b)/np.linalg.norm(b));U=np.zeros(nd);U[free]=x;U=U.reshape(-1,3)
    sg=(Ee[:,None]*(U.reshape(-1)[dof]@Bc.T));a,b,c,d,e_,f_=sg.T;vm=np.sqrt(.5*((a-b)**2+(b-c)**2+(c-a)**2)+3*(d*d+e_*e_+f_*f_))
    loc=np.degrees(np.arctan2(cx[:,2]-462,cx[:,0]));q=petg&(cx[:,0]>6)&(loc>56);i=np.argmax(np.where(q,vm,0))
    print(f'{MODE:10s} {H} {nm:26s} rotation {np.degrees(rot(U)[ax]):.3f} deg | PETG 99.5% {np.percentile(vm[q],99.5):.2f} MPa, max {vm[i]:.2f} à {np.round(cx[i]).tolist()} cg {info}',flush=True)
