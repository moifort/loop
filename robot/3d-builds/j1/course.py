import sys;from fk import *
W=pose(REST);cov=solid(mesh(['couvercle_j1.stl']))[0];s1=solid(mesh(['s1_1.stl']))[0]
mob=[n for n in W if n not in('chassis','world') and re.match(r's2_|s3_|moyeu|index|vis_j1|prises_j|mecanisme_j[23]|bras|avant|poignet|paume|doigt|moteur_j[2-7]|camera|cadre|couronne',n)]
K={}
for n in mob:
    f,mir=uses[n];k=solid(mesh(MF[f][1]))[0];K[n]=k.mirror([0,1,0]) if mir else k
b=np.array(cov.bounding_box());mn=99;bad=[]
Q=[{**REST,'j1':a} for a in range(-180,181,10)]+[{**POSES['replie'],'j1':a} for a in range(0,181,10)]+list(POSES.values())
for q in Q:
    X=pose(q)
    for n in mob:
        k=K[n].transform(X[n][:3]);c=np.array(k.bounding_box())
        if (c[:3]>b[3:]+12).any() or (c[3:]<b[:3]-12).any():continue
        v=(k^cov).volume()
        if v>.3:bad.append((n,q['j1'],round(v,1)))
        else:
            g=k.min_gap(cov,12);
            if g<mn:mn=g;who=(n,q['j1'],q['j3'])
print('course J1 ±180 et repli : contacts',bad or 'aucun','| jeu mini',round(mn,1),who,'|',len(Q),'poses')
