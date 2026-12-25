import json,numpy as np
F=json.load(open('/Users/thibaut/Code/loop/robot/3d-builds/cablage/source/fils_r.json'));print(type(F),len(F))
it=F if isinstance(F,list) else [dict(v,key=k) if isinstance(v,dict) else {'key':k,'pts':v} for k,v in F.items()]
print(set(x.get('body') for x in it))
for x in it:
    if x.get('body') in('s3','j2_75'):
        p=np.array(x['pts']);print({k:v for k,v in x.items() if k!='pts'},len(p),p[0].round().tolist(),p[len(p)//2].round().tolist(),p[-1].round().tolist())
print('----')
for x in it:
    if x['body'] in('bras','avant_bras','main','poignet'):
        p=np.array(x['pts']);print(x['body'],x['n'],x['type'],x['r'],p[0].round().tolist(),p[-1].round().tolist())
S={x['n']:np.array(x['pts'],float) for x in it if x['body']=='s3' and len(x['pts'])>30}
for t in(65,66):print(t,{n:(round(np.linalg.norm(S[n]-S[t][0],axis=1).min(),1)) for n in S if n<8})
