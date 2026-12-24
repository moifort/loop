"""Separate the surfaces of a part that touch along an edge, then weld or open them. repare.py <project> <part> <out> [bead mm]"""
import sys;from fk import *
def separe(m):
    F=m.faces;V=m.vertices;E={}
    for i,f in enumerate(F):
        for k in range(3):
            a,b=int(f[k]),int(f[(k+1)%3]);E.setdefault((min(a,b),max(a,b)),[]).append((i,k,a<b))
    par=list(range(3*len(F)))
    def fd(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    def link(p,q):
        (i,ki,_),(j,kj,_)=p,q
        for a in(F[i][ki],F[i][(ki+1)%3]):par[fd(3*i+int(np.where(F[i]==a)[0][0]))]=fd(3*j+int(np.where(F[j]==a)[0][0]))
    bad=[]
    for (a,b),l in E.items():
        if len(l)==2:link(*l);continue
        bad.append((a,b));t=V[b]-V[a];t/=np.linalg.norm(t);u=np.cross(t,[1,0,0.3]);u/=np.linalg.norm(u);w=np.cross(t,u);g=[]
        for i,k,s in l:
            c=V[[x for x in F[i] if x not in(a,b)][0]]-V[a];g.append((np.arctan2(c@w,c@u)%(2*np.pi),(i,k,s)))
        g.sort(key=lambda x:x[0]);n=len(g)
        # a face running a->b has the solid on the side of growing angle
        # solid wedge starts at a face of one sense and ends at the next one of the other
        for s0 in(True,False):
            ok=[j for j in range(n) if g[j][1][2]==s0]
            if s0:
                for j in ok:
                    # normal of the face against the direction of growing angle tells where the solid is
                    i=g[j][1][0];c=V[[x for x in F[i] if x not in(a,b)][0]]-V[a];d=np.cross(t,c);into=(m.face_normals[i]@d)<0
                    link(g[j][1],g[(j+1)%n if into else (j-1)%n][1])
    r=np.array([fd(x) for x in range(3*len(F))]);u,inv=np.unique(r,return_inverse=True)
    return V[F.reshape(-1)[u]],inv.reshape(-1,3),bad
if __name__=='__main__':
    n=sys.argv[2];m=mesh([n+'.stl'])[0];v,f,bad=separe(m)
    k=m3.Manifold(m3.Mesh(v.astype(np.float32),f.astype(np.uint32)));print(n,k.status(),'volume',round(k.volume(),1),round(m.volume,1),'corps',len(k.decompose()))
    L=np.array([[m.vertices[a],m.vertices[b]] for a,b in bad]);print('ligne de contact',np.round(L.reshape(-1,3).min(0),2),np.round(L.reshape(-1,3).max(0),2),'longueur',round(np.linalg.norm(L[:,1]-L[:,0],axis=1).sum(),1))
    c=L.reshape(-1,3).mean(0);s=k.trim_by_plane([0,0,0],0) if 0 else None
    P=m.section(plane_origin=[0,c[1]+3,0],plane_normal=[0,1,0]);q=P.vertices;q=q[(abs(q[:,0]-c[0])<9)&(abs(q[:,2]-c[2])<9)];print('autour, plan y',np.round(q[:,[0,2]],1).tolist()[:40])
    np.savez(sys.argv[3],v=v,f=f,L=L)
