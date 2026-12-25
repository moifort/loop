from ecrire import *
k=load(N,'s3_2');o=solid(N,'s3_1');fa=k.facets;import collections
r=np.array([261*np.cos(0)])
print('vis_s3',[[round(v) for v in q.bounding_box()] for q in solid(N,'vis_s3').decompose()])
P1=tri(o);from trimesh.proximity import closest_point
A=k.area_faces;C=k.triangles_center;Nn=k.face_normals
m=(C[:,2]<1215)&(C[:,0]<-120)
d=closest_point(P1,C[m])[1];idx=np.where(m)[0][d<.35];print('contact s3_1 aire mm2',round(A[idx].sum()))
g=collections.defaultdict(float);pt={}
for i in idx:
    key=tuple(np.round(Nn[i],1));g[key]+=A[i]
    if key not in pt or A[i]>pt[key][0]:pt[key]=(A[i],C[i].round(2).tolist())
for key,a in sorted(g.items(),key=lambda t:-t[1])[:14]:print(key,round(a),pt[key])
print('bbox contact',C[idx].min(0).round(1),C[idx].max(0).round(1))
