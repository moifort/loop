"""Whole-model clashes: arm side against everything else and against itself, in three poses and joint sweeps."""
import sys,re,itertools,time
src=open('/Users/thibaut/Code/loop/robot/3d-builds/cablage/source/fk.py').read().replace('import cadquery as cq','raise SystemExit(f"STEP sans cache {f}")')
exec(compile(src,'fk','exec'));B=load();t0=time.time()
K={};bad={}
for f,ms in B.items():
    K[f],b=solid(ms)
    if b:bad[f]=b
print('corps non fermés',bad,flush=True)
par={b:(a,k,re.search(r'follows: (\w+)',r)) for _,k,a,_,b,_,r in J};jn={b:n for n,k,a,_,b,_,r in J if k=='revolute'}
def grp(n):
    while n in par and par[n][1]=='fixed':
        if par[n][0]=='world':return n
        n=par[n][0]
    return n
G={n:grp(n) for n in uses}
NEW=set(open('neufs.txt').read().split())
def paires(q,seuil=2.,tout=False):
    W=pose(q);M={}
    for n,(f,mir) in uses.items():
        k=K[f]
        if mir:k=k.mirror([0,1,0])
        M[n]=k.transform(W[n][:3,:4])
    bb={n:np.array(k.bounding_box()).reshape(2,3) for n,k in M.items() if not k.is_empty()}
    r={}
    for a,b in itertools.combinations(bb,2):
        if not tout and G[a]==G[b]:continue
        if (uses[a][0] not in NEW) and (uses[b][0] not in NEW):continue
        if (bb[a][0]>bb[b][1]).any() or (bb[b][0]>bb[a][1]).any():continue
        v=(M[a]^M[b]).volume()
        if v>seuil:r[a,b]=round(v,1)
    return r

MOB=[n for n in uses if G[n] in {G[x] for x in('avant_bras','poignet','paume','doigt','bras')} and not n.startswith('cables_j')]
FIX=[n for n in uses if n not in MOB and not n.startswith('cables_')]
P0=POSES['replie'];W0=pose(P0)
from collections import defaultdict
def lieu(l,W):
    r=[]
    for n in l:
        k=K[uses[n][0]]
        if k.is_empty():continue
        if uses[n][1]:k=k.mirror([0,1,0])
        r.append((n,k.transform(W[n][:3,:4])))
    return r
F=lieu(FIX,W0);Fb=[(n,k,np.array(k.bounding_box()).reshape(2,3)) for n,k in F]
part=[int(x) for x in sys.argv[3].split('/')]
C=[(a,b,c,-90) for a in(111.7,112) for b in(-129,-130,-131,-132,-133.5,-135) for c in(-95,-94,-92)]
for q in C[part[0]::part[1]]:
    Q=dict(P0,j3=q[0],j4=q[1],j5=q[2],j6=q[3]);tot=0;w=(0,'');lo=1e9;hi=-1e9;xm=-1e9;xn=1e9
    for n,k in lieu(MOB,pose(Q)):
        b=np.array(k.bounding_box()).reshape(2,3);lo=min(lo,b[0,2]);hi=max(hi,b[1,2]);xm=max(xm,b[1,0]);xn=min(xn,b[0,0])
        for m,h,c in Fb:
            if G[n]==G['bras'] and G[m]==G['s3_1']:continue
            if (b[0]>c[1]).any() or (c[0]>b[1]).any():continue
            v=(k^h).volume()
            if v>1:
                tot+=v
                w=(w[0]+1,w[1]+' '+n+'/'+m+':'+str(round(v)))
    print(*q,'total',round(tot),w,'z',round(lo),round(hi),'x',round(xn),round(xm),flush=True)
