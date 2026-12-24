"""Cable wound flat in a closed drum: constant length, from loose (against the wall) to tight (on the hub)."""
import numpy as np
from scipy.optimize import brentq
def longueur(r0,N,p,sens):            # packed spiral, pitch p, from r0 outwards (+1) or inwards (-1)
    b=sens*p/(2*np.pi);t=np.linspace(0,2*np.pi*N,4000);r=r0+b*t
    return np.trapezoid(np.hypot(r,b),t),r[-1]
def tambour(ri,ro,larg,course):       # hub and wall radii, radial width of the bundle, travel in degrees
    a,b,d=ri+larg/2,ro-larg/2,course/360
    f=lambda N:longueur(b,N,larg,-1)[0]-longueur(a,N+d,larg,1)[0]
    G=np.linspace(.02,(b-a)/larg,400);v=[f(n) for n in G]
    N=next((brentq(f,G[k],G[k+1]) for k in range(399) if v[k]<0<=v[k+1]),None)
    if N is None:return None
    L,fin1=longueur(b,N,larg,-1);_,fin2=longueur(a,N+d,larg,1)
    return dict(tours_lache=round(N,2),tours_serre=round(N+d,2),longueur=round(L),rayon_mini=a,
        jeu_lache=round(fin1-a,1),jeu_serre=round(b-fin2,1),ok=fin1>=a and fin2<=b)
if __name__=='__main__':
    for n,ri,ro,l,c in(('J6',12.6,31,2.9,320),('J6 29.5',11.5,29.5,2.9,320),('J6 a 270',11.5,28.2,2.9,270),('J5',12.6,27,2.9,190),('J4',12.5,28,2.9,190),('J3 reducteur',39,58,2.9,192),('J3 pivot',32,52,2.9,192)):
        print(n,ri,ro,tambour(ri,ro,l,c))
