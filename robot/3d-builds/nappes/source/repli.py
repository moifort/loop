import sys;sys.argv=['x',sys.argv[1],'j7']
exec(open('balaye.py').read().split("def bb(a,b)")[0])
AR=[n for g in('bras','av','poignet','paume','doigt') for n in G[g]];FI=[n for g in('socle','S2','S3') for n in G[g] if not n.startswith(('roue','essieu'))]
for q in [dict(j3=111.7+t,j4=a,j5=b,j6=c) for t in(0,.3) for a in(-130.5,-130,-129.5) for b in(-95,-94) for c in(-90,-96,-84)]:
    Q=pose(dict(REP,**q));A_=U_=m3.Manifold.batch_boolean([W(n,Q) for n in AR if n not in('embase_j3','pivot_j3','moteur_j3','vis_tambours_bras','cables_bras')],m3.OpType.Add);B_=m3.Manifold.batch_boolean([W(n,Q) for n in FI if not n.startswith(('mecanisme_j3','capot_j3','axe_j3','cables'))],m3.OpType.Add)
    v=(A_^B_);b=A_.bounding_box();H=m3.Manifold.batch_boolean([W(n,Q) for n in FI+AR],m3.OpType.Add).bounding_box()
    d=m3.Manifold.batch_boolean([W(n,Q) for g in('poignet','paume','doigt') for n in G[g]],m3.OpType.Add)
    print(q,'commun',round(v.volume(),1),[round(t) for t in v.bounding_box()] if v.volume()>0 else '','jeu main',round(d.min_gap(B_,30),1),'hauteur',round(H[5],1),'X',round(H[0]),round(H[3]))
