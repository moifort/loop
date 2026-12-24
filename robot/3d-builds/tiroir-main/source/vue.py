from g import *
from concurrent.futures import ProcessPoolExecutor
def tris(m):
    q=m.to_mesh();v=np.array(q.vert_properties)[:,:3];return v[np.array(q.tri_verts)]
def dist(T,o,d):                                   # Möller-Trumbore, rayons d depuis o
    e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];s=o-T[:,0];q=np.cross(s,e1);eq=(e2*q).sum(1);best=np.full(len(d),1e9)
    for i,r in enumerate(d):
        h=np.cross(r,e2);a=(e1*h).sum(1);ok=np.abs(a)>1e-9;f=np.where(ok,1/np.where(ok,a,1),0)
        u=f*(s*h).sum(1);v=f*(q@r);t=f*eq;t=t[ok&(u>=0)&(v>=0)&(u+v<=1)&(t>.05)]
        if len(t):best[i]=t.min()
    return best
HX,HZ=93.5,15.5
def ouvre(m,a):return m.translate([-HX,0,-HZ]).rotate([0,-a,0]).translate([HX,0,HZ])
def job(a):
    nom,o,ang,h,v=a;P,D=L('paume'),L('doigt');o=np.array(o,float);tg=np.array([123.,0,0]);f=tg-o;lim=np.linalg.norm(f);f/=lim
    r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f);U,V=np.meshgrid(np.linspace(-1,1,49),np.linspace(1,-1,33));k,l=np.tan(np.radians([h/2,v/2]))
    d=f+U.reshape(-1,1)*k*r+V.reshape(-1,1)*l*u
    # la paume devant l'objectif est retaillée : on ignore ce qui est derrière le plan de l'optique
    P=P.trim_by_plane([1,0,0],o[0]+.05)-m3.Manifold.cube([12,26,10]).translate([84,-11,-10.5]);T=np.concatenate([tris(P),tris(ouvre(D,ang))])
    m=dist(T,o,d)<lim-.01
    c=dist(T,o,f[None]*lim)[0]
    return nom,ang,round(100*(1-m.mean())),'cible visible' if c>=.99 else 'cible masquée'
if __name__=='__main__':
    print('ouverture doigt z',[np.round(ouvre(L('doigt'),a).bounding_box(),1).tolist() for a in(0,23)])
    J=[(n,o,a,100,68) for n,o in(('actuel y-5',(94,-5,-5)),('y+5',(93.8,5,-5)),('y+6.5',(93.8,6.5,-5)),('y+8',(93.5,8,-5)),('y+8 z-4',(93.5,8,-4)),('y+10',(93,10,-5))) for a in(0,23)]
    with ProcessPoolExecutor(6) as e:
        for r in e.map(job,J):print(r)
