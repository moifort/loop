import cadquery as cq,base64,re,trimesh
s=open('base/servo_st3215.step.txt').read()
if not s.startswith('ISO'): s=base64.b64decode(s).decode()
open('base/s.step','w').write(s)
w=cq.importers.importStep('base/s.step');v,f=[],[]
for o in w.vals():
  a,b=o.tessellate(.1,.3);k=len(v);v+=[p.toTuple() for p in a];f+=[[i+k for i in t] for t in b]
m=trimesh.Trimesh(v,f);m.export('base/servo3215.stl');print(m.bounds.round(2).tolist())
for o in w.solids().vals():
  b=o.BoundingBox();print([round(x,1) for x in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
