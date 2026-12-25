"""Base shell of Nano S: two side halves, three glued pieces each, on four brackets. Also the one-block ballast and the lowered harnesses.
Always starts again from ../../neuf/project (night version) and writes ../neuf/project."""
import shutil,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
O='../../neuf/project';shutil.rmtree('../neuf/project');shutil.copytree(O,'../neuf/project')
from ecrire import *
from shapely.geometry import Polygon as SP,LineString as LS,box as sb
from shapely.ops import unary_union
svg=open('/Users/thibaut/Code/loop/robot/nano-front.svg').read()
B0=SP([((x-228)/.398,(571-y)/.398) for x,y in(map(float,q.split(',')) for q in re.search(r'<polygon points="([^"]*)" fill="white" data-id="B01"',svg)[1].split())])
my=lambda k:k.mirror([0,1,0])
ZP=147.
# ---- side profile: saddle kept at Z 137, both shoulders at Z 147, bottom corners R 12
xs=np.linspace(-325,325,651);t=np.clip((abs(xs)-20)/110,0,1);p=SP(list(zip(xs,137+(ZP-137)*(.5-.5*np.cos(np.pi*t))))+[(325,0),(-325,0)]).buffer(0)
q=unary_union([B0,sb(-279,24,279,ZP)]).intersection(p);q=q.buffer(-24).buffer(24).intersection(p)
low=SP([(-325,24),(325,24),(325,90),(-325,90)]).buffer(-12).buffer(12)
PF=unary_union([q,low.intersection(sb(-325,0,325,75))]).buffer(0)
def anneau(x,a,b,w,rh,rb,n=16):
    P=[]
    for cy,cz,r,a0 in((w-rh,b-rh,rh,0),(-w+rh,b-rh,rh,90),(-w+rb,a+rb,rb,180),(w-rb,a+rb,rb,270)):
        for u in np.radians(np.linspace(a0,a0+90,n)):P.append((x,cy+r*np.cos(u),cz+r*np.sin(u)))
    return np.array(P)
XF=np.unique(np.r_[-325+np.array([.05,.3,.8,1.6,2.8,4.5,7,10,14,19,25,32,40]),np.arange(-282,283,3),325-np.array([40,32,25,19,14,10,7,4.5,2.8,1.6,.8,.3,.05])])
def corps(e=0.,h=0.,fond=None):
    """solid inside the skin: walls set back by e, roof by h, bottom extended to z=fond"""
    pr=PF.buffer(0);R=[]
    for x0 in XF:
        x=x0*(325-e)/325;c=pr.intersection(LS([(np.clip(x0,-324.9,324.9),0),(np.clip(x0,-324.9,324.9),300)])).bounds
        d=max(0,abs(x)-283);w=93+np.sqrt(max(0,(42-e)**2-d*d));a=c[1] if fond is None else fond;b=c[3]-h
        m=min(w,(b-a)/2)-.5;R.append(anneau(x,a,b,w,min(30-h,m),min(6 if fond is None else 2,m)))
    k=len(R[0]);V=np.vstack(R+[R[0].mean(0)[None],R[-1].mean(0)[None]]);F=[];n=len(R)
    for i in range(n-1):
        for j in range(k):
            a,b=i*k+j,i*k+(j+1)%k;F+=[(a,a+k,b),(b,a+k,b+k)]
    for j in range(k):F+=[(n*k,j,(j+1)%k),(n*k+1,(n-1)*k+(j+1)%k,(n-1)*k+j)]
    m=trimesh.Trimesh(V,F,process=False)
    if m.volume<0:m.invert()
    return man(m)
EP,TO=2.4,3.0
ext=corps();inn=corps(EP,TO,-20.);coq=ext-inn
print('peau',round(coq.volume()*1.28e-3),'g')
def rr(x0,x1,y0,y1,z0,z1,r,ax):
    """box with rounded corners in the plane normal to ax"""
    a=[(x0,x1),(y0,y1),(z0,z1)];i,j=[k for k in range(3) if k!=ax];c=[]
    for u in(a[i][0]+r,a[i][1]-r):
        for v in(a[j][0]+r,a[j][1]-r):
            A=[0,0,0];B=[0,0,0];A[ax],B[ax]=a[ax];A[i]=B[i]=u;A[j]=B[j]=v;c.append(cyl(2*r,A,B))
    return m3.Manifold.batch_hull(c)
# ---- ribs under the roof and inside the walls, 2.4 x 9
ner=(U([bx(x-1.2,x+1.2,-140,140,64,200) for x in(-215,-165,-78,74,98.5,235,290)])^(inn-corps(EP+9,TO+7,-30.)))+(U([bx(x-1.2,x+1.2,-140,140,64,200) for x in(-30,12,56)])^(inn-corps(EP+9,TO+4.2,-30.)))
ner-=bx(-12,150,-96,-64,60,200)+bx(10,14,-140,0,60,200)+bx(-400,400,-10.6,-.1,60,200)
# lengthwise ribs beside the foot and the LiDAR, end webs that stand on the cassette walls (Z 78)
ner+=U([bx(*sorted((a*(88.2 if a>0 else 94.2),a*318)),*sorted((c*y-2.2,c*y+2.2)),131.4 if a>0 else 130,200) for a,y in((1,88),(-1,60)) for c in(1,-1)])^(inn-corps(EP+9,TO+15,-30.))
def web(a,y):
    return m3.Manifold.batch_hull([bx(*sorted((a*297.5,a*311.5)),y-2,y+2,80.2,81),bx(*sorted((a*297.5,a*311.5)),y-2,y+2,120,121),bx(*sorted((a*270,a*311.5)),y-2,y+2,150,151)])
ner+=U([web(a,c*y) for a,y in((1,66),(-1,60)) for c in(1,-1)])^inn
ner+=U([bx(*sorted((a*297.5,a*303)),c*y-7,c*y+7,80.2,84) for a,y in((1,66),(-1,60)) for c in(1,-1)])
# ---- openings
PIED=rr(107,222,-66,66,90,200,10,2)
OUV=[PIED,cyl(84,(-260,0,110),(-260,0,200)),cyl(46,(258,0,110),(258,0,200)),rr(147,189,115,140,103,135,9,1)]
FENTE=rr(-45,45,125,140,72,90,8.9,1);OUV+=[FENTE,my(FENTE)]
for x,y in[(306,0),(-306,0)]+[(a*307,b*112) for a in(1,-1) for b in(1,-1)]+[(a*165,b*123) for a in(1,-1) for b in(1,-1)]:
    ang=float(np.degrees(np.arctan2(np.sign(y),np.sign(x)))) if y and abs(x)>200 else(90 if y else 0)
    OUV.append(rr(-20,20,-10,10,-8.5,8.5,4,0).rotate([0,0,ang]).translate([x+(8*np.sign(x) if abs(x)>200 else 0),y+8*np.sign(y),68.5]))
OUV=U(OUV)
# ---- fixings: brackets on the steel, tongues with a sole, lips under the plate
XG=128
def langue(x):
    k=bx(x-4,x+4,110,133,52,64)-bx(x-6,x-2.8,113.7,116.3,40,70)-bx(x+2.8,x+6,113.7,116.3,40,70)
    s=rr(x-22,x+22,128.6,132.8,42,74,5,1)
    c=m3.Manifold.batch_hull([bx(x-4,x+4,126,126.3,52,64),bx(x-9,x+9,128.5,129,47,69)])
    return k-bx(x-9,x+9,108,110.6,40,70)+s+c
lev=lambda:bx(-190,-130,122,133,24,27.4)+bx(130,190,122,133,24,27.4)
fix=U([langue(x) for x in(-XG,XG)])+lev();fix=fix^ext
def gache(x):
    s=np.sign(x);k=bx(x-13,x+13,106,125.4,49,67)-bx(x-9,x+9,105,129,50.8,65.3)        # housing
    for d in(1,-1):
        f=lambda o:d*o+x
        lame=bx(*sorted((f(4.6),f(6.6))),106,125.4,50.8,65.3);cr=m3.Manifold.batch_hull([bx(*sorted((f(4.6),f(4.65))),113.8,116.2,51.4,64.7),bx(*sorted((f(3.4),f(3.45))),114.9,115.1,51.4,64.7)])
        k+=lame+cr
        k-=bx(*sorted((f(3.4),f(8.9))),112,129,50.79,51.2)+bx(*sorted((f(3.4),f(8.9))),112,129,64.9,65.31)      # leaves free at the front, rooted at the back
    k+=bx(*sorted((s*114.9,s*174)),104 if 1 else 0,118.6,49,52)                                                   # sole
    k+=bx(*sorted((s*158,s*172)),108,118.6,49,60)+bx(*sorted((s*158,s*172)),114.5,118.6,49,79)                   # probe bracket
    return k-cyl(4.4,(s*148,111,40),(s*148,111,70))-cyl(9,(s*148,111,52.01),(s*148,111,70))
def colonne(x):
    s=np.sign(x);return bx(x-6,x+6,106,118,66,200)^corps(EP+.4,TO+.4,-30.)
SOND=gr(P('sondes'),.4);FS=gr(solid(N,'cables_cassettes_sondes'),.4)
CH=bx(174,187,105,118,49,128)+bx(147,189,121.6,124.5,96,130)+bx(174,187,105,124.5,96,100)
prise=P('prise_charge').translate([0,12.5,0]);supp=[k for k in noms('prise_charge')]
eq={}
GA={}
for nom,k in(('avant_gauche',gache(XG)),('arriere_gauche',gache(-XG)),('avant_droite',my(gache(XG))),('arriere_droite',my(gache(-XG)))):GA[nom]=big(k-SOND-FS)
VG=U([cyl(4,(a*148,b*111,40),(a*148,b*111,52))+cyl(7,(a*148,b*111,52.05),(a*148,b*111,56)) for a in(1,-1) for b in(1,-1)])
# ---- seam: cover strip on the left half, two crossed tabs and one screw at the back
top=corps(EP+.1,TO+.15,-30.)-corps(EP+2.1,TO+2.15,-40.)
cj=top^bx(-400,400,-10,10,60,200);cj-=rr(103,226,-70,70,60,200,10,2)+cyl(54,(258,0,60),(258,0,200))+cyl(92,(-260,0,60),(-260,0,200))+bx(-400,-296,-20,20,40,112)+bx(296,400,-20,20,40,84)
cj-=bx(0,0.01,0,.01,60,60.01)
pg=bx(-322.7,-317.2,-9,9,88,110);pd=bx(-316.9,-309,-9,9,88,110)
G=(coq+fix+ner)-OUV;D=(coq+my(fix)+ner)-OUV
G=(G^bx(-400,400,.15,400,-10,300))+cj+((pg^inn)+bx(-323.5,-317.2,.15,9,88,110)^ext)
D=(D^bx(-400,400,-400,-.15,-10,300))-gr(cj,.3)-gr(bx(-323,-317.2,-9,9,88,110),.3)
D+=(pd-bx(-316.9,-309,0,9,60,112)*0 if False else pd)+(bx(-316.9,-309,-20,-9,88,110)^ext)+(bx(-324,-309,-20,-9.4,88,110)^ext)
V_=cyl(4.4,(-330,0,99),(-317,0,99))+cyl(9,(-330,0,99),(-321.2,0,99));G-=V_;D-=cyl(5.6,(-318,0,99),(-310.5,0,99))+V_
visc=cyl(4,(-321.2,0,99),(-311,0,99))+cyl(7,(-324,0,99),(-321.2,0,99))
G=big(G);D=big(D)
# ---- cut into three pieces, tongue 10 x 2 glued behind the joint
def coupe(k,s):
    L=(corps(EP+.05,TO+.05,-30.)-corps(EP+2.05,TO+2.05,-40.))^bx(-400,400,*sorted((s*14,s*200)),30,200);L=L-OUV-U([bx(*sorted((a*XG-23*1,a*XG+23)),-140,140,40,76) for a in(1,-1)])-gr(ner,.2);pc={}
    a=k^bx(-400,-94.05,-400,400,-10,300);m=k^bx(-93.95,87.95,-400,400,-10,300);c=k^bx(88.05,400,-400,400,-10,300)
    l1=L^bx(-102,-84,-400,400,0,300);l2=L^bx(80,96,-400,400,0,300);m=m+l1+l2;a-=gr(l1,.12);c-=gr(l2,.12)
    return dict(arriere=big(a),milieu=big(m),avant=big(c))
PC={f'coque_{n}_{x}':k for n,h,s in(('gauche',G,1),('droite',D,-1)) for x,k in coupe(h,s).items()}
# ---- ballast in two steel plates
def pl(z0,z1):
    return bx(-187.5,187.5,-123,119,z0,z1)-bx(-190,-45,-107,-84,z0-1,z1+1)-bx(5,190,-107,-84,z0-1,z1+1)-U([bx(*sorted((a*180,a*190)),*sorted((c*114,c*130)),z0-1,z1+1) for a in(1,-1) for c in(1,-1)])
trous=U([cyl(6.6,(*x,30),(*x,50)) for x in[(128,72),(176,72),(128,-72),(176,-72),(-167,72),(-167,-72)]])
haut=pl(37,49)-U([bx(x-13,x+13,*sorted((a*73.5,a*79)),36,50) for x in(-60,60) for a in(1,-1)])-trous-U([cyl(3.3,(a*148,b*111,36),(a*148,b*111,50)) for a in(1,-1) for b in(1,-1)])
bas=pl(32,37)-U([bx(x-13,x+13,-79,79,31,38) for x in(-60,60)])-trous
# ---- write
bras=U([bx(*sorted((s*100,s*188.3)),*sorted((c*80.2,c*130)),30,100) for c in(1,-1) for s in(1,-1)])
PET='made by print(walls: 3, infill: 15)';rho=1.28e-3
def g(k,f=.8):return round(k.volume()*rho*f,1)
for n in('cassette_avant','cassette_arriere'):
    o=P(n);k=big(o-bras);t=(N/f'{n}.part.txt').read_text();ma=float(re.search(r'mass ([\d.]+) g',t)[1]);save(k,N/f'{n}.stl.txt');(N/f'{n}.part.txt').write_text(re.sub(r'mass [\d.]+ g',f'mass {ma*k.volume()/o.volume():.1f} g',t));print(n,round(ma),'->',round(ma*k.volume()/o.volume()))
for n in('flanc_droit','tiroir_energie','tiroir_calcul'):
    o=P(n);k=o^(bx(-400,400,-84,0,49,130) if n=='flanc_droit' else bx(-400,400,-200,0,0,130));k=big(k)
    t=(N/f'{n}.part.txt').read_text();ma=float(re.search(r'mass ([\d.]+) g',t)[1]);save(k,N/f'{n}.stl.txt');(N/f'{n}.part.txt').write_text(re.sub(r'mass [\d.]+ g',f'mass {ma*k.volume()/o.volume():.1f} g',t))
retirer('flanc_gauche','vis_plateaux')
part('lest','Lest acier en deux tôles','1018 steel','made by laser then drill','#7b828a',[('haute',haut,None),('basse',bas,None)],round((haut+bas).volume()*7.85e-3),'Tôles de 12 et 5 mm. Couloir des nappes à droite, passages des sangles, quatre trous taraudés M4 pour les supports de la carrosserie')
t=(N/'visserie_socle.part.txt').read_text();t=re.sub(r'  sketch (tiges|ecrous|tetes)_barres_plan.*?\n  \1_barres = [^\n]*\n','',t,flags=re.S).replace('10 M6 et 8 M4','6 M6 et 8 M4').replace('6 x 35, 4 x 40','6 x 35').replace('mass 125 g','mass 82 g');(N/'visserie_socle.part.txt').write_text(t)
t=(N/'chassis.part.txt').read_text();t=re.sub(r'  // Une M6 à chaque bout de barre\n  vis_barres[^\n]*\n','',t);(N/'chassis.part.txt').write_text(t)
for n,k in PC.items():
    c,x=n.split('_')[1:];part(n,f'Carrosserie {c} · {dict(arriere="arrière",milieu="milieu",avant="avant")[x]}','PETG','made by print(walls: 3, infill: 15)','#e8e4da',k,round(k.volume()*rho,1),'Collée aux deux autres pièces du même côté. S’imprime debout sur la coupe, avec bordure')
for n,k in GA.items():part(f'support_{n}',f'Support de carrosserie {n.replace("_"," ").replace("arriere","arrière")}','PETG','made by print(walls: 5, infill: 40)','#d97757',big(k),g(big(k),.85),'Clip de la carrosserie et appui de la sonde latérale, une vis M4 dans le lest')
part('vis_carrosserie','Vis de la carrosserie','304 stainless','bought','#7b828a',[('supports',VG,None),('fermeture',visc,None)],11,'Quatre M4 × 12 pour les supports, une M4 imperdable à l’arrière')
# lowered harnesses, charge socket moved out, stop button shortened
def bouge(nom,f):
    for a in noms(nom):save(f(a,solid(N,a)),N/f'{a}.stl.txt')
bouge('prise_charge',lambda a,k:k.translate([0,12.5,0])+(CH if a.endswith('support') else m3.Manifold()))
au=P('arret_urgence');h1=au^bx(100,400,-60,60,0,110);h2=(au^bx(100,400,-60,60,133,300)).translate([0,0,-23]);k=h1+h2;save(k,N/'arret_urgence.stl.txt');print('arrêt',[round(v) for v in k.bounding_box()],len(k.decompose()))
for n in list(PC)+[f'support_{x}' for x in GA]+['vis_carrosserie']:ajouter(n,'chassis','sangles')
print({n:(round(k.volume()*rho),[round(v) for v in k.bounding_box()],len(k.decompose())) for n,k in PC.items()});print('supports',{n:(g(k,.85),len(k.decompose())) for n,k in GA.items()});print('lest',round((haut+bas).volume()*7.85e-6,2),'coque',round(sum(k.volume() for k in PC.values())*rho))
