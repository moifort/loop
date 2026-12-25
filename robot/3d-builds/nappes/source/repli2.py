import sys;sys.argv=['x',sys.argv[1],'j7']
exec(open('balaye.py').read().split("def bb(a,b)")[0])
OB=[n for n in('s1_1','s1_2','s1_3','s1_4','s2_1','s2_2','s3_1','s3_2','camera_scene','tiroir_gemini','bras','chassis') if n in uses];U_=lambda l:m3.Manifold.batch_boolean(l,m3.OpType.Add)
simp=lambda k:k.simplify(.15)
for n in OB:K(n);S[n]=simp(S[n])
main=[n for g in('poignet','paume','doigt') for n in G[g] if not n.startswith(('cables','vis'))]
for n in main:K(n);S[n]=simp(S[n])
r=[]
for a in(-131,-130,-129.5,-129):
    for b in(-95,-94,-92.5):
        for c in(-90,):
            Q=pose(dict(REP,j4=a,j5=b,j6=c));A_=U_([W(n,Q) for n in main]);F=U_([W(n,Q) for n in OB]);v=(A_^F).volume();r.append((round(A_.min_gap(F,6),2) if v<.05 else -round(v,1),a,b,c))
print(sys.argv[1],sorted(r,reverse=True)[:6])
