from main import *
for a in(-60,60):
    for n in('poignet','capot','m6','paume'):
        for k in('avant','m5','horn5'):
            q=D[n].rotate([0,a,0])^D[k]
            if q.volume()>.02:print('J5',a,n,k,round(q.volume(),2),np.round(q.bounding_box(),1))
print('J5 fin',[(a,round(((poignet+capot+m6+paume).rotate([0,a,0])^(avant+m5)).volume(),2)) for a in range(-95,96,10)])
