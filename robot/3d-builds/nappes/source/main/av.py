import numpy as np,pyvista as pv
from lire import L
pv.OFF_SCREEN=True
p=pv.Plotter(shape=(1,2),window_size=(2000,800),border=False)
F=np.diag([-1,-1,1,1.]) # paume: x arrière
def add(n,c,T):
    m=L(n);m.apply_transform(T);q=pv.wrap(m).compute_normals(feature_angle=35,split_vertices=True);p.add_mesh(q,color=c,smooth_shading=True)
T=np.eye(4)
def rx(d):
    a=np.radians(d);M=np.eye(4);M[1:3,1:3]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]];return M
def fin(dx):
    M=np.eye(4);M[0,3]=dx;return M
for k,cam in enumerate([((250,-330,160),(20,0,0),(0,0,1)),((150,330,-190),(30,0,0),(0,0,1))]):
    p.subplot(0,k)
    for n,c in(('paume','#ded9cc'),('doigt','#c9c4b6'),('poignet','#cfd2d6')):add(n,c,F)
    for n in('avant_bras_2',):add(n,'#e6e2d8',F@fin(340)) 
    for g in('usb','bus','puissance'):
        c=dict(usb='#222222',bus='#2f9e6b',puissance='#c8443a')[g]
        for n in('cables_main_','cables_poignet_'):add(n+g,c,F)
        add('cables_avant_bras_'+g,c,F@fin(340))
    p.camera_position=cam;p.set_background('white')
p.screenshot('av.png')
