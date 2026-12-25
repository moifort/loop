"""Step 1 : S2, S3 and hubs of the reinforced version, adapted to the live covers and hub; J3 without its lock."""
from outils import *
import pickle
N=W/'neuf/project';Z=pickle.load(open(W/'agents/solidite/s3.pkl','rb'));mk=lambda t:m3.Manifold(m3.Mesh(t[0].astype('f4'),t[1].astype('u4')))
L=lambda n:solid(LIVE,n);K=lambda n:solid(K14,n);A=lambda n:solid(K13,n)
big=lambda m:max(m.decompose(),key=lambda q:q.volume())
gr=lambda m,e:U([m]+[m.translate([s*e*(i==j) for j in range(3)]) for i in range(3) for s in(1,-1)])
s21=K('s2_1');s22=big(K('s2_2')-gr(A('s2_2')-L('s2_2'),.05)-gr(L('couvercle_j2'),.15))
s31,s32=[mk(t) for t in Z['allege']]
for n,k in(('s2_1',s21),('s2_2',s22),('s3_1',s31),('s3_2',s32)):
    print(n,'cm3',round(L(n).volume()/1e3),'->',round(k.volume()/1e3));save(k,N/f'{n}.stl.txt')
print('joint s3',round((s31^s32).volume(),2),'s2',round((s21^s22).volume(),2),'couvercle_j2',round((s22^L('couvercle_j2')).volume(),2))
for n in('moyeu_j1','moyeu_j2'):
    k=K(n)
    for m in('mecanisme_j1','mecanisme_j2','index_j1','index_j2'):
        if (k^L(m)).volume()>.1:k=k-gr(L(m),.1)
    save(big(k),N/f'{n}.stl.txt');print(n,'cm3',round(k.volume()/1e3),'choc s2_1',round((k^s21).volume(),2),'s3_1',round((k^s31).volume(),2),'s2_2',round((k^s22).volume(),2),'mecanismes',round((k^L('mecanisme_j1')).volume(),2),round((k^L('mecanisme_j2')).volume(),2))
