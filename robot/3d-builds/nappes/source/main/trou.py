# where do the escaping rays leave: direction and last free gap
from main import *
T=trimesh.util.concatenate([trimesh.Trimesh(*mesh(D[n]),process=False) for n in D])
rng=np.random.default_rng(1);u=rng.normal(size=(600,3));u/=np.linalg.norm(u,axis=1)[:,None]
for nom,c,t in cables:
    v=t.vertices[:-2];n=len(v)//14;ax=v[:n*14].reshape(n,14,3).mean(1)[2:-2:3]
    O=np.repeat(ax,600,0);d=np.tile(u,(len(ax),1));h=T.ray.intersects_any(O,d).reshape(len(ax),600)
    f=1-h.mean(1)
    for i in np.argsort(-f)[:4]:
        if f[i]>.008:print(nom,c,'%.1f %%'%(100*f[i]),ax[i].round(1),'dir moy',u[~h[i]].mean(0).round(2),'min',u[~h[i]].min(0).round(2),'max',u[~h[i]].max(0).round(2))
