from repli import *
R0=POSES['replie']
A={n:M_(n,T) for n in Fo};K={n:M_(n,T) for n in Wr+H_}
CA=[n for n in uses if n.startswith(('cables_j5','cables_poignet','cables_avant')) or 'nappe' in n];print(CA)
for a in (-95,-100):
    q=dict(R0,j3=112,j4=-130,j5=a,j6=0);Q0=dict(POSES['replie'],j5=a,j6=0,j7=0);Q=pose(Q0);o=[]
    for n,k in K.items():
        r='poignet' if n in Wr else 'paume';k2=k.transform((Q[r]@np.linalg.inv(T[r]))[:3])
        for m,s in A.items():
            x=(k2^s).volume()
            if x>.5:o.append((n,m,round(x,1)))
    e=[(j4,j6,ev(dict(R0,j3=112,j4=j4,j5=a,j6=j6),0)) for j4 in(-128,-129,-130,-131) for j6 in(-90,90)]
    b=max(e,key=lambda x:x[2][0]);print(a,'contacts',o,'| repli',b[0],b[1],round(float(b[2][0]),1),b[2][1],flush=True)
