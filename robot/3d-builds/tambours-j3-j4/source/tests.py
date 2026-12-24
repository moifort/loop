import json,re
t=json.load(open('complet/project/test_shoulder.test.txt'));L=[l.split() for l in open('cn.txt') if l.startswith('   ')]
L=[(n,float(d)) for n,m,d in L]
inp=["500 + "+" + ".join(f"{n}.grams" for n,_ in L),"500 * 0.858 + "+" + ".join(f"{n}.grams * {d}" for n,d in L if d>.001)]
for k in('madeFor',):t.pop(k,None)
t['clamps'][2]['faces']=[[-206.816,10.622,1211.687]]
W=29.6;T=13350;V=[[-19.73,-47,1225.27],[19.73,-47,1225.27],[19.73,-47,1264.73]]
t['inputs']=inp
mot=dict(name='Axe J3, moteur',faces=[[0,49,1245]],newtons=[0,0,-W/2],torque_Nmm=[0,T,0],supports=False)
pal=dict(name='Vis du capot J3',faces=V,through=[0,-47.8,1245],newtons=[0,0,-W/2],supports=False)
t['forces']=[mot,pal];json.dump(t,open('pub/project/test_shoulder.test.txt','w'),ensure_ascii=False,indent=1)
F=T/23
v=dict(t,title='Bras sur verrou',forces=[dict(name='Axe J3',faces=[[0,49,1245]],newtons=[0,0,-W/2],supports=False),
 dict(name='Guide du verrou',faces=[[-40,-51,1249.15],[-40,-51,1240.85]],newtons=[0,0,round(F)],through=[-23,-53.4,1245],supports=False),
 dict(pal,newtons=[0,0,round(-F-W/2)])])
json.dump(v,open('pub/project/bras_verrou.test.txt','w'),ensure_ascii=False,indent=1);print(inp[1][:200])
