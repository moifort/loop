import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from main import *
DM=D
s=open('rendu.py').read();exec(s[:s.index('F=np.diag')].replace("import lire",""))
COL.update(capot='#8fb7a3');V_={k:[a for _,a,_ in v] for k,v in VIS.items()}
def ecl(L,vs,cam,ang):
    ex=[]
    for n,d in L:
        v,f=mesh(DM[n]);ex.append((COL.get(n,'#9aa1a9'),(ouvre2(v) if n=='doigt' else v)+np.array(d),f))
    for k,d in vs:
        for m in V_[k]:
            v,f=mesh(m);ex.append(('#c0392b',(ouvre2(v) if k in('J7 doigt','J7 palier') else v)+np.array(d),f))
    return vue([],cam,ang,extra=ex)
def ouvre2(v,a=40):
    a=np.radians(a);q=v-[HX,0,HZ];return np.c_[q[:,0]*np.cos(a)-q[:,2]*np.sin(a),q[:,1],q[:,0]*np.sin(a)+q[:,2]*np.cos(a)]+[HX,0,HZ]
A1=ecl([('avant',(0,0,0)),('m5',(0,0,0)),('horn5',(0,0,0)),('poignet',(60,0,0)),('m6',(60,0,0)),('horn6',(75,0,0)),('capot',(60,-38,0)),('paume',(125,0,0)),('m7',(125,0,0)),('horn7',(125,0,0)),('doigt',(170,0,0)),('tiroir',(125,0,0)),('camera',(125,0,0))],
 [('J5 carter',(0,-22,0)),('J5 capot',(60,-62,0)),('J6 carter',(95,0,0)),('J6 main',(100,0,0)),('J7 carter',(125,-30,0)),('J7 palier',(170,-22,0))],((230,-620,170),(120,-10,0)),26)
A2=ecl([('avant',(0,0,0)),('m5',(0,0,0)),('horn5',(0,0,0)),('poignet',(60,0,0)),('m6',(60,0,0)),('horn6',(75,0,0)),('paume',(125,0,0)),('m7',(125,0,0)),('horn7',(125,0,0)),('doigt',(170,0,0)),('tiroir',(125,50,0)),('camera',(125,50,0)),('capot',(60,-38,0))],
 [('J5 sortie',(60,24,0)),('J7 doigt',(170,24,0)),('J6 main',(100,0,0))],((260,620,170),(120,10,0)),26)
lg=lambda dy,cam,ang:ecl([('paume',(0,0,0)),('m7',(0,0,0)),('tiroir',(0,dy,0)),('camera',(0,dy,0))],[],cam,ang)
c=np.array([88,13,-12.])
def coupe_v():
    C2='#ef8a24'
    ex=[(COL[n],*mesh(DM[n])) for n in('paume','tiroir')]
    p=[(c_,)+tuple(mesh(m^bx(60,90.6+SX-.5,-60,60,-60,60))) for c_,m in((COL['paume'],paume),(C2,tiroir),(COL['camera'],camera))]
    return vue([],((330,10,-12),(90,13,-12)),7.5,extra=p)
V=[('1. Éclaté, côté J5 : 22 vis en rouge',A1),('2. Éclaté, côté tiroir',A2),('3. Le verrou : une languette à côté de l’objectif',lg(0,((330,150,-5),(92,14,-6)),9)),('4. En coupe : le cran est pris dans la paume',coupe_v())]
o=Image.new('RGB',(2200,1320),'white');d=ImageDraw.Draw(o);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',34)
for i,(t,im) in enumerate(V):
    x,y=(i%2)*1100,(i//2)*660;d.text((x+30,y+14),t,font=f,fill='#151515');o.paste(im,(x+10,y+70))
o.save('vis.png')
