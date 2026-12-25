"""Strength of the current hand (main_neuf)."""
import sys,contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from main_neuf import *
import ef
T_=float(sys.argv[2]);L=PRISE[0]-HX;F=T_/L*1e3;quoi=sys.argv[1];h=float(sys.argv[3]) if len(sys.argv)>3 else .8
print(quoi,'couple %.2f N.m, force aux doigts %.0f N, bras %.1f mm'%(T_,F,L))
if quoi=='paume':
    # J7 is a stiff block: it only pushes, up at the front of the roof and down at the back of the floor
    x1,x2=HX+6,HX-29;F2=F*(PRISE[0]-x1)/(x1-x2);F1=F+F2;e=jeu+h
    mot=bx(HX-35.2,HX+10.2,-14.4,14.4,HZ-12.4,HZ+12.4)
    cale=bx(HX-2,HX+10,-14.4,14.4,HZ+12.3,HZ+12.4+e)+bx(HX-35,HX-23,-14.4,14.4,HZ-12.4-e,HZ-12.3)
    hub=lambda P:(P[:,0]<XM+18.7+1.2)&(np.hypot(P[:,1],P[:,2])<10)
    av=lambda P:(abs(P[:,0]-x1)<3)&(abs(P[:,1])<14.3)&(P[:,2]>HZ-13)&(P[:,2]<HZ+13)
    ar=lambda P:(abs(P[:,0]-x2)<3)&(abs(P[:,1])<14.3)&(P[:,2]>HZ-13)&(P[:,2]<HZ+13)
    bout_=lambda P:(abs(P[:,0]-PRISE[0])<6)&(P[:,2]>-12.6)&(P[:,2]<-8)
    cas=sys.argv[4] if len(sys.argv)>4 else 'pince';L_=dict(pince=[(av,(0,0,F1)),(ar,(0,0,-F2)),(bout_,(0,0,-F))],cote=[(bout_,(0,28.,0))],haut=[(bout_,(0,0,28.))])[cas]
    ef.calc(paume,h,1.26,15,(0,0,1),[(hub,(0,1,2))],L_,nom='paume actuelle '+cas,plus=[(mot,20000.),(cale,20000.)] if cas=='pince' else [],ignore=lambda c:c[:,0]<XM+18.7+2.5)
else:
    m=doigt.translate([-HX,0,-HZ]).rotate([90,0,0])   # printed along Y
    m=doigt
    cot=lambda P:(P[:,1]>18.4)&(np.hypot(P[:,0]-HX,P[:,2]-HZ)<9.5)&(P[:,1]<20.4)
    pal=lambda P:(P[:,1]<-18.0)&(np.hypot(P[:,0]-HX,P[:,2]-HZ)<9.5)&(P[:,1]>-20.)
    nez=lambda P:(abs(P[:,0]-PRISE[0])<6)&(P[:,2]<-3.4)
    ef.calc(m,h,1.26,15,(0,1,0),[(cot,(0,1,2))],[(nez,(0,0,F))],nom='doigt actuel')
