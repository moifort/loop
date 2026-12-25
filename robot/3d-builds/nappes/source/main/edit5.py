s=open('main_v4.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
i=s.index('def servo(');j=s.index('HX,HZ=')
s=s[:i]+'''# ST-3215 from the maker drawing and the SO-ARM100 model: the shaft is 10.2 mm from the end of the case (12.5 mm is from its middle)
def servo(axes=np.eye(3),at=(0,0,0),j=0.):
    """Case of the motor, grown by j. Output on +Y, plugs on -Y."""
    m=bx(-35.2-j,10.2+j,-14.4-j,14.4+j,-12.4-j,12.4+j)+bx(-35.2-j,-5.3+j,-15.2-j,15.2+j,-12.4-j,12.4+j)
    m+=bx(-34.8-j,-8.5+j,14,17+j,-7-j,7+j)+bx(-29.9-j,-16.7+j,-17-j,-14,-9.2-j,9.2+j)+bx(-15.2-j,-12.9+j,-19.4-j/2,-14,-8.8-j,8.8+j)+cy(-18.3,-14,3+j)+cy(14,18,4.5+j)
    return pose(m,axes,at)
pose=lambda m,axes=np.eye(3),at=(0,0,0):m.transform(np.c_[np.array(axes,float).T,np.array(at,float)])
HOLE=7*np.sqrt(.5)                               # M3 holes of the horns, on a 14 mm circle
def vis(d,tete,h,L,plat=False,n=40):
    """Screw along +Y, under the head at y=0, tip at y=L. plat: countersunk, top of the head at y=0."""
    if plat:return m3.Manifold.cylinder(h,tete,d/2,n).rotate([-90,0,0])+cy(0,L,d/2,n=n)
    return cy(-h,0,tete,n=n)+cy(0,L,d/2,n=n)
def trou(d,tete,h,L,plat=False,loin=60):
    """Its hole: clearance bore, room for the head and way of the screwdriver."""
    if plat:return m3.Manifold.cylinder(h+.1,tete+.15,d/2+.2,40).rotate([-90,0,0])+cy(-loin,.01,tete+.15)+cy(0,L+.5,d/2+.2)
    return cy(-loin,0,tete+.25)+cy(0,L+.5,d/2+.2)
'''+s[j:]
XM="XM"
r("HX,HZ=A.HINGE[0]+DX","SX=float(os.environ.get('SX',1));XM=34+SX        # the hand is drawn in its own frame, SX behind its real place\nHX,HZ=A.HINGE[0]+DX")
r("m6=servo([[0,-1,0],[1,0,0],[0,0,1]],(36,0,0))","R_6=[[0,-1,0],[1,0,0],[0,0,1]];m6=servo(R_6,(XM,0,0))")
r("horn7=cy(18.3,20.4,11,HX,HZ)+cy(-20.4,-18.3,11,HX,HZ)\nhorn6=cx(51.6,55.6,11);horn5=cy(-22,-18.3,11)+cy(18.3,19.4,11)","""def cornes(av=True,ar=True):
    m=m3.Manifold()
    if av:m+=cy(16.2,18.7,10)+cy(14.7,16.3,4.5)
    if ar:m+=cy(-18.3,-16.2,10)
    for a in(-1,1):
        for b in(-1,1):m-=cy(-30,30,1.5,a*HOLE,b*HOLE)
    return m
horn7=cornes().translate([HX,0,HZ]);horn6=pose(cornes(ar=False),R_6,(XM,0,0));horn5=cornes()""")
r("carter=A.box(70,1.2+DZ","carter=A.box(67,1.2+DZ")
i=s.index("vide7=bx(");j=s.index("# camera on a slide")
s=s[:i]+'''vide7=servo(at=(HX,0,HZ),j=jeu)
vide7=m3.Manifold.batch_boolean([vide7.translate([0,t,0]) for t in np.arange(0,42,2.)],m3.OpType.Add)
vide7+=cy(-19.5,-14,10.6,HX,HZ)+bx(HX-16.5,HX-8,-19.7,-14,HZ-9.4,HZ+9.4)
'''+s[j:]
r("moyeu=cx(55.7,61.3,RI)","moyeu=cx(XM+18.7-SX,61.3,RI)")
i=s.index("vis6=m3.Manifold()");j=s.index("paume=plein-vide7")
s=s[:i]+'''vis6=cx(50,64,3.0)                               # way to the middle screw of the horn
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
T6=poser('J6 main','M3x5 bombée',*SM3,[(a,-(XM+18.7+2.0),b) for a,b in C4],FX,(0,0,0)).translate([-SX,0,0])
T7=poser('J7 carter','M2x6 fraisée',2,1.9,1.2,6,[(x,-17.8,10.2) for x in(-32.8,-8.3)],np.eye(3),(HX,0,HZ),True)
'''+s[j:]
r("-poches[0]-poches[1]-fente6","-poches[0]-poches[1]-fente6-T7")
r("paume=paume+moyeu-vis6","paume=paume+moyeu-vis6-T6")
# --- latch
r("porte=porte-champ","""porte=porte-champ
# latch: a tongue beside the lens, hooked in the floor of the palm; its tip is lifted from the front
langue=bx(73.4,94.2,10.4,15.7,z0-9.0,z0-7.5)+bx(71.6,76,10.4,17,z0-9.0,z0-3)+bx(92.2,94.2,10.4,15.7,z0-9.0,z0-5.2)
cran=m3.Manifold.hull_points(np.array([[x,y,z] for x in(87.5,91.8) for y,z in((15.7,z0-8.9),(15.7,z0-10.2),(14.4,z0-10.2),(11.2,z0-8.9))]))
gache=bx(87.1,92.2,10.8,15.85,z0-10.6,z0-9)
paume=paume-gache;porte=porte-bx(76,96,10,16.5,z0-9.3,z0-2)""")
r("tiroir=(glis+porte)^plein","tiroir=((glis+porte)^plein)+langue+cran")
r("[a*0 for a in ()]","",0)
r("for q in(-1,1):doigt+=M(A.pebble(levier,q*18.5,q*22.4,2.4)).translate([DX,0,DZ])","""for q,y in((-1,18.3),(1,18.7)):doigt+=M(A.pebble(levier,q*y,q*22.4,2.4)).translate([DX,0,DZ])
doigt-=poser('J7 doigt','M3x5 bombée',*SM3,[(a,-20.7,b) for a,b in C4],RET,(HX,0,HZ))+poser('J7 palier','M3x5 bombée',*SM3,[(a,-20.3,a) for a in(-HOLE,HOLE)],np.eye(3),(HX,0,HZ))+cy(10,30,3.0,HX,HZ)""")
# --- wrist
r("(40,2.6,0,31.4,25.5,2.7),(48,.8,0,32.4,31.4,2.2),(51.5,0,0,32.8,32.8,2),(60.2,0,0,32.8,32.8,2),(61,0,0,32.2,32.2,2)","(40,2.6,0,31.4,25.5,2.7),(48+SX/2,.8,0,32.4,31.4,2.2),(51+SX,0,0,32.8,32.8,2),(60.2+SX,0,0,32.8,32.8,2),(61+SX,0,0,32.2,32.2,2)")
r(".buffer(14.5,32),19.5,26,2.4)",".buffer(14.5,32),18.7,26,2.4)")
r("Y0,Y1,YF=-18.6,-29.4,-32.0 ","Y0,Y1,YF=-19.4,-30.2,-32.8 ")
r("Y1-.4,-35.2,2.2)","Y1-.4,-36.0,2.2)")
r("(24,-23.8,0,11.4,26,4),(34,-21.7,0,13.3,26.5,4)","(24,-24.2,0,11.8,26,4),(34,-21.9,0,13.5,26.5,4)")
i=s.index("poignet=W+joueP");j=s.index("poignet=max(poignet.decompose(),key=lambda m:m.volume())\n# ---- end")
s=s[:i]+'''poignet=W+joueP+joueN
poignet=poignet-cy(Y1-.35,-15,R5+2.1)
vide6=servo(R_6,(XM,0,0),j=.3)                  # J6 slides in from +Y, as today
vide6=m3.Manifold.batch_boolean([vide6.translate([0,t,0]) for t in np.arange(0,52,2.)],m3.OpType.Add)
fond6=XM+17.3                                    # floor of the J6 drum, level with the plate of the motor
poignet=poignet-vide6-cx(fond6,63+SX,R6)-cx(XM+14,fond6+1,10.6)
T_J6=poser('J6 carter','M2x6 fraisée',2,1.9,1.2,6,[(-s_*0+8.3,-fond6,10.2*s_) for s_ in(-1,1)],FX,(0,0,0),True)
FXp=FX
poignet-=T_J6+poser('J5 sortie','M3x5 bombée',*SM3,[(a,-20.7,b) for a,b in C4],RET,(0,0,0))+cy(10,30,3.0)
# groove under the cheek, closed by a cap that carries the hub of the drum: the wrist goes on J5 without the hub
FG=YF-1.6
gorge5=cy(FG,FG+4.2,RI+9)+bx(0,24,FG,Y1-1.15,-21.6,-11)
zone=lambda e:cy(-60,FG,23.4+e)+bx(0,25.5+e,-60,FG,-22.6-e,-10-e*-1)
poignet=poignet-gorge5-zone(.2)
capot=(joueN^zone(0))+cy(FG-.5,-18.3,RI-.1)
capot=capot-poser('J5 capot','M3x5 bombée',*SM3,[(a,-20.3,a) for a in(-HOLE,HOLE)],np.eye(3),(0,0,0))
'''+s[j:]
r("fa=fa-bx(-33.1,13,-14.6,40,-12.8,12.8)-bx(-20,-5,-19,-14,-11,11)","""vide5=m3.Manifold.batch_boolean([servo(j=.35).translate([0,t,0]) for t in np.arange(0,42,2.)],m3.OpType.Add)
fa=fa-vide5""")
r("fa=fa+(mur+car)-bx(-33.1,13,-14.6,40,-12.8,12.8)-bx(-20,-5,-19,-14,-11,11)-cy(Y1-1,Y0-1.2,R5)-cy(-24,-14,11.6)","""fa=fa+(mur+car)-vide5-cy(Y1-1,Y0-1.2,R5)-cy(-24,-14,10.6)
fa=fa-poser('J5 carter','M2x8 fraisée',2,1.9,1.2,8,[(-8.3,Y0-1.2,10.2*s_) for s_ in(-1,1)],np.eye(3),(0,0,0),True)""")
# --- cables of J6 in the hand frame
r("[[24,yf+.2,-9-e],[34,yf+1.6,2-.6*e]]","[[24-SX,yf+.2,-9-e],[34-SX/2,yf+1.6,2-.6*e]]")
i=s.index("for a,t in larges:");j=s.index("mesh=lambda m")
s=s[:i]+'''cables=[(a,c,(t.apply_translation([SX,0,0]) and t) or t) if a=='j6' else (a,c,t) for a,c,t in cables]
gros=[(a,M(t)) for a,t in larges]
paume,tiroir,doigt,camera,m7,horn7=[m.translate([SX,0,0]) for m in(paume,tiroir,doigt,camera,m7,horn7)]
VIS={k:[(n,a.translate([SX,0,0]),b.translate([SX,0,0])) if k.startswith('J7') else (n,a,b) for n,a,b in v] for k,v in VIS.items()}
HX+=SX;PRISE=PRISE+[SX,0,0];L0=L0+[SX,0,0]
for a,t in gros:                                # clearance of 0.5 mm all round every wire
    if a=='j6':
        t=t.translate([SX,0,0]);paume-=t;tiroir-=t;poignet-=t
    else:avant-=t;poignet-=t;capot-=t
U=M(tube(np.array([[65.2+SX,y_,-2.8+k_*0] for y_ in(12.5,14,15.5)]),5));tiroir-=U
paume,tiroir,poignet,avant,capot=[max(q.decompose(),key=lambda m:m.volume()) for q in(paume,tiroir,poignet,avant,capot)]
D=dict(paume=paume,tiroir=tiroir,doigt=doigt,poignet=poignet,avant=avant,capot=capot,camera=camera,m7=m7,m6=m6,m5=m5,horn5=horn5,horn6=horn6,horn7=horn7)
'''+s[j:]
s=s.replace("('paume','tiroir','doigt','poignet','avant')","('paume','tiroir','doigt','poignet','avant','capot')").replace("('paume','tiroir','poignet','avant','doigt')","('paume','tiroir','poignet','avant','doigt','capot')")
r("('avant','horn5')]","('avant','horn5'),('poignet','horn5'),('poignet','horn6'),('capot','horn5'),('capot','poignet'),('capot','avant'),('capot','m5'),('doigt','horn7'),('doigt','m7'),('paume','horn7'),('avant','m6'),('m5','m6')]")
r("(m7+cy(-20.4,-18.3,11,HX,HZ))","m7")
r("main=poignet+paume+tiroir+doigt+m6","main=poignet+paume+tiroir+doigt+m6+capot")
r("DX=12.5  ","DX=13.0  ")
r("-bx(71.7,80,-30,40,HZ-12.4-jeu-1.2,40)","-bx(70.9,80,-30,40,HZ-12.4-jeu-1.2,40)")
r("-bx(71.5,80,-30,40,HZ-12.4-jeu-1.4,40))","-bx(70.75,80,-30,40,HZ-12.4-jeu-1.4,40))")
r("porte=(bx(63.8,71.5,16.4","porte=(bx(63.8,70.75,16.4")
r("(bx(71.4,95,","(bx(70.7,95,")
r("+cy(FG-.5,-18.3,RI-.1)","+cy(FG-.5,-21,RI-.1)+cy(-21.1,-18.3,10)")
r("([v((tiroir+camera)","([v((tiroir-VERROU+camera)") if False else None
s=s.replace("paume=paume-gache;","VERROU=bx(76.2,97,10.3,15.9,z0-10.5,z0-5).translate([SX,0,0]);paume=paume-gache;")
r("v((tiroir+camera).translate","v((tiroir-VERROU+camera).translate")
open('main.py','w').write(s)
