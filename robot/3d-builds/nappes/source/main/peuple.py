"""Fill a local copy of the live version from files already on this machine, checked by checksum."""
import json,sys,hashlib,glob,os,shutil
t=open(sys.argv[1]).read();j=json.JSONDecoder().raw_decode(t[t.index('{"auth'):])[0]
F={f['path']:f for f in j['files']};D='complet';H={}
for d in glob.glob('/private/tmp/claude-501/*/*/scratchpad/**/project',recursive=True)+glob.glob('/private/tmp/claude-501/s/*/scratchpad/**/project',recursive=True):
    for f in os.listdir(d):H.setdefault('project/'+f,[]).append(d+'/'+f)
for d in glob.glob('/private/tmp/claude-501/*/*/scratchpad/**/artifact-type',recursive=True)+glob.glob('/private/tmp/claude-501/s/*/scratchpad/**/artifact-type',recursive=True):
    for b,_,l in os.walk(d):
        for f in l:q=os.path.join(b,f);H.setdefault('artifact-type'+q[len(d):],[]).append(q)
m=[]
for p,f in F.items():
    o=f'{D}/{p}';ok=lambda q:os.path.getsize(q)==f.get('size') and hashlib.sha256(open(q,'rb').read()).hexdigest()==f['sha256']
    if os.path.exists(o) and ok(o):continue
    q=next((q for q in H.get(p,[]) if ok(q)),None)
    if q:os.makedirs(os.path.dirname(o),exist_ok=True);shutil.copy(q,o)
    else:m.append((p,f.get('size')))
print('manquants',m)
