import pickle,numpy as np,pyvista as pv
from PIL import Image,ImageDraw,ImageFont
pv.OFF_SCREEN=True
D=pickle.load(open('final.pkl','rb'))
def pd(n,dx=0,clip=None):
    v,t=D[n];m=pv.PolyData(v.astype(float),np.c_[np.full(len(t),3),t].ravel().astype(int))
    if dx:m=m.translate([dx,0,0])
    return m
C=dict(s3_1='#ded9cc',s3_2='#c9c4b6',tiroir='#ef8a24',cam='#4a5566',vitre='#10151c',opt='#3f86c8',prise='#22262c',cab='#22262c',cab1='#22262c',usb='#22262c',vis3='#c9ced6',vis4='#c9ced6',puissance='#c8443a',bus='#2f9e6b')
F=lambda s:ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',s)
def vue(items,pos,foc,ang=24,up=(0,0,1),taille=(1100,850)):
    p=pv.Plotter(window_size=taille,lighting='three lights');p.set_background('white')
    for n,dx,op in items:
        m=pd(n,dx).compute_normals(feature_angle=35,split_vertices=True,cell_normals=False);p.add_mesh(m,color=C[n],opacity=op,smooth_shading=True,specular=.15)
    p.camera_position=[pos,foc,up];p.camera.view_angle=ang;p.enable_anti_aliasing('ssaa');im=Image.fromarray(p.screenshot(return_img=True));p.close();return im
mob=lambda d:[(n,d,1) for n in('tiroir','cam','vitre','opt','prise','vis3')]
S3=[('s3_1',0,1),('s3_2',0,1)]
dn=(0,0,-1)
V=[('1. En place, caméra à l’endroit, une vis M4',vue(S3+mob(0)+[('vis4',0,1)],(300,150,-110),(0,0,-5),24,dn)),
   ('2. Vis retirée, le tiroir sort avec son câble',vue(S3+mob(45)+[('vis4',95,1),('cab1',0,1),('puissance',0,1),('bus',0,1),('usb',0,1)],(230,300,-110),(5,5,0),27,dn)),
   ('3. Le câble : court, du même côté que la gorge',vue([('s3_1',0,.16),('s3_2',0,.16)]+mob(0)+[(n,0,1) for n in('cab','usb','puissance','bus','vis4')],(-240,170,-150),(-22,8,2),23,dn)),
   ('4. Même vue sans S3',vue(mob(0)+[(n,0,1) for n in('cab','usb','puissance','bus','vis4')],(-240,170,-150),(-22,12,5),19,dn))]
w,h=1100,850;o=Image.new('RGB',(2*w,2*(h+60)),'white');d=ImageDraw.Draw(o)
for i,(t,im) in enumerate(V):
    x,y=(i%2)*w,(i//2)*(h+60);d.text((x+30,y+18),t,font=F(32),fill='#151515');o.paste(im,(x,y+60))
o.save('rendu.png')
