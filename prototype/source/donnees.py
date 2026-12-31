"""The 116 wires of the page: ../fils.json, from the published wiring list. python3 prototype/source/donnees.py"""
import csv, json, os
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(ICI, '../../robot')
L = [r for r in csv.DictReader(open(f'{R}/archives/prototype-20261225/agents/05-electricite/v2/schema/liaisons.csv', encoding='utf-8-sig'), delimiter=';') if r['de']]
N, F = {}, []
nombre = lambda s: float(s.replace(',', '.')) if s else 0
cles = list(L[0]); de, cde, vers, cvers = cles[1:5]
for r in csv.reader(open(f'{R}/archives/prototype-20261225/agents/05-electricite/v2/schema/liaisons.csv', encoding='utf-8-sig'), delimiter=';'):
    if r[0] == 'câble' or len(r) < 12: continue
    a, b = r[1].split('.')[0], r[3].split('.')[0]; N[a], N[b] = r[2], r[4]; F.append([r[0], r[1], r[3], r[5].replace('fil de la ', 'patte de la '), r[6], nombre(r[7]), nombre(r[8]), nombre(r[9]), r[11]])
json.dump(dict(noms=N, fils=F), open(os.path.join(ICI, '../fils.json'), 'w'), ensure_ascii=False, separators=(',', ':')); print(len(F), 'fils', len(N), 'composants', len({f[0] for f in F}), 'câbles', round(sum(f[5] for f in F), 1), 'm')
