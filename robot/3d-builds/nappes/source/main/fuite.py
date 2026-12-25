from pieces34 import *
rng=np.random.default_rng(1);uu=rng.normal(size=(1500,3));uu/=np.linalg.norm(uu,axis=1)[:,None]
T=trimesh.util.concatenate([trimesh.Trimesh(*mesh(m),process=False) for m in pose(0,0).values()])
for q in((-545,-24.4,-1),(-546,-24.4,-4),(-401,-39.6,22)):
    h=T.ray.intersects_any(np.repeat([q],1500,0),uu);e=uu[~h];print('FUITE',q,len(e)/1500,e[:12].round(2).tolist())
