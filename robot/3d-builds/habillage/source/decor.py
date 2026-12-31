"""Skins with things added on the smooth body of coque.py: glass over inlays, dots, stripes, bands, numbers. Only for the eye.
usage: decor.py <verre|matrice|uni|gilet|raye|machine|rack|flotte|nuit> <out.npz> <roues|bloc>
Every part carries the name of its material; peaux.py gives them their colours."""
import sys,numpy as np,shapely
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import affinity
QUOI,OUT,BASE=sys.argv[1:4]
RAYON=8 if QUOI in('verre','matrice','rack') else 12
VERRE=QUOI=='verre'
s=open(__file__.rsplit('/',1)[0]+'/coque.py' if '/' in __file__ else 'coque.py').read();s=s[s.index('import sys'):]
def r(a,b):
    global s;assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
def segment_verre(link,c,a0,a1,b0=1.2):
    """a hollow clear tube around a thinner body, closed by two opaque rings"""
    d=np.degrees(1/R0);man(link,'verre',tube(c,a0,a1,b0=b0)-tube(c,a0-3,a1+3,HR-2.4,HY-2.4,RC-2.4,0,0))
    man(link,'peau',tube(c,a0,a1,HR-DR,HY-DY,5.,b0=b0));man(link,'cadre',tube(c,a1-3.4*d,a1,HR-.4,HY-.4,RC,.2,1.2))
    if link!='chassis':man(link,'cadre',tube(c,a0,a0+3.4*d,HR-.4,HY-.4,RC,1.2,.2))
DR,DY=(8.,13.) if VERRE else (0.,0.)
if VERRE:r("def segment(link,c,a0,a1,b0=1.2):","def segment(*a,**k):return segment_verre(*a,**k)\ndef segment_plein(link,c,a0,a1,b0=1.2):")
r("if not NID:\n    for i,(l,m,v,f) in enumerate(P):","if 0:\n    for i,(l,m,v,f) in enumerate(P):")          # no glow to compute: twenty times fewer triangles
r("np.savez_compressed(OUT","decore();np.savez_compressed(OUT")
# ---- strips: (mm along the arc from its first angle, mm outwards from the middle line)
ARCS=[('chassis',462,-70.,87.6),('s2_1',984,-177.6,-92.4),('s3_1',984,117.,177.6)]          # what shows of each length of the S
def cintre(po,a0):
    """strip to plane"""
    f=lambda q:np.c_[(R0+q[:,1])*np.cos(np.radians(a0)+q[:,0]/R0),(R0+q[:,1])*np.sin(np.radians(a0)+q[:,0]/R0)]
    def d(k):
        k=np.array(k.coords);o=[]
        for a,b in zip(k,k[1:]):n=max(1,int(abs(b[0]-a[0])/3));o+=[a+(b-a)*i/n for i in range(n)]
        return f(np.array(o))
    return Polygon(d(po.exterior),[d(i) for i in po.interiors]).buffer(0)
def morceaux(po):return [g for g in getattr(po,'geoms',[po]) if g.geom_type=='Polygon' and g.area>.5]
def flanc(i,po,mat,haut=1.,plan=False,cotes=(1,-1)):
    """an inlay on the flat sides of length i, `haut` mm proud; plan: already in the plane of the S"""
    link,c,a0,_=ARCS[i];y=HY-DY+haut
    for g in morceaux(po):
        q=g if plan else cintre(g,a0)
        for w in morceaux(q):
            for sy in cotes:
                m=affinity.scale(w,-1,1,origin=(R0,0)) if plan and sy<0 else w            # words read the right way round from both sides
                pose_tole(link,m,lambda x,y_,z,sy=sy:np.c_[x,np.full_like(x,-sy*(y-z)),c+y_],haut+.4,mat=mat)
def long(i):return np.radians(ARCS[i][3]-ARCS[i][2])*R0
def lumiere(i,po):
    """a strip of light in its groove"""
    flanc(i,po.buffer(2.4),'contour',2.1);flanc(i,po,'glyphe',2.8)
def bague(i,s0,s1,mat,haut=.8):
    """a band all around the tube"""
    link,c,a0,_=ARCS[i];d=np.degrees(1/R0);man(link,mat,tube(c,a0+s0*d,a0+s1*d,HR+haut,HY+haut,RC+haut,.4,.4))
def bras(k,s0,s1,mat,haut=.8):
    """a band around the upper arm (0) or the forearm (1)"""
    a,b,w0,w1,y,L=((J3,J4,26.5,25.,(-37.,25.),(94.8,372.)),(J4,J5,21.,20.,(-33.,23.),(81.8,330.)))[k];w=lambda s:w0+(w1-w0)*(s-L[0])/(L[1]-L[0])+haut;y=(y[0]-haut,y[1]+haut)
    man(('bras','avant_bras')[k],mat,membre(a,b,s0,w(s0),y,s1,w(s1),y,RB+haut))
def cote_bras(k,po,mat,haut=.8):
    """an inlay on both flat sides of a limb: mm along it, mm across"""
    a,b=((J3,J4),(J4,J5))[k];y0,y1=((-37.,25.),(-33.,23.))[k];a,b=np.array(a),np.array(b);d=(b-a)/np.linalg.norm(b-a);t=np.array([-d[1],d[0]])
    for g in morceaux(po):
        for y,sg in((y0-haut,1),(y1+haut,-1)):pose_tole(('bras','avant_bras')[k],g,lambda s,w,z,y=y,sg=sg:np.c_[a[0]+d[0]*s+t[0]*w,np.full_like(s,y+sg*z),a[1]+d[1]*s+t[1]*w],haut+.4,mat=mat)
# ---- sides of the base
if BASE=='roues':XB,ZB=184.,(44.,96.);peau_y=lambda z:np.where(z<53.6,134.6-np.clip(53.6-z,0,20)*.05,np.where(z<81,135.,135-40+np.sqrt(np.clip(1600-(z-81.)**2,0,None))))
else:XB,ZB=262.,(34.,103.);peau_y=lambda z:np.full_like(z,135.)
def socle(po,mat,haut=1.):
    if BASE=='roues':po=[g for z in np.r_[0,53.6,np.arange(80,120,3.)] for g in morceaux(po.intersection(box(-400,z,400,{0:53.6,53.6:80}.get(float(z),z+3))))]          # thin slices, to follow the round shoulder
    for g in po if isinstance(po,list) else morceaux(po):
        for sy in(1,-1):
            m=affinity.scale(g,-1,1,origin=(0,0)) if sy<0 else g
            pose_tole('chassis',shapely.segmentize(m,5.),lambda x,z,e,sy=sy:np.c_[x,-sy*(peau_y(z)+haut-e),z],haut+1.,mat=mat,fin=5.)
def ceinture(z0,z1,mat,haut=1.,f=None):
    """a strip all around the block base; f: which part of it, along its length"""
    q=rect(326,135,54,24);q=np.vstack([q,q[:1]]);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];n=np.gradient(q,axis=0);n=np.c_[n[:,1],-n[:,0]];n/=np.linalg.norm(n,axis=1)[:,None];n[-1]=n[0]
    def tour(x,z,e):return np.c_[np.interp(x,sl,q[:,0])+(haut-e)*np.interp(x,sl,n[:,0]),np.interp(x,sl,q[:,1])+(haut-e)*np.interp(x,sl,n[:,1]),z]
    for g in morceaux(f(sl[-1],z0,z1) if f else box(0,z0,sl[-1],z1)):
        for a in np.arange(0,sl[-1],12.):
            for w in morceaux(g.intersection(box(a,z0-1,a+12.,z1+1))):pose_tole('chassis',w,tour,haut+1.,mat=mat)
def diagonales(L,a,b,pas,x0=0.):
    """hazard stripes at 45 degrees between a and b"""
    h=b-a;return unary_union([Polygon([(x,a),(x+pas/2,a),(x+pas/2+h,b),(x+h,b)]) for x in np.arange(x0-h-pas,x0+L+pas,pas)])
def arrondi(x0,y0,x1,y1,r_=6.):return box(x0+r_,y0+r_,x1-r_,y1-r_).buffer(r_)
def anneau(x,y,r_,e,a=None):
    if a is None:return Point(x,y).buffer(r_+e/2)-Point(x,y).buffer(r_-e/2)
    t=np.radians(np.linspace(*a,50));return LineString(np.c_[x+r_*np.cos(t),y+r_*np.sin(t)]).buffer(e/2)
def trait(*p,e=5.):return LineString(p).buffer(e/2,join_style='round')
def mots(t,h,police='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'):
    """words as outlines, centred, h mm high"""
    from PIL import Image,ImageDraw,ImageFont
    import contourpy
    f=ImageFont.truetype(police,400);x0,y0,x1,y1=f.getbbox(t);i=Image.new('L',(x1-x0+20,y1-y0+20));ImageDraw.Draw(i).text((10-x0,10-y0),t,255,font=f);a=np.asarray(i,float)[::-1];k=h/(y1-y0);H,L_=a.shape
    P_,O_=contourpy.contour_generator((np.arange(L_)-L_/2)*k,(np.arange(H)-H/2)*k,a,fill_type='OuterOffset').filled(127,256)
    return unary_union([Polygon(p[o[0]:o[1]],[p[u:v] for u,v in zip(o[1:],o[2:])]).simplify(.08).buffer(0) for p,o in zip(P_,O_)])
def etiquette(n,m,graine):
    """a square tag the robots and the shelves could read"""
    g=np.random.default_rng(graine).random((n,n))<.5;return unary_union([box((i-n/2)*m,(j-n/2)*m,(i-n/2+1)*m,(j-n/2+1)*m) for i in range(n) for j in range(n) if g[i,j]]+[box(-n*m/2-m,-n*m/2-m,n*m/2+m,n*m/2+m)-box(-n*m/2,-n*m/2,n*m/2,n*m/2)])
LETTRES={'O':'.###.|#...#|#...#|#...#|#...#|#...#|.###.','N':'#...#|##..#|#.#.#|#.#.#|#..##|#...#|#...#','E':'#####|#....|#....|####.|#....|#....|#####'}
def disque(link,f,pts,r_,mat,haut):
    """many small round pads at once"""
    t=np.linspace(0,2*np.pi,14,endpoint=False);V=[];F=[]
    for k,(x,y) in enumerate(pts):
        c=np.c_[x+r_*np.cos(t),y+r_*np.sin(t)];b=len(V)*29;V.append(np.vstack([f(c[:,0],c[:,1],0.),f(c[:,0],c[:,1],haut+.4),f(np.array([x]),np.array([y]),0.)]))
        for j in range(14):u=(j+1)%14;F+=[(b+28,b+j,b+u),(b+j,b+14+j,b+u),(b+u,b+14+j,b+14+u)]
    if V:pose(link,mat,np.vstack(V),F)
def points(i,allume,pas=9.,r_=2.9):
    """a grid of lamps on the flat sides; allume(k,j,n,m) says which ones shine"""
    link,c,a0,_=ARCS[i];L_=long(i);n=int(L_//pas);m=8;p=L_/n
    for sy in(1,-1):
        o,e=[],[]
        for k in range(n):
            for j in range(m):(o if allume(k,j,n,m,sy) else e).append(((k+.5)*p,(j-(m-1)/2)*pas))
        def f(x,t,z,sy=sy):a=np.radians(a0)+x/R0;return np.c_[(R0+t)*np.cos(a),-sy*np.full_like(x,HY+.8-z),c+(R0+t)*np.sin(a)]
        disque(link,f,o,r_,'glyphe',.8);disque(link,f,e,r_*.72,'eteint',.8)
def points_socle(allume,pas=9.,r_=2.9):
    n=int(2*(XB-8)//pas);m=int((ZB[1]-ZB[0])//pas);zc=(ZB[0]+ZB[1])/2
    for sy in(1,-1):
        o,e=[],[]
        for k in range(n):
            for j in range(m):(o if allume(k,j,n,m) else e).append((sy*(k-(n-1)/2)*pas,zc+(j-(m-1)/2)*pas))
        f=lambda x,z,e_,sy=sy:np.c_[x,-sy*(peau_y(z)+.8-e_),z]
        disque('chassis',f,o,r_,'glyphe',.8);disque('chassis',f,e,r_*.72,'eteint',.8)
# ---- the designs
def vis(i,P_):
    for x,y in P_:flanc(i,Point(x,y).buffer(4.6),'vis',2.6);flanc(i,box(x-3,y-.8,x+3,y+.8),'creux',2.9)
def d_verre():
    """the inside of a phone turned into a drawing: plates, a coil, ribbons, screws, and strips of light"""
    w=33.
    # the long one, 717 mm
    flanc(0,arrondi(14,-w,196,12),'plaque1',1.4);flanc(0,arrondi(24,-w+9,118,2,4)-arrondi(28,-w+13,114,-2,3),'plaque3',2.);flanc(0,arrondi(132,-w+10,184,2,20),'plaque2',3.)
    lumiere(0,trait((10,24),(250,24)))                                            # the first strip of light
    flanc(0,arrondi(206,-w,256,12),'plaque2',1.4)
    for k in range(5):flanc(0,box(212+k*8.6,-w+6,216+k*8.6,6),'plaque3',2.2)
    flanc(0,Point(322,0).buffer(w+1)-Point(322,0).buffer(12),'plaque1',1.2)                  # the coil
    for q in(15,18.4,21.8):flanc(0,anneau(322,0,q,1.5),'cuivre',1.9)
    lumiere(0,anneau(322,0,29.,5.,(-150,120)));flanc(0,Point(322,0).buffer(7.),'plaque3',2.4)
    flanc(0,arrondi(370,-w,520,-4),'plaque2',1.4)
    for k in range(4):flanc(0,trait((370,7+k*7.4),(430,7+k*7.4),(448,7+k*7.4-0),(520,7+k*7.4),e=2.8),'plaque3',1.2)      # the ribbon
    lumiere(0,trait((384,-18),(478,-18)));flanc(0,Point(500,-18).buffer(6.4),'rouge',2.8)                      # one red dot, no other colour
    flanc(0,arrondi(532,-w,702,w,10)-arrondi(560,-15,676,15,15),'plaque1',1.4);flanc(0,arrondi(566,-9,670,9,9),'plaque3',1.2);lumiere(0,trait((580,0),(656,0)))
    vis(0,[(272,-26),(272,26),(362,26),(542,-23),(692,-23),(542,23),(692,23)])
    # the middle, 388 mm
    flanc(1,arrondi(10,-w,150,w,10)-Point(80,0).buffer(27),'plaque1',1.4);lumiere(1,anneau(80,0,20.,5.,(20,300)));flanc(1,Point(80,0).buffer(10),'plaque3',2.)
    lumiere(1,trait((168,26),(376,26)));flanc(1,arrondi(162,-w,300,14),'plaque2',1.4)
    for k in range(9):flanc(1,Point(180+k*12.8,-20).buffer(3.4),'plaque3',2.);flanc(1,Point(180+k*12.8,-8).buffer(3.4),'plaque3',2.)
    flanc(1,arrondi(310,-w,378,14),'plaque1',1.4);flanc(1,arrondi(322,-w+10,366,3,4),'plaque3',2.4);vis(1,[(20,-23),(20,23),(140,-23),(140,23)])
    # the top, 276 mm
    flanc(2,arrondi(8,-w,96,w,10),'plaque2',1.4);flanc(2,arrondi(20,-w+12,84,w-12,18)-arrondi(26,-w+18,78,w-18,13),'plaque3',2.)
    for k in range(4):flanc(2,trait((108,-29+k*7.4),(264,-29+k*7.4),e=2.8),'plaque3',1.2)
    flanc(2,arrondi(106,2,176,w),'plaque1',1.4);lumiere(2,trait((190,20),(262,20)));vis(2,[(18,-24),(86,-24),(18,24),(86,24)])
    for k,(a,b) in enumerate(((120,340),(104,300))):cote_bras(k,arrondi(a-14,-13,b+14,13,8),'plaque1',.8);cote_bras(k,trait((a,5),(b,5),e=4.4),'glyphe',1.6);cote_bras(k,trait((a,-5),(b-60,-5),e=2.6),'plaque3',1.4)
    X_=XB;z0,z1=ZB;m=(z0+z1)/2
    socle(arrondi(-X_,z0,-40,z1,9),'plaque1');socle(arrondi(-30,z0,60,z1,9),'plaque2');socle(arrondi(70,z0,X_,z1,9),'plaque1')
    socle(trait((-X_+18,m+8),(-62,m+8)),'glyphe',2.);socle(trait((-X_+18,m-9),(-X_+70,m-9),e=3),'plaque3',1.8);socle(anneau(15,m,14,5.,(-60,210)),'glyphe',2.);socle(Point(X_-20,m).buffer(6.4),'rouge',2.)
    for k in range(5):socle(trait((88+k*11,m-11),(88+k*11,m+11),e=4.4),'plaque3',1.8)
def d_matrice():
    """the whole robot is a screen of dots: its name on the bend, a wave on the rest"""
    def nom(k,j,n,m,sy):
        q=j-1 if sy>0 else 6-j
        for l,x in zip('ENO',(17,28,39)):
            if x<=k<x+7 and 0<=q<5:return LETTRES[l].split('|')[6-(k-x)][q]=='#'
        if k<14 or k>49:return onde(k,j,n,m,sy)
        return False
    def onde(k,j,n,m,sy):return k%2==0 and abs(j-(m-1)/2)<.8+3.1*abs(np.sin(k*.33)*np.cos(k*.121+.7))       # bars, like a voice
    points(0,nom);points(1,lambda k,j,n,m,sy:onde(k+91,j,n,m,sy));points(2,lambda k,j,n,m,sy:onde(k+140,j,n,m,sy))
    points_socle(lambda k,j,n,m:k%2==0 and abs(j-(m-1)/2)<.6+(m/2-.9)*abs(np.sin(k*.29+.4)*np.cos(k*.09)))
    socle(Point(XB-1,ZB[1]-7).buffer(4.2),'rouge',1.4)
def phares():
    """two lamps at each end, a thin line of light on each side"""
    m=78. if BASE=='bloc' else 66.
    if BASE=='bloc':ceinture(m,m+5.,'lampe',.8)
    else:socle(trait((-XB+8,m),(XB-8,m),e=5.),'lampe',.8)
def d_uni():
    phares()
    if BASE=='bloc':ceinture(28.,52.,'choc',5.)                                              # soft bumper, same colour
def d_gilet():
    for i,P_ in((0,(.30,.72)),(1,(.5,)),(2,(.55,))):
        for p in P_:
            x=p*long(i);bague(i,x-23,x+23,'lisere',.8);bague(i,x-16,x+16,'reflet',1.6)
    for k,x in((0,235),(1,205)):bras(k,x-20,x+20,'lisere',.8);bras(k,x-14,x+14,'reflet',1.6)
    if BASE=='bloc':ceinture(50.,92.,'lisere',.8);ceinture(57.,85.,'reflet',1.6)
    else:socle(box(-XB,48,XB,90),'lisere',.8);socle(box(-XB,55,XB,83),'reflet',1.6)
def d_raye():
    """stripes where the robot can pinch, and all around the base"""
    w=46.;b=lambda x0,x1:box(x0,-w+7.5,x1,w-7.5)
    for i,Z in((0,((long(0)-96,long(0)),)),(1,((0,96),(long(1)-96,long(1)))),(2,((long(2)-96,long(2)),))):
        for x0,x1 in Z:flanc(i,b(x0,x1),'jaune',.6);flanc(i,diagonales(x1-x0,-40,40,44.,x0).intersection(b(x0,x1)),'noir',1.)
    if BASE=='bloc':ceinture(40.,94.,'jaune',.6);ceinture(40.,94.,'noir',1.,lambda L,a,b_:diagonales(L,a,b_,L/22).intersection(box(0,a,L,b_)))
    else:z=box(-XB,46,XB,96);socle(z,'jaune',.6);socle(diagonales(2*XB,46,96,2*XB/8,-XB).intersection(z),'noir',1.)
def numero(t,h=62.):flanc(0,affinity.translate(mots(t,h),R0,0),'marque',1.,True)
def au_socle(t,x=0.):socle(affinity.translate(mots(t,40. if BASE=='roues' else 48.),x,(ZB[0]+ZB[1])/2),'marque',1.)
def d_machine():
    au_socle('ONE 07',-60. if BASE=='roues' else -120.);bague(0,long(0)-34,long(0)-22,'noir');bague(1,22,34,'noir');bague(1,long(1)-34,long(1)-22,'noir');bague(2,long(2)-34,long(2)-22,'noir')
    for k in range(3):socle(Polygon([(x+k*26+(70 if BASE=='roues' else 130),z) for x,z in((0,(ZB[0]+ZB[1])/2-15),(13,(ZB[0]+ZB[1])/2-15),(28,(ZB[0]+ZB[1])/2+15),(15,(ZB[0]+ZB[1])/2+15))]),'marque',1.)
def d_rack():
    """the upright of a pallet rack: two rows of slots"""
    for i in range(3):
        n=int((long(i)-10)//34)
        for k in range(n):
            x=(long(i)-(n-1)*34)/2+k*34
            for t in(-18,18):flanc(i,trait((x-6,t),(x+6,t),e=10.),'creux',.5)
    n=int((2*XB-10)//34);z=(ZB[0]+ZB[1])/2
    for k in range(n):x=(k-(n-1)/2)*34;socle(trait((x,z-9),(x,z+9),e=10.),'creux',.5)
def d_flotte():
    """a number seen from the end of the aisle, a tag the shelves can read, one length in the colour of the team"""
    au_socle('07',-XB+48);g=etiquette(6,5.2 if BASE=='roues' else 6.,3);socle(affinity.translate(g,XB-34,(ZB[0]+ZB[1])/2),'marque',1.);numero('07',58.)
    for k,x in((0,250),(1,215)):bras(k,x-14,x+14,'bande')
def d_nuit():
    """a blue line along the whole robot, silver bands"""
    for i in range(3):flanc(i,trait((8,0),(long(i)-8,0),e=7.),'lampe',1.)
    for k,(a,b) in enumerate(((110,345),(95,305))):cote_bras(k,trait((a,0),(b,0),e=5.),'lampe',.8)
    if BASE=='bloc':ceinture(60.,67.,'lampe',.8)
    else:socle(trait((-XB+4,66),(XB-4,66),e=7.),'lampe',.8)
    for i,x in((0,150),(0,430),(1,long(1)/2),(2,130)):bague(i,x-11,x+11,'reflet',1.4)
def decore():globals()['d_'+QUOI]()
sys.argv=['coque.py',str(RAYON),'0',OUT,BASE];exec(compile(s,'coque.py','exec'))
