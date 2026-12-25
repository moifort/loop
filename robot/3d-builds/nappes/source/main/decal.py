from bras34 import *
X=lambda *n:U(*[D[k] for k in n])
nb=X('bras','embase_j3');s=X('s3_1','s3_2');f=D['avant_bras'];g=X('bras_2','moteur_j4');f0=X('avant_bras','avant_bras_2')
def loca(a,b):
    q=a^b;return [round(x) for x in q.bounding_box()] if q.volume()>.05 else ''
for dy in(.6,.8,1.0):
    print('J3',dy,[v(nb.translate([-d,dy,0]),s) for d in(0,3,8,15,30,50,80)],loca(nb.translate([-3,dy,0]),s))
    print('J4 avant-bras +',-dy,[v(f.translate([-d,-dy,0]),g) for d in(0,3,8,15,30,50)],loca(f.translate([-3,-dy,0]),g))
for dy in(0,.6,.8):print('J3 moteur compris',dy,[v((nb+D['moteur_j3']).translate([-d,dy,0]),s) for d in(0,3,15,50)])
print('avant_bras_2',[v(D['avant_bras_2'].translate([-d,-.8,0]),g) for d in(0,3,15,50)])
