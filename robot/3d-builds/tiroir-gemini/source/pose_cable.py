from cable import *
from geo import coupe,COL
best=pickle.load(open('cable.pkl','rb'));raw=pickle.load(open('final.pkl','rb'))
def tube(P,d=4.):
    o=[m3.Manifold.sphere(d/2,20).translate(list(map(float,p))) for p in P];return m3.Manifold.batch_boolean([m3.Manifold.batch_hull([a,b]) for a,b in zip(o,o[1:])],m3.OpType.Add)
for n,r in(('cab',0),('cab1',45)):
    P=cour(best[(r,100)][1],np.array([-42.+r,41,0.]),60);print(n,[round(float(q),1) for q in mes(P)]);m=tube(P).to_mesh();raw[n]=(np.array(m.vert_properties)[:,:3],np.array(m.tri_verts));D[n]=m3.Manifold(m)
pickle.dump(raw,open('final.pkl','wb'))
COL.update(tiroir='#e0a030',prise='#555',cab='#a0f',camera_scene='#3f7fd0')
b=(-90,30,-50,60);coupe({('camera_scene' if n=='cam' else n):D[n] for n in('s3_1','s3_2','tiroir','cam','prise','cab','usb','puissance','bus')},[('z',0,b),('z',10,b),('z',25,b),('x',-25,(-60,60,-50,60))],'c3.png',700)
