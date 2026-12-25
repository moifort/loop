"""Hand built round the 32 x 32 UVC camera, cables wound inside J5 and J6. Hand frame: J5 at 0, X to the fingers, Z up."""
import sys,pickle,numpy as np,trimesh,manifold3d as m3
import os;sys.path.insert(0,os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')))
import nano_arm as A
from shapely import Point,box as rect,LineString
from spire import tambour
jeu=.35;DZ=6.;import os;DG=float(os.environ.get('DG',8));DX=13.0                                       # everything after J7 moves forward by this
M=lambda t:m3.Manifold(m3.Mesh(np.asarray(t.vertices,'f4'),np.asarray(t.faces,'u4')))
def bx(x0,x1,y0,y1,z0,z1):return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def cx(x0,x1,r,y=0,z=0,n=96):return m3.Manifold.cylinder(x1-x0,r,r,n).rotate([0,90,0]).translate([x0,y,z])
def cy(y0,y1,r,x=0,z=0,n=96):return m3.Manifold.cylinder(y1-y0,r,r,n).rotate([-90,0,0]).translate([x,y0,z])
S=lambda *st,step=2.0:M(A.sleek(*st,step=step))
# ST-3215 from the maker drawing and the SO-ARM100 model: the shaft is 10.2 mm from the end of the case (12.5 mm is from its middle)
def servo(axes=np.eye(3),at=(0,0,0),j=0.):
    """Case of the motor, grown by j. Output on +Y, plugs on -Y."""
    m=bx(-35.2-j,10.2+j,-14.4-j,14.4+j,-12.4-j,12.4+j)+bx(-35.2-j,-5.3+j,-15.2-j,15.2+j,-12.4-j,12.4+j)
    m+=bx(-34.8-j,-8.5+j,14,17+j,-7-j,7+j)+bx(-29.9-j,-16.7+j,-17-j,-14,-9.2-j,9.2+j)+bx(-15.2-j,-12.9+j,-19.4-j/2,-14,-8.8-j,8.8+j)+cy(-18.3,-14,3+j)+cy(14,18,4.5+j)
    return pose(m,axes,at)
def balai(v,axes=np.eye(3),at=(0,0,0),j=0.):
    """Way of the motor sliding along v (robot axes): exact sweep of each of its volumes."""
    m=[bx(-35.2-j,10.2+j,-14.4-j,14.4+j,-12.4-j,12.4+j),bx(-35.2-j,-5.3+j,-15.2-j,15.2+j,-12.4-j,12.4+j),bx(-34.8-j,-8.5+j,14,17+j,-7-j,7+j),bx(-29.9-j,-16.7+j,-17-j,-14,-9.2-j,9.2+j),bx(-15.2-j,-12.9+j,-19.4-j/2,-14,-8.8-j,8.8+j),cy(-18.3,-14,3+j),cy(14,18,4.5+j)]
    return m3.Manifold.batch_boolean([m3.Manifold.batch_hull([k,k.translate(list(v))]) for k in(pose(q,axes,at) for q in m)],m3.OpType.Add)
def exy(P,z0,z1):return poly(A.Polygon(P)).extrude(z1-z0).translate([0,0,z0])                       # outline X, Y
def poly(g):
    q=lambda o:m3.CrossSection([np.array(o.coords)[:-1]])
    f=lambda o:q(o) if q(o).area()>0 else m3.CrossSection([np.array(o.coords)[:-1][::-1]])
    r=f(g.exterior)
    for o in g.interiors:r-=f(o)
    return r
def pz(g,y0,y1):return m3.Manifold.batch_boolean([poly(q).extrude(y1-y0).rotate([90,0,0]).translate([0,y1,0]) for q in(g.geoms if hasattr(g,'geoms') else [g])],m3.OpType.Add)   # shapely X, Z
def rr(x0,x1,z0,z1,q=6):return rect(x0,z0,x1,z1).buffer(-q).buffer(q,16)
pose=lambda m,axes=np.eye(3),at=(0,0,0):m.transform(np.c_[np.array(axes,float).T,np.array(at,float)])
HOLE=7*np.sqrt(.5)                               # M3 holes of the horns, on a 14 mm circle
def vis(d,tete,h,L,plat=False,n=40):
    """Screw along +Y, under the head at y=0, tip at y=L. plat: countersunk, top of the head at y=0."""
    if plat:return m3.Manifold.cylinder(h,tete,d/2,n).rotate([-90,0,0])+cy(0,L,d/2,n=n)
    return cy(-h,0,tete,n=n)+cy(0,L,d/2,n=n)
LOIN=60
def trou(d,tete,h,L,plat=False):
    loin=LOIN
    """Its hole: clearance bore, room for the head and way of the screwdriver."""
    if plat:return m3.Manifold.cylinder(h+.1,tete+.15,d/2+.2,40).rotate([-90,0,0])+cy(-loin,.01,tete+.5)+cy(0,L+.5,d/2+.2)
    return cy(-loin,0,tete+.25)+cy(0,L+.5,d/2+.2)
SX=float(os.environ.get('SX',10));XM=34+SX        # the hand is drawn in its own frame, SX behind its real place
HX,HZ=A.HINGE[0]+DX,A.HINGE[2]+DZ                # J7 axis: 106, 15.5
L0=np.array([97.6,0,-7.0])                    # front glass of the lens
PRISE=np.array([A.GRASP_X+DX,0,-DG]);k_=DG/12
bas=lambda st:[(s[0],s[1],s[2]-DG,*s[3:]) for s in st]
R6,R5,RI=31.,27.,12.6
# ---- bought parts
m7=servo(at=(HX,0,HZ));R_6=[[0,-1,0],[1,0,0],[0,0,1]];m6=servo(R_6,(XM,0,0));m5=servo()
def cornes(av=True,ar=True):
    m=m3.Manifold()
    if av:m+=cy(16.2,18.7,10)+cy(14.7,16.3,4.5)
    if ar:m+=cy(-18.3,-16.2,10)
    for a in(-1,1):
        for b in(-1,1):m-=cy(-30,30,1.5,a*HOLE,b*HOLE)
    return m
horn7=cornes().translate([HX,0,HZ]);horn6=pose(cornes(ar=False),R_6,(XM,0,0));horn5=cornes()
z0=L0[2]
pcb=bx(72,73.6,-16,16,z0-16,z0+16)
for y in(-14,14):
    for z in(-14,14):pcb=pcb-cx(71,75,1.1,y,z0+z)
cam_piece=bx(73.6,79.6,-8,8,z0-8,z0+8)+cx(79.6,89,7,0,z0)+cx(89,97.6,8,0,z0)
prise_usb=bx(67.2,72,-5,5,z0+9.3,z0+14.3)
camera=pcb+cam_piece+prise_usb
# plug-in dock: receptacle on the palm, plug on the drawer; pulling the drawer unplugs the camera
DOCK_F=bx(64,65.6,-23,-2.9,-18,-4)+bx(65.6,68.9,-10.5,-2.9,-15.5,-6.5)
DOCK_M=bx(64.2,65.8,-2.4,12,-18,-4)+bx(65.8,68.9,-2.4,6,-15.5,-6.5)+bx(66.0,68.4,-8.6,-2.4,-15.1,-6.9)
DOCK_F-=DOCK_M+DOCK_M.translate([.08,0,.08])+DOCK_M.translate([-.08,0,-.08])
FILC=bx(66.2,69.5,9.5,11.5,-14,4)+bx(66.2,71,4,11.5,2.6,4.6)
# ---- palm
coque=S((61.2,0,0,31.2,31.2,2.1),(62,0,0,32,32,2.1),(63.8,0,0,32,32,2.1),(66.5,-1.0,-3.6,27.2,26.4,2.8),(70,-1.6,-6.6,24.6,21.2,4.2),(76,-2.2,-6.8,22.6,20.2,5),(82,-2.3,-6.6,22.0,19.6,4),(88,-2.3,-6.2,21.9,19.2,3.6),(95,-2.0,-6.0,21.4,19.0,3.6),step=1.2)
gaine=M(A.pebble(rect(63,-14,90.3,27.6).buffer(-5).buffer(5,16),0,-23.8,1.8))   # cover of the wires that climb to J7
carter=A.box(67.4,1.2+DZ,HX+13.2,30+DZ).buffer(-4.5).buffer(4.5,24)
carter=M(A.pebble(carter,0,17.8,1.6))+M(A.pebble(carter,0,-17.8,1.6))
carter+=M(A.pebble(rect(76.9,8,93.6,33).buffer(-2).buffer(2,12),0,-19.3,1.2))   # skin over the plugs of J7
carter+=M(A.pebble(rect(63.2,1.2+DZ,78,26).buffer(-4).buffer(4,24),-17,17.8,1.6))   # link from the lid of the drum to the box of J7
ft=bas(A.fixed_sections(True))
FIN=float(os.environ.get('FIN',1))              # 1: slender root, as deep as it is wide
g_=lambda a,b:a+(b-a)*FIN
rac=A.ease((86,0,-20,g_(17,13),5.6,3.2),(95,0,g_(-20.3-1.2*k_,-22),g_(14.5,7.6),g_(4.4,5.6),3),(104,0,g_(-18.7-3.2*k_,-20.6-1.2*k_),g_(12.5,6.6),g_(4.6,5.4),2.8),(111,0,g_(-14.6,-16)-6.6*k_,g_(10.6,6.6),g_(4.7,5.2),2.7),(118.5,0,-10.1-10*k_,g_(9.4,7.4),4.3,3),*[(q[0]+DX,*q[1:]) for q in bas(A.contact_sections(False))[:2]])
rac=rac[rac[:,0]<A.GRASP_X-10+DX]
fixe=M(A.loft(*rac,*[(s[0]+DX,*s[1:]) for s in ft]))
tetes=lambda L:A.LEVER.union(A.unary_union([Point(A.HINGE[0]+a*HOLE,A.HINGE[2]+b*HOLE).buffer(4.35,32) for a,b in L])).convex_hull;levP=tetes([(-1,-1),(1,1)]);levier=tetes([(-1,-1),(1,1),(1,-1),(-1,1)]);   # the heads stay inside the lever
poche=A.unary_union([A.rotate(levier,a,origin=(A.HINGE[0],A.HINGE[2])) for a in range(0,61,5)]).buffer(.8,32)
poches=[M(A.plate(poche,*sorted((s*17.8,s*34)))).translate([DX,0,DZ]) for s in(-1,1)]
large=m3.Manifold.hull_points(np.array([[96.5,y,z0+z] for y in(-8.6,8.6) for z in(-8.6,8.6)]+[[120,y,z] for y in(-47,47) for z in(z0-25,z0+18)]))
coque=(coque+(gaine-bx(80,99,-19.6,0,-20,HZ-12.4-jeu-1.2)))-large;plein=coque+carter+fixe
# room for J7, open on +Y as today; it slides out sideways
jeu=.35
vide7=balai((0,42,0),at=(HX,0,HZ),j=jeu)
vide7+=cy(-19.5,-14,10.6,HX,HZ)+bx(HX-16.5,HX-12.5,-19.7,-14,HZ-9.4,HZ+9.4)+bx(HX-16.5,HX-8.3,-19.7,-14,HZ-9.4,23.6)
# camera on a slide, in from +Y: board pinched on its edges by two grooves, lens channel ahead of it
fente=bx(63.6,76.4,-16.7,40,z0-16.6,z0+16.4)-bx(73.9,83,-30,40,HZ-12.4-jeu-1.2,40)
canal=bx(76.3,99,-9.2,40,z0-9.2,60)-bx(73,102,-30,40,HZ-12.4-jeu-1.2,40)
f=PRISE-L0;f=f/np.linalg.norm(f)
champ=m3.Manifold.hull_points(np.array([[97,y,z0+z] for y in(-8.6,8.6) for z in(-8.6,8.6)]+[[112,y,z] for y in(-28,28) for z in(-9.7-6*k_,7.0)]))
passage=bx(64.4,HX-14,-21.4,-16.8,-10,HZ+3.5)+bx(64.4,76.4,-21.4,-16.6,-10,9.4)+(cx(64.4,69,21.6)^bx(60,70,-40,6,-40,40))       # wires up to the plug of J7, along the inside of the -Y wall
# arc slot in the back plate, for the end of the coil
def arc(x0,x1,r0,r1,a0,a1):
    q=np.radians(np.linspace(a0,a1,40));P=np.r_[np.c_[r1*np.cos(q),r1*np.sin(q)],np.c_[r0*np.cos(q[::-1]),r0*np.sin(q[::-1])]]
    return m3.CrossSection([P]).extrude(x1-x0).transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
fente6=arc(60,64.5,RI,RI+3.4,245,392)
moyeu=cx(XM+18.7-SX,61.3,RI)                          # hub of the drum, screwed to the horn
vis6=cx(50,64,3.0)                               # way to the middle screw of the horn
AV,AR=m3.Manifold(),m3.Manifold()
VIS={}                                            # name -> list of (screw, driver path), every one in the final frame
def poser(nom,ref,d,tete,h,L,pts,axes,at,plat=False):
    """pts: (x, y, z) under the head in the frame of the motor; screws point to +Y of `axes`."""
    out=m3.Manifold()
    for p in pts:
        M_=lambda m:m.translate(list(p));f=lambda m:pose(m,axes,at)
        VIS.setdefault(nom,[]).append((ref,f(M_(vis(d,tete,h,L,plat))),f(M_(cy(-130,-h if not plat else -.05,2.25)))));out+=f(M_(trou(d,tete,h,L,plat)))
    return out
RET=np.diag([1.,-1.,-1.]);C4=[(a*HOLE,b*HOLE) for a in(-1,1) for b in(-1,1)]
FX=[[0,1,0],[-1,0,0],[0,0,1]]                    # screw driven towards -X: local +Y is -X
SM3=(3,2.85,1.65,5)                                # M3 x 5 button head
LOIN=36;T6=poser('J6 main','M3x5 bombée',*SM3,[(a,-(XM+18.7+2.0),b) for a,b in C4],FX,(0,0,0)).translate([-SX,0,0])
LOIN=60;T7=poser('J7 carter','M2x6 fraisée',2,1.9,1.2,6,[(x,-17.8,10.2) for x in(-32.8,-8.3)],np.eye(3),(HX,0,HZ),True)
paume=plein-vide7-fente-canal-champ-passage-poches[0]-poches[1]-fente6-T7
paume=paume-bx(63.75,69.3,-23.4,-2.5,-18.3,-3.7)-bx(90.3,98.2,-60,-18.5,11.4,23.6)-bx(HX-9,HX-4.3,-60,-14,11.4,15)
# windows of the box of J7: roof, brow, and floor where the heads of the four screws of J6 pass
fen=exy(np.array(rr(HX-28,HX+4,-11,11).exterior.coords)[:-1],HZ+8,60)
nez=poly(A.Polygon(np.array(LineString([(-1,HZ-2),(1,HZ-2)]).buffer(7,16).union(rect(-8,HZ-2,8,HZ+2)).union(A.Polygon([(-8,HZ+2),(8,HZ+2),(0,HZ+9.5)])).buffer(-1.5).buffer(1.5,12).exterior.coords)[:-1])).extrude(20).transform(np.array([[0,0,1,HX+8],[1,0,0,0],[0,1,0,0]],float))
sol=exy(np.array(rr(70,HX+2,-8.6,8.6,5).exterior.coords)[:-1],HZ-15,HZ-12.6)
paume=paume-fen-nez-sol
paume=paume+moyeu-vis6-T6
# lid of the side opening carrying the board
glis=(bx(63.8,76.2,-16.5,40,z0-16.45,z0+16.2)-bx(73.75,83,-30,40,HZ-12.4-jeu-1.4,40))
glis=glis-bx(60,72.1,-17,14.8,z0-15.0,z0+15.0)-bx(60,72.1,-20,13,z0-15,z0-8)-bx(73.5,74.6,-15,15,z0-15,z0+15)-bx(71.8,73.8,-20,16.3,z0-17,z0+16.2)-bx(73,83,-8.6,17,z0-8.6,z0+40)
glis=glis-bx(60,71.9,-30,16.3,z0+12,z0+20)   # no rear lip on the top rail: the wires pass there
porte=(bx(63.8,73.75,16.4,40,z0-16.4,z0+16.2)+(bx(73.7,98,16.4,40,z0-16.4,HZ-13.95)^bx(60,102,-30,40,-60,HZ-12.4-jeu-1.4)))-bx(76.3,99,0,40,HZ-13.95,60)-bx(76.3,102,0,40,-60,z0-9)
porte=porte-champ-champ.translate([0,0,.8])
prise=m3.Manifold.batch_hull([bx(77,82,18,18.6,-15,2),bx(77.4,79,23,23.6,-14,1)])      # ridge for the nail: the drawer is pulled by hand
# latch: a tongue beside the lens, hooked in the floor of the palm; its tip is lifted from the front
langue=bx(76.4,97.2,10.4,15.7,z0-9.0,z0-7.5)+bx(74.6,79,10.4,17,z0-9.0,z0-3)+bx(95.2,97.2,10.4,15.7,z0-9.0,z0-5.2)
cran=m3.Manifold.hull_points(np.array([[x,y,z] for x in(90.5,94.8) for y,z in((15.7,z0-8.9),(15.7,z0-10.2),(14.4,z0-10.2),(11.2,z0-8.9))]))
gache=bx(90.1,95.2,10.8,15.85,z0-10.6,z0-9)
VERROU=bx(79.2,100,10.3,15.9,z0-10.5,z0-5).translate([SX,0,0]);paume=paume-gache;porte=porte-bx(79,99,10,16.5,z0-9.3,z0-2)
tiroir=(((glis^plein)+(porte^coque))^bx(0,200,-60,27,-60,60))+prise+langue+cran-balai((0,44,0),at=(HX,0,HZ),j=.25)
paume=paume.decompose();paume=max(paume,key=lambda m:m.volume())
tiroir=max(tiroir.decompose(),key=lambda m:m.volume())
mont=lambda x:(DZ+DG)*float(np.clip((130-x)/14,0,1))-DG # the moving finger comes down from its raised axis to the same grip
toile=A.sleek(*[(x,0,z+mont(x),ry,rz+(mont(x)+DG)*.12,p) for x,z,ry,rz,p in((112.2,15.5,22,4.5,3.2),(114.4,15.4,20.6,5.2,2.9),(117,13.9,15.4,4.9,2.5),(120,12.2,10.8,4.4,2.5),(124,10,9.2,3.4,2.5),(129,8.5,8.4,2.6,2.6),(135,7.6,6.5,2,2.6))],step=1.5)
bout=A.loft(*bas(A.contact_sections(True)))
doigt=(M(toile)+M(bout)).translate([DX,0,0])
for q,y,l_ in((-1,18.3,levP),(1,18.7,levier)):doigt+=M(A.pebble(l_,q*y,q*22.4,2.4)).translate([DX,0,DZ])
doigt-=poser('J7 doigt','M3x5 bombée',*SM3,[(a,-20.7,b) for a,b in C4],RET,(HX,0,HZ))+poser('J7 palier','M3x5 bombée',*SM3,[(a,-20.3,a) for a in(-HOLE,HOLE)],np.eye(3),(HX,0,HZ))+cy(10,30,3.0,HX,HZ)
doigt-=exy([(HX+15,-23),(HX+25,-18.2),(HX+25,-23)],0,60)      # corner that touched S1, arm folded
# ---- wrist
W=S((21.6,8,0,25,14.6,5),(23.4,8,0,26,15.6,5),(30,8,0,26,15.8,5),(50,7,0,26.6,16.0,5),(55.5,5,0,28.4,17.6,4.4),(58,2.5,0,30.4,22,3.2),(59.3,.6,0,32.2,29.5,2.3),(60.2,0,0,32.8,32.8,2),(70.2,0,0,32.8,32.8,2),(71,0,0,32.2,32.2,2),step=.6)
W-=exy([(0,29),(45,29),(56,33.4),(56,60),(0,60)],-40,40)
joueP=M(A.pebble(LineString([(0,0),(30,0)]).buffer(14.5,32),18.7,23.4,1.6))
Y0,Y1,YF=-19.4,-30.2,-32.8                                 # drum of J5
joueN=M(A.pebble(LineString([(0,0),(10,0)]).buffer(28.4,48).intersection(rect(-30,-28.4,33,28.4)),Y1-.4,-36.0,2.2))+S((24,-24.2,-2,11.8,22,4),(34,-21.9,-1,14.1,17,5),(42,-17.3,0,17.6,14.7,6),(50,-13,0,20.3,14.8,6),(57,-10.4,0,22.7,15,6),(61,-10,0,22.9,15.2,6),step=1.2)
ext=W+joueP+joueN
poignet=ext-cy(Y1-.35,-15,R5+2.1)
fond6=XM+17.3                                    # floor of the J6 drum, level with the plate of the motor
poignet=poignet-balai((0,52,0),R_6,(XM,0,0),j=.3)-cx(fond6,63+SX,R6)-cx(XM+14,fond6+1,10.6)
T_J6=poser('J6 carter','M2x6 fraisée',2,1.9,1.2,6,[(8.3,-fond6,10.2*s_) for s_ in(-1,1)],FX,(0,0,0),True)
poignet-=T_J6+poser('J5 sortie','M3x5 bombée',*SM3,[(a,-20.7,b) for a,b in C4],RET,(0,0,0))+cy(10,30,3.0)
# windows above and below the case of J6
poignet-=exy(np.array(rr(27.8,51,-6,22).exterior.coords)[:-1],-40,40)
# way of the plug of J6: from the trench of the wires, along the case, to the back where the sockets are
poignet-=bx(30.8,36.4,-31.5,-10,-5.8,5.2)+bx(24.2,36.4,-13,-10,-5.8,5.2)+bx(24.2,30,-13,40,-9.5,9.5)
# groove under the cheek, closed by a cap that carries the hub of the drum: the wrist goes on J5 without the hub
FG=YF-1.6
gorge5=cy(FG,FG+4.2,RI+10.3)+bx(0,24,FG,Y1+.2,-22.2,-8.2)
# TRENCHEE
poignet=max(poignet.decompose(),key=lambda m:m.volume())
# ---- end of the forearm, J5 case and drum wall
F=trimesh.load_mesh('base/ab2.stl') if False else None
fa=M(A.forearm()).translate([-340,0,0])^bx(-120,40,-60,60,-60,60)
vide5=m3.Manifold.batch_boolean([servo(j=.35).translate([0,t,0]) for t in np.arange(0,42,2.)],m3.OpType.Add)
fa=fa-vide5
mur=cy(Y1,Y0,R5+1.7);car=S((-96,-13,0,3,7,2.5),(-82,-15,0,6,12,2.8),(-50,-19.6,0,8.8,17,4),(-24,-21,0,7.4,20.5,6),step=1.5)^bx(-98,-10,Y1,0,-40,40)
fa=fa+(mur+car)-vide5-cy(Y1-1,Y0-1.2,R5)-cy(-24,-14,10.6)
fa=fa-poser('J5 carter','M2x8 fraisée',2,1.9,1.2,8,[(-8.3,Y0-1.2,10.2*s_) for s_ in(-1,1)],np.eye(3),(0,0,0),True)

avant=max(fa.decompose(),key=lambda m:m.volume())
# ---- cables: coil half way through the travel
def tube(P,d,n=14):
    P=np.array(P,float);q=np.gradient(P,axis=0);q/=np.linalg.norm(q,axis=1)[:,None];ref=np.array([.3,.2,.93]);out=[]
    a=np.cross(q,ref);a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(q,a);t=np.linspace(0,2*np.pi,n,endpoint=False)
    V=np.vstack([p+d/2*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*v) for p,u,v in zip(P,a,b)]);k=len(P);Fc=[]
    for i in range(k-1):
        for j in range(n):
            x,y=i*n+j,i*n+(j+1)%n;Fc+=[[x,y,y+n],[x,y+n,x+n]]
    c0=len(V);V=np.vstack([V,P[0],P[-1]])
    for j in range(n):Fc+=[[c0,(j+1)%n,j],[c0+1,(k-1)*n+j,(k-1)*n+(j+1)%n]]
    m=trimesh.Trimesh(V,Fc,process=False)
    if m.volume<0:m.invert()
    return m
FILS=[('usb',2.8),('puissance',1.8),('puissance',1.8),('bus',1.1),('bus',1.1)]
def bobine(ri,ro,course,u,depart):
    """Centre line (angle, radius) of the coil, u from 0 loose to 1 tight, constant length."""
    d=tambour(ri,ro,2.9,course);N=d['tours_lache']+u*course/360
    a,b=ri+1.45,ro-1.45;t=np.linspace(0,1,260);best=None
    # free coil: evenly spread between wall and hub, bulged until its length is right
    for g in np.linspace(.12,8,400):
        r=b-(b-a)*t**g;L=np.trapezoid(np.hypot(np.gradient(r,t),r*2*np.pi*N),t)
        if best is None or abs(L-d['longueur'])<best[0]:best=(abs(L-d['longueur']),g,r,L)
    return np.radians(depart)+2*np.pi*N*t,best[2],best[0],best[1]
FA=(69,-3.5,80,-4,4)                          # way of the thin wires to the plug of J7
cables=[];larges=[];AXES=[]
for nom,(ri,ro,course,dep) in dict(j6=(RI,R6,320,196),j5=(RI,R5,190,212)).items():
    th,r,err,g=bobine(ri,ro,course,.5,dep);print(nom,'écart de longueur %.1f mm'%err,'forme %.2f'%g)
    pas=60.2 if nom=='j6' else Y0-1.6
    te=np.degrees(th[-1])
    for k,(c,d) in enumerate(FILS):
        pos=pas-d/2;pas-=d
        if nom=='j6':
            w=[np.c_[np.full(len(th),pos),r*np.cos(th),r*np.sin(th)]]
            rb=13.5;qq=np.linspace(0,np.pi/2,9);y0,zz=w[0][0,1],w[0][0,2]+.6     # quarter turn from the axis of the arm to the tangent of the drum
            zk=zz+rb+[3.0,2.6,.6,-1.2,-2.4][k]*0
            coude=np.c_[pos-rb+rb*np.sin(qq),np.full(9,y0-.6),zk-rb+rb*np.cos(qq)]
            yf=YF;e=[0,2.4,4.3,5.9,6.9][k]
            entree=np.vstack([[[24-SX,yf+.2,-9-e],[34-SX/2,yf+1.6,2-.6*e]],coude[:-1]])
            w.insert(0,entree)
            xf,rf,tf=[(67.6,22.6,206),(65.5,17.6,168),(65.5,19.6,166),(67.6,18.0,172),(67.6,19.6,170)][k]
            q=np.linspace(0,1,60)[1:];tour=te+q*(((tf-te)%360)+(0 if k else 0));haut=np.clip((q*((tf-te)%360)-(70-te)%360)/(88 if k else 105),0,1);haut=haut*haut*(3-2*haut)
            rr=14.05+(rf-14.05)*(np.clip((q-.45)/.4,0,1) if k else np.clip((q-.72)/.28,0,1)**1.3);t2=np.radians(tour)
            if k==0:print('usb te',te%360,tf)
            w.append(np.c_[pos+(xf-pos)*haut,rr*np.cos(t2),rr*np.sin(t2)])
            if k:w.append(np.array([[FA[0],-19.2+.3*(k%2),FA[1]+[0,0,2.2,4.0,5.4][k]],[FA[2],-19,FA[3]+[0,0,2.2,4,5.4][k]],[85,-18.8,FA[4]+[0,0,2.2,4,5.4][k]],[91,-18,13+[0,0,2.2,4,5.4][k]]]))
        else:
            w=[np.c_[r*np.cos(th),np.full(len(th),pos),r*np.sin(th)]]
            zc=[-4.1,-1.2,1.45,3.5,4.95][k];w.insert(0,np.array([[-91,-24.4,zc],[-84,-23.4,zc],[-72,-21.4-.35*k,.6*zc+1.5],[-60,-20.6-.75*k,.25*zc+4.5],[-48,max(pos,-25.4)+(3-.6*k),6],[-36,max(pos,-25.8),3],[-28,max(pos,-26.6),-3.5]]))
            rf=[14.05,16.5,18.4,20.0,21.0][k];q=np.linspace(0,1,50)[1:];tf=(270-te)%360;t2=np.radians(te+q*tf);h=np.clip(q*tf/110,0,1);h=h*h*(3-2*h);yf=YF
            rr=14.05+(rf-14.05)*np.clip(q*1.6,0,1)
            w.append(np.c_[rr*np.cos(t2),pos+(yf-pos)*h,rr*np.sin(t2)])
            w.append(np.array([[12,yf,-rf],[24,yf+.2,-9-(rf-14.05)]]))
        P=np.vstack(w);from scipy.interpolate import splprep,splev
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        keep=np.r_[True,np.diff(l)>1e-3];tck,_=splprep(P[keep].T,u=l[keep],s=len(P)*.01,k=3);n=int(l[-1]/1.2);P=np.array(splev(np.linspace(0,l[-1],n),tck)).T
        a_,b_,c_=[np.linalg.norm(P[x:len(P)-6+x]-P[y:len(P)-6+y],axis=1) for x,y in((3,0),(6,3),(6,0))];sp=(a_+b_+c_)/2;ar=np.sqrt(np.maximum(sp*(sp-a_)*(sp-b_)*(sp-c_),1e-12));R_=a_*b_*c_/(4*ar);im=R_.argmin()
        print('  ',nom,c,d,'rayon mini %.1f = %.1f d vers'%(R_[im],R_[im]/d),P[im+3].round())
        AXES.append((nom,c,d,P+[SX if nom=='j6' else 0,0,0],len(th)));cables.append((nom,c,tube(P,d)));larges.append((nom,tube(np.vstack([P[:-1:2],P[-1:]*1.5-P[-2:-1]*.5]),d+1.0,10)))
    print(nom,'fond de pile à %.1f'%pas)
cables=[(a,c,(t.apply_translation([SX,0,0]) and t) or t) if a=='j6' else (a,c,t) for a,c,t in cables]
gros=[(a,M(t)) for a,t in larges]
def bande(e,ferme,x0,x1):
    """Outline X, Z of the five wires outside the drum, grown by e."""
    g=A.unary_union([LineString([(p[0],p[2]) for p in P if 18<p[0]<71]).buffer(d/2+e) for a,c,d,P,k in TR]);return g.buffer(ferme).buffer(-ferme).intersection(rect(x0,-40,x1,40))
TR=[(a,c,d,P[:next(i for i in range(len(P)) if P[i,1]>-28)],k) for a,c,d,P,k in AXES if a=='j6']
XT=np.arange(-40,72,1.);loin_,pres=[],[]
for x in XT:
    if x<26:loin_.append(FG);pres.append(-30.1);continue
    q=[(p[1]-d/2,p[1]+d/2) for a,c,d,P,k in TR for p in P if abs(p[0]-x)<1.6] or [(-30.8,-29.2)]
    loin_.append(min(v[0] for v in q)-.25);pres.append(max(v[1] for v in q)+.5)
lis=lambda v,f:np.array([f(v[max(0,i-3):i+4]) for i in range(len(v))])
HAUT=np.convolve(np.pad(lis(np.array(loin_),min),2,'edge'),np.ones(5)/5,'valid');FOND=np.convolve(np.pad(lis(np.array(pres),max),2,'edge'),np.ones(5)/5,'valid')
HAUT=np.where(XT>61,-29.5,HAUT)
sous=lambda v:exy([(XT[0],-60)]+[(XT[-1],-60)]+list(zip(XT[::-1],v[::-1])),-50,50)       # everything further out than v(x)
tr=pz(bande(.7,5,18,71.5),-60,-20)^sous(FOND)
ez=(-11.4,-.2)                                 # notch of the cheek: the harness of the forearm enters the drum there, J5 at 0
lame=A.unary_union([bande(3.2,6,36,70.6).convex_hull,bande(3.2,6,18,42),rect(0,-22.6,25.5,-10),Point(0,0).buffer(23.4,64)]).buffer(9,32).buffer(-11,32).buffer(2,32).union(rect(-40,ez[0]+.2,-20,ez[1]-.2)).intersection(rect(-40,-40,70.6,40))      # one outline for the whole cap
fente5=bx(-40,-21,-60,Y1-.2,*ez)
bosses=lambda q:m3.Manifold.batch_boolean([m3.Manifold.sphere(q,24).translate([62,-32.0,z]) for z in(lambda b:(b[1]+.35,b[3]-.35))(lame.intersection(rect(61.5,-40,62.5,40)).bounds)],m3.OpType.Add)
poignet=poignet-gorge5-fente5-bosses(.9)-tr-(pz(lame.buffer(.2),-60,-20)^sous(HAUT))
languette=pz(lame,-60,-20)^sous(HAUT-.1)^(ext-cx(61,80,R6))^bx(-40,70.4,-60,0,-40,40)
capot=languette+cy(FG-.5,-21,RI-.1)+cy(-21.1,-18.3,10)+(bosses(.8)^cx(0,80,40)^bx(60,64,-32.7,-31.1,-40,40))
capot=capot-poser('J5 capot','M3x5 bombée',*SM3,[(a,-20.3,a) for a in(-HOLE,HOLE)],np.eye(3),(0,0,0))
poignet=max(poignet.decompose(),key=lambda m:m.volume())
paume,tiroir,doigt,camera,m7,horn7,DOCK_F,DOCK_M,FILC=[m.translate([SX,0,0]) for m in(paume,tiroir,doigt,camera,m7,horn7,DOCK_F,DOCK_M,FILC)]
VIS={k:[(n,a.translate([SX,0,0]),b.translate([SX,0,0])) if k.startswith('J7') else (n,a,b) for n,a,b in v] for k,v in VIS.items()}
fixe=fixe.translate([SX,0,0]);HX+=SX;PRISE=PRISE+[SX,0,0];L0=L0+[SX,0,0]
for a,t in gros:                                # clearance of 0.5 mm all round every wire
    if a=='j6':
        t=t.translate([SX,0,0]);t^=cx(71.3,200,60)-cx(0,73.7,RI);paume-=t;tiroir-=t
    else:avant-=t
U=M(tube(np.array([[65.2+SX,y_,-2.8] for y_ in(12.5,14,15.5)]),5));tiroir-=U
CR=A.unary_union([LineString([(p[1],p[2]) for p in P[k:] if 70.2<p[0]<75.2]).buffer(d/2+.7) for a,c,d,P,k in AXES if a=='j6']+[Point(0,0).buffer(RI+3.6,64).difference(Point(0,0).buffer(RI,64)).intersection(A.Polygon([(0,0),(9,20),(-30,20),(-30,3)]))]).buffer(6).buffer(-6).simplify(.05)
paume-=m3.Manifold.batch_boolean([poly(q).extrude(4.8).transform(np.array([[0,0,1,70.2],[1,0,0,0],[0,1,0,0]],float)) for q in(CR.geoms if hasattr(CR,'geoms') else [CR])],m3.OpType.Add)-cx(0,71.2,RI)
paume-=bx(68.2,71.15,-6,9,8.5,16)-cx(60,80,11.9)            # shallow relief of the hub where the wires turn out of the drum
paume,tiroir,poignet,avant,capot=[max(q.decompose(),key=lambda m:m.volume()) for q in(paume,tiroir,poignet,avant,capot)]
D=dict(paume=paume,tiroir=tiroir,doigt=doigt,poignet=poignet,avant=avant,capot=capot,camera=camera,m7=m7,m6=m6,m5=m5,horn5=horn5,horn6=horn6,horn7=horn7,dock_f=DOCK_F,dock_m=DOCK_M,filc=FILC)
mesh=lambda m:(np.array(m.to_mesh().vert_properties)[:,:3],np.array(m.to_mesh().tri_verts))
if __name__=='__main__':
    import os;os.makedirs('stl',exist_ok=True)
    for n in('paume','tiroir','doigt','poignet','avant','capot'):
        t=trimesh.Trimesh(*mesh(D[n]));t.export(f'stl/{n}.stl');print(n,'étanche',trimesh.load_mesh(f'stl/{n}.stl').is_watertight)
    pickle.dump(AXES,open('axes.pkl','wb'));pickle.dump(({k:mesh(m) for k,m in D.items()},[(a,b,np.array(t.vertices),np.array(t.faces)) for a,b,t in cables]),open('main.pkl','wb'))
    v=lambda a,b:round((a^b).volume(),1);rot=lambda m,a,c:m.translate([-c[0],0,-c[1]]).rotate([0,-a,0]).translate([c[0],0,c[1]])
    for n in('paume','tiroir','poignet','avant','doigt','capot'):
        q=D[n];b=q.bounding_box();print(f'{n:8} corps {len(q.decompose())} cm3 {q.volume()/1e3:.1f} surf cm2 {q.surface_area()/100:.0f}',[round(x,1) for x in b])
    print('fixes',{(a,b):v(D[a],D[b]) for a,b in[('paume','m7'),('paume','camera'),('tiroir','camera'),('tiroir','paume'),('tiroir','m7'),('camera','m7'),('poignet','m6'),('poignet','m5'),('paume','m6'),('paume','horn6'),('paume','poignet'),('avant','m5'),('avant','poignet'),('avant','horn5'),('poignet','horn5'),('poignet','horn6'),('capot','horn5'),('capot','poignet'),('capot','avant'),('capot','m5'),('doigt','horn7'),('doigt','m7'),('paume','horn7'),('avant','m6'),('m5','m6')]})
    print('sortie caméra',[v((tiroir-VERROU+camera).translate([0,t,0]),paume+m7+horn7) for t in(1,3,6,10,15,20,30,40)])
    print('sortie J7',[v(m7.translate([0,t,0]),paume+tiroir+camera) for t in(1,3,6,10,20,30)],'sortie J6',[v(m6.translate([0,t,0]),poignet) for t in(1,5,10,20,40)])
    print('J7 0..60',[v(rot(doigt,a,(HX,HZ)),paume+tiroir+camera+m7) for a in range(0,61,10)])
    print('J6 tour',[v((paume+tiroir).rotate([a,0,0]),poignet+m6) for a in range(-180,141,40)])
    P7=bx(91.3,96.6,-27.5,-19.5,12,23).translate([SX,0,0]);print('dock',{(a,b):v(D[a],D[b]) for a in('dock_f','dock_m','filc') for b in('paume','tiroir','camera','m7','poignet','horn6','dock_f','dock_m') if a!=b and v(D[a],D[b])>.05});print('sortie tiroir+male',[v((tiroir-VERROU+camera+DOCK_M+FILC).translate([0,t,0]),paume+m7+horn7+DOCK_F) for t in(1,3,6,10,15,20,30,40)]);print('prise J7 doigt',[v(rot(doigt,a,(HX,HZ)),P7) for a in range(0,61,20)],v(P7,paume))
    CB=sum((M(t) for a,b,t in cables if a=='j6'),m3.Manifold());print('SORTIE contre fils',[v((tiroir+camera+DOCK_M+FILC).translate([0,t,0]),CB) for t in(0,1,2,4,8,14,20,30,40)],'module seul',[v(camera.translate([0,t,0]),paume+m7) for t in(1,4,10,20)])
    main=poignet+paume+tiroir+doigt+m6+capot
    print('J5 ±95',[(a,v(main.rotate([0,a,0]),avant+m5)) for a in(-95,-80,-60,-30,0,30,60,80,95)])
    print('doigt fixe jusqu à x',round(paume.bounding_box()[3],1))
    cb={k:sum((M(t) for a,b,t in cables if a==k),m3.Manifold()) for k in('j5','j6')}
    for n_ in('paume','poignet','capot'):
        for k_2 in cb:
            q_=cb[k_2]^D[n_]
            if q_.volume()>.05:print('  choc fil',k_2,n_,[(round(g.volume(),2),[round(x,1) for x in g.bounding_box()]) for g in q_.decompose()][:5])
    print('câbles',{k:{n:v(cb[k],D[n]) for n in D if v(cb[k],D[n])>.2} for k in cb})
