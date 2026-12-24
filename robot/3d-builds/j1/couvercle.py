"""Nano S, J1: keep the tube section over the motor. Trims S1 to the 112 x 96 tube, moves the three M4 inside it and
adds a load-bearing printed cover, clamped by the same screws. J2 is the mirror image of J1: it is worked on in the axes of J1, then sent back.
Usage: couvercle.py <3D Builds project> <output folder> [1|2]"""
import sys;OUT=sys.argv[2];AX=int((sys.argv+['1'])[3]) if len(sys.argv)>3 else 1;sys.path.insert(0,__file__.rsplit('/',1)[0])
from fk import *
from shapely import box as sbox,Polygon as SP
from shapely.geometry.polygon import orient
OUT=Path(OUT);OUT.mkdir(exist_ok=True)
U=lambda *k:m3.Manifold.batch_boolean([x for x in k if x is not None],m3.OpType.Add)
HU=m3.Manifold.hull_points
A_=np.eye(4)[:3] if AX==1 else np.array([[0,0,-1,984.],[0,1,0,0],[-1,0,0,462.]]);B_=np.linalg.inv(np.vstack([A_,[0,0,0,1]]))[:3]
NM=dict(s1='s1_1',voisin='s1_2',vis='vis_s1',prise='prise_s1',fix='s1_1',joint='j1',boucle='cables_j1',mob=['s2_1','moyeu_j1','index_j1','vis_j1s2','prises_j1'],course=range(-180,181,12))
if AX==2:NM=dict(s1='s2_2',voisin='s2_1',vis='vis_s2',prise='prise_s2',fix='s2_2',joint='j2',boucle='cables_j2',mob=['s3_1','moyeu_j2','index_j2','vis_j2s3','prises_j2'],course=range(-110,111,10))
def L(n):return solid(mesh([n+'.stl']))[0].transform(A_)
def box(x0,x1,y0,y1,z0,z1):return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def fr_(a):t=np.radians(a);return np.array([-np.cos(t),0,np.sin(t)])
pos=lambda a,u,y:np.array([0,y,462.])+(261+u)*fr_(a)
def tore(poly,a0,a1,st=1.25):
    A=np.linspace(a0,a1,max(2,int(np.ceil(abs(a1-a0)/st))+1));R=[[pos(a,*p) for p in poly] for a in A]
    return U(*[HU(np.array(R[i]+R[i+1])) for i in range(len(A)-1)])
RR=lambda d:list(sbox(-48+d,-56+d,48-d,56-d).buffer(-(24-d)).buffer(24-d,16).exterior.coords)[:-1]
def ext(g,y0,y1):
    h=orient(g);return m3.CrossSection([np.array(h.exterior.coords)[:-1]]).extrude(y1-y0).transform(np.array([[1,0,0,0],[0,0,1,y0],[0,1,0,0]],float)) if 0 else m3.CrossSection([np.array(h.exterior.coords)[:-1]]).extrude(y1-y0).transform(np.array([[1,0,0,0],[0,0,-1,y1],[0,1,0,0]],float))
cz=lambda r,x,y,z0,z1,n=48:m3.Manifold.cylinder(z1-z0,r,r,n).translate([x,y,z0])
hexa=lambda x,y,r,z0,z1:m3.Manifold.cylinder(z1-z0,r,r,6).rotate([0,0,30]).translate([x,y,z0])
def grow(k,d):
    out=[]
    for c in k.decompose():
        m=tri(c);m.merge_vertices();g=m.copy();g.vertices=m.vertices+m.vertex_normals*d;q=one(g);out.append(q if q is not None else c)
    return U(*out)
W0=pose(REST)
def G(n,W=W0):
    f,mir=uses[n];k=solid(mesh(MF[f][1]))[0];return (k.mirror([0,1,0]) if mir else k).transform(W[n][:3]).transform(A_)
def save(n,k):
    k=k.transform(B_);m=tri(k.simplify(.02));m.merge_vertices();(OUT/f'{n}.stl.txt').write_text(base64.b64encode(m.export(file_type='stl')).decode())
    d=sorted((round(c.volume()) for c in k.decompose()),reverse=True);print(n,round(k.volume()/1e3,1),'cm3',np.round(k.bounding_box(),1).tolist(),d[:12]);return k
def memo(n,f):
    p=OUT/f'_{n}{AX}.npz'
    if not p.exists():
        m=f().to_mesh();np.savez(p,v=m.vert_properties[:,:3],t=m.tri_verts)
    d=np.load(p);g=m3.Mesh(d['v'].astype(np.float32),d['t'].astype(np.uint32));g.merge();return m3.Manifold(g)
# ---- inputs
old=L(NM['s1']);mec=L(f'mecanisme_j{AX}');mo=G(f'moteur_j{AX}');vis=L(NM['vis']);prise=G(NM['prise'])
cab=memo('cab',lambda:U(*[G(n) for n in uses if n.startswith('cables_') and not n.startswith('cables_socle')]));soc=memo('soc',lambda:G('cables_socle'))
fils=memo('fils',lambda:grow(U(cab,soc),.6))
Z0=742.;ZT=748.;XP=101.5;EP=5.
TUBE=tore(RR(0),86,136);IN=lambda d:tore(RR(d),84,138)
V=[(22.,-48.,'g'),(57.,48.,'d'),(89.,-47.5,'ar')]   # the three M4, all inside the tube
# cables of the J1 loop over its full travel, seen from S1
def _bal():
    o=[]
    for q in NM['course']:
        X=pose({**REST,NM['joint']:q});o+=[G(n,X) for n in uses if n.startswith(NM['boucle'])]
    return U(*o)
BAL=memo('bal',_bal);BALg=memo('balg',lambda:grow(BAL,.6));print(f'boucle J{AX} balayée',np.round(BAL.bounding_box(),1).tolist())
# ---- motor cartridge: same front disc and rear stirrup, plate cut back inside the cover wall
parts=mec.decompose();cart0=max(parts,key=lambda c:c.volume());rest=[c for c in parts if c.volume()!=cart0.volume()]
ZR=736.                                              # lower seat of the rear screw, under the falling skin
lim=IN(EP+.35)
plat=cart0+box(15.5,56,-50.4,-44,Z0+.05,ZT)+box(49,65,20,50.4,Z0+.05,ZT)
plat=plat^U(box(-9,110,-50.55,50.55,ZT-6.05,800),box(-9,110,-49.9,42,600,ZT-6))
tab=box(81.6,96.5,-50.3,-38.5,ZR+.05,ZT)+box(62,96.5,-50.3,-38.5,Z0+.05,ZT)
cart=(plat+tab)^lim
cart=cart-box(4,30,-60,-50.55,600,800)
# ---- S1: trimmed to the tube, thin cheek thickened inwards, a seat under each screw
sup=box(36,99,-56,-50.05,706,Z0)+box(82.4,99,-56,-37.5,708,Z0)
ouv=ext(SP([(-90,Z0),(XP,Z0),(XP,900),(-90,900)]).buffer(-12).buffer(12).union(sbox(-90,Z0,XP-20,900)),-90,90)
fill=box(15.5,36,-56,-41.9,706,Z0)-m3.Manifold.cylinder(60,42.3,42.3,96).rotate([0,90,0]).translate([0,0,723])
s1=(old+sup+fill)^TUBE
# old holes and nut slots of the three screws are filled, then cut again at the new places
for x,y in((57.,49.),):s1=s1+(box(x-5,x+5,43.2,56,712,Z0)^TUBE)
s1=s1-ouv
haut=lambda k,c,z:k.project().offset(c,m3.JoinType.Round,2.,16).extrude(800-z).translate([0,0,z])
MOB=U(cart,mo,*rest)
sw=[]
for k,z in((mo^box(0,33.4,-60,60,600,800),723.),(mo^box(27.8,90,-60,60,600,800),722.),(tab,ZR+.05),(cart^box(30,37,-34,34,600,800),723.),(cart^box(60,120,-45,45,600,735.9),701.),(U(*[c for c in rest if c.volume()>1500]),723.)):sw.append(haut(k,.5,z))
s1=s1-box(32.3,37.1,-50.4,-40,735.5,742.1)-U(*sw)-grow(mo,.35)-fils-BAL
# ---- cover: the missing part of the tube
ouv0=ouv;ouv=ouv^ouv.translate([-.15,0,.0]);TH=box(4.4,120,-90,90,Z0,900)^ouv
cov=((TUBE-IN(EP))^TH)
col=[]
HEAD={}
for x,y,n in V:
    zb=ZT if n!='ar' else 743.0
    col.append(cz(6.2,x,y,zb,800));HEAD[n]=zb+4. if n!='ar' else 745.7
cov=cov+(U(*col)^TUBE^ouv)
cart=cart-box(81.5,99,-60,-30,743.0-.05,800)-BALg-fils
# feather the inner corner of the wall onto its seat, two ribs across the vault
for x in(66.,82.):cov=cov+((tore(RR(EP-.3),86,130)-tore(RR(EP+3.5),86,130))^box(x-2,x+2,-90,90,ZT+.4,900)^TH)
if AX==2:   # the motor plug faces the cover: 3 mm wall and no rib above its wire
    cov=cov-(IN(3.)^m3.CrossSection([np.array(orient(sbox(70,-40,99,-5).buffer(-5).buffer(5)).exterior.coords)[:-1]]).extrude(60).translate([0,0,Z0+4]))
    cov=cov+(U(col[2])^TUBE^ouv)
# J1 or J2 engraved 0.8 mm inside, between the ribs: the two covers are mirror images
from shapely import LineString as LS,union_all
from shapely.geometry import MultiPolygon as MP
def mot(n,h=8.,e=1.9):
    J_=[(0,1.6),(.8,.4),(2.2,0),(3.6,.4),(4.4,1.6),(4.4,h)];D={1:[(1,h-1.8),(2.8,h),(2.8,0)],2:[(0,h-1.6),(1,h-.4),(2.5,h),(4,h-.4),(4.8,h-1.8),(4.6,h-3.2),(0,0),(5,0)]}[n]
    return union_all([LS(J_).buffer(e/2,4),LS([(x+7.5,y) for x,y in D]).buffer(e/2,4)])
def grave(n):
    from shapely.affinity import affine_transform
    s=1 if n==1 else -1;q=affine_transform(mot(n),[0,1,s*1.35,0,70.,14 if n==1 else 31]);P=[]
    for g in getattr(q,'geoms',[q]):
        g=orient(g);P+=[np.array(r_.coords)[:-1] for r_ in (g.exterior,*g.interiors)]
    return m3.CrossSection(P).extrude(90).translate([0,0,ZT+.5])
av=cov.volume();cov=cov-(grave(AX)^IN(EP-.8));print('gravure mm3',round(av-cov.volume(),1),'peau restante mm',EP-.8)
# teeth: vertical, they carry the shear along the seam between cover and cheeks
D=[];DF=[]
for s,xs in((-1,(38,58,76)),(1,(20,38,72,86))):
    for x in xs:
        y0,y1=(51.9,54.1);y0,y1=(min(s*y0,s*y1),max(s*y0,s*y1))
        D.append(HU(np.array([(X,Y,z) for X in(x-6,x+6) for Y in(y0,y1) for z in(Z0-1.8,Z0+1)]+[(X,Y,Z0-3) for X in(x-5.2,x+5.2) for Y in(y0+.6,y1-.6)])))
        DF.append(box(x-6.15,x+6.15,y0-.15,y1+.15,Z0-3.4,Z0+2))
cov=cov+U(*D)
s1=s1-U(*DF)
trous=[];nuts=[];vs=[]
for x,y,n in V:
    zh=HEAD[n];zn=717. if n!='ar' else 723.
    trous.append(cz(2.25,x,y,700,800));cov=cov-cz(4.2,x,y,zh,800)
    s=-1 if y<0 else 1
    nuts.append(hexa(x,y,4.2,zn-.1,zn+3.4)+box(x-3.65,x+3.65,min(y,s*90),max(y,s*90),zn-.1,zn+3.4)+cz(2.2,x,y,zn-6,Z0))
    vs.append(cz(2,x,y,zn-3,zh)+cz(3.5,x,y,zh,zh+(2.8 if n=='ar' else 4))-cz(1.6,x,y,zh+1.2,zh+9,6)+hexa(x,y,4.04,zn,zn+3.2))
T=U(*trous);cov=cov-T;cart=cart-T;s1=s1-U(*nuts)
# lane of the rolling cable loop: real radius at each depth, not a plain cylinder
_v=np.array(BAL.to_mesh().vert_properties)[:,:3];_r=np.hypot(_v[:,1],_v[:,2]-723);LANE=[]
for x in range(4,62,2):
    k=(abs(_v[:,0]-x-1)<2.2)
    if k.any():LANE.append((x,_r[k].max()+.7));cov=cov-m3.Manifold.cylinder(2.01,LANE[-1][1],LANE[-1][1],120).rotate([0,90,0]).translate([x,0,723])
print('voûte au-dessus de la boucle, mm',[(x,round(462+np.sqrt(309**2-(x+2)**2)-723-q,1)) for x,q in LANE][::3])
# tail: closes the notch the motor lock needs to come out, same thickness as the skin of S1
NO=lambda d:m3.CrossSection([np.array(orient(sbox(70,-11.5+d,112.5-d,11.5-d).buffer(-3).buffer(3)).exterior.coords)[:-1]]).extrude(80).translate([0,0,Z0-2])
s1=s1-NO(0)
cov=cov+((TUBE-IN(4.2))^NO(.2)^box(97,120,-60,60,Z0-2,800))
cov=cov-BALg-grow(U(*rest),.5)-grow(mo,.5)
big=lambda k:max(k.decompose(),key=lambda c:c.volume())
print('morceaux perdus',[[round(c.volume(),1) for c in k.decompose()][:9] for k in(s1,cov,cart)])
s1,cov,cart=big(s1),big(cov),big(cart)
vk=[c for c in vis.decompose() if not c.bounding_box()[5]>742.5 and not(c.bounding_box()[2]>712 and c.bounding_box()[5]<722 and c.bounding_box()[0]<95 and abs(c.bounding_box()[1])>40 and c.bounding_box()[3]<95)]
print('vis gardées',len(vk),'sur',len(vis.decompose()))
R={NM['s1']:s1,f'couvercle_j{AX}':cov,f'mecanisme_j{AX}':U(cart,*rest),NM['vis']:U(*vk,*vs)}
for n,k in R.items():save(n,k)
# ---- checks
print('hors du tube, mm3',{n:round((k^box(4,140,-90,90,600,800)-tore(RR(-.02),84,138)).volume(),1) for n,k in dict(s1=s1,couvercle=cov,cartouche=cart,vis=U(*vs)).items()})
N=dict(s1=s1,couvercle=cov,cartouche=cart,rest=U(*rest),vis=U(*vs),moteur=mo,cables=U(cab,soc),prise=prise,s1_2=L(NM['voisin']),s2=U(*[G(n) for n in NM['mob']]))
K=list(N)
for i in range(len(K)):
    for j in range(i):
        w=N[K[i]]^N[K[j]]
        if w.volume()>.5:print('  conflit',K[j],K[i],round(w.volume(),1),np.round(w.bounding_box(),1).tolist())
oldN=dict(s1=old,meca=mec)
print('référence avant',[(a,b,round((A^B).volume(),1)) for a,A in oldN.items() for b,B in(('moteur',mo),('cables',N['cables']),('prise',prise),('s2',N['s2'])) if (A^B).volume()>.5],'s1/meca',round((old^mec).volume(),1))
for h in(1,3,6,12,25,40,60):
    t=cov.translate([0,0,h]);c=U(cart,mo,*rest).translate([0,0,h])
    print('levée',h,'couvercle',round((t^U(s1,cart,mo,N['s2'],N['cables'])).volume(),1),'cartouche/S1',round((c^s1).volume(),1),'cartouche/s2+câbles',round((c^U(N['s2'],N['cables'])).volume(),1),end=' | ')
print()
for h in(3,12,40):print('  avant : levée',h,round((U(mec,mo).translate([0,0,h])^old).volume(),1),round((U(mec,mo).translate([0,0,h])^U(N['s2'],N['cables'])).volume(),1),end=' |')
w=U(cart,mo,*rest).translate([0,0,6])^s1;print('accroche',[(round(c.volume(),1),np.round(c.bounding_box(),1).tolist()) for c in w.decompose() if c.volume()>.3])
w=cart^s1;print('appui',[(round(c.volume(),2),np.round(c.bounding_box(),1).tolist()) for c in w.decompose() if c.volume()>.1])
drv=U(*[cz(3.5,x,y,HEAD[n]+4.2,HEAD[n]+94) for x,y,n in V]);print('tournevis Ø7x90',{n:round((drv^k).volume(),1) for n,k in N.items() if (drv^k).volume()>.5})
print('boucle balayée contre couvercle/S1',round((BAL^cov).volume(),1),round((BAL^s1).volume(),1),round((BAL^cart).volume(),1))

peau=(TUBE-IN(1.))^box(4.6,130,-90,90,Z0+.2,800)
print('peau manquante au-dessus de Z742, mm3 sur',round(peau.volume()),[(round(c.volume(),1),np.round(c.bounding_box(),1).tolist()) for c in (peau-U(s1,cov)).decompose() if c.volume()>3])
m=tri(cov);print('surface couvercle cm2',round(m.area/100),'volume',round(cov.volume()/1e3,1))

pr=U(*[c for c in prise.decompose() if 60<c.bounding_box()[0]<80]);print('prise moteur',np.round(pr.bounding_box(),1).tolist(),'libre sous la voûte, mm',round(462+np.sqrt((309-EP)**2-77**2)-pr.bounding_box()[5],1),'jeu couvercle/fils',round(cov.min_gap(U(cab,soc),10),2),'couvercle/prise',round(cov.min_gap(prise,20),1),'vis/fils',round(U(*vs).min_gap(U(cab,soc),10),2))
doigt=box(62,87,-34,9,ZT if AX==2 else 690,800);print('doigts sur la prise, couvercle ôté : gêne',{n:round((doigt^k).volume(),1) for n,k in dict(s1=s1,cartouche=cart,s2=N['s2']).items()})
