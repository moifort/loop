"""Rebuild the arm parts from live/project. PYTHONPATH=w w/run.sh agents/bras/refais.py
All shapes in the arm frame (J3 at the origin, J4 at x=-380, wires on the -Y side)."""
import os,re,shutil;os.environ.pop('PROJ',None)
from loc import *;import outils
OUT=Path(HERE)/'project';OUT.mkdir(exist_ok=True)
C=m3.Manifold;HULL=C.batch_hull
def prisme(pts,x0,x1):
    """polygon (y,z) extruded along x"""
    cs=m3.CrossSection.hull_points([tuple(map(float,p)) for p in pts]);return cs.extrude(x1-x0).transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
def loft(st):
    """st: [(x, convex polygon (y,z))]"""
    return U([HULL([prisme(a[1],a[0],a[0]+.01),prisme(b[1],b[0],b[0]+.01)]) for a,b in zip(st,st[1:])])
def arr(y0,y1,z,r,n=10):
    a=np.linspace(0,np.pi/2,n);p=[(y1-r+r*np.sin(t),z-r+r*np.cos(t)) for t in a];q=[(y1-r+r*np.cos(t),-z+r-r*np.sin(t)) for t in a];return p+q+[(y0,-z),(y0,z)]
def rect(cy,cz,h,w,r=1.5):
    return [(cy+sy*(h/2-r)+r*np.cos(t),cz+sz*(w/2-r)+r*np.sin(t)) for sy,sz,a in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for t in np.linspace(a*np.pi/2,(a+1)*np.pi/2,5)]
def ryy(a,b,y,w):return C.cylinder(b-a,w/2,w/2,48).rotate([-90,0,0]).translate([0,a,0])
cos=lambda t:(1-np.cos(np.pi*np.clip(t,0,1)))/2
b1,b2,cv,vt=[L(n) for n in('bras','bras_2','couvercles_bras','vis_tambours_bras')];cab=L('cables_bras')

# 1. dead cavities filled, old joint removed
b1=b1.trim_by_plane((1,0,0),-180)
b1=b1+box(-125,-49.3,-25.9,5,-12,12)
b2=b2+box(-330.7,-214.2,-25.8,5,-13,13)+box(-214.4,-180,-25.95,28,-16.6,16.6)+box(-336,-330.7,-27.6,-22.6,-10,-3)
b2=b2+((b2^box(-252,-215,-60,60,-60,60)).translate([36,0,0])^box(-230,-180,-60,60,-60,60))   # old M4 holes and torn collar
b2=b2^box(-420,-180,-60,60,-60,60)

# 2. slimmer section on the side away from the wires
YB=22.
def prof(xs,f):return loft([(x,arr(-70,*f(x))) for x in xs])
E1=prof([-181,-90]+list(np.linspace(-88,-54,18))+[-52],lambda x:(YB+14*cos((x+90)/34),24.6+max(0,x+90)*.16,16-6*cos((x+90)/34)))
b1=(b1^(E1+box(-52.01,60,-70,60,-60,60)))
def f2(x):
    t=cos((-292-x)/32);return YB+6.5*t,24.6-4.1*cos((-222-x)/96),16-4*t
E2=prof([-332]+list(np.linspace(-324,-222,35))+[-179],f2)
b2=b2^(E2+box(-430,-331.99,-70,70,-60,60))

# 3. new joint: tenon 35 x 32, 34 mm long, one M4 x 40 through both skins
def tenon(e=0,L_=34):
    s=lambda x,m:(x,rect(-2.5,0,35+2*(m+e),32+2*(m+e),2.5))
    return loft([s(-180-L_-(.3 if e else 0),-.6),s(-184,0)])+loft([s(-184,0),s(-180,1.5)])
b1=b1+tenon()+prisme(rect(-2.5,0,38,35,2.5),-180.01,-176)
b2=b2-tenon(.15)-box(-180.2,-179,-21,17,-17.9,17.9)
YV,XV=-2.5,-197.;ax=lambda k:k.translate([XV,YV,0])
hexa=lambda af,h:C.cylinder(h,af/2/np.cos(np.pi/6),-1,6)
b1=b1-ax(C.cylinder(60,2.15,2.15,40).translate([0,0,-30]))
b2=b2-ax(C.cylinder(60,2.15,2.15,40).translate([0,0,-30])+C.cylinder(12,3.75,3.75,48).translate([0,0,-30.4])+hexa(7.2,12).translate([0,0,18.4]))
vb=ax(C.cylinder(40,2,2,40).translate([0,0,-18.4])+C.cylinder(4,3.5,3.5,48).translate([0,0,-22.4])-hexa(3,2.2).translate([0,0,-22.5])+(hexa(7,3.2)-C.cylinder(9,1.9,1.9,32).translate([0,0,-3])).translate([0,0,18.4]))

# 4. wire channel through the joint, and motor passages for the 5264 plug (9.9 x 3.9)
CAN=box(-292,-179.9,-32.2,-25.9,-7,7)
b2=b2-CAN
bus=lambda x:(lambda q:((q[1]+q[4])/2,(q[2]+q[5])/2))((cab^box(x,x+.5,-26.4,2,-8,8)).bounding_box())
def passage(xs,mot):
    st=[]
    for x in xs:
        y,z=bus(x);st.append((x,y,z))
    st=[(xs[0]-np.sign(xs[-1]-xs[0])*16,-27.5,st[0][2])]+st+[(mot,st[-1][1],st[-1][2])]
    P_=[]
    for i,(x,y,z) in enumerate(st):
        a,b=st[max(i-1,0)],st[min(i+1,len(st)-1)];s=np.hypot(1,(b[1]-a[1])/(b[0]-a[0]+1e-9));g=(1.5 if i in(0,len(st)-1) else 0)
        P_.append((x,rect(y,z,7*s+g,12+g,2.2)))
    return loft(P_)
P1=passage(list(np.arange(-108,-52,7.)),-48.5);P2=passage(list(np.arange(-271,-328,-7.)),-330.8)
b1=b1-P1;b2=b2-P2

# 5. motor pockets: paper-thin films and torn edges removed
b1=b1-box(-49.35,16.1,-21,18.6,-15.15,15.15)-box(15.0,18.2,-27,9,-15.15,15.15)-box(8.7,20,-29.45,-20,-15.15,15.15)-HULL([box(-60,-44,33.4,45,-40,40),box(-60,-33,40.5,45,-40,40)])
b2=b2-box(-396.1,-330.75,-19.5,40,-15.1,15.1)-box(-400,-330.75,24.6,40,-30,30)      # J4 pocket opened at the back: the motor goes in from +Y
# 6. J3 flange: full pads under the four M3, thin nuts trapped by the motor, M3 x 6
pads=U([ryy(-33.5,-29.65,0,13).translate([x,0,z]) for x in(-12,12) for z in(-12,12)])
b1=b1+pads
ecrous=[];vis6=[]
for x in(-12,12):
    for z in(-12,12):
        n=hexa(5.5,1.8).rotate([-90,0,0]);t=lambda k,y:k.translate([x,y,z])
        b1=b1-t(hexa(5.7,4).rotate([-90,0,0]),-31.45)-t(ryy(-40,-28,0,3.3),0)
        ecrous.append(t(n-ryy(-1,3,0,2.9),-31.4));vis6.append((x,z))

# 7. covers: ear under the screw, two snap legs, ramp that hides the wires up to the drums
def lip(x,b):
    q=(cab^box(x,x+.3,-50,-26.5,-20,20)).bounding_box();zl,zh=q[2]-.75,q[5]+.75
    f=lambda a,c:(lambda s:-60 if s.is_empty() else s.bounding_box()[1])(b^box(x,x+.3,-60,-20,a,c))
    big=cab^box(x,x+.3,-50,-26.5,zh-3,zh);sm=cab^box(x,x+.3,-50,-26.5,zl,zl+2.2)
    return zl,zh,f(zl-1.2,zl-.4),f(zh+.4,zh+1.2),sm.bounding_box()[1],big.bounding_box()[1]
def rampe(xs,b,join):
    clip=(lambda x:max(x,-90.2)) if join>-200 else (lambda x:min(x,-292.2))
    st=[];sg=np.sign(xs[-1]-xs[0])
    for x in xs:
        zl,zh,yl,yh,sl,sb=lip(clip(x),b);t=cos(abs(x-join)/16);e=1.6*(1-t)   # sunk flush at the join, resting on the lips further out
        o=.25*(1-t);yl,yh=min(yl,sl-.6)+e,min(yh,sb-.6)+e;m=1.6
        st.append((x,[(yl,zl-1.3),(yh,zh+1.3),(yh-m,zh+1.3-o*0),(yl-m,zl-1.3)]))
    return loft(st)
R1=rampe(list(np.arange(-94,-47.9,2.)),b1,-90.5);R2=rampe(list(np.arange(-288,-337.1,-2.)),b2,-291.5)
sym=b1.mirror((0,0,1));full1=b1+(box(-180,-164,-36,-25.9,9.1,19)^sym);full2=b2
OR=lambda x,e:box(x-4.75-e,x+4.75+e,-36,-29.6+e,8.9-e,15.2+e)
c1,c2=[c for c in sorted(cv.decompose(),key=lambda k:-k.bounding_box()[0])]
PONT=lambda x:box(x-4.75,x+4.75,-33.1,-31.95,7.5,9.8)
def alleger(c):return c-(c.translate([0,1.6,0])^c^box(-272 if c is c2 else -164,-196 if c is c2 else -133,-40,-20,-6.4,6.4))
def pattes(x0,x1):
    k=[]
    for s in(1,-1):
        leg=box(x0,x1,-32.4,-25.4,7.7,8.8)+prisme([(-28.2,8.75),(-26.9,9.25),(-25.4,8.75)],x0,x1);k.append(leg if s>0 else leg.mirror((0,0,1)))
    return U(k)
def fentes(x0,x1):
    s=box(x0-.4,x1+.4,-32,-25.1,6.9,9.15)+box(x0-.4,x1+.4,-28.5,-25.1,8.9,9.5);return s+s.mirror((0,0,1))
XE1,XE2=-172.9,-187.1;Z1=(-107,-97);Z2=(-285,-275)
c1n=alleger(c1)+(OR(XE1,0)^full1)+pattes(*Z1)+PONT(XE1);c2n=alleger(c2)+(OR(XE2,0)^full2)+pattes(*Z2)+PONT(XE2)
gr2=lambda k,e:k+U([k.translate(v) for v in((e,0,0),(-e,0,0),(0,e,0),(0,0,e),(0,0,-e))])
b1=full1-OR(XE1,.2)-fentes(*Z1)-gr2(R1,.15);b2=full2-OR(XE2,.2)-fentes(*Z2)-gr2(R2,.15)
wire=lambda k:k+U([k.translate(v) for v in((0,-.3,0),(0,0,.3),(0,0,-.3))])
c1n=(c1n+(R1-gr2(b1,.02)))-wire(cab^box(-125,-40,-60,-26.5,-20,20));c2n=(c2n+(R2-gr2(b2,.02)))-wire(cab^box(-345,-255,-60,-26.6,-20,20))
big=lambda k:max(k.decompose(),key=lambda q:q.volume())
c1n,c2n=big(c1n),big(c2n)
# M2 x 8, countersunk
vm2=[];ZV=11.4;YT=-31.95
for x in(XE1,XE2):
    s=C.cylinder(8,1,1,32)+C.cylinder(1.2,1.9,1.0,32);d=C.cylinder(8.3,.8,.8,24)
    pl=lambda k:k.rotate([-90,0,0]).translate([x,YT,ZV])
    hole=pl(C.cylinder(1.25,2.05,1.1,32)+C.cylinder(8,1.1,1.1,32)+C.cylinder(9,2.05,2.05,32).translate([0,0,-8.99]))
    vm2.append(pl(s-C.cylinder(.8,.6,.6,6).translate([0,0,-.1])))
    if x==XE1:c1n=c1n-hole;b1=b1-pl(d)
    else:c2n=c2n-hole;b2=b2-pl(d)
covers=c1n+c2n

# 8. screws of the drum: 3 M3 x 20 kept, 4 M3 x 6 with thin nuts, 2 M2 x 8
gard=[q for q in vt.decompose() if q.bounding_box()[1]<-50];court=[q for q in vt.decompose() if -36<q.bounding_box()[1]<-34]
v6=[q.trim_by_plane((0,-1,0),29.5) for q in court]
vtn=C.compose(gard+v6+ecrous+vm2) if hasattr(C,'compose') else U(gard+v6+ecrous+vm2)

# 9. clean: drop chips, keep one body
def propre(k,n):
    d=sorted(k.decompose(),key=lambda q:-q.volume());print(n,'morceaux',[(round(q.volume(),2),np.round(q.bounding_box(),1).tolist()) for q in d[1:]]);return d[0]
b1,b2=propre(b1,'bras').simplify(.015),propre(b2,'bras_2').simplify(.015)
save(b1,OUT/'bras.stl.txt');save(b2,OUT/'bras_2.stl.txt');save(covers,OUT/'couvercles_bras.stl.txt');save(vb,OUT/'vis_bras.stl.txt');save(vtn,OUT/'vis_tambours_bras.stl.txt')

# 10. wires: the 2 mm cut at x=-131 closed
for f in('usb','puissance','bus'):
    k=outils.solid(P,'cables_bras_'+f);a=(k^box(-133.5,-133.4,-31,-26.5,-20,20)).decompose();b=(k^box(-128.6,-128.5,-31,-26.5,-20,20)).decompose()
    z=lambda q:q.bounding_box()[2];a,b=sorted(a,key=z),sorted(b,key=z);assert len(a)==len(b)
    save(k+U([HULL([p,q]) for p,q in zip(a,b)]),OUT/f'cables_bras_{f}.stl.txt')
def fiche(n,*r):
    t=(P/f'{n}.part.txt').read_text()
    for a,b in r:
        t,c=re.subn(a,b,t);assert c==1,(n,a)
    (OUT/f'{n}.part.txt').write_text(t)
MASS=json.loads((Path(HERE)/'masses.json').read_text()) if (Path(HERE)/'masses.json').exists() else {}
for n in('bras','bras_2','couvercles_bras'):
    if n in MASS:fiche(n,(r'mass [\d.]+ g',f'mass {MASS[n]} g'),*([('Une languette et une M2 chacun','Deux clips et une M2 × 8 chacun, rampe jusqu’au tambour')] if n[0]=='c' else []))
fiche('vis_bras',('Une M4 et son écrou','Une M4 × 40 et son écrou'))
fiche('vis_tambours_bras',('// M3 et M2, masse estimée','// 3 M3 × 20, 4 M3 × 6 fraisées et leurs écrous minces, 2 M2 × 8, masse estimée'))
