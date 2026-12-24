import pickle,numpy as np,pyvista as pv
from PIL import Image,ImageDraw,ImageFont
pv.OFF_SCREEN=True
D=pickle.load(open('main.pkl','rb'));C=dict(paume='#ded9cc',doigt='#c9c4b6',poignet='#cfd2d6',tiroir='#ef8a24',sonde='#aab3bd',lentille='#1f5f99',cable='#22262c',puissance='#c8443a',bus='#2f9e6b')
def vue(items,pos,foc,ang):
    p=pv.Plotter(window_size=(1100,820),lighting='three lights');p.set_background('white')
    for n,dy,op in items:
        v,t=D[n];v=v.astype(float)+[0,dy,0]
        if n=='doigt':
            a=np.radians(23);q=v-[93.5,0,15.5];v=np.c_[q[:,0]*np.cos(a)-q[:,2]*np.sin(a),q[:,1],q[:,0]*np.sin(a)+q[:,2]*np.cos(a)]+[93.5,0,15.5]
        m=pv.PolyData(v,np.c_[np.full(len(t),3),t].ravel().astype(int)).compute_normals(feature_angle=35,split_vertices=True,cell_normals=False);p.add_mesh(m,color=C[n],opacity=op,smooth_shading=True,specular=.15)
    p.camera_position=[pos,foc,(0,0,1)];p.camera.view_angle=ang;p.enable_anti_aliasing('ssaa');im=Image.fromarray(p.screenshot(return_img=True));p.close();return im
M=lambda d,c=True:[(n,d,1) for n in('tiroir','sonde','lentille')]
F=[('paume',0,1),('doigt',0,1)]
V=[('1. En place : la caméra regarde le point de prise',vue(F+M(0)+[('cable',0,1),('poignet',0,1)],(270,130,55),(98,2,2),26)),
   ('2. On tire : le tiroir sort par le côté, sans vis',vue(F+M(38)+[('cable',38,1),('poignet',0,1)],(230,210,75),(95,14,0),28)),
   ('3. Le tiroir : la sonde se clipse par le dessus',vue(M(0)+[('cable',0,1)],(135,95,75),(79,8,-6),28)),
   ('4. Dessous : la languette du cliquet',vue(M(0)+[('cable',0,1)],(125,-70,-85),(79,7,-6),27))]
o=Image.new('RGB',(2200,1760),'white');d=ImageDraw.Draw(o);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',32)
for i,(t,im) in enumerate(V):
    x,y=(i%2)*1100,(i//2)*880;d.text((x+30,y+16),t,font=f,fill='#151515');o.paste(im,(x,y+60))
o.save('rendu.png')
