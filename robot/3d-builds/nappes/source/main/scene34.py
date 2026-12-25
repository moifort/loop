# J3 and J4 in the frame of the arm (bras.o): J3 at 0, J4 at x=-380, Y along the axes, fingers to -X
import numpy as np,trimesh
from lire34 import L
def Ry(a,c=(0,0,0)):
    return trimesh.transformations.rotation_matrix(np.radians(a),[0,1,0],c)
def Tr(x,y,z):m=np.eye(4);m[:3,3]=[x,y,z];return m
flipz=np.array([[1,0,0,0],[0,-1,0,0],[0,0,-1,0],[0,0,0,1.]])   # z -> -z, x kept
flipx=np.array([[-1,0,0,0],[0,1,0,0],[0,0,-1,0],[0,0,0,1.]])   # z -> -z, x -> -x
flipS=np.array([[-1,0,0,0],[0,1,0,0],[0,0,-1,0],[0,0,0,1.]])   # frame j3 of S3 has x reversed, y kept
def charge():
    P={}
    for n in('s3_1','s3_2','axe_j3','mecanisme_j3','cadre_camera','camera_scene','cables_s3_bus','cables_s3_puissance','cables_s3_usb','vis_s3'):
        m=L(n);m.apply_transform(flipS@Tr(0,0,-1245));P[n]=m          # J3 at 0 deg
    for n in('bras','bras_2','couronne_j3','cables_bras_bus','cables_bras_puissance','cables_bras_usb'):P[n]=L(n)
    m=L('motoreducteur');m.apply_transform(Tr(0,41,0)@flipz);P['moteur_j3']=m
    m=L('servo_st3200');m.apply_transform(Tr(-380,0,0)@flipx);P['moteur_j4']=m
    for n in('avant_bras','avant_bras_2'):
        m=L(n);m.apply_transform(Tr(-380,0,0));P[n]=m
    return P
