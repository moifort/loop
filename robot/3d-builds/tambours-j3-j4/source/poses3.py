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
        if sys.argv[2]=='neuf' and (uses[a][0] not in NEW) and (uses[b][0] not in NEW):continue
        if (bb[a][0]>bb[b][1]).any() or (bb[b][0]>bb[a][1]).any():continue
        v=(M[a]^M[b]).volume()
        if v>seuil:r[a,b]=round(v,1)
    return r

for p in sys.argv[3:]:
    for k,v in sorted(paires(POSES[p],tout=False).items(),key=lambda x:-x[1]):print(p,*k,v,flush=True)
if sys.argv[2]=='neuf':
    for k,v in sorted(paires(POSES['repos'],tout=True).items(),key=lambda x:-x[1]):
        if G[k[0]]==G[k[1]]:print('solidaire',*k,v)
