"""assembler.py base out: takes a 3D Builds project, puts the new hand in it (parts, sheets, assembly lines)."""
import sys,shutil,subprocess,re
from pathlib import Path
B,O=map(Path,sys.argv[1:3]);G=json=None
if O.exists():shutil.rmtree(O)
shutil.copytree(B,O);subprocess.run(['./run.sh','ecrire.py',str(O)],check=True)
for x in Path('fiches').glob('*.part.txt'):shutil.copy(x,O/x.name)
a=(O/'main.asm.txt').read_text()
def r(x,y):
    global a
    assert a.count(x)==1,(x,a.count(x));a=a.replace(x,y)
def apres(motif,ligne):
    global a
    m=re.findall(motif,a);assert len(m)==1,(motif,m);a=a.replace(m[0],m[0]+'\n'+ligne)
apres(r'(?m)^  use paume = .*$','  use gant_fixe = part("gant_fixe.part")')
apres(r'(?m)^  use doigt = .*$','  use gant_mobile = part("gant_mobile.part")')
apres(r'(?m)^  joint pose_moteur_j7 = .*$','  joint pose_gant_fixe = fixed(paume.o, gant_fixe.o, same_way: true)')
apres(r'(?m)^  joint j7 = .*$','  joint pose_gant_mobile = fixed(doigt.o, gant_mobile.o, same_way: true)')
r('joint j7 = revolute(paume.j7, doigt.j7, same_way: true, limit: 0..60 deg','joint j7 = revolute(paume.j7, doigt.j7, same_way: true, limit: 0..80 deg')
r('joint j5 = revolute(avant_bras.j5, poignet.j5, same_way: true, limit: -95..95 deg','joint j5 = revolute(avant_bras.j5, poignet.j5, same_way: true, limit: -100..95 deg')
a=re.sub(r'(pose replie = \[.*?)j5: -95 deg','\\1j5: -100 deg',a)
t=(O/'try_it.tab.txt').read_text();n=t.count('"start": -95')+t.count('"drive": "j5", "to": -95');assert n==2,n
(O/'try_it.tab.txt').write_text(t.replace('"start": -95','"start": -100').replace('"drive": "j5", "to": -95','"drive": "j5", "to": -100'))
(O/'change.json').write_text('{"title": "Pince redessinée, gants souples", "reason": "La pince éjectait les objets de plus de 45 mm et son doigt cassait au couple maximal."}\n')
(O/'main.asm.txt').write_text(a);print('écrit',O)
