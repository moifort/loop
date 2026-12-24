"""Redraw the J2 motor wire so its crest passes under the cover, same ends, same radius. Usage: fil_j2.py <project>"""
import sys;from fk import *
import scipy.sparse.csgraph as g,scipy.sparse as sp
from scipy.interpolate import make_smoothing_spline
f=Path(sys.argv[1])/'cables_s2_puissance.stl.txt';cs=list(mesh(['cables_s2_puissance.stl'])[0].split(only_watertight=False))
A=np.array([[0,0,-1,984.],[0,1,0,0],[-1,0,0,462.]]);J1=lambda v:v@A[:,:3].T+A[:,3];BACK=lambda p:np.c_[462-p[:,2],p[:,1],984-p[:,0]]
hit=[i for i,c in enumerate(cs) if (lambda v:v[:,2].max()>757 and v[:,2].max()<760 and v[v[:,2].argmax(),0]>70)(J1(c.vertices))];assert len(hit)==1,hit
c=cs[hit[0]];v=J1(c.vertices);e=c.edges_unique;G=sp.csr_matrix((c.edges_unique_length,(e[:,0],e[:,1])),(len(v),)*2)
a=np.argmin(np.linalg.norm(v-[74.8,-12.3,746],axis=1));d=g.dijkstra(G,False,a);n=int(d.max()/2.6);b=np.minimum((d/d.max()*n).astype(int),n-1)
P=np.array([v[b==j].mean(0) for j in range(n) if (b==j).sum()>3]);r=np.sqrt(abs(c.volume)/np.pi/np.linalg.norm(np.diff(P,axis=0),axis=1).sum())
s=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()];w=np.ones(len(s));w[[0,1,-1]]=60
def line(drop):
    Q=P.copy();t=np.clip((P[:,2]-746)/8,0,1);Q[:,2]-=drop*t*t*(3-2*t);u=np.linspace(0,s[-1],90)
    return np.array([make_smoothing_spline(s,Q[:,k],w=w,lam=6.)(u) for k in range(3)]).T
def rmin(L):
    p,q,k=L[:-8:1],L[4:-4],L[8:];x=np.linalg.norm(q-p,axis=1);y=np.linalg.norm(k-q,axis=1);z=np.linalg.norm(k-p,axis=1);ar=np.linalg.norm(np.cross(q-p,k-p),axis=1)/2;return (x*y*z/(4*ar+1e-9)).min()
L0,L1=line(0),line(float(sys.argv[2]));print('rayon fil',r.round(2),'crête',L0[:,2].max().round(1),'->',L1[:,2].max().round(1),'courbure mini',rmin(L0).round(1),'->',rmin(L1).round(1),'longueur',s[-1].round(1),'->',np.linalg.norm(np.diff(L1,axis=0),axis=1).sum().round(1),'bouts décalés',np.linalg.norm(L1[[0,-1]]-P[[0,-1]],axis=1).round(2))
R=BACK(L1);B=[m3.Manifold.sphere(float(r),14).translate(list(map(float,p))) for p in R]
k=m3.Manifold.batch_boolean([m3.Manifold.batch_hull([x,y]) for x,y in zip(B,B[1:])],m3.OpType.Add);cs[hit[0]]=tri(k.simplify(.03))
f.write_text(base64.b64encode(trimesh.util.concatenate(cs).export(file_type='stl')).decode())
