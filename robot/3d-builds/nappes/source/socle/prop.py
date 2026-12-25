from img1 import *
def ribbon(P,w,h,side=None):
    """nappe plate : chaine d'enveloppes convexes ; P=[(x,y,z,(wx,wy,wz),(hx,hy,hz))]"""
    out=[]
    S_=[]
    for p,a,b in P:
        p,a,b=map(lambda v:np.array(v,float),(p,a,b))
        S_.append(np.array([p+i*a*w/2+j*b*h/2 for i in(-1,1) for j in(-1,1)]))
    for q,r in zip(S_,S_[1:]):out.append(m3.Manifold.hull_points(np.vstack([q,r])))
    return U(out)
def tube(P,d):
    s=m3.Manifold.sphere(d/2,16);return U([m3.Manifold.batch_hull([s.translate(a),s.translate(b)]) for a,b in zip(P,P[1:])])
def spl(P,n=12):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)];Q=CubicSpline(t,P)(np.linspace(0,t[-1],n*len(P)))
    a=np.gradient(Q,axis=0);b=np.gradient(a,axis=0);k=np.linalg.norm(np.cross(a,b),axis=1)/np.linalg.norm(a,axis=1)**3
    return Q,1/k.max(),np.linalg.norm(np.diff(Q,axis=0),axis=1).sum()
# flanc droit modifié : on garde le profil, on ouvre la goulotte, on ôte les anciens supports
def flanc(k,s):
    k=k-box(-140,140,-140,140,67.5,200)                      # tout ce qui dépasse de l'étagère
    k=k-(box(-134,134,-105,-81.8,61,80) if s<0 else box(-134,134,81.8,105,61,80))
    # butée basse de la batterie : on garde l'aile intérieure jusqu'à Z 67,5
    return k
fd=flanc(S['socle']['flanc_droit'],-1);fg=flanc(S['socle']['flanc_gauche'],1)
wall=[]
# dosseret porté par l'étagère au-dessus de la barre et par l'aile intérieure
D=box(-108,133,-78.6,-75.6,54,122)+box(-108,110,-78.6,-72,50,60)+box(-108,-104.5,-107,-75.6,62,67.5)+box(56.5,59.5,-107,-75.6,62,67.5)-U([box(x,x+38,-90,-70,72,112) for x in(-98,-52,-6,40,86)])-box(118.5,133.5,-90,-70,50,67)
P={}
P['flanc_droit_neuf']=fd+D
P['flanc_gauche_neuf']=fg
P['tiroir_energie']=box(-200,56,-81.6,-79.1,63,125)-box(-109,-103.5,-90,-70,60,68.5)-box(-201,-185,-90,-70,60,79)
P['carte_distribution']=box(-104,56,-106.6,-81.6,66,126)
P['cartes_bus']=box(-198,-156,-100.1,-81.6,78,111)+box(-151,-109,-100.1,-81.6,78,111)
P['tiroir_calcul']=box(60,146,-81.6,-79.1,68,128)
P['pi5']=box(60,145,-111.6,-81.6,70,126)
P['prises_usb_pi']=box(145,183,-103,-85,72,124)
P['prise_pied_fixe']=box(134,160,-79,-64,90,108)
P['prise_pied_mobile']=box(160,196,-80,-63,88,110)
P['prise_charge_inter']=box(180,198,-130,-108,80,122)
P['carte_cassette_avant']=box(212,262,-66,-40.5,69.5,84)
P['prise_nappe_avant']=box(190,212,-56,-36,70,82)
P['carte_cassette_arriere']=box(-262,-212,-64,-38,67.5,84)
P['prise_nappe_arriere']=box(-212,-188,-60,-40,70,82)
P['regulateur_reserve']=box(-158,-122,-49,49,55,87)
Y,X,Z=(0,1,0),(1,0,0),(0,0,1)
def nappe(s):
    # largeur 20 x épaisseur 4 : prise en Y, tombe dans la goulotte, file en X, remonte au bout, passe sous la carte de cassette
    r=2**-.5
    x0={1:30,-1:-60}[s];e=192
    L=[((x0,-91,80),X,Y),((x0,-91,58),X,Y)]
    return L
def fil(s):
    x0={1:30,-1:-60}[s]
    P=[((x0,-104,70),X,Y),((x0,-97,62),X,Y),((x0,-93.5,50),X,Y)]
    A=ribbon(P,20,4)
    # pli en équerre (nappe repliée) au fond puis filage plat
    A+=ribbon([((x0-10*s,-93.5,40),Y,Z),((s*172,-93.5,40),Y,Z),((s*181,-93.5,43),Y,Z),((s*188,-93.5,52),Y,(1*s,0,0) if False else Z)],20,4)
    return A
P['nappe_avant']=ribbon([((30,-103,70),X,Y),((30,-97,62),X,Y),((30,-95,50),X,Y),((30,-95,37),X,Y)],18,4)+ribbon([((20,-95,37),Y,Z),((166,-95,37),Y,Z),((176,-95,40),Y,(-.38,0,.92)),((184,-95,48),Y,(-.707,0,.707)),((189,-95,60),Y,(-.95,0,.3)),((190,-95,73),Y,X)],18,4)+ribbon([((190,-95,66),Z,X),((191,-84,70),Z,X),((194.5,-66,74),Z,X),((194.5,-56,76),Z,X)],12,4)
P['nappe_arriere']=ribbon([((-60,-103,70),X,Y),((-60,-97,62),X,Y),((-60,-95,50),X,Y),((-60,-95,37),X,Y)],18,4)+ribbon([((-50,-95,37),Y,Z),((-166,-95,37),Y,Z),((-176,-95,40),Y,(.38,0,.92)),((-184,-95,48),Y,(.707,0,.707)),((-189,-95,60),Y,(.95,0,.3)),((-190,-95,68),Y,X)],18,4)+ribbon([((-190,-95,66),Z,X),((-191,-84,70),Z,X),((-194,-70,74),Z,X),((-194,-60,76),Z,X)],12,4)
q,r1,l1=spl([(148,-5,215),(150,-6,190),(162,-10,163),(190,-26,143),(218,-46,126),(226,-64,109),(213,-71,100),(197,-71.5,99)]);P['queue_puissance']=tube(q[::2],9)
q2,r2,l2=spl([(151,5,215),(153,4,190),(172,-1,166),(202,-28,152),(222,-62,138),(216,-88,118),(184,-94,107)]);P['queue_usb']=tube(q2[::2],5)
if __name__=='__main__':
    print('queue puissance r,L',round(r1,1),round(l1),'usb',round(r2,1),round(l2))
    ca=S['socle']['cassette_avant']-box(110,192,-56,56,66,140)
    cr=S['socle']['cassette_arriere']-box(-205,-120,88,115,66.5,130)-box(-190,-110,-60,60,54.2,75)
    print('cassette avant',round(S['socle']['cassette_avant'].volume()/1e3,1),'->',round(ca.volume()/1e3,1),[round(v) for v in ca.bounding_box()],'arriere',round(S['socle']['cassette_arriere'].volume()/1e3,1),'->',round(cr.volume()/1e3,1))
    ES=U([box(204,292,-38,38,66,69.1),box(235,280,-22,22,66,190)])
    en=S['socle']['energie'];keep=(en^ES)+(en^box(293,306,-36,36,60,125))
    F={n:k for n,k in S['socle'].items() if n not in('cassette_avant','cassette_arriere','flanc_droit','flanc_gauche','cartes','energie','cables_socle','prises_pied','poignee_pied','sangles')}
    F.update(cassette_avant=ca,cassette_arriere=cr,arret_urgence=keep-box(280,310,-40,40,69.2,130),sangles=S['socle']['sangles']^box(-80,80,-75,75,50,130))
    for n,k in S['repos'].items():
        if n.startswith('s1_') or n=='vis_s1':F[n]=k
    N=list(P);bad=0
    for i,a in enumerate(N):
        for n,k in F.items():
            v=(P[a]^k).volume()
            if v>.5:print('CONTACT',a,n,round(v,1),[round(t,1) for t in (P[a]^k).bounding_box()]);bad+=1
        for b in N[i+1:]:
            v=(P[a]^P[b]).volume()
            if v>.5:print('  entre',a,b,round(v,1),[round(t,1) for t in (P[a]^P[b]).bounding_box()])
    print('contacts',bad)
    pickle.dump({n:(np.array(k.to_mesh().vert_properties)[:,:3],np.array(k.to_mesh().tri_verts)) for d in(P,F) for n,k in d.items()},open('neuf.pkl','wb'))
    for a in N:print(a,[round(v,1) for v in P[a].bounding_box()],round(P[a].volume()/1e3,1))
