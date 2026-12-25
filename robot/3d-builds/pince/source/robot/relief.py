"""Volume swept by the second half of the forearm in the frame of the wrist, J5 from -96 to -101, grown by 0.6 mm -> out/repli5.pkl"""
from repli import *
import pickle
A2=M_('avant_bras_2',T);I=np.linalg.inv(T['poignet']);P=M_('poignet',T).transform(I[:3]);L_=[]
for a in np.arange(-96,-101.6,-.5):
    Q=pose(dict(POSES['replie'],j5=float(a),j6=0,j7=0));k=A2.transform((np.linalg.inv(Q['poignet']))[:3])
    k=k^m3.Manifold.cube([22,24,20]).translate([-36,-36,-34]);L_+=[k.translate([float(x) for x in np.array(d)*.6]) for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(0,0,0))]
r=m3.Manifold.batch_boolean(L_,m3.OpType.Add);x=P^r;print('coupe',round(x.volume(),1),[round(v,1) for v in x.bounding_box()],'x inversé ?',T['poignet'][:3,0].round(2))
g=r.to_mesh();pickle.dump((np.array(g.vert_properties)[:,:3],np.array(g.tri_verts)),open('../repli5.pkl','wb'))
