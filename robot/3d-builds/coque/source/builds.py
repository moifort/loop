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
ETROIT = 'le socle fait 242 mm de large, au ras des roues'
NOTE = {'fusible_f1': 'Couché sur la tablette de la platine, au-dessus du convertisseur 5 V. Se soulève', 'fusibles_fils': 'F3 couché sur la tablette, à côté de F1. F2 plus en avant sur la même tablette, passé la batterie. Se soulèvent', 'porte_fusibles': '9 mm vers le milieu', 'diode_frein': 'Suit le porte-fusibles, 9 mm vers le milieu',
        'platine': 'Le mur des fusibles s’arrête à 84 mm et porte une tablette au-dessus du convertisseur 5 V. Une fenêtre laisse passer le câble des roues arrière', 'vis_platine': 'Deux vis M2,5 de moins : le bas du Pi se pose dans deux rainures',
        'chassis': '235 mm de large au lieu de 260. Deux vis M6 rentrent', 'lest': '234 mm de large, six encoches pour les rails de la coque. Une tôle de 4 mm en plus sous la plaque, 142 × 160 mm, 0,7 kg, tenue par les quatre vis des équerres', 'visserie_socle': 'Les quatre M6 des équerres font 4 mm de plus. Deux M6 suivent la plaque',
        'batterie': '20 mm vers le milieu', 'sangles': 'Suivent la batterie. Deux bandes de mousse adhésive de 6 mm en plus, 25 × 120 mm, collées sur la batterie de part et d’autre de sa sangle : le toit s’appuie dessus au lieu de plier', 'berceau_batterie': 'La batterie recule de 20 mm vers le milieu. La carte des roues tient sous quatre clips, le Pi dans deux rainures et par deux vis. Le convertisseur 5 V sort par la droite', 'convertisseur_5v': '4 mm vers le milieu. Se lève de 2 mm puis sort par la droite',
        'cartes_servo': '3,6 mm vers le milieu. Sort par la droite, après le convertisseur', 'relais_roues': '3 mm vers l’extérieur', 'bornes': 'Deux bornes rentrent de 4 mm', 'borne_12v': 'Les deux bornes s’écartent pour laisser passer les fiches du Pi', 'calculateur': '12,5 mm vers l’intérieur, 12,5 mm vers l’avant, 8,5 mm plus bas. Se lève de 4 mm puis sort par l’avant',
        'support_avant_gauche': 'Panneau droit, dans le flanc gauche, pour la prise et l’interrupteur', 'prise_charge': 'Dans le flanc gauche, derrière la roue avant, en retrait de la coque', 'cassette_avant': 'Les capteurs des coins rentrent de 9 mm', 'cassette_arriere': 'Les capteurs des coins rentrent de 9 mm', 'embase_lidar': 'Coins rognés', 'support_arret': 'Coins rognés',
        'colliers_socle': 'Dix colliers, redessinés autour des fils', 'cables_recepteur': 'Le câble de mesure suit le Pi', **{h: 'Redessiné : aucun fil n’en traverse un autre, rayon de 2,35 diamètres au moins' for h in dispo.FILS},
        's1_4': 'Les équerres montent dedans par deux fentes, entre une nervure et la paroi. Les ergots extérieurs disparaissent, S1 se pose sur le haut des équerres. Ses deux coins bas sont arrondis. Se descend tout droit sur elles, puis deux goupilles se poussent par la gauche',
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
        i = re.findall(r'import\("([^"]+)"', t); r = M_(n, Q0); q = r.volume() / dispo.brut(n).volume()
        if n == 'chassis':                                                               # the plate is a sketch: its holes are given seen from below, y turned round
            t = un(t, 'rect(390, 260, corner: 6)', f'rect(390, {2 * dispo.YT:g}, corner: 6)')
            for (a, b), (c, d) in dispo.VIS.items(): t = un(t, f'[{a:g}, {-b:g}]', f'[{c:g}, {-d:g}]')
        elif n == 'cables_recepteur':
            f = lambda p: np.round(np.array(p, float) + float(dispo.sm(40, 90, -p[1])) * np.array(dispo.DPI), 1).tolist(); a = [[54, -37, 96.5], [54, -49, 96.5], [54, -80, 64.5], [54, -94, 64.5]]; t = un(t, f'mesure = tube(along: {a}', f'mesure = tube(along: {[f(p) for p in a]}')
        elif n == 'lest':                                                                # three layers, and the sheet under the plate
            assert i == ['lest_haute.stl', 'lest_basse.stl'], i; H_ = tri(solid(mesh([i[0]]))[0]).bounds[0, 2] - .01
            for g, a, b in ((i[0], H_, 99), (i[1], 28.5, H_), ('lest_sous_plaque.stl', 0, 28.5)): save(r ^ dispo.bte(-400, 400, -200, 200, a, b), D / f'{g}.txt')
            t = un(t, '  basse = import("lest_basse.stl")\n', '  basse = import("lest_basse.stl")\n  sous_plaque = import("lest_sous_plaque.stl")\n')
        elif n == 'sangles':                                                             # the foam keeps its own mesh, 4 g
            assert i == ['sangles.stl'], i; save(r - dispo.mousses(), D / 'sangles.stl.txt'); save(dispo.mousses(), D / 'mousses_toit.stl.txt')
            t = un(t, '  corps = import("sangles.stl")\n', '  corps = import("sangles.stl")\n  mousses = import("mousses_toit.stl")\n  color mousses "#2b2b2e"\n'); t = un(t, '  mass 20 g\n', ''); t = re.sub(r'density: [\d.]+', f'density: {24 / r.volume():.7f}', t, count=1)      # two meshes: the mass comes from the density
        elif n == 'faisceau_charge':                                                     # the two wires the protection board cuts keep their own mesh
            assert i == ['faisceau_charge.stl', 'charge_plus.stl', 'charge_moins.stl'], i
            for g, h in zip(i, (lambda c: c not in ('C3f', 'C3i'), lambda c: c == 'C3f', lambda c: c == 'C3i')): save(dispo.som(dispo.tube(dispo.pas(q_, 5.), e) for c, (b, e, q_) in dispo.fils().items() if b == n and h(c)), D / f'{g}.txt')
        else:
            assert len(i) == 1 and re.findall(r'^  \w+ = (\w+)', t, re.M) == ['import'], (n, i); save(r, D / f'{i[0]}.txt')
            if n == 's1_4': t = re.sub(r'^  // Deux ergots de repos.*\n', '', t, flags=re.M)
            if n == 'vis_platine': t = un(t, 'quatre M2,5 × 10 (Pi)', 'deux M2,5 × 10 (Pi)')
            if n == 'colliers_socle': t = re.sub(r'^  // Quatorze colliers.*\n', '', t, flags=re.M)
            if n == 'axes_pied': t = un(un(un(t, 'Deux axes M6 du pied du S', 'Deux goupilles de 12 du pied du S'), '  // M6 et entretoise 12 mm\n', ''), '  mass 217.0 g', f'  mass {r.volume() * .00793:.0f} g')
            elif abs(q - 1) > .02: t = re.sub(r'^  mass ([\d.]+) g', lambda m: f'  mass {float(m[1]) * q:.1f} g', t, count=1, flags=re.M)
        k = re.search(r'^  (color|mass|bought|made by)[^\n]*\n', t, re.M); p.write_text(t[:k.end()] + f'  // Coque : {NOTE[n]}. Proposition du 1er janvier, {ETROIT}\n' + t[k.end():])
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
    (D / 'change.json').write_text(json.dumps(dict(title='Mousses entre batterie et toit', reason=''), ensure_ascii=False)); print(len(A), 'pièces de coque'); fils(D)
