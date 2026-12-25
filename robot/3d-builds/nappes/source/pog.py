"""J1 and J2 : one handle for the whole harness (two XT30(2+2) of crossed genders and the USB-C between them)."""
from ecrire import *
from scipy.interpolate import CubicSpline
F=json.load(open('fils_r.json'))
Q=lambda a,u,y:np.array([-(261+u)*np.cos(np.radians(a)),y,984+(261+u)*np.sin(np.radians(a))])
T=lambda p:np.array([p[2]-984,p[1],984-p[0]])
IT=lambda p:np.array([984-p[2],p[1],p[0]+984])
def ang(p):return np.degrees(np.arctan2(p[2]-984,-p[0]))
def spl(P,pas=2.):
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)];L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum();return CubicSpline(t,P)(np.linspace(0,t[-1],int(L/pas)))
def rayon(X):
    a=np.gradient(X,axis=0);b=np.gradient(a,axis=0);return (np.linalg.norm(a,axis=1)**3/np.linalg.norm(np.cross(a,b),axis=1))[2:-2].min()
def tube(P,r,n=12):
    P=np.array(P,float);out=[P[0]]
    for p in P[1:]:
        if np.linalg.norm(p-out[-1])>.4:out.append(p)
    P=np.array(out);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]
    u=np.cross(t[0],[0,0,1.]);u=u if np.linalg.norm(u)>.1 else np.cross(t[0],[0,1.,0]);u/=np.linalg.norm(u);R=[]
    for q,d in zip(P,t):
        u=u-d*(u@d);u/=np.linalg.norm(u);w=np.cross(d,u);R.append([q+r*(np.cos(a)*u+np.sin(a)*w) for a in np.arange(n)*2*np.pi/n])
    V=np.vstack([np.vstack(R),P[:1],P[-1:]]);m=len(P);f=[]
    for i in range(m-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n;f+=[[a,b,b+n],[a,b+n,a+n]]
    for j in range(n):f+=[[m*n,(j+1)%n,j],[m*n+1,(m-1)*n+j,(m-1)*n+(j+1)%n]]
    t=trimesh.Trimesh(V,f,process=False);return t if t.volume>0 else trimesh.Trimesh(V,np.array(f)[:,::-1],process=False)
def morceau_de(ms,P):
    P=np.array(P);return min(range(len(ms)),key=lambda i:np.linalg.norm(P-ms[i].vertices[:,None].mean(0),axis=1).min()+abs(np.ptp(ms[i].vertices,0)-np.ptp(P,0)).sum())
C0=2.;YU=-43.
def chemin(deb,fin):
    """smoothest wire from the J1 loop to the groove, straight through the handle, passing over the four power wires"""
    from scipy.optimize import least_squares
    s=lambda a,u,y:Q(a,u,y)
    droit=[s(a,C0,YU) for a in(-79.8,-76,-72.2)]
    def tr(v):
        v=v.reshape(-1,3);A=np.array([-87.,-83.8]);B=np.array([-68.5,-65,-61,-57])
        return list(deb)+[s(a+q[0],q[1],q[2]) for a,q in zip(A,v[:2])]+droit+[s(a+q[0],q[1],q[2]) for a,q in zip(B,v[2:])]+list(fin)
    def co(v):
        X=spl(tr(v));g=np.gradient(X,axis=0);h=np.gradient(g,axis=0);k=np.linalg.norm(np.cross(g,h),axis=1)/np.linalg.norm(g,axis=1)**3
        k=np.interp(np.linspace(0,1,240),np.linspace(0,1,len(k)),k);w=v.reshape(-1,3)
        yb=w[2:,2];lim=np.array([-46.,-49.5,-49.5,-46.])
        return np.r_[k*10+np.maximum(k-.045,0)*400,np.maximum(yb-lim,0),np.maximum(-51.3-w[:,2],0)*2,w[:,0]*.05]
    v0=np.array([[0,0,-29],[0,1,-40],[0,1.5,-47.5],[0,-3,-50.4],[0,-9,-50.6],[0,-13,-48]],float).ravel()
    r=least_squares(co,v0,max_nfev=60,diff_step=1e-3);return spl(tr(r.x))
if __name__=='__main__':
    for b,f,inv,uu in(('s2',lambda p:p,lambda p:p,'cables_s2_usb'),('s3',T,IT,'cables_s3_usb')):
        w=[x for x in F if x['n']==0 and x['body']==b and len(x['pts'])>50][0];old=np.array(w['pts']);loc=np.array([inv(p) for p in old]);A=np.array([ang(p) for p in loc])
        keep=old[A>-46];dep=old[0]
        fin=loc[(A>-46)][0];deb=loc[:3]
        X=np.array([f(p) for p in chemin(deb,loc[A>-52][::4][:4])])
        new=np.vstack([X,old[len(loc)-len(loc[A>-52])+13:]]);kk=np.linalg.norm(np.cross(np.gradient(X,axis=0),np.gradient(np.gradient(X,axis=0),axis=0)),axis=1)/np.linalg.norm(np.gradient(X,axis=0),axis=1)**3;print([ (round(ang(inv(X[i]))),round(1/kk[i])) for i in range(0,len(X),6)]);print(b,'rayon mini USB',round(rayon(X),1),'long',round(np.linalg.norm(np.diff(new,axis=0),axis=1).sum()),'avant',round(np.linalg.norm(np.diff(old,axis=0),axis=1).sum()))
        m=load(LIVE,uu);ms=list(m.split(only_watertight=False));i=morceau_de(ms,old);print('  remplacé',ms[i].bounds.round().tolist(),'fil',old.min(0).round(),old.max(0).round())
        ms[i]=tube(new,2.);save(trimesh.util.concatenate(ms),N/f'{uu}.stl.txt');w['pts']=new.round(2).tolist()
    json.dump(F,open('fils_n.json','w'))
