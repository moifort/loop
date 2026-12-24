"""Cable drums of J3 and J4. Frame of the arm: J3 at 0, J4 at x=-380, fingers to -X, Y along the axes, plugs side -Y.
Same five wires as in the hand. J3: wall on the arm, hub on S3. J4: wall on the arm, hub on the forearm."""
import json,numpy as np,trimesh,manifold3d as m3,re,pickle,os,sys
from scipy.interpolate import splprep,splev
from scene34 import charge
from spire import tambour
FR='/Users/thibaut/Code/loop/robot/3d-builds/cablage/source/fils_r.json'
M=lambda t:m3.Manifold(m3.Mesh(np.asarray(t.vertices,'f4'),np.asarray(t.faces,'u4')))
U=lambda *l:m3.Manifold.batch_boolean(list(l),m3.OpType.Add)
bx=lambda x0,x1,y0,y1,z0,z1:m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def cy(y0,y1,r,x=0,z=0,n=128,r1=None):return m3.Manifold.cylinder(y1-y0,r,r if r1 is None else r1,n).rotate([-90,0,0]).translate([x,y0,z])
rot=lambda m,a:m.rotate([0,a,0])                     # +a about +Y
grand=lambda m:max(m.decompose(),key=lambda q:q.volume())
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'main.py')).read()
exec(_s[_s.index('def tube('):_s.index('def bobine(')]);exec(_s[_s.index('def bobine('):_s.index('# ----',_s.index('def bobine(')) if '# ----' in _s[_s.index('def bobine('):] else _s.index('FA=(')])
FILS=[('usb',2.8),('puissance',2.3),('puissance',2.3),('bus',1.1),('bus',1.1)];ZC=np.array([4.1,1.2,-1.45,-3.5,-4.95]);HP=9.95      # flat row of the five wires; height of the pile
def lisse(P,s=.01):
    P=np.array(P,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];k=np.r_[True,np.diff(l)>1e-3]
    tck,_=splprep(P[k].T,u=l[k],s=len(P)*s,k=3);P=np.array(splev(np.linspace(0,l[-1],int(l[-1]/1.2)),tck)).T
    d1=np.gradient(P,axis=0);d2=np.gradient(d1,axis=0);R=np.linalg.norm(d1,axis=1)**3/np.maximum(np.linalg.norm(np.cross(d1,d2),axis=1),1e-9);return P,R
def fils(nom,ri,ro,course,u,dep,haut,yf,entree,sortie,tf=270):
    """Local frame: outer body at -X, inner body at +X. haut: y of the top of the coil."""
    out=[];th,r,err,g=bobine(ri,ro,course,u,dep);te=np.degrees(th[-1]);pas=haut
    for k,(c,d) in enumerate(FILS):
        pos=pas-d/2;pas-=d+.05
        w=[np.array(entree(k,pos),float),np.c_[r*np.cos(th),np.full(len(th),pos),r*np.sin(th)]]
        rf=ri+[1.45,4.2,6.7,8.6,9.8][k];tt=(tf-te)%360;tt+=360*(tt<100);q=np.linspace(0,1,60)[1:];t2=np.radians(te+q*tt);h=np.clip(q*tt/110,0,1);h=h*h*(3-2*h);rr=ri+1.45+(rf-ri-1.45)*np.clip(q*1.6,0,1)
        w+=[np.c_[rr*np.cos(t2),pos+(yf-pos)*h,rr*np.sin(t2)],np.array(sortie(k,rf),float)]
        P,R=lisse(np.vstack(w));i=R[3:-3].argmin()+3;print(nom,c,'rayon mini %.1f (il faut %.1f)'%(R[i],3*d),'vers',P[i].round(),'OK' if R[i]>=3*d else 'NON','longueur %.0f'%np.linalg.norm(np.diff(P,axis=0),axis=1).sum());out.append((nom,c,d,P))
    print(nom,'fond de pile %.1f'%pas,'tours restants %.0f°'%tt,'écart %.1f'%err);return out
P0=charge();B={n:M(P0[n]) for n in('bras','bras_2','avant_bras','avant_bras_2','s3_1','s3_2','moteur_j3','moteur_j4','camera_scene','cadre_camera')}
OFF=[0,2.5,4.4,6.0,7.2]
def comble(m,x0,x1,pas=15,z=15,y=-10):
    """Fill the open gutters of the -Y side with the convex outline of each slice."""
    out=[]
    for x in np.arange(x0,x1,pas):
        s=m^bx(x,x+pas,-60,60,-60,60)
        if s.volume()>1:out.append(s.hull()^bx(x-.01,x+pas+.01,-60,y,-z,z))
    return U(m,*out)
# ================= J3
RI3,RO3,Y3=14.5,29.5,-35.6;FL3=Y3-HP;TU3=FL3-.8;YF3=TU3-1.6;FG3=TU3-3.2       # top of coil, floor, tunnel roof, tunnel centre, tunnel bottom
u3=80/192
def in3(k,pos):return [[-130,-28.3,ZC[k]],[-105,-28.3,ZC[k]],[-80,-29.0-.25*k,3+ZC[k]],[-60,(pos-29.5)/2-.6,4+.6*ZC[k]],[-45,pos+.6,3.0],[-36,pos,-1.5]]
DV=[4.1,1.5,-1.0,-2.9,-4.1]
TR={x['n']:np.array(x['pts'],float)*[-1,1,-1]+[0,0,1245] for x in json.load(open(FR)) if x['body']=='s3' and len(x['pts'])>100}
def out3(k,rf):
    n=[1,4,5,6,6][k];T=TR[n];T=T if T[0,0]<T[-1,0] else T[::-1];T=T[T[:,0]>(136 if k else 140)];i=np.arange(0,len(T),2);T=T[i]+([0,0,0] if k<3 else [0,.62 if k==3 else -.62,0])
    return np.vstack([[[14,YF3,-rf],[27,YF3,-rf+1.5],[42,YF3,-rf+4.5],[60,YF3,-rf+4.5],[76,YF3,-15.6+DV[k]],[95,-46.6,-5.6+DV[k]],[110,-46,3.4+DV[k]]],T])
c3=fils('j3',RI3,RO3,192,u3,200,Y3,YF3,in3,out3)
gT=lambda c,j=1.0:U(*[M(tube(P,d+j,12)) for _,_,d,P in c])
def gaine(c,cond,e=1.6):
    """Convex shell round the bundle, slice by slice."""
    Q=np.array([[P[np.abs(P[:,0]-x).argmin()] for _,_,_,P in c] for x in cond]);out=[]
    for a,b in zip(Q[:-1],Q[1:]):
        pts=[]
        for p in np.r_[a,b]:
            for i in np.linspace(0,2*np.pi,12,endpoint=False):pts.append(p+(1.9+e)*np.array([0,np.cos(i),np.sin(i)]))
        out.append(m3.Manifold.hull_points(np.array(pts)))
    return U(*out)
tir3=[(n,c,d,np.array([p for p in P if p[0]<-20])) for n,c,d,P in c3]
avant3=[(n,c,d,P[:next(i for i,p in enumerate(P) if p[0]>-26)]) for n,c,d,P in c3]
bras=comble(B['bras'],-197,-52);bras2=comble(B['bras_2'],-332,-197)
JOINT0=(B['bras']^B['bras_2']).volume()
bras=bras-(B['bras_2']^bx(-216,-178,-60,60,-60,60));bras2=bras2-(B['bras']^bx(-216,-178,-60,60,-60,60))
chic=lambda ro,fl:cy(fl-.95,fl+.1,ro+2.2)-cy(-70,0,ro-.4)      # the wall dips in a groove of the floor: no straight line of sight
mur3=cy(FL3-.5,-33.4,RO3+1.7)-cy(FL3-1,Y3,RO3)
g3=gaine(avant3,np.arange(-84,-25,4.))-cy(FL3-9,Y3,RO3)
bras=U(bras,mur3,g3)-B['moteur_j3']^m3.Manifold.cube([2000,2000,2000],True)
embase=cy(-35.45,-33.9,22)+cy(-37.3,-33.9,12.9)
for a in range(4):q=(17*np.cos(np.pi/4+a*np.pi/2),17*np.sin(np.pi/4+a*np.pi/2));embase-=cy(-60,0,1.6,*q)+cy(-35.5,-33.9,3.1,*q,n=48,r1=1.6)
bras=bras-cy(-60,-33.75,22.2)
# S3: cheek filled, then opened for the drum, the cap, the lock and the tunnel
joue3=B['s3_2']^bx(-60,86,-60,-41,-60,60)
s32=U(B['s3_2'],*[(joue3^bx(x,x+6,-60,-40,-60,60)).hull() for x in np.arange(-36,80,6.)])
balai=(bras^bx(-90,60,-60,-40.5,-60,60));balai=U(*[balai.translate([0,dy,0]) for dy in(-.5,0,.5)])
balai=U(balai,cy(FL3-.2,-40.5,RO3+2.2),chic(RO3,FL3));s32-=U(*[rot(balai,a) for a in np.arange(-82,114.1,1.5)])
s32=s32-cy(FL3,-30,RO3+2.3)-cy(FG3-.05,FL3+1,RI3+10.6)-cy(-60,FG3,31.2)
tun=bx(0,33,FG3,TU3,-26,-10);s32=s32-tun
prisme=lambda p,y0,y1:(lambda c:(c if c.area()>0 else m3.CrossSection([p[::-1]])))(m3.CrossSection([p])).extrude(y1-y0).transform(np.array([[1,0,0,0],[0,0,1,y0],[0,1,0,0]],float))
rond=lambda x,z,r,y0,y1:cy(y0,y1,r,x,z,n=64)
# the old slot through the cheek is filled, a closed channel takes its place, opened from the inside of the fork by a lid
FENTE=[(70,-7),(76,-2),(112,15),(121,24),(123.5,33),(120.5,48),(123.5,60),(133,67),(141.5,71),(157,49),(151,57),(136,46.5),(131.5,38),(133,15),(126,2.5),(110,-7.5),(86,-19),(76,-23),(70,-21)]
env=U(*[(B['s3_2']^bx(x,x+3,-60,-41,-60,60+(x-70)*.8)).hull() for x in np.arange(66,159,3.)])
s32=U(s32,(prisme(FENTE,-56.5,-53)^env),(prisme(FENTE,-56.5,-41)^env^bx(60,113,-60,-42,-60,60)))-B['s3_1']
CAN=[(32,-20.8),(78,-20.8),(97,-11),(116,-1),(116,9.5),(95,-.5),(78,-9.5),(60,-7.8),(32,-7.8)]
COUV=[(31.8,-22.3),(79,-22.3),(98,-12.6),(112.4,-5),(112.4,9.6),(94.4,1),(77.4,-8),(60,-6.3),(31.8,-6.3)]
OR=[(62,-3.6),(101,-15.2)]                       # ears of the lid, one M2 each
LY=-42.1
s32=s32-prisme(CAN,FG3,-38)-prisme(COUV,LY-1.4,-38)
for q in OR:s32=s32-rond(*q,4.2,LY-1.4,-38)-rond(*q,.8,LY-6.5,-38)
couv3=prisme(m3.CrossSection([COUV]).offset(-.2,m3.JoinType.Miter).to_polygons()[0],LY-1.3,LY)
for q in OR:couv3=couv3+rond(*q,4,LY-1.3,LY)
for q in OR:couv3=couv3-rond(*q,1.1,-60,-30)-m3.Manifold.cylinder(1.21,1.05,2.0,40).rotate([-90,0,0]).translate([q[0],LY-1.2,q[1]])
VISP=[]
VERROU=cy(-55.8,-52.2,24)
for i in range(24):
    a=np.radians(15*i);VERROU-=bx(20.9,27,-60,-50,-1.6,1.6).rotate([0,-15*i,0])
fente=[m3.Manifold.hull_points(np.array([[r*np.cos(np.radians(t)),y,r*np.sin(np.radians(t))] for t in(a,a+8.4) for r in(13.4,18.2) for y in(-60,-50)])) for a in np.arange(91,299,8.)]          # the stop stays in the slot from -80 to 112 deg
pivot=cy(-53,-37.35,7.95)+VERROU-U(*fente)
for a in(0,120,240):
    q=(5*np.cos(np.radians(a)),5*np.sin(np.radians(a)));pivot-=cy(-60,-30,1.7,*q)+cy(-60,-52.6,3.0,*q);embase-=cy(-60,0,1.25,*q)
capot3=cy(-51.9,FG3,31)+cy(FG3-.1,-37.6,RI3-.1)-cy(-60,-30,8.6)-cy(-60,-46.9,12.02)+cy(-55.4,-51.8,2,-15.8,0)
roulement=cy(-51.9,-46.9,12)-cy(-60,-30,8)
for a in(45,135,225,315):
    q=(27.9*np.cos(np.radians(a)),27.9*np.sin(np.radians(a)));trv=a!=315
    if trv:capot3=capot3-cy(-60,-30,1.7,*q)-cy(-51.95,-50.25,2.85,*q,n=48,r1=1.6);s32=s32-cy(-60,FL3+.6,2.0,*q)
# lock finger, one piece of steel: 8 x 6.8 guide, 3 x 3 nose; a stud in a slot of the cheek holds it and gives the grip
FY0,FY1=-55.3,-48.5
doigt3=bx(25.2,49.2,FY0,FY1,-4,4)+bx(21.2,26,-54.9,-51.9,-1.5,1.5)+cy(-60,-52,1.5,41,0)
s32=s32-bx(24.8,55.5,FY0-.15,FY1+.15,-4.15,4.15)-bx(39.3,46.7,-60,-54,-1.7,1.7);capot3=capot3-bx(24.8,33,-60,FY1+.15,-4.2,4.2)
ressort=m3.Manifold.cylinder(6,2.5,2.5,32).rotate([0,90,0]).translate([49.3,-51.9,0])
# ================= J4, worked in its own frame (half a turn about Y, J4 at 0)
loc=lambda m:m.translate([380,0,0]).rotate([0,180,0]);mon=lambda m:m.rotate([0,180,0]).translate([-380,0,0])
RI4,RO4,Y4=12.6,26.6,-27.2;FL4=Y4-HP;TU4=FL4-.8;YF4=TU4-1.6;FG4=TU4-3.2;EX4=FG4-1.6
u4=50/190
def in4(k,pos):return [*[[x,-28.3,-ZC[k]] for x in range(-248,-101,12)],[-100,-28.3,-ZC[k]],[-78,-28.0-.1*k,-1-.8*ZC[k]],[-58,(pos-28.3)/2,1-.4*ZC[k]],[-43,pos,2],[-33,pos,-1]]
def out4(k,rf):return [[12,YF4,-rf],[24,YF4,-rf+1.5],[40,YF4,-rf+5],[56,YF4+1.2,-rf+8],[76,-32.0,-6+0-(rf-14)*.9+4],[96,-25.6,ZC[k]*.95],*[[x,-24.4,ZC[k]] for x in range(114,250,9)]]
c4=fils('j4',RI4,RO4,190,u4,208,Y4,YF4,in4,out4)
b4=loc(bras2);f4=loc(B['avant_bras']);m4=loc(B['moteur_j4']);ARR=B['avant_bras_2']
f4=comble(f4,55,162,z=15,y=-12)
AV=M(trimesh.load_mesh('stl/avant.stl')).transform(np.array([[-1,0,0,-720],[0,1,0,0],[0,0,1,0]],float))
f4=f4-(loc(ARR)^bx(160,205,-60,60,-60,60))
av4=[(n,c,d,P[:next(i for i,p in enumerate(P) if p[0]>-24)]) for n,c,d,P in c4]
mur4=cy(FL4+.3,-24.5,RO4+1.7)-cy(FL4-1,Y4,RO4)
b4=U(b4,mur4,(gaine(av4,np.arange(-76,-23,4.))^bx(-99,0,FL4-.6,60,-60,60))-cy(FL4-9,Y4,RO4))
b4=b4-cy(-60,-20,11.7)-m4-cy(-60,FL4+.35,30.3)
joue=cy(EX4,FL4,29.6)+m3.Manifold.hull_points(np.array([[x,y,z*q] for q in(-1,1) for x,y,z in((6,EX4+.3,27),(6,FL4,28.5),(26,EX4+.6,26.6),(30,EX4+.8,25.6),(30,-33,24),(52,-37,16),(52,-31,16.5),(66,-32.6,15))]))
ar4=[(n,c,d,np.array([p for i,p in enumerate(P) if i>len(P)*.5 and 22<p[0]<104 and p[2]<14])) for n,c,d,P in c4]
g4=gaine([(n,c,d,P[next(i for i in range(len(P)-1,0,-1) if P[i][0]<22):]) for n,c,d,P in c4],np.arange(24,100,4.))
f4=U(f4,joue,g4)
f4=f4-cy(FL4,-20,RO4+2.1)
f4=f4-cy(FG4,FL4+.5,RI4+10.6)-bx(0,26,FG4,TU4,-24.4,-9)
zone4=lambda e:cy(-70,FG4,25+e)+bx(0,27.5+e,-70,FG4,-25-e,-8.5+e)
capot4=(joue^zone4(0))+cy(FG4-.1,-27.8,RI4-.1)-cy(-31.0,-20,11.3)
f4=f4-zone4(.2)
HOLE=7.4*np.sqrt(.5)
VIS=[]
for a in(-1,1):
    q=(a*HOLE,a*HOLE);capot4-=cy(-70,-33.0,3.1,*q)+cy(-40,-20,1.7,*q);VIS.append(('J4 capot',mon(cy(-34.65,-33,2.85,*q)+cy(-33,-28,1.5,*q)),mon(cy(-180,-34.7,2.25,*q))))
# wires, in the frame of the arm, J3 and J4 at 0
C4=[(n,c,d,np.c_[-380-P[:,0],P[:,1],-P[:,2]]) for n,c,d,P in c4]
cab={'j3':gT(c3,0),'j4':gT(C4,0)};gros=gT(c3),gT(C4)
bras2=mon(b4);avb=mon(f4);capot4=mon(capot4)
# side channel of the arm and of the forearm, closed by a lid
VISL=[]
def canal(ms,ref,x0,x1,yb,lang,zo):
    """Channel of 14 mm in the parts ms, its lid flush with the outline: a tongue at the end `lang`, one M2 x 6 near the other."""
    s_=1 if lang>(x0+x1)/2 else -1;xo=(x0 if s_>0 else x1)+s_*5.5;peau=[]
    for x in np.arange(x0-6,x1+6,4.):
        t=ref^bx(x,x+4.01,-60,60,-60,60)
        if t.volume()>1:h=t.hull();peau.append((h-h.translate([0,2,0]))^bx(-1000,1000,-60,-20,-30,30))
    peau=U(*peau);yo=lambda x,z:(ref^bx(x-2,x+2,-60,0,z-1.5,z+1.5)).bounding_box()[1]
    f=lambda e:bx(x0-1.5-e,x1+1.5+e,-60,-10,-9-e,9+e)+rond(xo,zo,3.8+e,-60,-10)
    xt=lang+s_*1.4;yt=yo(lang+s_*4,0);la=lambda e:bx(min(xt,xt+s_*5)-e,max(xt,xt+s_*5)+e,yt+.95-e,yt+2+e,-4-e,4+e)
    yv=yo(xo,zo)+.15;peau=peau^bx(-1000,1000,-60,max(yt,yv+1)+2.1,-30,30);L=(peau^f(0))+la(0)
    L=L-rond(xo,zo,1.1,-60,-10)-cy(yv,yv+1.2,2.0,xo,zo,n=40,r1=1.05)-cy(-60,yv+.01,2.0,xo,zo)
    vide=(bx(x0,x1,-60,yb,-7,7)+(peau+peau.translate([0,-2,0]))^f(.2))+la(.2)
    VISL.append(((cy(yv,yv+1.1,1.9,xo,zo,r1=1.0)+cy(yv,yv+6,1.0,xo,zo)),cy(-190,yv-.05,2.25,xo,zo)))
    L=grand(L);return [m-vide-rond(xo,zo,.8,-60,yv+6.5) for m in ms],L
YB=-25.9
AVB2=B['avant_bras_2']
ab2=U(comble(AVB2,-640,-546,z=15,y=-12)^bx(-618,-540,-60,60,-60,60),AVB2^bx(-618,-540,-60,60,-60,60),AV^bx(-900,-601,-60,60,-60,60))
_e=B['avant_bras']^bx(-990,0,-20,60,-60,60);ab2=ab2-(_e^bx(-582,-542,-60,60,-60,60));ab2=ab2-(avb^bx(-582,-542,-60,60,-60,60))
(bras,),lidA=canal([bras],B['bras']+B['bras_2'],-178.4,-92,YB,-92,13.2)
(bras2,),lidB=canal([bras2],B['bras']+B['bras_2'],-290,-181.6,YB,-290,13.2)
bras=bras-bx(-300,-92,-60,YB,-7,7);bras2=bras2-bx(-290,-92,-60,YB,-7,7)
(avb,),lidC=canal([avb],B['avant_bras']+AVB2,-543.4,-486,-22.4,-486,12.2)
REF2=AVB2^bx(-632,-540,-60,60,-60,60)
(ab2,),lidE=canal([ab2],REF2+AV+B['avant_bras'],-630,-546.6,-22.4,-630,12.2)
avb=avb-bx(-560,-486,-60,-22.4,-7,7);ab2=ab2-bx(-630,-535,-60,-22.4,-7,7)
# fold of J4: the forearm is relieved where the entry of the drum passes
bal4=(bras2^bx(-376,-290,-60,-30.5,-40,40));bal4=U(*[bal4.translate([0,dy,0]) for dy in(-.3,0,.5)]).translate([380,0,0])
avb-=U(*[rot(bal4,-a) for a in np.arange(-141.5,51.5,1.5)]).translate([-380,0,0])
for g in gros:bras-=g;bras2-=g;avb-=g;ab2-=g;s32-=g;capot3-=g;capot4-=g
lidA,lidB,lidC,lidE=[grand(q-gros[0]-gros[1]) for q in(lidA,lidB,lidC,lidE)]
# taps to the plugs of J3, J4 and J5: a 9 mm way from the floor of the channel to the back of each motor
PRI=dict(bras=[(-122,-26.5,0),(-108,-24,0),(-92,-17,0),(-72,-7,0),(-49.5,-2,0)],bras_2=[(-258,-26.5,0),(-272,-24,0),(-288,-17,0),(-308,-7,-1),(-331.5,-1,-2)],avant_bras_2=[(-600,-23.2,0),(-614,-20,0),(-632,-12,0),(-655,-3,0),(-684,0,0)])
def voie(P,rr):
    P,_=lisse(np.vstack([np.linspace(a,b,6)[:-1] for a,b in zip(P[:-1],P[1:])]+[np.array(P[-1:])]),.05);b=[m3.Manifold.sphere(rr,24).translate(list(p)) for p in P[::4]]+[m3.Manifold.sphere(rr,24).translate(list(P[-1]))]
    return P,U(*[m3.Manifold.batch_hull([a,c]) for a,c in zip(b[:-1],b[1:])])
VO={k:voie(p,4.5) for k,p in PRI.items()}
bras=bras-(VO['bras'][1]-bx(-300,0,-60,YB,-60,60));bras2=bras2-(VO['bras_2'][1]-bx(-400,0,-60,YB,-60,60));ab2=ab2-(VO['avant_bras_2'][1]-bx(-900,0,-60,-22.4,-60,60))
CT=[]
for k,(P,_) in VO.items():
    for j,(c,d) in enumerate((('puissance',1.8),('puissance',1.8),('bus',1.1))):CT.append((k,c,d,P+np.outer(np.ones(len(P)),[0,0,(-1.9,.1,1.7)[j]])))
couvA=lidA+lidB
bras,bras2,avb,ab2,s32,capot3,capot4,pivot,embase=[grand(q) for q in(bras,bras2,avb,ab2,s32,capot3,capot4,pivot,embase)]
D=dict(bras=bras,bras_2=bras2,avant_bras=avb,s3_2=s32,capot_j3=capot3,capot_j4=capot4,pivot_j3=pivot,embase_j3=embase,roulement_j3=roulement,doigt_verrou_j3=doigt3,couvercle_s3=couv3,couvercle_bras=couvA,couvercle_avant_bras=lidC+lidE,ressort_j3=ressort,moteur_j3=B['moteur_j3'],moteur_j4=B['moteur_j4'],s3_1=B['s3_1'],avant_bras_2=ab2,camera_scene=B['camera_scene'])
mesh=lambda m:(np.array(m.to_mesh().vert_properties)[:,:3],np.array(m.to_mesh().tri_verts))
G=dict(s3=('s3_2','capot_j3','roulement_j3','doigt_verrou_j3','ressort_j3','couvercle_s3','s3_1','camera_scene'),bras=('bras','bras_2','pivot_j3','embase_j3','couvercle_bras','moteur_j3','moteur_j4'),av=('avant_bras','avant_bras_2','capot_j4','couvercle_avant_bras'))
def pose(j3=0,j4=0):
    """Every part in the frame of S3."""
    a=lambda m:rot(m,j3);f=lambda m:a(rot(m.translate([380,0,0]),j4).translate([-380,0,0]))
    return {n:(D[n] if n in G['s3'] else a(D[n]) if n in G['bras'] else f(D[n])) for n in D}
IMPR=('bras','bras_2','avant_bras','avant_bras_2','doigt_verrou_j3','s3_2','capot_j3','capot_j4','couvercle_s3','couvercle_bras','couvercle_avant_bras','pivot_j3','embase_j3')
v=lambda a,b:round((a^b).volume(),1)
if __name__=='__main__':
    os.makedirs('stl34',exist_ok=True)
    for n in IMPR:
        t=trimesh.Trimesh(*mesh(D[n]));t.export(f'stl34/{n}.stl');q=D[n];print(f'{n:22} étanche {trimesh.load_mesh(f"stl34/{n}.stl").is_watertight} corps {len(q.decompose())} cm3 {q.volume()/1e3:.1f}',[round(x,1) for x in q.bounding_box()])
    print('avant : bras+bras_2',round(JOINT0,1),{n:round(B[n].volume()/1e3) for n in('bras','bras_2','avant_bras','s3_2')})
    pickle.dump(dict(D={n:mesh(m) for n,m in D.items()},B={n:mesh(m) for n,m in B.items()},VISL=[(mesh(a),mesh(b)) for a,b in VISL],c3=c3,C4=C4,CT=CT,G=G,**{k:globals()[k] for k in('RI3','RO3','Y3','FL3','RI4','RO4','Y4','FL4','FG3','FG4','YF3','YF4','OR','LY','FY0','FY1','IMPR','HP','ZC')}),open('etat34.pkl','wb'))
    pickle.dump(({n:mesh(m) for n,m in D.items()},[(a,c,d,P) for a,c,d,P in c3+C4]),open('bras34.pkl','wb'))
    L=list(D);print('chocs à 0',{(a,b):v(D[a],D[b]) for i,a in enumerate(L) for b in L[i+1:] if v(D[a],D[b])>.3})
    print('câbles',{(k,n):v(c,D[n]) for k,c in cab.items() for n in D if v(c,D[n])>.2})
