"""Contacts at rest, side removal of each half (S folded and unfolded), folding and rolling clearance."""
import sys;sys.argv=['x','../neuf/project','j7']
exec(open('balaye.py').read().split("def bb(a,b)")[0])
U_=lambda l:m3.Manifold.batch_boolean(l,m3.OpType.Add)
Q=pose(dict(REP,j4=-130,j5=-95));Q0=pose(REST);nv=lambda n:n.startswith('coque_') or n.startswith('support_') or n in('lest','vis_carrosserie','faisceau_batterie','nappe_tronc','prise_charge','arret_urgence','carte_mere')
bbx=lambda a,b:all(a[i]<b[i+3] and b[i]<a[i+3] for i in range(3))
C={}
def w(n,q,t):
    if (n,t) not in C:C[n,t]=W(n,q)
    return C[n,t]
noms_=[n for n in uses if not re.match('cables_j',n)]
print('--- au repos')
for i,a in enumerate(noms_):
    if not nv(a):continue
    for b in noms_:
        if a==b or(nv(b) and b<a):continue
        for q,t in((Q0,0),(Q,1)):
            x,y=w(a,q,t),w(b,q,t)
            if x.is_empty() or y.is_empty() or not bbx(x.bounding_box(),y.bounding_box()):continue
            v=x^y
            if v.volume()>1:print('CONTACT',a,b,'plié' if t else 'déplié',round(v.volume(),1),[[round(u,1) for u in c.bounding_box()] for c in v.decompose()][:3]);break
print('--- retrait')
def essai(nom,mob,hors,ch,tol=2.):
    for q,t in((Q,1),(Q0,0)):
        A=U_([w(n,q,t) for n in mob]);r={}
        for d in ch:
            k=A.translate(d);b=k.bounding_box()
            for n in noms_:
                if n in mob or n in hors:continue
                y=w(n,q,t)
                if y.is_empty() or not bbx(b,y.bounding_box()):continue
                z=k^y;v=z.volume()
                if v>tol and v>r.get(n,(0,))[0]:r[n]=(round(v,1),d,[round(u) for u in z.bounding_box()])
        print('OK    ' if not r else 'BLOQUE',nom,'plié' if t else 'déplié',r,flush=True)
g=[f'coque_gauche_{x}' for x in('arriere','milieu','avant')];d=[f'coque_droite_{x}' for x in('arriere','milieu','avant')];co=g+d;V=['vis_carrosserie']
ly=[1,2,3,4,6,8,10,12,14,17,20,24,28,34,40,50,60,75,90,110,130,150]
essai('moitié gauche, droite en place',g,V,[(0,y,0) for y in ly])
essai('moitié droite, gauche en place',d,V,[(0,-y,0) for y in ly])
essai('batterie par la gauche, droite en place',['batterie'],g+V+['faisceau_batterie','sangles'],[(0,y,h) for h in(0,2) for y in range(4,200,8)])
NE=['nappe_avant','nappe_arriere','nappe_calcul','faisceau_batterie','faisceau_convertisseur','nappe_tronc'];lv=[(0,0,z) for z in(2,6,10,14,19)]+[(0,-y,19) for y in range(6,150,8)]
essai('carte mère, gauche en place',['tiroir_energie','carte_mere'],d+V+NE,lv)
essai('calculateur, gauche en place',['tiroir_calcul','calculateur'],d+V+['nappe_calcul','usb_pied'],lv)
essai('poignée du pied',['prise_pied_mobile'],d+V+['cables_socle'],[(x,0,0) for x in range(2,32,4)])
for a in('avant','arriere'):
    for c,s,h in(('droite',-1,d),('gauche',1,g)):essai(f'roue {a} {c}',[f'roue_{a}_{c}',f'essieu_{a}_{c}'],h+V+[f'moteur_{a}_{c}',f'palier_{a}_{c}'],[(0,s*y,0) for y in range(3,61,6)])
