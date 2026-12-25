from bras34 import *
for a,b in(('bras','s3_2'),('bras_2','avant_bras'),('bras_2','couvercle_bras'),('capot_j3','pivot_j3'),('pivot_j3','doigt_verrou_j3')):
    for q in sorted((D[a]^D[b]).decompose(),key=lambda m:-m.volume())[:4]:print('OU',a,b,round(q.volume(),1),np.round(q.bounding_box(),1))
for k,g,h,A in(('J3',G['s3'],[n for n in D if n not in G['s3']],range(-80,113,8)),('J4',[n for n in D if n not in G['av'] and n not in G['s3']],G['av'],range(-140,51,8))):
    r=[]
    X=U(*[D[n] for n in g])
    for a in A:
        p=pose(a,0) if k=='J3' else pose(0,a)
        t=X^U(*[p[n] for n in h if n not in('avant_bras_2',)]);r.append((a,round(t.volume(),1))+((np.round(t.bounding_box(),0).tolist(),) if t.volume()>.5 else ()))
    print('OU',k,r)
