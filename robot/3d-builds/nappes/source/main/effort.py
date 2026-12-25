# bending stress in the fixed finger: slices of the palm below the camera, grip force from J7
from main import *
import trimesh
from shapely.ops import unary_union
from shapely import affinity
m=trimesh.load('stl/paume.stl')
F=.98/.0295;Fs=2.94/.0295
print('force au bout nominal %.0f N, calage %.0f N, DG %.0f fin %.0f'%(F,Fs,DG,FIN))
for x in range(80,136,5):
    s=m.section(plane_origin=[x+.01,0,0],plane_normal=[1,0,0])
    if s is None: continue
    p,T=s.to_2D(to_2D=np.array([[0,1,0,0],[0,0,1,0],[1,0,0,-x-.01],[0,0,0,1.]]))
    for g in p.polygons_full:
        if g.centroid.y>-3 and x<130 and g.bounds[3]>10: tag='corps'
        else: tag='doigt'
        # I about horizontal axis by strips
        y0,y1=g.bounds[1],g.bounds[3];n=300;h=(y1-y0)/n;A=I=S=0
        from shapely.geometry import box
        L=[]
        for k in range(n):
            y=y0+(k+.5)*h;w=g.intersection(box(-99,y-h/2,99,y+h/2)).area;L.append((y,w))
        A=sum(w for _,w in L);c=sum(y*w for y,w in L)/A;I=sum(w*(y-c)**2 for y,w in L)
        W=I/max(y1-c,c-y0);b=max(0,150-x)
        print(x,tag,'aire %.0f mm2 z %.1f..%.1f larg %.0f W %.0f mm3 contrainte nominale %.1f MPa calage %.1f'%(A,y0,y1,g.bounds[2]-g.bounds[0],W,F*b/W,Fs*b/W))
