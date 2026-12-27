"""Writes the two phones in one/index.html and their styles in one/one.css: glass panels over the screen, a plan as a robot vacuum draws it, in greys.
What never moves, glass and blurs, goes into a picture, images/telephones.webp, drawn by Chrome: as SVG it stopped the page for a third of a second when it came into view. Only the words and what moves stay SVG (vit).
Needs Chrome and cwebp."""
import re, subprocess, tempfile
from pathlib import Path
P = str(Path(__file__).resolve().parents[1] / 'index.html')
O, V = '#ff5a14', '#1f9d4d'
n = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
defs, ids = [], iter(range(99))
vit = lambda s: f'\x01{s}\x02'      # what is not in the picture
fixe = lambda s: s.replace('\x01', '').replace('\x02', '')


def separe(s):      # what goes in the picture, what stays SVG
    a, b, k = [], [], 0
    for x in re.split('([\x01\x02])', s):
        if x == '\x01': k += 1
        elif x == '\x02': k -= 1
        else: (b if k else a).append(x)
    return ''.join(a), ''.join(b)


def t(x, y, sz, fr, en=None, w=400, f=None, a=None, c=None, plus=''):
    at = f' x="{n(x)}" y="{n(y)}" font-size="{sz}"'
    if w != 400: at += f' font-weight="{w}"'
    if f: at += f' fill="{f}"'
    if a: at += f' text-anchor="{a}"'
    if c: at += f' class="{c}"'
    if en: at += f' data-en="{en}"'
    return vit(f'<text{at}{plus}>{fr}</text>')


def trait(d, c, l=2, plus=''): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{l}" stroke-linecap="round" stroke-linejoin="round"{plus}/>'


def tick(x, y, r, i=None):
    k = r / 11
    return vit(f'<g class="ok"' + (f' style="--t: {i}s"' if i else '') + f'><circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{V}"/>' + trait(f'm{n(x - 4.8 * k)} {n(y + .4 * k)} {n(3.5 * k)} {n(3.5 * k)} {n(6.4 * k)}-{n(7.2 * k)}', '#fff', n(2.2 * k)) + '</g>')


def verre(x, y, w, h, r, fond, sombre=False, loupe=None, ombre=True, teinte=None):
    """A piece of glass: what is behind (fond), blurred, bent along the edge, under a light tint, with a bright rim"""
    i = next(ids); cx, cy = x + w / 2, y + h / 2; R = f'x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}"'
    defs.append(f'<clipPath id="v{i}"><rect {R}/></clipPath>'); s = ''
    if ombre: s += ''.join(f'<rect x="{n(x - k)}" y="{n(y - k + 7)}" width="{n(w + 2 * k)}" height="{n(h + 2 * k)}" rx="{n(r + k)}" fill="{"#000" if sombre else "#1b2b38"}" fill-opacity="{.07 if sombre else .016}"/>' for k in (9, 5, 2))
    if fond:
        s += f'<g clip-path="url(#v{i})"><use href="#{fond}" filter="url(#flou)"/>'
        if loupe:      # the edge bends what is behind
            defs.append(f'<mask id="b{i}" maskUnits="userSpaceOnUse" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"><rect {R} fill="none" stroke="#fff" stroke-width="{2 * loupe}"/></mask>')
            s += f'<g mask="url(#b{i})"><use href="#{fond}" transform="translate({n(cx)} {n(cy)}) scale({n(1 - 5.2 * loupe / w)} {n(1 - 5.2 * loupe / h)}) translate({n(-cx)} {n(-cy)})"/></g>'
        s += '</g>'
    s += f'<rect {R} fill="{teinte or ("url(#fume)" if sombre else "url(#lait)")}"/><rect x="{n(x + .7)}" y="{n(y + .7)}" width="{n(w - 1.4)}" height="{n(h - 1.4)}" rx="{n(r - .7)}" fill="none" stroke="url(#{"filetN" if sombre else "filet"})" stroke-width="1.4"/>'
    return s


def cadre(w, h, r, b, c0, c1):      # the soft shadow, the metal, the black edge
    s = ''.join(f'<rect x="{-b - k}" y="{-b - k + 14}" width="{w + 2 * b + 2 * k}" height="{h + 2 * b + 2 * k}" rx="{r + b + k}" fill="#1b2330" fill-opacity=".018"/>' for k in (22, 17, 12, 8, 4))
    return s + f'<rect x="{-b}" y="{-b}" width="{w + 2 * b}" height="{h + 2 * b}" rx="{r + b}" fill="url(#{c0})"/><rect x="{-b + 4}" y="{-b + 4}" width="{w + 2 * b - 8}" height="{h + 2 * b - 8}" rx="{r + b - 4}" fill="#0b0b0d"/><rect width="{w}" height="{h}" rx="{r}" fill="{c1}"/>'


MOTEUR = 'M0-3.6a3.6 3.6 0 1 0 .01 0M0-9.4v2.4M0 7v2.4M-9.4 0h2.4M7 0h2.4M-6.6-6.6l1.7 1.7M4.9 4.9l1.7 1.7M-6.6 6.6l1.7-1.7M4.9-4.9l1.7-1.7'
PILE = 'M-9.5-4.5h16v9h-16zM9.5-1.5v3M-6.5-1.5v3M-3-1.5v3M.5-1.5v3'
OEIL = 'M-10 0Q0-10.5 10 0Q0 10.5-10 0zM0-2.9a2.9 2.9 0 1 0 .01 0'
ROUE = 'M0-8.5a8.5 8.5 0 1 0 .01 0M0-2.6a2.6 2.6 0 1 0 .01 0M0-8.5v5.9M0 2.6v5.9M-8.5 0h5.9M2.6 0h5.9'
MAISON = 'M-8.5.5 0-7.5 8.5.500M-6-1.500v8.500h12v-8.500'.replace('.500', '.5')
PLAN = 'M-8-6.500 -2.700-8.500 2.700-6.500 8-8.500V6.500L2.700 8.500-2.700 6.500-8 8.500zM-2.700-8.500v15M2.700-6.500v15'.replace('.500', '.5').replace('.700', '.7')
COEUR = 'M0 7.500C-4 4.300-8.500 1-8.500-3A4.300 4.300 0 0 1 0-4.300 4.300 4.300 0 0 1 8.500-3C8.500 1 4 4.300 0 7.500z'.replace('.500', '.5').replace('.300', '.3')
LOGO = 'M0 -309A309 309 0 1 0 0 309A309 309 0 1 0 0 -309ZM0 -213A213 213 0 1 1 0 213A213 213 0 1 1 0 -213ZM123 270H185V347H291Q309 347 309 365V450A56 56 0 0 1 198 433H-198A56 56 0 0 1 -309 450V365Q-309 347 -291 347H123Z'      # the o of the logo
icone = lambda x, y, d, c, l=2, k=1: f'<g transform="translate({n(x)} {n(y)})' + (f' scale({k})' if k != 1 else '') + f'">{trait(d, c, l)}</g>'
logo = lambda x, y, k, c: f'<path transform="translate({n(x)} {n(y - 95 * k)}) scale({k})" fill-rule="evenodd" fill="{c}" d="{LOGO}"/>'

# ---------- the iPhone: One in the light, its state on glass ----------
G = '#6c7078'
def rang(y, d, fr, en, v, ven, i, trait_=True):
    return icone(47, y, d, '#1d1d1f', 1.9) + t(76, y + 6, 17, fr, en, w=500) + t(322, y + 5.5, 16, v, ven, f=G, a='end') + tick(341, y, 9, i) + (f'<path d="M76 {y + 29}h276" stroke="#1d1d1f" stroke-opacity=".08"/>' if trait_ else '')


def pin(x, y, px, py, w, fr, en, i, gauche):      # a point on the robot, its line, its pill of glass
    b = px + w if gauche else px
    return f'<path d="M{x} {y}L{b} {py}" stroke="{V}" stroke-width="1.4"/><circle cx="{x}" cy="{y}" r="4.5" fill="{V}" stroke="#fff" stroke-width="2"/>' + verre(px, py - 17, w, 34, 17, 'one') + tick(px + 18, py, 8.5, i) + t(px + 33, py + 5, 14.5, fr, en, w=600)


H = 40      # how much lower than in its picture One is
fond = f'<g id="one"><rect width="390" height="844" rx="56" fill="url(#menthe)"/><rect width="390" height="844" rx="56" fill="url(#lueur)"/><ellipse cx="197" cy="{362 + H}" rx="172" ry="50" fill="{V}" fill-opacity=".09" stroke="{V}" stroke-opacity=".5" stroke-width="1.6"/><ellipse cx="197" cy="{362 + H}" rx="128" ry="36" fill="none" stroke="{V}" stroke-opacity=".28" stroke-width="1.4"/><image href="images/app.webp" x="-18.5" y="{112 + H}" width="427" height="358"/></g>'
liste = '<g id="liste">' + verre(14, 442, 362, 306, 36, 'one', loupe=9) + rang(478, MOTEUR, 'Moteurs', 'Motors', 'Normaux', 'Normal', 1.4) + rang(536, PILE, 'Batterie', 'Battery', '98 %', '98%', 1.65) + rang(594, OEIL, 'Caméras et LiDAR', 'Cameras and LiDAR', 'Propres', 'Clean', 1.9) + rang(652, ROUE, 'Roues', 'Wheels', 'Libres', 'Free', 2.05) + fixe(rang(710, COEUR, 'Pinces', 'Grippers', 'Souples', 'Supple', 2.15, False)) + '</g>'      # the last row is behind the glass of the bar
iph = [
    '<g transform="translate(35 40) scale(.86)">',
    '  <path d="M-14 128v34M-14 190v62M-14 268v62M404 210v98" stroke="#b9b4ac" stroke-width="5" stroke-linecap="round"/>' + cadre(390, 844, 56, 12, 'metal', '#eef4f0'),
    '  <g clip-path="url(#ecranI)">' + fond + vit(f'<g clip-path="url(#sous)"><rect class="scan" x="30" y="{130 + H}" width="330" height="70" fill="url(#rayon)"/></g>'),
    '  <rect x="133" y="12" width="124" height="36" rx="18" fill="#0b0b0d"/>' + t(66, 37, 17, '9:41', w=600, a='middle') + '<path d="M300 35v-4M305.5 35v-6.5M311 35v-9M316.5 35v-12" stroke="#1d1d1f" stroke-width="3.4" stroke-linecap="round"/><rect x="327" y="22" width="26" height="14" rx="4.5" fill="none" stroke="#1d1d1f" stroke-opacity=".4"/><rect x="329" y="24" width="19" height="10" rx="2.6"/>',
    '  ' + t(24, 104, 34, 'Tout va bien', 'All is well', w=700, c='bilan') + t(24, 128, 16, 'Contrôlé aujourd’hui à 9:41', 'Checked today at 9:41', f=G, c='bilan') + verre(326, 70, 48, 48, 24, 'one') + icone(350, 94, 'M7.500-3A8 8 0 1 0 8 2M8.300-8v5.200h-5.200'.replace('.500', '.5').replace('.300', '.3').replace('.200', '.2'), '#1d1d1f', 2.2),
    '  ' + pin(159, 211 + H, 14, 178 + H, 84, 'Bras', 'Arm', .5, True) + pin(129, 323 + H, 14, 286 + H, 88, 'LiDAR', None, .85, True) + pin(212, 337 + H, 276, 258 + H, 100, 'Batterie', 'Battery', 1.2, False),
    '  ' + liste,
    '  ' + verre(20, 704, 274, 64, 32, 'liste', loupe=7) + '<rect x="25" y="709" width="90" height="54" rx="27" fill="#1d1d1f" fill-opacity=".09"/>'
    + icone(70, 728, COEUR, V, 2.1) + t(70, 755, 11.5, 'État', 'Status', w=600, f=V, a='middle') + icone(157, 728, PLAN, '#1d1d1f', 1.9) + t(157, 755, 11.5, 'Plan', 'Map', w=500, a='middle') + icone(244, 728, MAISON, '#1d1d1f', 1.9) + t(244, 755, 11.5, 'Tâches', 'Tasks', w=500, a='middle')
    + verre(306, 704, 64, 64, 32, 'liste', loupe=7) + logo(338, 736, .037, '#1d1d1f'),
    '  </g>',
    '</g>']

# ---------- the plan: outlines in steps, as a LiDAR sees them, a grey for each room, the furniture in pale ----------
def esc(x0, y0, x1, y1, k):      # a slanted edge, in steps
    r = []
    for i in range(k): r += [(x0 + (x1 - x0) * (i + 1) / k, y0 + (y1 - y0) * i / k), (x0 + (x1 - x0) * (i + 1) / k, y0 + (y1 - y0) * (i + 1) / k)]
    return r
MUR, PALE = '#8d9097', '#d9dbe0'
PIECES = dict(
    salon=('#b9bcc3', [(0, 12), (30, 12), (30, 0), (62, 0), (62, 4), (118, 4), (118, 0), (166, 0), (166, 50), (172, 50), (172, 150), (0, 150)]),
    repas=('#34363b', [(0, 150), (172, 150), (172, 222), (-4, 222), (-4, 178), (0, 178)]),
    cuisine=('#282a2e', [(-4, 222), (150, 222), (150, 238), (156, 238), (156, 326), (112, 326), (112, 334), (70, 334), (70, 330), (0, 330), (0, 262), (-4, 262)]),
    enfant=('#2e3035', [(180, 8), (196, 8), (196, 0), (322, 0), (322, 8), (340, 8), (340, 62), *esc(340, 62, 326, 86, 5), (326, 90), (300, 90), (300, 96), (180, 96)]),
    entree=('#3b3d43', [(180, 106), (208, 106), (208, 102), (238, 102), (238, 108), (264, 108), (264, 158), (246, 158), (246, 164), (214, 164), (214, 350), (180, 350)]),
    bain=('#26282c', [(222, 172), (300, 172), (300, 180), (338, 180), (338, 250), (330, 250), (330, 262), (222, 262)]),
    wc=('#303237', [(222, 270), (276, 270), (276, 276), (284, 276), (284, 308), (222, 308)]),
    bureau=('#36383d', [(0, 340), (62, 340), (62, 346), (148, 346), (148, 440), *esc(148, 440, 128, 462, 5), (52, 462), (52, 470), (8, 470), (8, 428), (0, 428)]),
    chambre=('#2b2d32', [(160, 360), (256, 360), (256, 318), (292, 318), (292, 324), (344, 324), (344, 470), (330, 470), (330, 500), (176, 500), (176, 488), (160, 488)]))
poly = lambda l: 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in l) + 'z'
r_ = lambda x, y, w, h, r=2.5: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'
sols = ''.join(f'<path d="{poly(l)}" fill="{c}"/>' for c, l in PIECES.values())
lattes = f'<path d="{"".join(poly(l) for k, (c, l) in PIECES.items() if k != "salon")}" fill="url(#lattes)"/><path d="{poly(PIECES["salon"][1])}" fill="url(#lattesC)"/>'
murs = f'<path d="{"".join(poly(l) for c, l in PIECES.values())}" fill="none" stroke="{MUR}" stroke-width="1.8"/>'
C = {k: v[0] for k, v in PIECES.items()}
portes = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>' for x, y, w, h, c in [(1, 148.5, 170, 1.5, C['salon']), (1, 150, 170, 1.5, C['repas']), (171, 184, 10, 24, C['entree']), (155, 288, 26, 24, C['entree']), (20, 220.5, 96, 3, C['repas']), (212.500, 196, 11, 22, C['entree']), (212.500, 282, 11, 18, C['entree']), (186, 348.500, 22, 13, C['entree']), (212, 95, 22, 13, C['entree']), (84, 332.500, 22, 15, C['bureau']), (180.900, 150, 32.200, 20, C['entree'])])
meubles = f'<g fill="{PALE}" fill-opacity=".8" stroke="#6d7077" stroke-width=".8">' + ''.join([
    r_(6, 34, 10, 88, 4), *[r_(17, 44 + 23 * i, 24, 22, 4) for i in range(3)], r_(8, 32, 33, 11, 4), r_(8, 114, 33, 11, 4), '<ellipse cx="80" cy="78" rx="14" ry="21"/>', r_(158, 60, 9, 58),      # sofa, table, TV
    *[r_(54 + 22 * i, y, 15, 8, 3) for i in range(3) for y in (162, 206)], r_(48, 171, 74, 34, 3),
    r_(294, 16, 36, 60, 5), r_(298, 19, 28, 13, 4), r_(200, 6, 52, 15, 2), '<circle cx="226" cy="30" r="7"/>',
    r_(304, 186, 28, 58, 11), r_(230, 175, 30, 12, 3), '<ellipse cx="272" cy="291" rx="8" ry="6"/>',
    r_(222, 404, 80, 78, 5), r_(226, 402, 35, 18, 4), r_(263, 402, 35, 18, 4), r_(206, 404, 13, 14, 2), r_(305, 404, 13, 14, 2),
    r_(6, 352, 16, 56, 2), '<circle cx="34" cy="380" r="8"/>', r_(60, 450, 50, 9, 2)]) + '</g>'
noirs = f'<g fill="#0a0a0c" stroke="{MUR}" stroke-width="1.4">' + r_(1, 236, 15, 76, 0) + r_(1, 313, 62, 16, 0) + r_(56, 262, 58, 19, 0) + '</g>'      # what it cannot get into: the units
SIGNES = dict(cuisine='M-4-1h8v2.5a2.5 2.5 0 0 1-2.5 2.5h-3a2.5 2.5 0 0 1-2.5-2.5zM-1.5-4v.8M1.5-4v.8', entree='M-2.7 4.2v-8.4h5.4v8.4zM.8.2h.01', bain='M0-4.6C2.4-1.9 3.3-.4 3.3 1a3.3 3.3 0 0 1-6.6 0C-3.3-.4-2.4-1.9 0-4.6z', lit='M-4.5 3.5v-7M-4.5 1.7h9v1.8M4.5 1.7v-1.5q0-1.5-1.5-1.5h-4.500v3'.replace('.500', '.5'), salon='M-4.500-.8v3.800h9v-3.800M-2.800.8v-4h5.600v4z'.replace('.500', '.5').replace('.800', '.8').replace('.600', '.6'), repas='M-2.8-4v2.600q0 1.400 1.400 1.400t1.400-1.400v-2.600M-1.400-4v8M2.800 4v-8q-1.800.8-1.800 4.300h1.800'.replace('.600', '.6').replace('.400', '.4').replace('.800', '.8').replace('.300', '.3'), bureau='M-4.500-1.500h9M-3.500-1.500v5M3.500-1.500v5M-1.500-4h3'.replace('.500', '.5'))
def nom(x, y, s, fr, en, vif=False):
    f, e = ('#1d1d1f', '#fff') if vif else ('#e3e4e8', '#1c1d20')
    return f'<g{"" if vif else " fill-opacity=" + chr(34) + ".78" + chr(34)}><circle cx="{x}" cy="{y}" r="8.500" fill="{f}"/>'.replace('.500', '.5') + icone(x, y, SIGNES[s], e, 1.35, .92) + t(x + 13, y + 4.6, 13.5, fr, en, w=600, f=f) + '</g>'
noms = nom(60, 136, 'salon', 'Salon', 'Living room', True).replace('x="60"', 'x="60"') + nom(60, 243, 'cuisine', 'Cuisine', 'Kitchen') + nom(206, 60, 'lit', 'Enfants', 'Kids') + nom(190, 134, 'entree', 'Entrée', 'Hall') + nom(234, 222, 'bain', 'Bain', 'Bath') + nom(50, 420, 'bureau', 'Bureau', 'Office') + nom(176, 380, 'lit', 'Chambre', 'Bedroom')
TRAJET = 'M13 200H18Q26 200 26 192V142Q26 134 34 134H42Q50 134 50 126V26Q50 14 62 14H140Q152 14 152 26V126Q152 138 140 138H128Q116 138 116 126V72'
JOUETS = [(72, 32), (139, 38), (139, 88), (97, 112), (68, 116)]
objets = ''.join(f'<circle cx="{x}" cy="{y}" r="4.2" fill="{O}" stroke="#fff" stroke-width="1.2" style="--t: {2.1 + .3 * i:.1f}s"/>' for i, (x, y) in enumerate(JOUETS))
KP = 'translate(24 128) scale(1.06)'
carte = f'<g id="plan"><rect width="412" height="915" fill="url(#nuit)"/><g transform="{KP}">{sols}{lattes}{murs}{portes}{noirs}{meubles}</g></g>'
vif = f'<g transform="{KP}"><path class="trace" pathLength="1" d="{TRAJET}" fill="none" stroke="#fff" stroke-opacity=".42" stroke-width="13" stroke-linejoin="round"/><path class="trace" pathLength="1" d="{TRAJET}" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>{noms}<rect x="-3" y="190" width="13" height="20" rx="4" fill="#f5f5f7"/>' + trait('M4.500 194.500l-3 5.500h3l-1.200 5', '#1d1d1f', 1.5).replace('.500', '.5').replace('.200', '.2') + f'<g class="jouets">{objets}</g><g class="point"><circle class="onde" r="12" fill="none" stroke="#fff" stroke-width="2"/><circle r="7" fill="#fff" stroke="#1d1d1f" stroke-width="2"/><path d="M0-10L-6-19A15 15 0 1 1 6-19z" fill="{O}" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/>' + logo(0, -31.5, .0255, '#fff') + '</g></g>'
g2, B = '#a3a6ad', '#fff'
andr = [
    '<g transform="translate(382 100) scale(.74)">',
    '  <path d="M424 176v96M424 300v52" stroke="#6d7078" stroke-width="5" stroke-linecap="round"/>' + cadre(412, 915, 42, 9, 'graphite', '#101113'),
    '  <g clip-path="url(#ecranA)">' + carte + vit(vif),
    '  <circle cx="206" cy="27" r="11" fill="#000"/>' + t(30, 33, 15, '9:41', w=500, f=B) + '<path d="M340 34V21l-13 13z" fill="#fff"/><rect x="354" y="20" width="9" height="15" rx="2.2" fill="#fff"/><path d="M356.5 19h4" stroke="#fff" stroke-width="2"/>' + t(368, 33, 14, '97', w=500, f=B),
    '  ' + t(24, 86, 27, 'Chez vous', 'At home', w=600, f=B) + t(24, 107, 14.5, '84 m² · batterie 97 %', '84 m² · battery 97%', f=g2) + verre(288, 61, 104, 48, 24, 'plan', True) + icone(314, 85, 'M-9-5.500h12v11h-12zM3-1.500l6-3.500v10l-6-3.500'.replace('.500', '.5'), B, 1.9) + '<path d="M340 73v24" stroke="#fff" stroke-opacity=".2"/>' + icone(366, 85, MOTEUR, B, 1.9),
    '  ' + verre(344, 494, 50, 104, 25, 'plan', True, loupe=6) + icone(369, 520, 'M-7-7h4M-7-7v4M7 7h-4M7 7v-4M7-7h-4M7-7v4M-7 7h4M-7 7v-4M0-3.500v7M-3.500 0h7'.replace('.500', '.5'), B, 1.9) + '<path d="M356 546h26" stroke="#fff" stroke-opacity=".2"/>' + icone(369, 572, 'M0-8.500a8.500 8.500 0 1 0 .01 0M-6-6 6 6'.replace('.500', '.5'), B, 1.9),
    '  ' + verre(12, 616, 388, 206, 44, 'plan', True, loupe=10),
    '  ' + t(38, 654, 19, 'Range le salon', 'Tidying the living room', w=600, f=B) + t(38, 676, 14.5, '3 objets sur 8', '3 items out of 8', f=g2, c='avant') + t(38, 676, 14.5, 'C’est fait', 'All done', f=B, w=500, c='apres') + t(374, 664, 17, '7 min', w=500, f=B, a='end'),
    '  ' + verre(22, 706, 368, 104, 52, None, True, ombre=False, teinte='#fff" fill-opacity=".07') + icone(82, 746, 'M-8-7h16M-8 0h16M-8 7h16M-3-9.500v5M4-2.500v5M-5 4.500v5'.replace('.500', '.5'), B, 1.9) + t(82, 778, 13.5, 'Pièces', 'Rooms', f=B, a='middle') + icone(330, 746, MAISON + 'M0 5v-6M-2.500 1.500 0-1 2.500 1.500'.replace('.500', '.5'), B, 1.9) + t(330, 778, 13.5, 'À la base', 'To base', f=B, a='middle'),
    '  <circle cx="206" cy="752" r="46" fill="#1b1c1f"/><circle cx="206" cy="752" r="41" fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="7"/>' + vit(f'<circle class="jauge" pathLength="1" cx="206" cy="752" r="41" fill="none" stroke="{O}" stroke-width="7" stroke-linecap="round" transform="rotate(-90 206 752)"/>') + '<path d="M198.500 741v22M213.500 741v22" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'.replace('.500', '.5'),
    '  </g>',
    '</g>']

RAYON = f'<linearGradient id="rayon" x2="0" y2="1"><stop stop-color="{V}" stop-opacity="0"/><stop offset=".96" stop-color="{V}" stop-opacity=".28"/><stop offset=".97" stop-color="{V}"/><stop offset="1" stop-color="{V}"/></linearGradient>'
rond = lambda x, y, w, h, r: f'M{x + r} {y}h{w - 2 * r}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r}a{r} {r} 0 0 1-{r} {r}h-{w - 2 * r}a{r} {r} 0 0 1-{r}-{r}v-{h - 2 * r}a{r} {r} 0 0 1 {r}-{r}z'
SOUS = f'<clipPath id="sous"><path clip-rule="evenodd" d="M0 0H390V442H0z{rond(14, 161 + H, 84, 34, 17)}{rond(14, 269 + H, 88, 34, 17)}{rond(276, 241 + H, 100, 34, 17)}"/></clipPath>'      # the ray goes behind the glass: the pills are cut out of it, the list too
defs = ['<linearGradient id="metal" x2="1" y2=".25"><stop stop-color="#efece7"/><stop offset=".3" stop-color="#b8b2a9"/><stop offset=".62" stop-color="#e6e2dc"/><stop offset="1" stop-color="#a49e95"/></linearGradient><linearGradient id="graphite" x2="1" y2=".25"><stop stop-color="#8d9199"/><stop offset=".45" stop-color="#4c4f56"/><stop offset="1" stop-color="#7b7f87"/></linearGradient>'
        '<linearGradient id="menthe" x2="0" y2="1"><stop stop-color="#e2f1e8"/><stop offset=".42" stop-color="#f4f7f6"/><stop offset=".56" stop-color="#dcebe2"/><stop offset="1" stop-color="#eef1f4"/></linearGradient><radialGradient id="lueur" cx=".92" cy=".1" r=".7"><stop stop-color="#ffdfce" stop-opacity=".42"/><stop offset="1" stop-color="#ffd9c4" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="nuit" cx=".8" cy=".02" r="1.1"><stop stop-color="#33363c"/><stop offset=".4" stop-color="#17181b"/><stop offset="1" stop-color="#08090a"/></radialGradient>'
        # the glass: its tint, clear then smoked, and its rim, bright where the light comes in and where it goes out
        '<linearGradient id="lait" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".62"/><stop offset="1" stop-color="#fff" stop-opacity=".44"/></linearGradient><linearGradient id="fume" x2="0" y2="1"><stop stop-color="#8c9099" stop-opacity=".3"/><stop offset="1" stop-color="#3a3c42" stop-opacity=".5"/></linearGradient>'
        '<linearGradient id="filet" x2=".7" y2="1"><stop stop-color="#fff"/><stop offset=".45" stop-color="#fff" stop-opacity=".35"/><stop offset=".6" stop-color="#aeb6bd" stop-opacity=".45"/><stop offset="1" stop-color="#fff"/></linearGradient><linearGradient id="filetN" x2=".7" y2="1"><stop stop-color="#fff" stop-opacity=".62"/><stop offset=".4" stop-color="#fff" stop-opacity=".12"/><stop offset=".62" stop-color="#fff" stop-opacity=".1"/><stop offset="1" stop-color="#fff" stop-opacity=".5"/></linearGradient>'
        '<filter id="flou" x="0" y="0" width="1" height="1"><feGaussianBlur stdDeviation="7"/></filter>'
        '<pattern id="lattes" width="22" height="64" patternUnits="userSpaceOnUse"><path d="M0 0v64M11 0v64M0 18h11M11 50h11" stroke="#fff" stroke-opacity=".055" stroke-width=".8"/></pattern><pattern id="lattesC" width="22" height="64" patternUnits="userSpaceOnUse"><path d="M0 0v64M11 0v64M0 18h11M11 50h11" stroke="#000" stroke-opacity=".08" stroke-width=".8"/></pattern>'
        '<clipPath id="ecranI"><rect width="390" height="844" rx="56"/></clipPath><clipPath id="ecranA"><rect width="412" height="915" rx="42"/></clipPath>'] + defs
image, vivant = zip(*(separe('\n'.join(l[1:-1])) for l in (andr, iph)))
with tempfile.TemporaryDirectory() as d:      # twice the size of the drawing: the card is never wider than 470 px
    dessin = f'<defs>{"".join(defs)}</defs>' + ''.join(f'{l[0]}{m}{l[-1]}' for l, m in zip((andr, iph), image))
    Path(d, 'a.html').write_text(f'''<!DOCTYPE html><meta charset="utf-8"><base href="{Path(P).as_uri()}"><style>body {{ margin: 0 }} svg {{ display: block; fill: #1d1d1f; font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif; letter-spacing: -.015em; -webkit-font-smoothing: antialiased }}</style><svg width="712" height="716" viewBox="0 0 712 716">{dessin}</svg>''', encoding='utf8')
    chrome = subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=2', '--window-size=712,716', '--default-background-color=00000000', f'--user-data-dir={d}/c', f'--screenshot={d}/a.png', Path(d, 'a.html').as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    for ligne in chrome.stderr:      # it takes long to close: the picture is written, that is enough
        if 'written to file' in ligne: break
    chrome.kill(); chrome.wait()
    subprocess.run(['cwebp', '-quiet', '-q', '84', '-alpha_q', '90', '-m', '6', f'{d}/a.png', '-o', str(Path(P).with_name('images') / 'telephones.webp')], check=True)
svg = '\n'.join('        ' + l for l in [f'<defs>{RAYON}{SOUS}</defs>'] + [f'{l[0]}{v}</g>' for l, v in zip((andr, iph), (re.sub(r'\s*\n\s*', '', v) for v in vivant))])
li = f'''<li class="haut tel"><b data-en="The One app.">L’app One.</b><span data-en="On iPhone and Android. You follow One on the map, you see that all is well.">Sur iPhone et Android. Vous suivez One sur le plan, vous voyez si tout va bien.</span><i><img src="images/telephones.webp" alt="" width="1424" height="1432" loading="lazy" decoding="async"><svg viewBox="0 0 712 716" preserveAspectRatio="xMidYMax meet" aria-hidden="true">
{svg}
      </svg></i></li>'''
s = open(P, encoding='utf8').read()
m = re.findall(r'<li class="haut tel">.*?</svg></i></li>', s, re.S); assert len(m) == 1
s = s.replace(m[0], li); open(P, 'w', encoding='utf8').write(s)

css = f'''.tel img {{ object-fit: contain; object-position: 50% 100% }} .tel svg {{ position: absolute; inset: 0; width: 100%; height: 100%; font-style: normal; fill: #1d1d1f }} .tel text {{ letter-spacing: -.015em }} .tel .jauge {{ stroke-dasharray: 1; stroke-dashoffset: .625; transition: stroke-dashoffset .5s }} .tel .trace {{ stroke-dasharray: 1 1.1 }} .tel .apres {{ opacity: 0 }} .tel .avant, .tel .apres, .tel .jouets * {{ transition: opacity .3s }}
.tel .ok, .tel .onde {{ transform-box: fill-box; transform-origin: 50% 50% }} .tel .scan, .tel .onde {{ opacity: 0 }} .tel .point {{ offset-path: path('{TRAJET}'); offset-rotate: 0deg; offset-distance: 100% }}
/* under the mouse, the phone on the left checks One from top to bottom, the one on the right follows it to the living room */
@media (hover: hover) and (prefers-reduced-motion: no-preference) {{
  .tel:hover .jauge {{ stroke-dashoffset: 0; transition: stroke-dashoffset 1.7s 2.1s linear }} .tel:hover .avant, .tel:hover .jouets * {{ opacity: 0 }} .tel:hover .apres {{ opacity: 1 }} .tel:hover .avant, .tel:hover .apres {{ transition-delay: 3.8s }} .tel:hover .jouets * {{ transition-delay: var(--t) }} .tel:hover .point {{ animation: va 3.4s cubic-bezier(.45, 0, .3, 1) }} .tel:hover .trace {{ animation: trace 3.4s cubic-bezier(.45, 0, .3, 1) }} .tel:hover .onde {{ animation: onde 1.1s 3.3s 2 ease-out }}
  .tel:hover .scan {{ animation: scan 2.1s cubic-bezier(.4, 0, .5, 1) }} .tel:hover .ok {{ animation: eteint .2s forwards, coche .5s var(--t) cubic-bezier(.2, .9, .3, 1.5) forwards }} .tel:hover .bilan {{ animation: eteint .2s forwards, allume .5s 2.3s forwards }}
}} @keyframes va {{ from {{ offset-distance: 0% }} }} @keyframes trace {{ from {{ stroke-dashoffset: 1 }} }} @keyframes onde {{ from {{ opacity: .8 }} to {{ opacity: 0; transform: scale(4.5) }} }} @keyframes allume {{ from {{ opacity: 0 }} to {{ opacity: 1 }} }} @keyframes eteint {{ to {{ opacity: 0 }} }} @keyframes coche {{ from {{ opacity: 0; transform: scale(.3) }} to {{ opacity: 1; transform: none }} }} @keyframes scan {{ 0% {{ opacity: 0 }} 12%, 85% {{ opacity: 1 }} 100% {{ opacity: 0; transform: translateY(225px) }} }}
'''
Cs = P.replace('index.html', 'one.css'); s = open(Cs, encoding='utf8').read()
i = s.index('.tel img {') if '.tel img {' in s else s.index('.tel svg {'); j = s.index('/* what One sees: the only dark card')
s = s[:i] + css + s[j:]; open(Cs, 'w', encoding='utf8').write(s); print('ok', len(li))
