from commun import *
import json
RHO={'6061-T6':2.7e-3,'7075-T6':2.81e-3,'304 stainless':7.93e-3,'Steel':7.85e-3,'1018 steel':7.85e-3,'6082-T6':2.7e-3}
RAC={'s2_1':'s2','s3_1':'s3','bras':'bras','avant_bras':'avant_bras','poignet':'pince','paume':'pince','doigt':'pince'}
def grp(n):
    o=n
    while n not in RAC and par.get(n,'world')!='world':n=par[n]
    return RAC.get(n) or ('s1' if o.startswith(('s1','couvercle_j1','mecanisme_j1','vis_s1','prise_s1','moteur_j1')) else 'socle')
G={};mot=('moteur',)
for n in uses:
    if n.startswith(('cables','coque','gaine')):continue
    t=(P/f'{uses[n][0]}.txt').read_text();m=re.search(r'\n  mass ([\d.]+) g',t);d=re.search(r'density: ([\d.]+) g/mm3',t);a=re.search(r'material "([^"]+)"',t)[1]
    v=float(m[1]) if m else K(n).volume()*(float(d[1]) if d else RHO.get(a,1.28e-3))
    if a in('6061-T6',) and v<2:v=K(n).volume()*2.7e-3
    if n=='vis_s1':v=29
    g=grp(n)+('·moteurs' if n.startswith('moteur') else '');G.setdefault(g,{})[n]=round(v,1)
for g in('s1','s2','s3','bras','avant_bras','pince'):print(g,round(sum(G[g].values())),'moteurs',G.get(g+'·moteurs',{}),dict(sorted(G[g].items(),key=lambda t:-t[1])[:9]))
