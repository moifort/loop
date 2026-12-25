"""Mass and centre of mass of every new part of the base, from geo.pkl and the masses of ecrire.py: the figures equilibre.py uses.
./run.sh masses.py"""
import pickle, sys, trimesh, numpy as np, re
D = pickle.load(open('geo.pkl','rb')); G, H = D['G'], D['H']
src = open('ecrire.py').read(); P = {}
for m in re.finditer(r"^ '(\w+)': \(.*?, (G|H)\['(\w+)'\], (\d+), '", src, re.M): P[m[1]] = ((G if m[2]=='G' else H)[m[3]], int(m[4]))
T = {}
for n,(l,g) in P.items():
    v = c = 0
    for a, V, F, col in l:
        t = trimesh.Trimesh(V, F, process=False); v += abs(t.volume); c = c + abs(t.volume)*t.center_mass
    T[n] = (g, c/v); print(f'{n:22s} {g:5d}', (c/v).round(1))
def som(S): m = sum(g for g,_ in S); return m, (sum(g*c for g,c in S)/m).round(1)
print('batterie et sa queue', som([T['batterie'],T['ruban_batterie'],T['faisceau_batterie']])); print('tout le reste', som([v for k,v in T.items() if k not in ('batterie','ruban_batterie','faisceau_batterie','sangles')]))
