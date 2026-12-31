"""Two plain places around the robot, drawn with boxes: a shop shelf and a warehouse rack. Only for the eye. Millimetres."""
import bpy,math,random
from mathutils import Vector
def pose_lieu(lieu,s,mat,ton):
    A=random.Random(5);C=s.S.collection
    def obj(me,m,p,rot=(0,0,0),lisse=False):
        me.materials.append(mat(*m) if isinstance(m,tuple) else m);o=bpy.data.objects.new('l',me);C.objects.link(o);o.location=[x*.001 for x in p];o.rotation_euler=rot
        if lisse:o.data.shade_smooth()
        return o
    def boite(x0,x1,y0,y1,z0,z1,m,b=2.,rz=0.):
        me=bpy.data.meshes.new('b');a,c,d=[(q-p)*.0005 for p,q in((x0,x1),(y0,y1),(z0,z1))]
        me.from_pydata([(i*a,j*c,k*d) for i in(-1,1) for j in(-1,1) for k in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);o=obj(me,m,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(0,0,rz))
        if b:w=o.modifiers.new('b','BEVEL');w.width=b*.001;w.segments=2
        return o
    def prim(f,m,p,rot=(0,0,0),**k):
        import bmesh
        b=bmesh.new();getattr(bmesh.ops,f)(b,**k);me=bpy.data.meshes.new('p');b.to_mesh(me);b.free();return obj(me,m,p,rot,True)
    boule=lambda r,m,p:prim('create_uvsphere',m,p,u_segments=40,v_segments=24,radius=r*.001)
    def rouleau(r,l,m,p,rot):
        o=prim('create_cone',m,p,rot,cap_ends=True,segments=40,radius1=r*.001,radius2=r*.001,depth=l*.001);o.data.set_sharp_from_angle(angle=math.radians(40));return o
    def choix(x,L):                                                                   # colour only away from the robot, it must stand out
        return A.choice(L[:3]*2+L[3:]) if not -900<x<1100 else A.choice(L[:3])
    if lieu=='rayon':
        blanc=('l_blanc','#f3f3f1',.5);gris=('l_gris','#dcdedf',.5);T=[('l_t1','#ffffff',.6),('l_t2','#e6e7e9',.6),('l_t3','#d3d6d9',.6),('l_t4',ton,.6)]
        for u in range(-5,6):                                                        # bays of one metre
            x=u*1000.;boite(x-15,x+15,940,1390,0,2150,gris)
            for z in(110,560,960,1360,1760):boite(x+16,x+984,940,1390,z-24,z,blanc)
            boite(x+16,x+984,1375,1390,0,2150,blanc,0);boite(x+16,x+984,960,1390,0,86,gris)
            for k,z in enumerate((110,560,960,1360,1760)):
                h=(426,376,376,376,340)[k];g=A.choice(('boites','ballons','tapis','sacs','boites')) if k<4 else 'boites'
                if g=='boites':
                    for i in range(3):
                        for j in range(A.randint(1,3 if k else 2)):e=choix(x+180+i*316,T);boite(x+36+i*316,x+326+i*316,970+A.uniform(-6,14),1170,z+j*112,z+j*112+108,e)
                elif g=='ballons':
                    for i in range(4):boule(106,choix(x+135+i*243,T),(x+135+i*243,1100,z+106))
                elif g=='tapis':
                    for i in range(6):rouleau(68,330,choix(x+100+i*160,T),(x+100+i*160,1100,z+165),(0,0,0))
                else:
                    for i in range(3):e=choix(x+180+i*310,T);o=boite(x+60+i*310,x+300+i*310,980,1160,z,z+330,e,60);boite(x+90+i*310,x+270+i*310,955,1000,z+40,z+170,e,20)
        boite(-6000,6000,1700,1720,0,4000,blanc,0)
        boule(33,('l_balle','#e4f13a',.8),(614,0,1107))                                    # a ball in the hand
    else:
        mo=('l_mont','#5d7fae',.5);li=('l_lisse','#e98a45',.5);bois=('l_bois','#cdb48c',.8);K=[('l_c1','#cfa77a',.8),('l_c2','#c59b6d',.8),('l_c3','#d9b68c',.8)];rub=('l_rub','#e6d2b4',.5)
        for y0,y1 in((960,1960),):
            for u in range(-3,4):
                x=u*1900.-950
                for y in(y0,y1):boite(x-45,x+45,y-35,y+35,0,5200,mo)
                for z in range(300,5000,700):boite(x-14,x+14,y0,y1,z,z+28,mo,0)
                for z in(1500,2850,4200):
                    for y in(y0,y1):boite(x+46,x+1854,y-25,y+25,z-110,z,li)
                for z in(0,1500,2850):
                    for i in range(2):
                        a=x+80+i*890;boite(a,a+830,y0+30,y1-30,z+100,z+122,bois,0)
                        for j in(0,1,2):boite(a+j*365,a+j*365+100,y0+30,y1-30,z,z+100,bois,0)
                        n=A.choice((2,3,3))
                        for l in range(n):
                            for c in range(2):
                                e=A.choice(K);d=A.uniform(-8,8);p=a+8+c*408;boite(p,p+400,y0+50+d,y1-60,z+123+l*300,z+418+l*300,e,3);boite(p+172,p+228,y0+48+d,y0+60+d,z+124+l*300,z+417+l*300,rub,0)
        boite(-7000,7000,3200,3220,0,7000,('l_mur','#e4e5e6',.8),0)
        for y in(-520,560):boite(-7000,7000,y-40,y+40,0,.6,('l_ligne','#f2c230',.7),0)  # the painted lane
        boite(592,712,-45,45,1074,1140,('l_colis','#f4f4f2',.7),2)
