from base import *
import pickle
SOCLE=['cassette_avant','cassette_arriere','flanc_gauche','flanc_droit','axes_pied','boutons_pied','sangles','batterie','cartes','energie','lidar','sondes','imu','prises_pied','poignee_pied','cables_socle']+[f'{k}_{p}_{c}' for k in('moteur','roue','essieu') for p in('avant','arriere') for c in('gauche','droite')]
MOB1=['s2_1','s2_2','couvercle_j1x']
def sol(ms):return fk.solid(ms)[0]
def convex_wheel(ms):
    b=np.array([m.bounds for m in ms]);lo=b[:,0].min(0);hi=b[:,1].max(0);return cylY(96,lo[1],hi[1],(lo[0]+hi[0])/2,48)
def build():
    f=H/'scene.pkl'
    if f.exists():
        d=pickle.load(open(f,'rb'));return {p:{n:m3.Manifold(m3.Mesh(v,t)) for n,(v,t) in e.items()} for p,e in d.items()}
    R={'socle':param()};pos={'repos':fk.REST,'replie':dict(fk.POSES['replie'],j4=-131),'leve':fk.POSES['leve']}
    for p,q in pos.items():
        O=fixed(q);R[p]={}
        for n,ms in O.items():
            if n in SOCLE:
                if p=='repos':R['socle'][n]=convex_wheel(ms) if n.startswith('roue') else sol(ms)
            elif n.startswith(('cables','gaine')) and n!='gaine_s1':continue
            else:R[p][n]=sol(ms)
    d={p:{n:(np.array(k.to_mesh().vert_properties)[:,:3].astype(np.float32),np.array(k.to_mesh().tri_verts)) for n,k in e.items() if not k.is_empty()} for p,e in R.items()}
    pickle.dump(d,open(f,'wb'));return build()
