import base64,io,trimesh,manifold3d as m3,numpy as np
m=trimesh.load(io.BytesIO(base64.b64decode(open('pub/project/s3_2.stl.txt').read())),file_type='stl');m.merge_vertices();print(len(m.faces),m.volume)
k=m3.Manifold(m3.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32)));print(k.status())
for t in(.005,.01,.02,.03):
    q=k.simplify(t);print(t,q.num_tri(),q.volume(),(q^k).volume()-k.volume(),flush=True)
import struct
q=k.simplify(.01);g=q.to_mesh();t=trimesh.Trimesh(np.array(g.vert_properties)[:,:3],np.array(g.tri_verts),process=False)
b=t.export(file_type='stl');r=trimesh.load(io.BytesIO(b),file_type='stl');r.merge_vertices();print('étanche',r.is_watertight,r.body_count,len(b)*4/3e6,'Mo')
if r.is_watertight:open('pub/project/s3_2.stl.txt','w').write(base64.b64encode(b).decode())
