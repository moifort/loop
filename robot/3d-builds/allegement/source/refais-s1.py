"""S1 lightened. Replays from live/project: W/agents/s1/r.sh W/agents/s1/refais.py  -> W/agents/s1/project/"""
import os,re;os.environ.pop('PROJ',None)
from geo import *
OUT=Path(__file__).parent/'project';OUT.mkdir(exist_ok=True)
B=lambda x0,x1,y0,y1,z0,z1:m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
big=lambda k:max(k.decompose(),key=lambda c:c.volume())
O={n:M_(n,Q0) for n in('s1_1','s1_2','s1_3','s1_4')}
VS=M_('vis_s1',Q0);AX=M_('axes_pied',Q0)
RE,RI=309.,213.;PAS=100.
def faces(R,s0,s1,w,pas,sens_,extra=None):
    """windows of the outer (R=309) or inner (R=213) skin. Returns (windows, strut axes). sens_ = +1 if printed towards rising angles"""
    a,b=R*rad(s0),R*rad(s1);reg=box(-w,a,w,b);T=treillis(w,a,b,pas/2*0+pas,(b if sens_>0 else a))
    g=reg.difference(unary_union([l.buffer(6) for l in T]))
    return arrondi(toit(g,(0,sens_))),T
def nerfs(T,R,s0,s1,w,dedans):
    "inner T rib along every strut : 2.2 x 5 mm"
    a,b=R*rad(s0)-6,R*rad(s1)+6;g=unary_union([l.buffer(1.1,cap_style=2) for l in T]).intersection(box(-w-6,a,w+6,b))
    return radial(g,R,*((302,307.4) if R==RE else (214.6,220)))^dedans
def bande(r0,r1,a0,a1,up,nerv=6):
    """windows of a flank, drawn in x,z : zigzag struts, pitch and phase that open the most once made printable"""
    s=secteur(r0,r1,a0,a1);best=(0,None)
    for pas in(72,84,96,108):
        for ph in np.arange(0,pas,6):
            L=[]
            for i in range(-6,7):
                for e in(1,-1):
                    t=np.linspace(-.1,1.1,16);L.append(LineString([xz(r0+x*(r1-r0),np.degrees((ph+i*pas+e*x*pas/2)/261)) for x in t]))
            g=grand(arrondi(toit(s.difference(unary_union([l.buffer(nerv) for l in L])),up,h=1.)),330)
            if g.area>best[0]:best=(g.area,(pas,ph),g)
    print('   flanc',best[:2],round(s.area));return best[2]
def grand(g,a=260):return unary_union([p for p in polys(g) if p.area>a])
RIG=lambda a0,a1:U([balaye_(box(-57,234.3-R0,-41.9,259.2-R0),a0,a1)])   # trough and its walls
EC=lambda:U([(VS+U([VS.translate(np.array(d)*.12) for d in np.vstack([np.eye(3),-np.eye(3)]).tolist()]))])
JEU=EC()

def tube(n,bas,haut,bosse):
    """s1_2, s1_3 : same tube. bas/haut = cuts. Tongue of the piece below reaches bas+3.73"""
    k=O[n];a0,a1=bas+3.75,haut-2.6
    k=k-(balaye_(profil(2.),bas+3.9,haut-3.4)-RIG(bas,haut))
    ded=balaye_(profil(1.2),bas+3.9,haut-1)-RIG(bas,haut)
    fe,Te=faces(RE,a0+2.6,a1,36,87.2,1);fi,Ti=faces(RI,a0+3.8,haut-3.8,36,74,1)
    k=k+nerfs(Te,RE,a0+2.6,a1,36,ded)+nerfs(Ti,RI,a0+3.8,haut-3.8,36,ded)
    hv=(bosse-3.3)
    fp=grand(bande(235,287,a0+3.1,hv,(0,1)))
    # flank of the trough : three windows, the middle one opens on the trough for thumb and finger
    lo,hi=a0+3.1,hv;d=(hi-lo-2*2.6)/3;fm=[]
    for i in range(3):fm.append(arrondi(toit(secteur(261.6,286.5,lo+i*(d+2.6),lo+i*(d+2.6)+d),(0,1))))
    c=[radial(grand(fe),RE,300,312),radial(grand(fi),RI,205,223),flanc(fp,48,60),flanc(unary_union(fm),-60,-50)]
    m=lo+1.5*d+2.6;c.append(doux(flanc,arrondi(secteur(250,268,m-3.6,m+3.6),4),-56,-47,1.5))
    # slots in the trough floor, for ties
    for i in range(3):
        a=lo+i*(d+2.6)+d/2
        if i!=1:c.append(flanc(secteur(243,250.5,a-3.6,a+3.6).buffer(3),-46,-41))
    return k-U(c)-JEU

def pied():
    b=-49.;old=O['s1_4']^balaye_(box(-70,-70,70,70),b,-20)
    T=-76.03
    shell=balaye_(profil(),T,b+.03)-balaye_(profil(3.),T-1,b+.03)
    # stiff rim at the open end, conical inside
    rim=balaye_(profil(),T,T+2.2)-balaye_(profil(5.5),T-1,T+2.2)
    for i in range(5):rim+=balaye_(profil(),T+2.2+.12*i,T+2.4+.12*i)-balaye_(profil(5.5-.5*(i+1)),T+2.1+.12*i,T+2.5+.12*i)
    ax=[(124.,204.2),(168.,230.4)];bb=[c.bounding_box() for c in AX.decompose() if c.volume()>8000]
    ax=[((q[0]+q[3])/2,(q[2]+q[5])/2) for q in bb];k=old+shell+rim
    env=balaye_(profil(),T,-40)
    for x,z in ax:
        for s in(1,-1):
            c=lambda r0,r1,y0,y1:m3.Manifold.cylinder(abs(y1-y0),r0,r1,64).rotate([-90,0,0]).translate([x,y0,z]) if s>0 else m3.Manifold.cylinder(abs(y1-y0),r0,r1,64).rotate([90,0,0]).translate([x,-y0,z])
            k+=(c(13,13,49,52)+c(13,17,52,56))^env          # inner pad 7 mm, 45 deg flank
            k+=c(12,11,55,57.0)                                 # outer collar : S1 no longer slides 1.2 mm between the brackets
    k=k-U([m3.Manifold.cylinder(140,6.05,6.05,64).rotate([-90,0,0]).translate([x,-70,z]) for x,z in ax])
    up=(np.sin(rad(34.75)),-np.cos(rad(34.75)))                 # printed heel up, cut on the bed
    disc=unary_union([Point(p).buffer(20.2) for p in ax])
    # skins : lattice above the upper axle, one large opening below (cables, hand)
    # printed towards falling angles : pointed ends are at the low angle
    fe,Te=faces(RE,-55.2,-37.5,36,95.5,-1);fi,Ti=faces(RI,-55.5,-38.8,36,62,-1)
    ge=arrondi(toit(box(-36,RE*rad(-73.2),36,RE*rad(-57.6)),(0,-1),1.),9)
    gi=arrondi(toit(box(-36,RI*rad(-73.2),36,RI*rad(-58.2)),(0,-1),1.),9)
    c=[radial(grand(fe),RE,300,312),radial(grand(fi),RI,205,223),doux(lambda g,a,b:radial(g,RE,a,b),ge,306,309),radial(gi,RI,205,223)]
    # flanks
    bas=secteur(233,287,-73,-37.8)
    fp=[secteur(235,287,-73,-38.6)]
    st=[LineString([ax[0],xz(222,-50)]),LineString([ax[0],xz(222,-76)]),LineString([ax[1],xz(222,-60)]),LineString([ax[1],xz(222,-41)]),LineString([ax[1],xz(300,-38)]),LineString([ax[0],ax[1]])]
    st=unary_union([l.buffer(6.5) for l in st])
    vis=[Point(xz(269,-33)).buffer(20)]
    g=grand(arrondi(toit(fp[0].difference(unary_union([disc,st]+vis)),up)),200)
    c.append(flanc(g,45,60))
    so=arrondi(unary_union([secteur(236.8,256.6,-50,-41.6),secteur(232.5,263.5,-55.5,-45)]).buffer(-3).buffer(3),7)   # mouth of the trough into the heel
    c.append(doux(flanc,so,-56,-53,1.5));c.append(flanc(so,-54,-40))
    g=grand(arrondi(toit(secteur(235,287,-73,-39.5).difference(unary_union([disc,st,so.buffer(12)]+vis+[secteur(230,262,-48,-30)])),up)),200)
    c.append(flanc(g,-60,-45))
    return big(k-U(c)-JEU)

def tete():
    k=O['s1_1'];T0,T1=51.55,72.
    dedans=lambda t,a,b:balaye_(profil(t),a,b)
    cav=dedans(3.6,T0,T1)+dedans(4.6,T1-.1,75.)
    garde=RIG(47,58.2)+B(60,101,-60,-29,700,745)+B(0,73,28,60,690,760)     # trough, both screw pillars
    garde+=balaye_(box(-60,298-R0,60,320-R0),66.,76.)                          # seat of the cover edge
    plaque=B(98,190,-60,-33.2,600,760)                                         # XT30 plate stays, 4 mm
    k=k-(cav-garde-plaque)
    # -Y : the torn wall around the XT30 is made good (long edge and flank), then opened by one clean mouth
    from shapely.geometry import MultiPoint
    peau=lambda a,b:balaye_(profil(),a,b)-balaye_(profil(3.6),a-.1,b+.1)
    k+=peau(53.,68.)^balaye_(box(-60,293-R0,-30,320-R0),52,69)
    k+=peau(51.6,54.6)^balaye_(box(-60,262-R0,-40,300-R0),51,55)
    A=Polygon([xz(293,a) for a in np.linspace(53.4,68.6,25)]+[(99.3,708.5)]+[xz(243,a) for a in np.linspace(64,53.4,12)]);A=arrondi(A,5)
    k=k-(doux(flanc,A,-56,-52.4,1.2)+flanc(A,-53,-37))
    xt=[c for c in M_('prise_s1',Q0).decompose() if c.volume()>5000][0];q=np.array(xt.to_mesh().vert_properties)[:,:3]
    R=MultiPoint(np.round(q[:,[0,2]],2)).minimum_rotated_rectangle;C=np.array(R.exterior.coords)[:4]
    if np.linalg.norm(C[1]-C[0])<np.linalg.norm(C[2]-C[1]):C=np.roll(C,-1,0)
    o=C.mean(0);ex=(C[1]-C[0]);LX=np.linalg.norm(ex);ex=ex/LX;ey=np.array([-ex[1],ex[0]]);LY=np.linalg.norm(C[2]-C[1])
    def loc(x0,x1,y0,y1):return Polygon([o+ex*x+ey*y for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
    # four corner clips, 2.2 mm thick, 0.25 mm play, 0.8 mm lip in front
    e=.25;t=2.2;pinces=m3.Manifold()
    for sx in(1,-1):
        for sy in(1,-1):
            X=LX/2+e;Y=LY/2+e;fin=not(sx*ex[0]>0 and sy*ey[1]<0);S_=lambda a,b,c,d:loc(*sorted((sx*a,sx*b)),*sorted((sy*c,sy*d)))
            pinces+=flanc(S_(X-9,X+t,Y,Y+t).union(S_(X,X+t,Y-2.4,Y+t)) if fin else S_(X-9,X-1,Y,Y+t),-55.6,-36)   # the corner where the wires leave stays open
            pinces+=flanc(S_(X-9,X+t if fin else X-1,Y-.8-e,Y+t),-55.6,-54.3)
    # the plate behind : clean outline, two legs on the trough box and the pillar
    k=k+(pinces-U([xt,VS]))
    # J1 sensor pocket : 0.15 mm of play around the sensor and its plug
    for n in('mecanisme_j1','prise_s1'):
        c=M_(n,Q0)^B(0,12,42,51.5,709,732);k=k-U([c]+[c.translate(np.array(d)*.15) for d in np.vstack([np.eye(3),-np.eye(3)]).tolist()])
    # windows
    fe,Te=faces(RE,54.2,64.2,36,108,1);fi,Ti=faces(RI,55.4,73,36,70,1);up=(-np.sin(rad(47.75)),np.cos(rad(47.75)))
    fp=grand(bande(235,287,54.8,71.5,up))
    c=[radial(grand(fe),RE,300,312),radial(grand(fi),RI,205,232),flanc(fp,46,60)]
    return k-U(c)
TR='Fenêtres en treillis sur les quatre faces, nervures internes de 5 mm, une encoche pour deux doigts au bord de la goulotte'
FICHE=dict(s1_1=(285,'Prise XT30 du moteur tenue par quatre griffes, ouverture nette devant elle, fenêtres sur trois faces'),s1_2=(169,TR),s1_3=(168,TR),
    s1_4=(187,'Talon creux ouvert au bout, sortie des câbles de 70 mm. À imprimer la coupe sur le plateau, talon en l’air'))
if __name__=='__main__':
    N=dict(s1_2=tube('s1_2',6.5,47.75,47.75),s1_3=tube('s1_3',-34.75,6.5,6.5),s1_4=pied(),s1_1=tete())
    for n,k in N.items():
        q=sorted(k.decompose(),key=lambda c:-c.volume());print(n,'morceaux',[round(c.volume(),1) for c in q][:8],[[round(x) for x in c.bounding_box()] for c in q[1:5]],'cm3',round(O[n].volume()/1e3,1),'->',round(q[0].volume()/1e3,1),flush=True)
        # what the STL rounding tears off is dropped : one closed body
        from outils import tm,man
        f=OUT/f'{n}.stl.txt';k=q[0].simplify(.01);save(big(k),f)
        for _ in range(4):
            r=man(tm(f))
            if len(r.decompose())==1:break
            save(big(r).simplify(.02),f)
        t=(P/f'{n}.part.txt').read_text();g,note=FICHE[n]
        t=re.sub(r'mass [\d.]+ g',f'mass {g} g',t);t=re.sub(r'(// Bambu Studio[^:]*: )\d+ g',rf'\g<1>{g} g',t);t=t.replace('  // Forme reprise',f'  // {note}\n  // Forme reprise',1)
        (OUT/f'{n}.part.txt').write_text(t)
