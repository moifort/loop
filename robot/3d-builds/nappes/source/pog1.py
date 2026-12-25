from pog import *
def prof(X,n=8):
    a=np.gradient(X,axis=0);b=np.gradient(a,axis=0);r=np.linalg.norm(a,axis=1)**3/np.linalg.norm(np.cross(a,b),axis=1);return r
for x in F:
    if x['n'] in(0,2) and x['body']=='s2' and len(x['pts'])>50:
        o=np.array(x['pts']);r=prof(o);print(x['n']);
        for i in range(0,120,5):print(i,o[i].round(1).tolist(),'a %.1f'%ang(o[i]),'r %.0f'%r[max(1,i)])
