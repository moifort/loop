# every screw: does it bite only its thread, is the head clear, does a 4.5 mm driver reach it at its step of the assembly
from main import *
v=lambda a,b:round((a^b).volume(),1);B=lambda k:(lambda s:s)(m3.Manifold.batch_boolean([D[n] for n in k.split()],m3.OpType.Add))
rot=lambda m,a:m.translate([-HX,0,-HZ]).rotate([0,-a,0]).translate([HX,0,HZ])
ouv=lambda m:rot(m,45)
present={'J5 carter':'avant m5','J6 carter':'poignet m6','J5 sortie':'avant m5 horn5 poignet m6','J5 capot':'avant m5 horn5 poignet m6 capot','J6 main':'poignet m6 horn6 paume m7 horn7 avant m5 capot','J7 carter':'poignet m6 horn6 paume m7','J7 doigt':'paume m7 horn7 poignet','J7 palier':'paume m7 horn7 poignet'}
serre={'J5 carter':('avant','m5'),'J6 carter':('poignet','m6'),'J5 sortie':('poignet','horn5'),'J5 capot':('capot','horn5'),'J6 main':('paume','horn6'),'J7 carter':('paume','m7'),'J7 doigt':('doigt','horn7'),'J7 palier':('doigt','horn7')}
tot={}
for k,L in VIS.items():
    pr=B(present[k]);p,m=serre[k]
    for i,(ref,s,t) in enumerate(L):
        tot[ref]=tot.get(ref,0)+1
        autres={n:v(s,D[n]) for n in D if n!=m and v(s,D[n])>.05 and not(k.startswith('J5')and n in('paume','tiroir'))}
        # engagement: length of screw inside the motor or the horn
        c=s^D[m];b=(c if c.volume()>.01 else s).bounding_box();h=s.bounding_box()
        g=pr+(D['doigt'] if k=='J6 main' else m3.Manifold())
        print(k,i,ref,'touche',autres,'| dans',m,v(s,D[m]),'mm3 | tournevis',v(t,pr),'| doigt en place ouvert 45°',v(t,ouv(D['doigt'])) if k=='J6 main' else '-')
print(tot,sum(tot.values()))
m5h=B('avant m5')+D['horn5']
print('enfilage du poignet sans capot',[v((D['poignet']+D['m6']).translate([d,0,0]),m5h) for d in(0,2,5,10,20,30,40,60)])
print('capot',[v(D['capot'].translate([0,-d,0]),D['poignet']+m5h) for d in(0,1,3,6,10,15,20)])
print('main sur J6',[v((D['paume']+D['m7']).translate([d,0,0]),D['poignet']+D['m6']+D['horn6']) for d in(0,1,3,6,10,15)])
f=D['doigt'];pm=D['paume']+D['m7']+D['horn7']
for a in(0,30,60):print('doigt enfilé, ouvert',a,[v(rot(f,a).translate([d,0,0]),pm) for d in(1,3,6,10,15,20,30)])
L=VERROU
for d in(0.,.8,1.0,1.2,1.4):print('verrou levé',d,'glisse',[v((D['tiroir']^L).translate([0,y,d]),D['paume']) for y in(0,.5,1,2,4,8,14)])
la=(D['tiroir']^L)
print('verrou fermé, tiré de 0,3 mm',v(la.translate([0,.3,0]),D['paume']),'levé 1,3 touche camera/m7/reste',v(la.translate([0,0,1.3]),D['camera']+D['m7']),v(la.translate([0,0,1.3]),D['tiroir']-L),'dans le champ',v(la,m3.Manifold.hull_points(np.array([[L0[0],y,L0[2]+z] for y in(-8,8) for z in(-8,8)]+[[L0[0]+40,y*1,L0[2]+z] for y in(-60,60) for z in(-38,38)]))))
