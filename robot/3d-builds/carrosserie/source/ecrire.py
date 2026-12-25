"""Helpers to write parts and edit the assembly and the tab of the new version."""
from outils import *
import json,re
N=W/'neuf/project'
def pose(o=(0,0,0)):return f'  frame o = place(origin: [{o[0]}, {o[1]}, {o[2]}], z: [0, 0, 1], x: [1, 0, 0])\n'
def part(nom,titre,mat,fab,coul,corps,masse,note,cadres='',dens=None):
    """corps : [(alias, solide, couleur)] ou un solide"""
    if isinstance(corps,m3.Manifold):corps=[('corps',corps,None)]
    if len(corps)>1 and not dens:dens=f'{masse/sum(abs(k.volume()) for _,k,_ in corps):.7f}';note+=f'. {masse:.4g} g'
    t=f'partdown 2\npart "{titre}" {{\n  material "{mat}"'+(f' (density: {dens} g/mm3)' if dens else '')+f'\n  {fab}\n  color "{coul}"\n  // {note}\n'+(f'  mass {masse:.4g} g\n' if len(corps)==1 else '')+'\n'
    for a,k,c in corps:
        f=nom if len(corps)==1 else f'{nom}_{a}'
        save(k,N/f'{f}.stl.txt');t+=f'  {a} = import("{f}.stl")\n'
    t+=''.join(f'  color {a} "{c}"\n' for a,k,c in corps if c)
    (N/f'{nom}.part.txt').write_text(t+'\n'+pose()+cadres+'}\n')
def retirer(*noms):
    s=(N/'main.asm.txt').read_text();j=(N/'try_it.tab.txt').read_text();j=json.loads(j)
    for n in noms:
        s=re.sub(rf'^  (use {n} =|joint pose_{n} =).*\n','',s,flags=re.M)
        j['design']['flexible']=[x for x in j['design']['flexible'] if x!=n];j['design']['standIns'].pop(n,None)
        f=N/f'{n}.part.txt'
        if f.exists() and f'"{n}.part"' not in s:
            for q in re.findall(r'import\("([^"]+)\.stl"\)',f.read_text()):(N/f'{q}.stl.txt').unlink(missing_ok=True)
            f.unlink()
    (N/'main.asm.txt').write_text(s);(N/'try_it.tab.txt').write_text(json.dumps(j,ensure_ascii=False))
def ajouter(nom,parent,apres,fichier=None,souple=True):
    s=(N/'main.asm.txt').read_text();j=json.loads((N/'try_it.tab.txt').read_text())
    if not re.search(rf'^  use {nom} =',s,re.M):
        s,a=re.subn(rf'^(  use {apres} = .*\n)',rf'\1  use {nom} = part("{fichier or nom}.part")\n',s,flags=re.M)
        s,b=re.subn(rf'^(  joint pose_{apres} = .*\n)',rf'\1  joint pose_{nom} = fixed({parent}.o, {nom}.o, same_way: true)\n',s,flags=re.M);assert a and b,nom
    if souple:
        if nom not in j['design']['flexible']:j['design']['flexible'].append(nom)
        j['design']['standIns'].setdefault(nom,[])
    (N/'main.asm.txt').write_text(s);(N/'try_it.tab.txt').write_text(json.dumps(j,ensure_ascii=False))
def cyl(d,a,b,n=48):
    a,b=np.array(a,float),np.array(b,float);v=b-a;L=np.linalg.norm(v);k=m3.Manifold.cylinder(L,d/2,d/2,n)
    z=v/L;x=np.cross([0,0,1],z);x=np.array([1,0,0]) if np.linalg.norm(x)<1e-9 else x/np.linalg.norm(x);y=np.cross(z,x)
    return k.transform(np.c_[x,y,z,a])
def bx(x0,x1,y0,y1,z0,z1):return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def gr(m,e):return U([m]+[m.translate([s*e*(i==j) for j in range(3)]) for i in range(3) for s in(1,-1)])
def noms(p,d=N):return re.findall(r'import\("([^"]+)\.stl"\)',(d/f'{p}.part.txt').read_text())
def P(p,d=N):return U([solid(d,n) for n in noms(p,d)])
big=lambda m:max(m.decompose(),key=lambda q:q.volume())
