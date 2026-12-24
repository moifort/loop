import sys;from fk import *
d=np.load('out2/_s3_2.npz');k=m3.Manifold(m3.Mesh(d['v'].astype(np.float32),d['f'].astype(np.uint32)));v0=k.volume()
b=m3.Manifold.batch_boolean([m3.Manifold.batch_hull([m3.Manifold.sphere(.6,12).translate(p) for p in s]) for s in d['L']],m3.OpType.Add)
n=(k+b).simplify(.01);W=pose(REST);print('ajout mm3',round(n.volume()-v0,1),'corps',len(n.decompose()))
def G(x):
    f,_=uses[x];return solid(mesh(MF[f][1]))[0].transform(W[x][:3])
for x in('s3_1','camera_scene','cadre_camera','axe_j3','mecanisme_j3','vis_s3','cables_s3'):
    g=G(x);print(x,'avant',round((g^k).volume(),1),'après',round((g^n).volume(),1),'jeu cordon',round(b.min_gap(g,15),2))
mn=99
for q in range(-80,113,6):
    w=pose({**REST,'j3':q})
    for x in('bras','moteur_j3','couronne_j3'):
        f,_=uses[x];mn=min(mn,b.min_gap(solid(mesh(MF[f][1]))[0].transform(w[x][:3]),20))
print('jeu cordon / bras sur toute la course',round(mn,1))
m=tri(n);m.export('out2/s3_2.stl');m=trimesh.load('out2/s3_2.stl');print('relu fermé',m.is_watertight,m.is_winding_consistent,len(m.faces),round(m.volume,1));open('out2/s3_2.stl.txt','w').write(base64.b64encode(m.export(file_type='stl')).decode())
