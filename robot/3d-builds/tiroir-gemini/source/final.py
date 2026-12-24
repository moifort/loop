import s3
from s3 import *
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
import pickle,os
# enveloppe extérieure de S3 : section méridienne tournée autour de l'axe de l'arc (x=221 dans le repère caméra)
ang=9.
AB=A+B
sec=AB.translate([-221,0,0]).rotate([0,ang,0]).slice(0)      # plan (x,y)
pts=np.vstack([np.array(p) for p in sec.to_polygons()]);q=pts[(pts[:,0]<0)&(pts[:,0]>-330)]
h=m3.CrossSection.hull_points(q);print('section',np.round(h.bounds(),1))
prof=h.transform(np.array([[-1,0,0],[0,1,0]],float))      # rayon >0
def env_(off):
    k=(prof.offset(off,m3.JoinType.Round,2,32)).revolve(720)            # axe Z = axe de l'arc ; section y -> Z
    return k.transform(np.array([[1,0,0,221],[0,0,1,0],[0,1,0,0]],float))
E0=env_(0);print('volume S3 hors enveloppe',round((AB-env_(.15)).volume()))
tir=(tiroir^env_(-.3))
tir=max(tir.decompose(),key=lambda m:m.volume())
Gb=balaye(C)+enc+acces
fourr=((four(-11.2,20)+ext(m3.CrossSection.batch_hull([m3.CrossSection.circle(6.6,64).translate([0,ZV]),m3.CrossSection.square([22,1],True).translate([0,H1/2+2])]),-11.2,20))^E0)
gousset=box(-12.5,20,-22,22,15,46)-env_(-2.4-.0)                    # peau conservée
lump=(A^box(-12.5,20,-22,22,15.5,46))^env_(-2.45)
A2=(A-lump)+fourr
# le bord de l'encoche de la vis garde une peau : bossage plein jusqu'à x=1.5, ouvert devant
enc2=enc.translate([.15,0,0])
A2=A2-balaye(C)-enc2-acces-cylx(-9,1.6,0,ZV,5.6)
ep2=ext(stade(W1+.6,H1+.6),-11.2,-8.0)-ext(stade(W0+1.6,H0+.6),-12,-7)
for s in(-1,1):
    y0,y1=sorted((s*16.5,s*28.5));ep2=ep2-box(-40,0,y0-C,y1+C,-20,20)
A2=A2+ep2-box(-43,60,35,46,-6.6,6.6)+box(-36.5,-18.5,46.1,47.3,-9,9)
c=A2.decompose();print('s3_1 corps',[round(x.volume()) for x in c][:8]);A2=max(c,key=lambda m:m.volume())
B2=B-(fourr^box(-12,30,-60,60,-40,0)).minkowski_sum(m3.Manifold.cube([.5,.5,.5],True))
c=B2.decompose();print('s3_2 corps',[round(x.volume()) for x in c][:8]);B2=max(c,key=lambda m:m.volume())
# câble V01 : sortie de gorge -> boucle -> col de la prise
def tube(P,d):
    o=[m3.Manifold.sphere(d/2,16).translate(list(map(float,p))) for p in P]
    return U(*[m3.Manifold.batch_hull([a,b]) for a,b in zip(o,o[1:])])
def bez(P0,d0,P1,d1,a,b,extra=None):
    P0,P1,d0,d1=map(np.array,(P0,P1,d0,d1));t=np.linspace(0,1,121)[:,None]
    c=[P0,P0+d0*a,P1+d1*b,P1];return (1-t)**3*c[0]+3*(1-t)**2*t*c[1]+3*(1-t)*t*t*c[2]+t**3*c[3]
def mes(P):
    d=np.diff(P,axis=0);l=np.linalg.norm(d,axis=1);u=d/l[:,None];an=np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1));return l.sum(),((l[1:]+l[:-1])/2/np.maximum(an,1e-9)).min()
from scipy.spatial import cKDTree
# fils de la gorge écartés de 2,7 mm devant la prise
def w(z):
    s=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1))
    return np.minimum(s((24-z)/15),s((z+34)/24))
def ecarte(m):
    def g(v):
        v=np.array(v);k=(v[:,1]>42)&(v[:,0]>-36)&(v[:,0]<-15);v[:,1]+=2.7*w(v[:,2])*k;return v
    return m.refine_to_length(2.5).warp_batch(g)
usb0=L('cables_s3_usb');usb1=usb0-box(-60,0,-20,43.6,-8,50)-box(-30.6,-15,30,50,31,45)
usb1=U(*[c for c in usb1.decompose() if c.volume()>25])
usb,puis,bus=[ecarte(m) for m in(usb1,L('cables_s3_puissance'),L('cables_s3_bus'))]
print('usb',[(round(c.volume()),np.round(c.bounding_box()).tolist()) for c in usb.decompose()])
def pts_(m,d=1.):return np.array(m.refine_to_length(d).to_mesh().vert_properties)[:,:3]
loc=box(-95,40,-20,60,-45,46)
fixe=np.vstack([pts_(m^loc) for m in(A2,B2,puis,bus)]+[pts_(usb^box(-95,40,-20,60,-45,40))])
mobi=np.vstack([pts_(m) for m in(tir,cam,vis3)])
P0=np.array([-23.1,46.5,45.]);d0=np.array([-3.9,-1.9,-15.]);d0/=np.linalg.norm(d0)
def cour(v,PB):
    k=v.reshape(-1,3);Q=np.vstack([P0,k,PB]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    return CubicSpline(s,Q,bc_type=((1,d0),(1,np.array([1.,0,0]))))(np.linspace(0,s[-1],110))
def route(rec,W,Lg,Rm):
    PB=np.array([-42.+rec,41,0.]);kt=cKDTree(fixe);km=cKDTree(mobi+[rec,0,0]);pr=pts_(prise.translate([rec,0,0]));kp=cKDTree(pr)
    def f(v):
        P=cour(v,PB);l,r_=mes(P);d=kt.query(P[4:])[0];e=km.query(P)[0];h=kp.query(P[:-14])[0]
        return ((l-Lg)**2*.3 if Lg else l*.05)+max(0,Rm-r_)**2*4+30*(np.maximum(0,2.7-d)**2).sum()+30*(np.maximum(0,2.7-e)**2).sum()+30*(np.maximum(0,2.7-h)**2).sum()
    x=np.array(W,float).ravel()
    for _ in range(4):x=minimize(f,x,method='Powell',options=dict(maxiter=6,maxfev=1800)).x
    P=cour(x,PB);return P,kt.query(P[4:])[0].min(),km.query(P)[0].min(),f(x)
R0,a0,b0,c0=route(0,[(-26.5,38,30),(-42,30,27),(-60,33,15)],None,13.5);L0,r0=mes(R0)
R1,a1,b1,c1=route(45,[(-26.5,37,30),(-30,31,18),(-18,35,4)],L0,20.5);L1,r1=mes(R1)
print('rangé L=%.1f R=%.1f jeu fixe %.1f mobile %.1f coût %.1f xmin %.0f'%(L0,r0,a0,b0,c0,R0[:,0].min()));print('tiré L=%.1f R=%.1f jeu fixe %.1f mobile %.1f coût %.1f'%(L1,r1,a1,b1,c1))
cab=tube(R0[::2],4.);cab1=tube(R1[::2],4.)
pickle.dump({n:(np.array(m.to_mesh().vert_properties)[:,:3],np.array(m.to_mesh().tri_verts)) for n,m in dict(s3_1=A2,s3_2=B2,tiroir=tir,cam=cam,vitre=vitre,opt=opt,prise=prise,vis3=vis3,vis4=vis4,cab=cab,cab1=cab1,usb=usb,puissance=puis,bus=bus,old1=A,old2=B).items()},open('final.pkl','wb'))
p={'s3_1':A2,'s3_2':B2,'tiroir':tir,'camera_scene':cam,'prise':prise,'vis3':vis3,'vis4':vis4,'cab':cab,'usb':usb,'puissance':puis,'bus':bus}
COL.update(tiroir='#e0a030',prise='#555',cab='#a0f',vis3='#fff',vis4='#fff')
b=(-90,30,-50,60)
coupe(p,[('y',0,b),('y',22.5,b),('y',41,b),('y',48,b),('z',0,b),('z',14,b),('z',22,b),('z',-14,b),('x',-10,(-60,60,-50,60)),('x',0,(-60,60,-50,60))],'c2.png',700)
