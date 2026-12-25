"""Strength of the new hand. ef1.py part torque voxel walls infill [solid=1] [case]"""
import sys,os
from charge import *
import ef
q,T,h,w,inf=sys.argv[1],*map(float,sys.argv[2:6]);sys.argv=[a for a in sys.argv if a!='--flanc'] if False else sys.argv;pl=len(sys.argv)>6 and sys.argv[6]=='1';cas=sys.argv[7] if len(sys.argv)>7 else 'pince'
X=PRISE[0];F=T/(X-HX)*1e3;jeu=.35
if q=='paume':
    x1,x2=HX+6,HX-29;F2=F*(X-x1)/(x1-x2);F1=F+F2;e=jeu+h
    mot=bx(HX-35.2,HX+10.2,-14.4,14.4,HZ-12.4,HZ+12.4);cale=bx(HX-2,HX+10,-14.4,14.4,HZ+12.3,HZ+12.4+e)+bx(HX-35,HX-23,-14.4,14.4,HZ-12.4-e,HZ-12.3)
    hub=lambda P:(P[:,0]<XM+18.7+1.2)&(np.hypot(P[:,1],P[:,2])<10)
    av=lambda P:(abs(P[:,0]-x1)<3)&(abs(P[:,1])<14.3)&(abs(P[:,2]-HZ)<12.3);ar=lambda P:(abs(P[:,0]-x2)<3)&(abs(P[:,1])<14.3)&(abs(P[:,2]-HZ)<12.3)
    bt=lambda P:(abs(P[:,0]-X)<6)&(P[:,2]>ZP-4-1.2)&(P[:,2]<ZP)
    L=dict(pince=[(av,(0,0,F1)),(ar,(0,0,-F2)),(bt,(0,0,-F))],cote=[(bt,(0,30.,0))],haut=[(bt,(0,0,30.))],choc=[(bt,(-60.,0,-30.))],torsion=[(lambda P:bt(P)&(P[:,1]>4),(0,0,-60.)),(lambda P:bt(P)&(P[:,1]<-4),(0,0,60.))])[cas]
    ef.calc(S['paume'],h,w*.42,inf,(0,1,0) if '--flanc' in sys.argv else (0,0,1),[(hub,(0,1,2))],L,nom=f'paume {cas} {T} N.m {w:.0f} parois {inf:.0f} % plein={pl}',plus=[(mot,20000.),(cale,20000.)] if cas=='pince' else [],plein=(bx(84,200,-15,15,-40,-14.4)+m3.Manifold.cylinder(14,22,22,64).rotate([0,90,0]).translate([62,0,0])) if pl else None,ignore=lambda c:c[:,0]<XM+18.7+2.5)
elif q=='poignet':
    # J6 is a stiff block in its pocket; the hand is a stiff bar up to the grip point. Held by the horn (y > 0) and the idler of J5
    m6=S['m6'];e=.55;B6=m3.Manifold.batch_boolean([m6.translate(t) for t in((e,0,0),(-e,0,0),(0,e,0),(0,-e,0),(0,0,e),(0,0,-e),(0,0,0))],m3.OpType.Add);b6=m6.bounding_box()
    barre=m3.Manifold.cylinder(PRISE[0]+6-b6[3]+4,9,9,40).rotate([0,90,0]).translate([b6[3]-4,0,0]);bt=lambda P:P[:,0]>PRISE[0]-4
    r5=lambda P:np.hypot(P[:,0],P[:,2]);b=S['poignet']
    ho=lambda P:(P[:,1]>18.2)&(P[:,1]<20.4)&(r5(P)<10);dem=os.environ.get('DEMI');pa=lambda P:(P[:,1]<-30.)&(r5(P)<24.6)&((P[:,0]<-9) if dem=='dos' else (P[:,0]>9) if dem=='av' else True)
    L=dict(haut=[(bt,(0,0,30.))],cote=[(bt,(0,30.,0))],choc=[(bt,(-60.,0,-30.))],torsion=[(lambda P:bt(P)&(P[:,1]>6),(0,0,-T/.0137/2)),(lambda P:bt(P)&(P[:,1]<-6),(0,0,T/.0137/2))])[cas]
    up=dict(x=(1,0,0),y=(0,1,0),z=(0,0,1))[os.environ.get('UP','x')]
    ef.calc(b,h,w*.42,inf,up,[(ho,(0,1,2))]+([] if os.environ.get('NOPA') else [(pa,(0,) if dem else (0,2))]),L,nom=f'poignet {dem} {cas} {w:.0f} parois {inf:.0f} %',plus=[(B6,20000.),(barre,60000.)])
else:
    r=lambda P:np.hypot(P[:,0]-HX,P[:,2]-HZ)
    cot=lambda P:(P[:,1]>18.4)&(r(P)<9.5)&(P[:,1]<20.4);pal=lambda P:(P[:,1]<-18.)&(r(P)<9.5)&(P[:,1]>-20.4)
    b=S['doigt'];zb=lambda P:P[:,2].min();nz=lambda P:(lambda w:w&(P[:,2]<P[w,2].min()+4.5))(abs(P[:,0]-X)<6)  # underside of the core, below the grip point
    L=dict(pince=[(nz,(0,0,F))],cote=[(nz,(0,30.,0))],choc=[(nz,(-60.,0,30.))])[cas]
    ef.calc(b,h,w*.42,inf,(0,1,0),[(cot,(0,1,2)),(pal,(0,2))] if cas=='cote' else [(cot,(0,1,2))],L,nom=f'doigt {cas} {T} N.m F {F:.0f} N {w:.0f} parois {inf:.0f} %')
