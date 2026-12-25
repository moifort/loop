"""Runs a list of assembly steps and checks each one the way it is taken apart (same moves, reversed).
./run.sh verifie.py steps.py [first last] [--mains]      writes steps.json next to it
A step: dict(id, titre, banc=None|'name', mob=[parts], poser='bench name', vis=[screws], gaines=[sheath names of traces() or cable parts], prises=[dict(nom, p, d, large, epais, long, travers)],
             pose='deplie', chemin=[directions to try first], deux_mains=False, libre=False, tient='what holds it before the screws', note='')
banc: the step happens on the table, in any orientation (no floor, no elbow limit); 'poser' puts a finished bench group on the robot.
libre=True: the straight-move check is skipped (flexible part, clip, glue); say why in note.
trajet=[('t', [dx, dy, dz]) or ('r', x, z, degrees), ...]: the way out is given, move by move (straight, or turning around an axis along Y), and followed on the exact solids; clip = mm3 a soft catch may bite (default 3), recule={part: [dx, dy, dz]} moves one part first"""
import sys, json, time, importlib.util; from atelier import *; import atelier as At
def charge(f): s = importlib.util.spec_from_file_location('etapes', f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def propre(o):
    if isinstance(o, dict): return {str(a): propre(b) for a, b in o.items() if a not in ('q', 'arcs', 'R', 'o', 'axe', 'q', 'k')}
    if isinstance(o, (list, tuple)): return [propre(x) for x in o]
    if isinstance(o, np.ndarray): return o.round(3).tolist()
    return o.item() if isinstance(o, np.generic) else o if isinstance(o, (str, int, float, bool, type(None))) else str(o)
def etats(L, depart=()):
    """state before and after every step"""
    robot = list(depart); bancs = {}
    for e in L:
        T = bancs.setdefault(e['banc'], []) if e.get('banc') else robot; mob = TAB(e.get('mob', [])) + (bancs.get(e['poser'], []) if e.get('poser') else []); vis = TAB(e.get('vis', [])); avant = list(T); T += [n for n in mob + vis if n not in T]; yield e, avant, mob, vis, list(T)
def suit(E, mob, e):
    """largest overlap with each part along the given way out"""
    S = [(n, E.sol(n).translate(e.get('recule', {}).get(n, [0, 0, 0]))) for n in mob]; T = {}; hors = set(mob); M = np.eye(4)
    def pas(P):
        for n, k in S:
            for a, v in heurte(E, k.transform(P[:3]), hors, .3).items(): T[a] = max(T.get(a, 0), round(v, 1))
    for g in e['trajet']:
        if g[0] == 't': d = np.array(g[1], float); L = np.linalg.norm(d); Q = [np.r_[np.c_[np.eye(3), d * t / L], [[0, 0, 0, 1]]] for t in np.unique(np.r_[np.arange(.5, min(L, 30), 1.5), np.arange(30, L, 8), L])]
        else:
            Q = []
            for a in np.unique(np.r_[np.arange(.5, min(abs(g[3]), 6), .5), np.arange(6, abs(g[3]), 2), abs(g[3])]) * np.sign(g[3]): R = Ro.from_euler('y', a, degrees=True).as_matrix(); c = np.array([g[1], 0, g[2]], float); Q.append(np.r_[np.c_[R, c - R @ c], [[0, 0, 0, 1]]])
        for q in Q: pas(q @ M)
        M = Q[-1] @ M
    return T
def verifie(e, avant, mob, vis, apres, mains=False):
    t0 = time.time(); sol = At.table; r = dict(id=e['id'], titre=e['titre'], pb=[]); pose = e.get('pose', 'deplie'); E = Etat(['a^'], pose); E.n = [n for n in apres if n not in vis]; F = Etat(['a^'], pose); F.n = apres; dur = [n for n in mob if not est_souple(n)]
    if dur and e.get('trajet'): r['trajet'] = t = suit(E, dur, e); max(t.values(), default=0) <= e.get('clip', 3) or r['pb'].append('touche en sortant : ' + str(t)[:300])
    if dur and not e.get('libre') and not e.get('trajet') and avant: r['sortie'] = c = chemin(E, dur, dirs=None, plus=[np.array(d, float) / np.linalg.norm(d) for d in e.get('chemin', [])]); c['ok'] or r['pb'].append('bloqué : ' + str(c.get('bloque') or c['presque'])[:300])
    r['masse'] = round(sum(masse(n) for n in mob)); d = np.array(r['sortie']['chemin'][0][0]) if r.get('sortie', {}).get('chemin') else np.array([0, 0, 1.])
    if dur and avant and (e['deux_mains'] if 'deux_mains' in e else r['masse'] > 900): r['deux_mains'] = m = deux_mains(E, dur, d); m['ok'] or r['pb'].append('pas de place pour deux mains : ' + str(m['gene'])[:200])
    elif dur and avant and mains and not e.get('libre'): r['prise'] = g = saisir(E, dur, d); g['ok'] or r['pb'].append(f"pas de prise à deux doigts ({g.get('bilan', 'aucune face')})")
    r['vis'] = []
    for n in vis:
        for v in vis_de(F, n):
            a = acces(F, v); o = dict(nom=n, M=v.m, L=round(v.L), p=v.p.round(1).tolist(), d=v.d.round(3).tolist(), tete=round(v.tete, 1), **{k: a[k] for k in ('ok', 'outil', 'vis_sort', 'arc') if k in a}); r['vis'].append(o)
            if not a['ok'] or a.get('vis_sort') is False: r['pb'].append(f'vis {n} : ' + str(a.get('gene') or 'ne peut pas ressortir')[:200])
            elif mains and a.get('outil') in OUTILS:
                g = geste_vis(F, v, a['outil']); g['ok'] or (g := geste_vis(F, v, a['outil'], gauche=True)); o['main'] = dict(ok=g['ok'], arc=g['arc'], gauche=g['gauche']); g['ok'] or r['pb'].append(f"vis {n} : la main ne tourne pas ({g['bilan']})")
    r['gaines'] = []
    for n in e.get('gaines', []):
        k = [(n, None, (np.array(traces()[n][0]), traces()[n][1]))] if n in traces() else [(m, F.sol(m), None) for m in TAB(n)]
        for m, k_, axe in k: g = goulotte(E, k_, hors=[x for x in E.n if est_souple(x)] + TAB(e.get('hors_gaine', [])), axe=axe); r['gaines'].append(dict(nom=m, **g)); (g['doigt'] < 40 or g['tunnels'] and max(x[0] for x in g['tunnels']) > 25) and r['pb'].append(f"gaine {m} : ouverte {g['ouvert']} %, doigt {g['doigt']} %, tunnels {g['tunnels']}")
    r['prises'] = []
    for p in e.get('prises', []):
        k = fiche(**{a: b for a, b in p.items() if a != 'nom'}); g = saisir(F, k, p['d'], hors=[n for n in F.n if n.startswith('prise')]) if mains else dict(ok=None); r['prises'].append(dict(p, ok=g['ok'], bilan=g.get('bilan'))); g['ok'] is False and r['pb'].append(f"prise {p['nom']} : doigts trop gros ({g.get('bilan')})")
    r['s'] = round(time.time() - t0, 1); return r
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; m = charge(a[0]); i0, i1 = (int(a[1]), int(a[2])) if len(a) > 2 else (0, 999); R = []; mains = '--mains' in sys.argv; tb, cd = At.table, At.coude
    for i, (e, *x) in enumerate(etats(m.ETAPES, getattr(m, 'DEPART', ()))):
        if not i0 <= i <= i1: continue
        At.table, At.coude = (tb, cd) if not e.get('banc') else ((lambda p: np.full(p.shape[:-1], 99.)), (lambda R, o, **k: None)); r = verifie(e, *x, mains=mains); R.append({**propre(e), **propre(r)}); print(f"{'OK ' if not r['pb'] else 'PB '}{e['id']:5s}{e['titre'][:70]:70s} {r['masse']:6d} g  " + (' puis '.join(f'{NOMD(np.array(d))} {t:.0f}' for d, t in r['sortie']['chemin']) if 'sortie' in r else 'suivi ' + str(r['trajet']) if 'trajet' in r else '-') + f"  vis {len(r['vis'])}  {r['s']} s", *('      ' + p for p in r['pb']), sep='\n', flush=True)
    manque = sorted(set(TOUT) - {n for e, a_, b, c, d in etats(m.ETAPES, getattr(m, 'DEPART', ())) for n in d}); f = os.path.splitext(a[0])[0] + (f'-{i0}-{i1}' if i1 < 999 else '') + ('-mains' if mains else '') + '.json'; json.dump(R, open(f, 'w'), indent=1, ensure_ascii=False); print(f'{len(R)} étapes, {sum(bool(r["pb"]) for r in R)} avec problème ; pièces jamais posées : {len(manque)}', ' '.join(manque)[:600])
