# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy"]
# ///
"""Can Nano still be built and repaired? Catalogue check `montage`.
uv run --no-project 3d-builds/montage/source/controle.py            the sequence against its last full run (resultats.json), then, if the 3D project is on this machine, every way out again and every way in as drawn, and whether every part stays in place (about three minutes)
... controle.py --write                                             keeps the last full run with hands (out/seq/*-mains*.json) as resultats.json"""
import glob, hashlib, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path
ICI = Path(__file__).resolve().parent; os.chdir(ICI); sys.path.insert(0, str(ICI)); import sequence as SQ
PROJET = Path(os.environ.get('A', ICI.parents[2] / 'archives/montage-20261225')) / 'neuf/project'; F = ICI / 'resultats.json'
empreinte = lambda e: hashlib.md5(json.dumps({k: v for k, v in e.items() if k not in ('note', 'titre', 'tient')}, sort_keys=True, default=str).encode()).hexdigest()[:10]
def vis(q): return [(int(m[0]), m[1]) for m in (re.match(r'(\d+) (.+)', x).groups() for x in re.split(r', (?=\d+ )', q))] if q else []
def court(r):
    o = dict(pb=r['pb'], masse=r['masse']); p = r.get('prise') or {}
    if p.get('par') or p.get('juste'): o['main'] = p.get('par') or p.get('juste')
    if r.get('deux_mains'): o['main'] = 'deux mains'
    if r.get('vis'): o['vis'] = [dict(nom=v['nom'], outil=v.get('outil'), arc=(v.get('main') or {}).get('arc')) for v in r['vis'] if isinstance(v, dict)]
    if r.get('prises'): o['prises'] = {p['nom']: p.get('par') for p in r['prises']}
    return o
if '--write' in sys.argv:
    M = {e['id']: e for f in sorted(glob.glob('out/seq/sequence-*-mains.json')) for e in json.load(open(f))}; R = {k: v for f in sorted(glob.glob('out/seq/reparations-mains*.json')) for k, v in json.load(open(f)).items()}
    F.write_text(json.dumps(dict(etapes={e['id']: dict(cle=empreinte(e), **court(M[e['id']])) for e in SQ.ETAPES}, reparations={k: [dict(titre=x['titre'], **court(x)) for x in v] for k, v in R.items()}), ensure_ascii=False, indent=0) + '\n'); print('écrit', F.name)
T = json.loads(F.read_text()); L = T['etapes']; mal = []
vieux = [e['id'] for e in SQ.ETAPES if L.get(e['id'], {}).get('cle') != empreinte(e)]; vieux and mal.append(f'étapes changées depuis le dernier essai avec les mains : {" ".join(vieux)}')
mal += [f'{k} : {p}' for k, r in L.items() for p in r['pb']] + [f'{k}, {x["titre"]} : {p}' for k, v in T['reparations'].items() for x in v for p in x['pb']]
C = Counter()
for e in SQ.ETAPES:
    n = sum(a for a, _ in vis(e.get('quoi', ''))); [C.update({t: a}) for a, t in vis(e.get('quoi', ''))]
    d = len(L.get(e['id'], {}).get('vis', []))
    if d and d != n and e['id'] != '1.1': mal.append(f'{e["id"]} : {n} vis annoncées, {d} dessinées')
print(f'{len(SQ.ETAPES)} étapes, {len(SQ.SACHETS)} sachets, {sum(C.values())} vis et écrous ; {len(T["reparations"])} réparations, {sum(map(len, T["reparations"].values()))} opérations')
def tetes():
    """the page and the booklet: every screw must leave on the side of its head, every nut upwards"""
    import base64, zlib, numpy as np; t = (ICI.parent / 'schema.html').read_text(); lit = lambda i: re.search(rf'<script id="{i}"[^>]*>(.*?)</script>', t, re.S)[1]; D = json.loads(lit('d')); g = np.frombuffer(zlib.decompress(base64.b64decode(lit('g').strip()), -15), np.uint8).astype(int); n = sum(x[1] for x in D['geo']); V = np.zeros((n, 3)); P = {}; a = 0
    for k in range(3): z = g[2 * k * n:(2 * k + 1) * n] | g[(2 * k + 1) * n:(2 * k + 2) * n] << 8; V[:, k] = np.cumsum((z >> 1) ^ -(z & 1))
    V = ((V + 32768) % 65536 - 32768) / 10
    for i, x, *_ in D['geo']: P.setdefault(i, []).append(V[a:a + x]); a += x
    vu = 0
    for e in D['etapes'] + [o for r in D['rep'] for o in r['ops']]:
        for i, s, *_ in e['v']:
            v = np.concatenate(P[i]); s = np.array(s, float) / np.linalg.norm(s); h = v @ s; r = np.linalg.norm(np.cross(v - (v.max(0) + v.min(0)) / 2, s), axis=1); b = np.ptp(h) * .18; k = r[h > h.max() - b].max() - r[h < h.min() + b].max(); nom = D['noms'][i]; vu += 1          # head wider than the point
            if k < -.6 or nom in ECROUS and s[2] < .99: mal.append(f"schéma, {e.get('i') or e['t']} : {nom} sort du mauvais côté")
    print(f'{vu} vis du schéma : la tête sort la première' if not any('mauvais côté' in m for m in mal) else 'vis du schéma à l’envers')
ECROUS = {f'visserie_socle#{i}' for i in range(14, 20)}; tetes()
if PROJET.exists():
    os.makedirs('out/controle', exist_ok=True); P = []
    for a, b in ((0, 13), (14, 31), (32, 54), (55, 200)):
        d = Path(f'out/controle/{a}'); d.mkdir(exist_ok=True); (d / 'sequence.py').write_text((ICI / 'sequence.py').read_text()); P.append((d, subprocess.Popen(['./run.sh', 'verifie.py', f'{d}/sequence.py', str(a), str(b)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)))
    n = 0
    for d, p in P:
        t = p.communicate()[0]; p.returncode and mal.append(f'{d} : arrêt en erreur'); n += len(re.findall(r'(?m)^(?:OK|PB) ', t)); mal += re.findall(r'(?m)^PB .*\n(?:      .*\n?)*', t); m = re.search(r'jamais posées : (\d+)', t); m and m[1] != '0' and mal.append(f'{m[1]} pièces jamais posées')
    q = subprocess.run(['./run.sh', 'arrivees.py'], capture_output=True, text=True); q.returncode and mal.append('arrivees.py : arrêt en erreur'); a = re.findall(r'(?m)^OK ', q.stdout); mal += re.findall(r'(?m)^PB .*', q.stdout)
    print(f'{n} sorties refaites sur le projet 3D, {len(a)} arrivées dessinées sans traverser une pièce')
    q = subprocess.run(['./run.sh', 'tenu.py'], capture_output=True, text=True); a = re.findall(r'(?m)^PB .*', q.stdout); mal += a; q.returncode and not a and mal.append('tenu.py : arrêt en erreur'); print('tenue des pièces :', (q.stdout.splitlines() or ['rien'])[0])          # nothing comes out alone
else: print('projet 3D absent de cette machine : sorties non refaites')
print('\n'.join(mal) or 'OK : tout se monte, tout ressort'); sys.exit(bool(mal))
