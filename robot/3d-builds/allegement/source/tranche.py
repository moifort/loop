"""Slice every printed part of S and arm with the settings of its own sheet. masses.py <project> <parts…>"""
import sys,re,io,base64,json,tempfile;from pathlib import Path;from concurrent.futures import ThreadPoolExecutor
import numpy as np,trimesh
sys.path.insert(0,'/Users/thibaut/Code/loop/robot');import slice_sections as s
BASE=dict(s.OPTIONS);s.OPTIONS.clear();P=Path(sys.argv[1]);tg=lambda a,k:np.array([k*np.sin(np.radians(a)),0,np.cos(np.radians(a))])
UP=dict(couvercles_bras=[0,0,1],couvercles_avant_bras=[0,0,1],support_hub=[0,0,1],flanc_droit=[0,1,0],tiroir_energie=[0,1,0],tiroir_calcul=[0,1,0],cassette_avant=[0,0,1],cassette_arriere=[0,0,1],support_avant_gauche=[0,0,1],support_avant_droite=[0,0,1],support_arriere_gauche=[0,0,1],support_arriere_droite=[0,0,1],s1_1=tg(47.75,-1),s1_2=tg(-6.5,1)*0+[0,0,1.],s1_3=np.array([0,0,1.]),s1_4=np.array([.57,0,-.82]),s2_1=-tg(-42.25,1),s2_2=tg(-42.25,1),s3_1=np.array([0,0,1.]),s3_2=tg(47.75,1),bras=[0,1,0],bras_2=[0,0,1],avant_bras=[0,-1,0],avant_bras_2=[0,0,-1],capot_j3=[0,-1,0],capot_j4=[0,-1,0],capot_j5=[0,1,0],tiroir_camera=[0,1,0],doigt=[0,1,0],couvercle_j1=[-1,0,0],couvercle_j2=[0,0,1],poignet=[0,0,1],paume=[0,0,1])
UP.update(s1_2=[-.113,0,.994],s1_3=[.57,0,.822],s1_4=[-.515,0,-.857],s2_1=[-1,0,0],bras=[1,0,0],bras_2=[-1,0,0],avant_bras_2=[-1,0,0])
G_={}
def one(n):
    t=(P/f'{n}.part.txt').read_text();w,f=(re.search(r'walls: (\d+), infill: (\d+)',t) or re.search('(3)(15)','315')).groups();old=float(re.search(r'mass ([\d.]+) g',t)[1])
    o={**BASE,'wall_loops':w,'sparse_infill_density':f+'%'}
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);s.profiles(d);c=json.loads((d/'process.json').read_text());c.update(o);n=='capot_j3' and c.update(sparse_infill_pattern='zig-zag');(d/'process.json').write_text(json.dumps(c))
        m=trimesh.load(io.BytesIO(base64.b64decode((P/f'{n}.stl.txt').read_text())),file_type='stl');m.apply_transform(trimesh.geometry.align_vectors(np.array(UP[n],float),[0,0,1]));m.apply_translation(-m.bounds[0]);m.export(d/f'{n}.stl')
        try:g,sec=s.slice_part(d,d/f'{n}.stl')
        except Exception as e:return print(n,'ÉCHEC',m.extents.round(),repr(e)[-300:],flush=True)
    G_[n]=round(g,1);G_[n+'_r']=f'{w} parois et {f} %';json.dump(G_,open(sys.argv[1].rstrip('/').replace('/','_')[-20:]+'_masses.json','w'),ensure_ascii=False)
    print(n,w,f,'taille',m.extents.round().tolist(),'fiche',old,'trancheur',round(g,1),'h',round(sec/3600,1),flush=True)
with ThreadPoolExecutor(3) as x:list(x.map(one,sys.argv[2:]))
