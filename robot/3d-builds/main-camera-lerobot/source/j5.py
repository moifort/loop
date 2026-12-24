from main import *
g=9.81;peau=.0012*1.27e3   # 3 walls of 0.4 mm, PETG
def masse(m,inf=.15):
    s=m.surface_area()*1e-6;v=m.volume()*1e-9;return min(1270*v,s*peau+inf*max(0,v-s*.0012)*1270)
def cg(m):
    t=trimesh.Trimesh(*mesh(m),process=False);return t.center_mass[0]*1e-3
old=[(A.wrist(),'poignet'),(A.palm(),'paume'),(A.jaw(),'doigt')]
import lire
F=np.diag([-1,-1,1,1.]);anc=[]
for n in('poignet','paume','doigt'):
    t=lire.L(n);t.apply_transform(F);anc.append(t)
def mt(t,inf=.15):
    s=t.area*1e-6;v=abs(t.volume)*1e-9;return min(1270*v,s*peau+inf*max(0,v-s*.0012)*1270)
A0=sum(mt(t)*t.center_mass[0]*1e-3 for t in anc)+.055*.036+.055*(.0935-.0095)+.012*.086
N=[poignet,paume,doigt,tiroir,capot]                 # motors at the middle of their case, horns and screws at their axis
A1=sum(masse(m)*cg(m) for m in N)+.055*XM*1e-3+.055*(HX-12.5)*1e-3+.015*.078+.012*.03+.0025*.056+.0045*HX*1e-3
print('pièces imprimées avant %.0f g, après %.0f g'%(1e3*sum(mt(t) for t in anc),1e3*sum(masse(m) for m in N)),{n:round(1e3*masse(D[n])) for n in('poignet','paume','doigt','tiroir','capot')})
# published peak, 500 g: 0.82895; ratio to the static moment carries the gesture
for kg in(.5,.4,.3):
    s0=g*(.5*.123+A0);s1=g*(kg*PRISE[0]*1e-3+A1);print(kg,'kg : J5 %.2f N.m = %.0f %% du nominal 0,98'%(.82895*s1/s0,100*.82895*s1/s0/.98))
print('avant 85 %')
