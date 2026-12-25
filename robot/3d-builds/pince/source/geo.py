"""Fits, travels, removal and screws of the new hand."""
from charge import *
OUV=80
fixe=U('paume','tiroir','camera','m7','horn7')
print('contacts au repos',{(a,b):v(S[a],S[b]) for a,b in[('paume','m7'),('paume','camera'),('tiroir','paume'),('tiroir','camera'),('tiroir','m7'),('paume','horn7'),('paume','m6'),('paume','horn6'),('paume','poignet'),('paume','capot'),('doigt','m7'),('doigt','horn7'),('doigt','paume'),('gant_fixe','paume'),('gant_mobile','doigt'),('gant_mobile','gant_fixe'),('paume','dock_f'),('paume','dock_m'),('tiroir','dock_f')] if v(S[a],S[b])>.05})
mob=U('doigt','gant_mobile')
print('J7',{a:(v(rot(mob,a),fixe),v(rot(mob,a),S['gant_fixe'])) for a in(-2,0,5,15,30,45,60,72,80,84)})
print('fils dans le plastique',{n:round(sum(v(S[n],f) for f in FILS),2) for n in('paume','tiroir')})
main=U('paume','tiroir','m7','horn7')
print('J6 tour',{a:v(U('paume','tiroir').rotate([a,0,0]),U('poignet','m6','capot')) for a in(-180,-120,-60,0,60,140)})
bras=U('avant','m5');tout=U('paume','tiroir','m7','camera','gant_fixe',rot(mob,0))
print('J5',{(a,r):v(tout.rotate([r,0,0]).rotate([0,a,0]),bras) for a in(-95,95) for r in(0,90,180)})
print('sortie tiroir + caméra',[v((S['tiroir']-VERROU).translate([0,t,0]),U('paume','m7','horn7')) for t in(1,4,8,14,20,30,40)],[v(U('camera','dock_m','filc').translate([0,t,0]),U('paume','m7','horn7')) for t in(1,4,8,14,20,30,40)])
print('sortie J7',[v(S['m7'].translate([0,t,0]),U('paume','tiroir','camera')) for t in(1,3,6,10,20,30)])
print('paume enfilée sur J6',[v(U('paume','m7').translate([d,0,0]),U('poignet','m6','horn6')) for d in(0,1,3,6,10,15)])
pm=U('paume','m7','horn7')
for a in(0,30,60):print('doigt enfilé, ouvert',a,[v(rot(S['doigt'],a).translate([d,0,0]),pm) for d in(1,3,6,10,15,20,30)])
print('gant fixe tiré',[v(S['gant_fixe'].translate([d,0,0]),S['paume']) for d in(.5,1,2,4,8,20,40)],'gant mobile tiré',[v(S['gant_mobile'].translate([d,0,0]),S['doigt']) for d in(.5,1,2,4,8,16,24)])
present={'J6 main':'paume','J7 carter':'paume m6 poignet','J7 doigt':'paume m7 horn7 poignet','J7 palier':'paume m7 horn7 poignet'};serre={'J6 main':('paume','horn6'),'J7 carter':('paume','m7'),'J7 doigt':('doigt','horn7'),'J7 palier':('doigt','horn7')}
for k,p in present.items():
    P,mt=serre[k]
    for i,(r,s,t) in enumerate(VIS[k]):
        tete=s.bounding_box();print(k,i,r,'matière sous la tête',v(s.scale([1,1,1]),S[P]),'dans',mt,v(s,S[mt]),'tournevis gêné par',{n:v(t,S[n]) for n in p.split()+([P] if P not in p.split() else []) if v(t,S[n])>.05},'doigt ouvert 45° en place',v(t,rot(U('doigt','gant_mobile'),45)) if k=='J6 main' else '')
