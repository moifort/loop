import re,sys,json,base64,io,itertools,numpy as np,trimesh,manifold3d as m3
from pathlib import Path
P=Path(sys.argv[1]);CA=Path(__file__).resolve().parent/'mesh_cache';CA.mkdir(exist_ok=True)
vec=lambda s:np.array([float(x) for x in s.split(',')])
PL=r'place\(origin: \[([^\]]*)\], z: \[([^\]]*)\], x: \[([^\]]*)\]\)'
def fr(o,z,x):
    z=z/np.linalg.norm(z);x=x-z*(x@z);x/=np.linalg.norm(x);T=np.eye(4);T[:3,0]=x;T[:3,1]=np.cross(z,x);T[:3,2]=z;T[:3,3]=o;return T
def part(f):
    t=re.sub(r'(?m)^\s*//off.*\n','',(P/f"{f}.txt").read_text());return {n:fr(vec(o),vec(z),vec(x)) for n,o,z,x in re.findall(r'frame (\w+) = '+PL,t)},re.findall(r'import\("([^"]+)"',t)
def mesh(files):
    out=[]
    for f in files:
        raw=(P/f"{f}.txt").read_text()
        if f.endswith('.stl'): m=trimesh.load(io.BytesIO(base64.b64decode(raw)),file_type='stl');m.merge_vertices();out.append(m)
        else:
            import hashlib
            c=CA/(hashlib.md5(raw.encode()).hexdigest()+'.npz')
            if not c.exists():
                import cadquery as cq
                q=CA/f;q.write_text(raw) if raw.startswith('ISO') else q.write_bytes(base64.b64decode(raw))
                D={}
                for i,s in enumerate(cq.importers.importStep(str(q)).solids().vals()):
                    v,t=s.tessellate(.1,.3);D[f'v{i}']=np.array([p.toTuple() for p in v]);D[f'f{i}']=np.array(t)
                np.savez(c,**D)
            d=np.load(c)
            for i in range(len(d.files)//2):
                m=trimesh.Trimesh(d[f'v{i}'],d[f'f{i}']);m.merge_vertices(digits_vertex=4);m.update_faces(m.nondegenerate_faces());out.append(m)
    return out
A=re.sub(r'(?m)^\s*//off.*\n','',(P/'main.asm.txt').read_text());uses={n:(f,'mirror' in r) for n,f,r in re.findall(r'use (\w+) = part\("([^"]+)"(.*)\)',A)}
FR={};MF={}
MX=np.diag([1,-1,1,1.])
for n,(f,mir) in uses.items():
    if f not in MF: MF[f]=part(f)
    FR[n]=({k:(MX@T@np.diag([1,-1,1,1.]) if mir else T) for k,T in MF[f][0].items()},mir)
J=re.findall(r'joint (\w+) = (fixed|revolute)\((\w+)(?:\.(\w+))?, (\w+)\.(\w+), same_way: true(.*)\)\n',A)
def pose(q):
    W={}
    for name,kind,a,fa,b,fb,rest in J:
        Ta=np.eye(4) if a=='world' else W[a]@FR[a][0][fa]
        o=re.search('offset_a: '+PL,rest)
        if o:Ta=Ta@fr(*map(vec,o.groups()))
        if kind=='revolute':
            fo=re.search(r'follows: (\w+), ratio: ([-\d.]+)',rest);d=re.search(r'at: ([-\d.]+)',rest)
            ang=q.get(fo[1],0)*float(fo[2]) if fo else q.get(name,float(d[1]))
            Ta=Ta@trimesh.transformations.rotation_matrix(np.radians(ang),[0,0,1])
        W[b]=Ta@np.linalg.inv(FR[b][0][fb])
    return W
def one(c):
    if c.is_watertight and c.volume<0:c.invert()
    try:k=m3.Manifold(m3.Mesh(c.vertices.astype(np.float32),c.faces.astype(np.uint32)))
    except Exception:
        try:
            q=c.triangles.reshape(-1,3).astype(np.float32);g=m3.Mesh(q,np.arange(len(q),dtype=np.uint32).reshape(-1,3));g.merge();k=m3.Manifold(g)
        except Exception:return None
    return k if k.status()==m3.Error.NoError else None
def solid(ms):
    good=[];bad=0
    for m in ms:
        k=one(m) if m.body_count==1 else None
        if k is not None:good.append(k);continue
        for c in m.split(only_watertight=False):
            if len(c.faces)<4:continue
            k=one(c)
            if k is None:bad+=1
            else:good.append(k)
    return (m3.Manifold.batch_boolean(good,m3.OpType.Add) if good else m3.Manifold()),bad
def tri(k):
    g=k.to_mesh();return trimesh.Trimesh(np.array(g.vert_properties)[:,:3],np.array(g.tri_verts),process=False)
REST=dict(j1=0,j2=0,j3=60,j4=-120,j5=0,j6=0,j7=26)
POSES={'repos':REST,'replie':dict(j1=180,j2=0,j3=111.7,j4=-126.35,j5=-94,j6=-90,j7=0),'leve':dict(j1=0,j2=0,j3=-80,j4=0,j5=0,j6=0,j7=26)}
def load():
    B={};bad={}
    for n,(f,mir) in uses.items():
        if f not in B: B[f]=mesh(MF[f][1])
    return B
