"""Smallest clearance between moving and fixed parts over the travel of one joint, pairs under 3 mm: ecarts.py <project> <joint>  -> 'a|b gap angle' lines
Same groups and poses as balaye.py. Touching pairs (0) are listed too; compare two projects to see what a change moved."""
import io,contextlib,re,sys
src=open(__file__.replace('ecarts','balaye')).read().split('res={}')[0]
exec(src)
D={}
for base,A_ in CAS:
    for a in A_:
        Q=pose(dict(base,**{J_:a}));F={n:W(n,Q) for n in fix};BF={n:k.bounding_box() for n,k in F.items()}
        for m in mob:
            k=W(m,Q);b=k.bounding_box();b=(*[x-3 for x in b[:3]],*[x+3 for x in b[3:]])
            for n in fix:
                if bb(b,BF[n]):
                    g=k.min_gap(F[n],3.)
                    if g<2.99 and g<D.get((m,n),(9,0))[0]:D[m,n]=(g,a)
for (m,n),(g,a) in sorted(D.items()):print(f'{m}|{n} {g:.2f} {a}')
