"""Which body touches the object first, for each diameter: the glove must, never the hard plastic."""
from charge import *
from prise2d import coupe,etude
from shapely import box,Point
from shapely.affinity import rotate
f=coupe(S['paume']+S['gant_fixe']).intersection(box(130,-60,220,0));m=coupe(S['doigt']+S['gant_mobile']);c=coupe(U('paume','tiroir','camera','m7','horn7')).difference(box(L0[0]+1,-60,300,0));mal=0
g,p=coupe(S['gant_mobile']),coupe(S['doigt']);gf,pf=coupe(S['gant_fixe']),coupe(S['paume']).intersection(box(130,-60,220,0))
for d,r in etude(f,m,c,(HX,HZ),np.arange(142,190,2.),80,D=(8,12,20,35,45,55,60,66,70,75)).items():
    x=r['x'];lo,hi=-40,60
    for _ in range(30):
        z=(lo+hi)/2
        if Point(x,z).distance(f)<d/2:lo=z
        else:hi=z
    o=Point(x,hi);q=lambda s:rotate(s,r['j7'],origin=(HX,HZ)).distance(o)-d/2
    e=q(p)-q(g);ef=(pf.distance(o)-gf.distance(o));mal+=e<.3 or ef<.3
    print('Ø',d,'J7 %.0f°'%r['j7'],'retrait du plastique dur derrière le gant : mobile %.1f mm, fixe %.1f mm'%(e,ef))
print('touche en dur :',mal);sys.exit(bool(mal)) if 'sys' in globals() else None
