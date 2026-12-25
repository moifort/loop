from commun import *
RHO={'6061-T6':2.7e-3,'7075-T6':2.81e-3,'304 stainless':7.93e-3,'Steel':7.85e-3}
for f in sorted({uses[n][0] for n in uses}):
    t=(P/f'{f}.txt').read_text();m=re.search(r'mass ([\d.]+) g',t);a=re.search(r'material "([^"]+)"',t)[1]
    if m and a in RHO:
        n=next(n for n in uses if uses[n][0]==f);v=K(n).volume()*RHO[a]
        if abs(v-float(m[1]))>max(1,.25*v):print(f[:-5],a,'fiche',m[1],'volume',round(v,1),'g')
