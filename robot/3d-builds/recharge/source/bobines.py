"""Axisymmetric eddy-current model of the two charging coils, with Nano's floor plate and ballast above.

Unknown u = r·A_phi, linear finite elements on a graded grid:  div(1/(mu r) grad u) - j w sigma u / r = -J
"""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
MU0=4e-7*np.pi
def axe(points,fins,h0,q,hmax):
    """nodes through every breakpoint, step h0 near the fine ones, growing by q"""
    P=sorted(set(points));out=[P[0]]
    for a,b in zip(P[:-1],P[1:]):
        L=b-a;fa,fb=a in fins,b in fins;x=[0.];h=h0 if fa else hmax
        if not fa and not fb:n=max(1,int(np.ceil(L/hmax)));out+=list(a+L*np.arange(1,n+1)/n);continue
        g=[];lim=L/2 if fa and fb else L;s=0;h=h0
        while s<lim:g.append(h);s+=h;h=min(h*q,hmax)
        g=np.array(g)*lim/s
        if fa and fb:d=np.r_[g,g[::-1]]
        else:d=g if fa else g[::-1]
        out+=list(a+np.cumsum(d))
    return np.array(out)*1e-3
class Bobines:
    def __init__(s,ecart=15.5,f=130e3,ferrite=2.,alu=4.,acier=17.,fer_r=60.,piece=None,ouverture=0.,sous=0.,raffine=1.,rint=20.,rext=58.,cu=3.,socle_metal=True,encastre=0.):
        """mm. ecart = coil face to coil face. piece = (radius, thickness, sigma, mu) laid on the pad.
        encastre = radius of a window cut through the plate: the coil sits in it, its face 2 mm under the plate, a 0.5 mm aluminium sheet between its ferrite and the steel, 2 mm short of the window's edge"""
        s.f=f;w=2*np.pi*f;s.w=w;cap=5.5-ferrite-cu                       # 5.5 mm coil assembly: resin, copper, ferrite
        z1=1.5+ferrite;z2=z1+cu;top=1.5+5.5;s.ztop=top;zb=top+ecart;     # floor pad: base 1.5, ferrite, copper
        y1=zb+cap;y2=y1+cu;y3=y2+ferrite;zd=zb+5.5;s.zd=zd               # Nano: resin, copper, ferrite, then the plate
        zp=9.                                                             # top of the pad cover
        fins=[zd,zd+alu,zd+alu+acier];pz=[-150,-20,0,1.5,z1,z2,top,zp,zb,y1,y2,y3,zd,zd+alu,zd+alu+acier,zd+60,zd+200];pr=[0,rint,rext,fer_r,75,112,190,320]
        if ouverture:pr.append(ouverture)
        if encastre:pr+=[encastre-2,encastre];pz+=[zd+.5-alu,zd+.5,zd+.5+acier];fins=[zd+.5-alu,zd,zd+.5]
        if piece:pz+=[zp+piece[1]];pr+=[piece[0]];fins+=[zp,zp+piece[1]]
        r=axe(pr,[piece[0]] if piece else [],.05/raffine if piece else 1,1.35,3/raffine);z=axe(pz,fins,.04/raffine,1.3,3/raffine);s.r,s.z=r,z
        R,Z=np.meshgrid((r[1:]+r[:-1])/2*1e3,(z[1:]+z[:-1])/2*1e3,indexing='ij');mu=np.ones_like(R);sg=np.zeros_like(R)
        dans=lambda a,b,c,d:(R>a)&(R<b)&(Z>c)&(Z<d)
        fer=dans(0,fer_r,1.5,z1)|dans(0,fer_r,y2,y3) if ferrite>.01 else np.zeros_like(R,bool);mu[fer]=2000
        s.alu=dans(ouverture,190,zd,zd+alu) if socle_metal else np.zeros_like(fer)
        s.acier=dans(0,112,zd+alu,zd+alu+acier) if socle_metal else np.zeros_like(fer)
        if encastre:s.alu=dans(encastre,190,zd+.5-alu,zd+.5)|dans(0,encastre-2,zd,zd+.5);s.acier=dans(0,112,zd+.5,zd+.5+acier)
        sg[s.alu]=2.6e7;sg[s.acier]=5.5e6;mu[s.acier]=150
        s.piece=dans(0,piece[0],zp,zp+piece[1]) if piece else np.zeros_like(fer)
        if piece:sg[s.piece]=piece[2];mu[s.piece]=piece[3]
        s.c1=dans(rint,rext,z1,z2);s.c2=dans(rint,rext,y1,y2);s.aire=(rext-rint)*cu*1e-6
        nr,nz=len(r),len(z);s.nr,s.nz=nr,nz;idx=np.arange(nr*nz).reshape(nr,nz)
        N=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4);hr=np.repeat(np.diff(r),nz-1);hz=np.tile(np.diff(z),nr-1);rc=R.ravel()*1e-3
        Kr=np.array([[2,-2,-1,1],[-2,2,1,-1],[-1,1,2,-2],[1,-1,-2,2]])/6;Kz=np.array([[2,1,-1,-2],[1,2,-2,-1],[-1,-2,2,1],[-2,-1,1,2]])/6;M=np.array([[4,2,1,2],[2,4,2,1],[1,2,4,2],[2,1,2,4]])/36
        nu=1/(MU0*mu.ravel()*rc);K=nu[:,None,None]*(Kr*(hz/hr)[:,None,None]+Kz*(hr/hz)[:,None,None]);E=(sg.ravel()/rc*hr*hz)[:,None,None]*M
        I=np.repeat(N,4,1).ravel();J=np.tile(N,(1,4)).ravel();A=sp.csc_matrix(((K+1j*w*E).ravel(),(I,J)));s.S=sp.csr_matrix((E.ravel(),(I,J)));s.E,s.N=E,N
        b=np.zeros((nr*nz,2));
        for k,c in enumerate((s.c1,s.c2)):
            q=(c.ravel()*hr*hz/4/s.aire);np.add.at(b[:,k],N.ravel(),np.repeat(q,4))                # one ampere-turn spread over the winding
        libre=np.ones((nr,nz),bool);libre[0]=libre[-1]=False;libre[:,0]=libre[:,-1]=False;L=np.flatnonzero(libre)
        lu=spl.splu(A[L][:,L]);u=np.zeros((nr*nz,2),complex)
        for k in(0,1):u[L,k]=lu.solve(b[L,k].astype(complex))
        s.u=u;s.b=b;Phi=2*np.pi*(b.T@u);s.Z=1j*w*Phi                                         # ohm for one turn
        s.L=np.real(Phi);s.k=s.L[0,1]/np.sqrt(s.L[0,0]*s.L[1,1])
        # litz resistance of one equivalent turn: 45 % copper in the window, 1.4 for strands and proximity
        s.Rcu=1.72e-8*1.12*2*np.pi*(rint+rext)/2e3/(s.aire*.45)*1.4
    def pertes(s,i1,i2,zone):
        """W dissipated in a zone for ampere-turns i1, i2 (rms phasors)"""
        u=(s.u@np.array([i1,i2]))[s.N];e=np.einsum('ei,eij,ej->e',u.conj(),s.E,u).real;return 2*np.pi*s.w**2*(e*zone.ravel()).sum()
    def marche(s,P,q2=None):
        """Receiver power P (W into the load, coil side), currents 90 degrees apart, equal ampere-turns = least copper loss"""
        M=s.L[0,1];ni=np.sqrt(P/(s.w*M));i1,i2=ni,-1j*ni
        d=dict(ni=ni,cu1=s.Rcu*ni**2,cu2=s.Rcu*ni**2,alu=s.pertes(i1,i2,s.alu),acier=s.pertes(i1,i2,s.acier),piece=s.pertes(i1,i2,s.piece));return d
    def B(s,i1,i2,r,z):
        """field in tesla rms at one point (mm)"""
        i=np.clip(np.searchsorted(s.r,r*1e-3)-1,0,s.nr-2);j=np.clip(np.searchsorted(s.z,z*1e-3)-1,0,s.nz-2);U=(s.u@np.array([i1,i2])).reshape(s.nr,s.nz);rc=(s.r[i]+s.r[i+1])/2
        br=-(U[i,j+1]-U[i,j]+U[i+1,j+1]-U[i+1,j])/2/(s.z[j+1]-s.z[j])/rc;bz=(U[i+1,j]-U[i,j]+U[i+1,j+1]-U[i,j+1])/2/(s.r[i+1]-s.r[i])/rc
        return np.sqrt(abs(br)**2+abs(bz)**2)
def decalage(d,ecart=15.5,rayons=(24,31,39,47,54),e_cu=3.,cap=.5):
    """Mutual inductance left after a sideways offset d (mm): (loops in air, flux overlap between two ferrites).
    The real value lies between the two."""
    h=(ecart+2*cap+e_cu)*1e-3;t=np.linspace(0,2*np.pi,181)[:-1];c=np.cos(t[:,None]-t[None])
    def M(x):
        m=0
        for a in rayons:
            for b in rayons:
                a_,b_=a*1e-3,b*1e-3;r2=(a_*np.cos(t)[:,None]-b_*np.cos(t)[None]-x*1e-3)**2+(a_*np.sin(t)[:,None]-b_*np.sin(t)[None])**2+h*h
                m+=MU0/4/np.pi*a_*b_*(c/np.sqrt(r2)).sum()*(2*np.pi/180)**2
        return m
    R=39.;u=min(d/2/R,1);return M(d)/M(0),2/np.pi*(np.arccos(u)-u*np.sqrt(1-u*u))
def verifie():
    """two thin loops in air against Maxwell's formula: relative error on the mutual inductance"""
    from scipy.special import ellipk,ellipe
    b=Bobines(ferrite=1e-3,socle_metal=False,rint=49.5,rext=50.5,cu=1.,ecart=20,raffine=2)
    dA=np.diff(b.r)[:,None]*np.diff(b.z)[None];zm=((b.z[1:]+b.z[:-1])/2)[None];zc=lambda c:(c*dA*zm).sum()/(c*dA).sum()
    d=zc(b.c2)-zc(b.c1);a=.05;m=4*a*a/(4*a*a+d*d);M=MU0*a*((2/np.sqrt(m)-np.sqrt(m))*ellipk(m)-2/np.sqrt(m)*ellipe(m));return b.L[0,1]/M-1
if __name__=='__main__':
    print('boucles de Maxwell : écart %.1f %%'%(100*verifie()))
    for n,o in dict(base={},sans_metal=dict(socle_metal=False),sans_ferrite=dict(ferrite=1e-3),ecart_25=dict(ecart=25),plancher_ouvert=dict(ouverture=70),f_85=dict(f=85e3),f_200=dict(f=200e3),ferrite_1mm=dict(ferrite=1.),maille_fine=dict(raffine=1.5)).items():
        b=Bobines(**o);print(f'{n:16s} k {b.k:.3f}',{k:round(float(v),3) for k,v in b.marche(27).items()})
    for d in(0,5,10,15,20,30):print('décalage',d,'mm',['%.2f'%v for v in decalage(d)])
