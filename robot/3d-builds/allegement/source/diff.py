import pickle,sys
W=sys.argv[1];
for p in sys.argv[2:]:
    a=pickle.load(open(f'{W}/ctl/live-{p}.pkl','rb'));b=pickle.load(open(f'{W}/ctl/neuf-{p}.pkl','rb'))
    print('##',p,'total avant',round(sum(a.values())),'après',round(sum(b.values())))
    for k,v in sorted(b.items(),key=lambda t:-(t[1]-a.get(t[0],0))):
        if v-a.get(k,0)>.5:print('  +',k,round(a.get(k,0),1),'->',round(v,1))
