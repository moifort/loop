"""Bit Ø4.5 x 25 then handle Ø7 x 90 behind the head of every screw of the hand; the finger is off for its own neighbours."""
from charge import *
def cyl(c,ax,r,a,b):
    ax=ax/np.linalg.norm(ax);z=m3.Manifold.cylinder(b-a,r,r,32).translate([0,0,a]);t=np.cross([0,0,1],ax);s=np.linalg.norm(t);k=np.array([[0,-ax[0]*0-0,0]]) if 0 else None
    u=np.array([1,0,0]) if abs(ax[0])<.9 else np.array([0,1,0]);x=np.cross(u,ax);x/=np.linalg.norm(x);y=np.cross(ax,x);return z.transform(np.c_[x,y,ax,c])
for av,sol in (('ACTUEL',dict(S,**AV)),('NEUF',S)):
  for k,L in VIS.items():
    if av=='ACTUEL' and not k.startswith('J6 main'):continue
    for i,(ref,vis,tete) in enumerate(L):
        b=lambda m:np.array([(m.bounding_box()[j]+m.bounding_box()[j+3])/2 for j in range(3)]);c,h=b(vis),b(tete);d=h-c;d=d/np.linalg.norm(d);o={}
        for a in((0,30,45,80) if av=='NEUF' else (0,30,60)):
            q={n:(rot(m,a) if n in('doigt','gant_mobile') else m) for n,m in sol.items() if n not in('horn6','horn7','horn5')}
            g=cyl(h,d,2.25,1.5,30)+cyl(h,d,3.5,30,120);e={n:v(g,m) for n,m in q.items() if v(g,m)>.3};o[a]=e
        print(av,k,i,np.round(d,1),o)
