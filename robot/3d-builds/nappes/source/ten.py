from ecrire import *
for a,b,vz,ck,cv in(('bras','bras_2','vis_bras','cables_bras','couvercles_bras'),('avant_bras','avant_bras_2','vis_avant_bras','cables_avant_bras','couvercles_avant_bras')):
    A,B,KA,KB=[solid(d,n) for d,n in((LIVE,a),(LIVE,b),(K14,a),(K14,b))]
    ov=(KA.bounding_box()[0],KB.bounding_box()[3]);lv=(A.bounding_box()[0],B.bounding_box()[3])
    print(a,'raccord live',[round(x,1) for x in lv],'K14',[round(x,1) for x in ov],'vis K14',[[round(v) for v in c.bounding_box()] for c in solid(K14,vz).decompose()],'live',[[round(v) for v in c.bounding_box()] for c in solid(LIVE,vz).decompose()])
    for x in range(-150,-250,-10):
        s=lambda k:round((k^bx(x-.5,x+.5,-60,60,-60,60)).volume());print(x,'live',s(A),s(B),'K14',s(KA),s(KB),end=' | ')
    print()
    for nk,k in(('A',KA),('B',KB)):
        z=bx(-230,-150,-60,60,-60,60)
        print(nk,'K14 zone / cables',round((k^z^P(ck,LIVE)).volume(),1),'couvercles',round((k^z^P(cv,LIVE)).volume(),1),'K14 hors live',round(((k-A-B)^z).volume()),[round(v) for v in ((k-A-B)^z).bounding_box()])
