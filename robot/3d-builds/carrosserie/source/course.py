import sys;sys.argv=['x','../neuf/project','j7']
exec(open('balaye.py').read().split("def bb(a,b)")[0])
B=dict(REP,j4=-130,j5=-95)
co=m3.Manifold.batch_boolean([W(n,pose(REST)) for n in uses if n.startswith('coque_')],m3.OpType.Add)
mob=[n for n in uses if re.match(r's2_|s3_|bras|avant_bras|capot_|couvercle_|poignet|paume|doigt|embase|pivot|moteur_j[3-7]|axe_j3|tiroir_gem',n)]
def jeu(q):
    r=(99,'');P=pose(q)
    for n in mob:
        k=W(n,P)
        if k.is_empty() or k.bounding_box()[2]>240:continue
        d=k.min_gap(co,40)
        if d<r[0]:r=(round(d,1),n)
    return r
print('J1',[(a,)+jeu(dict(B,j1=a)) for a in(120,140,150,160,170,180)],flush=True)
print('J3 plié',[(a,)+jeu(dict(B,j3=a)) for a in(111.7,90,75,70,65,60)],flush=True)
print('J2 plié',[(a,)+jeu(dict(B,j2=a)) for a in(-60,-30,-10,10,30,60)],flush=True)
