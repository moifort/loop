import pickle,sys,numpy as np,pyvista as pv,trimesh
from PIL import Image,ImageDraw,ImageFont
import lire
pv.OFF_SCREEN=True
D,C=pickle.load(open('main.pkl','rb'))
COL=dict(capot='#b9bdc3',paume='#ded9cc',tiroir='#ef8a24',doigt='#c9c4b6',poignet='#cfd2d6',avant='#e6e2d8',camera='#2f6fc4',m7='#5d636b',m6='#5d636b',m5='#5d636b',horn5='#9aa1a9',horn6='#9aa1a9',horn7='#9aa1a9')
CC=dict(usb='#22262c',puissance='#c8443a',bus='#2f9e6b')
def pd(v,f):return pv.PolyData(np.asarray(v,float),np.c_[np.full(len(f),3),f].ravel().astype(int))
def ouvre(v,a=26):
    a=np.radians(a);q=v-[108.5,0,21.5];return np.c_[q[:,0]*np.cos(a)-q[:,2]*np.sin(a),q[:,1],q[:,0]*np.sin(a)+q[:,2]*np.cos(a)]+[108.5,0,21.5]
def cadre(im,w=1080,h=560):
    from PIL import ImageChops
    b=ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox();c=im.crop(b);k=min(w/c.width,h/c.height);c=c.resize((int(c.width*k),int(c.height*k)),Image.LANCZOS)
    o=Image.new('RGB',(w,h),'white');o.paste(c,((w-c.width)//2,(h-c.height)//2));return o
def vue(noms,cam,ang=24,dec={},coupe=None,cab=(),plein=(),extra=()):
    p=pv.Plotter(window_size=(1800,1280),lighting='three lights');p.set_background('white')
    L=[(COL[n],ouvre(D[n][0]) if n=='doigt' else D[n][0],D[n][1],dec.get(n,0),n in plein) for n in noms]
    L+=[(CC[b],v,f,0,True) for a,b,v,f in C if a in cab]+[(c,v,f,0,False) for c,v,f in extra]
    for c,v,f,dy,pl in L:
        m=pd(v+np.array([0,dy,0]),f)
        if coupe and not pl:m=m.clip_closed_surface(normal=coupe[0],origin=coupe[1])
        if m.n_cells==0:continue
        m=m.compute_normals(feature_angle=35,split_vertices=True,cell_normals=False);p.add_mesh(m,color=c,smooth_shading=True,specular=.15)
    p.camera_position=[*cam,(0,0,1)];p.camera.view_angle=ang;p.enable_anti_aliasing('ssaa');im=Image.fromarray(p.screenshot(return_img=True));p.close();return cadre(im)
T=[n for n in D]
F=np.diag([-1,-1,1,1.]);anc=[]
for n,c,dx in(('paume','#ded9cc',0),('doigt','#c9c4b6',0),('poignet','#cfd2d6',0),('avant_bras_2','#e6e2d8',-340),*[(f'cables_{z}_{g}',CC[g],-340 if z=='avant_bras' else 0) for z in('main','poignet','avant_bras') for g in CC]):
    m=lire.L(n);m.apply_transform(F);m.vertices+=[dx,0,0]
    if n=='avant_bras_2':m=m.slice_plane([-118,0,0],[1,0,0])
    v=m.vertices
    if n=='doigt':
        a=np.radians(26);q=v-[93.5,0,15.5];v=np.c_[q[:,0]*np.cos(a)-q[:,2]*np.sin(a),q[:,1],q[:,0]*np.sin(a)+q[:,2]*np.cos(a)]+[93.5,0,15.5]
    anc.append((c,np.array(v),np.array(m.faces)))
cN=((150,-440,120),(30,0,0))
V=[('1. Avant : fils dehors, à chaque axe',vue([],((150,440,120),(30,0,0)),extra=anc)),
   ('2. Après : rien de visible de ce côté',vue(T,cN,cab=('j5','j6'))),
   ('3. La caméra LeRobot sous le moteur de la pince',vue(T,((420,150,70),(85,0,0)),19)),
   ('4. Elle sort par le côté, sur son tiroir',vue(T,((330,300,120),(90,12,0)),22,dec=dict(tiroir=42,camera=42))),
   ('5. Coupe du poignet : fils enroulés autour de J6',vue(['poignet','horn6','m6','paume'],((330,-90,60),(52,0,0)),15,coupe=((-1,0,0),(57,0,0)),cab=('j6',))),
   ('6. Coupe en long : tambours, caméra, moteurs',vue(T,((60,-420,20),(60,0,0)),24,coupe=((0,1,0),(0,.01,0)),cab=('j5','j6')))]
if len(sys.argv)>1:pass
o=Image.new('RGB',(2200,1980),'white');d=ImageDraw.Draw(o);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',34)
for i,(t,im) in enumerate(V):
    x,y=(i%2)*1100,(i//2)*655;d.text((x+30,y+14),t,font=f,fill='#151515');o.paste(im,(x+10,y+70))
o.save('rendu.png')
