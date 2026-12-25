from outils import *
for n in sorted(p.name[:-8] for p in LIVE.glob('*.stl.txt')):
    if re.match('cables_j',n):continue
    m=load(LIVE,n);b=m.bounds.round(0).astype(int).tolist();c=len(m.split(only_watertight=False))
    print(f'{n:26s} {b[0]} {b[1]} vol {abs(m.volume)/1e3:7.1f} cm3 corps {c} etanche {m.is_watertight}')
