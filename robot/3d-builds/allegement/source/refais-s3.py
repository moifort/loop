"""S3, lighter and clean. Replays from live/project, writes agents/s3/project/. Run: PYTHONPATH=W/w W/w/run.sh W/agents/s3/refais.py
Polar frame of S3: r, y, t (deg) around the axis (x 0, z 984); t = 0 at J2, 90 at J3; robot point = (-r cos t, y, 984 + r sin t)."""
from commun import *
import outils
ICI=Path(__file__).resolve().parent;SO=ICI/'project';SO.mkdir(exist_ok=True)
CS=m3.CrossSection;OLD=K('s3_1');big=lambda k:max(k.decompose(),key=lambda q:q.volume())
def bx(x0,x1,y0,y1,z0,z1):return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def rect(a,b,c,d):return CS([np.array([[a,c],[b,c],[b,d],[a,d]],float)])
def tour(cs,t0,t1):
    k=cs.revolve(int(360/abs(t1-t0)*max(8,abs(t1-t0)*1.0)) if 0 else 720,t1-t0).rotate([0,0,t0])
    return k.transform(np.array([[-1,0,0,0],[0,0,1,0],[0,1,0,984.]]))
sect=lambda r0,r1,y0,y1,t0,t1:tour(rect(r0,r1,y0,y1),t0,t1)
def ouvrir(cs,R=6):return cs.offset(-R,m3.JoinType.Round,2,48).offset(R,m3.JoinType.Round,2,48)
def courbe(cs,h0,h1,f,arr=0):
    """2D window extruded h0..h1, then bent by f(points). arr = edge rounding on the h1 side"""
    k=cs.extrude(h1-h0-arr).translate([0,0,h0])
    if arr:
        n=4;L=[k]
        for i in range(n):
            a=np.pi/2*(i+1)/n;o=arr*(1-np.cos(a));L.append(cs.offset(o,m3.JoinType.Round,2,48).extrude(arr*.0+arr/n+ (3 if i==n-1 else .01)).translate([0,0,h1-arr+arr*i/n]))
        k=U(L)
    k=k.refine_to_length(4);q=k.warp_batch(f)
    return q if q.volume()>0 else k.mirror([1,0,0]).warp_batch(lambda p:f(p*[-1,1,1]))
def radial(R):  # u = y, v = arc length at radius R from t = 0, h = r
    def f(p):t=p[:,1]/R;return np.c_[-p[:,2]*np.cos(t),p[:,0],984+p[:,2]*np.sin(t)]
    return f
def flanc(s=1,R=261.):  # u = r - 261 , v = arc length, h = s*y
    def f(p):t=p[:,1]/R;r=p[:,0]+R;return np.c_[-r*np.cos(t),s*p[:,2],984+r*np.sin(t)]
    return f
def miroir_si(cs,s):return cs
def outils_gr(k,e):return U([k.translate([a*e,b*e,c*e]) for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1)])
rad=np.radians;ar=lambda R,t:R*rad(t)
def maison(u0,u1,v0,v1):  # pentagon: 45 deg roof towards +v, printable without support
    m=(u0+u1)/2;h=(u1-u0)/2;return CS([np.array([[u0,v0],[u1,v0],[u1,v1-h],[m,v1],[u0,v1-h]],float)])
def losanges(w,v0,v1,T,n=12.):
    """diagonal truss: ribs n wide, half width w, last diamond closes at v1"""
    q=lambda c:CS([np.array([[0,c-T/2],[w,c],[0,c+T/2],[-w,c]],float)]);a=np.hypot(w,T/2);d=n/2
    def cell(c0,c):return CS([np.array([[c0,c-T/2],[c0+w,c],[c0,c+T/2],[c0-w,c]],float)]).offset(-d,m3.JoinType.Miter,4)
    r=rect(-w,w,v0,v1);L=[]
    for i in range(-1,4):
        c=v1-T/2-i*T;L.append(cell(0,c));
        for s in(-1,1):L.append(cell(s*w,c-T/2) if 1 else 0)
    return ouvrir(m3.CrossSection.batch_boolean(L,m3.OpType.Add)^r)
# ---------------------------------------------------------------- s3_1
RC=24.;peau=rect(213+RC,309-RC,-56+RC,56-RC).offset(RC,m3.JoinType.Round,2,96)
E=4.;creux=peau.offset(-E,m3.JoinType.Round,2,96)
G0,G1,YF=242.,284.,-33.
goul=rect(G0,G1,-70,YF);murs=rect(G0-E,G1+E,-70,YF+E)^peau
prof=(peau-creux)+murs-goul
Z0=988.;H1012=1012.5
tube=tour(prof,-3,44.);plein=tour(peau,-3,44.)
haut=lambda k,z:k.trim_by_plane([0,0,1],z)
bas=lambda k,z:k.trim_by_plane([0,0,-1],-z)
# base kept from the old part: slabs, mast socket, screw column, without the old channel
coeur=bas(haut(OLD,Z0),1057.)-bx(-320,-200,-60,-24.5,980,1100)
coeur=coeur-(haut(plein,1000.5)-haut(tour(creux,-3,44),1000.5)) # old 5 mm skin replaced
dalle=bas(haut(plein,1049.),1057.)-bx(-320,-200,-60,YF+E/2,1040,1070)-m3.Manifold.hull(bx(-292,-230,-24,28,1040,1070))
neuf=haut(tube,Z0)+coeur+dalle
neuf=neuf-bx(-301,-221.5,-60,-24.5,980,H1012) # J2 opening, one single bay
# feathers left by the opening in the two corners
neuf=neuf-bx(-320,-200,-60,-43.,980,H1012)
# trough for the USB leaving J2
neuf=neuf-m3.Manifold.batch_hull([bx(-234.5,-223,-40,-16.6,980,981),bx(-234.5,-223,-40,-16.6,992,993),bx(-243,-227,-40,-24.4,1009,1010)])
# top: old part from 43.5 deg on, camera sleeve and screw boss below
haut_v=OLD^sect(180,340,-70,70,43.4,60);cam=OLD^sect(200,237,-51.5,70,34.5,43.6)
bord=sect(232,G0,-54,-29,33.5,42.8)^plein
rampe=U([]) if 0 else m3.Manifold()
# end wall of the channel: straight ramp from the floor up to the skin
def pris(P_,r0,r1): # polygon in (y, arc length at 261), extruded along r
    c=CS([np.array(P_,float)]);c=c if c.area()>0 else CS([np.array(P_[::-1],float)]);assert c.area()>0;return courbe(c,r0,r1,radial(261.))
v0,v1=ar(261,36.5),ar(261,43.6);yh=YF-23
rampe=pris([[YF,v0-3],[YF+E,v0-3],[YF+E,v0],[yh+E*1.3,v1],[yh,v1],[YF,v0]],G0-1,G1+1)^plein
vide=pris([[YF-.5,v0-.5],[YF+E+1,v0-.5],[YF+E+1,v1+4],[yh+E*1.3,v1+4],[yh+E*1.3,v1]],G0-.01,G1+.01)
neuf=(neuf-vide-sect(205,219.5,-50,50,34.8,45))+rampe+haut_v+cam+bord
# windows ---------------------------------------------------------------
F=[]
# base: skin between the two slabs, z 1002..1047
F+=[courbe(ouvrir(maison(a,b,ar(307,4.0),ar(307,11.9))),296,320,radial(307.)) for a,b in((-42,-6),(6,42))]
F+=[courbe(ouvrir(maison(a,b,ar(215,5.),ar(215,17.))),205,222,radial(215.)) for a,b in((17,43),(-39,-13))]
F+=[(ouvrir(maison(a,b,1002.5,1047))).extrude(20).transform(np.array([[1,0,0,0],[0,0,1,45],[0,1,0,0.]])) for a,b in((-297,-268),(-256,-227))]
# back, belly, +Y side of the tube
F.append(courbe(losanges(42,ar(307,15.3),ar(307,42.3),112),297,320,radial(307.)))
F+=[courbe(ouvrir(maison(a,b,ar(215,22.6),ar(215,34.3))),205,222,radial(215.)) for a,b in((6,42),(-42,-6))]
# +Y side: grid at 45 deg to the real vertical (x, z), so that no roof needs support
zone=(CS([np.array([[-R*np.cos(t),R*np.sin(t)] for R,L in((296,np.linspace(rad(14),rad(41.5),40)),(226,np.linspace(rad(41.5),rad(14),40))) for t in L][::-1])]))
assert zone.area()>0;zone=zone^rect(-320,-100,1062.5-984,300)
PAS,JX,JZ=[float(x) for x in os.environ.get('GRILLE','58,-232,112').split(',')];c=(PAS-12)/2*np.sqrt(2);h=PAS/np.sqrt(2)
gr_=m3.CrossSection.batch_boolean([CS([np.array([[x-c,z],[x,z-c],[x+c,z],[x,z+c]])]) for i in range(-5,6) for j in range(-5,6) for x,z in[(JX+(i+j)*h,JZ+(i-j)*h)]],m3.OpType.Add)
F.append(ouvrir(gr_^zone).extrude(25).transform(np.array([[1,0,0,0],[0,0,1,45],[0,1,0,984.]])))
# channel floor: one finger window, one wide window where the hub wires and the camera plug are
F.append(courbe(ouvrir(maison(-13.5,17.5,ar(261,22.8),ar(261,33.2))),20,-YF,flanc(-1),1.5))
W2=courbe(ouvrir(maison(-24,6,ar(261,36.),ar(261,52.)),5),20,70,flanc(-1))^sect(200,320,-70,0,30,43.6)
F.append(W2)
# J2 plugs: the middle of the two handle halves sits in one window of the floor, no printed clips any more
pg=U([K('poignee_j2'),K('prises_j2')]).transform(np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0.]])).slice(31.)
F.append(pg.hull().offset(.6,m3.JoinType.Round,2,24).extrude(9).transform(np.array([[1,0,0,0],[0,0,-1,-27.4],[0,1,0,0.]])))
F.append(ouvrir(maison(-258,-233.5,990,1042),4).extrude(9).transform(np.array([[1,0,0,0],[0,0,-1,-27.0],[0,1,0,0.]]))) # way out of the USB to J2
F.append(outils_gr(K('poignee_j2'),.4));F.append(outils_gr(K('vis_s3'),.12))
F.append(pris([[-28,ar(261,40.8)],[-28,ar(261,45)],[-51.9,ar(261,45)],[-51.9,ar(261,43.9)]],G1-.5,G1+E+.5)^sect(200,320,-52,0,30,43.39)) # tail of the channel wall
F.append(outils_gr(K('camera_scene'),.5));F.append(outils_gr(K('tiroir_gemini'),.2));F.append(outils_gr(K('prises_j2'),.5))
gorge=sect(238.,256.,-70,-43.4,42.5,60)
for f in F+[gorge]:assert f.num_tri();neuf=neuf-f;neuf.num_tri() # one at a time: a lazy batch crashes manifold
# ---------------------------------------------------------------- cables, J3 side, then every file
exec(open(ICI/'cables.py').read());refaire(SO)
exec(open(ICI/'j3.py').read())
S2=big(S2);neuf=big(neuf)
save(S2,SO/'s3_2.stl.txt');save(neuf,SO/'s3_1.stl.txt')
def fiche(n,*ch):
    s=(P/f'{n}.part.txt').read_text()
    for a,b in ch:
        assert a in s,(n,a);s=s.replace(a,b)
    (SO/f'{n}.part.txt').write_text(s)
fiche('s3_1',('mass 422 g','mass 323 g'))
fiche('s3_2',('mass 284 g','mass 288 g'))
fiche('capot_j3',('mass 11.9 g','mass 12.5 g'),('Trois M3 fraisées','Trois M2 × 6 fraisées'))
fiche('vis_tambours_s3',('M3 et M2, masse estimée','Cinq M2 × 6 fraisées, masse estimée'),('mass 2.2 g','mass 0.9 g'))
for n,k in(('s3_1',neuf),('s3_2',S2),('capot_j3',cap)):print(n,'corps',len(k.decompose()),'cm3',round(k.volume()/1e3,1))
