"""Polar tools of S1: arc centre (0, 462), mid radius 261, section 96 x 112 (u radial, v = y)."""
from commun import *
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
CZ=462.;R0=261.;rad=np.radians
def profil(t=0,n=260):
    "outer section inset by t, as (y,u) polygon"
    return box(-32,-24,32,24).buffer(24-t,quad_segs=24)
def sens(k,w):
    "warp, and flip the triangles when the map is left-handed"
    q=k.warp_batch(w)
    if q.volume()>0:return q
    g=q.to_mesh();return m3.Manifold(m3.Mesh(np.array(g.vert_properties)[:,:3].astype('f4'),np.array(g.tri_verts)[:,::-1].astype('u4')))
def polys(g):
    if g.is_empty:return []
    return [p for p in(g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.01]
def cs(g):
    c=[]
    for p in polys(g):
        p=__import__('shapely').geometry.polygon.orient(p);c.append(np.array(p.exterior.coords)[:-1]);c+=[np.array(i.coords)[:-1] for i in p.interiors]
    return m3.CrossSection([x.tolist() for x in c]) if c else None
def balaye_(g,a0,a1):
    "sweep a (y,u) section along the arc from a0 to a1 degrees"
    n=max(1,int(abs(a1-a0)/.8));k=cs(g).extrude(1.,n)
    def w(v):
        a=rad(a0+(a1-a0)*v[:,2]);r=R0+v[:,1];return np.c_[r*np.cos(a),v[:,0],CZ+r*np.sin(a)]
    return sens(k,w)
def radial(g,R,r0,r1):
    "window drawn on the unrolled skin (y, s = R x angle), cut between radii r0 and r1"
    if not polys(g):return m3.Manifold()
    L=[]
    for p in polys(g):
        k=cs(p.segmentize(3)).extrude(r1-r0).refine_to_length(4)
        L.append(sens(k,lambda v:np.c_[(r0+v[:,2])*np.cos(v[:,1]/R),v[:,0],CZ+(r0+v[:,2])*np.sin(v[:,1]/R)]))
    return U(L)
def flanc(g,y0,y1):
    "window drawn in the (x,z) plane, cut between y0 and y1"
    if not polys(g):return m3.Manifold()
    return cs(affinity.scale(g,1,-1,origin=(0,0))).extrude(y1-y0).rotate([-90,0,0]).translate([0,y0,0])
def xz(r,a):return(r*np.cos(rad(a)),CZ+r*np.sin(rad(a)))
def secteur(r0,r1,a0,a1):
    A=np.linspace(a0,a1,40);return Polygon([xz(r1,a) for a in A]+[xz(r0,a) for a in A[::-1]])
def arrondi(g,r=6):return unary_union([q for p in polys(g) for q in polys(p.buffer(-r).buffer(r,quad_segs=8).simplify(.05))])
def toit(g,up,k=1.,plat=10,h=.5):
    "keep only what prints without support: towards up, an opening shrinks at 45 deg at least, flat part of 10 mm at most"
    a=np.degrees(np.arctan2(up[0],up[1]));q=affinity.rotate(g,a,origin=(0,0));out=[]
    for p in polys(q):
        x0,y0,x1,y1=p.bounds;prev=[];rows=[]
        for y in np.arange(y1-h/2,y0,-h):
            s=p.intersection(LineString([(x0-1,y),(x1+1,y)]));S=[(l.bounds[0],l.bounds[2]) for l in(s.geoms if hasattr(s,'geoms') else [s]) if l.length>0]
            cur=[]
            for lo,hi in S:
                hit=[(max(lo,a_-k*h),min(hi,b_+k*h)) for a_,b_ in prev if b_+k*h>lo and a_-k*h<hi]
                cur+=hit if hit else [((lo+hi)/2-min(plat,hi-lo)/2,(lo+hi)/2+min(plat,hi-lo)/2)]
            rows+=[box(a_,y-h/2-.01,b_,y+h/2+.01) for a_,b_ in cur if b_-a_>.1];prev=cur
        if rows:out+=[q.simplify(.5).buffer(18).buffer(-18).intersection(p) for q in polys(unary_union(rows).buffer(.3).buffer(-.3))]   # no wavy edge
    return affinity.rotate(unary_union(out),-a,origin=(0,0)) if out else Polygon()
def treillis(w,s0,s1,pas,phase,nerv=12):
    "diamond struts across a band |y|<w, s0..s1; phase = s of a crossing on the axis"
    L=[]
    for i in range(-6,7):
        c=phase+i*pas
        for e in(1,-1):L.append(LineString([(-2*w,c-e*pas),(2*w,c+e*pas)]))
    return L
def doux(f,g,c0,c1,r=1.5,n=5):
    "cutter f(poly, from, to) with both mouths rounded at radius r on a wall c0..c1"
    L=[f(g,c0-3,c1+3)]
    for i in range(n):
        d=r*i/n;o=r-np.sqrt(max(r*r-(r-d)**2,0));e=r*(i+1)/n
        o=r-np.sqrt(max(r*r-(r-(d+e)/2)**2,0));b=g.buffer(o,quad_segs=8)
        L+=[f(b,c0-(3 if i==0 else -d),c0+e),f(b,c1-e,c1+(3 if i==0 else -d))]
    return U([x for x in L if not x.is_empty()])
