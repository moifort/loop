from main import *
v=lambda a,b:round((a^b).volume(),1)
for a,b in [('doigt','horn7'),('doigt','m7'),('paume','horn7'),('poignet','horn5'),('poignet','horn6'),('avant','horn5'),('paume','horn6')]:print(a,b,v(D[a],D[b]))
# drawer engagement: sections around the closing face
from shapely.ops import unary_union
def sec(m,ax,at):
    t=trimesh.Trimesh(*mesh(m));n=[0,0,0];n[ax]=1;o=[0,0,0];o[ax]=at;s=t.section(plane_origin=o,plane_normal=n)
    return [] if s is None else [np.round([q[:,k].min() for k in range(3)]+[q[:,k].max() for k in range(3)],1).tolist() for q in s.discrete]
for y in(-16,0,10,15,18,22,26,30):print('y',y,'tiroir',sec(tiroir,1,y),'\n     paume',[c for c in sec(paume,1,y) if c[0]<96])
import pyvista as pv
from PIL import Image
pv.OFF_SCREEN=True
pd=lambda m:(lambda v,f:pv.PolyData(np.asarray(v,float),np.c_[np.full(len(f),3),f].ravel().astype(int)))(*mesh(m))
p=pv.Plotter(shape=(2,3),window_size=(2100,1300))
for i,(cam,L) in enumerate([(((200,250,-120),(80,0,0)),'t'),(((-60,250,120),(80,0,0)),'t'),(((80,-250,60),(80,0,0)),'t'),(((230,230,80),(80,0,0)),'p'),(((80,60,-280),(80,0,0)),'pt'),(((80,300,0),(80,0,5)),'pt')]):
    p.subplot(i//3,i%3)
    if 'p' in L:p.add_mesh(pd(paume),color='#ded9cc')
    if 't' in L:p.add_mesh(pd(tiroir),color='#ef8a24')
    if L=='t':p.add_mesh(pd(camera),color='#2f6fc4',opacity=.5)
    p.camera_position=[*cam,(0,0,1)];p.camera.view_angle=22
p.screenshot('etat.png')
