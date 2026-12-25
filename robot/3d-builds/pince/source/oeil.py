"""What the wrist camera sees. Pinhole of 103 deg wide (InnoMaker sheet: 103 H, 130 D), lens where the drawing puts it."""
from charge import *
import pyvista as pv,sys
from vue import pd
from PIL import Image,ImageDraw
pv.OFF_SCREEN=True
W,H=960,540;TH=np.tan(np.radians(51.5));PX=1920/(2*TH)
def image(parts,ids):
    p=pv.Plotter(window_size=(W,H),off_screen=True,lighting='none' if ids else 'three lights');p.set_background('black' if ids else '#dfe6ee')
    for m,c in parts:
        q=pd(m);q=q if ids else q.compute_normals(feature_angle=30,split_vertices=True,cell_normals=False);p.add_mesh(q,color=c,lighting=not ids,smooth_shading=not ids)
    if ids:p.disable_anti_aliasing()
    p.camera_position=[tuple(L0+[.3,0,0]),tuple(L0+[50,0,0]),(0,0,1)];p.camera.view_angle=2*np.degrees(np.arctan(TH*H/W));p.camera.clipping_range=(.4,3000);im=p.screenshot(return_img=True);p.close();return im
def cyl(x,d,L=110):return m3.Manifold.cylinder(L,d/2,d/2,64).rotate([-90,0,0]).translate([x,-L/2,zp+d/2])
F=3.0;NF=2.2                                         # focal length and aperture: estimates, no published value
def flou(d,s=100.):return F*F/NF*abs(1/d-1/s)/.003/3           # blur in pixels of a 640 px wide image
out=[]
for nom,pa,do,ti,gf,gm,cas in(('actuel',AV['paume'],AV['doigt'],AV['tiroir'],None,None,[(12,146,8.7),(35,148,56),(45,166,58)]),('neuf',S['paume'],S['doigt'],S['tiroir'],S['gant_fixe'],S['gant_mobile'],[(12,178,11),(35,176,33),(66,174,62)])):
    zp=ZP;L=[]
    for d,x,a in cas:
        base=[(pa+ti+S['m7']+S['horn7'],'#00ff00')];j=[(rot(do,a),'#0000ff')]+([(rot(gm,a),'#0000ff'),(gf,'#ff0000')] if gf else [])
        o=cyl(x,d);seul=image([(o,'#ffffff')],True).min(2)>200;t=image(base+j+[(o,'#ffffff')],True).astype(int);vu=t.min(2)>200;main=(t.max(2)>200)&~vu
        # approach: the same object 80 mm ahead of the grip
        o2=cyl(x+80,d);s2=image([(o2,'#ffffff')],True).min(2)>200;v2=image(base+j+[(o2,'#ffffff')],True).min(2)>200
        dist=x-d/2-L0[0]
        print(f"{nom} Ø{d} J7 {a:.0f}° | tenu : visible {100*vu.sum()/seul.sum():.0f} %, à {dist:.0f} mm, flou {flou(max(dist,3)):.1f} px | 80 mm devant : visible {100*v2.sum()/s2.sum():.0f} %, flou {flou(dist+80):.1f} px | main dans l'image {100*main.mean():.0f} %",flush=True)
        c=[(pa,'#dcd7ca'),(ti,'#7fb3d9'),(S['m7'],'#555b63'),(rot(do,a),'#ef8a24'),(o,'#3f7fd0')]+([(rot(gm,a),'#3b3f45'),(gf,'#3b3f45')] if gf else [])
        i=Image.fromarray(image(c,False));ImageDraw.Draw(i).text((12,10),f'{nom}  objet {d} mm',fill='black',font_size=30);L.append(np.array(i.resize((560,315))))
    out.append(np.hstack(L))
Image.fromarray(np.vstack(out)).save('../camera.png')
