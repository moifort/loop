"""Writes the new base into a copy of the live project: old parts out, new parts in, neighbours changed. NEUF=folder/project ./run.sh ecrire.py  (after cables.py)"""
import json, os, pickle, re, shutil, sys
from pathlib import Path
W = Path('/Users/thibaut/Code/loop/robot/archives/thermique-20261225'); sys.path.insert(0, str(W / 'w'))
from outils import *
import base64, io, trimesh
mesh = lambda f: trimesh.load(io.BytesIO(base64.b64decode(f.read_text())), file_type='stl')      # vertices merged
SRC, N = W / 'live2/project', Path(os.environ.get('NEUF', W / 'neuf/project')); assert N.parent.name.startswith('neuf'); shutil.rmtree(N.parent, ignore_errors=True); shutil.copytree(SRC, N)
D = pickle.load(open('geo.pkl', 'rb')); G, H, M = D['G'], D['H'], D['M']; T = lambda v, f: trimesh.Trimesh(v, f, process=False)
ROUGE, BLEU, JAUNE, ORANGE, VIOLET = '#c8443a', '#3f6fd0', '#e8b21e', '#d9480f', '#7a52b8'
SUF = {'#3a3f47': 'graphite', '#2b2f36': 'noir', '#c8443a': 'rouge', '#3f6fd0': 'bleu', '#d9480f': 'orange', '#e8b21e': 'jaune', '#1f7a4c': 'vert', '#8f969e': 'gris', '#7a52b8': 'violet'}
VIEUX = ['flanc_droit', 'tiroir_calcul', 'tiroir_energie', 'carte_mere', 'calculateur', 'convertisseur', 'nappe_calcul', 'faisceau_convertisseur', 'faisceau_batterie', 'nappe_avant', 'nappe_arriere', 'nappe_tronc', 'usb_pied', 'cables_cassettes', 'carte_avant', 'carte_arriere']
s = (N / 'main.asm.txt').read_text(); j = json.loads((N / 'try_it.tab.txt').read_text()); tire = lambda f: re.findall(r'import\("([^"]+)\.stl"\)', f.read_text())
for n in VIEUX:
    s, a = re.subn(rf'^  (use {n} =|joint pose_{n} =).*\n', '', s, flags=re.M); assert a == 2, n
    j['design']['flexible'] = [x for x in j['design']['flexible'] if x != n]; j['design']['standIns'].pop(n, None); f = N / f'{n}.part.txt'
    for q in tire(f): (N / f'{q}.stl.txt').unlink()
    f.unlink()
def ecrit(nom, titre, mat, fab, coul, corps, masse, note):
    """corps : [(alias, solid, colour or None)], solids of the same alias and colour are joined"""
    if nom.startswith('faisceau_'): corps = [({ROUGE: 'rouge', BLEU: 'bleu', JAUNE: 'prises', ORANGE: 'orange', VIOLET: 'violet'}.get(c, 'gaine'), k, c) for a, k, c in corps]      # one mesh per colour: the project holds 512 files at most
    g = {}
    for a, k, c in corps: g.setdefault((a, c), []).append(k)
    L = []; vus = {}
    for (a, c), l in g.items(): n = sum(x == a for x, _ in g); al = a if n == 1 else f'{a}_{SUF.get(c, "gris")}'; L.append((al, tri(U([man(k) for k in l])) if len(l) > 1 else l[0], c))
    vol = sum(abs(k.volume) for _, k, _ in L); t = f'partdown 2\npart "{titre}" {{\n  material "{mat}" (density: {masse / vol:.7f} g/mm3)\n  {fab}\n  color "{coul}"\n  // {note}. {masse:.4g} g\n\n'
    for a, k, c in L: f = nom if len(L) == 1 else f'{nom}_{a}'; save(k, N / f'{f}.stl.txt'); t += f'  {a} = import("{f}.stl")\n'
    t += ''.join(f'  color {a} "{c}"\n' for a, k, c in L if c and c != coul) + '\n  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n'; (N / f'{nom}.part.txt').write_text(t)
P = {  # name: (title, material, how made, colour, source, grams, note)
 'mur_froid': ('Mur froid', '1050 aluminium', 'made by laser then bend', '#b9bec4', G['mur_froid'], 189, 'Tôle de 3 mm peinte en noir mat, une pliure par patte : porte la carte et le calculateur et leur sert de radiateur, sans ventilateur. Se pose et se retire tout équipé : un écrou M6 du socle et une seule M4 dans le lest'),
 'joint_mur': ('Joint de bord du mur', 'Rubber', 'bought', '#2b2f36', G['joint_mur'], 6, 'Profilé en U sur les bords que les gaines franchissent'),
 'pads_mur': ('Pads thermiques du mur', 'Silicone', 'bought', '#9fb4d8', G['pads_mur'], 12, 'Pads souples sous le convertisseur et sous le bloc de la puce'),
 'carte_mere': ('Carte mère du socle', 'ABS', 'bought', '#1f7a4c', G['carte_mere'], 150, 'Convertisseur 24 V vers 11,5 V plaqué au mur, 5 V, quatre fusibles, limiteur de retour des roues, adaptateurs de bus. Prises en haut, plus une en face pour l’avant et une au bout pour l’arrière. La prise de charge est mâle, celles du S femelles : les intervertir est impossible. Volumes réservés, électronique à concevoir, masse estimée'),
 'calculateur': ('Calculateur et stockage', 'ABS', 'bought', '#14513a', G['calculateur'], 135, 'Raspberry Pi 5 enfiché sur la carte, SSD au dos, puce reliée au mur par un bloc d’aluminium. Aucun ventilateur. Masse estimée'),
 'vis_mur': ('Visserie du mur', '304 stainless', 'bought', '#7b828a', G['vis_mur'], 12, 'Quatre M2,5 x 25 traversent SSD, calculateur et carte ; deux M3 x 8 à gauche ; une M3 pour le bloc ; une M4 x 12 et sa rondelle dans le lest'),
 'carte_avant': ('Carte de raccordement avant', 'ABS', 'bought', '#1f7a4c', G['carte_avant'], 22, 'Une prise par câble de la cassette avant, à plat sur les bords ; celle du moteur gauche est debout au centre. Masse estimée'),
 'carte_arriere': ('Carte de raccordement arrière', 'ABS', 'bought', '#1f7a4c', G['carte_arriere'], 22, 'Une prise par câble de la cassette arrière, à plat sur les bords ; celle du moteur gauche est debout au centre. Masse estimée'),
 'plots_moteurs': ('Tampons thermiques des roues', 'Silicone', 'bought', '#9fb4d8', G['plots_moteurs'], 27, 'Un tampon souple de 31 x 24 x 4,5 mm par moteur de roue, serré à 3,3 mm contre le plancher'),
 'faisceau_energie': ('Faisceau de la batterie', 'PA66', 'bought', '#3a3f47', H['energie'], 52, 'Deux fils AWG 14 sous gaine, fusible de 20 A à la sortie de la batterie'),
 'faisceau_charge': ('Faisceau de charge et d’interrupteur', 'PA66', 'bought', '#3a3f47', H['charge'], 28, 'Deux fils AWG 18 et deux fils fins sous gaine, repères violets'),
 'faisceau_s': ('Faisceaux du S', 'PA66', 'bought', '#3a3f47', H['s_tronc'], 44, 'Deux gaines, une par prise, marquées S-A (J1 et J2) et S-B (J3 à J7). Deux fils AWG 16 et deux fils de données chacune'),
 'faisceau_usb': ('Câble USB du S', 'PA66', 'bought', '#8f969e', H['usb'], 14, 'USB des caméras, du calculateur à la prise du pied'),
 'faisceau_arret': ('Faisceau de l’arrêt d’urgence', 'PA66', 'bought', '#d9480f', H['arret'], 8, 'Gaine orange à part : deux canaux, quatre fils AWG 26'),
 'faisceau_avant': ('Faisceau avant', 'PA66', 'bought', '#3a3f47', H['avant'], 22, 'Deux gaines dans le couloir du lest : puissance en rouge, données en bleu'),
 'faisceau_arriere': ('Faisceau arrière', 'PA66', 'bought', '#3a3f47', H['arriere'], 20, 'Deux gaines droites au-dessus du lest : puissance en rouge, données en bleu'),
 'faisceau_cassette_avant': ('Câbles de la cassette avant', 'PA66', 'bought', '#3a3f47', H['cassette_avant'], 22, 'Un câble par moteur, cinq sondes et centrale : un câble gainé par appareil, qui reste sur sa cassette. Prises numérotées de 1 à 8, le même numéro sur la gaine et sur la carte'),
 'faisceau_cassette_arriere': ('Câbles de la cassette arrière', 'PA66', 'bought', '#3a3f47', H['cassette_arriere'], 22, 'Un câble par moteur, cinq sondes et LiDAR : un câble gainé par appareil, qui reste sur sa cassette. Prises numérotées de 11 à 18, le même numéro sur la gaine et sur la carte'),
 'attaches_cables': ('Attaches des gaines', 'PETG', 'made by print(walls: 4, infill: 40)', '#d97757', H['clips_cables'], 6, 'Deux peignes dans le couloir du lest et une attache sur le mur, posés sans vis')}
for i, (n, (ti, ma, fa, co, l, gr, no)) in enumerate(P.items()): ecrit(n, ti, ma, fa, co, [(a, T(v, f), c) for a, v, f, c in l], gr, no)
u = ''.join(f'  use {n} = part("{n}.part")\n' for n in P); q = ''.join(f'  joint pose_{n} = fixed(chassis.o, {n}.o, same_way: true)\n' for n in P)
s, a = re.subn(r'^(  use prise_charge = .*\n)', lambda m: m.group(1) + u, s, flags=re.M); s, b_ = re.subn(r'^(  joint pose_prise_charge = .*\n)', lambda m: m.group(1) + q, s, flags=re.M); assert a == b_ == 1
for n in P: j['design']['standIns'][n] = []      # no contact shape: the page allows 100 flexible parts
# neighbours
for n in ('cassette_avant', 'cassette_arriere', 'arret_urgence', 'support_avant_droite', 'support_avant_gauche', 'support_arriere_droite', 'support_arriere_gauche'):
    k = T(*M[n]); assert (N / f'{n}.stl.txt').exists(); f = N / f'{n}.part.txt'; t = f.read_text(); v0 = abs(mesh(SRC / f'{n}.stl.txt').volume); m0 = float(re.search(r'mass ([\d.]+) g', t).group(1)); r = abs(k.volume) / v0
    if n != 'arret_urgence': f.write_text(t.replace(f'mass {m0:g} g', f'mass {m0 * r:.4g} g')); print(f'{n:24s} {m0:g} -> {m0 * r:.4g} g')
    save(k, N / f'{n}.stl.txt')
f = N / 'arret_urgence.part.txt'; f.write_text(f.read_text().replace('branché sur la carte avant', 'deux contacts branchés sur la carte mère par leur propre gaine'))
import manifold3d as m3
cyl = lambda x, y: m3.Manifold.cylinder(9, 2, 2, 32).translate([x, y, 41]); k = man(mesh(SRC / 'lest_haute.stl.txt')) - cyl(-.7, -115); save(k, N / 'lest_haute.stl.txt')
f = N / 'lest.part.txt'; f.write_text(f.read_text().replace('quatre trous taraudés M4 pour les supports de la carrosserie', 'cinq trous taraudés M4 : quatre supports de la carrosserie, un pour le mur froid'))
f = N / 'visserie_socle.part.txt'; t = f.read_text(); a = """  sketch ecrous_arriere_plan on xy(49) {
    un = ngon(6, across: 10)
    tous = repeat(un, at: [[-167, 72], [-167, -72]])
  }
  ecrous_arriere = extrude(ecrous_arriere_plan, 6)
"""; assert a in t
# one plate per bearing instead of two washers: 137 mm2 on the cassette instead of 58
w = '''  sketch rondelles_roues_plan on xy(67.1) {
    un = circle(d: 12) - circle(d: 4.3)
    tous = repeat(un, at: [[234, 74], [266, 74], [234, -74], [266, -74], [-234, 74], [-266, 74], [-234, -74], [-266, -74]])
  }
  rondelles_roues = extrude(rondelles_roues_plan, 0.9)
  sketch tetes_roues_plan on xy(68) {'''; assert w in t
t = t.replace(w, '''  sketch plaquettes_plan on xy(67.1) {
    un = rect(54, 12) - circle(d: 4.3, center: [-16, 0]) - circle(d: 4.3, center: [16, 0])
    tous = repeat(un, at: [[250, 74], [250, -74], [-250, 74], [-250, -74]])
  }
  plaquettes = extrude(plaquettes_plan, 1)
  sketch tetes_roues_plan on xy(68.15) {''').replace('tiges_roues = extrude(tiges_roues_plan, 39.5)', 'tiges_roues = extrude(tiges_roues_plan, 40)').replace('huit M4 x 40 à rondelle large serrent les paliers et tiennent les cassettes', 'huit M4 x 40 et une plaquette de 54 x 12 x 1 par palier serrent les paliers et tiennent les cassettes').replace('mass 82 g', 'mass 94 g')
f.write_text(t.replace(a, a.replace('[[-167, 72], [-167, -72]]', '[[-167, 72]]') + a.replace('arriere', 'arriere_mur').replace('xy(49)', 'xy(52)').replace('[[-167, 72], [-167, -72]]', '[[-167, -72]]')).replace('et écrous à embase', 'et écrous, celui de l’arrière droit serre aussi le mur froid. Graisser le filet seul, jamais le cône : la tête doit rester bloquée pendant qu’on serre l’écrou'))
(N / 'ruban_batterie.part.txt').write_text('''partdown 2
part "Ruban de tirage de la batterie" {
  material "Polyester"
  bought
  color "#d9480f"
  // Ruban de 25 x 1 mm collé sur la batterie, boucle à gauche : on tire dessus, la batterie sort par la gauche. Rien d’autre ne permet de la saisir
  mass 10 g

  sketch dessus_plan on xy(127.05) { bande = rect(25, 142, center: [0, 0]) }
  dessus = extrude(dessus_plan, 1)
  sketch droite_plan on xy(55) { bande = rect(25, 1, center: [0, -70.6]) }
  droite = extrude(droite_plan, 73.05)
  sketch gauche_plan on xy(80) { bande = rect(25, 1, center: [0, 70.6]) }
  gauche = extrude(gauche_plan, 48.05)

  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
s, a = re.subn(r'^(  use batterie = .*\n)', lambda m: m.group(1) + '  use ruban_batterie = part("ruban_batterie.part")\n', s, flags=re.M); s, b_ = re.subn(r'^(  joint pose_batterie = .*\n)', lambda m: m.group(1) + '  joint pose_ruban_batterie = fixed(chassis.o, ruban_batterie.o, same_way: true)\n', s, flags=re.M); assert a == b_ == 1; j['design']['standIns']['ruban_batterie'] = []
(N / 'main.asm.txt').write_text(s); (N / 'try_it.tab.txt').write_text(json.dumps(j, ensure_ascii=False))
(N / 'change.json').write_text(json.dumps({'title': 'Socle sans ventilateur, câbles gainés', 'reason': 'Un mur en aluminium refroidit la carte et le calculateur sans bruit. Chaque câble du socle a sa gaine et sa prise.'}, ensure_ascii=False))
v = lambda d: {f.name for f in d.iterdir()}; print('retirés', len(v(SRC) - v(N)), 'ajoutés', len(v(N) - v(SRC)), 'taille', round(sum(f.stat().st_size for f in N.iterdir()) / 1e6, 1), 'Mo ; avant', round(sum(f.stat().st_size for f in SRC.iterdir()) / 1e6, 1)); print('masse des pièces neuves', sum(p[5] for p in P.values()), 'g')
n = len(list(N.iterdir())); print('fichiers', n, 'sur 512'); assert n <= 512
