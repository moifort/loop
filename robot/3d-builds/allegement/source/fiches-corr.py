"""Sliced masses and real printing directions in the sheets of the merged project. PROJ=neuf/project, writes in place."""
from commun import *
F=dict(s1_1=(286,None),s1_2=(169,'Imprimer debout, la coupe du bas à plat'),s1_3=(168,'Imprimer debout, la coupe du bas à plat'),s1_4=(231,None),s2_1=(409,'Imprimer debout sur la face plate du moyeu, 241 mm, supports'),s2_2=(168,None),
 s3_2=(258,None),s3_1=(323,'Imprimer debout ; supports sous les deux lèvres de la goulotte'),bras=(125.8,'Imprimer debout, le long du bras, avec bordure'),bras_2=(111.2,'Imprimer debout, le long du bras, avec bordure'),avant_bras=(69.2,None),avant_bras_2=(69.7,'Imprimer debout, le long du bras, avec bordure'),support_avant_gauche=(32,None),
 couvercles_bras=(10.8,'Deux pièces : « Séparer en objets » dans Bambu Studio, debout avec bordure'),couvercles_avant_bras=(8.5,'Deux pièces : « Séparer en objets » dans Bambu Studio, debout avec bordure'))
for n,(g,note) in F.items():
    p=P/f'{n}.part.txt';t=p.read_text();t,c=re.subn(r'mass [\d.]+ g',f'mass {g} g',t);assert c==1,n
    t=re.sub(r'(// Bambu Studio[^:\n]*: )\d+ g, sans supports',rf'\g<1>{g} g, sans supports',t)
    if note and note not in t:t=t.replace('  mass ',f'  // {note}\n  mass ',1)
    p.write_text(t)
