"""Printable booklet: ../plans.pdf, one drawing per step, from the checked page ../schema.html (run page.py first).
python3 plans.py"""
import re, subprocess, tempfile, time; from pathlib import Path
ICI = Path(__file__).resolve().parent; page = (ICI.parent / 'schema.html').read_text(); g = (ICI / 'plans.html').read_text()
def bloc(a, b):
    i = page.index(a); return page[i:page.index(b, i)]
def donnee(i): return re.search(rf'<script id="{i}"[^>]*>(.*?)</script>', page, re.S)[1]
def contraste(t):
    """paper needs more shading and more inner lines than a screen"""
    for a, b in (('.62+.30*n.z+.20*dot', '.50+.36*n.z+.34*dot'), ('smoothstep(.72,.45,dot(n,m))*.75', 'smoothstep(.84,.6,dot(n,m))*.8')): assert a in t; t = t.replace(a, b)
    return t
lit = bloc('async function lit(){', 'const ancre='); assert 'va(pas,true);' in lit
for k, v in {'/*VUE*/': contraste(bloc('const $=i=>', '/* ---- words */')), '/*MOTS*/': bloc('const OUT=', '\n'), '/*LIT*/': lit.replace('va(pas,true);', ''), '/*VERSION*/': 'Version du ' + time.strftime('%d/%m/%Y'), '/*DATA*/': donnee('d'), '/*GEO*/': donnee('g')}.items():
    assert k in g, k; g = g.replace(k, v)
f = ICI / 'out/plans.html'; f.write_text(g); s = ICI.parent / 'plans.pdf'
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', f'--user-data-dir={d}', '--use-angle=metal', '--enable-logging=stderr', '--no-pdf-header-footer', '--virtual-time-budget=60000', f'--print-to-pdf={s}', f.as_uri()], capture_output=True, text=True, timeout=600)
print('\n'.join(re.findall(r'PLANS [^\n]*', r.stderr)) or r.stderr[-1500:]); print(s.stat().st_size // 1024, 'Ko')
