# is any wire seen from outside? rays from the wires that escape every part, J7 plug end apart
from main import *
T=trimesh.util.concatenate([trimesh.Trimesh(*mesh(D[n]),process=False) for n in D])
rng=np.random.default_rng(1);u=rng.normal(size=(150,3));u/=np.linalg.norm(u,axis=1)[:,None]
for nom,c,t in cables:
    v=t.vertices[:-2];n=len(v)//14;ax=v[:n*14].reshape(n,14,3).mean(1)[2:-2:6]
    O=np.repeat(ax,150,0);d=np.tile(u,(len(ax),1));h=T.ray.intersects_any(O,d).reshape(len(ax),150)
    f=1-h.mean(1);i=np.where(f>.02)[0];print(nom,c,'échappe au pire %.0f %%'%(100*f.max()),'vers',ax[f.argmax()].round(),'points exposés %d/%d'%(len(i),len(ax)))
