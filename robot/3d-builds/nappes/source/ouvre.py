"""Arm: reinforced tenon at the joint of the arm, side slots so that every harness is laid in, never threaded."""
from ecrire import *
import os,pickle
os.chdir('../agents/bras');sys.path.insert(0,'.')
src=open('tranchees.py').read();exec(src[src.index('from fils import'):src.index("e3=balai")].replace("sys.path","sys.path"))
AX=[(a,c,d,np.asarray(P),n) for a,c,d,P,n in pickle.load(open('../../w/axes8.pkl','rb'))]
os.chdir('../../w')
D={n:solid(LIVE,n) for n in('bras','bras_2','avant_bras','avant_bras_2','capot_j4')};D.update({n:solid(N,n) for n in('s3_2','capot_j3','poignet','capot_j5')})
z=bx(-214.02,-179.98,-60,60,-60,60)
for n in('bras','bras_2'):
    k=(D[n]-z)+(solid(K14,n)^z)
    for q,e in(('cables_bras',.3),('couvercles_bras',.12)):k-=gr(P(q,LIVE),e)
    k=big(k);print('tenon',n,round(D[n].volume()/1e3),'->',round(k.volume()/1e3));D[n]=k
print('tenon : recouvrement',round((D['bras']^D['bras_2']).volume(),2))
def cut(n,b,T=None):
    b=b.transform(T) if T is not None else b;v=D[n].volume();k=D[n]-b;c=k.decompose();D[n]=max(c,key=lambda q:q.volume());print(f'{n:13} ôté {(v-D[n].volume())/1e3:.2f} cm3',[round(q.volume()) for q in c if q.volume()<D[n].volume()][:4])
W3=[(d,P_) for _,_,d,P_ in c3];W4=[(d,P_) for _,_,d,P_ in C4];MI=np.array([[-1,0,0,0],[0,1,0,0],[0,0,1,0.]]);T4=np.c_[np.eye(3),[380,0,0]]
e3=balai(W3,lambda q:(q[:,0]<-26)&(q[:,0]>-100)&(q[:,2]<20)&(R(q)>29));cut('bras',e3);cut('s3_2',e3,A3);cut('capot_j3',e3,A3)
s3=balai(W3,lambda q:(q[:,0]>14)&(q[:,0]<44)&(q[:,1]<-44.5));cut('s3_2',s3,A3);cut('capot_j3',s3,A3)
e4=balai(W4,lambda q:(q[:,0]>-355)&(q[:,0]<-285)&(R(q,-380)>26.2));cut('bras_2',e4);cut('avant_bras',e4,T4)
o4=balai(W4,lambda q:(q[:,0]<-400)&(q[:,0]>-495));cut('avant_bras',o4,T4);cut('capot_j4',o4,T4)
w5=[(d,P_) for a,c,d,P_,_ in AX if a=='j5'];w6=[(d,P_) for a,c,d,P_,_ in AX if a=='j6']
e5=balai(w5,lambda q:(q[:,0]<-24)&(q[:,1]<-15)&(q[:,1]>-31)&(R(q)>26.6));cut('avant_bras_2',e5,np.c_[MI[:,:3],[-340,0,0]]);cut('poignet',e5,MI)
o5=balai(w5,lambda q:(q[:,0]>10)&(q[:,1]<-31.5))+balai(w6,lambda q:(q[:,0]<62)&(q[:,1]<-26)&(q[:,0]<58));cut('poignet',o5,MI);cut('capot_j5',o5,MI)
for n,k in D.items():
    if k.num_tri()>30000:k=k.simplify(.03)
    save(k,N/f'{n}.stl.txt')
# moteurs, repères de la main
s=(N/'main.asm.txt').read_text()
s=s.replace('origin: [-36, 0, 0], z: [0, 0, -1], x: [0, -1, 0]','origin: [-44, 0, 0], z: [0, 0, -1], x: [0, -1, 0]').replace('moteur_j7.o, same_way: true, offset_a: place(origin: [-108.5,','moteur_j7.o, same_way: true, offset_a: place(origin: [-116.5,').replace('use moteur_j5 = part("servo_main.part")','use moteur_j5 = part("servo_j5.part")');(N/'main.asm.txt').write_text(s)
for n in('paume','doigt'):f=N/f'{n}.part.txt';f.write_text(f.read_text().replace('[-108.5, 0, 21.5]','[-116.5, 0, 21.5]'))
t=(N/'servo_main.part.txt').read_text();t=re.sub(r'part "[^"]*"','part "Servo STS3250 de J5"',t).replace('mass 55 g','mass 74.5 g');t=re.sub(r'// .*','// Mêmes cotes que le ST-3215, couple plus élevé : J5 passait à 95 % de sa charge',t,1);(N/'servo_j5.part.txt').write_text(t)
ajouter('prise_camera','paume','camera_prise')
j=(N/'try_it.tab.txt').read_text();print('charge',re.findall(r'"charge_pince":\s*\{[^}]*\}',j)[:2])
