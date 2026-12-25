"""The base, wired again: one board on the right flank, flat harnesses in the gutter, one handle for the foot of the S."""
import os,sys
os.chdir('/Users/thibaut/Code/loop/robot/archives/nuit-20261225/agents/socle');sys.path.insert(0,'.')
import prop as R
os.chdir('/Users/thibaut/Code/loop/robot/archives/nuit-20261225/w');sys.path.insert(0,'/Users/thibaut/Code/loop/robot/archives/nuit-20261225/w')
from ecrire import *
from pog import tube,spl,rayon
import pickle
S=R.S;F=json.load(open('fils_r.json'));G={}                     # G : nom -> [(alias, solide, couleur)]
b=bx
def fil(P,d,lisse=True):return man(tube(spl(P) if lisse else np.array(P,float),d/2,12))
def ruban(P,w,h):return R.ribbon(P,w,h)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
NOIR,ROUGE,VERT,JAUNE,GRIS,BLEU,ORANGE='#2b2f36','#c8443a','#2f9e6b','#e8b21e','#8f969e','#3f6fd0','#d9480f'
# ---- carte mère : 206 x 60, face extérieure du flanc droit
ep=-86.2
pcb=b(-152,54,ep,ep+1.6,64,124)-U([cyl(3.4,(x,-90,z),(x,-80,z)) for x in(-148.5,50.5) for z in(67.5,120.5)])-b(-110,-102.8,-90,-80,60,69)
ent=U([cyl(7,(x,ep+1.6,z),(x,-81.6,z))-cyl(3.2,(x,-90,z),(x,-81,z)) for x in(-148.5,50.5) for z in(67.5,120.5)])
ws=U([b(x,x+42,ep-10,ep,90,123) for x in(-146,-101)])
buck=b(-147,-109,ep-12,ep,65,88)
relais=b(-55,-27,ep-25,ep,94,122)
fus=U([b(x,x+6.5,ep-18,ep,68,89) for x in(-40,-31,-22,-13)])+b(-24,-15,ep-20,ep,96,121)
xt_tronc=U([b(x,x+17,ep-9,ep,106,128) for x in(-10,9)])
xt60=b(31,47,ep-9,ep,104,130)
xt_orion=b(-102,-85,ep-9,ep,64,84)
soc_ar=b(-73,-47,ep-13,ep,64,80);soc_av=b(8,41,ep-13,ep,64,80)
idc=b(44,53,ep-9,ep,68,88)
G['carte_mere']=[('circuit',pcb,'#1f7a4c'),('modules',ws+buck,BLEU),('relais',relais,NOIR),('fusibles',fus,ROUGE),('prises',xt_tronc+xt60+xt_orion+soc_ar+soc_av+idc,JAUNE)]
# ---- plateau : une seule vis M4, deux crochets sur le flanc
plaque=R.P['tiroir_energie']-U([b(x,x+34,-90,-70,72,112) for x in(-140,-100,-60,-20,16)])
OX=(-51,101);vis_t=U([cyl(4,(x,-85.6,133),(x,-75.7,133))+cyl(7,(x,-85.6,133),(x,-81.6,133)) for x in OX])
onglet=lambda x:b(x-9,x+9,-81.6,-79.1,120,138)-cyl(4.4,(x,-90,133),(x,-70,133))
G['tiroir_energie']=[('corps',big(plaque)+ent+onglet(-51),None)]
G['tiroir_calcul']=[('corps',big(R.P['tiroir_calcul']-U([b(x,x+30,-90,-70,76,118) for x in(66,102)])-b(140,150,-90,-70,97,140)-b(142.2,150,-90,-70,78,140))+onglet(101),None)]
pi=b(60,145,-86.2,-84.6,70,126)+b(62,146,-103,-86.2,72,124)^b(60,145,-111,-86,70,126);radi=b(72,130,-111.6,-103,76,120)
usb=U([b(145,163,-101,-86.5,z,z+15) for z in(73,90,107)])
G['calculateur']=[('carte',b(60,145,-86.2,-84.6,70,126),'#1f7a4c'),('boitier',b(62,144,-103,-86.2,72,124),NOIR),('radiateur',U([b(x,x+2,-111.6,-103,76,120) for x in range(74,130,6)]),GRIS),('prises',usb,'#b9bec4')]
# nappe 10 fils carte mère -> Pi (5 V, masse, deux liaisons série, I2C)
G['nappe_calcul']=[('nappe',ruban([((48.5,ep-9,78),Z,Y),((52,ep-13.5,78),Z,(.7,.7,0)),((57,ep-15.5,78),Z,Y),((59.5,ep-18,80),Z,(1,0,0)),((59.5,-112,84),Z,X)],12.7,1.2) if False else ruban([((48.5,ep-9,78),Z,X),((48.5,ep-22,78),Z,X),((49.5,ep-26.5,78),Z,(.7,.7,0)),((54,ep-27.8,78),Z,Y),((66,ep-27.8,78),Z,Y)],12.7,1.2),NOIR),('prise',b(62,70,-113.6,-103,71,85),JAUNE)]
# ---- convertisseur 24 -> 12 V à plat dans la baie arrière
G['convertisseur']=[('corps',b(-186,-113,-47,47,55,100),BLEU),('bornes',b(-178,-121,-52,-47,62,78),'#26302f')]
G['faisceau_convertisseur']=[('fils',U([fil([(-160+8*i,-52.2,70),(-156+7*i,-60,69),(-140+5*i,-70,62),(-122+4*i,-80,57),(-109+3*i,-89,49),(-99+2.6*i,-91.5,44.5),(-96+2.6*i,ep-4.5,52)],2.6) for i in range(3)]),ROUGE),('prise',b(-102,-85,ep-9,ep-0,52,63.6),JAUNE)]
# ---- batterie : une XT60 sur le dessus
G['faisceau_batterie']=[('fils',U([fil([(80+6*i,-56,127.8),(76+5*i,-64,137),(66+4*i,-73,145),(52+3*i,-84,151),(41+4*i,-90.5,150),(36.5+5*i,ep-4.5,140)],3.4) for i in(0,1)]),ROUGE),('prise',b(31,47,ep-9,ep,130.3,142),JAUNE)]
# ---- nappes de roues : préparées à l'établi, glissées dans la goulotte
G['nappe_avant']=[('nappe',ruban([((24,ep-7,64),X,Y),((24,-94,56),X,Y),((24,-95,48),X,Y),((24,-95,37),X,Y)],18,4)+ruban([((14,-95,37),Y,Z),((166,-95,37),Y,Z),((176,-95,40),Y,(-.38,0,.92)),((184,-95,48),Y,(-.707,0,.707)),((189,-95,60),Y,(-.95,0,.3)),((190,-95,73),Y,X)],18,4)+ruban([((190,-95,66),Z,X),((191,-84,70),Z,X),((194.5,-66,74),Z,X),((194.5,-56,76),Z,X)],12,4),NOIR),('prises',b(8.4,40.6,ep-12.6,ep-.4,52,63.8)+b(190,201,-56,-36,70,82),JAUNE)]
G['nappe_arriere']=[('nappe',ruban([((-60,ep-7,64),X,Y),((-60,-94,56),X,Y),((-60,-95,48),X,Y),((-60,-95,37),X,Y)],18,4)+ruban([((-50,-95,37),Y,Z),((-166,-95,37),Y,Z),((-176,-95,40),Y,(.38,0,.92)),((-184,-95,48),Y,(.707,0,.707)),((-189,-95,60),Y,(.95,0,.3)),((-190,-95,68),Y,X)],18,4)+ruban([((-190,-95,66),Z,X),((-191,-84,70),Z,X),((-194,-70,74),Z,X),((-194,-60,76),Z,X)],12,4),NOIR),('prises',b(-72.6,-47.4,ep-12.6,ep-.4,52,63.8)+b(-200,-188,-60,-42,70,82),JAUNE)]
# ---- cartes de cassette, un connecteur court par moteur et par sonde
for s,n,(y0,y1) in((1,'avant',(-66,-40.5)),(-1,'arriere',(-64,-38.5))):
    m=lambda x0,x1,*a:b(min(s*x0,s*x1),max(s*x0,s*x1),*a);pr=m(201.4,212,-56,-36,70,82) if s>0 else m(200.4,212,-60,-42,70,82)
    G[f'carte_{n}']=[('circuit',m(212,262,y0,y1,69.5,71.1),'#1f7a4c'),('prises',pr+U([m(216+9*i,223+9*i,y0+1,y0+8,71.1,78) for i in range(5)])+U([m(218+14*i,228+14*i,y1-9,y1-1,71.1,80) for i in range(2)]),JAUNE),('puce',m(247,255,y0+10,y0+17,71.1,73),NOIR)]
# ---- pied du S : même poignée que J1 et J2, emboîtée selon X
PX,PY=165,-72.5;ZX={'a':135.5,'b':106.5};ZU=121.
fixe=b(PX-12,PX-.2,PY-9.5,PY+9.5,ZX['b']-7,ZX['a']+7);mob=b(PX+.2,PX+12,PY-9.5,PY+9.5,ZX['b']-7,ZX['a']+7)
xtf=U([b(PX-22,PX,PY-8.5,PY+8.5,z-4.2,z+4.2) for z in ZX.values()]);xtm=xtf.mirror([1,0,0]).translate([2*PX,0,0])
uf=b(PX-19,PX,PY-6.2,PY+6.2,ZU-3.4,ZU+3.4);um=uf.mirror([1,0,0]).translate([2*PX,0,0])
G['prise_pied_fixe']=[('poignee',fixe-gr(xtf+uf,.1),ORANGE),('prises',xtf+uf,JAUNE)]
G['prise_pied_mobile']=[('poignee',mob-gr(xtm+um,.1),ORANGE),('prises',xtm+um,JAUNE),('ruban',b(PX+2,PX+11,PY-9.8,PY-9.5,ZX['b'],ZX['a']),NOIR)]
# nappe du tronc : de la carte mère à la prise fixe, posée sur le haut du flanc
dep=[(-6,ep-4.5,128),(-1.5,ep-4.5,128),(3,ep-4.5,128),(13,ep-4.5,128),(17.5,ep-4.5,128),(22,ep-4.5,128)]
fils=[]
for i,p in enumerate(dep):
    zf=(ZX['a'] if i<3 else ZX['b']);yf=PY+(-5,0,5)[i%3];zz=125+2.4*i
    if i<3:P=[p,(p[0]+3,ep-3,134),(p[0]+16,-81,zz+3),(46,-73.6,zz),(100,-73.3,zz),(126,-73.5+1.3*(i-1),(zz+zf)/2),(PX-22,yf,zf)]
    else:P=[p,(p[0]+3,ep-3,134),(p[0]+16,-81,zz+1),(46,-73.6,zz),(92,-73.3,zz),(120,-72.8+1.3*(i-4),(zz+zf)/2+4),(PX-22,yf,zf)]
    fils.append(fil(P,2.3))
G['nappe_tronc']=[('fils',U(fils[:2]+fils[3:5]),ROUGE),('donnees',U([fils[2],fils[5]]),VERT),('prises',U([b(x,x+17,ep-9,ep,128.2,138) for x in(-10,9)]),JAUNE)]
G['usb_pied']=[('cable',fil([(181,-93.7,97.5),(190,-92.5,96),(194,-85,89),(184,-75,83),(160,-71,82),(138,-69.5,86),(124,-67.5,98),(122,-66,110),(128,-67.3,118.5),(137,-71.6,121),(PX-19,PY,ZU)],3.4),NOIR),('prise',b(163.2,181,-99,-88,91.5,103.5),'#b9bec4')]
# queue du S : les sept fils, du trou du pied à la poignée
C=spl([(150,-3,215),(150.5,-4,192),(160,-8,168),(184,-22,150),(212,-44,140),(229,-62,130),(221,-71.5,122.5),(205,-72.5,121),(PX+22,-72.5,121)],1.5)
lg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
t=np.gradient(C,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];u=np.array([0,1.,0]);UU=[]
for d in t:u=u-d*(u@d);u/=np.linalg.norm(u);UU.append(u.copy())
UU=np.array(UU);VV=np.cross(t,UU)
hexa=[(1.35,.8),(1.35,-1.6),(-1.35,1.6),(-1.35,-.8),(3.6,-.4),(-3.6,.4)];but={2:(-5,'a'),3:(0,'a'),6:(5,'a'),4:(-5,'b'),5:(0,'b'),7:(5,'b')}
def lisser(q,n=260):
    q=q.copy();f=q.copy();m=len(q);a=np.clip(np.minimum(np.arange(m)-3,m-6-np.arange(m))/6,0,1)[:,None]*.45
    for _ in range(n):q[1:-1]+=a[1:-1]*((q[2:]+q[:-2])/2-q[1:-1])
    return q
nou=dict(usb=[],puissance=[],bus=[]);w=[]
for x in F:
    if x['body']=='socle' and x['n'] in(0,2,3,4,5,6,7) and len(x['pts'])>200:
        P=np.array(x['pts']);i=max(k for k,p in enumerate(P) if p[2]<219 and k<120);haut=P[i:]
        oy,oz=(0,-4.6) if x['n']==0 else hexa[(2,3,4,5,6,7).index(x['n'])]
        B=C+UU*oy+VV*oz;k0=int(np.argmin(np.abs(C[:,2]-190)));k1=len(C)-34
        fin=(PX+19,PY,ZU) if x['n']==0 else (PX+22,PY+but[x['n']][0],ZX[but[x['n']][1]])
        kc=34 if x['n']==0 else 24
        e=np.clip((lg-(lg[-1]-62))/54,0,1);e=(e*e*(3-2*e))[:,None];but_=np.array(fin)-C[-1]
        B=C+(UU*oy+VV*oz)*(1-e)+but_*e
        Q=np.vstack([haut[::-1][-kc:-kc+13:4],B[k0::4],[fin]]);q=lisser(spl(Q,1.5),60)
        g1=np.gradient(q,axis=0);g2=np.gradient(g1,axis=0);rr=(np.linalg.norm(g1,axis=1)**3/np.linalg.norm(np.cross(g1,g2),axis=1))[2:-2];w.append((round(rr.min(),1),q[rr.argmin()+2].round().tolist()))
        nou[{'U':'usb','P':'puissance','B':'bus'}[x['type']]].append(man(tube(np.vstack([haut[::-1][:-kc],q]),x['r'],12)))
print('rayons mini de la queue',w)
# fils courts : moteurs, sondes, centrale, LiDAR
def pts(n):return np.array([x['pts'] for x in F if x['n']==n and x['body']=='socle'][0])
def jusque(n,s,xl):
    P=pts(n);k=[i for i,p in enumerate(P) if (p[0]*s<xl and i>8)];return P[:k[0]] if k else P
V=[]
ec=lambda P:np.array([[p[0]+(np.sign(p[0])*2.0 if 78<abs(p[1])<97 else 0),p[1],p[2]] for p in P])
for s in(1,-1):
    y0=-66 if s>0 else -64;pc=lambda i,s=s,y0=y0:(s*(219.5+9*i),y0+3,78)
    coin=ec(pts(51 if s>0 else 50));coing=ec(pts(55 if s>0 else 54));fin=lambda i,h=6:[(s*(219.5+9*i)+s*3,y0-1,78+h),pc(i)]
    k=[i for i,p in enumerate(coin) if p[1]>-60][-1]
    V+=[fil(np.vstack([coin[::-1][:17:2],[(s*286,-73,66),(s*270,-73,79)],fin(4)]),2)]
    V+=[fil(np.vstack([coin[:k:5],[(s*283,-68,70),(s*262,-70.5,87)],fin(3,7)]),2)]
    V+=[fil(np.vstack([coing[::-1][:-14:3],[(s*290,-9,59),(s*284.5,-22,56),(s*284.5,-42,55),(s*286,-58,59),(s*287.5,-66,66),(s*281,-68.5,79),(s*253,-68,92)],fin(2,8)]),2)]
    V+=[fil([(s*165,-120,70.5),(s*171,-111,74),(s*182,-101,77),(s*197,-86,80),(s*208,-75.5,82)]+fin(0,6),2)]
    V+=[fil([(s*165,120,70.5),(s*172,106,71),(s*184,90,66),(s*196,74,59),(s*204,43,46),(s*205.5,6,42.5),(s*205,-21,46.8),(s*203.6,-37,51.4),(s*204,-54,60),(s*206,-68,71.5),(s*207,-79,80),(s*214,-79,89)]+fin(1,8),2)]
MO=[]
for s in(1,-1):
    yq=-46 if s>0 else -44
    MO+=[fil([(s*238,-15,49),(s*234,-8,47),(s*227,-3.5,45),(s*218,-3.5,43),(s*211,-8,42),(s*205,-21,43),(s*203,-37,48),(s*202.5,-52,53),(s*202,-66,66),(s*205,-70,80),(s*212,-64,92),(s*220,-54,92),(s*223,yq,80)],2.6)]
    MO+=[fil([(s*238,15,53),(s*236,9,50),(s*230,3,46),(s*221,1,41),(s*211,-1,38.6),(s*203,-13,39.5),(s*200.5,-30,44),(s*199.5,-48,51),(s*198.5,-63,62),(s*201,-73.5,78),(s*213,-70,96),(s*230,-57,97),(s*237,yq,80)],2.6)]
imu=fil([(182,32,61.5),(192,37,58),(201,30,49),(201.5,6,43.5),(201.3,-14,45),(200.5,-30,49.5),(197.3,-50,58),(198.6,-73,73),(203,-85,89),(222,-78,96),(234,-73,94),(257,-66,96),(259,-58,84),(259,-54,73)],2)
lid=fil([(-231,8,126),(-222,4,124),(-214,-8,114),(-210,-26,100),(-208,-40,91),(-206.5,-50,86)],3)
G['cables_cassettes']=[('sondes',U(V),VERT),('moteurs',U(MO),ROUGE),('lidar',lid,NOIR)]
# arrêt d'urgence et charge, à gauche
G['prise_charge']=[('support',b(150,186,109,112,96,130)-cyl(12.2,(160,100,119),(160,120,119))-cyl(12.2,(176,100,119),(176,120,119)),'#e8e4da'),('prise',cyl(12,(160,97,119),(160,116,119))+cyl(16,(160,112,119),(160,117,119)),GRIS),('interrupteur',cyl(12,(176,97,119),(176,116,119))+cyl(15,(176,112,119),(176,119,119)),ROUGE)]
if __name__=='__main__':
    from PIL import Image
    ca=S['socle']['cassette_avant']-b(110,192,-56,56,66,140);cr=S['socle']['cassette_arriere']-b(-205,-120,88,115,66.5,130)-b(-190,-110,-60,60,54.2,75)
    ES=b(204,292,-38,38,66,69.1)+b(235,280,-22,22,66,190);en=S['socle']['energie'];ENC=b(215,247,-39,-19,60,71);AU=((en^ES)+(en^b(293,306,-36,36,60,125)))-b(280,310,-40,40,69.2,130)-ENC
    FX={n:k for n,k in S['socle'].items() if n not in('cassette_avant','cassette_arriere','flanc_droit','flanc_gauche','cartes','energie','cables_socle','prises_pied','poignee_pied','sangles')}
    FX.update(cassette_avant=ca,cassette_arriere=cr,flanc_droit=R.P['flanc_droit_neuf']-b(114,134,-80,-75,102,140)-b(-109,-104,-108,-85.5,61.4,69)-b(56,60,-108,-85.5,61.4,69)+U([b(x-9,x+9,-78.6,-75.6,118,138)-cyl(3.3,(x,-90,133),(x,-70,133)) for x in OX]),flanc_gauche=R.P['flanc_gauche_neuf'],arret_urgence=AU,sangles=S['socle']['sangles']^b(-80,80,-75,75,50,130))
    for n,k in S['repos'].items():
        if n.startswith('s1_') or n=='vis_s1':FX[n]=k
    T={n:U([k for _,k,_ in l]) for n,l in G.items()};T['cables_socle']=U(sum(nou.values(),[]));T['imu_fil']=imu;T.pop('cables_cassettes');T.update({f'sonde{i}':k for i,k in enumerate(V)});T.update({f'mot{i}':k for i,k in enumerate(MO)});T['lid']=lid;T['vis_tiroirs']=vis_t
    N_=list(T);bad=0
    for i,a in enumerate(N_):
        for n,k in FX.items():
            q=T[a]^k;v=q.volume()
            if v>1 and not(a=='cables_socle' and n.startswith('s1_') and q.bounding_box()[2]>230):print('CONTACT',a,n,round(v,1),[round(t) for t in q.bounding_box()]);bad+=1
        for c in N_[i+1:]:
            q=T[a]^T[c];v=q.volume()
            if v>1:print('  entre',a,c,round(v,1),[round(t) for t in q.bounding_box()])
    print('contacts',bad)
    mm=lambda k:(tri(k).vertices,tri(k).faces)
    pickle.dump(dict(G={n:[(a,mm(k),c) for a,k,c in l] for n,l in G.items()},FX={n:mm(k) for n,k in FX.items()},nou={k:[mm(q) for q in l] for k,l in nou.items()},imu=mm(imu),vis=mm(vis_t)),open('soc.pkl','wb'))
