"""Plates cut with a Turing pattern, grown on the exact shape of each plate. usage: turing.py <points|labyrinthe|rayures|melange|pistes|oblongs|chevrons|circuit> <out.npz> [base of coque.py]
Reaction and diffusion of two products (Barrio et al. 1999, the model made for fish skins). Only for the eye."""
import sys,numpy as np,contourpy
from scipy import ndimage as nd
import shapely
from shapely import shortest_line
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
MOTIF,OUT=sys.argv[1:3];BASE=sys.argv[3] if len(sys.argv)>3 else 'bloc'
#        r1    r2   wavelength mm, stretch along the plate, share of the plate that is cut out
REGLES={'points':(.02,.2,17.,1.,.27),'labyrinthe':(3.5,0.,17.,1.,.45),'rayures':(3.5,.05,16.,5.,.45),'melange':(1.6,.11,18.,1.,.38)}
DX=1.
def pousse(L,H,seed,tour=False,T=420.):
    """pattern on a strip L x H mm; tour: the two ends meet"""
    r1,r2,lam,et,_=REGLES[MOTIF];a,b,g,D=.899,-.91,-.899,.516;nx,ny=int(round(L/DX/et**.5)),int(round(H/DX));d=.416*(lam/DX/(2*np.pi))**2
    rng=np.random.default_rng(seed);u,v=[nd.gaussian_filter(rng.standard_normal((ny,nx)),1.5)*.4 for _ in'uv']
    dt=.1/d
    def lap(w):
        p=np.pad(w,((1,1),(0,0)),mode='edge');q=np.pad(w,((0,0),(1,1)),mode='wrap' if tour else 'edge');return p[2:]+p[:-2]+q[:,2:]+q[:,:-2]-4*w
    for _ in range(int(T/dt)):
        uv=u*v;du=D*d*lap(u)+a*u*(1-r1*v*v)+v*(1-r2*u);dv=d*lap(v)+b*v*(1+a*r1/b*uv)+u*(g+r2*v);u=u+dt*du;v=v+dt*dv
    if et>1:
        z=nd.zoom(np.pad(u,((0,0),(4,4)),mode='wrap' if tour else 'edge'),(1,(int(round(L/DX))+8*et**.5)/(nx+8)),order=3);k=int(round(4*et**.5));u=z[:,k:k+int(round(L/DX))]
    return u
def fente(x,y,l,e,a=0):
    """slot with round ends, centred"""
    c,q=np.cos(np.radians(a))*(l-e)/2,np.sin(np.radians(a))*(l-e)/2;return LineString([(x-c,y-q),(x+c,y+q)]).buffer(e/2)
def dessine(L,H,rive,seed,tour):
    rng=np.random.default_rng(seed);h=H-2*rive;T=[]
    if MOTIF=='pistes':                                    # running track: lanes along the plate, a bridge now and then
        n=5 if h>80 else 4;p=h/n;m=max(1,round((L-(0 if tour else 2*rive))/150));l=(L-(0 if tour else 2*rive))/m
        for i in range(n):
            for k in range(-1,m+1):
                x=(0 if tour else rive)+(k+.5)*l+(i%2)*l/2;a,b=x-l/2+3,x+l/2-3
                if not tour:a,b=max(a,rive),min(b,L-rive)
                if b-a>14:T.append(fente((a+b)/2,rive+(i+.5)*p,b-a,5.2))
    if MOTIF=='oblongs':                                   # pegboard: upright slots, every other row shifted
        n=3;p=h/n;q=19.;m=int(round((L-(0 if tour else 2*rive))/q/2))*2;q=(L-(0 if tour else 2*rive))/m
        for i in range(n):
            for k in range(m+1):
                x=(0 if tour else rive)+(k+.25+(i%2)/2)*q
                if tour or rive+3<x<L-rive-3:T.append(fente(x,rive+(i+.5)*p,p*.62,5.4,90))
    if MOTIF=='chevrons':                                  # arrows, one row each way
        n=3;p=h/n;q=21.;m=int(round((L-(0 if tour else 2*rive))/q));q=(L-(0 if tour else 2*rive))/m;a=p*.3
        for i in range(n):
            for k in range(m):
                x,y,d=(0 if tour else rive)+(k+.5)*q,rive+(i+.5)*p,(1 if i%2 else -1)*a*.5
                T.append(LineString([(x-d,y-a),(x+d,y),(x-d,y+a)]).buffer(2.9,join_style='mitre'))
    if MOTIF=='circuit':                                   # tracks that run side by side, step at 45 degrees, end on a pad
        n=9;p=h/n;x0=0 if tour else rive;x1=L if tour else L-rive;prises=np.zeros((n,int((x1-x0)/3)+2),bool)
        for essai in range(2600):
            l=rng.integers(8,46);k=rng.integers(0,prises.shape[1]-l);v=int(rng.integers(0,n));c=[v]
            saut=set(rng.integers(3,l-2,size=rng.integers(0,3)).tolist());sens=int(rng.choice((-1,1)))
            for t in range(1,l):c.append(min(n-1,max(0,c[-1]+(sens if t in saut else 0))))
            if any(prises[max(0,c[t]-(c[t]!=c[t-1])) if t else c[t]:c[t]+1+(t+1<l and c[t]!=c[t+1]),max(0,k+t-2):k+t+3].any() for t in range(l)):continue
            pts=[(x0+3*(k+t)+1.5,rive+(c[t]+.5)*p) for t in range(l)];g=LineString(pts).buffer(1.45)
            g=unary_union([g,Point(pts[0]).buffer(2.9)]+([Point(pts[-1]).buffer(2.9)] if rng.random()<.45 else []))
            if any(g.distance(w)<1.7 for w in T):continue
            for t in range(l):prises[c[t],k+t]=True
            T.append(g)
    if tour:T=[w for w in T if w.bounds[2]>0 and w.bounds[0]<L]
    return T
def ajour(L,H,rive,seed,tour=False):
    if MOTIF not in REGLES:return dessine(L,H,rive,seed,tour)
    """holes, as polygons in mm, never closer than `rive` to the rim"""
    h=H-2*rive;l=L if tour else L-2*rive;u=pousse(l,h,seed,tour)
    if MOTIF=='points' and abs(np.percentile(u,2)-np.median(u))>abs(np.percentile(u,98)-np.median(u)):u=-u
    if tour:u=np.pad(u,((0,0),(40,40)),mode='wrap')
    f=nd.zoom(u,2,order=3,grid_mode=True,mode="nearest");s=np.quantile(f,1-REGLES[MOTIF][4]);bas=f.min();f=np.pad(f,1,constant_values=bas);ny,nx=f.shape;k=DX/2
    x=(np.arange(nx)-.5)*k-(40*DX if tour else -rive);y=(np.arange(ny)-.5)*k+rive;P,O=contourpy.contour_generator(x,y,f,fill_type='OuterOffset').filled(s,f.max()+1);R=[]
    for p,o in zip(P,O):
        q=Polygon(p[o[0]:o[1]]).buffer(-.35).buffer(.35).simplify(.04)
        for z in getattr(q,'geoms',[q]):
            R+=[w for w in relie(z) if w.area>9]
    tout=R;R=[]                                            # at least 2 mm of plate between two holes
    for i,z in enumerate(tout):
        z=z.difference(unary_union([w for j,w in enumerate(tout) if j!=i and w.distance(z)<2.]).buffer(1.)) if any(j!=i and w.distance(z)<2. for j,w in enumerate(tout)) else z
        z=z.buffer(-.8).buffer(.8);R+=[Polygon(w.exterior) for w in getattr(z,'geoms',[z]) if w.area>7]
    if tour:R=[z for z in R if z.bounds[2]>0 and z.bounds[0]<L]
    return R
def relie(z,l=1.6):
    """an island of plate inside a hole is tied to the rest by two bridges, or dropped when tiny"""
    z=Polygon(z.exterior,[i for i in z.interiors if Polygon(i).area>14])
    if not z.interiors:return [z]
    a=LineString(z.interiors[0].coords);c=Polygon(z.interiors[0]).centroid;q=shortest_line(a,z.exterior);u=np.diff(np.array(q.coords),axis=0)[0];u=u/(np.linalg.norm(u)+1e-9);p=np.array(q.coords)
    k=LineString([p[0]-u*3,p[1]+u*3]).buffer(l,cap_style='flat')
    out=[]
    for w in getattr(z.difference(k),'geoms',[z.difference(k)]):out+=relie(w)
    return out
def large(T):
    """width of the widest hole"""
    return max(2*shapely.maximum_inscribed_circle(z,tolerance=.2).length for z in T)
def densifie(r,m=1.2):
    c=np.array(r.coords);o=[]
    for a,b in zip(c,c[1:]):n=max(1,int(np.linalg.norm(b-a)/m));o+=[a+(b-a)*k/n for k in range(n)]
    return np.array(o)
GRAINE=[7]
def flanc(p0,p1,R0,ra,co):
    """the flat side of a segment: the strip is bent along the arc"""
    GRAINE[0]+=1;L,H=(p1-p0)*R0,2*ra;T=ajour(L,H,4.2,GRAINE[0]);t=[]
    for k in range(1,7 if MOTIF=='labyrinthe' else 1):                              # now and then a labyrinth swells into a blot: grow another one
        if large(T)<12.5:break
        T=min(T,ajour(L,H,4.2,GRAINE[0]+100*k),key=large)
    if MOTIF=='labyrinthe':print('widest hole',round(large(T),1),'mm')
    for h in T:c=densifie(h.exterior);r=R0-ra+c[:,1];a=p0+c[:,0]/R0;t.append(Polygon(np.c_[r*np.cos(a),r*np.sin(a)]).buffer(0))
    po=co.difference(unary_union(t));po=max(getattr(po,'geoms',[po]),key=lambda z:z.area);bilan(po,co);return po
def bilan(po,co):
    """one piece? narrowest bridge?"""
    w=.4
    while w<4 and not hasattr(po.buffer(-w/2-.1),'geoms'):w+=.2
    print(f'{MOTIF}: {len(po.interiors)} trous, {100*(1-po.area/co.area):.0f} % vide, {(po.length)/1000:.1f} m de coupe, pont mini {w:.1f} mm',flush=True)
def maille(po,m=3.):
    return Polygon(densifie(po.exterior,m),[densifie(i,m) for i in po.interiors])
def jupe(per,z0,z1):
    H=z1-z0;T=ajour(per,H,6.,99,True);co=box(0,z0,per,z1);from shapely import affinity
    po=co.difference(unary_union([affinity.translate(h,0,z0) for h in T]));po=max(getattr(po,'geoms',[po]),key=lambda z:z.area);bilan(po,co);return maille(po)
# ---- the shape of coque.py, with these plates on the flat sides, plain curved faces, and the body right behind the plates
s=open(__file__.rsplit('/',1)[0]+'/coque.py' if '/' in __file__ else 'coque.py').read();h=s.index('import sys');s=s[h:]
def r(a,b):
    global s;assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("po=tole(co,BORD);h=HY-.7","po,po2=flanc(p0,p1,R0,ra,co),flanc(p0,p1,R0,ra,co);h=HY-.5")
r("pose_tole(link,po,lambda x,y,z:np.c_[x,np.full_like(x,-h+z),c+y]);pose_tole(link,po,lambda x,y,z:np.c_[x,np.full_like(x,h-z),c+y])",
  "pose_tole(link,po,lambda x,y,z:np.c_[x,np.full_like(x,-h+z),c+y],2.4);pose_tole(link,po2,lambda x,y,z:np.c_[x,np.full_like(x,h-z),c+y],2.4)\n    for sy in(1,-1):pose_tole(link,co,lambda x,y,z,sy=sy:np.c_[x,sy*np.full_like(x,h-2.6-z),c+y],1.,mat='mur')")
r("po=tole(box(p0*r,-w,p1*r,w),BORD,o=((p0+p1)/2*r,0))","po=box(p0*r,-w,p1*r,w)")
r("c+(r-sr*z)*np.sin(x/r)])\ng=","c+(r-sr*z)*np.sin(x/r)],mat='peau')\ng=")
r("po=tole(box(0,zb-.5,per,zt+.5),2.,pas=pas,o=(0,(zb+zt)/2))","po=jupe(per,zb-.5,zt+.5)")
r("T=shapely.get_parts(shapely.constrained_delaunay_triangles(Polygon(rg[0],rg[1:])));t=np.array([[ix[(float(x),float(y))] for x,y in shapely.get_coordinates(g)[:3]] for g in T])",
  "pl=Polygon(rg[0],rg[1:]);pl=[pl] if plis is None else [g for a,b in zip(plis,plis[1:]) if b-a>1e-6 for g in getattr(pl.intersection(box(a,-999,b,999)),'geoms',[pl.intersection(box(a,-999,b,999))]) if g.geom_type=='Polygon']\n    t=[];neuf=[]\n    for g in pl:\n        for tr in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):\n            l=[]\n            for x,y in np.round(shapely.get_coordinates(tr)[:3],6):\n                c=(float(x),float(y))\n                if c not in ix:ix[c]=len(p)+len(neuf);neuf.append(c)\n                l.append(ix[c])\n            t.append(l)\n    t=np.array(t);p=np.vstack([p,neuf]) if neuf else p")
r("def pose_tole(link,pol,f,ep=1.3,fin=6.,mat='tole'):","def pose_tole(link,pol,f,ep=1.3,fin=6.,mat='tole',plis=None):")
r("pose_tole('chassis',po,tour);man('chassis','fond',prisme(12,Z0+1,Z1-4)-prisme(13.5,0,Z1-6))","pose_tole('chassis',po,tour,2.4,plis=sl);man('chassis','mur',prisme(3.1,Z0+1,Z1-4)-prisme(4.5,0,Z1-6))")
sys.argv=['coque.py','8','1',OUT,BASE];exec(compile(s,'coque.py','exec'))
