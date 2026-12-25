"""Finger outlines in the plane of the grip (x forward from J5, z up). Moving jaw = arch ending in a rounded nose; fixed jaw = flat pad then a shallow cradle."""
import numpy as np
from shapely import Polygon,Point,LineString,box,unary_union
from shapely.affinity import rotate
HX,HZ,ZP=116.5,21.5,-11.4                     # J7 axis, top of the lower pad
FRONT=129.7                                   # front of the box of J7
def corps():
    return unary_union([box(63,7.5,FRONT,36).buffer(-4).buffer(4),box(75,-16,105,7.5),box(99.6,-15,107.6,1)])
def fixe(x0=132,xb=188,xc=156,Rc=45,dc=2.0,jeu=0.):
    """dc: depth of the cradle."""
    x=np.linspace(x0,xb,113);cz=ZP-dc+Rc-np.sqrt(np.maximum(Rc**2-(x-xc)**2,0));z=np.minimum(np.where(abs(x-xc)<Rc,cz,ZP),ZP)
    return Polygon(np.r_[np.c_[x,z],[[xb,ZP-9],[x0,ZP-9]]]).buffer(-1).buffer(1)
def mobile(xf=172,lf=14,rho=10,amont=70,ep=9,plat=12.5):
    """xf: start of the flat, lf: its length, rho: radius of the nose behind it, amont: arc of the nose, plat: height of the arch above the pad line."""
    c=np.array([xf,ZP+rho]);q=np.radians(np.linspace(0,amont,24));arc=np.c_[c[0]-rho*np.sin(q),c[1]-rho*np.cos(q)]
    d=np.array([-np.cos(q[-1]),np.sin(q[-1])]);zt=ZP+plat;t=max(0,(zt-arc[-1,1])/d[1]);p=arc[-1]+d*t
    low=np.vstack([[[xf+lf,ZP]],arc,[p]]);tip=[[xf+lf+2.5,ZP+2.2],[xf+lf+2.5,ZP+5],[xf+lf-2,ZP+8.5]]
    high=[[p[0]+4,zt+ep],[p[0]-14,zt+ep+3],[HX+2,HZ+11]]
    return Polygon(np.vstack([tip,high,[[HX-6,HZ+8],[HX-6,HZ-4],[HX+16,zt-0.]],low[::-1]])).buffer(0).buffer(2).buffer(-4).buffer(2)
if __name__=='__main__':
    from prise2d import etude
    import itertools,sys
    C=corps();D=(3,12,25,40,50,60,66,70,75,80)
    for xf,lf,rho,xc,dc,plat in [(172,14,10,156,0,14),(172,14,10,156,2,14),(176,12,10,158,2,14),(176,12,14,158,2,14),(180,10,10,160,2,14),(180,10,14,160,2,16),(172,18,10,156,2,14)]:
        f,m=fixe(xb=xf+lf+2,xc=xc,dc=dc),mobile(xf,lf,rho,plat=plat);r=etude(f,m,C,(HX,HZ),np.arange(140,xf+lf,2.),78,D=D)
        print((xf,lf,rho,xc,dc,plat),' '.join(f"Ø{d}:"+('-' if v is None else f"{v['coin']:.0f}°/x{v['x']:.0f}/j{v['j7']:.0f}/{v['N']:.0f}N") for d,v in r.items()),flush=True)
