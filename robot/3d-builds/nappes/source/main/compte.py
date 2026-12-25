import sys,glob,base64,io,trimesh,numpy as np
for f in sys.argv[1:]:
    m=trimesh.load_mesh(io.BytesIO(base64.b64decode(open(f).read())),file_type='stl');m.merge_vertices()
    o=[]
    for c in m.split(only_watertight=False):
        # diameter from volume / area of a tube: V/A = d/4 (long tube)
        if c.area>20:o.append((round(4*abs(c.volume)/c.area,2),round(c.area/np.pi/max(4*abs(c.volume)/c.area,.1)),c.bounds.round().astype(int).tolist()))
    print(f.split('/')[-1],len(o));[print('   ',x) for x in o]
