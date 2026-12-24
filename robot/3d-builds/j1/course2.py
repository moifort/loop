import sys;from fk import *
rel=lambda n:not re.match(r'cables|chassis$|vis_s[123]$|prise_s[12]$',n)
names=[n for n in uses if rel(n)];K={}
for n in names:
    f,mir=uses[n];k=solid(mesh(MF[f][1]))[0];K[n]=k.mirror([0,1,0]) if mir else k
own=dict(couvercle_j2={'s2_2','mecanisme_j2','moteur_j2'},couvercle_j1={'s1_1','mecanisme_j1','moteur_j1'})
R=POSES['replie'];Q=[{**p,'j2':a} for p in(REST,POSES['leve'],R) for a in range(-110,111,10)]+[{**p,'j1':a} for p in(REST,R) for a in range(-180,181,15)]+[{**R,'j1':150,'j2':a} for a in(-110,-60,60,110)]
for c in own:
    bad={};mn=99;who=None
    for q in Q:
        X=pose(q);cv=K[c].transform(X[c][:3]);b=np.array(cv.bounding_box())
        for n in names:
            if n==c or n in own[c]:continue
            k=K[n].transform(X[n][:3]);d=np.array(k.bounding_box())
            if (d[:3]>b[3:]+10).any() or (d[3:]<b[:3]-10).any():continue
            v=(k^cv).volume()
            if v>.3:bad.setdefault(n,[]).append((q['j1'],q['j2'],q['j3'],round(v)))
            else:
                g=k.min_gap(cv,10)
                if g<mn:mn=g;who=(n,q['j1'],q['j2'],q['j3'])
    print(c,len(Q),'poses | contacts',{n:(len(v),v[:4]) for n,v in bad.items()} or 'aucun','| jeu mini',round(mn,1),who)
