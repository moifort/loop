"""The frosted skin of One for ?v2 (../../neon.js): the 3D shape of skin 26 « Givre » with the base that shows its wheels, light enough for the page. Writes ../../peau.bin
usage: uv run --no-project --with numpy --with manifold3d --with trimesh --with shapely --with scikit-image --with scipy --with fast-simplification python peau.py
The shape itself is drawn by robot/3d-builds/habillage/source/coque.py, over the real robot in its rest pose. Run it again when that one changes."""
import sys,os,json,gzip,tempfile,runpy,numpy as np,trimesh,fast_simplification
from scipy.sparse import coo_matrix
H=os.path.dirname(os.path.abspath(__file__));src=os.path.join(H,'../../../robot/3d-builds/habillage/source/coque.py');tmp=os.path.join(tempfile.mkdtemp(),'p.npz')
trimesh.remesh.subdivide_to_size=lambda v,f,*a,**k:(v,f)                       # the page works out the glow at each pixel: no need for small triangles
sys.argv=['coque.py','18','0',tmp,'roues'];runpy.run_path(src,run_name='__main__');C=np.load(tmp,allow_pickle=False)
PLI=np.cos(np.radians(38));tete=[];corps=b''
def normales(v,f):
    """one normal per corner, smoothed over the faces that turn by less than 38 degrees, then corners that agree share a point"""
    a=v[f];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);u=n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];co=[[] for _ in v]
    for i,t in enumerate(f):
        for k in t:co[k].append(i)
    P=[];N=[];F=np.zeros_like(f);vu={}
    for i,t in enumerate(f):
        for j,k in enumerate(t):
            l=np.array(co[k]);m=n[l[u[l]@u[i]>PLI]].sum(0);m/=max(np.linalg.norm(m),1e-9);c=(k,*np.round(m*40).astype(int))
            if c not in vu:vu[c]=len(P);P.append(v[k]);N.append(m)
            F[i,j]=vu[c]
    return np.array(P),np.array(N),F
base=0
for i in range(int(C['n'])):
    l,m,v,f=str(C[f'l{i}']),str(C[f'm{i}']),C[f'v{i}'].astype(float),C[f'f{i}']
    if m=='filet':continue
    t=trimesh.Trimesh(v,f,process=False);t.merge_vertices(digits_vertex=3);v,f=np.asarray(t.vertices),np.asarray(t.faces);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    if m=='base':
        base+=1
        if base>2:m='roue'
        if len(f)>9000:v,f=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int32),1-9000/len(f));v=v.astype(float)      # the body comes out of a grid of 2 mm
    p,n,f=normales(v,f);assert len(p)<65536
    tete.append(dict(l=l,m=m,nv=len(p),ni=f.size));q=np.zeros((len(p),4),'<i2');q[:,:3]=np.round(p*20);k=np.zeros((len(p),4),'i1');k[:,:3]=np.round(n*127);corps+=q.tobytes()+k.tobytes()+f.astype('<u2').tobytes();corps+=b'\0'*(-len(corps)%4);print(l,m,len(p),len(f))
j=json.dumps(tete).encode();j+=b' '*(-len(j)%4);b=gzip.compress(len(j).to_bytes(4,'little')+j+corps,9,mtime=0);open(os.path.join(H,'../../peau.bin'),'wb').write(b);print(sum(t['ni'] for t in tete)//3,'triangles',len(b)>>10,'KB')
