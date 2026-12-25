from pieces34 import *
import json,lire34
F=json.load(open(FR));S={}
FR0='/Users/thibaut/Code/loop/robot/3d-builds/cablage/source/fils_r.json'
S=[(x['n'],np.array(x['pts'],float)) for x in F if x['body']=='s3']
for t in(65,66):
    p=[q for n,q in S if n==t][0];print('PRISE',t,sorted([(round(min(np.linalg.norm(q-e,axis=1).min() for e in(p[0],))),n,'debut') for n,q in S if n<8 and len(q)>30]+[(round(np.linalg.norm(q-p[-1],axis=1).min()),n,'fin') for n,q in S if n<8 and len(q)>30])[:5])
# taps of the arm : how much of the old arm did they cross ?
for f in('cables_bras_bus','cables_bras_puissance','cables_avant_bras_bus'):
    m=lire34.L(f)
    if 'avant' in f:m.apply_translation([-380,0,0])
    for c in m.split(only_watertight=False):
        if c.volume<0:c.invert()
        try:k=M(c);print('TAP',f,c.bounds.round().astype(int).tolist(),round(k.volume()),{n:v(k,B[n]) for n in('bras','bras_2','avant_bras','avant_bras_2') if v(k,B[n])>.5},{n:v(k,D[n]) for n in('bras','bras_2','avant_bras','avant_bras_2') if v(k,D[n])>.5})
        except Exception as e:print('TAP?',e)
