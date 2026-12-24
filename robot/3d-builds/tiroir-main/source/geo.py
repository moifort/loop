import io,base64,sys,numpy as np,trimesh,manifold3d as m3
from PIL import Image,ImageDraw
D=sys.argv[1] if len(sys.argv)>1 else ''
P='/private/tmp/claude-501/-Users-thibaut-Code-loop/408acdb9-f1ca-462f-93da-5a7c4f3c8584/scratchpad/K13/'
r=2**-.5
# repère caméra: X = visée, Y = largeur, Z = haut de l'image ; origine = plan des optiques
look=np.array([r,0,-r]);side=np.array([0,-1,0.]);up=np.cross(look,side)
a=np.radians(135);skin=np.array([213*np.cos(a),0,984+213*np.sin(a)]);O=skin-8*look
R=np.array([look,side,up])
TL=np.c_[R,-R@O]   # monde -> caméra
TW=np.c_[R.T,O]    # caméra -> monde
def L(n,p=P):
    m=trimesh.load_mesh(io.BytesIO(base64.b64decode(open(p+n+'.stl.txt').read())),file_type='stl');m.merge_vertices();o=[]
    for c in m.split(only_watertight=False):
        if c.volume<0:c.invert()
        k=m3.Manifold(m3.Mesh(c.vertices.astype('f4'),c.faces.astype('u4')))
        if k.is_empty():
            q=c.triangles.reshape(-1,3).astype('f4');g=m3.Mesh(q,np.arange(len(q),dtype='u4').reshape(-1,3));g.merge();k=m3.Manifold(g)
        if k.is_empty():print('ignoré',n,len(c.faces))
        else:o.append(k)
    return m3.Manifold.batch_boolean(o,m3.OpType.Add).transform(TL)
AX={'y':np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0]],float),'z':np.eye(4)[:3],'x':np.array([[0,1,0,0],[0,0,1,0],[1,0,0,0]],float)}
COL={'s3_1':'#d5d9df','s3_2':'#aeb6c4','camera_scene':'#3f7fd0','cadre_camera':'#e0a030','usb':'#222','puissance':'#c8443a','bus':'#2f9e6b'}
def coupe(parts,cuts,out,w=900):
    I=[]
    for ax,v,b in cuts:
        k=w/(b[1]-b[0]);H=int(k*(b[3]-b[2]));im=Image.new('RGB',(w,H+18),'white');d=ImageDraw.Draw(im)
        for n,m in parts.items():
            P_=[np.array(p) for p in m.transform(AX[ax]).slice(-v if ax=='y' else v).to_polygons()]
            ar=lambda p:(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)).sum()
            for p in sorted(P_,key=lambda p:-abs(ar(p))):
                if len(p)>2:d.polygon([(k*(x-b[0]),k*(b[3]-y)+18) for x,y in p],fill=COL.get(n,'#8a5') if ar(p)>0 else 'white',outline='#222')
        for x in range(int(np.ceil(b[0]/10)*10),int(b[1]),10):d.line([(k*(x-b[0]),18),(k*(x-b[0]),24)],fill='red');d.text((k*(x-b[0])+2,18),str(x),fill='red')
        for y in range(int(np.ceil(b[2]/10)*10),int(b[3]),10):d.line([(0,k*(b[3]-y)+18),(6,k*(b[3]-y)+18)],fill='red');d.text((8,k*(b[3]-y)+12),str(y),fill='red')
        d.text((2,2),f'coupe {ax}={v}',fill='black');I.append(im)
    n=2;rows=[I[i:i+n] for i in range(0,len(I),n)];o=Image.new('RGB',(w*n+8,sum(max(i.height for i in q)+6 for q in rows)),'white');y=0
    for q in rows:
        for j,i in enumerate(q):o.paste(i,(j*(w+8),y))
        y+=max(i.height for i in q)+6
    o.save(out)
