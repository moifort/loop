import numpy as np,pyvista as pv,sys
from scene34 import *
pv.OFF_SCREEN=True
P=charge()
for n in('cables_s3_gaine','support_hub','hub_usb_boitier','hub_usb_prises','hub_usb_conv','index_j2','moyeu_j2'):
    m=L(n);m.apply_transform(flipS@Tr(0,0,-1245));P[n]=m
for n in('mecanisme_j3','axe_j3'):
    for c in P[n].split(only_watertight=False):print(n,c.bounds.round(1).tolist())
for n in('cables_s3_usb','cables_s3_bus','cables_s3_puissance','cables_s3_gaine'):
    for c in P[n].split(only_watertight=False):
        if c.volume>5:
            v=c.vertices;print(n,c.bounds.round(1).tolist(),end=' ');
            k=max(1,len(v)//14);print([v[i*14:(i+1)*14].mean(0).round().astype(int).tolist() for i in range(0,len(v)//14,max(1,len(v)//14//12))])
pd=lambda m:pv.PolyData(np.array(m.vertices),np.c_[np.full(len(m.faces),3),m.faces].ravel())
C=dict(cables_s3_usb='#22262c',cables_s3_puissance='#c8443a',cables_s3_bus='#2f9e6b',cables_s3_gaine='#777777',support_hub='#ef8a24',hub_usb_boitier='#1f6f54',hub_usb_conv='#27408b',hub_usb_prises='#444444',camera_scene='#6a7078',mecanisme_j3='#cc3333')
p=pv.Plotter(shape=(2,2),window_size=(2000,1500))
S=[n for n in P if n in C or n in('s3_1','s3_2','axe_j3')]
for i,(cam,cut) in enumerate((((( 130,-700,100),(130,0,90)),None),(((130,-700,100),(130,0,90)),((0,1,0),(0,-38,0))),(((130,-700,100),(130,0,90)),((0,1,0),(0,-46,0))),(((-100,500,300),(130,0,90)),((0,-1,0),(0,20,0))))):
    p.subplot(i//2,i%2);p.set_background('white')
    for n in S:
        q=pd(P[n]);
        if cut and n[:2]=='s3':q=q.clip_closed_surface(normal=cut[0],origin=cut[1])
        if q.n_cells:p.add_mesh(q,color=C.get(n,'#ded9cc'),opacity=.35 if n=='cables_s3_gaine' else 1)
    p.camera_position=[*cam,(0,0,1)];p.camera.view_angle=34
p.screenshot('s3v.png')
