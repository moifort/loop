import sys
s=open('entier.py').read();exec(s[:s.index("if __name__")])
def g(f):
    t=(P/f'{f}.txt').read_text();m=re.search(r'\n  mass ([\d.]+) g',t);return float(m[1]) if m else 0
S={'J3':[],'J4':[],'J5':[]};mob={'J3':{'bras','avant_bras','poignet','paume','doigt'},'J4':{'avant_bras','poignet','paume','doigt'},'J5':{'poignet','paume','doigt'}}
Q=dict(j1=0,j2=0,j3=0,j4=0,j5=0,j6=0,j7=0);W=pose(Q)
ax={'J3':(W['s3_1']@FR['s3_1'][0]['j3'])[:3,3],'J4':(W['bras']@FR['bras'][0]['j4'])[:3,3],'J5':(W['avant_bras']@FR['avant_bras'][0]['j5'])[:3,3]}
tip=(W['paume']@[-138 if 'capot_j3' in uses else -128,0,0,1])[:3];print('axes',{k:v.round(1).tolist() for k,v in ax.items()},'prise',tip.round(1))
for J_,l in mob.items():
    M=T=0
    for n,(f,mir) in uses.items():
        if G[n] in {G[x] for x in l}:
            m=g(f);ms=[x for x in B[f] if len(x.faces)>3]
            if not m or not ms:continue
            c=np.average([x.bounds.mean(0) if not x.is_watertight else x.center_mass for x in ms],axis=0,weights=[max(abs(x.volume),1e-3) for x in ms]);c=(W[n]@[*c,1])[:3]
            d=abs(c[0]-ax[J_][0]);M+=m;T+=m*d
            if J_=='J3' :print('  ',n,m,round(d/1000,4))
    print(J_,'masse',round(M),'g couple à vide',round(T*9.81e-6,2),'avec 500 g',round((T+500*abs(tip[0]-ax[J_][0]))*9.81e-6,2),'+15 %',round((1.15*T+500*abs(tip[0]-ax[J_][0]))*9.81e-6,2),'N·m')
