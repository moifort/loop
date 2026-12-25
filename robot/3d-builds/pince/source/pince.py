"""Hand of Nano, second drawing: one smooth palm with a straight solid fixed finger, an arched moving finger with a rounded nose, two soft gloves.
Same motors, camera, drawer, dock, wires and screws as main_neuf. Frame of the hand: J5 at 0, X to the fingers, Z up."""
import contextlib,gzip,io,sys,os
with contextlib.redirect_stdout(io.StringIO()):
    from main_neuf import *
import sdf,profil
from shapely import Polygon as SP_,box as box_
rrect=lambda x0,x1,z0,z1,q=6:rect(x0,z0,x1,z1).buffer(-q).buffer(q,16)
T10=lambda m:m.translate([SX,0,0])
OUV=float(os.environ.get('OUV',80))                       # travel of J7
XF,LF,RHO,XC,RC,DC,PLAT=176.,12.,10.,158.,45.,2.,14.      # flat of the nose, its radius, cradle
ZP=profil.ZP;BOUT=XF+LF+2.5;EP=2.                          # line of the grip, end of the fingers
PRISE=np.array([XF-4,0,ZP])
rot=lambda m,a:m.translate([-HX,0,-HZ]).rotate([0,-a,0]).translate([HX,0,HZ])
# ================= palm
g=sdf.Grille((70,BOUT+1,-34,34,-34,38),.6)
bride=sdf.cylx(g,70,73.6,31.4,.8)
corps=sdf.boite(g,66,106,-23.8,19.6,-27.6,36,7)
nez7=sdf.boite(g,72,129.9,-17.8,17.8,7.35,36,4.5)
# fixed finger: straight, 13 mm deep at the root, 6 at the tip
YD=8.;PF=[(84,-28.4),(104,-29.2),(128,-28.2),(150,-25.4),(BOUT-2.2,-21.8),(BOUT-2.2,ZP-DC-EP),(100,ZP-DC-EP),(84,-15)]
PL=[(84,-17),(100,-14.5),(118,-10.8),(136,-9.4),(BOUT-2.2,-9.4)];PL=PL+[(x,-y) for x,y in PL[::-1]]
doigtF=sdf.combine(sdf.poly(g.x,g.z,PF),sdf.poly(g.x,g.y,PL),1.8)
cone=(np.hypot(g.y,g.z)-32-1.7*(g.x-71.2))/np.hypot(1,1.7);corps=-sdf.fond(-corps,-cone,4.)          # from the round flange to the square body
ext=sdf.fond(sdf.fond(corps,bride,5.),nez7,.3+4.7*np.clip((30-g.z)/10,0,1))          # flat roof, blended below
ext=np.maximum(ext,71.2-g.x);ext=sdf.fond(ext,doigtF,6.)
plein2=g.solide(ext)+cx(71.2,73.4,32,n=180)+cx(73.4,73.9,31.6,n=180)
XG=140.                                                    # the glove starts here
gant=lambda x0,x1,y,z0,z1:bx(x0,x1,-y,y,z0,z1)
def anneau(e):                                             # what is taken off the finger under the glove: sides and bottom
    c=sdf.Grille((XG,BOUT+3,-12,12,-31,-9),.35);P2=[(XG-2,-26.9+1.3),(150,-25.4+1.3),(BOUT-2.2,-21.8+1.3),(BOUT-2.2,ZP-DC-EP),(XG-2,ZP-DC-EP)]
    d=sdf.combine(sdf.poly(c.x,c.z,P2),sdf.poly(c.x,c.y,np.array(box_(XG-20,-YD,BOUT-2.2,YD).buffer(-4.5).buffer(4.5,16).exterior.coords)[:-1]),1.4)-e
    return c.solide(np.maximum(d,XG-c.x))
noyauF=anneau(0.)
boss=lambda x,z,q,y:m3.Manifold.batch_boolean([m3.Manifold.sphere(q,32).scale([1.6,.55,.9]).translate([x,s*y,z]) for s in(-1,1)],m3.OpType.Add)
BF=boss(150,-18.2,2.4,YD-.2)
pass2=bx(74.4,HX-14,-21.4,-16.8,-10,HZ+3.5)+bx(74.4,86.4,-21.4,-16.6,-10,9.4)+(cx(74.4,79,21.6)^bx(70,80,-40,-1.5,0,40))+(bx(74.4,79,-17,-9,-3.2,8))
vis7=T10(vide7);cav=vis7+T10(fente)+T10(canal)+T10(champ)+pass2+T10(T7)+T10(sol)
cav+=T10(bx(63.75,69.3,-23.4,-2.5,-18.3,-3.7)+bx(90.3,98.2,-60,-18.5,11.4,23.6)+bx(HX-SX-9,HX-SX-4.3,-60,-14,11.4,15)+gache)
toit=T10(exy(np.array(rrect(HX-SX-26,HX-SX+2,-9,9,7).exterior.coords)[:-1],HZ+8,60))
paume2=plein2-(plein2^bx(XG,200,-40,40,-60,6))+(noyauF+BF)
# clearance of the levers, on both sides
R_L=12.;lev2=lambda e:Point(HX,HZ).buffer(R_L+e,64)
paume2-=pz(lev2(.9),17.9,60)+pz(lev2(.9),-60,-17.9)
renfort=bx(73.3,75.9,-9,14.3,-3.2,9.6)+bx(73.3,79.5,-16.6,14.3,-21.8,-18.5)      # behind the camera, out of the way of the drawer
paume2=paume2-cav-toit+renfort
paume2=paume2+T10(moyeu)-T10(vis6)-T10(T6)
fils=[t.translate([SX,0,0])^(cx(71.3,200,60)-cx(0,73.7,RI)) for a,t in gros if a=='j6']
for t in fils:paume2-=t
paume2-=m3.Manifold.batch_boolean([poly(q).extrude(4.8).transform(np.array([[0,0,1,70.2],[1,0,0,0],[0,1,0,0]],float)) for q in(CR.geoms if hasattr(CR,'geoms') else [CR])],m3.OpType.Add)-cx(0,71.2,RI)-bx(60,90,.6,40,0,40)
paume2-=bx(68.2,71.15,-6,9,8.5,16)-cx(60,80,11.9)
tous=paume2.decompose();paume2=max(tous,key=lambda m:m.volume())
# ================= drawer: same slide, door cut in the new shell
tir=((T10(glis)^plein2)+(T10(porte)^plein2^bx(60,106.5,-60,60,-60,60)))^bx(0,200,-60,27,-60,60)
tir=tir+T10(langue+cran)+T10(prise)-T10(balai((0,44,0),at=(HX-SX,0,HZ),j=.25))-U
for t in fils:tir-=t
tir=max(tir.decompose(),key=lambda m:m.volume())
# ================= lower glove, soft
cg=sdf.Grille((XG,BOUT+1,-12,12,-29,-9),.3)
xs=np.linspace(XG-3,BOUT,120);cz=np.where(abs(xs-XC)<RC,np.minimum(ZP-DC+RC-np.sqrt(np.maximum(RC**2-(xs-XC)**2,0)),ZP),ZP)
haut=[(x,z) for x,z in zip(xs,cz)];PG=[(XG-3,-27.05),(150,-25.4),(BOUT-1.5,-21.9),(BOUT,-20.4)]+haut[::-1]
PLB=np.array(box_(XG-20,-9.4,BOUT,9.4).buffer(-5.5).buffer(5.5,16).exterior.coords)[:-1]
gd=sdf.combine(sdf.poly(cg.x,cg.z,PG),sdf.poly(cg.x,cg.y,PLB),1.6)
gantF=cg.solide(np.maximum(gd,XG+.2-cg.x))-anneau(.12)-boss(150,-18.2,2.55,YD-.2)
gantF=max(gantF.decompose(),key=lambda m:m.volume())
# ================= moving finger
mg=sdf.Grille((HX-14,BOUT+1,-24,24,-13,36),.45)
c=np.array([XF,ZP+RHO]);q=np.radians(np.linspace(0,64,20));zt=ZP+PLAT
arc=np.c_[c[0]-RHO*np.sin(q),c[1]-RHO*np.cos(q)];d_=np.array([-np.cos(q[-1]),np.sin(q[-1])]);p_=arc[-1]+d_*(zt-arc[-1,1])/d_[1]
def cote(e=0):                                             # side view of the whole moving finger, closed
    low=np.vstack([[[BOUT-2,ZP]],arc,[p_]])
    return np.vstack([[[BOUT,ZP+2],[BOUT,ZP+6.4],[BOUT-3.2,ZP+9.2]],[[p_[0]+9,zt+9.5],[p_[0]-8,zt+12.6],[p_[0]-20,zt+12.8]],[[HX+R_L*np.cos(t),HZ+R_L*np.sin(t)] for t in np.radians(np.linspace(62,248,24))],[[HX+18,zt+1.2]],low[::-1]])
from scipy.interpolate import splprep as _sp,splev as _se
def doux(P,n=40,s_=0.):
    P=np.array(P,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t,_=_sp(P.T,u=l,s=s_,k=3);return np.array(_se(np.linspace(0,l[-1],n),t)).T
from shapely import LineString as LS_
bas_=doux([(HX+4.6,HZ-11.5),(HX+12,8.4),(HX+21,7.4),(HX+33,5.6),(HX+43,2.2),(p_[0]+3.1,arc[-1,1]+5.2),arc[-1]]);haut_=doux([(HX+4.6,HZ+11.5),(HX+18,25.6),(HX+33,18.6),(HX+47,12.0),(XF-4,8.0),(XF+7,1.8),(BOUT-1.5,-3.6)])
PC=np.array(SP_(np.vstack([bas_,arc[::-1],[[BOUT-2.5,ZP],[BOUT-.4,ZP+1.6],[BOUT,ZP+4.4]],haut_[::-1]])).buffer(0).union(Point(HX,HZ).buffer(R_L,64)).buffer(1.5,16).buffer(-3,16).buffer(1.5,16).exterior.coords)[:-1]
Y1_=24.;PV=[(HX-15,-22.4),(HX+15,-22.4),(HX+25,-20.4),(HX+37,-13.8),(HX+48,-9.9),(HX+56,-9.4),(BOUT-5.5,-9.4)];PV=PV+[(BOUT-5.5+5.5*np.cos(t),3.9*np.sign(np.sin(t))+5.5*np.sin(t)) for t in np.radians([-60,-30,30,60])]+[(x,-y+(Y1_-22.4)*np.clip((HX+40-x)/25,0,1)) for x,y in PV[::-1]]
dm=sdf.combine(sdf.poly(mg.x,mg.z,PC),sdf.poly(mg.x,mg.y,PV),2.0)
brut=mg.solide(dm)
creux=pz(Point(HX,HZ).buffer(21.6,96),-18.3,18.7)           # room for the box of J7 over the whole travel
XN=150.                                                     # the soft sleeve starts here: it covers the whole underside that can meet an object
EG=2.2                                                      # sleeve: even wall, 5 mm of soft under the nose
def noyau(a):
    """Core in X-Z that a sleeve pulled along angle a can leave: every point keeps a free way back to the root."""
    from shapely.affinity import translate as tr_
    P=SP_(PC).buffer(-EG).intersection(box_(XN-30,ZP+5.,BOUT-2.4,60));R=P.union(box_(XN-90,-90,XN-1,90));u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]);Q=P
    for t in np.arange(.5,46,.5):Q=Q.intersection(tr_(R,*(u*t)))
    return max(getattr(Q,'geoms',[Q]),key=lambda g:g.area),P.intersection(box_(XN,-90,300,90)).area
AG=max(range(-36,-15,1),key=lambda a:noyau(a)[0].intersection(box_(XN,-90,300,90)).area);NO,_a=noyau(AG);NO=NO.buffer(-.8,16).buffer(.8,16)
print('gant mobile : se tire à %d°, noyau %.0f mm2 sur %.0f'%(AG,NO.intersection(box_(XN,-90,300,90)).area,_a))
coeur=lambda e:mg.solide(np.maximum(sdf.combine(sdf.poly(mg.x,mg.z,np.array(NO.exterior.coords)[:-1]),sdf.poly(mg.x,mg.y,PV)+EG,1.2)-e,XN-4-mg.x))
nezm=(brut-creux)^bx(XN,200,-30,30,-60,60)
boy_=9.5;BM=boss(XN+9,ZP+20,2.2,boy_)
doigt2=brut-creux-nezm+(coeur(0.)^(brut+bx(XN,200,-30,30,-60,60)))+BM
doigt2-=T10(poser('J7 doigt b','M3x5 bombée',*SM3,[(a,-20.7,b) for a,b in C4],RET,(HX-SX,0,HZ))+poser('J7 palier b','M3x5 bombée',*SM3,[(a,-20.3,a) for a in(-HOLE,HOLE)],np.eye(3),(HX-SX,0,HZ)))+cy(10,30,3.0,HX,HZ)+cy(-30,-10,3.0,HX,HZ)
VIS.pop('J7 doigt b');VIS.pop('J7 palier b')
doigt2=max(doigt2.decompose(),key=lambda m:m.volume())
gantM=((brut-creux)^bx(XN+.2,200,-30,30,-60,60))-coeur(.12)-boss(XN+9,ZP+20,2.35,boy_)
gantM=max(gantM.decompose(),key=lambda m:m.volume())
# wrist: J5 folds to -100 (was -95) so that the longer fingers clear S1; the second half of the forearm gets 0.6 mm there
_r5=pickle.load(open('repli5.pkl','rb'));REPLI5=m3.Manifold(m3.Mesh(_r5[0].astype('f4'),_r5[1].astype('u4'))).mirror([1,0,0])
poignet2=D['poignet']-REPLI5
poignet2=max(poignet2.decompose(),key=lambda m:m.volume())
N2=dict(poignet=poignet2,paume=paume2,tiroir=tir,doigt=doigt2,gant_fixe=gantF,gant_mobile=gantM)
v=lambda a,b:round((a^b).volume(),1)
if __name__=='__main__':
    pass
    for n,k in N2.items():
        b=k.bounding_box();print(f'{n:12} corps {len(k.decompose())} genre {k.genus()} cm3 {k.volume()/1e3:.1f}',[round(x,1) for x in b])
    autres={n:D[n] for n in('capot','avant','camera','m5','m6','m7','horn5','horn6','horn7','dock_f','dock_m','filc')}
    pickle.dump(dict(p={n:mesh(k) for n,k in {**N2,**autres}.items()},avant={n:mesh(D[n]) for n in('paume','tiroir','doigt','poignet')},fils=[mesh(t) for t in fils],cables=[(a,c,np.array(t.vertices),np.array(t.faces)) for a,c,t in cables],vis={k:[(r,mesh(a),mesh(b)) for r,a,b in L] for k,L in VIS.items()},HX=HX,HZ=HZ,L0=L0,PRISE=PRISE,XM=XM,ZP=ZP,verrou=mesh(VERROU),plein=dict(paume=mesh(bx(84,200,-14,14,-40,-14.5)))),gzip.open('pince.pkl.gz','wb'))
