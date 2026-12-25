from ecrire import *
for b,L in(('s2_1','cables_s2 prises_s2? moteur_j2? cables_j1_9 cables_j1_8'),('s2_2','cables_s2 cables_j2_25 couvercle_j2'),('s3_1','cables_s3 cables_j2_75'),('s3_2','cables_s3')):
    k=solid(N,b);v0=k.volume()
    for n in L.split():
        if n.endswith('?'):continue
        k-=gr(P(n),.4 if 'cables' in n else .1)
    k=big(k);print(b,'ôté',round(v0-k.volume()),'étanche',tri(k).is_watertight);save(k,N/f'{b}.stl.txt')
A='s1_1 s1_2 s1_3 s1_4 vis_s1 moyeu_j1 couvercle_j1 mecanisme_j1 vis_j1s2 s2_1 s2_2 vis_s2 prise_s2 prises_j1 index_j1 moyeu_j2 couvercle_j2 mecanisme_j2 s3_1 cables_s2 poignee_j1'.split()
D={n:P(n) for n in A}
for i,a in enumerate(A):
    for b in A[i+1:]:
        v=D[a]^D[b]
        if v.volume()>2:print('contact',a,b,round(v.volume(),1),[round(t) for t in v.bounding_box()])
