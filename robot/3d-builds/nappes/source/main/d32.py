import base64,io,trimesh,numpy as np,manifold3d as m3
def rd(f):
    m=trimesh.load_mesh(io.BytesIO(base64.b64decode(open(f).read())),file_type='stl');m.merge_vertices();return m3.Manifold(m3.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')))
a,b=rd('base34/old_s3_2.txt'),rd('base34/s3_2.stl.txt')
for n,q in(('ajouté',b-a),('retiré',a-b)):
    print(n,q.volume());[print('  ',round(c.volume()),[round(x) for x in c.bounding_box()]) for c in q.decompose() if c.volume()>3]
