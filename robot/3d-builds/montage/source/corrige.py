"""Applies to a copy of the project the corrections found by mounting Nano in simulation, body, arm and head (the base is written by ../../thermique-cablage/source/ecrire.py).
PROJ=folder/project ./run.sh corrige.py [C1 C2 ...]      each correction once, on the output of ecrire.py; prints the contacts each one adds or removes
C1 hubs J1 and J2 screwed in the reducer    C2 motor plates J1 and J2    C3 pull tabs    C4 rib of S3-1    C5 two screw heads behind a lip    C6 hub out through the window    B1 ways to the motor plugs of the arm    B2 J3 clamped    B3 M2 and M3 that hold    T1 camera drawer"""
import sys
from atelier import *; import atelier as At
import base64
P_ = C0.P; k0 = pose_('deplie'); E0 = Etat('.*'); Y, Z1 = np.array([0, 1., 0]), 723.; U_ = lambda l: m3.Manifold.batch_boolean(list(l), m3.OpType.Add); inv = lambda M: np.linalg.inv(np.r_[M, [[0, 0, 0, 1]]])[:3]
box = lambda x0, x1, y0, y1, z0, z1: m3.Manifold.cube([float(x1 - x0), float(y1 - y0), float(z1 - z0)]).translate([float(x0), float(y0), float(z0)])
NEUF, AJOUT, RETIRE = {}, {}, set()                                       # name -> solid in the robot frame, at rest | part -> bodies added | bodies dropped
ORDRE = json.loads((P_ / '../ordre.json').read_text()) if (P_ / '../ordre.json').exists() and len(sys.argv) > 1 else {}
centre = lambda k: np.array(k.bounding_box()).reshape(2, 3).mean(0)
def stl(nom, k):
    if k.num_tri() > 40000: k = k.simplify(.02)
    g = k.to_mesh(); t = trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=False); (P_ / f'{nom}.stl.txt').write_text(base64.b64encode(t.export(file_type='stl')).decode())
def sol(n):
    """solid of a body or of a whole part, corrections included"""
    if n in NEUF: return NEUF[n]
    return U_([sol(x) for x in TAB(n) if x not in RETIRE]) if n not in TOUT else E0.sol(n)
def corps(n, fichier=None):
    """writes the part n back: bodies changed in NEUF, bodies added, bodies retired. Order kept in ordre.json"""
    M = inv(At._mat(n, k0)); L = [x for x in TOUT if nu(x) == n and x not in RETIRE]; k = [sol(x) for x in L] + AJOUT.get(n, [])
    if len(k) > 1 or n in ORDRE: ORDRE[n] = [centre(x.transform(M)).round(2).tolist() for x in k]
    stl(fichier or C0.MF[C0.uses[n][0]][1][0].replace('.stl', ''), U_(k).transform(M))
def ajoute_mesh(fichier, n, k): stl(fichier, U_([C0.solid(C0.mesh([f'{fichier}.stl']))[0]] + [x.transform(inv(At._mat(n, k0))) for x in k]))      # one coloured mesh of a part drawn in several
def texte(n, *R, masse=0):
    f = P_ / f'{C0.uses[n][0]}.txt'; t = f.read_text()
    for a, b in R: assert a in t, (n, a); t = t.replace(a, b)
    if masse:
        m = re.search(r'\n  mass ([\d.]+) g', t)
        if m: t = t.replace(m[0], f'\n  mass {float(m[1]) + masse:.4g} g')
    f.write_text(t)
def note(n, s, masse=0):
    f = P_ / f'{C0.uses[n][0]}.txt'; t = f.read_text(); i = t.rindex('  // ') if '  // ' in t else t.index('  color "'); i = t.index('\n', i) + 1; f.write_text(t[:i] + f'  // {s}\n' + t[i:]); texte(n, masse=masse) if masse else None
def piece(nom, titre, mat, fab, coul, dit, g, k, pere):
    """a new part, drawn in the robot frame, fixed to its neighbour"""
    M = inv(At._mat(pere, k0)); stl(nom, U_(k).transform(M)); ORDRE[nom] = [centre(x.transform(M)).round(2).tolist() for x in k]
    (P_ / f'{nom}.part.txt').write_text(f'partdown 2\npart "{titre}" {{\n  material "{mat}"\n  {fab}\n  color "{coul}"\n  // {dit}\n  mass {g:g} g\n\n  corps = import("{nom}.stl")\n\n  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n')
    f = P_ / 'main.asm.txt'; s = f.read_text(); s, a = re.subn(rf'^(  use {pere} = .*\n)', lambda m: m.group(1) + f'  use {nom} = part("{nom}.part")\n', s, flags=re.M); q = re.search(rf'^  joint pose_{pere} = fixed\((\w+)\.o, {pere}\.o, same_way: true\)\n', s, re.M); assert a == 1 and q
    f.write_text(s.replace(q[0], q[0] + f'  joint pose_{nom} = fixed({q[1]}.o, {nom}.o, same_way: true)\n')); design(lambda d: d['standIns'].__setitem__(nom, []))
def design(f_): f = P_ / 'try_it.tab.txt'; j = json.loads(f.read_text()); f_(j['design']); f.write_text(json.dumps(j, ensure_ascii=False))
def supprime(n):
    f = P_ / 'main.asm.txt'; s, a = re.subn(rf'^  (use {n} =|joint pose_{n} =).*\n', '', f.read_text(), flags=re.M); assert a == 2; f.write_text(s)
    def d_(d): d['flexible'] = [x for x in d['flexible'] if x != n]; d['standIns'].pop(n, None)
    design(d_); [(P_ / f'{q}.stl.txt').unlink() for q in re.findall(r'import\("([^"]+)\.stl"\)', (P_ / f'{n}.part.txt').read_text())]; (P_ / f'{n}.part.txt').unlink()
def un(k, nom):
    c = sorted(k.decompose(), key=lambda q: -q.volume()); reste = sum(q.volume() for q in c[1:]); print(f'   {nom} : {len(c)} morceau(x)' + (f', {reste:.0f} mm3 de copeaux retirés' if len(c) > 1 else '')); return c[0]
g_ = lambda n, rho: (NEUF[n].volume() - E0.sol(n).volume()) * rho
# ---- J1 and J2 : drawn on J1 (axis X, z = 723), J2 is the same assembly turned by B2
B2 = inv(np.array([[0, 0, -1, 984.], [0, 1, 0, 0], [-1, 0, 0, 462.]])); I4 = np.eye(4)[:3]; cx = lambda x0, x1, r, y=0, z=0: C0.cylindre([x0, y, Z1 + z], [1, 0, 0], x1 - x0, r, 64)
A45 = [(12 * np.cos(a), 12 * np.sin(a)) for a in np.radians((45, 135, 225, 315))]
JJ = dict(j1=dict(T=I4, plaque='mecanisme_j1#3', butee='mecanisme_j1#2', cachees=('mecanisme_j1#7', 'mecanisme_j1#5'), xm=10., pere='moyeu_j1', cart=['moteur_j1', 'mecanisme_j1#[02-8]', 'index_j1#1'], coque='s1_1', dep=(0, 0, 1)),
          j2=dict(T=B2, plaque='mecanisme_j2#0', butee='mecanisme_j2#8', cachees=('mecanisme_j2#3', 'mecanisme_j2#2'), xm=9., pere='moyeu_j2', cart=['moteur_j2', 'mecanisme_j2#[0-46-8]', 'index_j2#0'], coque='s2_2', dep=(-1, 0, 0)))
def C1():
    for j, d in JJ.items():
        T = d['T']; n = f'moyeu_{j}'; k = sol(n).transform(inv(T)); k = k - (cx(8.8, 10.5, 24.8) - cx(8.7, 10.6, 5.1)) + cx(8.7, d['xm'], 23.5)
        for y, z in ((-26.4, -7.6), (-26.4, 7.6), (26.4, -7.6), (26.4, 7.6)): k = k + cx(-4, 8.8, 3.2, y, z)
        for y, z in A45: k = k - cx(-9, 11, 2.25, y, z) - cx(-9, 1, 3.9, y, z)
        for y in (-12, 12): k = k - cx(1, 11, 2, y)                          # two dowels take the torque, the screws only clamp
        NEUF[n] = un(k, n).transform(T); corps(n); note(n, 'Vissé dans la sortie du réducteur par quatre M4 x 16 à 12 mm de l’axe, et deux goupilles de 4 qui prennent le couple : plateau du réducteur à percer et tarauder, comme à J3', g_(n, 2.7e-3))
        s = ((cx(6.5, 18, 34.3) - cx(6.4, 18.1, 31.05)) ^ box(6.5, 18, -4.8, 4.8, Z1 - 40, Z1)) + ((cx(17.9, 26.9, 34.3) - cx(17.8, 27.4, 30.05)) ^ box(17.9, 26.9, -9.2, 9.2, Z1 - 40, Z1)); v = []
        for y in (-6, 6): s = s - C0.cylindre([23.8, y, Z1 - 40], [0, 0, 1], 12, 1.7) - m3.Manifold.cylinder(1.8, 3.1, 1.5, 32).translate([23.8, y, Z1 - 33.75]) - C0.cylindre([23.8, y, Z1 - 40], [0, 0, 1], 6.3, 3.1); v.append((m3.Manifold.cylinder(1.7, 2.9, 1.5, 32).translate([23.8, y, Z1 - 33.7]) + C0.cylindre([23.8, y, Z1 - 32.1], [0, 0, 1], 6.4, 1.5)).transform(T))
        NEUF[d['butee']] = s.transform(T); AJOUT[f'mecanisme_{j}'] = v; corps(f'mecanisme_{j}'); texte(f'mecanisme_{j}', masse=g_(d['butee'], 2.7e-3) + .9)
        V = [(cx(-3, 1, 3.5, y, z) + cx(.9, 17, 2, y, z)).transform(T) for y, z in A45] + [cx(1.3, 17.3, 1.98, y).transform(T) for y in (-12, 12)]; NEUF[f'vis_moyeu_{j}'] = U_(V)
        piece(f'vis_moyeu_{j}', f'Vis et goupilles du moyeu {j.upper()}', '304 stainless', 'bought', '#7b828a', 'Quatre M4 x 16, clé de 3 par le mât. Deux goupilles 4 x 16 chassées dans le plateau du réducteur avant de poser le moyeu', 12.4, V, d['pere'])
        note(f'mecanisme_{j}', 'Butée tenue par deux M3 x 8 de classe 12.9 dans la couronne du réducteur')
def C2():
    NV = [(29.5 * np.cos(a), 29.5 * np.sin(a)) for a in np.radians((28.3, 105.7))]; OV = [(-19., 22.5), (22.6, 19.)]
    for j, d in JJ.items():
        T = d['T']; k = sol(d['plaque']).transform(inv(T)) - m3.Manifold.batch_hull([cx(32.4, 37.7, 3, y, z) for y in (-46.6, 13.4) for z in (-12.5, 12.5)])
        for y, z in OV: k = k + cx(33.5, 37.5, 2., y, z)
        for y, z in NV: k = k - cx(31, 38, 1.6, y, z) - cx(35.95, 120, 3.1, y, z)
        NEUF[d['plaque']] = un(k, d['plaque']).transform(T)
        for n, (y, z) in zip(d['cachees'], NV): NEUF[n] = (cx(29.7, 36, 1.5, y, z) + cx(36, 38.9, 2.75, y, z)).transform(T)
        corps(f'mecanisme_{j}'); note(f'mecanisme_{j}', 'Ouverture rectangulaire : la platine passe droit par-dessus le moteur, et ses quatre M3 se vissent par l’arrière')
        c = U_([sol(x) for x in TAB(d['cart'])]); a = np.array(d['dep'], float); NEUF[d['coque']] = un(sol(d['coque']) - U_([c.translate(a * t) for t in np.arange(.5, 32, 1.5)]), d['coque']); corps(d['coque'])
def C3():
    for j, a in (('j1', 14.2), ('j2', 14.2)):
        L = []
        base_k = sol(f'poignee_{j}') if f'poignee_{j}' in NEUF else E0.sol(f'poignee_{j}')
        for c in sorted(base_k.decompose(), key=lambda c: -c.volume())[:2]:
            b = centre(c); q = m3.Manifold.cube([2, 20.8, 14] if j == 'j1' else [14, 20.8, 2], True).translate([0, -10.4, 0]).rotate([0, a, 0]); L.append(q.translate([b[0], -55.5, b[2]]))
        ajoute_mesh(f'poignee_{j}_rubans', f'poignee_{j}', L); NEUF[f'poignee_{j}'] = U_([base_k] + L); note(f'poignee_{j}', 'Une languette souple de 14 x 20 mm par moitié : sans elle, les doigts ne la ressortent pas')
    for p, n, a in (('prise_s1', 'prise_s1#2', 26.6), ('prise_s2', 'prise_s2#1', -63.4)):
        c = E0.bb(n).mean(0); t = m3.Manifold.cube([14, 20.8, 2], True).translate([0, -10.4, 0]).rotate([0, a, 0]).translate([c[0], -53.2, c[2]]); NEUF[n] = sol(n) + t
        M = inv(At._mat(p, k0)); ORDRE[p] = [centre(sol(x).transform(M)).round(2).tolist() for x in TOUT if nu(x) == p]; ajoute_mesh(f'{p}_manchons', p, [t]); note(p, 'Languette souple de 14 x 20 mm sur la prise du moteur, pour la ressortir')
def C4():
    NEUF['s3_1'] = un(sol('s3_1') - box(-209.3, -204.3, -35.2, -29, 1179, 1184), 's3_1'); corps('s3_1'); note('s3_1', 'Nervure ouverte devant le convertisseur du hub : le hub entre et ressort par la fenêtre de la caméra')
UA, UB = np.array([.5, 0, np.sqrt(3) / 2]), np.array([.5, 0, -np.sqrt(3) / 2]); N3, NA = np.cross(Y, UB), np.cross(UA, Y); J3, J4, J5 = np.array([0, 0, 1245.]), np.array([190., 0, 1245 - 190 * np.sqrt(3)]), np.array([360., 0, 1210.4])
def boite(o, ax, lo, hi, w=2):
    """box in the frame o, ax; its corners are rounded around the axis w, 2 mm: no notch where a layer would open"""
    A = np.stack(ax).T; q = [i for i in range(3) if i != w]; r = min(2., *((hi[i] - lo[i]) / 2 - .01 for i in q)); A = A if np.linalg.det(A) > 0 else A @ np.diag([-1 if i == w else 1 for i in range(3)]); lo, hi = np.array(lo, float), np.array(hi, float)
    if np.linalg.det(np.stack(ax).T) < 0: lo[w], hi[w] = -hi[w], -lo[w]
    P = [(x, y) for x in (lo[q[0]] + r, hi[q[0]] - r) for y in (lo[q[1]] + r, hi[q[1]] - r)]; e = np.eye(3)
    return m3.Manifold.batch_hull([C0.cylindre(o + A @ (e[q[0]] * x + e[q[1]] * y + e[w] * lo[w]), A @ e[w], hi[w] - lo[w], r, 24) for x, y in P])
def B1():
    F3, F4, F5, F6 = (UB, Y, N3), (-UB, Y, N3), (-UA, Y, NA), (UA, Y, NA)
    C = dict(bras=[(J3, F3, (4, -29, 14.9), (34, 14, 24)), (J3, F3, (33, -27.5, 14.9), (54, -19.5, 26)), (J3, F3, (49.2, -9, -6), (53.8, 3.2, 17)), (J3, F3, (49.2, -27.5, 11), (53.8, -3, 17))],          # window on the plug, groove along the side, way behind the tail of the motor
             bras_2=[(J4, F4, (49.2, -4, -4), (53.8, 29, 8.5)), (J4, F4, (12, 22, 14.9), (53.8, 29, 17.6)), (J4, F4, (49.2, 22, 8), (53.8, 29, 17.6)), (J4, F4, (6.2, 15.8, 14.9), (18.7, 29, 24))],
             avant_bras_2=[(J5, F5, (11.7, -21, -10.3), (16.6, -15.2, 10.3), 1), (J5, F5, (14, -21, .5), (30.5, -17., 9.9), 1)], poignet=[(J5, F6, (20.5, 7.5, -.6), (29, 18.6, 10.4), 0)])
    for (n, L), j in zip(C.items(), ('J3', 'J4', 'J5', 'J6')): NEUF[n] = un(sol(n) - U_([boite(*b) for b in L]), n); corps(n); note(n, f'Passage ouvert jusqu’à la prise du moteur {j} : le fil arrive par la queue, la prise est sur le flanc' if j < 'J5' else f'Passage ouvert jusqu’à la prise du moteur {j}, au dos du moteur', dict(J3=-1.6, J4=-1.4, J5=-.6, J6=-.2)[j])
def B2():
    V = [E0.bb(f'mecanisme_j3#{i}').mean(0) for i in range(6)]; c = C0.cylindre; b = c([0, 41.9, 1245.], Y, 1.5, 23.5, 96) - c([0, 41, 1245.], Y, 3, 7.9, 48) - U_([c([v[0], 41, v[2]], Y, 4, 2.05) for v in V])
    NEUF['s3_2'] = un(sol('s3_2') + b - U_([c([v[0], 51., v[2]], Y, 4.2, 4.2, 48) for v in V]), 's3_2'); corps('s3_2'); note('s3_2', 'Joue de J3 : bossage de 1,4 mm contre le réducteur, six lamages Ø 8,4 débouchants pour une rondelle Ø 8', 2.8)
    for i in range(6): NEUF[f'mecanisme_j3#{i}'] = (sol(f'mecanisme_j3#{i}').translate([0, .5, 0]) ^ box(-99, 99, 35.5, 60, 1100, 1400)) + c([V[i][0], 51, V[i][2]], Y, .5, 4)
    corps('mecanisme_j3'); note('mecanisme_j3', 'Six M4 x 16 et rondelles Ø 8 dans la sortie du réducteur, 6,4 mm de filet : elles tirent le moteur de 0,9 mm contre la joue. Resserrer après une semaine, le PETG flue')
    f = P_ / 'main.asm.txt'; s = f.read_text(); a = 'moteur_j3.o, same_way: true, offset_a: place(origin: [0, 41, 0]'; assert a in s; f.write_text(s.replace(a, a.replace('41,', '41.9,'))); NEUF['moteur_j3'] = E0.sol('moteur_j3').translate([0, .9, 0]); supprime('axe_j3')
    NEUF['bras'] = un(sol('bras') - (U_([E0.sol('moteur_j3').translate([0, t, 0]) for t in (.9, 1.3)]) ^ box(8, 40, -29.5, -20, 1194, 1214)), 'bras'); corps('bras')
def B3():
    k = sol('s3_2'); c = C0.cylindre
    for i in range(5): b = E0.bb(f'vis_tambours_s3#{i}'); m = b.mean(0); y0 = -47.9 if i < 2 else -51.; k = k + (c([m[0], -44. - 4. + 0, m[2]], Y, 4, 1.4) if i < 2 else c([m[0], -48.6, m[2]], Y, 2.85, 1.4)) - c([m[0], -52, m[2]], Y, 12, .8)
    NEUF['s3_2'] = un(k, 's3_2'); corps('s3_2'); note('s3_2', 'Cinq avant-trous Ø 1,6 pour les M2 autoformeuses du capot J3 et du couvercle')
    p = 'vis_tambours_avant_bras'; AJOUT[p] = [c([x, -19.9, z], Y, 7.5, 1, 24) + m3.Manifold.cylinder(1.1, 1.9, 1, 24).rotate([-90, 0, 0]).translate([x, -20.4, z]) for x, z in ((347., 1208.3), (364.65, 1198.05))]; corps(p); note(p, 'Deux M2 x 8 fraisées tiennent le moteur J5, vissées depuis le fond du tambour avant d’enrouler les fils', .6)
    k = sol('bras')
    for i in (4, 5, 6): b = E0.bb(f'vis_tambours_bras#{i}').mean(0); k = k - c([b[0], -36, b[2]], Y, 3.9, 1.7)
    NEUF['bras'] = un(k, 'bras'); corps('bras')
def T1():
    from scene import LOC
    r = lambda w, h: m3.CrossSection.batch_hull([m3.CrossSection.circle(h / 2, 96).translate([s * (w / 2 - h / 2), 0]) for s in (-1, 1)]); q = (r(95.36, 30.9) - r(90.16, 25.7)).extrude(14).transform(np.array([[0, 0, 1, 2], [1, 0, 0, 0], [0, 1, 0, 0]], float)) ^ (box(0, 30, 36, 60, -8, 8) + box(0, 30, -60, -36, -8, 8))
    NEUF['tiroir_gemini'] = sol('tiroir_gemini') + q.transform(inv(LOC)); un(NEUF['tiroir_gemini'], 'tiroir_gemini'); corps('tiroir_gemini'); note('tiroir_gemini', 'Deux joues de 9 mm pour le tirer du bout des doigts. Coller une languette de 20 mm sur la fiche USB-C de la caméra', 1.4)
    n = 'vis_tiroir#2'; v = vis_de(E0, n)[0]; NEUF[n] = v.k ^ C0.cylindre(v.p - v.d, v.d, 1 + v.L - 4, 9); corps('vis_tiroir'); note('vis_tiroir', 'La vis du tiroir est une M4 x 8 captive')
    u = np.array([.73, 0, -.69]) / np.hypot(.73, .69); w = np.array([-u[2], 0, u[0]]); loc = sol('s3_1') ^ box(-250, -170, -60, 60, 1130, 1210)      # the support gives way, not S3: what it met on its way in is carved out of it
    NEUF['support_hub'] = un(sol('support_hub') - U_([loc.translate(-u * t + [0, dy, 0] + w * dw) for t in np.arange(.5, 17.6, .5) for dy in (-.3, .3) for dw in (-.3, .3)]), 'support_hub'); corps('support_hub'); note('support_hub', 'Coins entaillés : il se pose dans S3-1 avant la seconde pièce, sans forcer')
def C6():
    # the hub tips out through the window of the camera once S3 is closed: both inner edges of the window are broken, 3 mm
    s = 2 ** -.5; R = np.array([[s, 0, s], [0, 1, 0], [s, 0, -s]])                                                                                  # columns: up along the slope, y, inwards to outwards
    ch = [m3.Manifold.cube([5.2, y1 - y0, 5.2], True).rotate([0, 45, 0]).translate([b, (y0 + y1) / 2, a]).transform(np.c_[np.c_[R[:, 0], R[:, 1], R[:, 2]], [0, 0, 0]]) for b, a, y0, y1 in ((680.1, -929.3, -40, 40), (711.5, -929.3, -40, 40))]
    v = sol('s3_1'); NEUF['s3_1'] = un(v - U_(ch), 's3_1'); print('   ôté', round(v.volume() - NEUF['s3_1'].volume()), 'mm3'); corps('s3_1'); note('s3_1', 'Arêtes intérieures de la fenêtre cassées de 3 mm : le hub sort en basculant, S3 fermé', -2.1)
def C5():
    for n, p, r_, L in (('vis_bras', 'bras_2', 4.4, 8), ('vis_j2s3', 's3_1', 6.3, 6)):          # a lip of plastic closed the counterbore: the key could not get in
        v = vis_de(E0, n)[0]; NEUF[p] = un(sol(p) - C0.cylindre(v.p - v.d * L, v.d, L, r_, 48), p); corps(p)
def C8():
    """S1/S2 ergonomic & harness simplifications: S1 rest lugs (solo mount), Ø 4 assembly pin holes, J2 motor plug claws, J2 handle trimmed to 1xXT30+USB-C"""
    # 1. Two rest lugs on s1_4 sitting cleanly on top of the aluminium foot brackets (Z=244), joined 0.6 mm into s1_4's Y=±56 walls
    erg = box(162, 174, -61.0, -55.4, 244.0, 250.0) + box(162, 174, 55.4, 61.0, 244.0, 250.0)
    NEUF['s1_4'] = un(sol('s1_4') + erg, 's1_4'); corps('s1_4'); note('s1_4', 'Deux ergots de repos à Z 244 sur les équerres : ils mettent les trous des axes en face. S1 se pose à deux, son centre de masse est hors de cet appui', .8)
    # 2. Ø 4.2 mm assembly pin hole in rigid body s1_1/s2_2 -> moyeu_j1/j2 at x=8, z=723 (side -Y): zero hit on cover, stop ring or motor
    pin1 = C0.cylindre([8.0, -57.0, Z1], Y, 35.0, 2.1, 32)
    for j, d in JJ.items():
        T = d['T']; p_ = pin1.transform(T)
        NEUF[d['coque']] = un(sol(d['coque']) - p_, d['coque']); corps(d['coque'])
        NEUF[d['pere']] = un(sol(d['pere']) - p_, d['pere']); corps(d['pere'])
    note('s1_1', 'Trou Ø 4,2 pour la goupille lisse de montage de J1. Le capteur Hall se colle dans sa poche')
    # 3. Printed retaining claws for prise_s2#1 on s2_2 (at z_loc=+12, clear of the pull ribbon of C3)
    c1 = E0.bb('prise_s2#1').mean(0)
    zl = 12.0          # each hook covers the front of the plug by 0.9 mm, 45 degrees outside: arms 1.6 x 13 mm, 1.3 % of strain when they open
    croc = lambda s, x: m3.Manifold.hull(m3.Manifold.cube([2.2, .5, 5.5], True).translate([x + s * 1.1, -8.95, zl]) + m3.Manifold.cube([.6, 1.6, 5.5], True).translate([x + s * 1.9, -9.45, zl]))
    gr = U_([
        m3.Manifold.cube([1.6, 13.0, 5.5], True).translate([-5.8, -3.2, zl]), croc(-1, -3.4),
        m3.Manifold.cube([1.6, 13.0, 5.5], True).translate([6.2, -3.2, zl]), croc(1, 3.6),
    ]).rotate([0, -26.6, 0]).translate(c1)
    NEUF['s2_2'] = un(sol('s2_2') + gr, 's2_2'); corps('s2_2'); note('s2_2', 'Griffes de retenue pour la prise moteur J2, trou Ø 4,2 pour la goupille de montage. Le capteur Hall se colle dans sa poche', .4)
    # 4. Trim J2 handle to 1xXT30(2+2) (active S-B) + USB-C (naturally asymmetric, -13 g on S3); keep prises_j2_usb.stl intact
    RETIRE.add('prises_j2#0'); M_pr = At._mat('prises_j2', k0)
    xt_all = C0.solid(C0.mesh(['prises_j2_xt.stl']))[0].transform(M_pr)
    xt_keep = max((c for c in xt_all.decompose() if centre(c)[0] > -255), key=lambda c: c.volume())
    stl('prises_j2_xt', xt_keep.transform(inv(M_pr)))
    ORDRE['prises_j2'] = [centre(sol(x).transform(inv(M_pr))).round(2).tolist() for x in TOUT if nu(x) == 'prises_j2' and x not in RETIRE]
    note('prises_j2', 'Une seule XT30(2+2) pour S-B (J3-J7 + hub 5 V) et USB-C : la seconde XT30 (S-A morte) est supprimée')
    M_pj = At._mat('poignee_j2', k0); clip_m = box(-260.5, -220.0, -80.0, -20.0, 1020.0, 1080.0); clip_r = box(-259.5, -220.0, -80.0, -20.0, 1020.0, 1080.0)
    pj_m = C0.solid(C0.mesh(['poignee_j2_moities.stl']))[0].transform(M_pj) ^ clip_m
    pj_r = C0.solid(C0.mesh(['poignee_j2_rubans.stl']))[0].transform(M_pj) ^ clip_r
    stl('poignee_j2_moities', pj_m.transform(inv(M_pj))); stl('poignee_j2_rubans', pj_r.transform(inv(M_pj)))
    NEUF['poignee_j2'] = U_([pj_m, pj_r]); note('poignee_j2', 'Poignée J2 réduite à 1 XT30(2+2) + USB-C (détrompage asymétrique naturel, -13 g sur S3)')
def C9():
    """Pry notches of 2.5 mm on the covers J4 and J5. The six cover screws stay: without them the covers slide out"""
    # 2.5 mm hex pry notch on capot_j4 and capot_j5 (away from M3 screws)
    NEUF['capot_j4'] = un(sol('capot_j4') - box(193.0, 198.5, -43.5, -40.5, 938.2, 941.5), 'capot_j4'); corps('capot_j4'); note('capot_j4', 'Encoche tournevis 2,5 sur le bord supérieur pour le décoller sans clé coudée')
    NEUF['capot_j5'] = un(sol('capot_j5') - box(364.0, 369.5, -36.5, -33.5, 1185.5, 1188.8), 'capot_j5'); corps('capot_j5'); note('capot_j5', 'Encoche tournevis 2,5 sur le bord inférieur pour le décoller sans clé coudée')
def C10():
    """Fasteners: M4x14->M4x16 on the wheels, Gemini M2.5x8->M3x6 (Orbbec data sheet)"""
    # 1. Wheel hub screws M4 x 14 -> M4 x 16 (shared essieu_roue.stl: modify once, drill r=2.15 through-bore in hub so 5 bodies stay separate)
    n = 'essieu_avant_gauche'; b0 = sol(f'{n}#0')
    for i in range(1, 5):
        k_ = f'{n}#{i}'; v = vis_de(E0, k_)[0]
        b0 = b0 - C0.cylindre(v.p + v.d * (v.L - 6.0), v.d, 12.0, 2.15, 24)
        NEUF[k_] = sol(k_) + C0.cylindre(v.p + v.d * (v.L - 1.5), v.d, 3.5, 2.0, 24)
    NEUF[f'{n}#0'] = un(b0, f'{n}#0'); corps(n); note(n, 'Quatre M4 x 16 (unifiées avec les moyeux J1/J2 et J3)')
    # 2. Orbbec Gemini 335 datasheet fix: 2 x M3 x 6 CHC (2.7 mm engagement <= 3.0 mm max, 0.7 mm counterbore in tiroir_gemini)
    tg = sol('tiroir_gemini')
    for i in (0, 1):
        k_ = f'vis_tiroir#{i}'; v = vis_de(E0, k_)[0]
        tg = tg - C0.cylindre(v.p - v.d * 1.0, v.d, 4.7, 3.1, 32) - C0.cylindre(v.p, v.d, 8.0, 1.65, 24)
        NEUF[k_] = C0.cylindre(v.p + v.d * .7, v.d, 3.0, 2.75, 24) + C0.cylindre(v.p + v.d * 3.6, v.d, 6.1, 1.5, 24)
    NEUF['tiroir_gemini'] = un(tg, 'tiroir_gemini'); corps('tiroir_gemini'); note('tiroir_gemini', 'Lamages 0,7 mm pour 2 x M3 x 6 (fiche Orbbec Gemini 335, 2,7 mm engagés)')
    corps('vis_tiroir'); note('vis_tiroir', 'Deux M3 x 6 pour la Gemini 335 (correction fiche constructeur) et une M4 x 8 captive')
    note('cables_bras', 'Faisceau continu 5 fils silicone souples AWG 18 (dérivation J6 intégrée, 8 repères thermorétractables colorés aux 4 tambours : zéro comptage de tours)')
if __name__ == '__main__':
    L = sys.argv[1:] or ['C1', 'C2', 'C8', 'C3', 'C4', 'C5', 'C6', 'B1', 'B2', 'B3', 'T1', 'C9', 'C10']
    for c in L: print('==', c); globals()[c](); (P_ / '../ordre.json').write_text(json.dumps(ORDRE))
    # contacts added and removed, on the solids at rest; screws in their thread are expected
    N = {n: k for n, k in NEUF.items()}; AV = lambda n: E0.sol(n) if n in TOUT or nu(n) in C0.uses else None; vu = set()
    for n, k in N.items():
        a0 = AV(n) if n in TOUT else None
        for m in TOUT:
            if m == n or m in RETIRE or est_souple(m) or (m == 'axe_j3' and 'B2' in L): continue
            q = sol(m)
            if not C0.bbx(k.bounding_box(), q.bounding_box()) or (m, n) in vu: continue
            v = (k ^ q).volume(); w = (a0 ^ E0.sol(m)).volume() if a0 is not None else 0; vu.add((n, m))
            if abs(v - w) > .5: print(f'   {n} x {m} : {w:.1f} -> {v:.1f} mm3')
    print('masses, g :', {n: round((k.volume() - E0.sol(n).volume()) * 1.27e-3, 1) for n, k in N.items() if n in TOUT and n.startswith(('s', 'bras', 'avant', 'poignet', 'tiroir'))})
