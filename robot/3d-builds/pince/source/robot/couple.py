"""Static torques, arm straight and level, 500 g at the grip point: J3 to J6, and the change seen by J1."""
from commun import *
import trimesh,os
g=9.81
def dans(n,r):
    while n in par and par[n]!='world':
        if n==r:return True
        n=par[n]
    return n==r
def ms(n):
    f=uses[n][0];t=(P/(f if f.endswith('.txt') else f+'.txt')).read_text();m=re.search(r'mass ([\d.]+) (k?g)',t);return (float(m[1])*(1000 if m[2]=='kg' else 1)) if m else K(n).volume()*{'Steel':7.85e-3}.get((re.search(r'material "([^"]+)"',t) or [0,''])[1],1.28e-3)
def cg(n,T):
    k=M_(n,T).to_mesh();t=trimesh.Trimesh(k.vert_properties[:,:3],k.tri_verts,process=False);return t.center_mass
Q=pose(dict(REST,j1=0,j2=0,j3=-0,j4=0,j5=0,j6=0,j7=26));X=float(os.environ['X'])
main=[n for n in uses if dans(n,'poignet')]
o={r:Q[r][:3,3] for r in('bras','avant_bras','poignet')};u=(Q['poignet'][:3,3]-Q['avant_bras'][:3,3]);u/=np.linalg.norm(u)
D={n:(ms(n),float((cg(n,Q)-Q['poignet'][:3,3])@u)) for n in main}
M=sum(a for a,_ in D.values());S=sum(a*b for a,b in D.values())
print({n:(round(a,1),round(b)) for n,(a,b) in D.items()})
print('main %.0f g, centre à %.0f mm, charge à %.0f mm'%(M,S/M,X));T5=(S+500*X)*g*1e-6
print('J5 statique %.2f N.m = %.0f %% de 1,57 (STS3250), %.0f %% de 0,98 (ST-3215)'%(T5,T5/1.57*100,T5/.98*100))
import json;json.dump(dict(M=M,S=S,X=X),open(f'couple_{os.environ["NOM"]}.json','w'))
