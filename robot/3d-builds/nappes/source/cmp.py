from outils import *
import hashlib
for n in 's1_1 s1_2 s1_3 s1_4 s2_1 s2_2 s3_1 s3_2 moyeu_j1 moyeu_j2 couvercle_j1 mecanisme_j1 mecanisme_j2 mecanisme_j3 vis_j1s2 vis_j2s3 vis_s2 vis_s3 index_j1 index_j2 axe_j3 bras bras_2 avant_bras avant_bras_2 camera_scene couvercle_j2 vis_s1'.split():
    r=[]
    for d in(LIVE,K13,K14):
        f=d/f'{n}.stl.txt'
        if f.exists():
            m=load(d,n);p=(d/f'{n}.part.txt').read_text();ma=re.search(r'mass ([\d.]+)',p);pr=re.search(r'made by[^\n]*',p)
            r.append(f'{hashlib.md5(f.read_bytes()).hexdigest()[:5]} {abs(m.volume)/1e3:.0f}cm3 {ma and ma[1]}g {pr[0][8:] if pr else ""} n{len(m.split(only_watertight=False))}')
        else:r.append('-')
    print(n,'|',' | '.join(r))
A={n:solid(LIVE,n) for n in 's1_1 s2_1 s2_2 s3_1 moteur moyeu_j1 moyeu_j2 couvercle_j1 couvercle_j2 mecanisme_j1 mecanisme_j2 hub_usb_boitier hub_usb_conv hub_usb_prises support_hub vis_hub index_j1 index_j2 cables_s3_usb cables_s3_puissance cables_s3_bus cables_s2_puissance cables_s2_bus cables_s2_usb cables_s2_gaine prises_xt prises_usb prises_j2_xt prises_j2_usb prise_s2_xt s1_1 cables_j1_1_usb'.split() if (LIVE/f'{n}.stl.txt').exists()}
B={n:solid(K14,n) for n in 's2_1 s2_2 s3_1 s3_2 moyeu_j1 moyeu_j2 tiroir_camera vis_tiroir camera_scene vis_j1s2 vis_j2s3 cables_s3_usb'.split()}
print('chocs K14 x live (mm3)')
for b,k in B.items():
    for a,q in A.items():
        if a in('s2_1','s2_2','s3_1','moyeu_j1','moyeu_j2') :continue
        x=k^q
        if x.volume()>1:print(b,a,round(x.volume(),1),[round(v) for v in x.bounding_box()])
for i,(a,b) in enumerate([('s2_1','couvercle_j2'),('s2_1','s2_2'),('s2_2','couvercle_j2'),('s3_1','s3_2')]):print(a,b,round((B[a]^(B.get(b) or A[b])).volume(),1))
