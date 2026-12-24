"""Finished parts of bras34.py, read back from its cache."""
import re
_z=open('bras34.py').read()
exec(_z[:_z.index("# ================= J3")].replace('P0=charge()','P0={}').split('P0={}')[0])
_E=pickle.load(open('etat34.pkl','rb'));_m=lambda t:m3.Manifold(m3.Mesh(np.asarray(t[0],'f4'),np.asarray(t[1],'u4')))
D={k:_m(t) for k,t in _E['D'].items()};B={k:_m(t) for k,t in _E['B'].items()};VISL=[(_m(a),_m(b)) for a,b in _E['VISL']]
globals().update({k:q for k,q in _E.items() if k not in('D','B','VISL')})
exec(_z[_z.index("mesh=lambda m:"):_z.index("IMPR=")]);v=lambda a,b:round((a^b).volume(),1)
mon=lambda m:m.rotate([0,180,0]).translate([-380,0,0])
