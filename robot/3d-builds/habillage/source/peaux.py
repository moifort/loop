"""Renders the skins of decor.py. usage: peaux.py <duo|gros|bas|rayon|quai> <4|8> <out-{}.png> [samples] [scale] [name,name...]
A skin: its shape, then a colour per material: '#hex[:roughness[:metal]]', '+' in front when it gives light."""
import sys
A=sys.argv[:];vue,b,out=A[1:4];n=int(A[4]) if len(A)>4 else 24;ech=float(A[5]) if len(A)>5 else 1.;NOMS=A[6].split(',') if len(A)>6 else None
uni=lambda c,choc,l='+#ffffff':dict(forme='uni',corps=c,choc=choc,lampe=l)
PEAUX={
'rien-blanc':dict(forme='verre',corps='#eef0f1',plaque1='#ffffff:.35',plaque2='#cfd2d6:.4',plaque3='#9da1a7:.45',glyphe='+#ffffff',rouge='#e01c1c',cuivre='#a9adb3:.3:1',vis='#d5d8dc:.25:1',creux='#4a4d52',cadre='#f7f7f7',fente='#33363a',cables='#c9ccd0',contour='#a5a9ae'),
'rien-noir':dict(forme='verre',corps='#17181a',plaque1='#2b2d30:.4',plaque2='#3a3d41:.45',plaque3='#5a5e64:.4',glyphe='+#ffffff',rouge='+#ff2020',cuivre='#8a8e94:.3:1',vis='#9a9ea4:.25:1',creux='#0b0b0c',cadre='#222427',fente='#0c0c0d',cables='#45484d',contour='#050505'),
'rien-points':dict(forme='matrice',corps='#141416',glyphe='+#ffffff',eteint='#55585e',rouge='+#ff2020',fente='#d8dadd',cables='#d8dadd'),
'deca-bleu':uni('#3a48cc','#3440b8'),'deca-citron':uni('#f6e03a','#e6cf26'),'deca-orange':uni('#ff7a2e','#ee6a20'),'deca-vert':uni('#1fa463','#199055'),'deca-lagon':uni('#25bfc9','#1babb5'),'deca-lilas':uni('#b79cf2','#a588e6'),
'pro-gilet':dict(forme='gilet',corps='#dcf51a',lisere='#ff7a1a',reflet='#eef1f4:.28:.75',fente='#2a2c2f',cables='#2a2c2f',joint='#2a2c2f'),
'pro-raye':dict(forme='raye',corps='#d9dcde',jaune='#ffc400',noir='#1b1c1e',fente='#1b1c1e',cables='#1b1c1e',bras='#d9dcde',joint='#1b1c1e'),
'pro-machine':dict(forme='machine',corps='#ff6a13',base='#3b3e42',marque='#ffffff',noir='#24262a',joint='#3b3e42',fente='#24262a',cables='#24262a',main='#3b3e42'),
'pro-rack':dict(forme='rack',corps='#1f57b5',bras='#ff7418',main='#ff7418',creux='#0c2450',joint='#1f57b5',fente='#ff7418',cables='#ff7418'),
'pro-flotte':dict(forme='flotte',corps='#f6f7f7',marque='#17181a',bande='#17b26a',fente='#17b26a',cables='#17b26a'),
'pro-nuit':dict(forme='nuit',corps='#17191d',lampe='+#0f45ff',reflet='#e9edf2:.3:.8',fente='+#0f45ff',cables='#0f45ff',nuit=1),
}
H_=__file__.rsplit('/',1)[0] if '/' in __file__ else '.'
BASE={'4':'roues','8':'bloc'}[b];F={}
for k in NOMS or PEAUX:F.setdefault(PEAUX[k]['forme'],[]).append(k)
from lieux import pose_lieu
PRISE=dict(rayon=60,quai=60)
src=open(H_+'/rendu.py').read();src=src[:src.index('def dec(x)')]
def lis(c):
    e=c[0]=='+';c=c.lstrip('+').split(':');return c[0],float(c[1]) if len(c)>1 else .45,float(c[2]) if len(c)>2 else 0.,e
for forme,L_ in F.items():
  for nom in L_:
    q=PEAUX[nom];sys.argv=['rendu.py','lisse',vue,out,str(n),str(ech),f'{forme}-{BASE}.npz'];exec(compile(src,'rendu.py','exec'));JUPE=False
    CO=q['corps'];MATS={'peau':CO,'cadre':CO,'joint':CO,'base':q.get('base',CO),'pied':q.get('base',CO),'dessous':'#232529','fente':CO,**q}
    def matiere(mt,link):
        k='verre' if mt=='verre' else 'bande' if forme=='flotte' and link=='s2_1' and mt=='peau' else ('bras' if mt=='peau' and link in('bras','avant_bras') and 'bras' in q else mt);nm='p_'+k
        if nm in MT and MT[nm].name in bpy.data.materials:return MT[nm]
        if k=='verre':
            m=mat(nm,'#ffffff');t=m.node_tree;o=noeud(m,'OUTPUT_MATERIAL');tr=t.nodes.new('ShaderNodeBsdfTransparent');gl=t.nodes.new('ShaderNodeBsdfGlossy');mx=t.nodes.new('ShaderNodeMixShader');fr=t.nodes.new('ShaderNodeFresnel')   # a clear sheet that only reflects: no bending, no dark inside
            tr.inputs[0].default_value=lin(q.get('teinte','#ffffff'));gl.inputs['Roughness'].default_value=.05;fr.inputs[0].default_value=1.45
            ge=t.nodes.new('ShaderNodeNewGeometry');lp=t.nodes.new('ShaderNodeLightPath');mu=t.nodes.new('ShaderNodeMath');mu.operation='SUBTRACT';mu.use_clamp=True;ad=t.nodes.new('ShaderNodeMath');ad.operation='ADD'
            t.links.new(ge.outputs['Backfacing'],ad.inputs[0]);t.links.new(lp.outputs['Is Shadow Ray'],ad.inputs[1]);t.links.new(fr.outputs[0],mu.inputs[0]);t.links.new(ad.outputs[0],mu.inputs[1]);t.links.new(mu.outputs[0],mx.inputs[0])   # nothing reflects from the inside, nothing stops the light
            t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(gl.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
        c,ru,me,e=lis(MATS[k]);m=mat(nm,c,ru,me)
        if e:i=noeud(m,'BSDF_PRINCIPLED').inputs;i['Emission Color'].default_value=lin(c);i['Emission Strength'].default_value=(2.4 if q.get('nuit') else 1.5)
        elif k in('peau','bras','joint','base','pied'):biseau(m)
        return m
    def teinte(b_):
        if b_['mat']==3:return q.get('cables',CO)
        if b_['f'] in('arret_urgence','lidar'):return None
        if L[b_['l']]['n'] in MAIN and b_['c'] in('#f3f2ef','#c6cad0','#c4c8ce') :return q.get('main',q.get('bras',CO))
        if b_['c'] in('#f3f2ef','#c6cad0'):return CO
    def dec(x):m=np.eye(4);m[0,3]=x;return m
    HAUT=dict(REPOS,j3=66,j4=-100,j5=20)
    if vue=='duo':pieces(PLI,dec(-620));pieces(HAUT,dec(400));cam=((-900,-4700,1350),(60,0,690),28,1536,1024)
    elif vue=='gros':pieces(HAUT);cam=((-500,-1500,1250),(-95,0,1010),24,1536,1100)
    elif vue=='bas':pieces(HAUT);cam=((-700,-2300,700),(60,0,340),21,1500,1000)
    elif vue in('rayon','quai'):pieces(dict(HAUT,j7=PRISE[vue]));cam=((-1800,-4200,1250),(110,0,640),31,1536,1024)
    studio();R=s.S.render
    for x in s.S.world.node_tree.nodes:
        if x.type=='BACKGROUND':x.inputs[1].default_value=.36
    for l in bpy.data.lights:l.energy*=.86
    if vue in('rayon','quai'):                                                               # a real floor and a place around
        pose_lieu(vue,s,mat,CO);R.film_transparent=False;o=bpy.data.objects['sol'];o.is_shadow_catcher=False;i=noeud(MT['sol'],'BSDF_PRINCIPLED').inputs;i['Base Color'].default_value=lin('#e9e9e8' if vue=='rayon' else '#c9cbcc');i['Roughness'].default_value=.28 if vue=='rayon' else .45
        for x in s.S.world.node_tree.nodes:
            if x.type=='BACKGROUND':x.inputs[1].default_value=.4
        for l in bpy.data.lights:l.energy*=.62
        for x in(-3,0,3):
            l=bpy.data.lights.new('plafond','AREA');l.energy=48;l.size=.5;l.shape='RECTANGLE';l.size_y=2.4;o=bpy.data.objects.new('plafond',l);s.S.collection.objects.link(o);o.location=(x,-.7,4.6)
    if q.get('nuit'):                                                                        # the dark room of the cyberpunk ones, in blue
        R.film_transparent=False;o=bpy.data.objects['sol'];o.is_shadow_catcher=False;i=noeud(MT['sol'],'BSDF_PRINCIPLED').inputs;i['Base Color'].default_value=lin('#07080b');i['Roughness'].default_value=.3
        for x in s.S.world.node_tree.nodes:
            if x.type=='BACKGROUND':x.inputs[0].default_value=lin('#0d0e14');x.inputs[1].default_value=.3
        for pos,en,c in(((-3.2,2.6,1.6),300,'#9fb8ff'),((3.4,2.2,1.9),300,'#0f45ff')):
            l=bpy.data.lights.new('neon','AREA');l.energy=en;l.size=1.2;l.color=lin(c)[:3];o=bpy.data.objects.new('neon',l);s.S.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector((0,0,.7))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    o,c,f,w,h=cam;camera(o,c,f,int(w*ech),int(h*ech));y=s.S.cycles;y.transparent_max_bounces=32;y.transmission_bounces=16;y.max_bounces=16;y.caustics_refractive=False
    rend(out.format(nom),n,(246,246,247));print('fait',nom,b,flush=True)
