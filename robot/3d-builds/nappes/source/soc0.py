from ecrire import *
for n in('chassis','lest','cassette_avant','cassette_arriere','flanc_socle','axes_pied','boutons_pied','sangles','visserie_socle','batterie','cartes','energie','lidar','sondes','imu','equerre_pied','s1_1','s1_4','vis_s1'):
    k=P(n,LIVE);print(n,[round(v,1) for v in k.bounding_box()],round(k.volume()/1e3,1))
    c=k.decompose()
    if 1<len(c)<24:
        for q in c:print('     ',[round(v,1) for v in q.bounding_box()],round(q.volume()/1e3,2))
