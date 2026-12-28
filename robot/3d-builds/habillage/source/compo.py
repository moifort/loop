"""Frosted guide: the real cables, seen through a milky shell. usage: compo.py <shape.png> <cables.png> <out.png>"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as N
a,b=[np.asarray(Image.open(p).convert('RGB'),float)/255 for p in sys.argv[1:3]]
m=np.clip((b[...,0]-b[...,2])/.55,0,1)                                    # the cables alone
gros=(m>.3)*1.
g=lambda s,k:np.clip(N.gaussian_filter(gros,s)*k,0,1)
L=np.clip(.58*g(3.5,1.15)+.30*g(9,1.8)+.22*g(20,2.6),0,1)[...,None]         # soft heart, then two wider halos
h=a.max(2)-a.min(2);robot=N.gaussian_filter(((np.abs(a-np.array([246,246,247])/255).sum(2)>.035)&(h<.12)&(a.mean(2)>.6)).astype(float),1.2)[...,None]
o=np.array([1.,.40,.10]);cl=np.array([1.,.80,.66])
t=cl*(1-L)+o*L;r=a*(1-L*robot)+t*L*robot;Image.fromarray((np.clip(r,0,1)*255).astype(np.uint8)).save(sys.argv[3])
