from outils import *
import re
N=W/'neuf/project'
def noms(p,d=LIVE):return re.findall(r'import\("([^"]+)\.stl"\)',(d/f'{p}.part.txt').read_text())
def P(p,d=LIVE):return U([solid(d,n) for n in noms(p,d)])
s1,s2=solid(N,'s3_1'),solid(N,'s3_2')
if __name__=='__main__':
    print('visserie tiroir',[ [round(v) for v in c.bounding_box()] for c in solid(K14,'vis_tiroir').decompose()],'tiroir',[round(v) for v in solid(K14,'tiroir_camera').bounding_box()],'cam',[round(v) for v in solid(K14,'camera_scene').bounding_box()])
    for a,k in(('s3_1',s1),('s3_2',s2)):
        for n in('support_hub','hub_usb','vis_hub','cables_s3','couvercle_s3','vis_tambours_s3','axe_j3','mecanisme_j3','capot_j3','roulement_j3','vis_s3','moyeu_j2','prises_j2','index_j2','cables_j2_25'):
            v=k^P(n);
            if v.volume()>.5:print(a,n,round(v.volume()),[round(t) for t in v.bounding_box()])
        for n in('tiroir_camera','camera_scene','vis_tiroir','vis_j2s3','vis_s3'):
            v=k^solid(K14,n)
            if v.volume()>.5:print(a,'K14',n,round(v.volume()),[round(t) for t in v.bounding_box()])
    for n in('tiroir_camera','camera_scene','vis_tiroir'):
        for q in('support_hub','hub_usb','vis_hub','cables_s3','couvercle_s3'):
            v=solid(K14,n)^P(q)
            if v.volume()>.5:print('K14',n,q,round(v.volume()),[round(t) for t in v.bounding_box()])
