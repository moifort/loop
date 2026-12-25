from main import *
for a,c,t in cables:
    for n in D:
        q=M(t)^D[n]
        if q.volume()>.05:print('CHOC',a,c,n,round(q.volume(),2),np.round(q.bounding_box(),1))
