"""One handle at J1 and one at J2: two XT30(2+2) of crossed genders, USB-C between them, on the existing wires."""
from ecrire import *
from pog import Q,T,ang
F=json.load(open('fils_r.json'))
u=[x for x in F if x['body']=='s2' and x['n']==0 and len(x['pts'])>50][0];pu=np.array(u['pts']);A=np.array([ang(p) for p in pu])
x=load(LIVE,'prises_xt');cs=[c for c in x.split() ]
for c in cs:print('xt',c.bounds.round(1).tolist())
cx=[c.vertices.mean(0) for c in cs]
cen=[(c.bounds[0]+c.bounds[1])/2 for c in cs];ac=np.mean([ang(c) for c in cen]);print('angle',ac)
i=np.argmin(abs(A-ac));pc=pu[i]
# repère de la prise : d le long du fil, y, n
a=np.radians(ac);d=np.array([np.sin(a),0,np.cos(a)]);d=d if d@(pu[i+4]-pu[i-4])>0 else -d;print('axe',d.round(3),'fil',((pu[i+4]-pu[i-4])/np.linalg.norm(pu[i+4]-pu[i-4])).round(3))
n=np.cross(d,[0,1,0]);C=np.mean(cen,0)
M=lambda k,c:k.transform(np.c_[d,[0,1,0],n,c])
def bloc(L,ey,en,c,dd=0):return M(m3.Manifold.cube([L,ey,en],True).translate([dd,0,0]),c)
usb_m=bloc(17,12.3,6.7,pc,-9.5);usb_f=bloc(17,12.3,6.7,pc,9.5);usb=usb_m+usb_f+bloc(6,8.3,2.5,pc)
xt=U([man(c) for c in cs])
off=[(c-C)@n for c in cen];print('entraxe',np.round(off,1),'usb n',round((pc-C)@n,1),'y',round(pc[1],1))
# corps : une plaque extérieure et deux flancs par moitié, prises collées dedans
tout=[(c-C)@n for c in cen]
moit=[]
for s in(-1,1):
    b=bloc(8,21,42,C+np.array([0,.5,0]),s*11)+bloc(8,17,10,np.r_[C[0],pc[1],C[2]]+n*((pc-C)@n),s*11)
    # languette de tirage : anse souple qui sort de 14 mm vers l'extérieur du tube
    b-=U([gr(M(m3.Manifold.cube([60,17.1,8.6],True),c0),.1) for c0 in cen])+bloc(60,12.6,7.0,pc)
    moit.append(big(b))
for b in moit:print('demi-poignée',round(b.volume()),[round(v,1) for v in b.bounding_box()])
s21=solid(N,'s2_1');tot=U(moit)+usb+xt
print('dans s2_1',round((tot^s21).volume(),1),[round(v) for v in (tot^s21).bounding_box()] if (tot^s21).volume()>1 else '')
for q in('cables_s2','moyeu_j1','s2_2','index_j1','couvercle_j1','s1_4','mecanisme_j1','cables_j1_9','cables_j1_5'):
    v=P(q)^U(moit)
    if v.volume()>.5:print('  poignée',q,round(v.volume(),1),[round(t) for t in v.bounding_box()])
pickle=__import__('pickle');mm=lambda k:(tri(k).vertices,tri(k).faces)
pickle.dump(dict(m=[mm(b) for b in moit],usb=mm(usb),d=d,n=n,C=C,pc=pc),open('pog.pkl','wb'))
