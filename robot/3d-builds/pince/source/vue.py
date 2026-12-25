"""Clean renders of the hand. scene(list of (manifold, colour)), views, size -> png"""
import numpy as np,pyvista as pv
from PIL import Image
pv.OFF_SCREEN=True
def pd(m):
    g=m.to_mesh();F=np.array(g.tri_verts);return pv.PolyData(np.array(g.vert_properties)[:,:3].astype(float),np.c_[np.full(len(F),3),F].ravel())
V=dict(iso=(1,-1,.6),iso2=(1,1,.6),dessous=(1,-1,-.7),avant=(1,0,0),gauche=(0,1,0),droite=(0,-1,0),haut=(0,0,1),bas=(0,0,-1),arriere=(-1,-1,.6),coupe=(0,-1,0))
def planche(P,vues,f,n=3,s=560,zoom=1.35,clip=None,bord=True):
    r=-(-len(vues)//n);p=pv.Plotter(shape=(r,n),window_size=(s*n,s*r),off_screen=True,border=False,lighting='three lights')
    for i,v in enumerate(vues):
        p.subplot(i//n,i%n);p.set_background('#f4f4f2')
        for m,c,*o in P:
            if v=='coupe' or clip:m=m.trim_by_plane([0,1,0],0) if not clip else m.trim_by_plane(*clip)
            if m.is_empty():continue
            q=pd(m).compute_normals(feature_angle=28,split_vertices=True,cell_normals=False);p.add_mesh(q,color=c,smooth_shading=True,specular=.15,opacity=o[0] if o else 1)
            if bord:
                e=pd(m).clean().extract_feature_edges(35,boundary_edges=False,manifold_edges=False)
                if e.n_points:p.add_mesh(e,color='#30343a',line_width=1.2)
        d=np.array(V[v],float);p.view_vector(d,(0,0,1) if abs(d[2])<.99 else (1,0,0));p.enable_parallel_projection();p.reset_camera();p.camera.zoom(zoom)
    p.screenshot(f);p.close()
