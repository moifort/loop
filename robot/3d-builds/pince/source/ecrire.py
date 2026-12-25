"""Writes the new parts of the hand into projet/ (X mirrored, as in 3D Builds)."""
from charge import *
import trimesh,io,base64,sys
from pathlib import Path
N=Path(sys.argv[1])
F=dict(poignet='poignet',paume='paume',tiroir='tiroir_camera',doigt='doigt',gant_fixe='gant_fixe',gant_mobile='gant_mobile')
for a,b in F.items():
    k=S[a].mirror([1,0,0]).simplify(.02);d=[q for q in k.decompose() if q.volume()>1];assert len(d)==1,(b,[q.volume() for q in d]);k=d[0];g=k.to_mesh()
    t=trimesh.Trimesh(np.array(g.vert_properties)[:,:3],np.array(g.tri_verts),process=False);raw=t.export(file_type='stl');(N/f'{b}.stl.txt').write_text(base64.b64encode(raw).decode())
    m=trimesh.load(io.BytesIO(raw),file_type='stl');m.merge_vertices();print(b,round(k.volume()),'mm3, étanche',m.is_watertight,'genre',k.genus(),len(t.faces),'triangles')
