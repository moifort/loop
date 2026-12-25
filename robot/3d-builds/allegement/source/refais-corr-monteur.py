"""Fixes from the assembler's review, on the merged project: J2-S3 screw reachable, S3 nuts pressed in from inside, foot socket that really clips, room behind the charging plug, tie slits in S3."""
from commun import *
from outils import save,tm,man,solid as so
from pathlib import Path
OUT=Path(__file__).parent/'project'
bx=lambda x0,x1,y0,y1,z0,z1:m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
big=lambda k:max(k.decompose(),key=lambda q:q.volume());H=m3.Manifold.batch_hull
gr=lambda k,e:U([k]+[k.translate([s*e*(i==j) for j in range(3)]) for i in range(3) for s in(1,-1)])
def ecris(n,k,avant):
    q=sorted(k.decompose(),key=lambda c:-c.volume());print(n,[round(c.volume(),1) for c in q][:5],'avant',round(avant.volume()),flush=True)
    f=OUT/f'{n}.stl.txt';save(q[0].simplify(.01),f)
    for _ in range(4):
        r=man(tm(f))
        if len(r.decompose())==1:break
        save(big(r).simplify(.02),f)
# ---- S3 piece 1
k0=k=K('s3_1');d=np.array([.8660254,0,.5]);h=np.array([-226.9,2,1013.9])+d*14.5
trou=cylindre(h-d*1.,d,24,6.5,64);print('peau percee',round((k^trou).volume()));k=k-trou
for c in K('vis_s3').decompose():
    b=c.bounding_box();sg=1 if b[1]>0 else -1;o=((b[0]+b[3])/2,(b[2]+b[5])/2);y0,y1=sorted((sg*48.75,sg*42.));n0,n1=sorted((sg*48.75,sg*46.))
    plein=m3.Manifold.cylinder(sg*0+4.,5.6,5.6,48).rotate([-90,0,0]).translate([o[0],(44.7 if sg>0 else -48.7),o[1]])
    ecrou=c^bx(-300,0,*sorted((sg*48.2,sg*46.2)),900,1300)
    s=ecrou.transform(np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0.]])).project().offset(.08,m3.JoinType.Miter,4)
    L=6.9;hexa=s.extrude(L).transform(np.array([[1,0,0,0],[0,0,-1,(48.7 if sg>0 else -41.8)],[0,1,0,0.]]))
    k=(k+plein)-hexa-cylindre([o[0],b[1]-2,o[1]],[0,1,0],16,2.2,32)
# pair of slits for a tie, in the floor of the channel, between the J2 opening and the first finger window
t=np.radians(20.9);e=np.array([np.sin(t),0,np.cos(t)]);r=np.array([-np.cos(t),0,np.sin(t)])
for u in(249.,277.):
    c=np.array([0,0,984.])+r*u;p=[c+e*a+r*q+[0,y,0] for a in(-3,3) for q in(-1.3,1.3) for y in(-36,-26)];k=k-m3.Manifold.hull_points(np.array(p))
ecris('s3_1',k,k0)
# ---- foot socket. Window of the right bracket: X 138..167, Z 57..152, plate Y -61.2..-57.2
pg=so(Path(D)/'../live/project','prise_pied_fixe_poignee')
eq=gr(M_('equerre_droite',Q0),.12)
f=bx(133.5,164.8,-63.1,-61.4,96,109)+bx(143.2,164.8,-63.1,-61.4,104,138)+bx(164,171.5,-62.4,-61.4,104,138)     # flange outside
c=bx(153,166.8,-61.5,-57,104,138)+bx(160.5,166.8,-61.4,-57.4,57.2,151.8)                                           # core and rail to both ends of the window : no slide along Z
fix=H([bx(160,166.8,-57.4,-56.9,106,136),bx(160,171,-56.9,-54.2,106,136)])                                         # fixed lip behind the plate
lame=bx(138.4,140.4,-62.,-54.2,104,135)                                                                             # leaf 2 mm thick, 26 mm free
croc=H([bx(138.4,138.6,-56.9,-54.2,127,135),bx(137.,137.1,-56.9,-56.3,127,135)])                                   # hook 1.4 mm
gus=U([H([bx(147,153.2,-63.2,-61.4,z,z+3),bx(152.8,153.2,-80,-61.4,z,z+3)]) for z in(112.2,126.2)])
q=pg+f+c+fix+lame+croc+gus
mob=[n for n in uses if n!='prise_pied_fixe' and bbx(M_(n,Q0).bounding_box(),q.bounding_box(),1)]
print('voisins pied',[(n,round((q^M_(n,Q0)).volume(),1)) for n in mob])
q=q-(eq-0*eq if 0 else eq);q=q-U([gr(M_(n,Q0),.2) for n in mob if n in('cassette_avant','prise_pied_mobile','cables_socle','nappe_tronc','usb_pied') and (f+c+fix+lame+croc).__xor__(M_(n,Q0)).volume()>0] or [m3.Manifold()])
ecris('prise_pied_fixe_poignee',q,so(P,'prise_pied_fixe_poignee'))
# ---- charging plug : the post stops behind the right body, lugs and wires get out
a=K('support_avant_gauche');ecris('support_avant_gauche',a-bx(166,182.9,100,121.5,111,131)-bx(166,195,100,121.5,126.5,131),a)
# ---- computer drawer : two feet under its lower edge
a=K('flanc_droit');p=U([bx(x,x+5,-83.6,-77.5,62.,67.6) for x in(66,108)]);print('pieds chocs',[(n,round((p^M_(n,Q0)).volume(),1)) for n in uses if n!='flanc_droit' and bbx(M_(n,Q0).bounding_box(),p.bounding_box())]);ecris('flanc_droit',a+p,a)
