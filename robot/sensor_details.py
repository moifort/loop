"""Small SVG camera details. Functional blocks, not production PCB layouts."""
import numpy as np
from sensor_clearance import _ray_distances


def figure(title, body, color):
    return f'''<figure class="figure inline-zoom detail" style="color:{color}">
<div class="viewport"><svg viewBox="0 0 560 338" aria-label="{title}" role="img"
 fill="none" stroke="currentColor" stroke-width="1.25" stroke-linejoin="round" stroke-linecap="round">
<text class="label" x="14" y="26">{title}</text>{body}</svg></div></figure>'''


def lens(x, y, radius):
    return (f'<g transform="translate({x} {y})" stroke="#abd3e0">' +
            ''.join(f'<circle r="{radius*k:.1f}" fill="{fill}"/>' for k, fill in
                    [(1, '#273948'), (.76, '#0f253b'), (.48, '#315476'), (.30, '#07151f')]) +
            f'<circle cx="{-radius*.28}" cy="{-radius*.28}" r="2" fill="white" stroke="none"/></g>')


def dimension(x1, x2, y, text):
    return f'''<g class="dim"><path d="M{x1} {y}H{x2}M{x1-4} {y+4}l8 -8M{x2-4} {y+4}l8 -8"/>
<text x="{(x1+x2)/2}" y="{y-7}">{text}</text></g>'''


def block(x, y, w, text):
    return f'''<rect x="{x}" y="{y}" width="{w}" height="34" rx="3" fill="white"/>
<text x="{x+w/2}" y="{y+22}">{text}</text>'''


def scene_details(blue):
    front = dimension(64, 496, 62, '90 mm') + '''
<path class="dim" d="M64 91V55M496 91V55M502 97H527M502 217H527M520 97V217m-4 -4 8 8M516 93l8 8"/>
<text x="537" y="161">25</text>
<rect x="64" y="97" width="432" height="120" rx="18" fill="#ecf4fb"/>
<rect x="88" y="97" width="384" height="120" rx="17" stroke-dasharray="4 4"/>
<rect x="95" y="107" width="370" height="100" rx="44" stroke="#152736" fill="#122637"/>
<path d="M160 177V226L128 245H89M400 177V226L432 245H471M227 166V239M280 177V260M328 178V239"/>
<g class="white"><path d="M160 177V206M400 177V206M227 166V206M280 177V206M328 178V206"/></g>
<text x="84" y="262">IR gauche</text><text x="476" y="262">IR droit</text>
<text x="227" y="254">LRM</text><text x="328" y="254">RGB</text>
<text x="280" y="277">Projecteur IR · 850 nm</text>
<path d="M160 134V122H400V134" class="white"/>
<text x="280" y="138" style="fill:white">Base stéréo 50</text>
<text class="note" x="280" y="318">Ouverture proposée 80 × 25 · retrait de 8 mm</text>'''
    front += ''.join(lens(x, 157, r) for x, r in [(160,20),(227,8),(280,14),(328,18),(400,20)])
    board = dimension(84, 204, 67, '30') + '''
<path class="dim" d="M84 60V85M204 60V85"/>
<path d="M40 89H84V189H40M52 77V201" stroke-dasharray="4 4"/>
<path d="M52 107L84 127V151L52 171" fill="#e1effc"/>
<rect x="84" y="89" width="120" height="100" rx="4" fill="#f3f8fd"/>
<path d="M91 96V182M98 112H122V166H98ZM122 121H130V157H122ZM132 101V177M139 101V177M146 125H184V153H146Z"/>
<path d="M158 120V112H197V98M160 158V169H196M173 158V165H200M145 135H139M145 145H139"/>
<path d="M206 82H216V196H206ZM188 102H233V110H188ZM188 168H233V176H188Z"/>
<path d="M216 136H239Q254 136 254 122V97H287" stroke-width="7" stroke="#acbbcc"/>
<path d="M216 136H239Q254 136 254 122V97H287M233 172H284M52 195V211H84V195"/>
<text x="68" y="227">8</text>
<g class="left"><text x="302" y="101">USB-C coudé → J2</text>
<text x="302" y="144">Platine thermique</text><text x="302" y="177">2 × M3 arrière</text></g>
<path d="M211 191V206H271V139H284"/>
<path d="M38 265H510" stroke-width="2"/>
<path d="M152 261l6 4 -6 4M276 261l6 4 -6 4M404 261l6 4 -6 4"/>
<text class="note" x="280" y="318">Données et alimentation · &lt; 3 W en moyenne · pointe &lt; 6,5 W</text>'''
    for x, w, label in [(26,105,'IR + RGB'),(164,96,'MX6800'),(290,98,'USB 3.0'),(416,105,'C02 · Pi 5')]:
        board += block(x,248,w,label)
    return figure('V01  /  Face optique', front, blue) + figure('V01  /  Coupe et liaison USB', board, blue)


def palm_details(teal):
    front = dimension(72,264,64,'24 mm') + '''
<path class="dim" d="M72 58V129M264 58V129M168 78V293M56 181H298" stroke-dasharray="5 4"/>
<rect x="72" y="129" width="192" height="112" rx="9" fill="#edf8f7"/>
<path d="M168 129V241M72 181H264" stroke-dasharray="6 4"/>
<rect x="144" y="133" width="128" height="96" rx="35" fill="#152937"/>
<rect x="92" y="144" width="34" height="73" rx="3" fill="white"/>
<path d="M126 162H135V134H156M126 173H140V140H151M126 199H136V220H156M126 205H131V235H138"/>
<rect x="138" y="226" width="46" height="14" rx="2" fill="white"/>
<path d="M109 217V222L126 232H138M208 133V132H168V130M265 132L300 95H310M262 181H310M184 232L241 262H309M109 144V78H291V139H310"/>
<g class="left">
<text x="326" y="100">Carte cible 24 × 14</text>
<text x="326" y="144">Pont USB / UVC</text>
<text x="326" y="185">Optique M12 · RGB</text>
<text x="326" y="224">Fenêtre 16 × 12</text>
<text x="326" y="267">Faisceau vers J6</text>
</g><path d="M265 211L282 220H309"/>
<text x="188" y="122" style="paint-order:stroke;stroke:white;stroke-width:4">+5</text>
<text x="280" y="318" class="note">Principe d’implantation · carte à sélectionner</text>'''
    front += lens(208,181,38)
    for i in range(7):
        front += f'<path d="M86 {151+i*9}h6"/>'
    for i in range(4):
        front += f'<path d="M{148+i*10} 229v8" stroke-width="5"/>'
    side = dimension(112,224,61,'14 max.') + '''
<path class="dim" d="M112 54V92M224 54V92M59 139H501" stroke-dasharray="5 4"/>
<path d="M46 81H163Q202 81 224 98V116M224 164V185Q195 208 162 208H46" stroke="#333"/>
<rect x="112" y="89" width="11" height="101" fill="#d2efea"/>
<path d="M123 119H140V163H123ZM140 112H182V170H140ZM182 103H212V179H182Z" fill="#e6f4f3"/>
<path d="M151 115V167M159 115V167M167 115V167M175 115V167M212 117Q230 141 212 165M201 112Q189 142 201 172"/>
<path d="M105 122H92Q76 122 76 139V151Q76 168 58 168H28" stroke-width="7" stroke="#b3d3cf"/>
<path d="M105 122H92Q76 122 76 139V151Q76 168 58 168H28"/>
<path d="M224 140L456 59V141Z" fill="#e4f4f3" stroke="none"/>
<path d="M224 140L456 100M442 100h28M456 86V114" stroke-dasharray="6 3"/>
<circle cx="456" cy="100" r="8"/><text x="456" y="77">Prise</text>
<text x="357" y="158">29 mm sur X</text>
<text x="357" y="188">Coupe · +5 mm en Z</text>
<text x="63" y="107">J6</text><path d="M42 266H523M123 262l6 4 -6 4M245 262l6 4 -6 4M394 262l6 4 -6 4" stroke-width="2"/>
<text class="note" x="280" y="318">USB 2.0 visé · 5 V, D−, D+, masse · blindage à prévoir</text>'''
    for x,w,label in [(24,93,'CMOS'),(136,103,'ISP / UVC'),(258,129,'J6 → J5 → J3'),(410,115,'C02 · Pi 5')]:
        side += block(x,249,w,label)
    return figure('V02  /  Carte et fenêtre de paume', front, teal) + figure('V02  /  Coupe et trajet du câble', side, teal)


def field_masks(parts, origin, target, fov, right):
    """Project fingers at two openings, stopping each ray at the grasp plane."""
    forward = (target-origin)/np.linalg.norm(target-origin)
    up = np.cross(forward, right)
    u, v = np.meshgrid(np.linspace(-1, 1, 121), np.linspace(1, -1, 69))
    h, k = np.tan(np.deg2rad(fov)/2)
    rays = forward + u.reshape(-1, 1)*h*right + v.reshape(-1, 1)*k*up
    limit = np.linalg.norm(target-origin)
    start = np.broadcast_to(origin, rays.shape).copy() + .01*rays
    body = ''
    for x, angle in [(24, 0), (304, 23)]:
        _, fixed, moving = parts(angle)
        mask = np.minimum(*[_ray_distances(mesh.triangles.copy(), start, rays)
                            for mesh in (fixed, moving)]) < limit-.01
        lines = []
        for i, row in enumerate(mask.reshape(u.shape)):
            edges = np.flatnonzero(np.diff(np.r_[False, row, False]))
            for a, b in edges.reshape(-1, 2):
                lines.append(f'M{a} {i}H{b}')
        body += f'''<g transform="translate({x} 12) scale(1.9)">
<rect width="121" height="69" fill="#e4f5f3" stroke="#0b7a75" stroke-width=".6"/>
<path d="{"".join(lines)}" stroke="#37454c" stroke-width="1.1" stroke-linecap="butt" transform="translate(0 .5)"/>
<path d="M55 34.5H66M60.5 29V40" stroke="#f34e25" stroke-width="1.1"/></g>
<text x="{x+115}" y="167">J7 à {angle}° · {100*(1-mask.mean()):.0f} % libres</text>'''
    return f'<svg viewBox="0 0 560 180" role="img" aria-label="Masquage de V02 par les doigts, en gris">{body}</svg>'
