"""Every solid of the hand, loaded from the last drawing (pince.pkl.gz). `from charge import *`"""
import gzip,pickle,os,numpy as np,manifold3d as m3
_d=pickle.load(gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pince.pkl.gz'),'rb'))
M=lambda q:m3.Manifold(m3.Mesh(q[0].astype('f4'),q[1].astype('u4')))
S={n:M(q) for n,q in _d['p'].items()};AV={n:M(q) for n,q in _d['avant'].items()}
HX,HZ,L0,PRISE,XM,ZP=[_d[k] for k in('HX','HZ','L0','PRISE','XM','ZP')];FILS=[M(q) for q in _d['fils']];CABLES=_d['cables'];VIS={k:[(r,M(a),M(b)) for r,a,b in L] for k,L in _d['vis'].items()};VERROU=M(_d['verrou'])
rot=lambda m,a:m.translate([-HX,0,-HZ]).rotate([0,-a,0]).translate([HX,0,HZ])
v=lambda a,b:round((a^b).volume(),1)
U=lambda *n:m3.Manifold.batch_boolean([S[i] if isinstance(i,str) else i for i in n],m3.OpType.Add)
def bx(x0,x1,y0,y1,z0,z1):return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
