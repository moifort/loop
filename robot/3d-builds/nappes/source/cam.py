import sys;pj=sys.argv[1];sys.argv=['x',pj,'j7']
exec(open('balaye.py').read().split("def bb(a,b)")[0])
M=['tiroir_camera','camera_prise'];
for m in M:
    for n in('cables_main','paume','prise_camera','moteur_j7','visserie_paume'):
        if n not in uses:continue
        for t in(0,1,2,4,8,14,20,30):
            v=K(m).translate([0,t,0])^K(n)
            if v.volume()>.3:
                print(pj,m,n,t,round(v.volume(),1),[[round(x,1) for x in c.bounding_box()] for c in v.decompose()][:4])
