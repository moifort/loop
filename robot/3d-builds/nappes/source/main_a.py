"""Hand with the plug-in camera, longer wrist, window of J7: write the parts and the wires."""
from ecrire import *
import pickle
B=W/'bras8';Z,CB=pickle.load(open(B/'main.pkl','rb'));AX=pickle.load(open(B/'axes.pkl','rb'));DS=8.
D={k:man(trimesh.Trimesh(*v,process=False)) for k,v in Z.items()}
mir=lambda m:m.transform(np.array([[-1,0,0,0],[0,1,0,0],[0,0,1,0.]]))
for n,l in(('paume','paume'),('tiroir','tiroir_camera'),('poignet','poignet'),('capot','capot_j5'),('doigt','doigt')):
    k=mir(D[n]);o=solid(LIVE,l);print(l,'live',round(o.volume()/1e3,1),'neuf',round(k.volume()/1e3,1),[round(v) for v in k.bounding_box()]);save(k,N/f'{l}.stl.txt')
for f in('vis_paume','vis_doigt','palonnier_paume','palonnier_doigt'):
    save(solid(LIVE,f).translate([-DS,0,0]),N/f'{f}.stl.txt')
o=solid(LIVE,'vis_poignet');lst=o.decompose();g=[q if q.bounding_box()[0]>-30 else q.translate([-DS,0,0]) for q in lst];print('vis poignet',[[round(v) for v in q.bounding_box()] for q in lst]);save(U(g),N/'vis_poignet.stl.txt')
part('camera_prise','Caméra de prise, module USB 32 × 32 mm','ABS','bought','#3f7fd0',[('module',mir(D['camera']),'#3f7fd0'),('prise',mir(D['dock_m']),'#e8b21e'),('fil',mir(D['filc']-D['camera']),'#2b2f36')],12,'Module UVC 32 × 32 mm, le même que LeRobot, tête en bas. Son fil finit sur une prise USB-C mâle collée au tiroir')
part('prise_camera','Prise USB-C de la paume','ABS','bought','#e8b21e',mir(D['dock_f']),2,'Femelle fixe, câblée une fois pour toutes. Tirer le tiroir débranche la caméra')
# fils
def bobine_de(P,ro,axe,ax):
    q=P[:,ax];r_=np.hypot(*q.T);e=next(i for i in range(len(P)) if r_[i]<ro-.6);y=P[:,axe];y0=np.median(y[e+5:e+60]);return e,next(i for i in range(e+40,len(P)) if abs(y[i]-y0)>.25)
from pog import tube
FL={}
def fil(p,c,d,P):
    if len(P)>3:FL.setdefault(p,{}).setdefault(c,[]).append(tube(P*[-1,1,1],d/2,12))
for n,c,d,P,_ in AX:
    P=np.asarray(P,float)
    if n=='j5':e,f=bobine_de(P,27.,1,[0,2]);fil('cables_poignet',c,d,P[f:])
    else:
        e,f=bobine_de(P,31.,0,[1,2]);fil('cables_poignet',c,d,P[:e+1]);fil('cables_main',c,d,P[f:]);k=np.linspace(e,f,7).round().astype(int)
        for i,(a,b) in enumerate(zip(k[:-1],k[1:])):fil(f'cables_j6_{i}',c,d,P[a:b+1])
for p,q in FL.items():
    for c,l in q.items():save(trimesh.util.concatenate(l),N/f'{p}_{c}.stl.txt')
print({k:list(v) for k,v in FL.items()},noms('cables_main'),noms('cables_poignet'))
