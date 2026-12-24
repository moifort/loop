import sys
src=open('gen/vue2.py').read();src=src[:src.index('import fk;new=fk.P')];exec(src)
W=pose(REST);pal=dict(s3_1=(205,205,205),s3_2=(222,214,196),bras=(196,208,222),axe_j3=(110,116,124),mecanisme_j3=(150,160,172),couronne_j3=(150,160,172),moteur_j3=(70,75,84),cables_s3=(215,120,70),cables_bras=(215,120,70),vis_s3=(60,64,72))
def ob(q,extra=()):
    w=pose({**REST,'j3':q});o=[]
    for n in list(pal)+[x for x in uses if x.startswith('cables_j3')]:
        m=trimesh.util.concatenate(mesh(MF[uses[n][0]][1])).copy();m.apply_transform(w[n]);o.append((m,pal.get(n,(215,120,70))))
    return o
A=[rend(ob(60),e,(0,0,1235),130,1400,1100) for e in((-.55,-1,.35),(.6,1,.4),(0,-1,.02))]+[rend(ob(-60),(-.55,-1,.35),(0,0,1235),130,1400,1100)]
T=Image.new('RGB',(1400,1100),'white')
for i,a in enumerate(A):T.paste(a,(700*(i%2),550*(i//2)))
T.save('vuej3.png')
