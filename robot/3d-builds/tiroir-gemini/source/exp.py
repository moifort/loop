from geo import *
import pickle,sys
d=pickle.load(open('final.pkl','rb'));o=sys.argv[1]
for n,f in(('tiroir','tiroir-gemini'),('s3_1','s3_1-modifiee'),('s3_2','s3_2-modifiee')):
    v,t=d[n]
    if n=='tiroir':v=np.c_[-v[:,1],v[:,2],-v[:,0]];v=v-v.min(0)   # face avant sur le plateau
    else:v=v@TW[:,:3].T+TW[:,3]
    m=trimesh.Trimesh(v,t);m.export(f'{o}/{f}.stl');print(f,m.is_watertight,m.volume>0,m.extents.round(1))

m=trimesh.load_mesh(io.BytesIO(base64.b64decode(open(P+'s3_2.stl.txt').read())),file_type='stl');print('s3_2 origine étanche',m.is_watertight)
for f in('tiroir-gemini','s3_1-modifiee','s3_2-modifiee'):
    m=trimesh.load_mesh(f'{o}/{f}.stl');e=np.unique(m.edges_sorted,axis=0,return_counts=True)[1];print(f,'relu',m.is_watertight,'arêtes fautives',(e!=2).sum(),'volume',round(m.volume))
