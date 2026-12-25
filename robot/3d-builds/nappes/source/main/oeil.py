# what the lens sees: DG lowers the grip, COTE puts the same camera on the side as LeRobot does
import os,sys,numpy as np,pyvista as pv
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from main import *
pv.OFF_SCREEN=True
nom=sys.argv[1];O=L0.copy();vise=np.array([1.,0,0])
if nom=='cote':O=np.array([72.,46,4-DG]);vise=(PRISE+[4,0,2])-O
vise/=np.linalg.norm(vise)
rot=lambda m,a:m.translate([-HX,0,-HZ]).rotate([0,-a,0]).translate([HX,0,HZ])
fx=(paume^bx(95,170,-40,40,-60,DZ+1-0.01-DG*0-(0)));fx=fixe;corps=paume-fixe
W,H=960,540
def image(parts,ids=False):
    p=pv.Plotter(window_size=(W,H),lighting='none' if ids else 'three lights');p.set_background('black' if ids else '#dfe8f0')
    for m,c in parts:
        v,f=mesh(m) if not isinstance(m,tuple) else m
        q=pv.PolyData(v.astype(float),np.c_[np.full(len(f),3),f].ravel().astype(int))
        if not ids:q=q.compute_normals(feature_angle=35,split_vertices=True,cell_normals=False)
        p.add_mesh(q,color=c,lighting=not ids,smooth_shading=not ids)
    p.camera_position=[O+.3*vise,O+50*vise,(0,0,1)];p.camera.view_angle=2*np.degrees(np.arctan(np.tan(np.radians(53))*9/16));p.camera.clipping_range=(.5,2000)
    im=p.screenshot(return_img=True);p.close();return im
def verre(dx,a):                       # glass of Ø 45, standing across the fingers, dx ahead of the grip
    return cy(-45,55,22.5,PRISE[0]+dx,PRISE[2]+22.5*0+ (22.5 if a else 0),64) if False else m3.Manifold.cylinder(100,22.5,22.5,64).rotate([-90,0,0]).translate([PRISE[0]+dx,-50,PRISE[2]+22.5])
from PIL import Image
out=[]
for t,a,obj in(('tenu',47,verre(6,1)),('à 60 mm',47,verre(60,1)),('petit objet Ø 12',26,m3.Manifold.cylinder(60,6,6,32).rotate([-90,0,0]).translate([PRISE[0],-30,PRISE[2]+6]))):
    P=[(corps,'#00ff00'),(tiroir,'#00ff00'),(fixe,'#ff0000'),(rot(doigt,a),'#0000ff'),(m7,'#00ff00')]
    if nom=='cote':P=[P[0],*P[2:]]
    seul=(image([(obj,'#ffffff')],True).min(2)>128);tout=image([*P,(obj,'#ffffff')],True).astype(int)
    rgb=lambda c:(np.abs(tout-np.array(c)).sum(2)<90)
    vis=(tout.min(2)>128).sum()/max(1,seul.sum())
    print(f'{nom} DG {DG:.0f} fin {FIN:.0f} | objet {t:16} visible {100*vis:3.0f} % | image prise par doigt fixe {100*rgb([255,0,0]).mean():2.0f} %, doigt mobile {100*rgb([0,0,255]).mean():2.0f} %, paume {100*rgb([0,255,0]).mean():2.0f} %')
    N=[(corps,'#ded9cc'),(fixe,'#ef8a24'),(rot(doigt,a),'#8f98a3'),(m7,'#5d636b'),(obj,'#3f7fd0')]+([(tiroir,'#ded9cc')] if nom!='cote' else [])
    out.append(image(N))
Image.fromarray(np.hstack(out)).save(f'oeil_{nom}_{DG:.0f}_{FIN:.0f}.png')
