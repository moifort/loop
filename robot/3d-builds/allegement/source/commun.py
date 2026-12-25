"""Common base for every agent. from commun import *  (run from w/ or with PYTHONPATH=w; env PROJ = project folder, default live/project)
uses: {instance: (part file, mirrored)}   K(n): solid in the part's own axes   M_(n,Q): solid placed in the robot frame for pose Q
Q0 = unfolded rest pose, QR = folded pose. pose(dict(REST,j3=..)) gives any other. save(solid, path.stl.txt) writes."""
import os,sys
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
PROJ=os.environ.get('PROJ',D+'/../live/project');_a=sys.argv;sys.argv=['x',PROJ];from fk import *;sys.argv=_a
import trimesh as _t
from outils import save,man,U,tri as tri_
_S={}
def K(n):
    f=uses[n][0]
    if f not in _S:
        i=MF[f][1];p=f'{D}/pd/{f[:-5]}.stl'
        if i:_S[f]=solid(mesh(i))[0]
        else:m=_t.load(p);m.merge_vertices();_S[f]=solid([m])[0]
    return _S[f]
def M_(n,Q):
    M=Q[n].copy()
    if uses[n][1]:M=M@np.diag([1,-1,1,1.])
    return K(n).transform(M[:3])
Q0=pose(REST);QR=pose(dict(POSES['replie'],j4=-131))
par={b:a for _,_,a,_,b,_,_ in J}
VIS=[n for n in uses if n.startswith(('vis','axes_pied'))]
def bbx(a,b,e=0):return all(a[k]<b[k+3]+e and b[k]<a[k+3]+e for k in range(3))
def cylindre(p,d,L,r,n=32):
    d=np.array(d,float);d/=np.linalg.norm(d);x=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]);x/=np.linalg.norm(x);return m3.Manifold.cylinder(L,r,r,n).transform(np.c_[x,np.cross(d,x),d,np.array(p)])
