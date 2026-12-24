from geo import *
import json
U=lambda *a:m3.Manifold.batch_boolean(list(a),m3.OpType.Add)
def box(x0,x1,y0,y1,z0,z1):return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
XF=np.array([[0,0,1,0],[1,0,0,0],[0,1,0,0]],float)      # extrusion z -> X, plan (Y,Z)
def ext(cs,x0,x1,scale=(1,1)):return cs.extrude(x1-x0,scale_top=scale).transform(XF).translate([x0,0,0])
def stade(w,h):                                        # w × h hors tout
    r_=h/2;return m3.CrossSection.batch_hull([m3.CrossSection.circle(r_,96).translate([s*(w/2-r_),0]) for s in(-1,1)])
def cylx(x0,x1,y,z,d,d2=None):return m3.Manifold.cylinder(x1-x0,d/2,(d2 or d)/2,48).transform(XF).translate([x0,y,z])
Y3=22.5                                                 # entraxe 45 des deux M3, fiche Orbbec V1.6 p. 65
# --- caméra réelle : corps 89,46 × 25 sur 20,6 mm, radiateur 70,5 × 25 derrière, USB-C à y = -35,25, x = -25
corps=ext(stade(89.46,25),-20.6,-8)+ext(stade(89.46,25),-8,0,(.956,.956))
rad=ext(m3.CrossSection.square([70.5,25],True),-30,-20.6)^ext(stade(89.46,25),-30,-20.6)
ail=U(*[box(-31,-25.6,-33.6+i*4.2,-31.5+i*4.2,-13,13) for i in range(17) if abs(abs(-32.5+i*4.2)-Y3)>3.6])
cam=corps+(rad-ail)-U(*[cylx(-30.1,-27,s*Y3,0,2.5) for s in(-1,1)])
vitre=ext(stade(80,19),0,.6);opt=U(*[cylx(.5,1.2,y,0,d) for y,d in((-25,14),(-8.5,3),(0,7),(11,9),(25,14))])
# prise coudée réservée : 11,5 mm de saillie, 8 d'épaisseur, 12 de large, col vers l'arrière
prise=box(-29,-21,35.25,45.75,-6,6)+cylx(-42,-28.9,41,0,5,7)
# Z de ce repère pointe vers le sol : caméra à l'endroit = demi-tour autour de la visée, USB-C côté gorge (+Y)
cam,vitre,opt=[m.rotate([180,0,0]) for m in(cam,vitre,opt)]
# --- tiroir : bague avant + deux arceaux
JC=.35;W0,H0=89.46+2*JC,25+2*JC;EP=2.6;W1,H1=W0+2*EP,H0+2*EP
bague=ext(stade(W1,H1)-stade(W0,H0),-8,6.6)
arc=[]
for s in(-1,1):
    y0,y1=sorted((s*16.5,s*28.5))
    arc.append(box(-34,-7.9,y0,y1,-H1/2,H1/2)-box(-30,0,y0-1,y1+1,-H0/2,H0/2))
def rond(m):return m
oreille=ext(m3.CrossSection.batch_hull([m3.CrossSection.square([26,2],True).translate([0,H1/2-1.2]),m3.CrossSection.circle(6,64).translate([0,22.5])]),1.6,6.6)
tiroir=U(bague,*arc,oreille)-ext(stade(W0,H0),-20.6,9)
ZV=22.5
tiroir=tiroir-cylx(0,9,0,ZV,4.4)-cylx(4.4,9,0,ZV,8.4)-U(*[cylx(-35,-29,s*Y3,0,3.4) for s in(-1,1)])
vis3=U(*[cylx(-37,-34,s*Y3,0,5.5)+cylx(-34.1,-27.5,s*Y3,0,2.45) for s in(-1,1)])   # M3 × 6,5 utile, 2,5 en prise
vis4=cylx(4.4,6.4,0,ZV,7.8)+cylx(-8,4.5,0,ZV,3.9)
mobile=U(cam,vitre,opt,prise,tiroir,vis3)
