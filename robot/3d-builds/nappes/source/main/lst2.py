import json,sys,hashlib,os,glob
t=open('/Users/thibaut/.claude/projects/-Users-thibaut-Code-loop/c67e2849-be15-4df0-85cd-99a9eba96080/tool-results/mcp-claude-artifacts-toolu_01PJQie7juwdfe8Xc4hr2bnm.txt').read()
i=t.index('{"auth');j=json.JSONDecoder().raw_decode(t[i:])[0]
F={f['path']:f for f in j['files']}
print(j.get('version'),len(F));
for p,f in F.items():
    if not f.get('of_type') and not 'cables_j' in p:print(p,f.get('size'),end=' | ')
print()
for d in('base34','base'):
    for f in sorted(glob.glob(d+'/*')):
        h=hashlib.sha256(open(f,'rb').read()).hexdigest();q='project/'+os.path.basename(f)
        print(d,os.path.basename(f),'absent' if q not in F else 'pareil' if F[q].get('sha256')==h else 'CHANGÉ')
print([p for p,f in F.items() if f.get('of_type')])
t=open('/Users/thibaut/.claude/projects/-Users-thibaut-Code-loop/c67e2849-be15-4df0-85cd-99a9eba96080/tool-results/mcp-claude-artifacts-toolu_01Wu9VnQrQxjYZXP4kGEaCkN.txt').read()
G={f['path']:f for f in json.JSONDecoder().raw_decode(t[t.index('{"auth'):])[0]['files']}
print('DIFF',[(p,'nouveau' if p not in G else 'modifié') for p in F if p not in G or F[p].get('sha256')!=G[p].get('sha256')],[p for p in G if p not in F])
