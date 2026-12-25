from outils import *
import pickle
Z=pickle.load(open('../agents/solidite/s3.pkl','rb'));mk=lambda t:m3.Manifold(m3.Mesh(t[0].astype('f4'),t[1].astype('u4')))
P={'s2_1 live':solid(LIVE,'s2_1'),'s2_1 K14':solid(K14,'s2_1'),'s2_2 live':solid(LIVE,'s2_2'),'s2_2 K14':solid(K14,'s2_2'),'s3_1 live':solid(LIVE,'s3_1'),'s3_1 K14':solid(K14,'s3_1'),'s3_1 al':mk(Z['allege'][0]),'s3_2 al':mk(Z['allege'][1]),'s3_2 live':solid(LIVE,'s3_2')}
for k,v in P.items():print(k,round(v.volume()/1e3),[round(x) for x in v.bounding_box()])
def aire(m,c,a):  # tranche radiale de 1 mm au rayon moyen 261, centre c (x,z), angle a depuis +X vers +Z
    s=m3.Manifold.cube([140,130,1]).translate([190,-65,-.5]).rotate([0,-a,0]).translate([c[0],0,c[1]]);return (m^s).volume()
print('S2, centre (0,984)? angle, aires');
for a in range(180,300,6):print(a,[ (k[:8],round(aire(P[k],(0,984),a))) for k in('s2_1 live','s2_1 K14','s2_2 live','s2_2 K14')])
print('S3')
for a in range(180,60,-6):print(a,[ (k[:8],round(aire(P[k],(0,984),a))) for k in('s3_1 live','s3_1 K14','s3_1 al','s3_2 live','s3_2 al')])
