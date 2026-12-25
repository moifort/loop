"""Before and after, same views, with the objects each hand holds."""
from charge import *
from vue import pd
import pyvista as pv
from PIL import Image,ImageDraw,ImageFont
C=dict(paume='#dcd7ca',doigt='#ef8a24',tiroir='#7fb3d9',camera='#2f7d4f',m7='#555b63',horn7='#b0b5bb',gant_fixe='#33373d',gant_mobile='#33373d')
def objet(fix,x,r):
    lo,hi=-40,80
    f=lambda z:m3.Manifold.cylinder(70,r,r,96).translate([0,0,-35]).rotate([90,0,0]).translate([x,0,z])
    for _ in range(24):
        z=(lo+hi)/2
        if v(f(z),fix)>.5:lo=z
        else:hi=z
    return f(hi)
def scene(h,a,ob=None):
    sol=dict(S) if h=='neuf' else {**{k:q for k,q in S.items() if not k.startswith('gant')},**AV};P=[]
    for n,c in C.items():
        if n in sol:P.append((rot(sol[n],a) if n in('doigt','gant_mobile') else sol[n],c,1))
    if ob:P.append((objet(sol['paume']+(sol['gant_fixe'] if h=='neuf' else m3.Manifold()),*ob),'#5b8fd6',.85))
    return P
def rendu(P,vue,s=(760,560),cadre=None):
    p=pv.Plotter(window_size=[2*q for q in s],off_screen=True,lighting='three lights');p.set_background('#f6f5f1')
    for m,c,o in P:
        p.add_mesh(pd(m).compute_normals(feature_angle=28,split_vertices=True,cell_normals=False),color=c,smooth_shading=True,specular=.15,opacity=o)
        e=pd(m).clean().extract_feature_edges(38,boundary_edges=False,manifold_edges=False)
        if e.n_points:p.add_mesh(e,color='#30343a',line_width=1.6)
    p.enable_parallel_projection();f=(130,0,16);d=np.array(vue,float);d/=np.linalg.norm(d);p.camera.focal_point=f;p.camera.position=tuple(np.array(f)+d*600);p.camera.up=(0,0,1);p.camera.parallel_scale=cadre or 62;p.reset_camera_clipping_range()
    im=Image.fromarray(p.screenshot(return_img=True)).resize(s,Image.LANCZOS);p.close();return im
F=lambda t,b=False:ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',t,index=1 if b else 0)
if __name__=='__main__':
    iso=(1,-1.25,.62);cote=(0.0,-1,0)
    L=[('Avant',[(scene('actuel',26),iso,'Doigts courts, en porte-à-faux'),(scene('actuel',9,(156,6)),cote,'Tige Ø 12 : tenue au bout des doigts'),(scene('actuel',58,(166,22.5)),cote,'Flacon Ø 45 : poussé dehors')]),
       ('Après',[(scene('neuf',26),iso,'Doigt fixe droit, deux gants souples'),(scene('neuf',11,(180,6)),cote,'Tige Ø 12 : tenue'),(scene('neuf',66.7,(172,35)),cote,'Verre Ø 70 : tenu, le doigt passe par-dessus')])]
    w,h=760,560;im=Image.new('RGB',(3*w+40,2*(h+96)+20),'#f6f5f1');d=ImageDraw.Draw(im)
    for r,(t,q) in enumerate(L):
        y=r*(h+96)+16;d.text((28,y),t,font=F(40,True),fill='#22262b')
        for c,(P,vu,leg) in enumerate(q):
            im.paste(rendu(P,vu,cadre=66),(20+c*w,y+50));d.text((28+c*w,y+50+h-2),leg,font=F(25),fill='#3c424a')
    im.save('../avant-apres.png');print(im.size)
