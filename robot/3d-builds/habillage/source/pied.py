"""Foot of the S: the tube comes down and melts into the roof of the base through two round coves. Shared by the skins (coque.py) and the printed shell (3d-builds/coque).
In front, one quarter circle runs from the tip of the S to the roof; the shoulder rests in it when the robot is folded. Behind, another one leaves the back of the S and ends round the red button."""
import numpy as np
R0,C1=261.,462.                                  # the lower arc of the S
XG,XD,RG,RY=57.,195.,78.,71.                     # narrowest place of the foot, front and back; radius of the front cove and of the sides
JOINT,PLUS=46.,15.                               # angle of the seam with the S; how much wider than the S the foot is on each side, over the bolts of the brackets
def rayon_arriere(H1):
    """cove tangent to the back of the S and to the roof, passing at XD"""
    a,b=20.,200.;f=lambda r:(XD+r)**2+(C1-H1-r)**2-(R0+50.5+r)**2
    for _ in range(60):
        m=(a+b)/2;a,b=(m,b) if f(a)*f(m)>0 else (a,m)
    return a
def largeur(x,z,HY):
    """half width: the S at the seam, then a slow curve outwards, so that seen from the front the sides run in one line into the base"""
    h=np.radians(JOINT);l=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));return HY+PLUS*l((312-z)/90.)*l(-(x*np.sin(h)+(z-C1)*np.cos(h))/45.)
def coin_max(a,b,r):return np.minimum(np.maximum(a+r,b+r),0)+np.hypot(np.maximum(a+r,0),np.maximum(b+r,0))-r      # two faces, round edge between them
def fut(x,y,z,H1,HR=50.5,HY=58.5,RC=12.,e=0.,nez=14.):
    """distance to the stem alone, faces set back by e. It stops across the S at 42 degrees, a little above the seam"""
    r=rayon_arriere(H1);ro=np.hypot(x,z-C1)-R0;zg,zd=H1+RG,H1+r
    av=np.where((z<zg)|(x<XG-RG),XG-x,RG-np.hypot(x-XG+RG,z-zg))
    ar=np.where((z<zd)|(x>XD+r),x-XD,r-np.hypot(x-XD-r,z-zd))
    ha=np.arctan2(z-C1,x)>np.arctan2(zd-C1,XD+r);ar=np.where(ha,ro-HR,ar)                # above the point where they touch, the S itself
    h=np.radians(42.);c=np.maximum(np.maximum(coin_max(av+e,-HR-ro+e,max(nez-e,.5)),ar+e),x*np.sin(h)+(z-C1)*np.cos(h));return coin_max(c,np.abs(y)-largeur(x,z,HY)+e,max(RC-e,.5))
def conge(x,y,z,a,b,H1,HY=58.5,RC=12.,e=0.):
    """stem a and base b joined by round coves: RG in front, RY on the sides, the back one behind"""
    p,q,s=np.maximum(XG+RC-x,0)**2,np.maximum(x-XD+RC,0)**2,np.maximum(np.abs(y)-HY-PLUS+RC,0)**2+1e-3;R=(RG*p+rayon_arriere(H1)*q+RY*s)/(p+q+s)+e
    return np.maximum(R,np.minimum(a,b))-np.hypot(np.maximum(R-a,0),np.maximum(R-b,0))
