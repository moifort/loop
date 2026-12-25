"""Does the drawn gripper hold what it must, without breaking? Exits 1 when a criterion is missed.
Criteria: rods and glasses from 8 to 75 mm need a friction of 0.25 at most; the soft glove touches first; the travel of J7 is free;
the palm and the finger keep a factor of 3 with J7 limited to half its torque, as LeRobot sets it."""
import contextlib,io,re,subprocess,sys
from pathlib import Path
import numpy as np
from shapely import box,Point
from shapely.affinity import rotate
from charge import *
from prise2d import coupe,etude
mal=[]
def dit(ok,t):print('OK   ' if ok else 'ÉCHEC',t,flush=True);ok or mal.append(t)
H=(HX,HZ);devant=box(130,-60,220,0);g,p=coupe(S['gant_mobile']),coupe(S['doigt']);gf,pf=coupe(S['gant_fixe']),coupe(S['paume']).intersection(devant)
f=coupe(S['paume']+S['gant_fixe']).intersection(devant);m=coupe(S['doigt']+S['gant_mobile']);c=coupe(U('paume','tiroir','camera','m7','horn7')).difference(box(L0[0]+1,-60,300,0))
R={**etude(f,m,c,H,np.arange(160,190,2.),80,D=(8,12,20,30)),**etude(f,m,c,H,np.arange(142,190,2.),80,D=(35,45,55,66,70,75))}
dit(all(r and r['mu']<=.25 for r in R.values()),'prise de Ø 8 à Ø 75, frottement mini au pire %.2f (≤ 0,25)'%max(r['mu'] if r else 9 for r in R.values()))
pire=9.
for d,r in R.items():
    if not r:continue
    lo,hi=-40,60
    for _ in range(30):
        z=(lo+hi)/2;lo,hi=(z,hi) if Point(r['x'],z).distance(f)<d/2 else (lo,z)
    o=Point(r['x'],hi);q=lambda s:rotate(s,r['j7'],origin=H).distance(o);pire=min(pire,q(p)-q(g),pf.distance(o)-gf.distance(o))
dit(pire>.3,'le gant touche avant le plastique dur, retrait mini %.1f mm (> 0,3)'%pire)
fixe=U('paume','tiroir','camera','m7');x=[v(rot(S['doigt'],a),fixe) for a in range(0,81,10)];dit(max(x)<.02,'course de J7, 0 à 80°, choc maxi %.2f mm³'%max(x))
ici=Path(__file__).parent;P=[(n,subprocess.Popen([sys.executable,str(ici/'ef1.py'),n,'2.94','1.2','4','15','0','pince',*o],cwd=ici,stdout=subprocess.PIPE,text=True)) for n,o in(('paume',['--flanc']),('doigt',[]))]
for n,q in P:
    k=re.search(r"'facteur': ([\d.]+)",q.communicate()[0]);k=2*float(k[1]) if k else 0;dit(k>=3,f'solidité, {n}, J7 bridé à 50 % : facteur {k:.1f} (≥ 3)')
sys.exit(bool(mal))
