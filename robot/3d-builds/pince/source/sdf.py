"""Smooth solids: signed distances on a grid, blended, then meshed. All in mm."""
import numpy as np,manifold3d as m3
from skimage.measure import marching_cubes
class Grille:
    def __init__(s,b,p=.6):
        s.p=p;s.lo=np.array(b[::2],float)-2*p;s.n=np.ceil((np.array(b[1::2])+2*p-s.lo)/p).astype(int)+1
        s.x,s.y,s.z=np.meshgrid(*[(s.lo[i]+p*np.arange(s.n[i])).astype('f4') for i in range(3)],indexing='ij',sparse=True)
    def solide(s,d):
        d=np.broadcast_to(d,s.n).astype('f4').copy();d[[0,-1]]=d[:,[0,-1]]=d[:,:,[0,-1]]=9
        v,f,_,_=marching_cubes(d,0,spacing=(s.p,)*3);k=m3.Manifold(m3.Mesh((v+s.lo).astype('f4'),f.astype('u4')))
        k=k if k.volume()>0 else m3.Manifold(m3.Mesh((v+s.lo).astype('f4'),f[:,::-1].astype('u4')));return max(k.decompose(),key=lambda q:q.volume()).simplify(.03)
def combine(a,b,r):                     # extrusion of a 2D distance a, half height distance b, edges rounded by r
    a,b=a+r,b+r;return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-r
def boite(g,x0,x1,y0,y1,z0,z1,r):
    q=[abs(c-(a+b)/2)-(b-a)/2+r for c,a,b in((g.x,x0,x1),(g.y,y0,y1),(g.z,z0,z1))]
    return np.sqrt(sum(np.maximum(v,0)**2 for v in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
def poly(u,v,P):                         # distance to a polygon, negative inside
    P=np.array(P,float);u,v=np.broadcast_arrays(u,v);d=np.full(u.shape,1e9,'f4');s=np.ones(u.shape,'f4')
    for i in range(len(P)):
        a,b=P[i],P[i-1];e=b-a;wx,wy=u-a[0],v-a[1];t=np.clip((wx*e[0]+wy*e[1])/(e@e+1e-12),0,1);d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2)
        c=np.array([v>=a[1],v<b[1],e[0]*wy>e[1]*wx]);s=np.where(c.all(0)|(~c).all(0),-s,s)
    return s*np.sqrt(d)
def fond(a,b,k):                         # blended union
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def cylx(g,x0,x1,R,r,y=0,z=0):return combine(np.hypot(g.y-y,g.z-z)-R,abs(g.x-(x0+x1)/2)-(x1-x0)/2,r)
