"""usage: rendu.py <porcelaine|lisse|givre|nid|faisceau|brin|degrade|noyer> <duo|gros|...> <out.png> [samples] [scale] [shape.npz] [name:#hex,name:#slot[/#plates[/#body]][/#wall]][:m][:e][:n]...] [x0,y0,x1,y1]
with a list of accents, the slots and the cables take each colour in turn and <out.png> holds a {}"""
import sys, scene as s
from scene import *
skin,vue,out=sys.argv[1:4];n=int(sys.argv[4]) if len(sys.argv)>4 else 24;ech=float(sys.argv[5]) if len(sys.argv)>5 else 1
C=np.load(sys.argv[6] if len(sys.argv)>6 else f"{H}/{'nid' if skin=='nid' else 'lisse'}.npz",allow_pickle=False)
vide();MT.clear()
def noeud(m,t):return next(x for x in m.node_tree.nodes if x.type==t)
def biseau(m,r=.0009):
    b=m.node_tree.nodes.new('ShaderNodeBevel');b.samples=4;b.inputs[0].default_value=r;m.node_tree.links.new(b.outputs[0],noeud(m,'BSDF_PRINCIPLED').inputs['Normal'])
def laiteux(m):
    t=m.node_tree;p=noeud(m,'BSDF_PRINCIPLED');o=noeud(m,'OUTPUT_MATERIAL');tr=t.nodes.new('ShaderNodeBsdfTranslucent');di=t.nodes.new('ShaderNodeBsdfDiffuse');a=t.nodes.new('ShaderNodeMixShader');b=t.nodes.new('ShaderNodeMixShader');tr.inputs[0].default_value=di.inputs[0].default_value=(.93,.93,.94,1)
    a.inputs[0].default_value=.45;t.links.new(tr.outputs[0],a.inputs[1]);t.links.new(di.outputs[0],a.inputs[2]);b.inputs[0].default_value=.34;t.links.new(p.outputs[0],b.inputs[1]);t.links.new(a.outputs[0],b.inputs[2]);t.links.new(b.outputs[0],o.inputs[0])
def chemin(v,link,mt):
    """how far along the robot each point sits, 0 at the base, 1 at the wrist"""
    x,z=v[:,0],v[:,2];R=.261;D=.58
    if mt=='base':return np.zeros(len(v))
    if link=='chassis':a=np.degrees(np.arctan2(z-462,x));l=np.where(z<250,np.clip((z-120)/130,0,1)*.1,R*np.radians(np.clip(a,-44,91)+44)+.1);return np.clip(l,0,9)/2.2
    if link in('s2_1','s3_1'):
        a=np.degrees(np.arctan2(z-984,x))%360;return (.1+R*np.radians(134)+R*np.radians(np.clip(270-a,-1,182)))/2.2
    L0=.1+R*np.radians(134+180)
    if link=='bras':return (L0+np.hypot(x,z-1245)/1000)/2.2
    if link=='avant_bras':return (L0+.38+np.hypot(x-190,z-915.9)/1000)/2.2
    return np.ones(len(v))
def matiere(mt,link):
    if skin=='noyer':return mat('bois','#7a4a2c',.5) if mt=='peau' and link in('bras','avant_bras') else mat('noir','#1d1d1f',.6)
    if skin=='degrade' and mt=='fente':return mat('blanc','#f6f4f0',.5)
    if skin=='degrade':
        k='degrade';neuf=k not in MT or MT[k].name not in bpy.data.materials;m=mat(k,'#ffffff',.4)
        if neuf:
            t=m.node_tree;p=noeud(m,'BSDF_PRINCIPLED');at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='u';rp=t.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=.05;e[0].color=lin('#f4f2ee');e[1].position=.86;e[1].color=lin('#ff5a1f')
            for q,c in((.22,'#f8e3d3'),(.42,'#fcc19b'),(.64,'#ff8c50')):x=e.new(q);x.color=lin(c)
            t.links.new(at.outputs['Fac'],rp.inputs[0]);t.links.new(rp.outputs[0],p.inputs['Base Color'])
        return m
    if mt=='ruban':return mat('ruban','#ff7e00',.6,Emission_Color=lin('#ff7600'),Emission_Strength=.3)
    if mt=='coeur':return mat('coeur','#ffffff',.9,Emission_Color=lin('#ffffff'),Emission_Strength=.06)
    if mt=='ombre':return mat('ombre','#8b8e95',.8)
    if mt=='fond':return mat('fond','#dcdcda',.9)
    if mt in('fente','filet'):return mat('fente','#ff6420',.4)
    if mt=='dessous':return mat('dessous','#232529',.8)
    if mt=='mur':return mat('mur','#f3f2ef',.6)
    if mt=='tole':return mat('tole','#f4f3f0',.36)
    if skin=='givre' and mt in('base','peau','pied'):
        k='givre';neuf=k not in MT or MT[k].name not in bpy.data.materials;m=mat(k,'#ffffff',.42,Transmission_Weight=.18,IOR=1.35,Coat_Weight=.25,Coat_Roughness=.35)
        if neuf:
            t=m.node_tree;p=noeud(m,'BSDF_PRINCIPLED');at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='lueur';rp=t.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].color=lin('#f3f1ee');e[1].color=lin('#ff6a1e');e[1].position=1.
            for q,c in((.12,'#f8e6da'),(.35,'#fcc8a6'),(.65,'#ff9a5c')):x=e.new(q);x.color=lin(c)
            rp.color_ramp.interpolation='B_SPLINE' if 'B_SPLINE' in [i.identifier for i in rp.color_ramp.bl_rna.properties['interpolation'].enum_items] else 'LINEAR'
            t.links.new(at.outputs['Fac'],rp.inputs[0]);t.links.new(rp.outputs[0],p.inputs['Base Color']);t.links.new(rp.outputs[0],p.inputs['Emission Color']);mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=.22;t.links.new(at.outputs['Fac'],mu.inputs[0]);t.links.new(mu.outputs[0],p.inputs['Emission Strength'])
        return m
    k='peau';neuf=k not in MT or MT[k].name not in bpy.data.materials;m=mat(k,'#f3f2ef',.42)
    if neuf:biseau(m)
    return m
W0=pose(REPOS)
JUPE='jupe' in ''.join(sys.argv[6:7])
SOCLE=str(C['socle']) if 'socle' in C.files else '';ROUES=SOCLE=='roues'
GARDE=('lidar','arret_urgence')+(() if skin=='givre' or JUPE or ROUES else ('roue','essieu_roue'))
MAIN=('poignet','paume','doigt')
def cache(b):
    l=L[b['l']]['n'];f=b['f']
    if skin=='faisceau':return b['mat']!=3 or f=='cables_main'
    if f in GARDE:return False
    if SOCLE in('roues','bloc') and l=='chassis' and f.startswith(('faisceau','cable_','borne')):return True   # the closed base hides them
    if (JUPE or ROUES) and f in('roue','essieu_roue'):return True
    if l in MAIN:return f.startswith(('cables','visserie','capot')) 
    if l.startswith(('cables_j3','cables_j4','cables_j5','cables_j6')) or l in('bras','avant_bras'):return True
    if skin in('porcelaine','lisse','givre','degrade','noyer'):return True
    if f in('tiroir_gemini','camera_scene','equerre_pied','axes_pied','faisceau_usb','faisceau_s','prise_charge','support_avant_gauche','vis_s1','vis_s2','vis_s3') or f=='s1_4' and skin=='givre':return True
    if skin=='givre':return f.startswith(('s1_','s2_','s3_','couvercle','capot','moyeu','vis','support','cassette','palier','platine','berceau','chassis','plots','embase','tiroir'))
    return skin=='nid' and l=='chassis' and not f.startswith(('s1_','cable','borne','moteur','mecanisme','moyeu','couvercle'))
def teinte(b):
    if b['mat']==3:return '#ff5a14'
    if skin=='degrade' and L[b['l']]['n'] in MAIN and b['mat']!=1 and b['c'] in('#f3f2ef','#c4c8ce','#c6cad0'):return '#ff5a1f'
    if skin=='degrade' and b['c']=='#f3f2ef' and L[b['l']]['n'] in MAIN:return '#ff5a1f'
    if skin=='noyer' and L[b['l']]['n'] in MAIN:return '#1d1d1f'
    if b['f']=='servo_main':return '#ff5a1f' if skin=='degrade' else '#f3f2ef'
def tuyau(p,r=8.5,n=16):
    """round tube along a smooth line of points"""
    p=np.asarray(p,float);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];y=np.array([0,1.,0]);u=np.linspace(0,2*np.pi,n,endpoint=False)
    V=np.vstack([c+r*(np.cos(u)[:,None]*np.cross(y,d)/np.linalg.norm(np.cross(y,d))+np.sin(u)[:,None]*y) for c,d in zip(p,t)]);F=[]
    for i in range(len(p)-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;F+=[(a,b,a+n),(b,b+n,a+n)]
    return V,np.array(F)
def lisser(P,n=160):
    """Catmull-Rom through a few points"""
    P=np.asarray(P,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n//(len(P)-3),endpoint=False):o.append(.5*(2*P[i]+(P[i+1]-P[i-1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t*t+(3*P[i]-P[i-1]-3*P[i+1]+P[i+2])*t**3))
    return np.array(o+[P[-2]])
def brins():
    """one clean strand, from the base to the hand, on the way of the real cables"""
    a=lambda c,t0,t1,n=70:np.array([[261*np.cos(t),0,c+261*np.sin(t)] for t in np.radians(np.linspace(t0,t1,n))])
    d=lambda A,B:np.linspace([A[0],0,A[1]],[B[0],0,B[1]],40)
    bas=lisser([(-228,0,84),(-120,0,80),(0,0,80),(90,0,86),(134,0,118),(152,0,178),(182,0,254),(226,0,331.5)]);J3,J4,J5=(0,1245),(190,915.9),(360,1210.4)
    return [('chassis',np.vstack([bas,a(462,-29,91)])),('s2_1',a(984,-181,-89)),('s3_1',a(984,89.5,181)),('bras',d(J3,J4)),('avant_bras',d(J4,J5))]
def pieces(q,M=np.eye(4)):
    W=pose(q);a=set(bpy.data.objects)
    if skin=='brin':
        for l,p in brins():v,f=tuyau(p);k=NL[l];objet('brin',v,f,mat('brin','#ff5a1f',.5),W[k]@np.linalg.inv(W0[k]))
    else:robot(q,cache,teinte)
    for i in range(int(C['n']) if skin not in('faisceau','brin') else 0):
        if str(C[f'm{i}']) in (('filet',) if skin in('givre','lisse','degrade','noyer') else ('ruban','coeur','ombre')):continue
        l=str(C[f'l{i}']);k=NL[l];mt=str(C[f'm{i}']);o=objet(f'{mt}{i}',C[f'v{i}'],C[f'f{i}'],matiere(mt,l),W[k]@np.linalg.inv(W0[k]))
        if skin=='givre' and f'g{i}' in C.files:o.data.attributes.new('lueur','FLOAT','POINT').data.foreach_set('value',C[f'g{i}'])
        if skin=='degrade':o.data.attributes.new('u','FLOAT','POINT').data.foreach_set('value',chemin(C[f'v{i}'],l,mt).astype(np.float32))
        o.data.shade_smooth();o.data.set_sharp_from_angle(angle=math.radians(28))
    for o in set(bpy.data.objects)-a:o.matrix_world=Matrix.Translation([x*.001 for x in M[:3,3]])@o.matrix_world
def dec(x):m=np.eye(4);m[0,3]=x;return m
HAUT=dict(REPOS,j3=66,j4=-100,j5=20)
if vue=='duo':pieces(PLI,dec(-620));pieces(HAUT,dec(400));cam=((-900,-4700,1350),(60,0,690),28,1536,1024)
elif vue=='gros':pieces(HAUT);cam=((-500,-1500,1250),(-95,0,1010),24,1536,1100)
elif vue=='pli':pieces(PLI);cam=((-900,-2600,900),(0,0,380),20,1200,1200)
elif vue=='epaule':pieces(HAUT);cam=((500,-1300,1500),(30,0,1190),20,1200,1000)
elif vue=='socle':pieces(HAUT);cam=((-900,-1900,620),(20,0,150),24,1500,900)
elif vue=='haut':pieces(HAUT);cam=((1500,-3600,1300),(130,0,690),24,1100,1300)
studio()
for x in s.S.world.node_tree.nodes:
    if x.type=='BACKGROUND':x.inputs[1].default_value=.36
for l in bpy.data.lights:l.energy*=.86
o,c,f,w,h=cam;camera(o,c,f,int(w*ech),int(h*ech));s.S.cycles.transparent_max_bounces=32;s.S.cycles.transmission_bounces=16;s.S.cycles.max_bounces=16
def accent(h,metal=False):
    """slots, cables and their plugs: nothing else carries the accent"""
    for k in('fente','r3#ff5a14','r0#ff5a1f'):
        if k not in MT:continue
        p=noeud(MT[k],'BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=lin(h);p.inputs['Metallic'].default_value=1. if metal else 0.;p.inputs['Roughness'].default_value=.3 if metal else .4
if len(sys.argv)>7:
    if len(sys.argv)>8:   # only one part of the picture, x0 y0 x1 y1 from 0 to 1, y down
        a,b,d,e=map(float,sys.argv[8].split(','));r=s.S.render;r.use_border=r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=a,d,1-e,1-b
    for x in sys.argv[7].split(','):
        k,h,*m=x.split(':');h,*pc=h.split('/');accent(h,'m' in m)
        for c,ks in zip(pc+pc[1:2]*(len(pc)==2),(('tole',),['peau','r0#c6cad0']+[k for k in MT if k.endswith('#f3f2ef')],('mur',))):   # then the plates, the body, and the wall behind the plates
            for q in ks:
                if c and q in MT:noeud(MT[q],'BSDF_PRINCIPLED').inputs['Base Color'].default_value=lin(c)
        for q in('fente','mur'):                                                # e: lit from inside
            if q in MT:i=noeud(MT[q],'BSDF_PRINCIPLED').inputs;i['Emission Color'].default_value=i['Base Color'].default_value;i['Emission Strength'].default_value=2.2 if 'e' in m else 0.
        if 'e' in m and 'dessous' in MT:                                          # and a glow on the floor, under the base
            i=noeud(MT['dessous'],'BSDF_PRINCIPLED').inputs;i['Base Color'].default_value=i['Emission Color'].default_value=lin(pc[2] if len(pc)>2 else h);i['Emission Strength'].default_value=3.
        if 'n' in m and not s.S.get('nuit'):                                    # n: dark room, floor that mirrors
            s.S['nuit']=1;s.S.render.film_transparent=False;o=bpy.data.objects['sol'];o.is_shadow_catcher=False;i=noeud(MT['sol'],'BSDF_PRINCIPLED').inputs;i['Base Color'].default_value=lin('#07080b');i['Roughness'].default_value=.3
            for x in s.S.world.node_tree.nodes:
                if x.type=='BACKGROUND':x.inputs[0].default_value=lin('#0d0e14');x.inputs[1].default_value=.22
            for l in bpy.data.lights:l.energy*=.8
            for pos,en in(((-3.2,2.6,1.6),420),((3.4,2.2,1.9),420)):               # two coloured lights from behind draw the edges
                l=bpy.data.lights.new('neon','AREA');l.energy=en;l.size=1.2;o=bpy.data.objects.new('neon',l);s.S.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector((0,0,.7))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        for l,c in zip([l for l in bpy.data.lights if l.name.startswith('neon')],(h,pc[2] if len(pc)>2 else h)):l.color=lin(c)[:3]
        rend(out.format(k),n,(246,246,247))
else:rend(out,n,(246,246,247))
