"""What the two fingers can really hold. Mid-plane outlines (Y=0) of the real solids; round objects across the fingers and flat ones.
For each size: opening of J7, angle between the two contact normals (the object is thrown out when tan(angle/2) > friction), clearance to palm and lens."""
import numpy as np
from shapely import Point,Polygon,box,unary_union
from shapely.affinity import rotate,translate
from shapely.prepared import prep
from shapely.ops import nearest_points
def coupe(k,y=0.):
    g=k.rotate([90,0,0]).slice(-y if False else y)            # (x,y,z)->(x,-z,y) : slice at height y gives (x,-z)
    P=[Polygon(np.array(q)*[1,-1]) for q in g.to_polygons() if len(q)>2];P=sorted(P,key=lambda p:-p.area);r=Polygon()
    for p in P:r=r.symmetric_difference(p.buffer(0))
    return r
def etude(fixe,mobile,corps,H,xs,amax,D=(3,8,12,20,25,30,35,40,45,50,55,60,66,70,75,80,85),T=.98,mou=0.):
    """fixe, mobile, corps: outlines; H=(x,z) of J7. mou: crush of the pads allowed."""
    out={}
    for d in D:
        best=None;r=d/2
        for x in xs:
            # lowest centre with the circle resting on the fixed finger
            lo,hi=-60.,60.
            z=np.linspace(-40,60,401);ds=np.array([fixe.distance(Point(x,q)) if not fixe.contains(Point(x,q)) else -1 for q in z]);i=np.where((ds<r)&(z<z[np.argmax(ds)] if False else ds<r))[0]
            if len(i)==0:continue
            a,b=z[i[-1]],z[min(i[-1]+1,400)]
            for _ in range(14):
                m=(a+b)/2;a,b=(m,b) if fixe.distance(Point(x,m))<r else (a,m)
            c=Point(x,b)
            if corps.distance(c)<r+.5:continue
            f=lambda t:rotate(mobile,t,origin=H).distance(c)-r
            A=np.arange(0,amax+.1,2.);v=np.array([f(t) for t in A])
            if v[-1]<0:continue
            j=np.where(v<0)[0]
            if len(j)==0:continue            # closed finger does not reach it
            a,b=A[j[-1]],A[j[-1]+1]
            for _ in range(12):
                m=(a+b)/2;a,b=(m,b) if f(m)<0 else (a,m)
            mb=rotate(mobile,b,origin=H);p1=nearest_points(fixe,c)[0];p2=nearest_points(mb,c)[0]
            n1=np.array([c.x-p1.x,c.y-p1.y])/r;n2=np.array([c.x-p2.x,c.y-p2.y])/r
            ang=np.degrees(np.arccos(np.clip(-n1@n2,-1,1)));lev=abs((p2.x-H[0])*n2[1]-(p2.y-H[1])*n2[0])
            q=(ang,-x)
            if best is None or q<best[0]:best=(q,dict(x=round(float(x),1),j7=round(float(b),1),coin=round(float(ang),1),mu=round(float(np.tan(np.radians(ang/2))),2),N=round(T/lev*1e3,1),recul=round(float(corps.distance(c)-r),1)))
        out[d]=best and best[1]
    return out
if __name__=='__main__':
    import contextlib,io,sys
    with contextlib.redirect_stdout(io.StringIO()):
        import main_neuf as M
    ps,fx,mo=coupe(M.paume),coupe(M.fixe),coupe(M.doigt)
    H=(M.HX,M.HZ);front=coupe(M.paume+M.tiroir+M.camera+M.m7+M.horn7).difference(box(M.L0[0]+2,-60,300,0))
    print('J7',H,'lentille',M.L0,'prise',M.PRISE,'doigt fixe',[round(v,1) for v in fx.bounds],'mobile',[round(v,1) for v in mo.bounds])
    for x in range(118,168,4):
        l=box(x,-60,x+.01,60);a=fx.intersection(l);b=mo.intersection(l);print(x,'fixe',None if a.is_empty else [round(v,1) for v in a.bounds[1::2]],'mobile',None if b.is_empty else [round(v,1) for v in b.bounds[1::2]],end=' | ')
    print()
    for a in(0,15,30,45,60):
        m=rotate(mo,a,origin=H);print('J7',a,'passage libre entre les bouts %.1f mm'%fx.distance(m),'écart à x=146 %.1f'%(m.intersection(box(145,-60,147,80)).bounds[1]-fx.intersection(box(145,-60,147,60)).bounds[3] if not m.intersection(box(145,-60,147,80)).is_empty else -1))
    for d,v in etude(fx,mo,front,H,np.arange(112,175,2.),60).items():print('Ø',d,v)
