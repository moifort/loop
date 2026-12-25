from ecrire import *
from pog import Q,T,C0,YU
F=json.load(open('fils_n.json'))
from scipy.spatial import cKDTree
print('distance mini USB - autres fils (centre à centre moins rayons), S2 puis S3')
for b in('s2','s3'):
    u=[x for x in F if x['body']==b and x['n']==0 and len(x['pts'])>50][0];t=cKDTree(u['pts'])
    for x in F:
        if x['body']==b and x['n'] in range(2,8) and len(x['pts'])>50:
            d,i=t.query(x['pts']);j=d.argmin();print(b,x['n'],round(d[j]-2-x['r'],1),np.round(x['pts'][j]).tolist())
    c=P(f'cables_{b}')
for b,c,s in(('s2','cables_s2_usb','s2_1 s2_2 moyeu_j1'),('s3','cables_s3_usb','s3_1 moyeu_j2')):
    k=solid(N,c)
    for n in s.split():
        v=k^P(n);print(c,n,round(v.volume(),1),[round(t) for t in v.bounding_box()] if v.volume()>.1 else '')
