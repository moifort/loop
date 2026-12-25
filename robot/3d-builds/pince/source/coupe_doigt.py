from charge import *
from prise2d import coupe
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(13,6.4));C=dict(paume='#dcd7ca',m7='#8b9199',camera='#2f7d4f',tiroir='#7fb3d9',doigt='#ef8a24',gant_fixe='#33373d',gant_mobile='#33373d')
for n,c in C.items():
    g=coupe(S[n])
    for q in getattr(g,'geoms',[g]):
        from matplotlib.path import Path as Pa;from matplotlib.patches import PathPatch
        V=[np.array(q.exterior.coords)]+[np.array(i.coords) for i in q.interiors];ax.add_patch(PathPatch(Pa(np.vstack(V),np.concatenate([[1]+[2]*(len(w)-1) for w in V])),fc=c,ec='#22262b',lw=.8))
ax.set_xlim(60,196);ax.set_ylim(-36,42);ax.set_aspect('equal');ax.axis('off');fig.tight_layout();fig.savefig('../coupe_doigt.png',dpi=110)
