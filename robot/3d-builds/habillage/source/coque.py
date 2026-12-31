"""Skins of One, drawn over the real robot in its rest pose. usage: coque.py <corner radius> <honeycomb 0|1> <out.npz> [boite|galet|nacelle|jupe|roues|bloc]
Only for the eye: nothing holds, nothing is checked."""
import sys,numpy as np,manifold3d as m3,trimesh
from shapely.geometry import Polygon,box,Point,MultiPolygon
from shapely import affinity
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pied
RC,NID,OUT=float(sys.argv[1]),int(sys.argv[2]),sys.argv[3];SOCLE=sys.argv[4] if len(sys.argv)>4 else 'boite'
R0,HR,HY=261.,50.5,58.5;G=4.5                    # radius of the S, half sections, half gap at J1 and J2
P=[]
def pose(link,mat,v,f):P.append((link,mat,np.asarray(v,np.float32),np.asarray(f,np.int32)))
def man(link,mat,k):
    k=k.to_mesh();pose(link,mat,np.asarray(k.vert_properties)[:,:3],np.asarray(k.tri_verts))
def M(v,f):
    t=trimesh.Trimesh(v,f,process=False);t.merge_vertices(digits_vertex=5)
    if t.volume<0:t.invert()
    k=m3.Manifold(m3.Mesh(t.vertices.astype(np.float32),t.faces.astype(np.uint32)));assert k.status()==m3.Error.NoError,k.status();return k
hull=lambda p:m3.Manifold.hull_points(np.asarray(p,float))
def rect(a,b,r,n=8):
    """rounded rectangle, counterclockwise"""
    r=min(r,a-.01,b-.01);o=[]
    for cx,cy,t in((a-r,b-r,0),(-a+r,b-r,90),(-a+r,-b+r,180),(a-r,-b+r,270)):
        u=np.radians(np.linspace(t,t+90,n));o+=list(np.c_[cx+r*np.cos(u),cy+r*np.sin(u)])
    return np.array(o)
def arc(c,q,a):
    """section points (radial,y) carried to angle a of the arc centred at (0,c)"""
    a=np.radians(a);r=R0+q[:,0];return np.c_[r*np.cos(a),q[:,1],c+r*np.sin(a)]
def tube(c,a0,a1,hr=HR,hy=HY,r=RC,b0=1.2,b1=1.2):
    """solid length of tube, edges broken at both ends"""
    d=np.degrees(1/R0);A=[];S=[]
    for t in np.linspace(0,90,4 if b0<3 else 14):A.append(a0+b0*(1-np.cos(np.radians(t)))*d);S.append(b0*(1-np.sin(np.radians(t))) if b0 else 0)
    m=np.arange(a0+b0*d+1,a1-b1*d-.5,1.5);A+=list(m);S+=[0]*len(m)
    for t in(90,60,30,0):A.append(a1-b1*np.sin(np.radians(t))*d);S.append(b1*(1-np.sin(np.radians(t))) if b1 else 0)
    k=np.argsort(np.array(A),kind='stable');A=np.array(A)[k];S=np.array(S)[k];ok=np.r_[True,np.diff(A)>1e-6];A,S=A[ok],S[ok]
    V=[arc(c,rect(hr-s,hy-s,max(r-s,.4)),a) for a,s in zip(A,S)];n=len(V[0]);N=len(V);F=[]
    for i in range(N-1):
        for j in range(n):
            u,w=i*n+j,i*n+(j+1)%n;F+=[(u,w,u+n),(w,w+n,u+n)]
    V=np.vstack(V+[V[0].mean(0)[None],V[-1].mean(0)[None]])
    for j in range(n):F+=[(N*n,(j+1)%n,j),(N*n+1,(N-1)*n+j,(N-1)*n+(j+1)%n)]
    return M(V,F)
def bande(c,a0,a1,q,ep=1.4):
    """a strip that follows the arc: open section q, given thickness inwards"""
    q=np.asarray(q,float);t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.c_[t[:,1],-t[:,0]]
    if ((q)*n).sum()<0:n=-n
    pr=np.vstack([q,(q-n*ep)[::-1]]);A=np.linspace(a0,a1,max(2,int((a1-a0)/1.5)));V=np.vstack([arc(c,pr,a) for a in A]);k=len(pr);F=[]
    for i in range(len(A)-1):
        for j in range(k):u,w=i*k+j,i*k+(j+1)%k;F+=[(u,w,u+k),(w,w+k,u+k)]
    return V,F
# ---- honeycomb sheet: a flat outline, true hexagons all over, cut clean at the rim
PAS,MUR=5.6,2.4
def tole(contour,bord,pas=PAS,mur=MUR,o=(0,0),fin=None):
    dedans=contour.buffer(-bord);x0,y0,x1,y1=contour.bounds;ra=(pas-mur)/np.sqrt(3);H=[]
    hx=Polygon([(ra*np.sin(t),ra*np.cos(t)) for t in np.radians(np.arange(0,360,60))]);dy=pas*np.sqrt(3)/2
    for j in range(int((y0-o[1])//dy)-1,int((y1-o[1])//dy)+2):
        for i in range(int((x0-o[0])//pas)-1,int((x1-o[0])//pas)+2):
            h=affinity.translate(hx,o[0]+(i+(j%2)/2)*pas,o[1]+j*dy)
            if not h.intersects(dedans):continue
            h=h.intersection(dedans)
            for g in(h.geoms if hasattr(h,'geoms') else[h]):
                if g.geom_type=='Polygon' and g.area>.16*hx.area:H.append(Polygon(g.exterior).simplify(.005))
    return Polygon(contour.exterior,[list(h.exterior.coords) for h in H])
def pose_tole(link,pol,f,ep=1.3,fin=6.,mat='tole'):
    """the sheet folded in space by f(x,y,depth)"""
    R=[pol.exterior]+list(pol.interiors);pts=[];an=[]
    for kr,r in enumerate(R):
        c=np.array(r.coords)[:-1]
        if kr==0:
            o=[]
            for a,b in zip(c,np.roll(c,-1,0)):
                n=max(1,int(np.linalg.norm(b-a)/fin));o+=[a+(b-a)*k/n for k in range(n)]
            c=np.array(o)
        pts.append(c);an.append(sum(map(len,pts)))
    p=np.vstack(pts);import shapely;d=0;rg=[]
    for c in pts:rg.append(np.round(c,6))
    p=np.vstack(rg);ix={(float(x),float(y)):i for i,(x,y) in enumerate(p)}
    T=shapely.get_parts(shapely.constrained_delaunay_triangles(Polygon(rg[0],rg[1:])));t=np.array([[ix[(float(x),float(y))] for x,y in shapely.get_coordinates(g)[:3]] for g in T])
    x=p[t];u,w=x[:,1]-x[:,0],x[:,2]-x[:,0];s=u[:,0]*w[:,1]-u[:,1]*w[:,0];t=np.where(s[:,None]<0,t[:,::-1],t);n=len(p)
    V=np.vstack([f(p[:,0],p[:,1],0.),f(p[:,0],p[:,1],ep)]);F=[t,t[:,::-1]+n];d=0
    for k,c in enumerate(pts):
        i=np.arange(len(c))+d;j=np.roll(i,-1);F+=[np.c_[i,i+n,j],np.c_[j,i+n,j+n]];d+=len(c)
    pose(link,mat,V,np.vstack(F))
BORD=2.2
def segment(link,c,a0,a1,b0=1.2):
    """tube between two angles: solid, or solid edges with four sheets"""
    if not NID:man(link,'peau',tube(c,a0,a1,b0=b0));return
    d=np.degrees(1/R0);e=5*d;man(link,'peau',tube(c,a0,a0+e,b1=.3));man(link,'peau',tube(c,a1-e,a1,b0=.3));m=RC+2.
    for sr in(1,-1):
        for sy in(1,-1):
            u=np.radians(np.linspace(0,90,9));q=np.vstack([[HR-m,HY],np.c_[HR-RC+RC*np.sin(u),HY-RC+RC*np.cos(u)],[HR,HY-m]])*[sr,sy];q=np.vstack([q[0]-[0,sy*2.4],q,q[-1]-[sr*2.4,0]]);V,F=bande(c,a0+e-.02,a1-e+.02,q);pose(link,'peau',V,F)
    ra=HR-m-.35;p0,p1=np.radians(a0+e),np.radians(a1-e)
    A=np.linspace(p0,p1,int((p1-p0)*180/np.pi/1.2)+2);co=Polygon(np.vstack([np.c_[(R0+ra)*np.cos(A),(R0+ra)*np.sin(A)],np.c_[(R0-ra)*np.cos(A),(R0-ra)*np.sin(A)][::-1]]))
    po=tole(co,BORD);h=HY-.7
    pose_tole(link,po,lambda x,y,z:np.c_[x,np.full_like(x,-h+z),c+y]);pose_tole(link,po,lambda x,y,z:np.c_[x,np.full_like(x,h-z),c+y])
    for sr in(1,-1):                                                                       # the two curved faces, unrolled
        r=R0+sr*(HR-.7);pas=(p1-p0)*r;w=HY-m-.35;po=tole(box(p0*r,-w,p1*r,w),BORD,o=((p0+p1)/2*r,0))
        pose_tole(link,po,lambda x,y,z,r=r,sr=sr:np.c_[(r-sr*z)*np.cos(x/r),y,c+(r-sr*z)*np.sin(x/r)])
g=np.degrees(G/R0)
AE=103.                                                                                    # where the shoulder begins
PIED=SOCLE in('roues','bloc');A0=-46. if PIED else -76.                         # with the new foot, the S begins where the foot ends
segment('chassis',462,A0,90-g,1.2 if SOCLE=='boite' or PIED else 18.);segment('s2_1',984,-180+0,-90-g) if 0 else segment('s2_1',984,-180+g,-90-g);segment('s3_1',984,AE+.35,180-g)
# ---- the two gaps: a core in the colour, 9 mm between the ends
man('chassis','fente',tube(462,90-g-1.5,90+g+1.5,HR-3.2,HY-3.2,max(RC-3,2),0,0));man('s2_1','fente',tube(984,180-g-1.5,180+g+1.5,HR-3.2,HY-3.2,max(RC-3,2),0,0))
# ---- shoulder: one plain cylinder across the end of the S, its middle turns with the arm
def cyl(c,r,y0,y1,b=1.2,n=160):
    t=np.linspace(0,2*np.pi,n,endpoint=False);p=[]
    for e,s in((0,b),(b*.3,b*.3),(b,0)):
        for y in(y0+e,y1-e):p.append(np.c_[c[0]+(r-s)*np.cos(t),np.full(n,y),c[1]+(r-s)*np.sin(t)])
    return hull(np.vstack(p))
def boite(x0,x1,y0,y1,z0,z1):return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
J3,J4,J5=(0.,1245.),(190.,915.9),(360.,1210.4);Y0,Y1=-46.5,42.5
def membre(a,b,s0,w0,y0,s1,w1,y1,r,n=8):
    """limb between two joints: section w wide, y0..y1, from s0 to s1 along the line"""
    a,b=np.array(a),np.array(b);d=(b-a)/np.linalg.norm(b-a);t=np.array([-d[1],d[0]]);p=[]
    for s,w,(u,v) in((s0,w0,y0),(s1,w1,y1)):
        q=rect(w,(v-u)/2,r,n);c=a+d*s;p.append(np.c_[c[0]+q[:,0]*t[0],q[:,1]+(u+v)/2,c[1]+q[:,0]*t[1]])
    return hull(np.vstack(p))
RJ,YJ=53.,61.;ep=(tube(984,88.,AE,b0=0)^boite(-200,-2,-100,100,1100,1400))-cyl(J3,RJ+1.3,-90,90,.01);bouts=cyl(J3,RJ,-YJ,YJ)
vide=cyl(J3,RJ+1.4,Y0-1.3,Y1+1.3,0.01)
for k in range(0,15):                                                                       # room for the arm, from unfolded to folded
    an=np.radians(-20-6.8*k);b=(J3[0]+380*np.cos(an),J3[1]+380*np.sin(an));vide=vide+membre(J3,b,0,34,(Y0-1.3,Y1+1.3),140,31,(Y0-1.3,Y1+1.3),2,4)
man('s3_1','peau',ep-vide);man('s3_1','joint',bouts-boite(-90,90,Y0-1.3,Y1+1.3,1100,1400))
RB=min(RC,14)
man('bras','joint',cyl(J3,RJ,Y0,Y1));man('bras','peau',membre(J3,J4,20,33,(Y0+2,Y1-2),95,26.5,(-37.,25.),RB)+membre(J3,J4,94.8,26.5,(-37.,25.),372,25,(-37.,25.),RB))
man('avant_bras','joint',cyl(J4,37,-45.5,36.5));man('avant_bras','peau',(membre(J4,J5,10,28,(-43.5,34.5),82,21,(-33.,23.),RB)+membre(J4,J5,81.8,21,(-33.,23.),330,20,(-33.,23.),RB)))
man('poignet','joint',cyl(J5,32,-38.5,29))
# ---- base: a low box, and its saddle around the foot
RP=26 if NID else 44;X,Y=325.,135.;Z0,Z1=13.,138.;rt=4. if NID else 12.
def plaque(z0,z1,rb,rt):
    p=[]
    for z,s in[(z0+rb*(1-np.cos(u)),rb*(1-np.sin(u))) for u in np.radians((0,30,60,90))]+[(z1-rt*(1-np.cos(u)),rt*(1-np.sin(u))) for u in np.radians((90,75,60,45,30,15,0))]:p.append(np.c_[rect(X-s,Y-s,RP-s,14),np.full(56,z)])
    return hull(np.vstack(p))
trous=cylz=lambda x,r:m3.Manifold.cylinder(120,r,r,96).translate([x,0,60])
prisme=lambda e,z0,z1:hull(np.vstack([np.c_[rect(X-e,Y-e,max(RP-e,1),14),np.full(56,z)] for z in(z0,z1)]));creux=prisme(3,-10,Z1-3)
def superellipse(a,b,n,k=120):
    t=np.linspace(0,2*np.pi,k,endpoint=False);c,s_=np.cos(t),np.sin(t);return np.c_[a*np.sign(c)*np.abs(c)**(2/n),b*np.sign(s_)*np.abs(s_)**(2/n)]
DOUX={'galet':dict(x=342.,y=151.,n=5.,z0=40.,zm=82.,z1=130.,bas=24.,haut=70.,e=2.2),                 # a pebble: domed top, belly tucked in
      'nacelle':dict(x=340.,y=150.,n=5.,z0=56.,zm=84.,z1=128.,bas=16.,haut=64.,e=2.2)}                  # thinner and higher, the wheels show under it
def doux(q,off=0.):
    """soft body: a squircle whose inset follows a superellipse above and below its widest line"""
    p=[]
    for u in np.linspace(0,1,15):p.append(np.c_[superellipse(q['x']-off-q['bas']*(1-(1-u**2)**.5),q['y']-off-q['bas']*(1-(1-u**2)**.5),q['n']),np.full(120,q['zm']-(q['zm']-q['z0']-off)*u)])
    for u in np.linspace(0,1,25):
        i=q['haut']*(1-(1-u**q['e'])**(1/q['e']));p.append(np.c_[superellipse(q['x']-off-i,q['y']-off-i,q['n']),np.full(120,q['zm']+(q['z1']-off-q['zm'])*u)])
    return hull(np.vstack(p))
def pied_doux(z0,z1,ev=46.):
    """foot that flows into the body: sections widen as they go down"""
    Z=np.linspace(z0,z1,22);k=m3.Manifold()
    S=[np.c_[superellipse(48+ev*max(0,1-(z-z0)/70)**2.6,HY-9+ev*.75*max(0,1-(z-z0)/70)**2.6,4.5,64)+[152,0],np.full(64,z)] for z in Z]
    for a,b in zip(S,S[1:]):k=k+hull(np.vstack([a,b]))
    return k
def coins(x,y,X,Y,r):
    """signed distance to a rectangle with round corners"""
    a,b=np.abs(x)-X+r,np.abs(y)-Y+r;return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-r
def dessus(d,z,r):
    """the same outline pulled up to z=0, its top edge rounded"""
    a,b=d+r,z+r;return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-r
def fond2(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)                      # two volumes that melt into each other
def bosse(x,y,z,cx,R,z1,r=5.):return dessus(np.hypot(x-cx,y)-R,z-z1,r)
def volume(f,lo,hi,pas):
    from skimage.measure import marching_cubes
    ax=[np.arange(a,b+pas,pas) for a,b in zip(lo,hi)];v,t,_,_=marching_cubes(f(*np.meshgrid(*ax,indexing='ij')).astype(np.float32),0.);k=m3.Manifold(m3.Mesh((v*pas+np.array(lo)).astype(np.float32),t[:,::-1].astype(np.uint32)));assert k.status()==m3.Error.NoError,k.status();return k if k.volume()>0 else M(v*pas+np.array(lo),t)
def roue(x,s):
    """painted wheel, flush with the side: rim, ten spokes, hub"""
    c=(x,48.);yo=s*135.5;k=cyl(c,47,*sorted((yo,s*90)),1.5)-cyl(c,40.5,*sorted((yo+s,yo-s*8)),.01)+cyl(c,15,*sorted((yo-s*.5,yo-s*9)),1.2)
    for i in range(10):
        a=np.radians(36*i+8);q=rect(4.3,3.7,1.2,4);k=k+hull(np.vstack([np.c_[c[0]+t*np.cos(a)-q[:,0]*np.sin(a),q[:,1]+yo-s*4.6,c[1]+t*np.sin(a)+q[:,0]*np.cos(a)] for t in(13,41)]))
    return k
def coupe(c):
    """everything above the end of the foot: a plane across the S"""
    return boite(-100,900,-300,300,0,900).rotate([0,-A0,0]).translate([0,0,c])
if SOCLE=='roues':                                                                         # base of proposal 4: a soft body, wheels showing in their arches
    H1=121.;arches=m3.Manifold()
    for x in(-250,250):
        for y in((-150,-86),(86,150)):arches=arches+cyl((x,48.),51.5,*y,.01)
    def corps(x,y,z):
        d=dessus(coins(x,y,327,135,66),z-H1,40.)
        for w in(-250,250):d=fond2(d,dessus(np.hypot(x-w,z-48)-60,np.abs(y)-136,9.),16.)
        d=fond2(d,bosse(x,y,z,-260,41,H1+3),14.);d=fond2(d,bosse(x,y,z,258,35,H1+3),14.)
        return np.maximum(pied.conge(x,y,z,pied.fut(x,y,z,H1,HR,HY,RC),d,H1),55.-z)
    k=volume(corps,(-340,-150,50),(340,150,330),2.)-coupe(462)
    man('chassis','base',k-arches-trous(-260,31)-trous(258,27))
    bas=hull(np.vstack([np.c_[rect(327-a,135-b,66-a,16),np.full(64,z)] for z,a,b in((53.6,1.,1.),(40,3.,1.5),(28,14.,3.),(26,17.,5.))]))
    man('chassis','base',bas-arches);man('chassis','dessous',(boite(-300,300,-90,90,30,70)+boite(-190,190,-126,126,40,70)))
    for x in(-250,250):
        for y in(1,-1):man('chassis','base',roue(x,y))
elif SOCLE=='bloc':                                                                        # base of proposal 8: one rounded block with a lid, wheels hidden
    H1=125.;X,Y=326.,135.;pl=lambda d,z0,z1,rb,rt,r=54.:hull(np.vstack([np.c_[rect(X-d-e,Y-d-e,r-d-e*.7,20),np.full(80,z)] for z,e in[(z0+rb*(1-np.cos(u)),rb*(1-np.sin(u))) for u in np.linspace(0,np.pi/2,10)]+[(z1-rt*(1-np.sin(u)),rt*(1-np.cos(u))) for u in np.linspace(0,np.pi/2,10)]]))
    man('chassis','base',pl(0,18.,H1-7,11.,4.5)-pl(8,90,200,.1,.1)-pl(5,-10,60,.1,.1))
    man('chassis','base',pl(5.2,H1-20,H1,.1,7.)-trous(-260,31)-trous(258,27));man('chassis','dessous',pl(14,22,60,.1,.1))
    for x,ra in((-260,38),(258,33)):man('chassis','base',(m3.Manifold.cylinder(H1+2-100,ra,ra-.8,96)-m3.Manifold.cylinder(90,ra-5.5,ra-5.5,96)).translate([x,0,100]))
    k=volume(lambda x,y,z:np.maximum(pied.conge(x,y,z,pied.fut(x,y,z,H1,HR,HY,RC),dessus(coins(x,y,X-5.2,Y-5.2,48.8),z-H1+.3,7.),H1),np.maximum(H1-3-z,coins(x-112,y,168,Y-5.2,40))),(-60,-134,H1-6),(290,134,330),2.)
    man('chassis','pied',k-coupe(462)-m3.Manifold.cylinder(60,33.5,33.5,96).translate([258,0,90]))
elif SOCLE=='jupe':                                                                          # a square base: straight sides down to 7 mm from the floor, no wheel in sight
    RP=16;X,Y=328.,136.;H1=132.;pl=lambda d,z0,z1,rt:hull(np.vstack([np.c_[rect(X-d-s_,Y-d-s_,RP-d-s_*.6,16),np.full(64,z)] for z,s_ in[(z0,2.),(z0+2,0.)]+[(z1-rt*(1-np.sin(u)),rt*(1-np.cos(u))) for u in np.linspace(0,np.pi/2,12)]]))
    man('chassis','base',pl(0,7.,H1,6.)-pl(3.,-20.,H1-3,4.)-trous(-260,31)-trous(258,27))
    man('chassis','pied',pied_doux(H1-2,232,16.)-tube(462,-76,-30,HR+.1,HY+.1,RC,0,0))
elif SOCLE!='boite':
    q=DOUX[SOCLE];zp=q['z1']-7
    man('chassis','base',doux(q)-doux(q,3.)-trous(-260,31)-trous(258,27)-boite(-400,400,-200,200,-10,q['z0']+.5))
    man('chassis','pied',pied_doux(zp,232)-tube(462,-76,-30,HR+.1,HY+.1,RC,0,0)-doux(q,.2))
elif NID:
    zb,zt=Z0+7,Z1-9
    man('chassis','peau',plaque(zt,Z1,.4,rt)-trous(-260,31)-trous(258,27)-prisme(2.2,0,Z1-3));man('chassis','peau',plaque(Z0,zb,1.5,.4)-prisme(2.2,0,300))
    q=rect(X-.7,Y-.7,RP,24);q=np.vstack([q,q[:1]]);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];per=sl[-1];pas=per/round(per/PAS)
    nq=np.gradient(q,axis=0);nq=np.c_[nq[:,1],-nq[:,0]];nq/=np.linalg.norm(nq,axis=1)[:,None];nq[-1]=nq[0]
    po=tole(box(0,zb-.5,per,zt+.5),2.,pas=pas,o=(0,(zb+zt)/2))
    def tour(x,y,z):
        i=lambda k:np.interp(x,sl,q[:,k]);j=lambda k:np.interp(x,sl,nq[:,k]);return np.c_[i(0)-z*j(0),i(1)-z*j(1),y]
    pose_tole('chassis',po,tour);man('chassis','fond',prisme(12,Z0+1,Z1-4)-prisme(13.5,0,Z1-6))
else:man('chassis','base',plaque(Z0,Z1,5,rt)-trous(-260,31)-trous(258,27)-creux)
if SOCLE=='boite':man('chassis','pied',hull(np.vstack([np.c_[rect(48,HY-9,min(RC,12),8)+[152,0],np.full(32,z)] for z in(Z1-2,232)]))-tube(462,-76,-30,HR+.1,HY+.1,RC,0,0))
if not NID:                                                                                 # the orange line along the inside of the curve
    for link,c,a0,a1 in(('chassis',462,-75.2 if SOCLE=='boite' else -70.,90-g-.4),('s2_1',984,-180+g+.4,-90-g-.4),('s3_1',984,AE+.8,180-g-.4)):
        for sy in(1,-1):
            u=np.radians(np.linspace(33,47,6));q=np.c_[-(HR-RC+(RC+.35)*np.sin(u)),sy*(HY-RC+(RC+.35)*np.cos(u))];V,F=bande(c,a0,a1,q,.8);pose(link,'filet',V,F)
# ---- frosted skin: how much of the orange reaches each point, from the line of cables out to the edges
def lueur(v,link,mat):
    x,z=v[:,0],v[:,2]
    def seg(a,b):
        a,b=np.array(a),np.array(b);p=np.c_[x,z]-a;d=b-a;t=np.clip(p@d/(d@d),0,1);return np.linalg.norm(p-t[:,None]*d,axis=1)
    if mat=='base':return .92*np.exp(-(seg((-225,74),(235,74))/36)**2)
    if mat=='pied':return .5*np.exp(-(seg((152,80),(152,200))/30)**2)
    if link=='bras':return .95*np.exp(-(seg(J3,J4)/15.5)**2)
    if link=='avant_bras':return .95*np.exp(-(seg(J4,J5)/13)**2)
    c=462 if link=='chassis' else 984;return .97*np.exp(-(np.abs(np.hypot(x,z-c)-R0)/29)**2)
GL={}
if not NID:
    for i,(l,m,v,f) in enumerate(P):
        if m not in('peau','base','pied'):continue
        w,g_=trimesh.remesh.subdivide_to_size(v,f,6.,max_iter=14);t=trimesh.Trimesh(w,g_,process=False);t.merge_vertices(digits_vertex=3);P[i]=(l,m,np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.int32));GL[f'g{i}']=lueur(P[i][2],l,m).astype(np.float32)
np.savez_compressed(OUT,n=len(P),socle=SOCLE,**GL,**{f'{k}{i}':x for i,(l,m,v,f) in enumerate(P) for k,x in(('l',l),('m',m),('v',v),('f',f))})
print(len(P),'parts',sum(len(p[3]) for p in P),'triangles')
