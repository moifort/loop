import pickle,sys
for f in('../agents/solidite/s3.pkl','../agents/socle/neuf.pkl'):
    d=pickle.load(open(f,'rb'));print(f,type(d),{k:(type(v).__name__, [getattr(x,'shape',None) for x in v] if isinstance(v,(tuple,list)) else '') for k,v in d.items()} if isinstance(d,dict) else '')
