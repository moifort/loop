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
if __name__=='__main__':
    for p,q in POSES.items():
        for k,v in sorted(paires(q,tout=True).items(),key=lambda x:-x[1]):print(p,*k,v,flush=True)
        print(p,'ok',round(time.time()-t0),flush=True)
    R=POSES['repos'];S=[dict(R,j3=a,j4=b) for a in range(-80,113,24) for b in(-140,-90,0,50)]+[dict(R,j5=a,j6=b,j7=c) for a in(-95,-45,0,45,95) for b in(-180,-90,0,70,140) for c in(0,60)]
    P0=POSES['replie'];S+=[{k:P0[k]*(1-u)+R[k]*u for k in R} for u in np.linspace(0,1,8)]+[dict(P0,j1=a) for a in range(0,181,20)]
    tot={}
    for q in S:
        for k,v in paires(q).items():
            if v>tot.get(k,(0,))[0]:tot[k]=(v,{a:round(float(b)) for a,b in q.items()})
    for k,v in sorted(tot.items(),key=lambda x:-x[1][0]):print('balayage',*k,*v)
    print('poses',len(S),round(time.time()-t0),'s')
