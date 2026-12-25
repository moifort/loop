# entry of J6: search the bend alone, same spline as main.py
import re,itertools,numpy as np
src=open('main_v3.py').read()
import sys;sys.argv=['x']
from spire import tambour
ns={'np':np,'tambour':tambour};i=src.index('def bobine');j=src.index('cables=[];larges');exec(src[i:j],ns)
from scipy.interpolate import splprep,splev
RI,R6=12.6,31.
def R(P,s=.01):
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];k=np.r_[True,np.diff(l)>1e-3];tck,_=splprep(P[k].T,u=l[k],s=len(P)*s,k=3)
    q=np.linspace(0,l[-1],int(l[-1]/.6));d1=np.array(splev(q,tck,der=1)).T;d2=np.array(splev(q,tck,der=2)).T
    r=np.linalg.norm(d1,axis=1)**3/np.maximum(np.linalg.norm(np.cross(d1,d2),axis=1),1e-9);P=np.array(splev(q,tck)).T;return r,P
out=[]
for dep in range(190,232,6):
    th,r,_,_=ns['bobine'](RI,R6,320,.5,dep);pos=58.8;C=np.c_[np.full(len(th),pos),r*np.cos(th),r*np.sin(th)][:60]
    for rb in(9.5,10.5,11.5,12.5,13.5):
        for z27,z34 in itertools.product((-13,-9,-5,-1),(-10,-6,-2,2,6)):
            y0,zz=C[0,1],C[0,2]+.6;q=np.linspace(0,np.pi/2,9);co=np.c_[pos-rb+rb*np.sin(q),np.full(9,y0-.0),zz+rb*np.cos(q)]
            P=np.vstack([[[12,-30.2,-14.05],[24,-29.9,z27-0.0],[34,-29.4,z34]],co[:-1],C]);rr,Q=R(P);m=rr[2:-2].min();out.append((m,dep,rb,z27,z34,Q[2:-2][rr[2:-2].argmin()].round(),Q[:,2].max().round(1),np.abs(Q[:,1]).max().round(1)))
out.sort(key=lambda x:-x[0])
for o in out[:14]:print(o)
