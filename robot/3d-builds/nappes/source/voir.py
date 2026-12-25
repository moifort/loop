from soc import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
c=solid(LIVE,'cassette_avant');m=None
f,ax=plt.subplots(2,3,figsize=(27,18))
for a,z in zip(ax.flat,(38,42,46,52,60,68)):
    for k,co in((c,'k'),(S['repos'].get('moteur_avant_droite') or S['socle'].get('moteur_avant_droite'),'b'),(S['socle']['moteur_avant_gauche'],'b')):
        if k is None:continue
        for p in k.slice(z).to_polygons():a.fill(p[:,0],p[:,1],fc='none',ec=co,lw=1)
    a.set_xlim(190,310);a.set_ylim(-90,60);a.set_aspect('equal');a.grid(alpha=.3);a.set_title(z)
plt.tight_layout();plt.savefig('voir.png',dpi=45)
