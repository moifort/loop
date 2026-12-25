"""Real masses in the sheets that said 1 g, from volume x density."""
from commun import *
from pathlib import Path
O=Path(D).parent/'agents/principal/project'
for f,m in dict(moyeu_j1=209.5,moyeu_j2=209.5,mecanisme_j1=104.8,mecanisme_j2=104.5,axe_j3=14,mecanisme_j3=5.7,vis_s1=29).items():
    p=P/f'{f}.part.txt';t=re.sub(r'mass [\d.]+ g',f'mass {m} g',p.read_text())
    t=re.sub(r'  // rough:[^\n]*',f'  // rough: volume du modèle × densité, à peser. L’ancienne fiche disait 1 g',t);assert f'mass {m} g' in t;(O/f'{f}.part.txt').write_text(t);print(f,t[:330].split('\n')[4:8])
