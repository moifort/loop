"""Pull the moving glove off along a direction in the X-Z plane, turning as it goes: least interference with the rigid core (mm3) and how far the glove must open."""
from charge import *
import sys
g,d=S['gant_mobile'],S['doigt'];best=None
for a in map(int,sys.argv[1:]):
    u=np.array([np.cos(np.radians(a)),0,np.sin(np.radians(a))]);r=[v(g.translate(list(u*t)),d) for t in(1,3,6,10,15,20,26,32,40)];print(a,r,'max',max(r),'mm3 sur',round(g.volume()),flush=True)
