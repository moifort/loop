"""Load the Nano S parts. Everything of base, S1, S2, S3 is drawn in the robot frame (unfolded, J1=J2=0, mm, Z up)."""
import base64,io,sys,re
from pathlib import Path
import numpy as np,trimesh,manifold3d as m3
W=Path(__file__).resolve().parent.parent
LIVE=W/'live/project';K14=Path('/Users/thibaut/Code/loop/robot/archives/nano-k14-local-20261224/K14');K13=W/'K13'
def tm(f):
    m=trimesh.load(io.BytesIO(base64.b64decode(Path(f).read_text())),file_type='stl');m.merge_vertices();return m
def load(d,n):return tm(Path(d)/f'{n}.stl.txt')
def _m(v,f,g=False):
    try:
        me=m3.Mesh(v.astype(np.float32),f.astype(np.uint32))
        if g:me.merge()
        r=m3.Manifold(me);return r if r.status()==m3.Error.NoError else None
    except Exception:return None
def man(m):
    r=_m(m.vertices,m.faces) or _m(m.triangles.reshape(-1,3),np.arange(3*len(m.faces)).reshape(-1,3),True)
    if r is not None and r.volume()!=0:return r if r.volume()>0 else _m(m.vertices,m.faces[:,::-1])
    raise ValueError('maillage')
def U(l):return m3.Manifold.batch_boolean(list(l),m3.OpType.Add)
def solid(d,n):
    m=load(d,n)
    try:return man(m)
    except ValueError:pass
    L=[]
    for c in m.split(only_watertight=False):
        try:L.append(man(c))
        except ValueError:
            trimesh.repair.fill_holes(c);trimesh.repair.fix_normals(c)
            try:L.append(man(c))
            except ValueError:
                if len(c.faces)>8:
                    # dernier recours : enveloppe par tranches de l'axe le plus long
                    print('  !',n,'morceau non étanche',len(c.faces),c.bounds.round(0).tolist())
    return U(L) if L else m3.Manifold()
def tri(k):g=k.to_mesh();return trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts,process=False)
def save(k,f):
    if isinstance(k,m3.Manifold) and k.num_tri()>40000:k=k.simplify(.02)
    Path(f).write_text(base64.b64encode((tri(k) if isinstance(k,m3.Manifold) else k).export(file_type='stl')).decode())
