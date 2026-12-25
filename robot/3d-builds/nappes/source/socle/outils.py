"""Load the Nano S parts. Everything of base, S1, S2, S3 is drawn in the robot frame (unfolded, J1=J2=0, mm, Z up)."""
import base64,io,sys,re
from pathlib import Path
import numpy as np,trimesh,manifold3d as m3
W=Path('/Users/thibaut/Code/loop/robot/archives/nuit-20261225')
LIVE=W/'live/project';K14=Path('/Users/thibaut/Code/loop/robot/archives/nano-k14-local-20261224/K14');K13=W/'K13'
def tm(f):
    m=trimesh.load(io.BytesIO(base64.b64decode(Path(f).read_text())),file_type='stl');m.merge_vertices();return m
def load(d,n):return tm(Path(d)/f'{n}.stl.txt')
def man(m):
    r=m3.Manifold(m3.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32)))
    if r.status()!=m3.Error.NoError:
        me=m3.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32));me.merge();r=m3.Manifold(me)
    return r
def U(l):return m3.Manifold.batch_boolean(list(l),m3.OpType.Add)
def solid(d,n):
    m=load(d,n);a=man(m)
    if a.status()==m3.Error.NoError and a.volume()>0:return a
    return U([man(c) for c in m.split(only_watertight=False) if man(c).status()==m3.Error.NoError])
def tri(k):g=k.to_mesh();return trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts,process=False)
def save(k,f):Path(f).write_text(base64.b64encode((tri(k) if isinstance(k,m3.Manifold) else k).export(file_type='stl')).decode())
