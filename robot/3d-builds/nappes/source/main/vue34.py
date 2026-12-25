import sys,contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from pieces34 import *
import pyvista as pv
from PIL import Image,ImageDraw,ImageFont
pv.OFF_SCREEN=True
COL=dict(s3_1='#cfd2d6',s3_2='#cfd2d6',camera_scene='#6a7078',bras='#ded9cc',bras_2='#ded9cc',avant_bras='#d3dccf',avant_bras_2='#d3dccf',capot_j3='#ef8a24',capot_j4='#ef8a24',pivot_j3='#8f98a3',embase_j3='#8f98a3',roulement_j3='#70777f',doigt_verrou_j3='#c0392b',couvercle_s3='#ef8a24',couvercle_bras='#f3b26b',couvercle_avant_bras='#f3b26b',moteur_j3='#5d636b',moteur_j4='#5d636b')
CC=dict(usb='#22262c',puissance='#c8443a',bus='#2f9e6b')
def pd(m):
    a,f=m if isinstance(m,tuple) else mesh(m);return pv.PolyData(a.astype(float),np.c_[np.full(len(f),3),f].ravel().astype(int))
def vue(P,cam,ang,coupe=None,cables=True,dec={},W=1080,H=620,sans=()):
    p=pv.Plotter(window_size=(W*2,H*2),lighting='three lights');p.set_background('white')
    for n,m in P.items():
        if n in sans or m.volume()<.1:continue
        q=pd(m)
        if n in dec:q=q.translate(dec[n])
        if coupe:q=q.clip_closed_surface(normal=coupe[0],origin=coupe[1])
        if q.n_cells:p.add_mesh(q.compute_normals(feature_angle=30,split_vertices=True,cell_normals=False),color=COL.get(n,'#aaaaaa'),smooth_shading=True,specular=.1)
    if cables:
        for _,c,d,Q in c3+C4:p.add_mesh(pd((lambda t:(np.array(t.vertices),np.array(t.faces)))(tube(Q,d))),color=CC[c],smooth_shading=True)
    p.camera_position=[*cam,(0,0,1)];p.camera.view_angle=ang;p.enable_anti_aliasing('ssaa');im=Image.fromarray(p.screenshot(return_img=True)).resize((W,H),Image.LANCZOS);p.close();return im
def planche(V,nom,W=1080,H=620):
    n=(len(V)+1)//2;o=Image.new('RGB',(2*W+20,n*(H+60)),'white');d=ImageDraw.Draw(o);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',34)
    for i,(t,im) in enumerate(V):x,y=(i%2)*(W+20),(i//2)*(H+60);d.text((x+20,y+10),t,font=f,fill='#151515');o.paste(im,(x,y+56))
    o.save(nom)
if __name__=='__main__':
    P=pose(0,0)
    planche([('J3, vue extérieure',vue(P,((-120,-420,130),(0,-40,0)),26)),('J4, vue extérieure',vue(P,((-300,-400,120),(-385,-30,0)),22)),
     ('J3, coupe dans le tambour',vue(P,((0,-500,0),(5,-40,0)),17,coupe=((0,1,0),(0,-40,0)))),('J4, coupe dans le tambour',vue(P,((-380,-500,0),(-385,-30,0)),15,coupe=((0,1,0),(0,-32,0)))),
     ('J3, coupe par l’axe',vue(P,((0,-20,500),(0,-25,0)),17,coupe=((0,0,-1),(0,0,0)))),('J4, coupe par l’axe',vue(P,((-380,-20,500),(-380,-22,0)),15,coupe=((0,0,-1),(0,0,0))))],'v34.png')
