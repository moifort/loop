"""Rebuild S2 of Nano from live/project: clean analytic tube, lattice windows, open cable lane, three real seats for the J2 plate.
Run: PYTHONPATH=W/w W/w/run.sh W/agents/s2/refais.py  -> writes W/agents/s2/project/*.stl.txt and .part.txt
Tube frame: t = angle along the arc (0 = J1 end, 90 = J2 end), u = radius from (0, 984), y = robot Y. -Y is the cable side."""
import sys,os,re
from pathlib import Path
ICI=Path(__file__).resolve().parent;sys.path.insert(0,str(ICI.parent.parent/'w'))
from commun import *
from shapely import Polygon as SP,box as sb,union_all,affinity as af
from shapely.geometry.polygon import orient
OUT=ICI/'project';OUT.mkdir(exist_ok=True)
HU=m3.Manifold.hull_points
O={n:M_(n,Q0) for n in uses if not n.startswith(('coque','gaine'))}
big=lambda k:max(k.decompose(),key=lambda q:q.volume())
gr=lambda m,e:U([m]+[m.translate([s*e*(i==j) for j in range(3)]) for i in range(3) for s in(1,-1)])
def bx(x0,x1,y0,y1,z0,z1):return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
polys=lambda g:[orient(p) for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.05]
def cs(g):return m3.CrossSection([np.array(r.coords)[:-1] for p in polys(g) for r in(p.exterior,*p.interiors)])
xz=lambda u,t:(-u*np.sin(np.radians(t)),984-u*np.cos(np.radians(t)))
def tore(g,t0,t1):
    """Revolve a section g(u,y) from t0 to t1."""
    a=np.radians(t0);R=np.c_[[-np.sin(a),0,-np.cos(a)],[-np.cos(a),0,np.sin(a)],[0,1,0],[0,0,984]]
    return cs(g).revolve(int(np.ceil((t1-t0)/1.25))*int(round(360/(t1-t0))) if t1-t0<60 else 288,t1-t0).transform(R)
def plaque(g,y0,y1):
    """Extrude a shape g(x,z) along Y from y0 to y1."""
    return cs(g).extrude(y1-y0).transform(np.array([[1,0,0,0],[0,0,-1,y1],[0,1,0,0]],float))
def bande(u0,u1,t0,t1):
    A=np.linspace(t0,t1,60);return SP([xz(u0,t) for t in A]+[xz(u1,t) for t in A[::-1]])
RR=lambda d:sb(213+d,-56+d,309-d,56-d).buffer(-(24-d)).buffer(24-d,24)
ANN=lambda e,d=0:RR(d).difference(RR(e))
doux=lambda g,ext=1.2,int_=1.5:g.buffer(-ext).buffer(ext+int_,12).buffer(-int_)       # rounds edges, fills corners
UP=np.array([np.sin(np.radians(42.25)),-np.cos(np.radians(42.25))])                      # printing direction in XZ (s2_1); s2_2 is the opposite
# ---- windows: rounded cells of a lattice at 45 degrees from the printing direction, edges rounded R 1.4 on both faces
def perce(p,carte,h0,h1,r=1.4):
    """Cutter through a wall between depths h0 and h1, flared like a rounded edge. carte(points2d, h) -> points3d"""
    c=np.array(p.segmentize(3.5).exterior.coords)[:-1];n=len(c)
    d=np.roll(c,-1,0)-np.roll(c,1,0);d/=np.linalg.norm(d,axis=1)[:,None];N=np.c_[d[:,1],-d[:,0]]
    F=np.radians([0,30,60,90]);A=[(h0-1.5,r+1e-3)]+[(h0+r*(1-np.cos(f)),r*(1-np.sin(f))) for f in F]
    A=A+[(h1-(h-h0),e) for h,e in A[1:][::-1]]+[(h1+1.5,r+1e-3)]
    V=[carte(c+N*e,h) for h,e in A];m=len(A);T=[]
    for i in range(m-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n;T+=[(a,b,b+n),(a,b+n,a+n)]
    f=m3.triangulate([c]);T+=[tuple(q) for q in f[:,::-1]]+[tuple(q+(m-1)*n) for q in f]
    M=trimesh.Trimesh(np.vstack(V),np.array(T),process=False)
    if M.volume<0:M.invert()
    k=m3.Manifold(m3.Mesh(M.vertices.astype(np.float32),M.faces.astype(np.uint32)));assert k.status()==m3.Error.NoError,k.status();return k
def toit(g):
    """No ceiling flatter than 45 degrees over more than 10 mm: cut the top of the cell as a gable (up is the first diagonal here)."""
    if g.is_empty or g.area<100:return g
    g=af.rotate(g,-45,origin=(0,0));a0,b0,a1,b1=g.bounds;L=300.                              # up is now +x
    c=[g.intersection(SP([(a1-L,b-5-L),(a1,b-5),(a1,b+5),(a1-L,b+5+L)])) for b in np.linspace(b0,b1,9)]
    return af.rotate(max(c,key=lambda q:q.area),45,origin=(0,0))
def treillis(zone,up,trou,nerv,ph,rc=6,mini=330):
    """Cells of side trou and ribs nerv, sides at 45 degrees from up, clipped by zone, corners R rc."""
    p=trou+nerv;a=np.degrees(np.arctan2(up[1],up[0]))-45;z=af.rotate(zone,-a,origin=(0,0));x0,y0,x1,y1=z.bounds;L=[]
    for i in range(int((x1-x0)/p)+3):
        for j in range(int((y1-y0)/p)+3):
            X=x0+(i-1+ph[0])*p;Y=y0+(j-1+ph[1])*p;g=toit(z.intersection(sb(X,Y,X+trou,Y+trou))).buffer(-rc).buffer(rc,10).simplify(.03)
            for q in polys(g):
                if q.area>=mini:L.append(orient(af.rotate(q,a,origin=(0,0))))
    return L
def meilleur(zone,up,trou,nerv,pas=5):
    """Best cell size and phase: most plastic really saved, borders deducted."""
    note=lambda L:sum(q.area-.7*q.length for q in L)
    b=max(((note(treillis(zone,up,c,nerv,(i/pas,j/pas))),c,i/pas,j/pas) for c in range(trou-2,trou+13,2) for i in range(pas) for j in range(pas)),key=lambda q:q[0])
    return treillis(zone,up,b[1],nerv,b[2:])
flanc=lambda y0:(lambda c,h:np.c_[c[:,0],np.full(len(c),y0-np.sign(y0)*h),c[:,1]])
def radial(ur,s):
    """Face at radius ur; 2d = (arc length along t, y); depth goes by s along u."""
    def f(c,h):
        x,z=xz(ur+s*h,np.degrees(c[:,0]/ur));return np.c_[x,c[:,1],z]
    return f
arc=lambda ur,t0,t1,y0,y1:sb(ur*np.radians(t0),y0,ur*np.radians(t1),y1)
tg=lambda t:np.array([-np.cos(np.radians(t)),0,np.sin(np.radians(t))])                    # along the tube, towards J2
ru=lambda t:np.array([-np.sin(np.radians(t)),0,-np.cos(np.radians(t))])
FEN={}
# ======================================================================= S2, piece 1
old=O['s2_1'];XF=-4.                      # front face; the half lip left at x -3.3 is gone
UJ,UE=47.75,53.75                          # joint plane, end of the male collar
CH=(238.5,283.);YF=-33.;EP=4.               # cable lane: 44 mm wide, floor at y -33, 4 mm walls
def sec(e=4.,ou=(234.5,287.),yf=YF,ep=EP,ouvert=True):
    g=union_all([ANN(e),sb(ou[0],-56,ou[1],yf+ep).intersection(RR(0))])
    return doux(g.difference(sb(CH[0],-70,CH[1],yf).buffer(-3).buffer(3)).difference(sb(CH[0],-70,CH[1],-50)) if ouvert else g)
s=[tore(sec(),0,40.3)]
s.append(tore(sec(ou=(233.,290.),ep=8.5),8.2,19.4))                                      # thicker cheeks around the plugs and their handle
s.append(tore(ANN(4),40.2,45.5))
# end of the lane: a 45 degree ramp brings the floor up to the wall, so nothing starts in the air when printed
def rampe():
    e,c=tg(42.5),np.array([xz(263,40.3)[0],0,xz(263,40.3)[1]]);n=e+[0,1,0];o=float(n@c)-33. ; m=np.linalg.norm(n)
    # void of the lane: a + y + 33 < 0, a along the tube ; skin 4 mm under it
    plein=tore(sb(234.5,-56,287,-20).intersection(RR(0)),40.2,46).trim_by_plane((-n/m).tolist(),float(-(o+EP*m)/m)).trim_by_plane([0,-1,0],29.)
    vide=tore(sb(CH[0],-70,CH[1],YF),40,47).trim_by_plane((-n/m).tolist(),float(-o/m)).trim_by_plane((-e).tolist(),float(-(e@np.array([xz(263,44.4)[0],0,xz(263,44.4)[1]]))))
    return plein,vide
PL,VI=rampe();s.append(PL);print('rampe',PL.volume(),VI.volume())
# thick ring at the joint, then the male collar
for i in range(16):s.append(tore(ANN(4+5*(i+1)/16),44.2+.075*i,46.2))
s.append(tore(ANN(9),45.4,UJ));s.append(tore(ANN(9,5.2),UJ-.1,UE))
# nut bosses of the two joint screws
VC=[((-209.275,-48.,805.391),-1),((-204.834,48.,809.425),1)]
def pave(c,t,a0,a1,b,y0,y1):
    """Block around c: along the tube a0..a1, +-b across, y0..y1."""
    e,r=tg(t),ru(t);return HU(np.array([np.array([c[0],0,c[2]])+e*a+r*q+[0,y,0] for a in(a0,a1) for q in(-b,b) for y in(y0,y1)]))
for c,sg in VC:s.append(pave(c,49.54,-9.,10.,9.,*sorted((sg*42.4,sg*49.5))))
s=U(s)-VI
# hub: block, sleeve around the mast and rear bulkhead, printed as before, with the exact bore of the live part
bloc=tore(RR(0),0,30)
s=s+(bloc^bx(-17,XF,-60,60,600,800))+(bloc^bx(-78,-66,-60,60,600,800))
man_=cs(sb(-28,686.5,33,760).buffer(-14).buffer(14,16)).extrude(74).transform(np.array([[0,0,1,-78.],[1,0,0,0],[0,1,0,0]],float))
s=s+man_
ax=np.array([.5,0,-.8660254]);c0=np.array([-30.05,2,757.1])                              # inclined M4
s=s+(cylindre(c0-ax*30,ax,42,11.5)^tore(RR(0),0,30))
s=s-plaque(sb(-28,600,20,900),-90,-28.)                                                     # front of the cable side fully open, the two thin flaps are gone
s=s.trim_by_plane([-1,0,0],-XF)
s=s-HU(np.array([(x,y,z) for x in(-24.,5.) for y,z in((-60,685),(-20.5,685),(-17.8,689),(-17.8,698.5),(-24.5,714),(-60,714))]+[(-50.,y,z) for y,z in((-60,702),(-33,702),(-33,728),(-60,728))]))   # smooth bay: the bundle and the USB dive to the hub here
s=s-bx(-17.,5.,-60,-24.5,710,738)
s=s-tore(sb(CH[0],-70,CH[1],YF).buffer(-3).buffer(3).union(sb(CH[0],-70,CH[1],-50)),5,25)   # the lane also crosses the rear bulkhead
# strap post: the old stub, shortened, now holds the strap that ties the harness where it enters S2
vert=lambda g,z0,z1:cs(g).extrude(z1-z0).translate([0,0,z0])
po=lambda a,b,c,d,q:sb(a,b,c,d).buffer(-q).buffer(q,12)
s=s+vert(po(-15,-43.5,XF,-20,2.5),717.5,731.5)-vert(po(-11.6,-39.8,-7.2,-28,1.8),700,750)
# exact bore of the live part: subtract its own voids, only where the mast, its disc, the screw and the magnet sit
hub=U([bx(-79,0,-19.5,23.5,695.5,752),bx(-9,0,-32,32,691,755),bx(-8,0,43,51,719,727),cylindre(c0-ax*34,ax,50,9.5)])
neg=hub-old
s=s-neg-gr(U([O['moyeu_j1'],O['index_j1']]),.1)
# plugs and handle: they come out sideways, one pocket for both
def ombre(k,d):return k.transform(np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0.]])).project().offset(d,m3.JoinType.Round,2.,16)
def poche(k,d,y1):return ombre(k,d).extrude(200).transform(np.array([[1,0,0,0],[0,0,-1,y1],[0,1,0,0]],float))
po_=O['poignee_j1'];usb=[c for c in O['prises_j1'].decompose() if c.bounding_box()[4]>-33][0]
s=s-poche(po_,.35,YF)                                                                      # notches of the handle in the cheeks
fond=[SP(q) for q in ombre(U([po_.trim_by_plane([0,1,0],YF+.1),usb]),.4).to_polygons()];fond=union_all(fond).buffer(3).buffer(-3)
s=s-plaque(fond,-60,-27.6)                                                                 # one clean seat for the middle of the handle and the USB
def poche2(k,d,y0,y1):return ombre(k,d).extrude(y1-y0).transform(np.array([[1,0,0,0],[0,0,-1,y1],[0,1,0,0]],float))
# cable slot through the ring and the collar, open outwards, gabled towards the ramp
BI=SP([xz(257,48.8),xz(285,57.),xz(285,60),xz(257,60)])                                       # slanted edge: the motor branch leaves the harness here
fente=union_all([bande(238.5,258.5,38.8,60),BI]).buffer(-3).buffer(5).buffer(-2)
s=s-plaque(bande(233,258.5,42.4,46.5),-50,-28)-plaque(fente,-60,-42.4)-perce(orient(polys(fente)[0].simplify(.03)),flanc(-56),0,9,1.5)
for c,sg in VC:                                                                             # nut pockets, open towards the end of the collar
    y0,y1=sorted((sg*45.2,sg*48.55));p=np.array([c[0],0,c[2]])
    s=s-HU(np.array([p+tg(49.54)*(8.45/2/np.cos(np.pi/6)*0+4.25*np.cos(a))+ru(49.54)*4.25*np.sin(a)+[0,y,0] for a in np.radians(range(0,360,60)) for y in(y0,y1)]))-pave(c,49.54,0,40,3.7,y0,y1)
    ec=[q for q in O['vis_s2'].decompose() if q.bounding_box()[5]<820 and (q.bounding_box()[1]<0)==(sg<0)][0];s=s-poche2(ec^bx(-300,0,y0,y1,700,900),.15,y0,y1)
    s=s-cylindre([c[0],-60,c[2]],[0,1,0],120,2.25).trim_by_plane([0,sg,0],20)
# ---- windows of piece 1
FEN['s1 flanc']=meilleur(bande(233,289,20.2,44.),UP,32,12)
for q in FEN['s1 flanc']:s=s-perce(q,flanc(56),0,5)
FEN['s1 dedans']=meilleur(arc(213,20.5,44.,-31,37),(-1,0),32,12)
for q in FEN['s1 dedans']:s=s-perce(q,radial(213,1),0,5)
FEN['s1 dehors']=meilleur(arc(309,18.2,44.,-31,37),(-1,0),32,12)
for q in FEN['s1 dehors']:s=s-perce(q,radial(309,-1),0,5)
FEN['s1 goulotte']=meilleur(bande(243,279.,20.5,40.6),UP,34,12)
for q in FEN['s1 goulotte']:s=s-perce(q,(lambda c,h:np.c_[c[:,0],np.full(len(c),YF+h),c[:,1]]),0,4)
# hub bay: one window on the far side, one underneath
wing=bande(230,292,4,14.6).intersection(sb(-61.5,600,-21.5,800))
FEN['s1 moyeu']=[orient(q) for q in polys(wing.intersection(af.rotate(sb(-200,-200,200,200),45,origin=(0,0))).buffer(-6).buffer(6))] if 0 else meilleur(wing,UP,34,12)
for q in FEN['s1 moyeu']:s=s-perce(q,flanc(56),0,5)
FEN['s1 dessous']=meilleur(arc(309,4.2,11.6,-34,34),(-1,0),30,12)
for q in FEN['s1 dessous']:s=s-perce(q,radial(309,-1),0,5)
s21=s
# ======================================================================= S2, piece 2 (J2 end drawn in the axes of J1: xj = 984-z, zj = -x)
def J(k):
    r=k.transform(np.array([[0,0,-1,0],[0,1,0,0],[-1,0,0,984.]])).to_mesh()                  # rebuilt: a lazy mirrored solid breaks later booleans
    return m3.Manifold(m3.Mesh(r.vert_properties[:,:3],r.tri_verts))
#                # (xj,y,zj) -> robot ; zj = -x
def jb(x0,x1,y0,y1,z0,z1):return J(bx(x0,x1,y0,y1,z0,z1))
def jc(r,x,y,z0,z1,n=48):return J(m3.Manifold.cylinder(z1-z0,r,r,n).translate([x,y,z0]))
ZT=979.6
k=[tore(ANN(5),UJ,92)]
P2=np.array([-UP[0],0,-UP[1]])                                                              # printing direction of piece 2
def bossage(x0,x1,z0,z1,y0,yw):
    """Boss from the wall yw to y0, seen in the J1 axes; its foot slopes at 45 degrees along the printing direction."""
    b=jb(x0,x1,*sorted((y0,yw)),z0,z1);v=np.array(b.to_mesh().vert_properties)[:,:3];w=v.copy();w[:,1]=yw;w-=P2*abs(yw-y0)*1.0
    return b,HU(np.vstack([v,w]))
S3=[(22.,-48.,255.,280.),(57.,48.,255.,280.),(89.,-47.5,261.,273.9)]                       # screws of the plate: xj, y, nut face, seat
for x,y,zn,zs in S3:
    sg=np.sign(y);b,h=bossage(x-8.5,x+(8.5 if zn<260 else 7.),248. if zn<260 else 256.5,zs,sg*39.5,sg*53);k.append(h)
b,h=bossage(3,30,254.2,269.,42.6,53);k.append(h^jb(6.55,60,-60,60,200,300))                # shelf of the J2 sensor
k=U(k)^tore(RR(0),UJ,92)
k=k.trim_by_plane([0,0,-1],-ZT)
# opening of the cover, tail notch and the seven teeth: same shapes as the live cover
ex=lambda g,y0,y1:J(plaque(g,y0,y1))
ouv=sb(-90,280,101.5,460).buffer(-12).buffer(12,16).union(sb(-90,280,81.5,460))
k=k-ex(ouv,-90,90)-J(cs(sb(70,-11.5,112.5,11.5).buffer(-3).buffer(3,12)).extrude(80).translate([0,0,278]))
for sg,xs in((-1,(38,58,76)),(1,(20,38,72,86))):
    for x in xs:k=k-jb(x-6.15,x+6.15,*sorted((sg*51.75,sg*54.25)),276.6,282)
# cable opening: the slot of piece 1 goes on, then widens around the motor plug
wo=union_all([BI,bande(238.5,258.5,46,60),bande(238.5,287.5,57.2,64),SP([xz(238.5,63.5),xz(238.5,64.5),*[xz(238.5+4.9*i,64.5+.49*i) for i in range(1,11)],xz(287.5,63.5)])]).buffer(-5).buffer(10,12).buffer(-5)
k=k-plaque(wo,-60,-50.5)-perce(orient(polys(wo)[0].simplify(.03)),flanc(-56),0,5,1.5)
# cradle of the motor plug: a back plate hung on the outer wall, two cheeks, a strap slot
xt=max(O['prise_s2'].decompose(),key=lambda q:q.volume())
def fiche(t=62.6):
    x,z=xz(276.6,t);c=np.array([x,0,z]);e,r=tg(t),ru(t);R=np.array([[e[0],r[0],0,c[0]],[0,0,-1.,0],[e[2],r[2],0,c[2]]])
    if np.linalg.det(R[:,:3])<0:R[:,2]*=-1
    sg=R[1,2]
    def ex_(g,y0,y1):
        M=R.copy();M[1,3]=y0 if sg>0 else y1;return cs(g).extrude(y1-y0).transform(M)
    fo=SP([(14,-8),(14,8),(20,48),(-58,48),(-6,-4),(-6,-8)]).buffer(-2).buffer(2)           # lower edge at 45 degrees: prints without support
    ch=fo.intersection(union_all([sb(-60,-8.2,40,-5.1),sb(-60,5.1,40,8.2)]))
    return (ex_(fo,-36.7,-33.)+ex_(ch,-46.5,-34)-ex_(union_all([po(1,q,6,q+2.4,1.1) for q in(-4.9,2.5)]),-60,0))^tore(RR(1),50,80)
k=k+fiche()-poche(xt,.25,xt.bounding_box()[4]+.2)
# what must pass: plate, motor and gear come out backwards, the loop rolls, the wires stay where they are
def tire(q,d=.5):return J(q.transform(np.linalg.inv(np.array([[0,0,-1,0],[0,1,0,0],[-1,0,0,984.],[0,0,0,1.]]))[:3]).project().offset(d,m3.JoinType.Round,2.,16).extrude(200).translate([0,0,-q.bounding_box()[3]-0*d]))
mec=O['mecanisme_j2'];cart=max(mec.decompose(),key=lambda q:q.volume());mo=O['moteur_j2']
def tranches(q,X):
    o=[]
    for a,b in zip(X[:-1],X[1:]):
        c=q^bx(a,b,-90,90,800,1000)
        if not c.is_empty():o.append(tire(c))
    return U(o)
PASSE=tranches(U([mec,mo]),[-300,-285.9,-279.9,-273.9,-262,-250,-240,-230,-220])
def balaye(ax_,noms,plage):
    o=[]
    for a in plage:
        Q=pose(dict(REST,**{ax_:a}));o+=[M_(n,Q) for n in uses if re.match(noms,n)]
    return U(o)
BAL=balaye('j2','cables_j2|cables_s3',range(-110,111,10))
print('boucle J2 dans la piece',round((k^BAL).volume(),1),round(((k-cylindre([-261,0,898],[0,0,1],100,42.3,120))^gr(BAL,.6)).volume(),1))
k=k-PASSE-cylindre([-261,0,898],[0,0,1],100,42.3,120)-gr(BAL,.6)-gr(O['prise_s2']-xt,.3)
# screws of the plate, set in the holes of the plate itself
nv=[]
for x,y,zn,zs in S3:
    sg=np.sign(y);zh=290. if zn<260 else 283.7;zp=250. if zn<260 else 258.7;ht=4. if zn<260 else 2.8
    hx=lambda r,a,b:J(m3.Manifold.cylinder(b-a,r,r,6).rotate([0,0,30]).translate([x,y,a]))
    k=k-hx(4.25,zn-.1,zn+3.4)-jb(x-3.68,x+3.68,*sorted((y,sg*70)),zn-.1,zn+3.4)-jc(2.2,x,y,zp-.8,zs+1)
    nv.append(jc(2,x,y,zp,zh)+jc(3.5,x,y,zh,zh+ht)-hx(1.6,zh+1.2,zh+9)+hx(4.04,zn,zn+3.2))
for (cx,_,cz_),sg in VC:
    k=k-cylindre([cx,-60,cz_],[0,1,0],120,2.25).trim_by_plane([0,sg,0],20)-cylindre([cx,sg*70,cz_],[0,-sg,0],70-53.65,4.2)
# ---- windows of piece 2
sousJ=lambda x0,x1,z0,z1:sb(-z1,984-x1,-z0,984-x0)
libre=bande(231.5,290,57.2,86).intersection(sb(-271,0,0,966))
FEN['s2 flanc +Y']=meilleur(libre.intersection(union_all([sb(-271,0,0,911),sb(-241,923,0,966)])),-UP,32,12)
for q in FEN['s2 flanc +Y']:k=k-perce(q,flanc(56),0,5)
FEN['s2 flanc -Y']=meilleur(bande(231.5,290,58,86).intersection(sb(-271,913,0,945)),-UP,32,12)
for q in FEN['s2 flanc -Y']:k=k-perce(q,flanc(-56),0,5)
FEN['s2 dedans']=meilleur(arc(213,57.2,85,-31,37),(1,0),32,12)
for q in FEN['s2 dedans']:k=k-perce(q,radial(213,1),0,5)
FEN['s2 dehors']=meilleur(arc(309,57.2,65.6,-27,37),(1,0),32,12)
for q in FEN['s2 dehors']:k=k-perce(q,radial(309,-1),0,5)
s22=k
# ======================================================================= cover: screw bosses moved onto the holes of the plate
cov=O['couvercle_j2'];cap=tore(RR(0),60,95)
for x,y,zn,zs in S3:
    zb=286. if zn<260 else 281.;cc=(jc(6.2,x,y,zb,310)^cap^ex(ouv.buffer(-.15),-90,90)).trim_by_plane([0,0,-1],-ZT);cov=cov+cc
    zh=290. if zn<260 else 283.7
    cov=cov-jc(4.2,x,y,zh,340)-jc(2.25,x,y,270,340)
cov=cov+(U([bx(-300,-280.1,-57,-50.5,a,b) for a,b in((954,970),(890,907))])^tore(ANN(5),60,95)^ex(ouv.buffer(-.15),-90,90))   # groove of the misplaced screws filled
# plate: the ragged slot of an old wire is filled, the lug of the third screw is held over its full height
mec2=mec+(bx(-286,-280,24,37,918.2,935.4)-gr(BAL,.6)-gr(mo,.3))
print('platine : ajout',round((mec2-mec).volume()),'mm3, chocs',round(((mec2-mec)^U([O['cables_s2'],O['cables_s3'],BAL,s22,mo])).volume(),1))
cov=cov-gr(mec2,.05)
for x,y,zn,zs in S3:cov=cov-jc(4.2,x,y,290. if zn<260 else 283.7,340)-jc(2.25,x,y,270,340)
vis=U(nv+[c for c in O['vis_s2'].decompose() if c.bounding_box()[5]<820])
# wires: the motor pigtail ran through the seat of the third screw; it now passes beside and below it
pu=solid(mesh(['cables_s2_puissance.stl']))[0];pp=pu.decompose();mt=min(pp,key=lambda q:q.volume());reste=[q for q in pp if q.volume()!=mt.volume()]
obst=U([s22,cov,O['mecanisme_j2'],mo,O['prise_s2']^bx(-400,0,-90,90,840,900),vis]);best=None
def devie(dy,dz):
    m=trimesh.Trimesh(*(lambda g:(g.vert_properties[:,:3],g.tri_verts))(mt.to_mesh()),process=False).subdivide_to_size(1.5)
    v=m.vertices.copy();w=np.interp(v[:,0],[-289,-277,-262,-255.5],[0,1,1,0]);w=(w*w*(3-2*w))*np.interp(v[:,2],[893,902],[1,0]);v[:,1]+=dy*w;v[:,2]+=dz*w
    m.vertices=v;m.merge_vertices();return man(m)
base=(mt^obst).volume()
for dz in range(0,-13,-2):
    for dy in range(0,17,2):
        q=devie(dy,dz);c=((gr(q,.5)^obst).volume(),abs(dy)+abs(dz))
        if best is None or c<best[0]:best=(c,dy,dz,q)
print('fil moteur J2 : dans la matiere avant',round(base,1),'apres, avec 0,5 mm de jeu',round(best[0][0],1),'deplacement y,z',best[1:3])
FILS=U(reste+[best[3]])

R={'s2_1':s21,'s2_2':s22,'couvercle_j2':cov}
for n,q in R.items():
    d=sorted((round(c.volume(),1) for c in q.decompose()),reverse=True);print(n,'cm3',round(O[n].volume()/1e3),'->',round(q.volume()/1e3),'morceaux',d[:8],'tri',q.num_tri());R[n]=big(q).simplify(.01)
s21,s22,cov=R['s2_1'],R['s2_2'],R['couvercle_j2'];R['vis_s2']=vis;R['mecanisme_j2']=mec2;R['cables_s2_puissance']=FILS
if __name__=='__main__':
    for n,q in R.items():save(q,OUT/f'{n}.stl.txt')
    print({a:[(round(q.area),round(2*max(q.minimum_rotated_rectangle.length/4,0))) for q in b] for a,b in FEN.items()})
    # sheets: sliced masses (tranche.py), and notes
    for n,g in(('s2_1',425),('s2_2',167)):
        s_=(P/f'{n}.part.txt').read_text();(OUT/f'{n}.part.txt').write_text(re.sub(r'mass [\d.]+ g',f'mass {g} g',s_).replace('// Forme reprise du plan 3D de Nano S, dans son repère','// Tube redessiné : fenêtres en treillis imprimables sans support, goulotte ouverte de bout en bout'))
    s_=(P/'vis_s2.part.txt').read_text();gv=vis.volume()*7.9e-3
    (OUT/'vis_s2.part.txt').write_text(re.sub(r'mass [\d.]+ g',f'mass {gv:.1f} g',s_).replace('Une seule clé de 3 mm','Platine J2 : deux M4 × 40 et une M4 × 25 ; coupe : deux M4 × 10. Une seule clé de 3 mm'))
    print('vis_s2',round(gv,1),'g')
