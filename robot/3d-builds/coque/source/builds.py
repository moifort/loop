"""The 3D Builds page « Nano S, prototype » with the shell and the charging station. ./run.sh builds.py DEST
DEST: a copy of the prototype's project (PROJ), changed in place: shell parts, moves of dispo.py, clear frame, orange sleeves, station. The prototype itself is not touched."""
from formes import *
import dispo, base64, shutil
from outils import save
from pathlib import Path
STATION = Path(ICI) / '../../recharge/station/project'
CLAIR = ('s1_', 's2_', 's3_', 'bras', 'avant_bras', 'couvercle', 'capot_j3', 'capot_j4', 'berceau_batterie', 'platine', 'support_avant', 'support_arret', 'support_hub', 'tiroir_gemini')     # printed in clear filament, as in givre_rendu.py
GAINES = ('gaine_s', 'cables_s2', 'cables_s3', 'cables_bras', 'cables_avant_bras', 'cables_poignet', 'cables_main', 'cables_j')
PETG, VIEUX = 'material "Translucent PETG" (density: 0.00127 g/mm3)', 'material "PETG"'
ZONE = dict(socle='Socle', s1='S1', s2='S2', s3='S3', joue='Épaule', bras='Bras', avant='Avant-bras', disque='Coude')
MOTS = dict(dos='dos', ventre='bande', droite='côté droit', gauche='côté gauche')
BLOC = ['plaque', 'semelle', 'bobine_emettrice', 'boitier_fond', 'boitier_capot', 'circuit_emetteur', 'carte_coupure', 'vis_station', 'cable_plaque', 'fils_boitier', 'pieds', 'repere', 'alimentation']
NOTE = {'fusible_f1': 'Couché sur la tablette de la platine, au-dessus du convertisseur 5 V : le socle descend à 126 mm. Fil plus long de 5 cm environ. Il se tire vers l’avant',
        'fusibles_fils': 'Couchés sur la tablette de la platine, au-dessus du convertisseur 5 V. Fils plus longs de 5 cm environ', 'platine': 'Le mur des fusibles s’arrête à 84 mm et porte une tablette au-dessus du convertisseur 5 V',
        'support_avant_gauche': 'Panneau de la prise et de l’interrupteur 12 mm plus bas', 'prise_charge': '12 mm plus bas', 'berceau_batterie': 'Les deux montants du Pi descendent de 5 mm et rentrent de 3 mm',
        'calculateur': '5 mm plus bas, 3 mm vers l’intérieur', 'vis_platine': 'Les vis du Pi suivent ses montants', 'cable_alim_pi': 'Suit le Pi, passage à redessiner', 'faisceau_charge': 'Suit la prise et les fusibles, passage à redessiner', 'cable_lidar': 'Passe sous le toit du socle, passage à redessiner',
        's1_4': 'Les équerres montent dedans par deux fentes, entre une nervure et la paroi. Les ergots extérieurs disparaissent, S1 se pose sur le haut des équerres. Se descend tout droit sur elles, puis deux goupilles se poussent par la gauche',
        'axes_pied': 'Goupilles cylindriques 12 × 100 taraudées M6 (ISO 8735), une vis M6 et une rondelle noyées dans S1 à gauche. Rien ne dépasse de S1'}
def un(t, a, b):
    assert t.count(a) == 1, (a, t.count(a)); return t.replace(a, b)
def titre(n):
    m = n.split('_'); z = 'avant' if n.startswith('avant_bras') else m[0]; r = [w for w in m[1:] if w != 'bras']; s = ' '.join(MOTS.get(w, w) for w in r)
    return f'Coque · {ZONE[z]}, {"moitié " if z in ("bras", "avant") else ""}{s}'
def fils(D):
    "the page holds 512 files at most: in the slices of cable that turn with a joint, the wires, all orange now, become one mesh"
    for p in sorted(D.glob('cables_j*.part.txt')):
        t = p.read_text(); i = re.findall(r'import\("([^"]+)"\)', t)
        if len(i) < 2: continue
        k = [solid(mesh([str(D.resolve() / g)]))[0] for g in i]; r = sum(k[1:], k[0]); v = sum(a.volume() for a in k); assert .9 * v < r.volume() < 1.001 * v, (p.name, v, r.volume()); g = p.name.replace('.part.txt', '_fils.stl'); save(r, D / f'{g}.txt')
        t = re.sub(r'^  color \w+ "#ff7000"\n', '', t, flags=re.M); t = re.sub(r'^  \w+ = import\(.*\n', '', t, flags=re.M); p.write_text(un(t, '\n  frame o =', f'\n  fils = import("{g}")\n\n  frame o ='))
        for a in i: (D / f'{a}.txt').unlink()
    n = len(list(D.iterdir())); assert n <= 512, n; print(n, 'fichiers')
if __name__ == '__main__':
    D = Path(sys.argv[1]); S = coques(); A = {}
    for n, (l, k) in S.items():                                                          # the shell, drawn in the robot frame at rest: brought back to the axes of the part it hangs on
        f = json.load(open(f'{PIECES}/{n}.json')); I = np.linalg.inv(Q0[l]); blanc = f.get('filament') == 'blanc'; bag = ''
        if 'bague' in f:
            w = arc(f['centre'], *sorted(f['bague']), box(-60, -70, 60, 70)); save((k ^ w).transform(I[:3]), D / f'coque_{n}_anneau.stl.txt'); k = k - w; bag = f'  anneau = import("coque_{n}_anneau.stl")\n  color anneau "#ff6414"\n'
        save(k.transform(I[:3]), D / f'coque_{n}.stl.txt'); socle = n.startswith('socle')
        (D / f'coque_{n}.part.txt').write_text(f'partdown 2\npart "{titre(n)}" {{\n  {VIEUX if blanc else PETG}\n  made by print(walls: {4 if socle else 2}, infill: 15)\n  color "{"#f3f2ef" if blanc else "#f7f7f8"}"\n' + ('' if bag else f'  mass {f["masse"]} g\n')
            + f'  // {"PETG blanc" if blanc else "Filament transparent : les câbles orange se voient à travers"}. {"Se colle au ruban fin" if n.startswith("disque") else "Sans vis, tenue par ses clips. Rien n’est encore imprimé"}\n' + ('  // Anneau orange : un changement de filament à cette hauteur\n' if bag else '')
            + f'\n  corps = import("coque_{n}.stl")\n{bag}\n  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n'); A[n] = l
    shutil.copy(f'{ICI}/equerre_pied.part.txt', D)                                       # both brackets come from this one
    for n, f in dispo.MODIF.items():                                                     # what moves inside the base
        if n.startswith('equerre'): continue
        p = D / f'{uses[n][0]}.txt'; t = p.read_text(); assert np.allclose(Q0[n], np.eye(4)) and not uses[n][1], n
        i = re.findall(r'import\("([^"]+)"', t); assert re.findall(r'^  \w+ = (\w+)', t, re.M) == ['import'] * len(i), n
        for j, g in enumerate(i):
            k = solid(mesh([g]))[0]; g_ = f if j == 0 else (lambda k: k.refine_to_length(6.).warp_batch(dispo.f_charge)); r = g_(k); assert r.volume() > .5 * k.volume(), g; save(r, D / f'{g}.txt')
            if n == 's1_4': t = un(t, '  mass 322.4 g\n', f'  mass {322.4 * r.volume() / k.volume():.0f} g\n'); t = re.sub(r'^  // Deux ergots de repos.*\n', '', t, flags=re.M)
            if n == 'axes_pied': t = un(un(un(t, 'Deux axes M6 du pied du S', 'Deux goupilles de 12 du pied du S'), '  // M6 et entretoise 12 mm\n', ''), '  mass 217.0 g', f'  mass {r.volume() * .00793:.0f} g')
        v = '\n\n' if '\n\n  corps = import' in t else '\n'; p.write_text(un(t, f'{v}  corps = import', f'\n  // Coque : {NOTE[n]}. Proposition du 31 décembre, pas reportée dans le dossier de construction{v}  corps = import'))
    for f in sorted({v[0] for n, v in uses.items() if n.startswith(CLAIR)}):
        p = D / f'{f}.txt'; t = un(p.read_text(), '  ' + VIEUX + '\n', '  ' + PETG + '\n'); p.write_text(re.sub(r'^  color "#\w+"', '  color "#f1f1f0"', t, count=1, flags=re.M))
    for f in sorted({v[0] for n, v in uses.items() if n.startswith(GAINES)}):
        p = D / f'{f}.txt'; p.write_text(re.sub(r'^(  color (?:\w+ )?)"#\w+"', r'\1"#ff7000"', p.read_text(), flags=re.M))
    for f, c in {'lidar': '#1d1d1f', 'poignet': '#f3f2ef', 'capot_j5': '#f3f2ef', 'paume': '#f3f2ef', 'doigt': '#f3f2ef'}.items():
        p = D / f'{f}.part.txt'; p.write_text(re.sub(r'^  color "#\w+"', f'  color "{c}"', p.read_text(), count=1, flags=re.M))
    for n in BLOC: assert not (D / f'{n}.part.txt').exists(), n; shutil.copy(STATION / f'{n}.part.txt', D)
    p = D / 'chassis.part.txt'; p.write_text(un(p.read_text(), '  frame j1 =', '  // Milieu de la bobine, sens de l’arrivée sur la station\n  frame glisse = place(origin: [-60, 0, 0], z: [0, -1, 0], x: [1, 0, 0])\n  frame j1 ='))
    p = D / 'main.asm.txt'; t = p.read_text()
    t = un(t, '  // Socle\n  use chassis', '  // Station de recharge, posée au sol. Le récepteur est dans le socle\n' + ''.join(f'  use {n} = part("{n}.part")\n' for n in BLOC) + '\n  // Coque à clipser, filament transparent. Pour voir dessous : la masquer dans la liste des pièces\n' + ''.join(f'  use coque_{n} = part("coque_{n}.part")\n' for n in A) + '\n  // Socle\n  use chassis')
    t = un(t, '  joint pose_chassis = fixed(world, chassis.o, same_way: true)\n', '  // La station ne bouge pas, Nano arrive de côté sur ses roues. 0 = posé dessus, 330 = parti\n  joint pose_plaque = fixed(world, plaque.o, same_way: true, offset_a: place(origin: [-60, 0, 0], z: [0, 0, 1], x: [1, 0, 0]))\n'
           + ''.join(f'  joint pose_{n} = fixed(plaque.o, {n}.o, same_way: true)\n' for n in BLOC[1:]) + '  joint arrivee = prismatic(plaque.approche, chassis.glisse, same_way: true, limit: 0..330, at: 0)\n')
    t = un(t, '  // Les trois positions du plan\n', '  // Coque\n' + ''.join(f'  joint pose_coque_{n} = fixed({l}.o, coque_{n}.o, same_way: true)\n' for n, l in A.items()) + '\n  // Les trois positions du plan, puis la station\n')
    t = t.rstrip(); assert t.endswith('}'); t = t[:-1] + '  pose sur_la_station = [arrivee: 0 mm, j1: 180 deg, j2: 0 deg, j3: 112.5 deg, j4: -131.5 deg, j5: -100 deg, j6: -65 deg, j7: 0 deg]\n  pose parti = [arrivee: 330 mm, j1: 0 deg, j2: 0 deg, j3: 66 deg, j4: -100 deg, j5: 20 deg, j6: 0 deg, j7: 26 deg]\n}\n'
    # the fold of the plan is the bare robot's: with the shell the elbow opens a little more (plie.py)
    a = '[j1: 180 deg, j2: 0 deg, j3: 111.7 deg, j4: -130 deg, j5: -100 deg, j6: -90 deg, j7: 0 deg]'; t = un(t, a, '[j1: 180 deg, j2: 0 deg, j3: 112.5 deg, j4: -131.5 deg, j5: -100 deg, j6: -65 deg, j7: 0 deg]'); p.write_text(t)
    (D / 'saved-views.json').write_text(json.dumps(dict(views=[dict(name='Sous la coque', look='front', ghost=True), dict(name='Coupe', look='front', section=dict(axis='y', at=.5)), dict(name='Éclaté', look='home', explode=.5)]), ensure_ascii=False))
    (D / 'change.json').write_text(json.dumps(dict(title='Coque transparente et station', reason=''), ensure_ascii=False)); print(len(A), 'pièces de coque'); fils(D)
