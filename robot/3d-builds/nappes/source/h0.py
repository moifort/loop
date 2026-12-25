from ecrire import *
for n in('mecanisme_j3','prises_j1','prises_j2','prise_s1','prise_s2','prises_pied','poignee_pied','gaine_s1'):
    print(n,re.search('part "(.*)"',(N/f'{n}.part.txt').read_text()).group(1))
    for q in noms(n):
        for c in solid(N,q).decompose():print('   ',q,[round(v,1) for v in c.bounding_box()],round(c.volume()))
pl={'j1':((-63.9,-45.5,729.7),(.97,0,-.244),'s2_1','cables_s2'),'j2':((-254.3,-45.5,1047.9),(-.244,0,-.97),'s3_1','cables_s3')}
for k,(o,d,s,c) in pl.items():
    o=np.array(o);d=np.array(d);d/=np.linalg.norm(d);y=np.array([0,1,0.]);z=np.cross(d,y)
    # poignée : 42 le long des fils ? essai des deux orientations
    for nom,L,e,h in(('42 travers',17,14,42),('42 long',42,14,17),('+12 travers',17,14,66)):
        B=m3.Manifold.cube([L,e,h],True).transform(np.c_[d,y,z,o]);v=B^P(s);print(k,nom,'dans',s,round(v.volume()),'sur',L*e*h,'couvercle', [ (q,round((B^P(q)).volume())) for q in(('couvercle_j1','couvercle_j2','moyeu_j1','moyeu_j2','moteur_j1' if 0 else 'index_j1')) if (B^P(q)).volume()>1])
