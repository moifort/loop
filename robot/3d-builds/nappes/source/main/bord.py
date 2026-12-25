import trimesh
from scene34 import *
P=charge()
for n in('bras','bras_2','avant_bras','avant_bras_2'):
    v=P[n].vertices;f=P[n].triangles_center;k=(f[:,1]<-29)&(abs(f[:,2])<9);print(n,v[P[n].faces[k]].reshape(-1,3)[:,0].min().round(1),v[P[n].faces[k]].reshape(-1,3)[:,0].max().round(1))
