import re,sys,numpy as np
s=re.sub(r'\s+','',open('so101/STS3215_03a.step').read());E=dict(re.findall(r'#(\d+)=([A-Z_0-9]+\(.*?\));',s))
arg=lambda i:re.findall(r'#(\d+)',E[i])
def vec(i):return np.array([float(x) for x in re.search(r'\(([-\d.,E+]+)\)\)$',E[i]).group(1).split(',')])
C=set()
for i,e in E.items():
    if e.startswith('CYLINDRICAL_SURFACE'):
        r=float(re.search(r',([-\d.E+]+)\)$',e).group(1));a=arg(arg(i)[0]);C.add((round(r,2),*vec(a[0]).round(1)+0.,*abs(vec(a[1]).round(1))))
P=np.array([vec(i) for i,e in E.items() if e.startswith('CARTESIAN_POINT') and e.count(',')==3]);print(P.min(0),P.max(0))
print('unité',re.findall(r'SI_UNIT\([^)]*METRE[^)]*\)',s)[:2])
for c in sorted(C):
    if c[0]<3.3:print([float(x) for x in c])
