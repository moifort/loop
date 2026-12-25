from bras34 import *
P=charge();import lire34
av=trimesh.load_mesh('stl/avant.stl');A_=M(av).transform(np.array([[-1,0,0,-720],[0,1,0,0],[0,0,1,0]],float))
print('avant miroir',[round(x) for x in A_.bounding_box()],A_.volume()/1e3)
def y0(m,x,z=6):
    s=m^bx(x-.5,x+.5,-60,60,-z,z);b=s.bounding_box();return (round(b[1],1),round(b[4],1)) if s.volume()>.01 else None
for x in range(-60,-740,-15):print(x,{n:y0(m,x) for n,m in dict(bras=B['bras'],bras_2=B['bras_2'],ab=B['avant_bras'],ab2=B['avant_bras_2'],avant=A_).items() if y0(m,x)},end=' ; ')
print()
for n in('vis_bras','vis_avant_bras','vis_s3'):
    m=lire34.L(n)
    if n=='vis_avant_bras':m.apply_translation([-380,0,0])
    print(n,m.bounds.round(1).tolist(),m.body_count)
# is the model fore-arm end the same outline as the hand one ?
C=bx(-600,-590,-60,60,-60,60);print('écart',(A_^C).volume(),(B['avant_bras_2']^C).volume(),((A_^C)-(B['avant_bras_2']^C)).volume(),((B['avant_bras_2']^C)-(A_^C)).volume())
for x in(-560,-600,-640):
    print(x,[ (n,[round(v) for v in (m^bx(x,x+1,-60,60,-60,60)).bounding_box()]) for n,m in(('ab2',B['avant_bras_2']),('av',A_)) if (m^bx(x,x+1,-60,60,-60,60)).volume()>0])
