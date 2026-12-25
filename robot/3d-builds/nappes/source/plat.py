import os
os.chdir('/Users/thibaut/Code/loop/robot/archives/nuit-20261225/w')
from outils import *
m=load('../neuf/project','s3_2');c=m.triangles_center;n=m.face_normals;a=m.area_faces
import collections
d=collections.defaultdict(list)
for i in np.where((abs(n[:,1])>.99)&(c[:,1]<-30)&(np.hypot(c[:,0],c[:,2]-1245)<34))[0]:d[(round(c[i,1],1),int(np.sign(n[i,1])))].append(i)
for k,v in sorted(d.items()):
    s=a[v].sum()
    if s>20:j=v[np.argmax(a[v])];print(k,round(s),c[j].round(3),np.c_[c[v].min(0),c[v].max(0)].round(1).tolist())
