import sys;D2=sys.argv[2];from fk import *
from PIL import Image,ImageDraw
C=dict(s2_2=(222,214,196),s2_1=(222,214,196),couvercle_j2=(224,150,70),mecanisme_j2=(150,160,172),vis_s2=(60,64,72),moteur=(70,75,84),s3_1=(205,205,205),moyeu_j2=(150,160,172),prise=(232,178,30))
def sc(only,lift={}):
    o=[]
    for n in only:
        if n=='moteur':
            k=solid(mesh(['motoreducteur.stl']))[0].transform(pose(REST)['moteur_j2'][:3]);m=tri(k)
        elif n=='prise':m=trimesh.util.concatenate(mesh(['prise_s2_xt.stl','prise_s2_petites.stl']))
        else:m=trimesh.util.concatenate(mesh([n+'.stl']))
        m=m.copy();m.apply_translation([-lift.get(n,0),0,0]);o.append((m,C[n]))
    return o
def rend(objs,eye,cen,half,w,h):
    f=np.array(eye,float);f/=np.linalg.norm(f);r=np.cross([0,0,1],f);r/=np.linalg.norm(r);u=np.cross(f,r)
    zb=np.full((h,w),-1e9);im=np.full((h,w,3),255,float);s=w/2/half;li=np.array([.35*r+.55*u+.76*f]).ravel()
    for m,c in objs:
        V=m.vertices-np.array(cen);P=np.c_[V@r*s+w/2,h/2-V@u*s,V@f];Nn=m.face_normals;T=P[m.faces]
        keep=(Nn@f)>0;T=T[keep];L=.42+.58*np.clip(Nn[keep]@li,0,1)
        lo=np.floor(T[:,:,:2].min(1)).astype(int);hi=np.ceil(T[:,:,:2].max(1)).astype(int)
        for t,l,a,b in zip(T,L,lo,hi):
            x0,y0=max(a[0],0),max(a[1],0);x1,y1=min(b[0]+1,w),min(b[1]+1,h)
            if x0>=x1 or y0>=y1:continue
            d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
            if abs(d)<1e-9:continue
            X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
            p=((X-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(Y-t[0,1]))/d;q=((t[1,0]-t[0,0])*(Y-t[0,1])-(X-t[0,0])*(t[1,1]-t[0,1]))/d
            z=t[0,2]+p*(t[1,2]-t[0,2])+q*(t[2,2]-t[0,2]);k=(p>=-1e-6)&(q>=-1e-6)&(p+q<=1+1e-6)&(z>zb[y0:y1,x0:x1])
            zb[y0:y1,x0:x1][k]=z[k];im[y0:y1,x0:x1][k]=np.array(c)*l
    e=np.zeros((h,w),bool);d1=abs(np.diff(zb,axis=0))>2.5;d2=abs(np.diff(zb,axis=1))>2.5;e[1:]|=d1;e[:,1:]|=d2;im[e]*=.35
    return Image.fromarray(im.astype(np.uint8)).resize((w//2,h//2),Image.LANCZOS)
import fk;new=fk.P;A=['s2_2','s2_1','s3_1','moyeu_j2','mecanisme_j2','vis_s2','moteur','prise']
W=dict(eye=(-.8,-1,.35),cen=(-261,0,940),half=165,w=1400,h=1080)
fk.P=Path(D2);a=rend(sc(A),**W);at=rend(sc(A),(-1,-.02,.05),(-261,0,940),165,1400,860)
fk.P=new;b=rend(sc(A+['couvercle_j2']),**W);bt=rend(sc(A+['couvercle_j2']),(-1,-.02,.05),(-261,0,940),165,1400,860)
ec=rend(sc([x for x in A if x!='vis_s2']+['couvercle_j2'],dict(couvercle_j2=95,mecanisme_j2=38,moteur=38)),(-.8,-1,.35),(-290,0,940),165,1400,1180)
un=rend(sc(['couvercle_j2']),(1,-.8,-.5),(-293,0,928),75,1400,1180)
for n,i in dict(avant=a,avant_dessus=at,apres=b,apres_dessus=bt,eclate=ec,dessous=un).items():i.save(f'w_{n}.png')
T=Image.new('RGB',(1400,540+430+590),'white');T.paste(a,(0,0));T.paste(b,(700,0));T.paste(at,(0,540));T.paste(bt,(700,540));T.paste(ec,(0,970));T.paste(un,(700,970));T.save('vues2.png')
