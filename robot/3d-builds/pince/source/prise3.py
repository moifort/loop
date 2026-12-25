"""Grip of the drawn solids: old hand and new hand, same measure."""
from charge import *
from prise2d import coupe,etude
from shapely import box
import sys
H=(HX,HZ);D=(1,3,8,12,20,25,30,35,40,45,50,55,60,66,70,75,80,85)
def ligne(n,f,m,c,xs,a):
    for d,v in etude(f,m,c,H,xs,a,D=D).items():
        print(n,'Ø',d,'-' if v is None else f"ouverture {v['j7']:.0f}°, coin {v['coin']:.0f}°, frottement mini {v['mu']:.2f}, serrage {v['N']:.0f} N à x {v['x']:.0f}")
if sys.argv[1]=='neuf':
    f=coupe(S['paume']+S['gant_fixe']).intersection(box(130,-60,220,0));m=coupe(S['doigt']+S['gant_mobile']);c=coupe(U('paume','tiroir','camera','m7','horn7')).difference(box(L0[0]+1,-60,300,0));ligne('neuf',f,m,c,np.arange(142,190,2.),80)
    for a in(0,30,60,80):
        from shapely.affinity import rotate
        q=rotate(m,a,origin=H).intersection(box(150,-60,300,200));print('J7',a,'bouche ouverte de %.0f mm'%(q.bounds[1]-ZP) if not q.is_empty else a)
else:
    p=coupe(AV['paume']);f=p.intersection(box(112,-60,220,0));m=coupe(AV['doigt']);c=coupe(AV['paume']+AV['tiroir']+S['camera']+S['m7']).difference(box(L0[0]+1,-60,300,0));ligne('actuel',f,m,c,np.arange(112,175,2.),60)
