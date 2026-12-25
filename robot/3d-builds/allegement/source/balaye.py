"""Sweep of every joint with cables' fixed parts and screws: balaye.py <project> <joint>"""
import sys;sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2]];J_=sys.argv[2]
from fk import *
par={b:a for _,_,a,_,b,_,_ in J}
RAC={'s2_1':'S2','s3_1':'S3','bras':'bras','avant_bras':'av','poignet':'poignet','paume':'paume','doigt':'doigt'}
def grp(n):
    while n not in RAC and n in par and par[n]!='world':n=par[n]
    return RAC.get(n,'socle')
ORD=['socle','S2','S3','bras','av','poignet','paume','doigt'];MB={'j1':1,'j2':2,'j3':3,'j4':4,'j5':5,'j6':6,'j7':7}
G={g:[] for g in ORD}
for n in uses:
    if re.match(r'cables_j\d|sangles|gaine',n):continue
    G[grp(n)].append(n)
S={}
def K(n):
    if n not in S:S[n]=solid(mesh(MF[uses[n][0]][1]))[0]
    return S[n]
def W(n,Q):
    M=Q[n].copy()
    if uses[n][1]:M=M@np.diag([1,-1,1,1.])
    return K(n).transform(M[:3])
i=MB[J_];mob=sum((G[g] for g in ORD[i:]),[]);fix=sum((G[g] for g in ORD[:i]),[])
REP=dict(POSES['replie'],j4=-131)
CAS={'j1':[(REP,range(0,181,15))],'j2':[(dict(REP,j1=0),range(-110,111,20)),(REST,range(-110,111,20))],'j3':[(REST,range(-80,113,12)),(dict(REST,j4=-131,j5=-94,j6=-90,j7=0),[60,80,100,111.7])],'j4':[(dict(REST,j3=0),range(-140,51,10))],'j5':[(dict(REST,j3=0,j4=0),range(-95,96,10)),(dict(REP,j1=0),[-94])],'j6':[(dict(REST,j3=0,j4=0),range(-180,141,20)),(dict(REST,j3=0,j4=0,j5=60),range(-180,141,40))],'j7':[(dict(REST,j3=0,j4=0),range(0,61,10))]}[J_]
def bb(a,b):return all(a[k]<b[k+3] and b[k]<a[k+3] for k in range(3))
res={}
for base,A_ in CAS:
    for a in A_:
        Q=pose(dict(base,**{J_:a}));F={n:W(n,Q) for n in fix};M={n:W(n,Q) for n in mob};BF={n:k.bounding_box() for n,k in F.items()}
        for m,k in M.items():
            b=k.bounding_box()
            for n in fix:
                if bb(b,BF[n]):
                    v=(k^F[n]);x=v.volume()
                    if x>.02:res.setdefault((m,n),{})[a]=(round(x,2),[round(t) for t in v.bounding_box()])
print(J_,'mobiles',len(mob))
for (m,n),d in res.items():
    v=[x[0] for x in d.values()];w=max(d,key=lambda t:d[t][0])
    print('  ',m,n,f'{len(d)} positions, max {max(v)} à {w}°, min {min(v)}',d[w][1])
