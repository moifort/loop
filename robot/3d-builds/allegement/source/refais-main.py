"""Rebuilds the parts of the hand. ./refais.py : main_neuf.py draws them, this file mirrors X (3D Builds axes), checks the live origin and writes project/."""
import sys,os,io,base64;os.chdir(os.path.dirname(os.path.abspath(__file__)))
from main_neuf import D,m3,trimesh,np
from pathlib import Path
L=Path('../../live/project');N=Path('project');N.mkdir(exist_ok=True)
for a,b in dict(poignet='poignet',capot='capot_j5',paume='paume',doigt='doigt',tiroir='tiroir_camera').items():
    k=D[a].mirror([1,0,0]).simplify(.01);d=[q for q in k.decompose() if q.volume()>1];assert len(d)==1,(b,[q.volume() for q in d]);k=d[0]
    g=k.to_mesh();t=trimesh.Trimesh(np.array(g.vert_properties)[:,:3],np.array(g.tri_verts),process=False)
    raw=t.export(file_type='stl');(N/f'{b}.stl.txt').write_text(base64.b64encode(raw).decode())
    m=trimesh.load(io.BytesIO(raw),file_type='stl');m.merge_vertices();print(b,round(k.volume()),'mm3, étanche',m.is_watertight,'genre',k.genus(),len(t.faces),'triangles')
# slicer masses (w/tranche.py) and notes of the sheets
import re
G=dict(poignet=(38.5,'Bambu Studio, PETG HF, 3 parois et 15 %. Tranchée des fils ouverte, fermée par la languette du capot J5'),capot_j5=(10.6,'Moyeu de l’enroulement, deux M3 dans le palonnier. Sa languette couvre les fils jusqu’au tambour J6'),paume=(38.8,None),doigt=(8.2,None),tiroir_camera=(6.1,'Se tire par la nervure du côté, languette à lever de 1 mm'))
if len(sys.argv)>1:G['paume']=(float(sys.argv[1]),None)
for n,(g,note) in G.items():
    t=(L/f'{n}.part.txt').read_text();t=re.sub(r'mass [\d.]+ g',f'mass {g} g',t,count=1)
    if note:t=re.sub(r'// .*',f'// {note}',t,count=1)
    (N/f'{n}.part.txt').write_text(t)
