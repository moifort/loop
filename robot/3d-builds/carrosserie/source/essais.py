import json
q=lambda *v:[f'{x} mm' for x in v]
B=json.load(open('neuf/project/test_shoulder.test.txt'));[B.pop(k,None) for k in('partBox','madeFor')]
def t(d,ti,body,cl,f):
    T=dict(B,title=ti,body=body,inputs=[],maxDeflection='4 mm',duration='60 s',clamps=[dict(name=n,faces=p) for n,p in cl],forces=[dict(name='Main',faces=[q(*f)],force=[0,0,'-100 N'])]);json.dump(T,open(f'{d}/project/toit.test.txt','w'),ensure_ascii=False,indent=1)
t('e1','Appui au milieu','coque_gauche_milieu',[('Joint arrière',[q(-93.95,133.8,70)]),('Joint avant',[q(87.95,133.8,100)])],(0,60,137))
def u(d,ti,body,j,sx,f,col):
    cl=[('Joint',[q(j,133.8*1,100)])];t(d,ti,body,cl,f);p=f'{d}/project/toit.test.txt';T=json.load(open(p))
    T['clamps'].append(dict(name='Pied de bout',faces=[q(sx*300,66 if sx>0 else 60,80.2)],rests=True))
    json.dump(T,open(p,'w'),ensure_ascii=False,indent=1)
u('e2','Appui à l’avant','coque_gauche_avant',88.05,1,(200,85,147),1)
u('e3','Appui à l’arrière','coque_gauche_arriere',-94.05,-1,(-200,85,147),0)
