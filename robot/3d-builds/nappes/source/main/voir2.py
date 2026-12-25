from scene34 import *
from spire import tambour
for n,c in(('J3',192),('J4',190)):
    for ri in(12.6,14.5,15,16,18):
        ro=next((r for r in np.arange(ri+8,ri+30,.5) if (lambda t:t and t['ok'])(tambour(ri,r,2.9,c))),None);print(n,ri,ro,tambour(ri,ro,2.9,c))
P=charge()
import pyvista as pv
pv.OFF_SCREEN=True
def pd(m):return pv.wrap(m)
C=dict(s3_1='#cfcfcf',s3_2='#b9c4cf',axe_j3='#c0392b',mecanisme_j3='#e08a1e',bras='#d8c9a4',bras_2='#cbb98d',couronne_j3='#8e44ad',moteur_j3='#5d636b',moteur_j4='#5d636b',avant_bras='#a4c9b4',avant_bras_2='#8bb79e')
p=pv.Plotter(shape=(2,2),window_size=(2000,1500))
for i,(ns,cam) in enumerate([(('bras','bras_2','couronne_j3','moteur_j4','moteur_j3'),((-200,-700,150),(-190,0,0))),(('avant_bras','avant_bras_2'),((-560,-500,120),(-550,0,0))),(tuple(C),((-120,-350,90),(0,-40,0))),(('bras_2','moteur_j4','avant_bras'),((-450,-300,80),(-380,-20,0)))]):
    p.subplot(i//2,i%2)
    for n in ns:p.add_mesh(pd(P[n]),color=C[n])
    p.camera_position=[*cam,(0,0,1)];p.camera.view_angle=32
p.screenshot('voir2.png')
for x in(-60,-100,-150,-250,-300,-325,-440,-480,-560):
    for n in('bras','bras_2','avant_bras','avant_bras_2'):
        s=P[n].section(plane_origin=[x+.1,0,0],plane_normal=[1,0,0])
        if s is not None:print(x,n,[np.r_[q[:,1:].min(0),q[:,1:].max(0)].round(1).tolist() for q in s.discrete if np.ptp(q,0).max()>2])
