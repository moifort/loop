from tiroir import *
A=L('s3_1');B=L('s3_2')
C=.25
# volume balayé par le tiroir, sorti vers l'avant
def balaye(e):
    pl=lambda w,h,x0,x1:ext(stade(w+2*e,h+2*e),x0,x1)
    o=[pl(W1,H1,-8.2,60),ext(stade(W0+1.6,H0+.6),-20.8,60)]
    for s in(-1,1):
        y0,y1=sorted((s*16.5,s*28.5));o.append(box(-38,60,y0-e,y1+e,-H1/2-e,H1/2+e))
    o.append(box(-31,60,-35.9,35.9,-13.3,13.3));o.append(box(-43,60,35,46,-6.6,6.6))
    return U(*o)
G=balaye(C)
env=box(-46,20,-60,60,-15.9,44)                         # on repart du volume propre de S3 autour de la caméra
peau=m3.Manifold.cylinder(200,213,213,720).transform(np.c_[np.array([[1,0,0],[0,0,-1],[0,1,0]],float),np.array([0,100,984.])]).transform(TL)
# fourreau : collerette de 3 mm autour de la bague, épaulement à x = -8,25
def four(x0,x1,m=3.):return ext(stade(W1+2*(C+m),H1+2*(C+m)),x0,x1)
coque=(A+B).hull()
manchon=(four(-11.2,20)-peau)
ep=ext(stade(W1+.4,H1+.4)-stade(W0+1.6,H0+.8),-11.2,-8.2)
bossage=ext(m3.CrossSection.batch_hull([m3.CrossSection.circle(6.6,64).translate([0,ZV]),m3.CrossSection.square([22,1],True).translate([0,H1/2+2])]),-11.2,1.35)
bossage=bossage-cylx(-9,1.5,0,ZV,5.6)
enc=ext(m3.CrossSection.batch_hull([m3.CrossSection.square([26.6,2],True).translate([0,H1/2-1.2]),m3.CrossSection.circle(6.35,64).translate([0,ZV])]),1.35,60)
acces=cylx(4,95,0,ZV,8.6)
if __name__=='__main__':
    print('bague',W1,H1,'tiroir g',round(tiroir.volume()*1.27e-3,1))
    p={'s3_1':A,'s3_2':B,'fourreau':manchon+ep+bossage,'tiroir':tiroir,'camera_scene':cam,'prise':prise,'usb':L('cables_s3_usb'),'puissance':L('cables_s3_puissance'),'bus':L('cables_s3_bus')}
    COL.update(fourreau='#e6b8c8',tiroir='#e0a030',prise='#555')
    b=(-90,30,-60,60)
    coupe(p,[('y',0,b),('y',22.5,b),('y',-41,b),('y',35,b),('z',0,b),('z',14,b),('z',22,b),('z',-14,b),('x',-10,(-60,60,-60,60)),('x',3,(-60,60,-60,60))],'c1.png',700)
    for n in('s3_1','s3_2'):
        print(n,'à retirer',round((p[n]^(G+enc+acces)).volume()),'mm3')
    for m in L('cables_s3_usb').decompose():print('usb',np.round(m.bounding_box(),1))
