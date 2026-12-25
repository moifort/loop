"""Last touches on the merged project: thicker inner lips at the cover grooves of S1 and S2, S2 spike cut, closed void of the forearm filled.
Run after fusion of the agents: PROJ=neuf/project"""
import sys
from pathlib import Path
from commun import *
from outils import save,tm,man
OUT=Path(__file__).parent/'project'
bx=lambda x0,x1,y0,y1,z0,z1:m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
big=lambda k:max(k.decompose(),key=lambda q:q.volume())
gr=lambda k,e:U([k]+[k.translate([s*e*(i==j) for j in range(3)]) for i in range(3) for s in(1,-1)])
def ecris(n,k):
    q=sorted(k.decompose(),key=lambda c:-c.volume());print(n,'morceaux',[round(c.volume(),2) for c in q][:6],'avant',round(K(n).volume()),'apres',round(q[0].volume()),flush=True)
    f=OUT/f'{n}.stl.txt';save(q[0].simplify(.01),f)
    for _ in range(4):
        r=man(tm(f))
        if len(r.decompose())==1:break
        save(big(r).simplify(.02),f)
H=m3.Manifold.hull_points
def levre(n,axe,plan,prof,bornes,mine,dents,sortie,joints):
    """pads inside the wall, 2.4 mm in, `prof` deep under the joint plane, 45 deg foot. axe 'x' or 'z' = depth direction"""
    k=M_(n,Q0);ref=k;L=[]
    for (a,b),sg in dents:
        P=[]
        for y,d in((51.3,prof+2.6),(48.7,prof),(48.7,0),(51.3,0)):
            for t in(a,b):P.append([plan+d,sg*y,t] if axe=='x' else [t,sg*y,plan-d])
        L.append(H(np.array(P,float)))
    p=U(L);b=p.bounding_box();boite=bx(b[0]-60,b[3]+60,-60,60,b[2]-60,b[5]+60)
    obst=[]
    for u in uses:
        if u==n or u.startswith(('coque','gaine')):continue
        q=M_(u,Q0)
        if bbx(q.bounding_box(),b,2):obst.append(gr(q^boite,.3));print('   voisin',u)
    for j,(motif,plage) in joints.items():
        for a in plage:
            Q=pose(dict(REST,**{j:a}));obst+=[gr(M_(u,Q)^boite,.5) for u in uses if u.startswith(motif) and bbx(M_(u,Q).bounding_box(),b,2)]
    for u in mine:                       # what comes out through the cover opening
        q=M_(u,Q0)^bx(b[0]-2,b[3]+2,-60,60,b[2]-2,b[5]+2)
        if not q.is_empty():obst+=[q.translate((np.array(sortie)*i).tolist()) for i in np.arange(0,16,.8)]
    p=p-U(obst);p=U([c for c in p.decompose() if c.volume()>25] or [m3.Manifold()]);print(n,'renfort mm3',round(p.volume()),[[round(x,1) for x in c.bounding_box()] for c in p.decompose()])
    r=big(k+p);ecris(n,r)
# S2 : teeth of the cover, xj -> z = 984 - xj
dt=[((984-x-8.5,984-x+8.5),sg) for sg,xs in((-1,(38,58,76)),(1,(20,38,72,86))) for x in xs]
levre('s2_2','x',-279.6,6,None,('mecanisme_j2','moteur_j2'),dt,(-1,0,0),{'j2':(('cables_j2','cables_s3'),range(-110,111,10))})
levre('s1_1','z',742.,6,None,('mecanisme_j1','moteur_j1'),[((62,100),1),((62,100),-1)],(0,0,1),{'j1':(('cables_j1','cables_s2'),range(-110,111,10))})
# closed void of the forearm : its inner shell is dropped
import base64,io
m=tm(P/'avant_bras_2.stl.txt');c=max(m.split(only_watertight=False),key=lambda q:abs(q.volume));print('avant_bras_2',round(m.volume),'->',round(c.volume));save(big(man(c)),OUT/'avant_bras_2.stl.txt')
# arm fork grazed S3 piece 2 at several angles of J3 (0.07 mm3, enough to stall J3) : 0.4 mm of play cut along its travel
b=bx(-60,60,-52,-44,1180,1310);R=[]
for a in range(-81,114,1):
    q=M_('bras',pose(dict(REST,j3=a)));c=q^b
    if not c.is_empty():R.append(gr(c,.3))
k=M_('s3_2',Q0);r=k-U(R);print('s3_2 rogne mm3',round(k.volume()-r.volume(),1));ecris('s3_2',r)
