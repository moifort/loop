import pickle,sys,numpy as np,manifold3d as m3,time
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
from concurrent.futures import ProcessPoolExecutor
D={n:m3.Manifold(m3.Mesh(v.astype('f4'),t.astype('u4'))) for n,(v,t) in pickle.load(open('final.pkl','rb')).items()}
bx=lambda a,b,c,d,e,f:m3.Manifold.cube([b-a,d-c,f-e]).translate([a,c,e])
P_=lambda m,d=1.2:np.array(m.refine_to_length(d).to_mesh().vert_properties)[:,:3]
loc=bx(-95,40,-20,60,-45,46)
fixe=np.vstack([P_(D[n]^loc) for n in('s3_1','s3_2','puissance','bus')]+[P_(D['usb']^bx(-95,40,-20,60,-45,40))])
mobi=np.vstack([P_(D[n]) for n in('tiroir','cam','vis3')]);pr=P_(D['prise'])
P0=np.array([-23.1,46.5,45.]);d0=np.array([-3.9,-1.9,-15.]);d0/=np.linalg.norm(d0)
def mes(P):
    d=np.diff(P,axis=0);l=np.linalg.norm(d,axis=1);u=d/l[:,None];an=np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1));return l.sum(),((l[1:]+l[:-1])/2/np.maximum(an,1e-9)).min()
def cour(v,PB,n=70):
    Q=np.vstack([P0,v.reshape(-1,3),PB]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    return CubicSpline(s,Q,bc_type=((1,d0),(1,np.array([1.,0,0]))))(np.linspace(0,s[-1],n))
def job(a):
    rec,Lg,Rm,seed=a;rng=np.random.default_rng(seed);PB=np.array([-42.+rec,41,0.]);kt=cKDTree(fixe);km=cKDTree(np.vstack([mobi,pr[pr[:,0]>-41]])+[rec,0,0])
    W=[(-26.5,38,30),(-42,30,27),(-60,33,15)] if rec==0 else [(-27,35,30),(-34,28,16),(-20,33,3)]
    x=np.array(W,float).ravel()+rng.normal(0,4,9)*(seed>0)
    def f(v,full=False):
        P=cour(v,PB);l,r=mes(P);d=kt.query(P[4:])[0];e=km.query(P[:-4])[0]
        c=(l-Lg)**2*.5+max(0,Rm-r)**2*6+30*(np.maximum(0,2.6-d)**2).sum()+30*(np.maximum(0,2.6-e)**2).sum()
        return (round(c,1),round(l,1),round(r,1),round(d.min(),1),round(e.min(),1)) if full else c
    t=time.time()
    while time.time()-t<20:
        y=minimize(f,x,method='Nelder-Mead',options=dict(maxiter=500,initial_simplex=np.vstack([x]+[x+3*np.eye(9)[i] for i in range(9)]))).x
        if f(x)-f(y)<.05:x=y;break
        x=y
    return a,f(x,True),x
if __name__=='__main__':
    J=[(rec,L,(14 if rec==0 else 20.5),s) for L in(92,100,108) for rec in(0,45) for s in range(3)]
    with ProcessPoolExecutor(6) as ex:R=list(ex.map(job,J))
    best={}
    for a,m,x in R:
        k=a[:2]
        if k not in best or m[0]<best[k][0][0]:best[k]=(m,x)
    for k in sorted(best):print(k,'coût,L,R,jeu fixe,jeu mobile',best[k][0])
    pickle.dump(best,open('cable.pkl','wb'))
