"""Writes the new base into a copy of the live project: old parts out, new parts in, neighbours changed. NEUF=folder/project ./run.sh ecrire.py  (after cables.py)"""
import json, os, pickle, re, shutil, sys
from pathlib import Path
W = Path('/Users/thibaut/Code/loop/robot/archives/thermique-20261225'); sys.path.insert(0, str(W / 'w'))
from outils import *
import base64, io, trimesh
mesh = lambda f: trimesh.load(io.BytesIO(base64.b64decode(f.read_text())), file_type='stl')      # vertices merged
SRC, N = W / 'live2/project', Path(os.environ.get('NEUF', W / 'neuf/project')); assert N.parent.name.startswith('neuf'); shutil.rmtree(N.parent, ignore_errors=True); shutil.copytree(SRC, N)
D = pickle.load(open('geo.pkl', 'rb')); G, H, M = D['G'], D['H'], D['M']; T = lambda v, f: trimesh.Trimesh(v, f, process=False)
ROUGE, BLEU, JAUNE, ORANGE, VIOLET, NOIR = '#c8443a', '#3f6fd0', '#e8b21e', '#d9480f', '#7a52b8', '#2b2f36'
SUF = {'#c98a3d': 'jaune', '#5b6470': 'gris', '#4a4f57': 'graphite', '#14513a': 'vert_fonce', '#b9bec4': 'alu', '#d97757': 'imprime', '#3a3f47': 'graphite', '#2b2f36': 'noir', '#c8443a': 'rouge', '#3f6fd0': 'bleu', '#d9480f': 'orange', '#e8b21e': 'jaune', '#1f7a4c': 'vert', '#8f969e': 'gris', '#7a52b8': 'violet'}
VIEUX = ['flanc_droit', 'tiroir_calcul', 'tiroir_energie', 'carte_mere', 'calculateur', 'convertisseur', 'nappe_calcul', 'faisceau_convertisseur', 'faisceau_batterie', 'nappe_avant', 'nappe_arriere', 'nappe_tronc', 'usb_pied', 'cables_cassettes', 'carte_avant', 'carte_arriere',
         'batterie', 'sangles', 'sondes', 'imu', 'support_avant_droite', 'support_arriere_droite', 'support_arriere_gauche']
s = (N / 'main.asm.txt').read_text(); j = json.loads((N / 'try_it.tab.txt').read_text()); tire = lambda f: re.findall(r'import\("([^"]+)\.stl"\)', f.read_text())
for n in VIEUX:
    s, a = re.subn(rf'^  (use {n} =|joint pose_{n} =).*\n', '', s, flags=re.M); assert a == 2, n
    j['design']['flexible'] = [x for x in j['design']['flexible'] if x != n]; j['design']['standIns'].pop(n, None); f = N / f'{n}.part.txt'
    for q in tire(f): (N / f'{q}.stl.txt').unlink()
    f.unlink()
def ecrit(nom, titre, mat, fab, coul, corps, masse, note):
    """corps : [(alias, solid, colour or None)], solids of the same alias and colour are joined"""
    if nom.startswith('faisceau_'): corps = [({ROUGE: 'rouge', BLEU: 'bleu', JAUNE: 'prises', ORANGE: 'orange', VIOLET: 'violet', NOIR: 'noir', '#8f969e': 'gris', '#b9bec4': 'cosses'}.get(c, 'gaine'), k, c) for a, k, c in corps]      # one mesh per colour: the project holds 512 files at most
    if nom.startswith(('cable_', 'lien_')): corps = [('corps', k, None) for a, k, c in corps]      # a bought lead: cable and plugs in one mesh
    g = {}
    for a, k, c in corps: g.setdefault((a, c), []).append(k)
    L = []; vus = {}
    for (a, c), l in g.items(): n = sum(x == a for x, _ in g); al = a if n == 1 else f'{a}_{SUF.get(c, "gris")}'; L.append((al, tri(U([man(k) for k in l])) if len(l) > 1 else l[0], c))
    vol = sum(abs(k.volume) for _, k, _ in L); t = f'partdown 2\npart "{titre}" {{\n  material "{mat}" (density: {masse / vol:.7f} g/mm3)\n  {fab}\n  color "{coul}"\n  // {note}. {masse:.4g} g\n\n'
    for a, k, c in L: f = nom if len(L) == 1 else f'{nom}_{a}'; save(k, N / f'{f}.stl.txt'); t += f'  {a} = import("{f}.stl")\n'
    t += ''.join(f'  color {a} "{c}"\n' for a, k, c in L if c and c != coul) + '\n  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n'; (N / f'{nom}.part.txt').write_text(t)
P = {  # name: (title, material, how made, colour, source, grams, note). Masses of bought parts: data sheet when there is one, else estimated
 'batterie': ('Batterie 24 V 10 Ah LiFePO4', 'ABS', 'bought', '#c98a3d', G['batterie'], 2900, 'Bac standard de 181 x 77 x 167 mm posé à plat, bornes M5 à gauche : RPower LFP24100, Power-Sonic PSL-24100, ExpertPower EP2410. 20 A en continu, protection intégrée. Place des bornes à relever sur la batterie reçue'),
 'sangles': ('Sangles auto-agrippantes', 'PA66', 'bought', '#2b2f36', G['sangles'], 18, 'Deux, larges de 23 mm, passées sous la tôle de 12'),
 'ruban_batterie': ('Ruban de tirage de la batterie', 'Polyester', 'bought', '#d9480f', G['ruban_batterie'], 10, 'Ruban de 25 x 1 mm collé sur la batterie : on tire dessus, elle sort par la gauche'),
 'berceau_batterie': ('Berceau de la batterie', 'PETG', 'made by print(walls: 4, infill: 25)', '#d97757', G['berceau_batterie'], 150, 'Fond isolant de 2 mm, une cale à chaque bout, deux tenons dans la tôle. La tablette arrière porte les deux fusibles et les prises du 24 V. Aucune vis : les sangles serrent le tout'),
 'mur_froid': ('Mur froid', '1050 aluminium', 'made by laser then bend', '#b9bec4', G['mur_froid'], 214, 'Tôle de 3 mm peinte en noir mat, une pliure par patte : porte toute l’électronique et refroidit le Pi et les convertisseurs, sans ventilateur. Un écrou M6 du socle et une seule M4 dans le lest'),
 'joint_mur': ('Joint de bord du mur', 'Rubber', 'bought', '#2b2f36', G['joint_mur'], 5, 'Profilé en U sur les bords que les câbles franchissent'),
 'pads_mur': ('Pads thermiques du mur', 'Silicone', 'bought', '#9fb4d8', G['pads_mur'], 14, 'Pads souples sous le convertisseur 12 V et de chaque côté du bloc de la puce'),
 'convertisseur': ('Convertisseur 24 V vers 12 V, 30 A', '1050 aluminium', 'bought', '#4a4f57', G['convertisseur'], 400, 'Bloc moulé du commerce, 110 x 70 x 23 mm, sortie de 11,9 à 12,15 V, type Altronics M8169 ou RS PRO 179-3350. Entraxe des vis et sortie des fils à relever sur la pièce. Masse estimée'),
 'convertisseur_5v': ('Convertisseur 24 V vers 5 V, 5 A, USB-C', 'ABS', 'bought', '#2b2f36', G['convertisseur_5v'], 60, 'Le modèle de LeKiwi, en version 8 à 32 V, avec son câble USB-C. Le courant de 5 A est à vérifier avant montage. Masse estimée'),
 'platine': ('Platine de l’électronique', 'PETG', 'made by print(walls: 4, infill: 40)', '#d97757', G['platine'], 38, 'Une seule pièce : poches à crochets pour les deux cartes Waveshare, le relais et la borne Wago, et appui du porte-fusibles. Trois vis'),
 'cadre_pi': ('Cadre du Raspberry Pi', 'PETG', 'made by print(walls: 4, infill: 40)', '#d97757', G['cadre_pi'], 9, 'Quatre entretoises de 25,5 mm reliées : rien ne tombe quand on ôte les vis'),
 'calculateur': ('Raspberry Pi 5', 'ABS', 'bought', '#1f7a4c', G['calculateur'], 50, 'Celui de LeKiwi et de XLeRobot, avec sa carte microSD. Puce côté mur, contre un bloc d’aluminium. Quatre USB : carte des roues, carte du bras, LiDAR, S'),
 'bloc_puce': ('Bloc de la puce', '6061 aluminium', 'made by saw then drill', '#b9bec4', G['bloc_puce'], 45, 'Bloc de 30 x 25 mm entre la puce et le mur, une M3 par derrière'),
 'cartes_servo': ('Deux cartes Waveshare Bus Servo Adapter (A)', 'ABS', 'bought', '#1f7a4c', G['cartes_servo'], 24, 'Les cartes de LeKiwi et de XLeRobot. Une alimente et pilote les quatre roues, l’autre ne porte que les données de J1 à J7. Cavalier sur B pour l’USB. Place des prises à relever sur la carte'),
 'porte_fusibles': ('Porte-fusibles 4 voies', 'ABS', 'bought', '#3f6fd0', G['porte_fusibles'], 90, 'Fusibles automobiles standard : 15 A pour J1 et J2, 15 A pour J3 à J7, 5 A pour les roues, une voie libre. Type Blue Sea 5045'),
 'relais': ('Relais 24 V et son embase', 'ABS', 'bought', '#2b2f36', G['relais'], 55, 'Mini ISO, 40 A : coupe l’entrée du convertisseur 12 V, donc tous les moteurs. Sa bobine passe par l’arrêt d’urgence. Le Pi reste allumé'),
 'borne_moins': ('Borne Wago 221-415', 'ABS', 'bought', '#d9d4c6', G['borne_moins'], 5, 'Le moins du 12 V, cinq fils à levier, comme sur LeKiwi'),
 'adaptateur_lidar': ('Adaptateur USB du LiDAR', 'ABS', 'bought', '#1f7a4c', G['adaptateur_lidar'], 6, 'Livré avec le RPLIDAR C1. Collé au double-face dans le creux de la colonne'),
 'vis_mur': ('Visserie du mur', '304 stainless', 'bought', '#7b828a', G['vis_mur'], 24, 'Quatre M2,5 x 30 pour le Pi, deux M4 x 10 et une M3 x 6 pour la platine, deux M4 x 8 pour le 12 V, deux M3 x 6 pour le 5 V, une M3 x 10 pour le bloc, une M4 x 12 et sa rondelle dans le lest'),
 'plots_moteurs': ('Tampons thermiques des roues', 'Silicone', 'bought', '#9fb4d8', G['plots_moteurs'], 27, 'Un tampon souple de 31 x 24 x 4,5 mm par moteur de roue, serré à 3,3 mm contre le plancher'),
 'faisceau_batterie': ('Queue de la batterie', 'PA66', 'bought', '#2b2f36', H['batterie'], 48, 'Elle reste sur la batterie : deux cosses M5, un fusible de 25 A, une prise XT60. Fil AWG 12'),
 'faisceau_energie': ('Faisceau 24 V', 'PA66', 'bought', '#3a3f47', H['energie'], 95, 'De la prise XT60 au relais et aux deux convertisseurs. Deux fusibles sur la tablette : 5 A pour la logique, 7,5 A pour la charge'),
 'faisceau_charge': ('Faisceau de charge et d’interrupteur', 'PA66', 'bought', '#3a3f47', H['charge'], 34, 'Deux fils AWG 18 et deux fils fins, une seule prise XT30(2+2)'),
 'faisceau_arret': ('Faisceau de l’arrêt d’urgence', 'PA66', 'bought', '#d9480f', H['arret'], 9, 'Gaine orange à part : les deux contacts du bouton en série avec la bobine du relais'),
 'faisceau_mur': ('Fils du mur', 'PA66', 'bought', '#e8b21e', H['mur'], 40, '12 V du convertisseur aux fusibles et à la borne, puis à la carte des roues. Fil AWG 12 et AWG 18'),
 'faisceau_s': ('Faisceaux du S', 'PA66', 'bought', '#3a3f47', H['s_tronc'], 60, 'S-A pour J1 et J2, S-B pour J3 à J7, deux fils AWG 16 chacun. Données et capteurs de J1 et J2 dans deux gaines fines'),
 'faisceau_usb': ('Câble USB du S', 'PA66', 'bought', '#8f969e', H['usb'], 14, 'USB 3 coudé : les deux caméras, par le hub de S3'),
 'cable_usb_roues': ('Câble USB de la carte des roues', 'PA66', 'bought', '#8f969e', H['usb_roues'], 10, 'USB-A vers USB-C de 15 cm, coudé'),
 'cable_usb_bras': ('Câble USB de la carte du bras', 'PA66', 'bought', '#8f969e', H['usb_bras'], 10, 'USB-A vers USB-C de 15 cm'),
 'cable_lidar': ('Câbles du LiDAR', 'PA66', 'bought', '#8f969e', H['lidar'], 24, 'Câble livré avec le LiDAR, puis USB de 50 cm dans le couloir du lest'),
 'cable_alim_pi': ('Câble du 5 V', 'PA66', 'bought', '#8f969e', H['usb_alim'], 8, 'Le câble USB-C du convertisseur, prise coudée'),
 'cable_roues_avant': ('Câble des roues avant', 'PA66', 'bought', '#3a3f47', H['roues_avant'], 8, 'Câble de servo standard 5264 à 3 fils, 40 cm : de la carte au moteur avant droit'),
 'cable_roues_arriere': ('Câble des roues arrière', 'PA66', 'bought', '#3a3f47', H['roues_arriere'], 8, 'Câble de servo standard 5264 à 3 fils, 40 cm : de la carte au moteur arrière droit'),
 'lien_avant': ('Lien des moteurs avant', 'PA66', 'bought', '#3a3f47', H['lien_avant'], 2, 'Câble livré avec le servo : du moteur droit au moteur gauche'),
 'lien_arriere': ('Lien des moteurs arrière', 'PA66', 'bought', '#3a3f47', H['lien_arriere'], 2, 'Câble livré avec le servo : du moteur droit au moteur gauche'),
 'attaches_cables': ('Attaches du mur', 'PETG', 'made by print(walls: 4, infill: 40)', '#d97757', H['clips_cables'], 5, 'Trois, clipsées sur le bord du mur par un téton ou un crochet')}
for i, (n, (ti, ma, fa, co, l, gr, no)) in enumerate(P.items()): ecrit(n, ti, ma, fa, co, [(a, T(v, f), c) for a, v, f, c in l], gr, no)
u = ''.join(f'  use {n} = part("{n}.part")\n' for n in P); q = ''.join(f'  joint pose_{n} = fixed(chassis.o, {n}.o, same_way: true)\n' for n in P)
s, a = re.subn(r'^(  use prise_charge = .*\n)', lambda m: m.group(1) + u, s, flags=re.M); s, b_ = re.subn(r'^(  joint pose_prise_charge = .*\n)', lambda m: m.group(1) + q, s, flags=re.M); assert a == b_ == 1
for n in P: j['design']['standIns'][n] = []      # no contact shape: the page allows 100 flexible parts
# neighbours
for n in ('cassette_avant', 'cassette_arriere', 'arret_urgence'):
    k = T(*M[n]); assert (N / f'{n}.stl.txt').exists(); f = N / f'{n}.part.txt'; t = f.read_text(); v0 = abs(mesh(SRC / f'{n}.stl.txt').volume); m0 = float(re.search(r'mass ([\d.]+) g', t).group(1)); r = abs(k.volume) / v0
    if n != 'arret_urgence': f.write_text(t.replace(f'mass {m0:g} g', f'mass {m0 * r:.4g} g')); print(f'{n:24s} {m0:g} -> {m0 * r:.4g} g')
    save(k, N / f'{n}.stl.txt')
f = N / 'arret_urgence.part.txt'; f.write_text(f.read_text().replace('branché sur la carte avant', 'deux contacts branchés sur la carte mère par leur propre gaine'))
import manifold3d as m3
L = man(T(*M['lest'])); ta = lambda z0, z1: m3.Manifold.cube([400, 300, z1 - z0]).translate([-200, -150, z0]); m0 = man(mesh(SRC / 'lest_haute.stl.txt')).volume() + man(mesh(SRC / 'lest_basse.stl.txt')).volume(); save(L ^ ta(31, 37), N / 'lest_basse.stl.txt'); save(L ^ ta(37, 50), N / 'lest_haute.stl.txt')
f = N / 'lest.part.txt'; f.write_text(f.read_text().replace('quatre trous taraudés M4 pour les supports de la carrosserie. 1.068e+04 g', f'cinq trous taraudés M4 : quatre pour les supports de la carrosserie, un pour le mur froid. {L.volume() * 7.85e-3:.4g} g')); print(f'lest {m0 * 7.85e-3:.0f} -> {L.volume() * 7.85e-3:.0f} g')
save(T(*M['vis_carrosserie']), N / 'vis_carrosserie_supports.stl.txt'); f = N / 'vis_carrosserie.part.txt'; f.write_text(f.read_text().replace('Quatre M4 × 12 pour les supports. La M4 de fermeture est masquée avec la carrosserie', 'Une M4 x 12 pour le support avant gauche. Les trois autres supports reviennent avec la carrosserie'))
k = man(T(*M['prise_charge'])); q = sorted(k.decompose(), key=lambda v: v.bounding_box()[0]); f = N / 'prise_charge.part.txt'; f.write_text(f.read_text().replace('Portée par support_avant_gauche', 'Deux pièces de panneau, trou de 12 mm, chacune serrée par son propre écrou derrière support_avant_gauche'))
assert len(q) in (2, 4); ec = [v for v in q if v.volume() < 900]; co = [v for v in q if v.volume() >= 900]
if ec: [save(U([a, b_]) if a ^ b_ else a, N / f'prise_charge_{n}.stl.txt') for n, a, b_ in zip(('prise', 'interrupteur'), co, ec)]
else: [save(v, N / f'prise_charge_{n}.stl.txt') for n, v in zip(('prise', 'interrupteur'), q)]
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
(N / 'main.asm.txt').write_text(s); (N / 'try_it.tab.txt').write_text(json.dumps(j, ensure_ascii=False))
(N / 'change.json').write_text(json.dumps({'title': 'Socle en pièces du commerce', 'reason': 'Batterie 24 V standard, convertisseurs, fusibles, relais, Raspberry Pi 5 et cartes Waveshare de LeKiwi et XLeRobot. Aucune carte sur mesure.'}, ensure_ascii=False))
v = lambda d: {f.name for f in d.iterdir()}; print('retirés', len(v(SRC) - v(N)), 'ajoutés', len(v(N) - v(SRC)), 'taille', round(sum(f.stat().st_size for f in N.iterdir()) / 1e6, 1), 'Mo ; avant', round(sum(f.stat().st_size for f in SRC.iterdir()) / 1e6, 1)); print('masse des pièces neuves', sum(p[5] for p in P.values()), 'g')
n = len(list(N.iterdir())); print('fichiers', n, 'sur 512'); assert n <= 512
