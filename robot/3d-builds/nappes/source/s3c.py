from ecrire import *
import shutil,pickle
Z=pickle.load(open(W/'agents/solidite/s3.pkl','rb'));mk=lambda t:m3.Manifold(m3.Mesh(t[0].astype('f4'),t[1].astype('u4')))
s1,s2=[mk(t) for t in Z['allege']];PL=lambda n:P(n,LIVE)
print('jeu S3 : sans changement',round(s1.volume()/1e3),round(s2.volume()/1e3))
for n,e in(('support_hub',.2),('vis_hub',.15),('hub_usb',.8),('cables_s3',.4)):s1-=gr(PL(n),e)
s2-=gr(PL('vis_tambours_s3'),.05)
s1=big(s1);s2=big(s2)
# verrou : logement et passage du téton rebouchés dans la joue
bouche=bx(-60,-31.2,-56,-42.2,1239.5,1252.4)-gr(PL('couvercle_s3'),.15)-gr(PL('cables_s3'),.6)-gr(PL('vis_tambours_s3'),.05)-cyl(62.4,(0,-60,1245),(0,-40,1245),96)
avant=s2.volume();s2=big(s2+bouche);print('rebouché mm3',round(s2.volume()-avant))
save(s1,N/'s3_1.stl.txt');save(s2,N/'s3_2.stl.txt')
# pivot : disque lisse Ø 41 au lieu des 24 encoches
p=solid(LIVE,'pivot_j3');b=p.bounding_box();p2=p^cyl(41,(0,b[1]-1,0),(0,b[4]+1,0),128);print('pivot',round(p.volume()),'->',round(p2.volume()),'corps',len(p2.decompose()))
part('pivot_j3','Pivot J3','7075-T6','made by machine','#8f969e',big(p2),round(p2.volume()*2.81e-3,1),'Arbre Ø 16 et gorge des butées, disque lisse : plus aucun cran')
# butée : goupille d'acier Ø 4 à collerette à la place de l'ergot imprimé
g=cyl(4,(16,-55.4,1245),(16,-49.2,1245));e=cyl(4.05,(16,-56,1245),(16,-48,1245))
c=big(solid(LIVE,'capot_j3')-cyl(6,(16,-57,1245),(16,-52.02,1245))-e)
part('capot_j3','Capot du tambour J3','PETG','made by print(walls: 4, infill: 100)','#e07b2a',c,12.6,'Ferme le tambour, porte le roulement 16 × 24 × 5 et la goupille de butée. Trois M3 fraisées')
part('butee_j3','Butée de J3','Steel','bought','#7b828a',g,.62,'Goupille cylindrique Ø 4 × 6, acier trempé. Deuxième butée, après celle du logiciel',dens=.00785)
for a,b_,t in(('tiroir_gemini','tiroir_camera','Tiroir de la Gemini'),('vis_tiroir','vis_tiroir',None),('camera_scene','camera_scene',None),('vis_j1s2','vis_j1s2',None),('vis_j2s3','vis_j2s3',None)):
    x=(K14/f'{b_}.part.txt').read_text().replace(f'"{b_}.stl"',f'"{a}.stl"')
    if t:x=re.sub(r'part "[^"]+"',f'part "{t}"',x)
    if a=='tiroir_gemini':x=x.replace('// masse estimée','// Sort vers l’avant avec la caméra : une vis M4 et la prise USB-C')
    (N/f'{a}.part.txt').write_text(x);save(solid(K14,b_),N/f'{a}.stl.txt')
retirer('verrou_j3','cadre_camera')
ajouter('tiroir_gemini','s3_1','couvercle_s3');ajouter('vis_tiroir','s3_1','tiroir_gemini');ajouter('butee_j3','s3_1','capot_j3')
A=[n for n in('s3_1','s3_2','tiroir_gemini','camera_scene','vis_tiroir','support_hub','hub_usb','vis_hub','cables_s3','couvercle_s3','vis_tambours_s3','axe_j3','mecanisme_j3','capot_j3','butee_j3','roulement_j3','vis_s3','moyeu_j2','prises_j2','index_j2','vis_j2s3')]
D={n:P(n) for n in A}
for i,a in enumerate(A):
    for b in A[i+1:]:
        v=D[a]^D[b]
        if v.volume()>1:print('contact',a,b,round(v.volume(),1),[round(t) for t in v.bounding_box()])
for n in('s3_1','s3_2','capot_j3','pivot_j3'):print(n,round(D[n].volume()/1e3) if n in D else '',tri(P(n)).is_watertight)
