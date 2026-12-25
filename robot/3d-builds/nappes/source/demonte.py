"""Removal of every component of the base and of the plug-in parts: what is unplugged first, then the path, against all the rest."""
import sys;sys.argv=['x','../neuf/project','j7']
exec(open('balaye.py').read().split("def bb(a,b)")[0])
U_=lambda l:m3.Manifold.batch_boolean(l,m3.OpType.Add)
Q=pose(dict(REP,j4=-130,j5=-95));Q0=pose(REST)
def essai(nom,mob,hors,chemin,Q=Q,tol=1.):
    o=[n for n in uses if n not in mob and n not in hors and not re.match('cables_j',n)];A=U_([W(n,Q) for n in mob]);b0=A.bounding_box();r=[]
    for d in chemin:
        k=A.translate(d);b=k.bounding_box()
        for n in o:
            w=W(n,Q);c=w.bounding_box()
            if all(b[i]<c[i+3] and c[i]<b[i+3] for i in range(3)):
                v=(k^w).volume()
                if v>tol:r.append((round(v,1),n,tuple(round(x) for x in d)))
    r.sort(reverse=True);vus={};[vus.setdefault(n,(v,d)) for v,n,d in r]
    print(('OK   ' if not vus else 'BLOQUE'),nom,'| débrancher :',', '.join(hors) or 'rien',dict(list(vus.items())[:4]))
L=lambda ax,s,a,b,base=(0,0,0),p=6:[tuple(base[i]+(s*t if i==ax else 0) for i in range(3)) for t in range(a,b+1,p)]
NE=['nappe_avant','nappe_arriere','nappe_calcul','faisceau_batterie','faisceau_convertisseur','nappe_tronc']
None if 1 else essai('',[],NE,L(2,1,1,h)+L(1,-1,0,150,(0,0,h)),q) if 0 else None
for h,q,t in((19,Q,'plié'),(19,Q0,'déplié')):
  essai(f'carte mère, lever {h}, S {t}',['tiroir_energie','carte_mere'],NE+['vis_plateaux'],L(2,1,1,h)+L(1,-1,0,150,(0,0,h)),q)
  essai(f'calculateur, lever {h}, S {t}',['tiroir_calcul','calculateur'],['nappe_calcul','usb_pied','vis_plateaux'],L(2,1,1,h)+L(1,-1,0,150,(0,0,h)),q)
essai('batterie, par la gauche',['batterie'],['faisceau_batterie','sangles'],L(2,1,1,19,p=3)+L(1,1,0,260,(0,0,19)))
essai('batterie, par la gauche, S déplié',['batterie'],['faisceau_batterie','sangles'],L(2,1,1,19,p=3)+L(1,1,0,260,(0,0,19)),Q0)
essai('convertisseur, par le haut puis la gauche',['convertisseur'],['faisceau_convertisseur'],L(2,1,1,40)+L(1,1,0,200,(0,0,40)),Q0)
essai('poignée du pied',['prise_pied_mobile'],['cables_socle'],L(0,1,1,31,p=3))
essai('nappe avant, posée par le dessus',['nappe_avant'],['tiroir_energie','carte_mere','carte_avant','tiroir_calcul','calculateur','usb_pied','cables_cassettes','vis_plateaux','nappe_calcul','cables_socle'],L(2,1,1,25)+L(1,-1,0,120,(0,0,40)) if 0 else L(2,1,1,61))
essai('nappe arrière, posée par le dessus',['nappe_arriere'],['tiroir_energie','carte_mere','carte_arriere','cables_cassettes','faisceau_convertisseur','vis_plateaux','nappe_calcul'],L(2,1,1,61))
essai('nappe du tronc',['nappe_tronc'],['carte_mere','prise_pied_fixe','faisceau_batterie','usb_pied'],L(2,1,1,31))
for a,s in(('avant',1),('arriere',-1)):
    for c,t in(('droite',-1),('gauche',1)):essai(f'roue {a} {c}',[f'roue_{a}_{c}',f'essieu_{a}_{c}'],[f'moteur_{a}_{c}',f'palier_{a}_{c}'],L(1,t,1,61))
def loc(n,v):return tuple(Q0[n][:3,:3]@np.array(v,float))
essai('caméra de la main',['tiroir_camera','camera_prise'],[],[loc('paume',(0,t,0)) for t in range(1,60,3)],Q0)
essai('Gemini',['tiroir_gemini','camera_scene'],['vis_tiroir','cables_s3'],[loc('s3_1',(.7071*t,0,-.7071*t)) for t in range(1,90,4)],Q0)
essai('poignée J1, moitié mobile et fixe',['poignee_j1','prises_j1'],['cables_s2'],[loc('s2_1',(0,-t,0)) for t in range(1,40,3)],Q0)
essai('poignée J2',['poignee_j2','prises_j2'],['cables_s3'],[loc('s3_1',(0,-t,0)) for t in range(1,40,3)],Q0)
essai('J7',['moteur_j7'],['tiroir_camera','camera_prise','doigt','visserie_doigt','visserie_paume'],[loc('paume',(0,t,0)) for t in range(1,60,3)],Q0)
essai('J6',['moteur_j6'],['paume','visserie_paume','visserie_poignet','moteur_j7','doigt','visserie_doigt','tiroir_camera','camera_prise','prise_camera','cables_main'],[loc('poignet',(0,t,0)) for t in range(1,60,3)],Q0)
