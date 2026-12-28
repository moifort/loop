import json,numpy as np,os
H=os.path.dirname(os.path.abspath(__file__));D=json.load(open(H+'/d.json'));V=np.fromfile(H+'/v.f32',np.float32).reshape(-1,3);N=np.fromfile(H+'/n.f32',np.float32).reshape(-1,3);I=np.fromfile(H+'/i.u32',np.uint32)
m43=lambda a:np.vstack([np.array(a).reshape(4,3).T,[0,0,0,1]])
L=D['liens'];NL={l['n']:i for i,l in enumerate(L)}
REPOS=dict(j1=0,j2=0,j3=60,j4=-120,j5=0,j6=0,j7=26)
def rz(d):
    c,s=np.cos(np.radians(d)),np.sin(np.radians(d));return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]])
def pose(q):
    W=[]
    for l in L:
        if l['p']<0:W.append(np.eye(4));continue
        W.append(W[l['p']]@m43(l['A'])@rz(q.get(l['j'],0)*l['r'])@m43(l['B']))
    return W
def geo(g):
    g=D['geo'][g];return V[g['v0']:g['v0']+g['nv']],I[g['i0']:g['i0']+g['ni']].reshape(-1,3)
def loc(b):
    v,f=geo(b['g']);M=m43(b['M']);v=v@M[:3,:3].T+M[:3,3]
    if np.linalg.det(M[:3,:3])<0:f=f[:,::-1]
    return v,f
