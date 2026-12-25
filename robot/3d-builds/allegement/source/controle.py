"""controle.py <new project> [--poses]: every pair of parts, new against live, at Q0 and folded. Prints overlaps that grew by > .5 mm3."""
import sys,os,pickle;proj=sys.argv[1];pn=sys.argv[2] if len(sys.argv)>2 else 'Q0'
os.environ['PROJ']=proj
from commun import *
Q={'Q0':Q0,'QR':QR}.get(pn) or pose(dict(REST,**{k:float(v) for k,v in(x.split('=') for x in pn.split(','))}))
N=[n for n in uses if not n.startswith('gaine')];S={};bad=[]
for n in N:
    S[n]=M_(n,Q)
if pn=='Q0':
    for f in {uses[n][0] for n in N}:
        if 'PETG' in (P/f'{f}.txt').read_text():
            n=next(n for n in N if uses[n][0]==f);d=K(n).decompose()
            if len(d)>1 or K(n).genus()<0 or any(x.volume()<0 for x in d):print('MORCEAUX',f,[round(x.volume(),1) for x in d][:6])
B={n:k.bounding_box() for n,k in S.items()};R={}
for i,a in enumerate(N):
    for b in N[i+1:]:
        if a.startswith('cables_j') and b.startswith('cables'):continue
        if bbx(B[a],B[b]):
            v=(S[a]^S[b]).volume()
            if v>.3:R[a,b]=v
pickle.dump(R,open(os.environ['OUT'],'wb'));print(proj[-12:],pn,len(R))
