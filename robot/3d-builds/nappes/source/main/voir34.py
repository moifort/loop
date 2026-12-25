from scene34 import *
from PIL import Image,ImageDraw
P=charge()
for n in P:print(n,P[n].bounds.round(1).tolist())
C=dict(s3_1='#777',s3_2='#444',axe_j3='#c00',mecanisme_j3='#e80',bras='#2a6',bras_2='#2a6',couronne_j3='#80c',moteur_j3='#07c',moteur_j4='#07c',avant_bras='#b50',camera_scene='#0aa')
def coupe(ax,at,win,W=1000):
    i,j=[k for k in range(3) if k!=ax];(x0,x1),(y0,y1)=win;k=W/(x1-x0);H=int((y1-y0)*k);im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
    for g in range(int(x0//10*10),int(x1)+1,10):d.line([((g-x0)*k,0),((g-x0)*k,H)],fill='#bbb' if g%50==0 else '#eee')
    for g in range(int(y0//10*10),int(y1)+1,10):d.line([(0,H-(g-y0)*k),(W,H-(g-y0)*k)],fill='#bbb' if g%50==0 else '#eee')
    n=[0,0,0];n[ax]=1;o=[0,0,0];o[ax]=at
    for nm,m in P.items():
        s=m.section(plane_origin=o,plane_normal=n)
        if s is None:continue
        for q in s.discrete:d.line([((a[i]-x0)*k,H-(a[j]-y0)*k) for a in q],fill=C.get(nm,'#d33'),width=2)
    d.text((8,8),f'axe {"xyz"[ax]} = {at}  fenetre {win}',fill='black');return im
A=[coupe(2,0.3,((-120,80),(-62,62))),coupe(0,0.2,((-62,62),(-62,62))),coupe(1,-36,((-100,80),(-62,62))),coupe(1,-47,((-100,80),(-62,62)))]
B=[coupe(2,.3,((-470,-300),(-50,50))),coupe(0,-380,((-50,50),(-45,45))),coupe(1,-30,((-470,-300),(-50,50))),coupe(1,30,((-470,-300),(-50,50)))]
for k,V in(('j3',A),('j4',B)):
    h=max(v.height for v in V);o=Image.new('RGB',(2010,2*h+10),'white')
    for i,v in enumerate(V):o.paste(v,((i%2)*1010,(i//2)*(h+10)))
    o.save(f'coupe_{k}.png')
