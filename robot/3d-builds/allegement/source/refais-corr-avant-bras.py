"""refais.py : rebuilds the forearm parts from live/project into agents/avant-bras/project. Run: PYTHONPATH=W/w W/w/run.sh refais.py"""
import os,sys,re,shutil
os.environ.pop('PROJ',None)
from base import *
from scipy.interpolate import PchipInterpolator as PC
H=Path(__file__).resolve().parent;OUT=H/'project';OUT.mkdir(exist_ok=True)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
big=lambda k:max(k.decompose(),key=lambda q:q.volume())
def cy(y0,y1,r,x=0,z=0,n=128,r2=None):return m3.Manifold.cylinder(y1-y0,r,r if r2 is None else r2,n).rotate([-90,0,0]).translate([x,y0,z])
def hz(x,y,r,z0,z1,n=48):return m3.Manifold.cylinder(z1-z0,r,r,n).translate([x,y,z0])
def loft(st):
    """st : [(x, [(y,z)...])], same convex point count; quads between stations (ruled), returned as a solid"""
    n=len(st[0][1]);V=np.array([[x,y,z] for x,p in st for y,z in p],np.float32);F=[]
    for i in range(len(st)-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n;c,d=a+n,b+n;F+=[[a,b,d],[a,d,c]]
    for j in range(1,n-1):F+=[[0,j+1,j],[(len(st)-1)*n+k for k in(0,j,j+1)]]
    k=m3.Manifold(m3.Mesh(V,np.array(F,np.uint32)))
    if k.volume()<0:k=m3.Manifold(m3.Mesh(V,np.array(F,np.uint32)[:,::-1]))
    assert k.status()==m3.Error.NoError and k.volume()>0;return k
raw=lambda n:big(K(n))
av,av2,cap,cou=raw('avant_bras'),raw('avant_bras_2'),raw('capot_j4'),K('couvercles_avant_bras')
Q=T();cab=loc('cables_avant_bras',Q)

# 1. Slimmer section between the two joints: height 35, depth 46 (was 42 x 58). Untouched on the channel side (y < -20).
JX=-165.                                      # cut between the two pieces
ym=lambda x:33.6+(17.5-33.6)*sm(-60,-118,x) if x>-118 else 17.5+(18.2-17.5)*sm(-240,-296,x)
zh=lambda x:17.5+(16.4-17.5)*sm(-200,-296,x)
rc=lambda x:6+6*sm(-60,-110,x) if x>-118 else 12-3*sm(-240,-296,x)
def env(x):
    y1,z,r=ym(x),zh(x),rc(x);yk=-29+17*sm(-282,-296,x);a,b=-61,z+(yk+61)*1.2;p=[(a,-b),(yk,-z)];t=np.linspace(0,np.pi/2,13)
    p+=[(y1-r+r*np.sin(a),-z+r-r*np.cos(a)) for a in t]+[(y1-r+r*np.cos(a),z-r+r*np.sin(a)) for a in t];return p+[(yk,z),(a,b)]
E_=loft([(x,env(x)) for x in np.r_[-303.3,np.arange(-300,-46,3.),-46]])
slim=lambda k:(k^E_)+(k-boxm(-303.3,-46,-100,100,-100,100)-boxm(-306,-303,18.2,60,-60,60))

# 2. New tenon and M4 x 30, further from the outer skin
def ten(e,x1):
    s=lambda x,y0,y1,z:(x,[(y0-e,-z-e),(y1+e,-z-e),(y1+e,z+e),(y0-e,z+e)])
    return loft([s(JX+.5,-8.8,13.2,11.2),s(x1,-8.,12.4,10.4)])
MX,MY_=-182.,1.5
hexa=lambda af,z0,z1:m3.Manifold.cylinder(z1-z0,af/3**.5,af/3**.5,6).translate([MX,MY_,z0])
vis4=(hz(MX,MY_,3.5,-17.1,-13.1)-m3.Manifold.cylinder(2.2,3/3**.5,3/3**.5,6).translate([MX,MY_,-17.2]))+hz(MX,MY_,2,-13.2,16.9)+hexa(7,13.2,16.4)
hole=hz(MX,MY_,2.2,-30,30)
av=slim(av)-boxm(-200,JX,-9.6,30,-20,20)
av=av+ten(0,-199.)-hole
plug=boxm(-200.5,JX-.12,-9.7,22,-13,13)+hz(MX,6,5.4,-22,22)
av2=slim(av2+plug)-ten(.2,-199.4)-hole-hz(MX,MY_,4.1,-30,-13.1)-hexa(7.4,13.2,30)

# 3. Motor passage: 11.4 x 7.2 mm slot instead of a 9 mm bore, for the 9.9 x 3.9 mm 5264 plug
py=PC([-304,-295,-280,-260,-240,-222,-210],[-.8,-.8,-2.7,-9,-17.2,-22.4,-24.5]);X=np.arange(-304,-209.9,4.7)
def tube(r,dz,x0=-304,x1=-210):
    d=[];xs=[x for x in X if x0<=x<=x1]
    for a,b in zip(xs,xs[1:]):d.append(m3.Manifold.batch_hull([m3.Manifold.cylinder(.05,r,r,40).rotate([0,90,0]).translate([x,float(py(x)),s*dz]) for x in(a,b) for s in((-1,1) if dz else (0,))]))
    return U(d)
av2=av2+(tube(4.9,0)^boxm(-303.2,-200,-22.4,30,-20,20))
av2=av2-(tube(3.6,2.1)^boxm(-306,-200,-23,30,-20,20))-boxm(-242,-226,-23,-17.5,-5.7,5.7)

# 4. Channel tails: clean rectangular channel, rebate, snap-in lid up to J4 and J5
def bounds(xs):
    r=[]
    for x in xs:b=(cab^boxm(x-1,x+1,-60,-22 if x>-256 and x<-200 else -14,-40,40)).bounding_box();r.append((x,b[1],b[4],b[2],b[5]))
    return np.array(r)
class Tail:
    def __init__(s,xs,yo,wide):
        b=bounds(xs);s.xs=xs;L=np.array([min(l-2.1,-9) if wide(x) else l-2.1 for x,l in zip(xs,b[:,3])]);G=np.array([max(h+2.1,9) if wide(x) else h+2.1 for x,h in zip(xs,b[:,4])])
        f=lambda v,op:op(v,np.r_[v[0],(v[:-2]+2*v[1:-1]+v[2:])/4,v[-1]])
        for _ in range(3):L,G=f(L,np.minimum),f(G,np.maximum)
        s.lo,s.hi=PC(xs,L),PC(xs,G)
        s.yb=PC(xs,b[:,2]+.45);s.yo=yo;s.yt=PC(xs,b[:,1])
    def st(s,x0,x1):return np.unique(np.r_[x0,np.arange(np.ceil(x0/2)*2,x1,2.),x1])
    def lid(s,x0,x1,e=0,up=0,th=1.4):  # e = clearance, up = opens the cut outwards
        c=.5 if not e else 0
        return loft([(x,[(float(s.yo(x))-up,s.lo(x)-e+c),(float(s.yo(x))-up,s.hi(x)+e-c),(float(s.yo(x))+c,s.hi(x)+e),(float(s.yo(x))+th+e*.5,s.hi(x)+e),(float(s.yo(x))+th+e*.5,s.lo(x)-e),(float(s.yo(x))+c,s.lo(x)-e)]) for x in s.st(x0,x1)])
    def rail(s,x0,x1,d=6,f=.8):
        g=lambda x:1.75-.8*(1-sm(0,14,min(abs(x+111),abs(x+237))));R_=[]
        for x in s.st(x0,x1):
            w=g(x);R_+=[(x,[(float(s.yo(x)),s.lo(x)-w+.5),(float(s.yo(x)),s.hi(x)+w-.5),(float(s.yo(x))+.6,s.hi(x)+w),(float(s.yo(x))+d,s.hi(x)+w+f),(float(s.yo(x))+d,s.lo(x)-w-f),(float(s.yo(x))+.6,s.lo(x)-w)])]
        return loft(R_)
    def canal(s,x0,x1):
        return loft([(x,[(float(s.yo(x))-1,s.lo(x)+1.5),(float(s.yo(x))-1,s.hi(x)-1.5),(float(s.yb(x))-.8,s.hi(x)-1.5),(float(s.yb(x)),s.hi(x)-2.3),(float(s.yb(x)),s.lo(x)+2.3),(float(s.yb(x))-.8,s.lo(x)+1.5)]) for x in s.st(x0,x1)])
    def snap(s,x,e=0):  # 0.35 mm bead on both edges
        r=.6+e;L=6+4*e;o=[]
        for z,sg in((float(s.hi(x)),-1),(float(s.lo(x)),1)):
            sl=float((s.hi if sg<0 else s.lo).derivative()(x));a=np.degrees(np.arctan(sl))
            o.append(m3.Manifold.cylinder(L,r,r,24).translate([0,0,-L/2]).rotate([0,90,0]).rotate([0,-a,0]).translate([x,float(s.yo(x))+1.,z+sg*.25]))
        return U(o)
xa=np.arange(-114,-23.9,6.);A_=Tail(xa,PC([-116,-104,-96,-88,-76,-64,-52,-40,-28,-22],[-29.7,-29.7,-29.9,-31.9,-35.8,-39.2,-41.6,-42.8,-43.1,-43.1]),lambda x:x<-105)
A_.hi=PC(xa,np.maximum(9,A_.hi(xa)))
xb=np.r_[-316,-312,np.arange(-308,-231.9,6.)];xb=np.unique(xb);B_=Tail(xb,PC([-318,-312,-304,-292,-280,-270,-262,-252,-244,-236,-230],[-30,-29.8,-29.2,-28.8,-27.8,-27.1,-27.1,-27.7,-28.8,-29.6,-29.7]),lambda x:x>-246)
if '-v' in sys.argv:
    for t in(A_,B_):
        for x in t.xs:print(x,'dessus fil',round(float(t.yt(x)),1),'couvercle',round(float(t.yo(x)),1),'jeu',round(float(t.yt(x)-t.yo(x)-1.4),2),'z',round(float(t.lo(x)),1),round(float(t.hi(x)),1),'fond',round(float(t.yb(x)),1))
drum=cy(-37,-20.6,27.05,x=-340)
av=av+(A_.rail(-111,-29.6)-cy(-60,-20,28.6))
av=av-A_.canal(-111.6,-27)-A_.lid(-112.5,-27.4,.15,3)-A_.snap(-44,.12)-A_.snap(-84,.12)
av2=av2+(B_.rail(-309.5,-237)-drum)
av2=av2-(B_.canal(-313,-236.4)-(cy(-31,-19,27.3,x=-340)))-B_.lid(-316,-236.5,.15,3)-B_.snap(-256,.12)-B_.snap(-296,.12)

# 5. Lids: old straight plates, new tails, clean screw tabs (screw moved 1 mm towards the plate and 0.4 mm out)
SC=dict(A=-157.9,B=-172.1);SZ=11.2
def tab(x,e=0,up=0):return m3.Manifold.batch_hull([cy(-28.7-up,-26.8+e,3.2+e,x=x,z=SZ,n=48),boxm(x-3.2-e,x+3.2+e,-29.2-up,-27.75+e,8.,8.6)])
ca,cb=sorted(cou.decompose(),key=lambda k:-k.bounding_box()[0])
csk=lambda x:cy(-32,-20,1.15,x=x,z=SZ,n=32)+cy(-28.55,-27.4,2.05,x=x,z=SZ,n=32,r2=1.1)+cy(-32,-28.5,2.05,x=x,z=SZ,n=32)
def lid(old,t,x0,x1,xs,sn,o0,o1):
    k=(old^boxm(o0,o1,-40,-20,-9.05,9.05))-boxm(o0+2,o1-2,-28.25,-20,-6.8,6.8)+(t.lid(x0,x1)+U([t.snap(x) for x in sn]))
    return big(k+tab(xs)-csk(xs))
cA=lid(ca,A_,-111.,-27.95,SC['A'],(-44,-84),-164.9,-110.5)
cB=lid(cb,B_,-315.5,-237.5,SC['B'],(-256,-296),-238,-165.1)-cy(-37,-19,27.3,x=-340);cB=big(cB)
def seat(k,x):
    k=k+(m3.Manifold.batch_hull([cy(-26.75,-26.,3.6,x=x,z=SZ,n=48),cy(-22,-18,5.5,x=x,z=SZ-3,n=48)])^boxm(-300,-20,-40,0,7.2,30))
    k=k+boxm(x-4.6,x+4.6,-26.75,-20,7.2,12)
    # old torn pocket: back to the flank of the forearm
    k=k+loft([(x+d,[(-28.4,9.4),(-28.4,11.),(-22.4,16.6),(-20,16.6),(-20,9.4)]) for d in(-6.5,6.5)])
    return k-tab(x,.18,8)-cy(-32,-21.8,.85,x=x,z=SZ,n=32)
av=seat(av,SC['A']);av2=seat(av2,SC['B'])
key=av^boxm(-171.3,JX,-22.6,-16,-.5,9.3);av2=av2-U([key.translate([a,b,c]) for a in(-.15,0) for b in(-.12,.12) for c in(-.12,.12)])
m2=lambda x:cy(-28.5,-22.5,1.,x=x,z=SZ,n=48)+cy(-28.5,-27.45,1.9,x=x,z=SZ,n=48,r2=1.)

wide=lambda k:U([k.translate([a,b,c]) for a in(-.05,.05) for b in(0,.1) for c in(-.1,.1)])
av=av-wide(ca^boxm(-166,-110.5,-40,-20,-9.05,9.05));av2=av2-wide(cb^boxm(-238,-164,-40,-20,-9.05,9.05))
# floor of the J5 drum: fill the scratches left by the wire traces (floor back to 1.3 mm)
av2=av2+(cy(-20.6,-20.,26.9,x=-340)-cy(-25,-15,11,x=-340)-U([cy(-25,-15,3.2,x=-331.8,z=z) for z in(-10.1,10.1)]))


# 6. Drum of J4: ring made whole again, lid without the torn notch, longer screws in the horn
ring=cy(-42.8,-37.25,29.6)-cy(-43,-37,25.25)
av=av+(ring^boxm(23,30,-43,-37,-3,12))
av=av+((cy(-40.95,-37.25,25.4)-cy(-43,-37,23.25))^boxm(-26,-15,-43,-37,-16,8.3))
av=av+(boxm(-40,-23,-33.7,-32.7,-16,16)-cy(-40,-20,28.7))
wires=U([cab]+[cab.translate([a,b-.0,c]) for a,b,c in((0,-.3,0),(0,.3,0),(0,0,.3),(0,0,-.3))])
corner=boxm(-27.6,0,-43.05,-41.3,8.7,25)
cap=(cap+cy(-42.8,-41.3,25)+corner+(cy(-43.05,-42.8,25)^boxm(-26,0,-44,-42,8.7,25)))-wires
cap=big(cap-U([cy(-50,-32.8,3.1,x=s*5.23,z=s*5.23,n=48)+cy(-50,-20,1.7,x=s*5.23,z=s*5.23,n=48) for s in(1,-1)]))
m3s=lambda s:big(K('vis_tambours_avant_bras')^boxm(*sorted((s*1,s*10)),-36,-27.99,*sorted((s*1,s*10))))+cy(-29,-26.6,1.5,x=s*5.23,z=s*5.23,n=48)
vt=U([m3s(1),m3s(-1),m2(SC['A']),m2(SC['B'])])

# 7. Window in the plain fork leg (6.5 mm thick, no wire there): 8 mm ribs, 8 mm clear of the horn
av=av-m3.Manifold.batch_hull([hz(0,0,6.5,-20,20).rotate([90,0,0]).translate([x,30,z]) for x in(-39,-26) for z in(-2.5,2.5)])

P_=dict(avant_bras=av,avant_bras_2=av2,capot_j4=cap,couvercles_avant_bras=U([cA,cB]),vis_avant_bras=vis4,vis_tambours_avant_bras=vt)
if __name__=='__main__':
    for n,k in P_.items():
        k=k.simplify(.012);d=k.decompose();print(n,'morceaux',[round(q.volume(),1) for q in d],'genre',[q.genus() for q in d],'boite',bb(k),'triangles',k.num_tri(),'plein',round(k.volume()*1.27e-3,1),'g')
        if n in('avant_bras','avant_bras_2','capot_j4'):k=big(k)
        else:k=U([q for q in d if q.volume()>1])
        save(k,OUT/f'{n}.stl.txt')
    # sheets : mass and note only
    def fiche(n,masse,note):
        t=(P/f'{n}.part.txt').read_text();t=re.sub(r'mass [\d.]+ g',f'mass {masse} g',t,count=1);t=re.sub(r'  // .*\n',f'  // {note}\n',t,count=1);(OUT/f'{n}.part.txt').write_text(t)
    fiche('avant_bras',68.6,'Bambu Studio, PETG HF, 3 parois et 5 %. Section 46 × 35 mm, tenon 22 × 22 mm')
    fiche('avant_bras_2',71.4,'Bambu Studio, PETG HF, 3 parois et 5 %. Passage de J5 11,4 × 7,2 mm pour la prise 5264')
    fiche('capot_j4',7.9,'Moyeu de l’enroulement, deux M3 × 6 dans le palonnier. Le coin carré entraîne l’avant-bras')
    fiche('couvercles_avant_bras',8.5,'Une M2 et quatre crans chacun, du tambour J4 au tambour J5')
    fiche('vis_avant_bras',5.4,'Une M4 × 30 et son écrou serrent les deux moitiés, clé de 3 mm')
    fiche('vis_tambours_avant_bras',1.6,'Deux M3 × 6 et deux M2 × 6, masse estimée')
