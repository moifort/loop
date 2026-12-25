from ecrire import *
import pickle
Z=pickle.load(open('pog.pkl','rb'));mk=lambda t:man(trimesh.Trimesh(*t,process=False));d,n,C,pc=(Z[k] for k in('d','n','C','pc'))
M=lambda k,c:k.transform(np.c_[d,[0,1,0],n,c])
R=np.array([[0,0,1,-984],[0,1,0,0],[-1,0,0,984.]])
moit=[mk(t) for t in Z['m']];usb=mk(Z['usb'])
# languette de tirage : ruban de 10 mm collé sur chaque moitié, replié à plat, dépasse de 18 mm quand on le relève
rub=U([M(m3.Manifold.cube([10,.8,30],True).translate([s*11,0,0]),np.r_[C[0],-55.9,C[2]]) for s in(-1,1)])
fix=[mk((np.c_[tri(k).vertices],tri(k).faces)) for k in [solid(LIVE,'prises_xt')]][0]
for j,b,(m1,m2),us,T_ in(('j1','s2_1',('J1','S2'),'prises_usb',None),('j2','s3_1',('J2','S3'),'prises_j2_usb',R)):
    f=(lambda k:k) if T_ is None else (lambda k:k.transform(T_))
    H=U([f(m) for m in moit]);UB=f(usb);RB=f(rub);save(UB,N/f'{us}.stl.txt')
    vide=U([gr(H,.35),gr(UB,.35),gr(f(fix),.2)])
    # passage pour sortir la moitié mobile : on dégage aussi vers l'extérieur du tube
    vide+=vide.translate([0,-6,0])+vide.translate([0,-12,0])
    k=solid(N,b);av=k.volume();q=(k^vide);print(b,'ôté',round(q.volume()),[round(v) for v in q.bounding_box()]);k=big(k-vide);print('  morceaux',round(av-k.volume()));save(k,N/f'{b}.stl.txt')
    part(f'poignee_{j}',f'Poignée des prises {m1}','PETG','made by print(walls: 4, infill: 40)','#d9480f',[('moities',H,None),('rubans',RB,'#26302f')],2*4.4*1.27*.9,f'Une moitié sur le faisceau de {m1}, une sur celui de {m2}. Deux XT30(2+2) croisées, un mâle et une femelle par côté, et l’USB-C au milieu : un seul geste, pas d’inversion possible')
    p=N/f'prises_{j}.part.txt';t=p.read_text();p.write_text(t)
    ajouter(f'poignee_{j}','s2_1' if j=='j1' else 's3_1',f'prises_{j}')
    for w in('cables_s2','cables_s3','moyeu_j1','moyeu_j2','couvercle_j2','vis_j2s3','vis_j1s2','index_j2','s3_2','tiroir_gemini'):
        v=P(w)^U([H,UB]) if (w not in('cables_s2',) or j=='j1') and (j=='j2' or w not in('cables_s3','moyeu_j2','couvercle_j2','vis_j2s3','index_j2','s3_2','tiroir_gemini')) else m3.Manifold()
        if v.volume()>1:print('  ',j,w,round(v.volume(),1),[round(t) for t in v.bounding_box()])
