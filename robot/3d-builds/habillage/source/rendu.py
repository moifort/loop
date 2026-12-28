"""usage: rendu.py <porcelaine|givre|nid> <duo|gros|...> <out.png> [samples] [scale]"""
import sys, scene as s
from scene import *
skin,vue,out=sys.argv[1:4];n=int(sys.argv[4]) if len(sys.argv)>4 else 24;ech=float(sys.argv[5]) if len(sys.argv)>5 else 1
C=np.load(f"{H}/{'nid' if skin=='nid' else 'lisse'}.npz",allow_pickle=False)
vide();MT.clear()
def noeud(m,t):return next(x for x in m.node_tree.nodes if x.type==t)
def biseau(m,r=.0009):
    b=m.node_tree.nodes.new('ShaderNodeBevel');b.samples=4;b.inputs[0].default_value=r;m.node_tree.links.new(b.outputs[0],noeud(m,'BSDF_PRINCIPLED').inputs['Normal'])
def laiteux(m):
    t=m.node_tree;p=noeud(m,'BSDF_PRINCIPLED');o=noeud(m,'OUTPUT_MATERIAL');tr=t.nodes.new('ShaderNodeBsdfTranslucent');di=t.nodes.new('ShaderNodeBsdfDiffuse');a=t.nodes.new('ShaderNodeMixShader');b=t.nodes.new('ShaderNodeMixShader');tr.inputs[0].default_value=di.inputs[0].default_value=(.93,.93,.94,1)
    a.inputs[0].default_value=.45;t.links.new(tr.outputs[0],a.inputs[1]);t.links.new(di.outputs[0],a.inputs[2]);b.inputs[0].default_value=.34;t.links.new(p.outputs[0],b.inputs[1]);t.links.new(a.outputs[0],b.inputs[2]);t.links.new(b.outputs[0],o.inputs[0])
def matiere(mt,link):
    if mt=='ruban':return mat('ruban','#ff7e00',.6,Emission_Color=lin('#ff7600'),Emission_Strength=.3)
    if mt=='coeur':return mat('coeur','#ffffff',.9,Emission_Color=lin('#ffffff'),Emission_Strength=.06)
    if mt=='ombre':return mat('ombre','#8b8e95',.8)
    if mt=='fond':return mat('fond','#dcdcda',.9)
    if mt in('fente','filet'):return mat('fente','#ff6420',.4)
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
GARDE=('lidar','arret_urgence')+(() if skin=='givre' else ('roue','essieu_roue'))
MAIN=('poignet','paume','doigt')
def cache(b):
    l=L[b['l']]['n'];f=b['f']
    if f in GARDE:return False
    if l in MAIN:return f.startswith(('cables','visserie','capot')) 
    if l.startswith(('cables_j3','cables_j4','cables_j5','cables_j6')) or l in('bras','avant_bras'):return True
    if skin in('porcelaine','givre'):return True
    if f in('tiroir_gemini','camera_scene','equerre_pied','axes_pied','faisceau_usb','faisceau_s','prise_charge','support_avant_gauche','vis_s1','vis_s2','vis_s3') or f=='s1_4' and skin=='givre':return True
    if skin=='givre':return f.startswith(('s1_','s2_','s3_','couvercle','capot','moyeu','vis','support','cassette','palier','platine','berceau','chassis','plots','embase','tiroir'))
    return skin=='nid' and l=='chassis' and not f.startswith(('s1_','cable','borne','moteur','mecanisme','moyeu','couvercle'))
def teinte(b):
    if b['mat']==3:return '#ff5a14'
    if b['f']=='servo_main':return '#f3f2ef'
def pieces(q,M=np.eye(4)):
    W=pose(q);a=set(bpy.data.objects);robot(q,cache,teinte)
    for i in range(int(C['n'])):
        if str(C[f'm{i}']) in (('filet',) if skin=='givre' else ('ruban','coeur','ombre')):continue
        l=str(C[f'l{i}']);k=NL[l];mt=str(C[f'm{i}']);o=objet(f'{mt}{i}',C[f'v{i}'],C[f'f{i}'],matiere(mt,l),W[k]@np.linalg.inv(W0[k]))
        if skin=='givre' and f'g{i}' in C.files:o.data.attributes.new('lueur','FLOAT','POINT').data.foreach_set('value',C[f'g{i}'])
        o.data.shade_smooth();o.data.set_sharp_from_angle(angle=math.radians(28))
    for o in set(bpy.data.objects)-a:o.matrix_world=Matrix.Translation([x*.001 for x in M[:3,3]])@o.matrix_world
def dec(x):m=np.eye(4);m[0,3]=x;return m
HAUT=dict(REPOS,j3=66,j4=-100,j5=20)
if vue=='duo':pieces(PLI,dec(-620));pieces(HAUT,dec(400));cam=((-900,-4700,1350),(60,0,690),28,1536,1024)
elif vue=='gros':pieces(HAUT);cam=((-500,-1500,1250),(-95,0,1010),24,1536,1100)
elif vue=='pli':pieces(PLI);cam=((-900,-2600,900),(0,0,380),20,1200,1200)
elif vue=='epaule':pieces(HAUT);cam=((500,-1300,1500),(30,0,1190),20,1200,1000)
elif vue=='haut':pieces(HAUT);cam=((1500,-3600,1300),(130,0,690),24,1100,1300)
studio()
for x in s.S.world.node_tree.nodes:
    if x.type=='BACKGROUND':x.inputs[1].default_value=.36
for l in bpy.data.lights:l.energy*=.86
o,c,f,w,h=cam;camera(o,c,f,int(w*ech),int(h*ech));s.S.cycles.transparent_max_bounces=32;s.S.cycles.transmission_bounces=16;s.S.cycles.max_bounces=16;rend(out,n,(246,246,247))
