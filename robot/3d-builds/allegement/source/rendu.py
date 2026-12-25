"""rendu.py out.png [--parts a,b,re*] [--ghost a,b] [--hide re] [--views iso,front,back,left,right,top,under,iso2] [--clip y=0,+] [--zoom x0,x1,y0,y1,z0,z1] [--pose folded|j3=20,j4=-90] [--size 900]
Parts of the robot frame (default: all but shell and moving cable steps). ghost = 15 % opaque. clip y=0,+ removes the y>0 side. Env PROJ picks the project."""
import argparse,re as R_
a=argparse.ArgumentParser();a.add_argument('out');[a.add_argument('--'+k,default=d) for k,d in dict(parts='',ghost='',hide='^coque|^cables_j|^gaine',views='iso,front,left,back',clip='',zoom='',pose='',size='800').items()];a=a.parse_args()
from commun import *;import pyvista as pv
pv.OFF_SCREEN=True
Q=Q0 if not a.pose else QR if a.pose=='folded' else pose(dict(REST,**{k:float(v) for k,v in(x.split('=') for x in a.pose.split(','))}))
m=lambda l,n:any(R_.fullmatch(x,n) for x in l.split(',') if x)
sel=[n for n in uses if (m(a.parts,n) or m(a.ghost,n) if a.parts else not R_.search(a.hide,n))]
bz=[float(x) for x in a.zoom.split(',')] if a.zoom else None
AL=['#e8c07d','#9ec5e8','#b7dba1','#e6a4a4','#c7b3e5','#8fd3c8','#f0d48a','#d8b4a0'];L=[];c=0
for n in sel:
    k=M_(n,Q)
    if bz:k=k^m3.Manifold.cube([bz[1]-bz[0],bz[3]-bz[2],bz[5]-bz[4]]).translate([bz[0],bz[2],bz[4]])
    if a.clip:
        ax,r=a.clip.split('=');v,s=r.split(',');no=[0,0,0];no['xyz'.index(ax)]=-1 if s=='+' else 1;k=k.trim_by_plane(no,float(v)*(-1 if s=='+' else 1))
    if k.is_empty():continue
    t=(P/f'{uses[n][0]}.txt').read_text();g=k.to_mesh();F=np.array(g.tri_verts);o=pv.PolyData(np.array(g.vert_properties)[:,:3],np.c_[np.full(len(F),3),F].ravel())
    if n.startswith('vis') or n.startswith('axes'):col='#d01818'
    elif n.startswith(('cables','nappe','faisceau','usb')):col='#1c4fd8'
    elif '"PETG"' in t:col=AL[c%8];c+=1
    else:col='#8a9099'
    L.append((o,col,.15 if m(a.ghost,n) else 1))
V=a.views.split(',');z=int(a.size);nc=min(2,len(V)) if len(V)!=3 else 3;nr=-(-len(V)//nc);p=pv.Plotter(shape=(nr,nc),window_size=(z*nc,z*nr),off_screen=True,border=False)
D_=dict(iso=(1,-1,.7),iso2=(-1,1,.7),iso3=(-1,-1,.5),iso4=(1,1,-.5),front=(1,0,0),back=(-1,0,0),left=(0,1,0),right=(0,-1,0),top=(0,0,1),under=(0,0,-1))
for i,v in enumerate(V):
    p.subplot(i//nc,i%nc);p.background_color='white'
    for o,c,q in L:p.add_mesh(o,color=c,opacity=q,smooth_shading=False,ambient=.25,split_sharp_edges=False)
    d=np.array(D_[v],float);p.camera_position='xy';p.view_vector(d,(0,0,1) if abs(d[2])<.99 else (1,0,0));p.add_text(v,font_size=9,color='black');p.enable_parallel_projection();p.reset_camera();p.camera.zoom(1.25)
p.screenshot(a.out)
