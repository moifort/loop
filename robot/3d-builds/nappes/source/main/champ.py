from main import *
import trimesh
T=lambda m:trimesh.Trimesh(*mesh(m),process=False)
rot=lambda m,a:m.translate([-HX,0,-HZ]).rotate([0,-a,0]).translate([HX,0,HZ])
W,H=106,64
az,el=np.meshgrid(np.radians(np.linspace(-W/2,W/2,107)),np.radians(np.linspace(H/2,-H/2,65)))
dirs=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],-1).reshape(-1,3);o=np.tile(L0+[.1,0,0],(len(dirs),1))
for a in(0,26,45,60):
    hit={}
    for n,m in(('main',paume+tiroir),('doigt mobile',rot(doigt,a)),('J7',m7)):
        t=T(m);loc,ir,_=t.ray.intersects_location(o,dirs,multiple_hits=False);q=np.full(len(dirs),np.inf);q[ir]=np.linalg.norm(loc-o[ir],axis=1);hit[n]=q
    al=np.min(list(hit.values()),0);print(a,'image libre %.0f %%'%(100*np.isinf(al).mean()),{n:'%.0f %%'%(100*(np.isfinite(q)&(q<=al)).mean()) for n,q in hit.items()})
    for nom,c,r in(('verre Ø45',PRISE+[4,0,9],None),):
        pass
    if a: # points of the gap between the pads at the grip
        z=np.linspace(-2,np.tan(np.radians(a))*29.5-2,9);P=np.array([[PRISE[0]+dx,y,k] for dx in(-5,0,5,12) for y in(-6,0,6) for k in z]);d=P-L0;l=np.linalg.norm(d,axis=1);d/=l[:,None]
        ok=np.ones(len(P),bool)
        for m in(paume+tiroir,rot(doigt,a),m7):
            loc,ir,_=T(m).ray.intersects_location(np.tile(L0+[.1,0,0],(len(P),1)),d,multiple_hits=False);dd=np.linalg.norm(loc-L0,axis=1);ok[ir[dd<l[ir]-.3]]=False
        print('   espace de prise visible %.0f %%'%(100*ok.mean()),'distance %.0f mm'%np.linalg.norm(PRISE-L0))
