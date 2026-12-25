import glob,trimesh,numpy as np
for f in sorted(glob.glob('base/*')):
    try:
        m=trimesh.load(f)
        if hasattr(m,'geometry'):
            for n,g in m.geometry.items():print(f,n,g.bounds.round(0).tolist(),g.is_watertight)
        else:print(f,m.bounds.round(1).tolist(),m.is_watertight,round(abs(m.volume)/1e3))
    except Exception as e:print(f,repr(e)[:80])
