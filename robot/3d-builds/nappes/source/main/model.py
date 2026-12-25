"""Files of the shared 3D model, from the finished parts. Arm frame: J3 at 0; hand frame mirrored in X."""
from pieces34 import *
import json,base64,shutil,contextlib,io
from pathlib import Path
R=Path('artifact-files/90e661d6-efe9-4559-8cee-1a3f0a9eacae/project');O=Path('pub/project');shutil.rmtree('pub',ignore_errors=True);O.mkdir(parents=True)
def stl(n,m):
    t=m if isinstance(m,trimesh.Trimesh) else trimesh.Trimesh(*mesh(m),process=False)
    (O/f'{n}.stl.txt').write_text(base64.b64encode(t.export(file_type='stl')).decode())
T=lambda m,A:m.transform(np.array(A,float))
s3=lambda m:T(m,[[-1,0,0,0],[0,1,0,0],[0,0,-1,1245]])
av=lambda m:m.translate([380,0,0]);mir=lambda m:T(m,[[-1,0,0,0],[0,1,0,0],[0,0,1,0]])
with contextlib.redirect_stdout(io.StringIO()):
    _g={'__name__':'main_','__file__':'main.py'};exec(compile(open('main.py').read(),'main.py','exec'),_g)
H,VISM,AX=_g['D'],_g['VIS'],_g['AXES'];HX,HZ=_g['HX'],_g['HZ'];print('J7',HX,HZ,'prise',_g['PRISE'])
P0={}
import lire34
old=lambda n:M(lire34.L(n))
# ---- printed and machined parts
stl('s3_2',s3(D['s3_2']))
for n in('bras','bras_2','embase_j3','pivot_j3','couvercle_bras'):stl(n if n!='couvercle_bras' else 'couvercles_bras',D[n])
for n,k in(('avant_bras','avant_bras'),('avant_bras_2','avant_bras_2'),('capot_j4','capot_j4'),('couvercle_avant_bras','couvercles_avant_bras')):stl(k,av(D[n]))
for n in('capot_j3','roulement_j3','couvercle_s3'):stl(n,s3(D[n]))
stl('verrou_j3_doigt',s3(D['doigt_verrou_j3']));stl('verrou_j3_ressort',s3(D['ressort_j3']))
for n,k in(('poignet','poignet'),('capot','capot_j5'),('paume','paume'),('tiroir','tiroir_camera'),('doigt','doigt'),('camera','camera_prise')):stl(k,mir(H[n]))
stl('servo_main',_g['servo']())
pal=dict(poignet=[H['horn5']],paume=[H['horn6']],doigt=[H['horn7']])
for k,l in pal.items():stl(f'palonnier_{k}',mir(U(*l)))
hv=lambda *n:[a for k in n for _,a,_ in VISM[k]]
stl('vis_poignet',mir(U(*hv('J6 carter','J5 sortie','J5 capot'))));stl('vis_paume',mir(U(*hv('J6 main','J7 carter'))));stl('vis_doigt',mir(U(*hv('J7 doigt','J7 palier'))))
# screws of the drums
c=lambda a:(np.cos(np.radians(a)),np.sin(np.radians(a)));fr=lambda x,z,y,L,d=1.5,t=2.8,h=1.7:cy(y,y+h,t,x,z,n=32,r1=d)+cy(y,y+L,d,x,z,n=24)
bom=lambda x,z,y,L:cy(y-1.65,y,2.85,x,z,n=32)+cy(y,y+L,1.5,x,z,n=24)
vb=[fr(17*c(a)[0],17*c(a)[1],-35.45,8,t=3,h=1.5) for a in(45,135,225,315)]+[bom(5*c(a)[0],5*c(a)[1],-52.6,18) for a in(0,120,240)]+[VISL[0][0],VISL[1][0]]
vs=[fr(27.9*c(a)[0],27.9*c(a)[1],-51.9,8) for a in(45,135,225)]+[m3.Manifold.cylinder(1.1,1.0,1.9,32).rotate([-90,0,0]).translate([x,LY-1.15,z])+cy(LY-6.2,LY-.6,1,x,z,n=24) for x,z in OR]
va=[mon(bom(a*7.4*np.sqrt(.5),a*7.4*np.sqrt(.5),-33,5)) for a in(-1,1)]+[VISL[2][0],VISL[3][0]]
stl('vis_tambours_bras',U(*vb));stl('vis_tambours_s3',s3(U(*vs)));stl('vis_tambours_avant_bras',av(U(*va)))
# old hardware kept on the gearbox side only
stl('axe_j3',old('axe_j3')^bx(-99,99,0,99,-9e3,9e3));k=[q for q in old('mecanisme_j3').decompose() if q.bounding_box()[1]>0];print('mécanisme J3 gardé',len(k));stl('mecanisme_j3',U(*k))
# ---- wires
W={}                                               # part -> colour -> meshes
def fil(part,coul,d,P):
    if len(P)>3:W.setdefault(part,{}).setdefault(coul,[]).append(tube(np.asarray(P,float),d,12))
S3=lambda P:P*[-1,1,-1]+[0,0,1245];MI=lambda P:P*[-1,1,1]
def coupe(P,ax=(0,2),dr=(1,0),yp=1,n=6):
    """Cut a wire at its coil: way in, n pieces of coil, way out."""
    q=P[:,ax];th=np.unwrap(np.arctan2(q[:,1],q[:,0]));rr=np.hypot(*q.T)
    return th,rr
def tranches(P,i0,i1,n=6):
    k=np.linspace(i0,i1,n+1).round().astype(int);return [P[a:b+1] for a,b in zip(k[:-1],k[1:])]
def bobine_de(P,ro,axe,ax,cen,sg):
    """Indexes of the coil: from the wall to where the wire leaves the flat of the pile."""
    q=P[:,ax]-cen;r_=np.hypot(*q.T);e=next(i for i in range(len(P)) if r_[i]<ro-.6);y=P[:,axe];y0=np.median(y[e+5:e+60]);f=next(i for i in range(e+40,len(P)) if abs(y[i]-y0)>.25);return e,f
for n,cl,d,P in c3:
    e,f=bobine_de(P,RO3,1,[0,2],0,1);fil('cables_bras',cl,d,P[:e+1]);fil('cables_s3',cl,d,S3(P[f:]))
    for i,q in enumerate(tranches(P,e,f)):fil(f'cables_j3_{i}',cl,d,q)
for n,cl,d,P in C4:
    e,f=bobine_de(P,RO4,1,[0,2],np.array([-380,0]),1);fil('cables_bras',cl,d,P[:e+1]);fil('cables_avant_bras',cl,d,P[f:]+[380,0,0])
    for i,q in enumerate(tranches(P,e,f)):fil(f'cables_j4_{i}',cl,d,q+[380,0,0])
for n,cl,d,P,_ in AX:
    if n=='j5':
        e,f=bobine_de(P,_g['R5'],1,[0,2],0,1);fil('cables_avant_bras',cl,d,MI(P[:e+1])-[340,0,0]);fil('cables_poignet',cl,d,MI(P[f:]))
    else:
        e,f=bobine_de(P,_g['R6'],0,[1,2],0,1);fil('cables_poignet',cl,d,MI(P[:e+1]));fil('cables_main',cl,d,MI(P[f:]))
    for i,q in enumerate(tranches(P,e,f)):fil(f'cables_{n}_{i}',cl,d,MI(q))
for k,cl,d,P in CT:fil('cables_avant_bras' if 'avant' in k else 'cables_bras',cl,d,P+([380,0,0] if 'avant' in k else [0,0,0]))
F=json.load(open(FR));TY=dict(U='usb',P='puissance',B='bus')
for x in F:
    if x['body']!='s3':continue
    P=np.array(x['pts'],float);L=len(P)>100
    if x['n']==15 or L and x['n'] in(1,2,3,4,5,6):continue
    if L and x['n']==7:P=P[P[:,0]<-150] if P[0,0]<P[-1,0] else P[P[:,0]<-150]   # sensors: this cable stops in S3
    fil('cables_s3',TY[x['n'] in(0,1,64) and 'U' or x['type']],2*x['r'],P)
for p,c_ in W.items():
    for cl,l in c_.items():stl(f'{p}_{cl}',trimesh.util.concatenate(l))
g=[q for q in lire34.L('cables_s3_gaine').split(only_watertight=False)];o=[]
for q in g:
    if q.volume<0:q.invert()
    q=trimesh.intersections.slice_mesh_plane(q,[-1,0,0],[-142,0,0],cap=False)
    if len(q.faces):o.append(q)
stl('cables_s3_gaine',trimesh.util.concatenate(o))
pickle.dump(dict(HX=HX,HZ=HZ,W={k:list(v_) for k,v_ in W.items()},vol={f.name[:-8]:0 for f in O.glob('*.stl.txt')}),open('model.pkl','wb'))
print(len(list(O.glob('*'))),'fichiers',sum(f.stat().st_size for f in O.glob('*'))/1e6,'Mo');print({k:list(v_) for k,v_ in W.items()})
