from ecrire import *
for f in N.glob('*.stl.txt'):
    if f.stat().st_size>1.5e6:
        n=f.name[:-8];k=solid(N,n)
        for t in(.01,.02,.04):
            q=k.simplify(t)
            if q.num_tri()<28000:break
        print(n,round(f.stat().st_size/1e6,1),k.num_tri(),'->',q.num_tri(),'t',t,'vol',round(q.volume()/k.volume()-1,5));save(q,f)
