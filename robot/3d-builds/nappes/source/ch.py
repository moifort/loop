import sys;sys.argv=['x','../neuf/project','j7']
exec(open('balaye.py').read().split("def bb(a,b)")[0])
for a in('tiroir_calcul','calculateur','tiroir_energie','carte_mere'):
  for n in uses:
    if n==a or re.match('cables_j',n):continue
    for dz in(1,10,20):
      try:v=W(a,pose(REP)).translate([0,0,dz])^W(n,pose(REP))
      except Exception as e:continue
      if v.volume()>1:print(a,n,dz,round(v.volume(),1),[[round(x,1) for x in c.bounding_box()] for c in v.decompose()][:4]);break
