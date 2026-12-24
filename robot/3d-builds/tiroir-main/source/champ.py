import vue,pickle
from vue import *
def job2(a):
    ang,h,vv=a;D={n:m3.Manifold(m3.Mesh(v.astype('f4'),t.astype('u4'))) for n,(v,t) in pickle.load(open('main.pkl','rb')).items()}
    o=np.array([93.5,8,-5.]);tg=np.array([123.,0,0]);f=tg-o;lim=np.linalg.norm(f);f/=lim;o=o+.1*f;r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f)
    U,V=np.meshgrid(np.linspace(-1,1,49),np.linspace(1,-1,33));k,l=np.tan(np.radians([h/2,vv/2]));d=f+U.reshape(-1,1)*k*r+V.reshape(-1,1)*l*u
    T=np.concatenate([tris(D['paume']),tris(D['tiroir']),tris(ouvre(D['doigt'],ang))]);m=dist(T,o,d)<lim-.2
    return ang,h,round(100*(1-m.mean())),round(dist(T,o,f[None])[0],1)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:
        for x in e.map(job2,[(a,h,v) for h,v in((100,68),(122,69)) for a in(0,23)]):print('champ libre: pince',x[0],'° horizontal',x[1],'->',x[2],'%, premier obstacle sur l axe à',x[3],'mm')
