from pieces34 import *
S=[]
p5=[(5*np.cos(np.radians(a)),5*np.sin(np.radians(a))) for a in(0,120,240)]
c27=[(27.9*np.cos(np.radians(a)),27.9*np.sin(np.radians(a))) for a in(45,135,225)]
m17=[(17*np.cos(np.pi/4+a*np.pi/2),17*np.sin(np.pi/4+a*np.pi/2)) for a in range(4)]
X=lambda *n:U(*[D[k] for k in n])
for nom,pts,y,obst in(('embase J3',m17,-35.6,X('bras','moteur_j3')),('capot J3',c27,-50.3,X('bras','s3_1','s3_2','embase_j3')),('pivot J3',p5,-52.7,X('bras','s3_1','s3_2','embase_j3','capot_j3'))):
    for q in pts:print('VIS',nom,'tournevis',v(cy(-190,y-.1,2.25,*q),obst))
H=7.4*np.sqrt(.5)
for a in(-1,1):print('VIS capot J4',v(mon(cy(-190,-34.8,2.25,a*H,a*H)),X('bras','bras_2','avant_bras')))
print('VIS sortie capot J3',[v(D['capot_j3'].translate([0,-d,0]),X('bras','s3_2','embase_j3')) for d in(1,4,8,15,20)],'pivot',[v(D['pivot_j3'].translate([0,-d,0]),X('capot_j3','s3_2','bras')) for d in(1,4,8,15,20)],'capot J4',[v(D['capot_j4'].translate([0,-d,0]),X('avant_bras','bras_2')) for d in(1,4,8,15)])
nb=X('bras','embase_j3');s=X('s3_1','s3_2')
print('VIS bras glissé dans la fourche, sans pivot ni capot, décalé de 0,7',[v(nb.translate([-d,.7,0]),s) for d in(0,3,8,15,30,50,80)])
f=D['avant_bras'];g=X('bras_2','moteur_j4')
print('VIS avant-bras glissé sur J4, sans capot',[v(f.translate([-d,0,0]),g) for d in(0,3,8,15,30,50)],'origine',[v(B['avant_bras'].translate([-d,0,0]),B['bras_2']+B['moteur_j4']) for d in(0,3,8,15,30)])

W=X('bras','bras_2','avant_bras','avant_bras_2','s3_1','s3_2')
for i,(a,b) in enumerate(VISL):print('VIS couvercle',i,'tournevis',v(b,W),'prise de la vis',v(a,W))
for q in OR:print('VIS couvercle S3 par la fourche, longueur libre',next((d for d in range(5,90,5) if v(cy(LY+.1,LY+d,2.25,*q),X('s3_1','s3_2'))>.1),'90+'))
for d in(0,2,5,10,20,24):print('VIS doigt retiré',d,v((D['doigt_verrou_j3']^bx(-9,99,FY0,0,-9,9)).translate([-d,0,0]),X('s3_1','s3_2')),end=' ')
print()
for d in(0,1,2,3.5,4):print('VIS verrou recul',d,v(D['doigt_verrou_j3'].translate([d,0,0]),X('s3_1','s3_2','capot_j3')),'roue',v(D['doigt_verrou_j3'].translate([d,0,0]),D['pivot_j3'].rotate([0,7.5,0])))
