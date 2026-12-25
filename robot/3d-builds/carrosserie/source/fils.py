"""Lower the battery lead and the trunk harness under the roof; the battery connector moves to the left side."""
from ecrire import *
def spl(P,pas=1.):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);d=np.linalg.norm(np.diff(P,axis=0),axis=1);t=np.r_[0,np.cumsum(d**.5)];return CubicSpline(t,P)(np.linspace(0,t[-1],int(d.sum()/pas)))
def tube(P,r,n=12):
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];u=np.cross(T[0],[0,0,1.]) if abs(T[0][2])<.9 else np.cross(T[0],[1.,0,0]);R=[];a=np.linspace(0,2*np.pi,n,endpoint=False)
    for p,t in zip(P,T):
        u=u-t*(u@t);u/=np.linalg.norm(u);v=np.cross(t,u);R.append(p+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v))
    V=np.vstack(R+[P[:1],P[-1:]]);F=[];m=len(P)
    for i in range(m-1):
        for j in range(n):A,B=i*n+j,i*n+(j+1)%n;F+=[(A,B,A+n),(B,B+n,A+n)]
    for j in range(n):F+=[(m*n,(j+1)%n,j),(m*n+1,(m-1)*n+j,(m-1)*n+(j+1)%n)]
    x=trimesh.Trimesh(V,F,process=False);x.invert() if x.volume<0 else None;return man(x)
def ray(P):
    a=np.gradient(P,axis=0);b=np.gradient(a,axis=0);return round(float(np.min((np.linalg.norm(a,axis=1)**3/np.maximum(np.linalg.norm(np.cross(a,b),axis=1),1e-9))[3:-3])),1)
def fil(P,d):q=spl(P);R.append(ray(q));return tube(q,d/2)
R=[];ep=-86.2
k=solid(N,'carte_mere_prises');L=[]
for c in k.decompose():
    b=[round(v) for v in c.bounding_box()]
    if b[0]==31 and b[5]==130:c=c.translate([-4,0,-22]);print('xt60',b)
    elif b[5]==128:c=c.translate([0,0,-8]);print('tronc',b)
    L.append(c)
save(U(L),N/'carte_mere_prises.stl.txt')
save(U([fil([(32.3+5.2*i,-90.7,119),(32.8+5.2*i,-90.2,123.5),(35+5.4*i,-86.5,128.6),(37.5+5.5*i,-79,131.6),(38+5.5*i,-60,131.2),(38+5.5*i,0,130.4),(38+5.5*i,55,130.4),(38+5.5*i,70,129.6),(37+5.5*i,79,125),(34+5.3*i,84,117),(32.4+5.2*i,85,110)],3.4) for i in(0,1)]),N/'faisceau_batterie_fils.stl.txt')
save(bx(27,43,ep-9,ep,108.3,120)+bx(27,43,77,93,84,111),N/'faisceau_batterie_prise.stl.txt');print('batterie, rayons',R);R.clear()
PX,PY=165,-72.5;za,zb=135.5,106.5;W_=[]
for i,x in enumerate((-6,-1.5,3,13,17.5,22)):
    zf=za if i<3 else zb;yf=PY+(-5,0,5)[i%3];zz=115.4+2.35*i;a=ep-4.5
    Pp=[(x,a,120),(x+.5,a+.4,125),(x+2.5,-86,130.4),(x+5,-80.5,132),(x+8,-75.2,130.6),(x+12.5,-73.8,max(zz+1,126)),(x+22,-73.7,zz+(.3 if i>3 else 1.5)),(62,-73.7,zz),(98,-73.5,zz)]
    Pp+=[(124,-73.4+1.3*(i%3-1),(zz+zf)/2+(0 if i<3 else 3)),(PX-22.9,yf,zf)]
    W_.append(fil(Pp,2.3))
save(U(W_[:2]+W_[3:5]),N/'nappe_tronc_fils.stl.txt');save(U([W_[2],W_[5]]),N/'nappe_tronc_donnees.stl.txt');save(U([bx(x,x+17,ep-9,ep,120.2,130) for x in(-10,9)]),N/'nappe_tronc_prises.stl.txt');print('tronc, rayons',R)
if (N/'usb_pied_cable.stl.txt').exists():pass
