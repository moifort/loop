"""Before/after sheet of the base shoulders, from two kernel pictures with the same framing."""
from PIL import Image,ImageDraw,ImageFont,ImageChops
a=Image.open('n169.png').convert('RGB');b=Image.open('n147.png').convert('RGB')
F=lambda s,i=0:ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',s,index=i)
W,H=1800,1500;o=Image.new('RGB',(W,H),(250,250,250));d=ImageDraw.Draw(o)
INK=(35,35,35);GR=(120,120,120);R=(201,74,48)
d.text((60,40),'Épaules du socle abaissées de 22 mm',font=F(46,1),fill=INK)
for i,(im,t,s) in enumerate(((a,'Avant : 169 mm','Le LiDAR (bleu) est enfoncé sous l’épaule'),(b,'Après : 147 mm','Le LiDAR dépasse et voit devant'))):
    c=im.crop((655,440,1265,865)).resize((854,595),Image.LANCZOS);x=30+i*885;o.paste(c,(x,210))
    d.text((x+30,125),t,font=F(34,1),fill=INK);d.text((x+30,168),s,font=F(26),fill=GR)
# side view of the new version, old outline drawn over it
k=2.6;box=(10,655,630,815);sx,sy=90,930
o.paste(b.crop(box).resize((int(620*k),int(160*k)),Image.LANCZOS),(sx,sy))
def bord(im):
    # topmost shell-coloured pixel per column, sensors excluded
    P=[]
    for x in range(33,608):
        for y in range(655,815):
            r,g,bl=im.getpixel((x,y))
            if r<246 and not(bl>r+20 or r>g+60):P.append((x,y));break
    return P
L=[(sx+(x-box[0])*k,sy+(y-box[1])*k) for x,y in bord(a)]
for i in range(0,len(L)-1,1):
    if (i//7)%2==0:d.line([L[i],L[i+1]],fill=R,width=4)
Y=lambda y:sy+(y-box[1])*k
ya=min(y for _,y in L);yb=Y(694.5);x=sx+(480-box[0])*k
d.line([(x,ya),(x,yb)],fill=R,width=3)
for y,s in((ya,1),(yb,-1)):d.polygon([(x,y),(x-7,y+s*13),(x+7,y+s*13)],fill=R)
d.text((x+18,(ya+yb)/2-16),'22 mm',font=F(28,1),fill=R)
d.text((60,850),'Vue de côté : en pointillés, l’ancienne hauteur',font=F(30,1),fill=INK)
d.text((60,1410),'La selle au milieu ne bouge pas (137 mm). Le trou à droite reçoit le pied de S1.',font=F(26),fill=GR)
o.save('epaules.png');o.save('../../../3d-builds/carrosserie/epaules.jpg',quality=88)
