import trimesh,numpy as np
m=trimesh.load('so101/sts3215_03a_v1.stl');m.apply_scale(1000)
for n in('sts3215_03a_v1',):
    print(m.bounds.round(2),'corps',len(m.split(only_watertight=False)))
    for i,c in enumerate(m.split(only_watertight=False)):
        if np.ptp(c.bounds,0).max()>5:print(i,c.bounds.round(2).tolist())
for z in(-18,-16,-14.7,-13,-5,0,5,13,14.7,16,17.5,19.5):
    s=m.section(plane_origin=[0,0,z+.013],plane_normal=[0,0,1])
    if s is not None:print(z,[np.r_[q[:,:2].min(0),q[:,:2].max(0)].round(1).tolist() for q in s.discrete if np.ptp(q,0).max()>1.2])
