# coils at both ends of the travel, against every part; wall-to-wall room between layers
from main import *
for nom,(ri,ro,c,dep) in dict(j6=(RI,R6,320,162),j5=(RI,R5,190,140)).items():
    for u in(0,.5,1):
        th,r,err,g=bobine(ri,ro,c,u,dep);R=np.interp(np.arange(th[0]+2*np.pi,th[-1],.05),th,r);R0=np.interp(np.arange(th[0]+2*np.pi,th[-1],.05)-2*np.pi,th,r)
        p=np.c_[r*np.cos(th),r*np.sin(th)];d1=np.gradient(p,axis=0);d2=np.gradient(d1,axis=0);k=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/np.linalg.norm(d1,axis=1)**3
        print(nom,u,'écart longueur %.1f'%err,'rayon mini %.1f'%(1/k[3:-3].max()),'écart mini entre couches %.1f (câble 2,8)'%((R0-R).min() if len(R) else 99))
