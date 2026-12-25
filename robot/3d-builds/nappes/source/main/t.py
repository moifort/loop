import re
s=open('spire.py').read()
i=s.index('    # smallest N');j=s.index('    L,fin1=')
s=s[:i]+'''    G=np.linspace(.02,(b-a)/larg,400);v=[f(n) for n in G]
    N=next((brentq(f,G[k],G[k+1]) for k in range(399) if v[k]<0<=v[k+1]),None)
    if N is None:return None
'''+s[j:]
k=s.index("    for n,ri")
s=s[:k]+'''    for n,ri,ro,l,c in(('J6',11.5,26,2.9,320),('J6 marge',11.5,25,2.9,320),('J5',11.5,24.5,2.9,190),('J5 min',11.5,22.5,2.9,190),('J4',12.5,28,2.9,190),('J3 autour reducteur',39,56,2.9,192),('J3 autour reducteur',39,60,2.9,192),('J3 cote pivot',32,50,2.9,192)):
        print(n,ri,ro,tambour(ri,ro,l,c))
'''
open('spire.py','w').write(s)
