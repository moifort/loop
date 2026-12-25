"""The film of the assembly, with the tool at every screw: ../film.mp4, from the checked page ../schema.html.
Before: ./run.sh film_outils.py and FIN=8 ./run.sh scene_schema.py out/film/scene.npz
python3 film_montage.py                      the whole film (about 5 minutes, 3 slices at once, near 40 MB)
python3 film_montage.py voir [steps] t,t,t   single pictures in out/film/vues, at frame t; steps = 5.4,9.7 to look at a few steps only
python3 film_montage.py plan                 length, chapters and first frame of every step"""
import http.server, json, re, subprocess, sys, tempfile, threading, time; from pathlib import Path; from urllib.parse import parse_qs, urlparse
ICI = Path(__file__).resolve().parent; O = ICI / 'out/film'; page = (ICI.parent / 'schema.html').read_text(); g = (ICI / 'film_montage.html').read_text(); pl = (ICI / 'plans.html').read_text(); IPS = 30
def bloc(t, a, b): i = t.index(a); return t[i:t.index(b, i)]
def donnee(i): return re.search(rf'<script id="{i}"[^>]*>(.*?)</script>', page, re.S)[1]
VUE = bloc(page, 'const $=i=>', '/* ---- words */'); r_ = lambda k: f'length(vec3(V[0][{k}],V[1][{k}],V[2][{k}]))'
for a, b in (('out vec3 w;void main(){vec4 q=V*(M*vec4(p*.1,1.));w=q.xyz;', f'out vec3 w;void main(){{vec4 q=V*(M*vec4(p*.1,1.));w=vec3(q.x/{r_(0)},q.y/{r_(1)},-q.z/{r_(2)});'),          # true slopes, whatever the zoom: the camera moves
             ('.62+.30*n.z+.20*dot', '.58+.32*n.z+.28*dot')): assert a in VUE, a; VUE = VUE.replace(a, b)
for k, v in {'/*VUE*/': VUE, '/*MOTS*/': '', '/*DISPOSE*/': bloc(pl, 'const nu_=', '\n') + '\n' + bloc(pl, '/* a plug that goes in', '/* separate blocks'), '/*DATA*/': donnee('d')}.items(): assert k in g, k; g = g.replace(k, v)
def scene():
    """out/film/scene.npz (FIN=8 ./run.sh scene_schema.py out/film/scene.npz) as two arrays the page reads as they are"""
    code = "import numpy as np, json, sys; Z = np.load('scene.npz'); D = json.loads(sys.stdin.read()); I = {n: i for i, n in enumerate(D)}; V = Z['V'].astype(np.int16).tobytes(); V += b'\\0' * (-len(V) % 4); open('scene.bin', 'wb').write(V + Z['F'].astype(np.uint32).tobytes()); json.dump(dict(nv=len(Z['V']), nf=len(Z['F']), o=len(V), geo=[[I[n], a, b, c] for n, c, a, b in zip(Z['noms'].tolist(), Z['coul'].tolist(), Z['nv'].tolist(), Z['I'].tolist())]), open('scene.json', 'w'))"
    subprocess.run(['uv', 'run', '-q', '--no-project', '--with', 'numpy', 'python', '-c', code], input=json.dumps(json.loads(donnee('d'))['noms']), text=True, cwd=O, check=True)
if not (O / 'scene.bin').exists() or (O / 'scene.bin').stat().st_mtime < (O / 'scene.npz').stat().st_mtime: scene()
(O / 'film.html').write_text(g); (O / 'vues').mkdir(exist_ok=True); FF, FINI, ERR = {}, {}, []
class S(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def __init__(s, *a, **k): super().__init__(*a, directory=str(O), **k)
    def log_message(s, *a): pass
    def do_POST(s):
        u = urlparse(s.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}; b = s.rfile.read(int(s.headers['Content-Length'])); k = u.path.strip('/')
        if k == 'f': FF[q['n']].stdin.write(b)
        elif k == 'image': (O / f"vues/{int(q['t']):05d}.jpg").write_bytes(b)
        elif k == 'plan': (O / 'plan.json').write_bytes(b)
        elif k == 'fin': t = b.decode(); ('ERREUR' in t) and ERR.append(t); FINI[q.get('n', '')] = t
        s.send_response(200); s.send_header('Content-Length', '0'); s.end_headers()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), S); threading.Thread(target=srv.serve_forever, daemon=True).start()
def chrome(q): d = tempfile.mkdtemp(prefix='film-'); return subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', f'--user-data-dir={d}', '--use-angle=metal', '--no-first-run', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--remote-debugging-port=0', f'http://127.0.0.1:{srv.server_port}/film.html?{q}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def attend(P, noms, delai):
    t = time.time()
    while not ERR and not all(n in FINI for n in noms):
        time.sleep(.3)
        if time.time() - t > delai: ERR.append('trop long'); break
    for p in P: p.terminate()
    if ERR: sys.exit('\n'.join(ERR))
a = sys.argv[1:]
if a and a[0] == 'voir': attend([chrome(f'voir={a[-1]}' + (f'&etapes={a[1]}' if len(a) > 2 else '') + '&plan')], [''], 180); print(FINI['']); sys.exit()
attend([chrome('plan')], [''], 300); D = json.loads((O / 'plan.json').read_text()); N = D['t']; print(N, 'images,', f'{N // IPS // 60} min {N // IPS % 60} s')
if a and a[0] == 'plan': sys.exit()
K = 3; B = [round(N * i / K) for i in range(K + 1)]; FINI.clear(); t0 = time.time()
for i in range(K): FF[str(i)] = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', str(IPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '30', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-threads', '3', str(O / f'{i}.mp4')], stdin=subprocess.PIPE)
attend([chrome(f'part={B[i]}-{B[i + 1]}&n={i}') for i in range(K)], list(map(str, range(K))), 5400)
for f in FF.values(): f.stdin.close(); f.wait()
(O / 'liste.txt').write_text(''.join(f"file '{i}.mp4'\n" for i in range(K))); C = D['chap']; (O / 'chap.txt').write_text(';FFMETADATA1\ntitle=Monter Nano\n' + ''.join(f'[CHAPTER]\nTIMEBASE=1/{IPS}\nSTART={x}\nEND={C[i + 1][0] if i + 1 < len(C) else N}\ntitle={n}\n' for i, (x, n) in enumerate(C)))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', O / 'liste.txt', '-i', O / 'chap.txt', '-map', '0', '-map_metadata', '1', '-c', 'copy', '-movflags', '+faststart', ICI.parent / 'film.mp4'], check=True); print((ICI.parent / 'film.mp4').stat().st_size // 1024, 'Ko,', f'{time.time() - t0:.0f} s')
