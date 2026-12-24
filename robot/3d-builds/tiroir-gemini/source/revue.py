from geo import *
import pickle
D={n:m3.Manifold(m3.Mesh(v.astype('f4'),t.astype('u4'))) for n,(v,t) in pickle.load(open('final.pkl','rb')).items()}
bad=[n for n,m in D.items() if m.is_empty()];print('vides',bad)
U=lambda *a:m3.Manifold.batch_boolean(list(a),m3.OpType.Add)
S1,S2=D['s3_1'],D['s3_2'];mob=U(D['tiroir'],D['cam'],D['vitre'],D['opt'],D['vis3']);mobp=mob+D['prise']
v=lambda a,b:round((a^b).volume(),2)
print('au repos: mobile/s3_1',v(mobp,S1),'mobile/s3_2',v(mobp,S2),'s3_1/s3_2',v(S1,S2),'(avant',v(D['old1'],D['old2']),')')
print('caméra/tiroir',v(D['cam'],D['tiroir']),'prise/tiroir',v(D['prise'],D['tiroir']),'jeu',round(D['prise'].min_gap(D['tiroir'],20),2))
print('câble V01/', {n:v(D['cab'],D[n]) for n in('s3_1','s3_2','tiroir','cam','vis3','puissance','bus')})
print('câble tiré/', {n:v(D['cab1'],D[n]) for n in('s3_1','s3_2','puissance','bus')},'tiroir tiré',v(D['cab1'],D['tiroir'].translate([45,0,0])),v(D['cab1'],D['cam'].translate([45,0,0])))
print('usb V02/',{n:v(D['usb'],m) for n,m in dict(s3_1=S1,s3_2=S2,mob=mobp).items()})
print('autres câbles/',{n:(v(D[n],S1),v(D[n],mobp),'avant',v(D[n],D['old1'])) for n in('puissance','bus')})
print('sortie prise comprise',[(t,v(mobp.translate([t,0,0]),S1+S2)) for t in(.5,2,5,10,15,20,25,30,35,40,45,50,60,70)])
print('jeu latéral en place',[round(D['tiroir'].translate([dx,0,0]).min_gap(S1,5),2) for dx in(0.05,)])
print('tournevis',v(m3.Manifold.cylinder(90,3.5,3.5,32).transform(np.array([[0,0,1,6.5],[1,0,0,0],[0,1,0,22.5]],float)),S1+S2+D['tiroir']))
print('bascule: jeu en rotation',end=' ')
for ax in(0,1,2):
    for a in(.25,.5,1.,2.):
        e=[0,0,0];e[ax]=a
        if v(D['tiroir'].rotate(e),S1)>1:print('axe','XYZ'[ax],'bloque avant',a,'°',end=' ; ');break
print()
# champ de vision
def fr(y,rad,h,w):
    a=m3.Manifold.cylinder(.05,rad,rad,32).transform(np.array([[0,0,1,1.25],[1,0,0,y],[0,1,0,0]],float))
    X=40;dh=X*np.tan(np.radians(h/2));dv=X*np.tan(np.radians(w/2))
    b=m3.Manifold.cube([.05,2*(dh+rad),2*(dv+rad)],True).translate([X,y,0]);return m3.Manifold.batch_hull([a,b])
for n,y,rr,h,w in(('IR gauche',-25,2,90,65),('IR droit',25,2,90,65),('RGB',11,2,86,55)):
    f=fr(y,rr,h,w);print('champ',n,'tiroir',v(f,D['tiroir']),'S3',v(f,S1+S2),'S3 avant',v(f,D['old1']+D['old2']))
print('emboîtage s3_2 (glisse vers le bas) nouveau/ancien',[(t,v(S2.rotate([0,0,0]).translate([-221,0,0]).rotate([0,s*t,0]).translate([221,0,0]),S1),v(D['old2'].translate([-221,0,0]).rotate([0,s*t,0]).translate([221,0,0]),D['old1'])) for s in(1,-1) for t in(.5,2,5)])
rho=1.27e-3
print('masses g: tiroir plein',round(D['tiroir'].volume()*rho,1),'s3_1 delta plein',round((S1.volume()-D['old1'].volume())*rho,1),'s3_2',round((S2.volume()-D['old2'].volume())*rho,1),'corps tiroir',len(D['tiroir'].decompose()))
