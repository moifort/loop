from g import *
import pickle,trimesh
def U(*a):
    k=a[0]
    for b in a[1:]:k=k+b;k.volume()
    return k
def box(x0,x1,y0,y1,z0,z1):return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def balai(P,sec):                                       # section (latéral, haut) balayée le long de P en un seul maillage
    P=np.array(P,float);P=P[np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-3]];q=np.gradient(P,axis=0);q/=np.linalg.norm(q,axis=1)[:,None];sec=np.array(sec,float);n=len(sec)
    a=np.cross(q,[0,0,1.]);bad=np.linalg.norm(a,axis=1)<.15
    for i in range(1,len(a)):
        if bad[i] or a[i]@a[i-1]<0:a[i]=a[i-1]-q[i]*(a[i-1]@q[i])
    a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(a,q)
    V=np.vstack([P[k]+sec[:,:1]*a[k]+sec[:,1:]*b[k] for k in range(len(P))]);F=[]
    for k in range(len(P)-1):
        for m in range(n):
            u,v=k*n+m,k*n+(m+1)%n;F+=[[u,v,v+n],[u,v+n,u+n]]
    c=m3.CrossSection([sec]).to_polygons();import mapbox_earcut as me
    T=me.triangulate_float64(sec,np.array([n],dtype=np.uint32)).reshape(-1,3);e=(len(P)-1)*n
    F=np.vstack([F,T[:,::-1],T+e]).astype('u4');M=trimesh.Trimesh(V,F,process=False)
    if M.volume<0:F=F[:,::-1]
    k=m3.Manifold(m3.Mesh(V.astype('f4'),F));assert k.status()==m3.Error.NoError and k.volume()>0,k.status();return k
rond=lambda d,n=28:[(d/2*np.cos(x),d/2*np.sin(x)) for x in np.linspace(0,2*np.pi,n,endpoint=False)]
def tube(P,d):return balai(P,rond(d))
def prisme(poly,x0,x1):                                  # section (y,z) extrudée selon X
    return m3.CrossSection([poly]).extrude(x1-x0).transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
P0=L('paume');VIEUX=L('camera_prise')
# --- sonde Ø 3,5 × 20, axe vers le point de prise
O=np.array([93.5,8,-5.]);T_=np.array([123.,0,0]);f=(T_-O)/np.linalg.norm(T_-O);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f)
A=np.c_[r,u,f,O]
sonde=m3.Manifold.cylinder(19.7,1.75,1.75,48).translate([0,0,-20]).transform(A)
lentille=m3.Manifold.cylinder(.3,1.5,1.5,48).translate([0,0,-.3]).transform(A)
B=O-20*f
# câble : 2 mm droit, virage de rayon 12 vers la gorge, puis boucle J6
RC=11.4;DC=3.8;d=-f;S0=B+2*d
def bez(a,da,b,db,k,l,n=30):
    t=np.linspace(0,1,n)[:,None];return (1-t)**3*a+3*(1-t)**2*t*(a+da*k)+3*(1-t)*t*t*(b+db*l)+t**3*b
def rmin(P):
    q=np.diff(P,axis=0);l=np.linalg.norm(q,axis=1);w=q/l[:,None];a=np.arccos(np.clip((w[1:]*w[:-1]).sum(1),-1,1));return ((l[1:]+l[:-1])/2/np.maximum(a,1e-9)).min()
def vir(el):
    yv=np.array([.0,np.cos(np.radians(el)),np.sin(np.radians(el))]);n=yv-d*(yv@d);n/=np.linalg.norm(n);an=np.arccos(yv@d)
    return yv,[S0+RC*(np.sin(t)*d+(1-np.cos(t))*n) for t in np.linspace(0,an,16)]
best=None                                                # une seule courbe, du fond de la sonde au départ de la boucle J6
for x_ in(63.5,65,67,69,71):
    for th in np.radians([-6,-2,2,5]):
        fin=np.array([x_,33.6*np.cos(th),33.6*np.sin(th)]);dfin=np.array([0,np.sin(th),-np.cos(th)])
        for a_ in range(4,31,2):
            for b_ in range(4,31,2):
                P=bez(S0,d,fin,dfin,a_,b_,40);R_=rmin(P)
                if P[:,0].min()>=63.3 and(best is None or R_>best[0]):best=(R_,x_,np.degrees(th),P)
R_,x_,th,P=best;print('câble : rayon mini %.1f, boucle rejointe à x=%.0f, %d°, x min %.1f'%(R_,x_,th,P[:,0].min()))
G1=np.vstack([[B],[S0]]);G2=P;cable=tube(np.vstack([G1,G2[1:]]),DC)
# --- paume : ancien logement rebouché
plein=P0+box(75,81.4,-15,23.8,-12.6,-1)+box(79,92,-15,17,-12.6,1.8)+box(91,93.6,-13.2,9,-10.4,.4)
Z0,Z1=-11.3,-1.;X0,X1,Y0=72.,94.,-10.5;XB,YB=62.9,11.
corps=box(X0,91.,Y0,40,Z0,Z1)+box(90.9,X1,Y0,40,-9.8,Z1)+box(XB,X0+.1,YB,40,Z0,Z1)
bos=lambda y,h,e=0,g=0:prisme([(y+1.6+e,Z0+.01),(y-1.6-e,Z0+.01),(y-.6-e,Z0-h),(y+.6+e,Z0-h)],77.5-g,86.5+g)
tenon=box(75,78.5,Y0,5,Z1-.01,Z1+1.4)
YC=-7.
tir=(corps^plein)
canal=lambda P,dd,w:balai(P,rond(dd))+balai(P,[(-w/2,0),(w/2,0),(w/2,9),(-w/2,9)])
Ps=np.array([O+.6*f,B-.3*f])
tir=tir-canal(Ps,3.65,3.3)-canal(np.vstack([[B+.5*f],G1[1:],G2[1:]]),4.2,3.6)
tir.volume()
def pyr(L):                                              # champ 122 x 74 devant l'objectif
    h,v=L*np.tan(np.radians(61)),L*np.tan(np.radians(37))
    return m3.Manifold.hull_points(np.array([O+.02*f+a*2*r+b*2*u for a in(-1,1) for b in(-1,1)]+[O+L*f+a*(h+2)*r+b*(v+2)*u for a in(-1,1) for b in(-1,1)]))
tir=tir-pyr(6.);print('fenêtre',round(tir.volume()));lame=box(76,88,Y0-1,3.5,Z0+1.3,Z0+2.5)+box(75.2,76,Y0-1,3.5,Z0-1,Z0+2.5)+box(88,88.8,Y0-1,3.5,Z0-1,Z0+2.5)
tir=tir-lame+bos(YC,.8)+tenon-box(80,89,18,40,-8.4,-5.2)
print('lame');tir.volume();tir=max(tir.decompose(),key=lambda m:m.volume())
# --- logement
j=.15
log=box(X0-j,91.+j,Y0-.3,40,Z0-j,Z1+j)+box(91,X1+.2,Y0-.3,40,-9.8-j,Z1+j)+box(XB-j,X0,YB-.3,40,Z0-.6,Z1+j)+box(75-j,78.5+j,Y0-.3,40,Z1,Z1+1.4+j)
log=log+bos(YC-.05,1.05,.1,.2)
# entrée évasée pour rentrer le cliquet
ch=prisme([(12,Z0-j+.05),(40,Z0-3.4),(40,Z0-j+.05)],77.3,86.7)
def moins(k,*a):                                         # une soustraction évaluée à la fois
    for b in a:
        w=k.volume();c=(k^b).volume();k=k-b;assert abs(k.volume()-(w-c))<.5,(k.volume(),w,c)
    return k
assert ch.volume()>0
paume=moins(plein,log,ch,pyr(6.)^box(90,97,-12,30,-9.9,1.2),tube(np.vstack([G1[1:],G2[1:]]),4.6))
print('logement');paume.volume();ds=paume.decompose();print('paume corps',[round(m.volume(),1) for m in ds][:6]);paume=max(ds,key=lambda m:m.volume())
if __name__=='__main__':
    D=dict(paume=paume,tiroir=tir,sonde=sonde,lentille=lentille,cable=cable,doigt=L('doigt'),puissance=L('cables_main_puissance'),bus=L('cables_main_bus'),poignet=L('poignet'))
    pickle.dump({n:(np.array(m.to_mesh().vert_properties)[:,:3],np.array(m.to_mesh().tri_verts)) for n,m in D.items()},open('main.pkl','wb'))
    v=lambda a,b:round((a^b).volume(),2);mob=U(tir,sonde,lentille)
    print('repos',{n:v(mob,D[n]) for n in('paume','doigt','puissance','bus','poignet')},'câble',{n:v(cable,D[n]) for n in('paume','tiroir','puissance','bus','poignet','doigt')},'sonde/tiroir',v(sonde,tir))
    # sortie : la lame fléchit de 0,8 mm, on la retire du test et on mesure sa course à part
    sans=tir-box(75,89,Y0-1,3.4,Z0-2,Z0+1.31);fixe=paume+D['doigt']
    print('sortie sans la lame',[(t,v((sans+sonde+lentille).translate([0,t,0]),fixe)) for t in(.5,2,5,10,15,20,25,30,35,40)])
    cin=cable^box(50,100,0,24.5,-30,30);print('sortie du câble côté paume',[(t,v(cin.translate([0,t,0]),paume)) for t in(1,3,6,10,15,20,30)])
    print('doigt 0 à 60° / tiroir',[v(D['doigt'].translate([-93.5,0,-15.5]).rotate([0,-a,0]).translate([93.5,0,15.5]),mob) for a in(0,10,23,40,60)])
    lam=tir^box(76,88,Y0-1,3.4,Z0-2,Z0+1.31)
    print('lame relevée de',[(h,max(v(lam.translate([0,t,h]),paume) for t in(1,3,6,10,14,18,22,26,30))) for h in(0,.6,.8,.95)],'jeu au-dessus 1.2')
    print('jeu avant (X)',[v(tir.translate([e,0,0]),paume) for e in(.1,.3,.6)])
    b,h,l,dl,E=12,1.3,3.5-YC,.85,1800
    F=3*E*b*h**3/12/l**3*dl;print('cliquet: force N %.1f, contrainte MPa %.1f, traction ~%.0f N'%(F,1.5*E*h*dl/l**2,F*(.8+.3)/(1-.24)))
    print('masses pleines g: tiroir',round(tir.volume()*1.27e-3,1),'paume avant',round(P0.volume()*1.27e-3,1),'après',round(paume.volume()*1.27e-3,1))
    for n,m in(('tiroir-main',tir),('paume-modifiee',paume)):
        q=m.to_mesh();V=np.array(q.vert_properties)[:,:3]
        if n!='tiroir-main':V=(V*[-1,-1,1])
        else:V=V-V.min(0)
        t=trimesh.Trimesh(V,np.array(q.tri_verts));t.export(n+'.stl');print(n,'étanche',trimesh.load_mesh(n+'.stl').is_watertight,t.extents.round(1))
    COL.update(paume='#f0c4b0',tiroir='#ef8a24',sonde='#3f7fd0',cable='#222')
    b=(55,105,-28,35)
    coupe({k:D[k] for k in('paume','tiroir','sonde','cable')},[('z',-3,b),('z',-5,b),('z',-8,b),('z',-10.8,b),('y',-7,(55,105,-28,35)),('y',9,b),('x',82,(-30,30,-28,35)),('x',68,(-30,30,-28,35))],'c1.png',560)
