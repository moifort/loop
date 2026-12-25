import re,sys,pathlib
d=pathlib.Path(sys.argv[1])
for a in sys.argv[2:]:
    n,w,i=a.split(':');f=d/f'{n}.part.txt';t=f.read_text();t=re.sub(r'made by print\([^)]*\)',f'made by print(walls: {w}, infill: {i})',t);f.write_text(t)
