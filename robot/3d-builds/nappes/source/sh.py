import json,re,os
os.chdir('/Users/thibaut/Code/loop/robot/archives/nuit-20261225/w')
from outils import *
import numpy as np,trimesh
N='../neuf/project/'
T=json.load(open(N+'test_shoulder.test.txt'))
m=load(N,'s3_2')
def prox(p,r=None,ax=None,nn=None):
    c=m.triangles_center;d=np.linalg.norm(c-p,axis=1)
    if ax is not None: # cylinder wall centred at p
        q=c-p;rad=np.hypot(q[:,0],q[:,2]);nor=m.face_normals
        k=(abs(rad-r)<.25)&(abs(q[:,1])<ax)&(abs(nor[:,1])<.3)
        i=np.where(k)[0];i=i[np.argsort(-m.area_faces[i])][:1]
    else:i=[d.argmin()]
    return [(c[j],round(float(np.linalg.norm(c[j]-p)),2),m.face_normals[j].round(2)) for j in i]
for x,z in((-19.73,1225.27),(19.73,1225.27),(19.73,1264.73),(-19.73,1264.73)):print(x,z,prox(np.array([x,-47.65,z]),2.,2.))
print(prox(np.array([0,49.,1245]),8.04,6))
for c in T['clamps']:
    for f in c['faces']:p=np.array([float(a.split()[0]) for a in f]);print(c['name'],p,prox(p))
t=open(N+'try_it.tab.txt').read();print(re.findall(r'\[[^\[\]]{900,}\]',t)[0])
