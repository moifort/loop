"""Part files, assembly and tabs of the shared model, edited from the live copy."""
import re,json,pickle
from pathlib import Path
R=Path('artifact-files/90e661d6-efe9-4559-8cee-1a3f0a9eacae/project');O=Path('pub/project');Z=pickle.load(open('model.pkl','rb'));HX,HZ=Z['HX'],Z['HZ']
MS=json.load(open('masses.json')) if Path('masses.json').exists() else {}
OF='  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'
def part(f,titre,mat,made,col,imp,masse,note,dens=None,frames=''):
    imp=imp if isinstance(imp,list) else [('corps',imp,col)]
    if len(imp)>1 and masse:
        import base64,struct,numpy as np
        V=0
        for _,b,_ in imp:
            r=base64.b64decode((O/f'{b}.stl.txt').read_text());n=struct.unpack('<I',r[80:84])[0];q=np.frombuffer(r[84:],dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),count=n)['v'].astype(float);V+=abs(np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum()/6)
        dens=f'{masse/V:.6f}';note+=f'. {masse} g';masse=None
    t=f'partdown 2\npart "{titre}" {{\n  material "{mat}"'+(f' (density: {dens} g/mm3)' if dens else '')+f'\n  {made}\n  color "{col}"\n  // {note}\n'
    if masse is not None:t+=f'  mass {masse} g\n'
    t+='\n'+''.join(f'  {a} = import("{b}.stl")\n' for a,b,_ in imp)+(''.join(f'  color {a} "{c}"\n' for a,_,c in imp) if len(imp)>1 else '')
    (O/f'{f}.part.txt').write_text(t+'\n'+OF+frames+'}\n')
def retouche(f,subs):
    t=(R/f'{f}.part.txt').read_text()
    for a,b in subs:
        n=re.subn(a,b,t);assert n[1]>=1,(f,a);t=n[0]
    (O/f'{f}.part.txt').write_text(t)
def poids(n,defaut):return MS.get(n,defaut)
def masse(f,m,suite=[]):
    src='Bambu Studio, PETG HF' if f in MS else 'Masse estimée au volume, à repasser au trancheur'
    retouche(f,[(r'  // (Bambu|part des)[^\n]*\n',f'  // {src}{", "+MS[f+"_r"] if f in MS else ""}\n'),(r'  mass [\d.]+ g',f'  mass {poids(f,m)} g')]+suite)
GRIS,BL,OR_,AC='#8f969e','#d8d3c6','#e07b2a','#7b828a'
masse('s3_2',200);masse('bras',136);masse('bras_2',131);masse('avant_bras',84);masse('avant_bras_2',84);masse('poignet',36)
j7=(r'frame j7 = place\(origin: \[[^\]]*\]',f'frame j7 = place(origin: [{-HX}, 0, {HZ}]')
masse('paume',41,[j7]);masse('doigt',8,[j7])
retouche('camera_prise',[(r'part "[^"]*"','part "Caméra de prise, module USB 32 × 32 mm"'),(r'// Forme[^\n]*','// Module UVC 32 × 32 mm, le même que LeRobot : carte, objectif et prise USB')])
P_='made by print(walls: 4, infill: 25)'
part('capot_j3','Capot du tambour J3','PETG','made by print(walls: 4, infill: 100)',OR_,'capot_j3',poids('capot_j3',12.6),'Ferme le tambour, porte le roulement 16 × 24 × 5 et l’ergot de butée. Trois M3 fraisées')
part('embase_j3','Embase du pivot J3','6061-T6','made by machine',GRIS,'embase_j3',8.7,'Vissée au bras par quatre M3 fraisées, reçoit le pivot')
part('pivot_j3','Pivot et roue de verrou J3','7075-T6','made by machine',GRIS,'pivot_j3',19.5,'Arbre Ø 16, 24 encoches et gorge des butées. En métal : 12 N·m passent par les encoches')
part('roulement_j3','Roulement J3, 16 × 24 × 5','Steel','bought','#70777f','roulement_j3',7,'Masse estimée')
part('verrou_j3','Verrou de J3','Steel','made by machine','#c0392b',[('doigt','verrou_j3_doigt','#c0392b'),('ressort','verrou_j3_ressort',GRIS)],11,'Doigt d’acier d’une pièce, bec de 3 mm, poussé par un ressort. Le téton sort de la joue pour le reculer à la main')
part('couvercle_s3','Couvercle du canal de S3','PETG',P_,OR_,'couvercle_s3',2.2,'Se pose par l’intérieur de la fourche, deux M2')
part('couvercles_bras','Couvercles du canal du bras','PETG',P_,OR_,'couvercles_bras',9,'Une languette et une M2 chacun')
part('couvercles_avant_bras','Couvercles du canal de l’avant-bras','PETG',P_,OR_,'couvercles_avant_bras',6.9,'Une languette et une M2 chacun')
part('capot_j4','Capot du tambour J4','PETG',P_,OR_,'capot_j4',poids('capot_j4',9),'Moyeu de l’enroulement, deux M3 dans le palonnier')
part('capot_j5','Capot du tambour J5','PETG',P_,OR_,'capot_j5',poids('capot_j5',9),'Moyeu de l’enroulement, deux M3 dans le palonnier')
part('tiroir_camera','Tiroir de la caméra','PETG',P_,OR_,'tiroir_camera',poids('tiroir_camera',10),'Se retire par le côté, languette à lever de 1 mm')
part('servo_main','Servo ST-3215-C018, cotes du fabricant','ABS','bought','#5d636b','servo_main',55,'Axe à 10,2 mm du bout du carter. Masse de la nomenclature')
for k,t,m in(('tambours_bras','Vis du tambour J3 et des couvercles, côté bras',7.5),('tambours_s3','Vis du capot J3 et du couvercle, côté S3',2.2),('tambours_avant_bras','Vis du capot J4 et des couvercles',1.4)):
    part(f'vis_{k}',t,'304 stainless','bought',AC,f'vis_{k}',m,'M3 et M2, masse estimée')
for k,t,m in(('poignet','Palonnier et vis du poignet',9),('paume','Palonnier et vis de la paume',7),('doigt','Palonniers et vis du doigt',10)):
    part(f'visserie_{k}',t,'304 stainless','bought',AC,[('vis',f'vis_{k}',AC),('palonnier',f'palonnier_{k}','#b9bec4')],m,'Masse estimée')
# ---- wires
CC=dict(usb='#2b2f36',puissance='#c8443a',bus='#2f9e6b')
def cables(f,titre,note,axe=None,extra=''):
    t=f'partdown 2\npart "{titre}" {{\n  // Masse déjà comptée dans les sections du plan : densité presque nulle\n  material "Câble silicone" (density: 0.000001 g/mm3)\n  bought\n  designation ""\n  color "#33363b"\n\n  // {note}\n'
    for c in Z['W'][f]:t+=f'  {c} = import("{f}_{c}.stl")\n'
    t+=extra+''.join(f'  color {c} "{CC[c]}"\n' for c in Z['W'][f])+('  color gaine "#1b1d21"\n' if extra else '')+'\n'+OF
    if axe:t+=f'  frame axe = place(origin: [0, 0, 0], z: [{axe}], x: [{"0, 1, 0" if axe=="1, 0, 0" else "1, 0, 0"}])\n'
    (O/f'{f}.part.txt').write_text(t+'}\n')
cables('cables_s3','Câbles de S3','USB de la main, une paire de puissance pour J3 à J7, une paire de données. Le câble des capteurs s’arrête dans S3',extra='  // Gaine tressée ouverte Ø 12\n  gaine = import("cables_s3_gaine.stl")\n')
cables('cables_bras','Câbles du bras','Cinq fils à plat dans le canal, prises de J3 et J4');cables('cables_avant_bras','Câbles de l’avant-bras','Cinq fils à plat dans le canal, prise de J5')
cables('cables_poignet','Câbles du poignet','Du tambour J5 au tambour J6');cables('cables_main','Câbles de la pince','Vers la caméra et J7')
for j in(3,4,5,6):
    for i in range(6):cables(f'cables_j{j}_{i}',f'Enroulement de J{j}, tranche {i}','Spirale dans le tambour fermé, découpée pour suivre l’articulation','1, 0, 0' if j==6 else '0, 1, 0')
# ---- assembly
A=(R/'main.asm.txt').read_text();L=A.split('\n')
morts=['couronne_j3']+[f'cables_j3_{i}' for i in range(6,11)]
L=[l for l in L if not any(re.search(rf'\b{m}\b',l) for m in morts) and not re.match(r'  joint suit_j[3-6]_',l)]
def apres(motif,neuf):
    i=[k for k,l in enumerate(L) if motif in l];assert len(i)==1,(motif,len(i));L[i[0]+1:i[0]+1]=neuf
def rempl(motif,a,b):
    i=[k for k,l in enumerate(L) if motif in l];assert len(i)==1,(motif,len(i));assert a in L[i[0]],(motif,a);L[i[0]]=L[i[0]].replace(a,b)
NEUF=dict(s3_1=['capot_j3','roulement_j3','verrou_j3','couvercle_s3','vis_tambours_s3'],bras=['embase_j3','pivot_j3','couvercles_bras','vis_tambours_bras'],avant_bras=['capot_j4','couvercles_avant_bras','vis_tambours_avant_bras'],poignet=['capot_j5','visserie_poignet'],paume=['tiroir_camera','visserie_paume'],doigt=['visserie_doigt'])
AU=dict(s3_1='mecanisme_j3',bras='vis_bras',avant_bras='vis_avant_bras',poignet='poignet',paume='camera_prise',doigt='doigt')
for b,l in NEUF.items():
    apres(f'use {AU[b]} = ',[f'  use {n} = part("{n}.part")' for n in l])
    apres(f'joint pose_{AU[b]} = ' if b not in('poignet','doigt') else f'joint {"j5" if b=="poignet" else "j7"} = ',[f'  joint pose_{n} = fixed({b}.o, {n}.o, same_way: true)' for n in l])
for m in('j5','j6','j7'):rempl(f'use moteur_{m} = ','servo_st3215.part','servo_main.part')
rempl('joint pose_moteur_j7','[-93.5, 0, 15.5]',f'[{-HX}, 0, {HZ}]')
i=[k for k,l in enumerate(L) if 'joint suit_j2_75' in l][0];S=[]
for j,base,at in((3,'s3_1.j3',60),(4,'bras.j4',-120),(5,'avant_bras.j5',0),(6,'poignet.j6',0)):
    for k in range(6):
        r=(k+.5)/6;r=1-r if j==3 else r
        S.append(f'  joint suit_j{j}_{k} = revolute({base}, cables_j{j}_{k}.axe, same_way: true, follows: j{j}, ratio: {r:.4f}, at: {r*at:.3f} deg)'.replace('at: -0.000','at: 0').replace('at: 0.000','at: 0'))
L[i+1:i+1]=S;L=[l.replace('-126.35','-131') for l in L];(O/'main.asm.txt').write_text('\n'.join(L))
# ---- try it
t=(R/'try_it.tab.txt').read_text();j=json.loads(t);fx=j['design'];neufs=[n for l in NEUF.values() for n in l]
fl=[n for n in fx['flexible'] if n not in morts]+neufs+[f'cables_j{a}_{b}' for a in(3,4,5,6) for b in range(6)];fx['flexible']=list(dict.fromkeys(fl))
fx['standIns']={k:v for k,v in fx['standIns'].items() if k not in morts}|{n:[] for n in fx['flexible'] if n not in fx['standIns']}
for s in j['scenes']:
    if 'props' in s:s['props']['charge_pince']['at']=[-160,0,-40]
(O/'try_it.tab.txt').write_text(json.dumps(j,ensure_ascii=False,separators=(',',':')).replace('-126.35','-131'))
(O/'change.json').write_text(json.dumps(dict(title='Câbles du bras dans les axes',reason='Aucun fil ne doit se voir sur le bras, et la caméra reste celle de LeRobot.'),ensure_ascii=False))
Path('morts.json').write_text(json.dumps([f'project/{m}.part.txt' for m in morts]+['project/couronne_j3.stl.txt']+[f'project/cables_j3_{i}_{c}.stl.txt' for i in range(6,11) for c in CC]))
print(len(list(O.glob('*'))),'fichiers')
