"""Cost of the whole prototype, delivered to Paris: the shopping list of the build file, plus what was drawn since
(steel foot, clip-on shell, charging station), with the prices read again on 31 December 2026.

uv run --no-project --with xlsxwriter robot/cout/bom.py   writes bom-prototype.csv and bom-prototype.xlsx
"""
import csv
from pathlib import Path
import xlsxwriter

HERE = Path(__file__).parent
SRC = HERE.parent / 'prototype/1-achats/achats.csv'
USD = 1 / 1.0585                      # ECB reference rate, 31 December 2026
DUTY, VAT, FEE = .027, .20, 17.       # motors: usual 2.7 % (to confirm in TARIC); French VAT; DHL Express clearance fee
REI = 'https://www.reichelt.com/fr/fr/shop/produit/'
LU, LU26, EXT, EST = 'Lu le 31/12', 'Lu le 26/12', 'Extrait de recherche', 'Estimé'

def f(s):
    try: return float(str(s).replace(',', '.').replace(' ', ''))
    except ValueError: return None

def imported(goods, port, duty=DUTY, fee=FEE):
    """freight, duty, VAT and clearance fee on goods from outside the EU"""
    return port + (goods + port) * duty + (goods + port) * (1 + duty) * VAT + fee

rows = []
for r in csv.DictReader(open(SRC, encoding='utf-8-sig'), delimiter=';'):
    if r['vague'] not in '0123' or r['repère'] in ('I3', 'F16r'): continue
    v, port = r['vendeur'], r['famille'] == 'port et taxes'
    nature = r['nature du prix']
    kind = EST if nature.startswith('estimé') else EXT if nature.startswith('extrait') else LU
    if v in ('aifitlab', 'openELAB'): kind = {'aifitlab': EXT, 'openELAB': LU26}[v] if kind == LU else kind
    rows.append(dict(id=r['repère'], bloc='Robot', fam=r['famille'], piece=r['pièce'], ref=r['référence'],
                     q=f(r['quantité dans le robot']) or 0, qc=f(r['quantité à commander']) or 0, vague=r['vague'],
                     vend=v, pu=f(r['prix unitaire TTC €']), n=f(r['nombre à mettre au panier']), lo=None, hi=None,
                     kind=kind, url=r['adresse'], note='', port=port))
R = {r['id']: r for r in rows}

def put(id, note, **k):
    R[id].update(note=note, **k)
def drop(*ids):
    for i in ids: rows.remove(R.pop(i))
def add(id, bloc, fam, piece, ref, q, qc, vague, vend, pu, n, kind, url='', note='', lo=None, hi=None, port=False):
    R[id] = dict(id=id, bloc=bloc, fam=fam, piece=piece, ref=ref, q=q, qc=qc, vague=vague, vend=vend, pu=pu, n=n,
                 lo=lo, hi=hi, kind=kind, url=url, note=note, port=port)
    rows.append(R[id])

# ---- prices that moved since 26 December
st = 348 * USD
put('E1', '348 $ au taux BCE du 31/12', pu=st); put('M1', '348 $ au taux BCE du 31/12', pu=st)
put('E1b', 'Port 25 € supposé, droits 2,7 %, TVA 20 %, dossier DHL 17 €', pu=imported(st, 25), lo=90, hi=150)
put('M1b', 'Port 40 € supposé, droits 2,7 %, TVA 20 %, dossier DHL 17 €', pu=imported(3 * st, 40), lo=230, hi=330)
put('S1', 'Était à 1,01 €', pu=1.66); put('V18', 'Était à 9,99 €', pu=10.90); put('MA', 'Était à 49,99 €', pu=51.90)
put('P8', 'Était à 30,85 €', pu=31.13); put('F16', 'Était à 29,58 €', pu=29.63)
put('LH', 'Retirées chez Reichelt. Deux lots de 2, vus dans un comparateur', vend='Carrefour ou équivalent', pu=14.95, n=2,
    kind=EXT, ref='H7 12 V 55 W', url='https://www.cherchons.com/accessoires/accessoires-generiques/ampoule/ampoule-h7-12v-55w.html', lo=11.5, hi=16)
put('RCp', 'Colis de 10 à 20 kg avec les bobines : 10,90 € et non 7,90', pu=10.90)
put('C2', 'Entre 357 et 396 € selon les pages du vendeur', lo=357, hi=399)
put('B2b', 'Le site annonce le port offert dès 100 €, mais plus cher pour une batterie', pu=10, lo=0, hi=25)
put('RMb', 'Colissimo domicile 7,90 €, point relais 4,50 €', pu=7.90, kind=LU, url='https://www.gotronic.fr/art-module-1-relais-5-vcc-2480-21767.htm')
put('CS', '3,99 $', pu=3.99 * USD)
put('CSb', 'Port 10 €, petite douane de 3 €, TVA', pu=16, lo=8, hi=25)
put('F22p', 'Se lit au panier', lo=4, hi=9); put('V16p', 'Se lit au panier', lo=3, hi=9); put('E4b', 'Se lit au panier', lo=8, hi=20)
put('K1', 'Page RS illisible par un robot', lo=4.14, hi=7)

# ---- goBILDA through its European distributor: nothing to pay to the customs
SL = 'https://www.steplab.net/en/p/'
gob = 'Distributeur européen de goBILDA, en Italie : prix TTC, aucune douane'
for i, p, u in (('E5', 13.41, '8mm-round-servo-shaft-25-tooth-spline-36mm-length/'), ('RO2', 13.41, '8mm-round-servo-shaft-25-tooth-spline-36mm-length/'),
                ('E6', 10.72, '1310-series-hyper-hub-8mm-bore/'), ('RO3', 10.72, '1310-series-hyper-hub-8mm-bore/'),
                ('RO1', 228.13, '96mm-mecanum-wheel-set-70a-durometer-bearing-supported-rollers/')):
    put(i, gob, vend='Steplab', pu=p, url=SL + u, kind=LU)
for i in ('E6b', 'RO4'):
    put(i, 'Le site dit « dès 13 € », 15 € en général', vend='Steplab', piece='Port Steplab', pu=15, lo=13, hi=22, url='https://www.steplab.net/shippings-costs/?lang=en')

# ---- bearings of blocks 2 and 3 in France rather than in the UK
put('RL3b', 'En France : moins cher qu’Acorn une fois la TVA et la douane comptées', vend='Le Bon Roulement', pu=73.54, kind=LU,
    url='https://www.lebonroulement.com/tous-les-roulements-a-billes/249027-roulement-a-billes-3809-2rs-ina.html')
put('RL3c', 'Offert dès 100 € à la première commande', vend='Le Bon Roulement', piece='Port Le Bon Roulement', ref='–', pu=0, kind=LU)

# ---- workshops: nobody has quoted. One-off 3-axis parts sell 150 to 600 EUR in published price guides
at = 'Aucun devis. Fourchette tirée des barèmes publiés'
put('T1', at + '. Sans les équerres, passées en acier', pu=140, lo=80, hi=200, piece='Tôles alu et inox : châssis, plaquettes, moyeux, bagues, embase')
put('T2', at, pu=118, lo=75, hi=150)
put('T4', at, pu=180, lo=100, hi=350)
for i, p, lo, hi in (('G1a', 45, 30, 60), ('G2a', 40, 30, 60), ('G1b', 130, 80, 200), ('G2b', 100, 80, 150), ('G1d', 110, 60, 150), ('G2d', 90, 60, 130),
                     ('G1e', 300, 120, 600), ('G2e', 240, 120, 450), ('G1f', 40, 20, 80), ('G2f', 35, 20, 60)):
    put(i, at, pu=p, lo=lo, hi=hi)
R['G1a']['note'] = R['G2a']['note'] = 'Aucun devis. Repli à prix lu : KHK SSG1-18, 44,81 € pièce par douze chez zahnrad24, moyeu à couper'
add('T1p', 'Robot', 'port et taxes', 'Port LaserBoost', '–', 0, 0, '1', 'LaserBoost (devis)', 25, 1, EST, note='Pas compté le 26/12', lo=0, hi=50, port=True)
add('G1p', 'Robot', 'port et taxes', 'Port de l’usineur, premier lot', '–', 0, 0, '1', 'Usineur (devis)', 15, 1, EST, note='Pas compté le 26/12', lo=0, hi=30, port=True)
add('G2p', 'Robot', 'port et taxes', 'Port de l’usineur, second lot', '–', 0, 0, '3', 'Usineur (devis)', 15, 1, EST, note='Pas compté le 26/12', lo=0, hi=30, port=True)
add('AMp', 'Robot', 'port et taxes', 'Port Ameco, première commande', '–', 0, 0, '1', 'Ameco (Mädler, CZ)', 15, 1, EST, note='Pas compté le 26/12', lo=10, hi=25, port=True)
add('AMq', 'Robot', 'port et taxes', 'Port Ameco, seconde commande', '–', 0, 0, '3', 'Ameco (Mädler, CZ)', 15, 1, EST, note='Pas compté le 26/12', lo=10, hi=25, port=True)

# ---- the foot of 31 December: steel brackets inside the S, two dowel pins
drop('T3', 'V13')
PIED = 'Pied fin du 31/12, à faire vérifier avant de fabriquer'
add('P1a', 'Robot', 'atelier : pied', 'Équerres du pied en acier, gauche et droite', 'S235, 4 mm, trois plis, equerre_pied.part.txt', 2, 2, '1', 'LaserBoost (devis)', 45, 2, EST,
    note=PIED, lo=30, hi=75)
add('P1b', 'Robot', 'atelier : pied', 'Alésage 12 H7 des deux équerres ensemble', '–', 1, 1, '1', 'Usineur (devis)', 40, 1, EST, note=PIED, lo=25, hi=80)
add('P1c', 'Robot', 'atelier : pied', 'Zinc en bombe, contre la rouille', '400 ml', 1, 1, '1', 'Magasin de bricolage', 12, 1, EST, note=PIED, lo=8, hi=18)
add('P1d', 'Robot', 'visserie', 'Goupilles taraudées 12 × 100, M6', 'DIN 7979 D / ISO 8735, GOUCYLTAR12/100REC', 2, 2, '2', 'FIXNVIS (visseriefixations.fr)', 5.18, 2, LU,
    'https://www.visseriefixations.fr/goupilles/goupille-cylindrique-taraudee-din-7979/acier/goupille-cylindrique-taraudee-m6-12x100-acier-din-7979d.html', PIED)
add('P1e', 'Robot', 'visserie', 'Deux vis M6 et deux rondelles larges, pour tenir les goupilles', 'inox', 2, 10, '0', 'vis-express', 5.64, 1, EST, note=PIED, lo=3, hi=8)

# ---- filament: the frame of the S and of the arm turns clear, the shell adds 2 kg of parts
drop('I1', 'E10', 'GF')
CL = REI + 'filament_petg_translucide_recharge_transparent_1_75_mm_1_kg-433178'
add('E10', 'Robot', 'impression', 'PETG transparent avec bobine, 1 kg', 'Bambu PETG Translucent', 1, 1, '0', 'Reichelt', 20.16, 1, LU,
    REI + 'filament_petg_translucide_transparent_1_75_mm_1_kg-433171', 'Remplace le blanc, épuisé. La pièce témoin se fait ainsi dans la vraie matière')
add('I1a', 'Robot', 'impression', 'PETG transparent, recharges : ossature du S et du bras, supports du socle', 'Bambu PETG Translucent, 1 kg', 4, 4, '2', 'Reichelt', 11.993, 4, LU, CL,
    'Prix dès six, avec les trois de la coque')
add('I1b', 'Robot', 'impression', 'PETG blanc, recharges : le reste', 'Bambu PETG Basic, 1 kg', 2, 2, '2', 'Reichelt', 14.512, 2, LU, REI + 'filament_petg_basic_recharge_blanc_1_75_mm_1_kg-433165')
add('C1a', 'Coque', 'impression', 'PETG transparent, recharges', 'Bambu PETG Translucent, 1 kg', 3, 3, '2', 'Reichelt', 11.993, 3, LU, CL, '2,0 kg de pièces, supports et ratés en plus. Pas passé au trancheur')
add('C1b', 'Coque', 'impression', 'PETG orange, pour les anneaux de J1 et J2', 'Bambu PETG Translucent, 1 kg', 1, 1, '2', 'Reichelt', 17.13, 1, LU, REI + 'filament_petg_translucide_recharge_orange_1_75_mm_1_kg-433180')
add('C1c', 'Coque', 'impression', 'Époxy, second tube : les moitiés du socle se collent en quatre', 'UHU plus endfest, 33 g', 1, 1, '2', 'Reichelt', 18.04, 1, LU, REI + 'uhu_plus_endfest_33_g-265524')
add('C1d', 'Coque', 'électricité', 'Gaine tressée orange, 5 m', 'Viablue 6–14 mm, au mètre', 5, 5, '2', 'Audiophonics', 2.80, 5, LU,
    'https://www.audiophonics.fr/fr/gaine-metre-gaines-nylon-pet/viablue-gaine-tressee-orange-6-14mm-p-5268.html', 'Remplace la gaine noire fendue. Pas fendue : à enfiler avant les fiches. Derniers en stock')
add('C1e', 'Coque', 'impression', 'Ruban fin double face, pour les disques du coude', 'rouleau', 1, 1, '2', 'Amazon.fr', 6, 1, EST, lo=4, hi=9)

# ---- charging station and the receiver under Nano
W = 'Station'
OP = 'https://shop.onepointech.com/products/200w-wireless-charging-module/'
te = 300 * USD
add('RX1', W, 'recharge', 'Module TE03 : deux bobines et deux circuits', 'ONEPOINTECH 200 W, sortie « Custom » 12,3 V 2 A', 1, 1, 'station', 'ONEPOINTECH', te, 1, LU, OP, '300 $, port offert. Le réglage à 12,3 V est à demander')
add('RX1p', W, 'port et taxes', 'TE03 : droits, TVA, dossier', '–', 0, 0, 'station', 'ONEPOINTECH', imported(te, 0), 1, EST, OP, 'Droits 2,7 % supposés', 60, 110, True)
add('RX2', W, 'recharge', 'Carte de protection dans Nano', 'circuit imprimé et composants, à dessiner', 1, 1, 'station', 'À TROUVER', 35, 1, EST, note='Le schéma n’existe pas encore', lo=20, hi=80)
add('RX7', W, 'recharge', 'Carte de coupure à 60 °C dans la station', 'circuit imprimé et composants, à dessiner', 1, 1, 'station', 'À TROUVER', 30, 1, EST, note='Le schéma n’existe pas encore', lo=15, hi=70)
add('RX8', W, 'recharge', 'Bloc 48 V 60 W', 'Mean Well GST60A48', 1, 1, 'station', 'Reichelt', 20.87, 1, LU, REI + 'power_supply_60_0_w_2_1_x_5_5_mm_barrel_plug-171057')
add('RX9', W, 'recharge', 'Cordon secteur C13', '1,5 à 1,8 m', 1, 1, 'station', 'Reichelt', 4.05, 1, LU, 'https://www.reichelt.com/fr/fr/shop/recherche/cordon%20secteur%20C13')
add('RX2b', W, 'recharge', 'Borne à quatre leviers', 'WAGO 2604-1104', 1, 1, 'station', 'Reichelt', 3.53, 1, LU, REI + 'bornier_pour_circuit_imprime_-_pas_5_mm_4_mm_4_poles-195362')
add('RX5', W, 'recharge', 'Thermostat à 45 °C sur la batterie', 'contact fermé au repos, avec sa fiche', 1, 1, 'station', 'À TROUVER', 8, 1, EST, lo=4, hi=15)
add('RX10', W, 'recharge', 'Sept sondes PTC à 60 °C', 'en série dans la plaque', 7, 10, 'station', 'À TROUVER', 10, 1, EST, lo=5, hi=20)
add('RX11', W, 'recharge', 'PETG ignifugé UL94 V-0, 1 kg : boîtier et plaque', 'Prusament PETG V0', 1, 1, 'station', 'Prusa', 50.99, 1, LU, 'https://www.prusa3d.com/fr/produit/prusament-petg-v0-jet-black-1kg-nfc/', 'Le noir est en rupture le 31/12')
add('RX11p', W, 'port et taxes', 'Port Prusa', '–', 0, 0, 'station', 'Prusa', 10, 1, EST, lo=7, hi=15, port=True)
add('RX12', W, 'recharge', 'Second relais Pololu 2480, qui coupe les moteurs la nuit', 'bobine 5 V', 1, 1, 'station', 'GoTronic', 7.95, 1, LU, 'https://www.gotronic.fr/art-module-1-relais-5-vcc-2480-21767.htm', 'À commander avec celui des roues')
add('RX3', W, 'recharge', 'Feuille d’alu de 0,5 mm, passe-fil, adhésif alu', '130 × 130 mm ; Ø 16 × 12 ; 50 mm', 1, 1, 'station', 'À TROUVER', 15, 1, EST, lo=10, hi=25)
add('RX13', W, 'recharge', 'Semelle en silicone, fils et gaine plate', '1,5 mm, 150 × 150', 1, 1, 'station', 'À TROUVER', 18, 1, EST, lo=10, hi=30)
add('RX14', W, 'port et taxes', 'Port Reichelt, commande de la station', '–', 0, 0, 'station', 'Reichelt', 7.90, 1, LU, port=True)

# ---- totals
tot = lambda r: r['pu'] * r['n']
for r in rows:
    r['tot'] = tot(r)
    r['low'] = r['lo'] * r['n'] if r['lo'] is not None else r['tot']
    r['high'] = r['hi'] * r['n'] if r['hi'] is not None else r['tot']
    if r['port']: r['use'] = 'Port, douane, TVA'
    elif not r['q']: r['use'] = 'Essais et outils'
    else: r['use'] = 'Robot'
    r['in'] = 0 if r['port'] or not r['q'] else r['tot'] * (min(1, r['q'] / r['qc']) if r['qc'] else 1)
order = {'0': 0, '1': 1, '2': 2, '3': 3, 'station': 4}
rows.sort(key=lambda r: (order[r['vague']], r['vend'], r['port']))
if __name__ == '__main__':
    S = lambda k='tot', **w: sum(r[k] for r in rows if all(r[a] == b for a, b in w.items()))
    print(len(rows), 'lignes', round(S(), 2), round(S('low')), round(S('high')))
    for a in ('bloc', 'vague', 'use', 'kind', 'fam', 'vend'):
        print(a, {v: round(S(**{a: v})) for v in sorted({r[a] for r in rows})})
    print('dans le robot', {b: round(S('in', bloc=b)) for b in ('Robot', 'Coque', 'Station')})
    print('estimé sans bornes', [r['id'] for r in rows if r['kind'] == EST and r['lo'] is None])

    # formulas live in the workbook; their values are written too, so that any viewer shows them
    FX = {'E1': '=348/H!$B$2', 'M1': '=348/H!$B$2', 'CS': '=3.99/H!$B$2', 'RX1': '=300/H!$B$2'}
    for i, goods, port in (('E1b', '348', 'H!$B$6'), ('M1b', '3*348', 'H!$B$7'), ('RX1p', '300', '0')):
        FX[i] = f'={port}+({goods}/H!$B$2+{port})*H!$B$3+({goods}/H!$B$2+{port})*(1+H!$B$3)*H!$B$4+H!$B$5'
    FX = {k: v.replace('H!', "'Hypothèses'!") for k, v in FX.items()}

    head = ['Repère', 'Ensemble', 'Famille', 'Pièce', 'Référence', 'Qté dans le robot', 'Commande', 'Vendeur', 'Prix TTC (€)', 'Nombre au panier',
            'Total TTC (€)', 'Au plus bas (€)', 'Au plus haut (€)', 'Usage', 'Dans le robot (€)', 'Source du prix', 'Remarque', 'Lien']
    with open(HERE / 'bom-prototype.csv', 'w', newline='', encoding='utf-8-sig') as h:
        w = csv.writer(h, delimiter=';'); w.writerow(head)
        c = lambda x: f'{x:.2f}'.replace('.', ',')
        for r in rows:
            w.writerow([r['id'], r['bloc'], r['fam'], r['piece'], r['ref'], f"{r['q']:g}", r['vague'], r['vend'], c(r['pu']), f"{r['n']:g}", c(r['tot']), c(r['low']),
                        c(r['high']), r['use'], c(r['in']), r['kind'], r['note'], r['url']])

    wb = xlsxwriter.Workbook(HERE / 'bom-prototype.xlsx')
    wb.set_calc_mode('auto')
    F = lambda **k: wb.add_format({'font_name': 'Arial', 'font_size': 10, 'valign': 'vcenter', **k})
    eur, inp, txt, wrap = F(num_format='#,##0.00;-#,##0.00;-'), F(num_format='#,##0.00;-#,##0.00;-', font_color='#0000FF'), F(), F(text_wrap=True)
    est = F(num_format='#,##0.00;-#,##0.00;-', font_color='#0000FF', bg_color='#FFF2CC')
    hd = F(bold=True, bg_color='#E8590C', font_color='#FFFFFF', text_wrap=True, border=1, border_color='#FFFFFF')
    hdr = F(bold=True, bg_color='#E8590C', font_color='#FFFFFF', align='right')
    h1, bold, tot0, big = F(bold=True, font_size=16), F(bold=True), F(num_format='#,##0', bold=True, top=1), F(num_format='#,##0')
    lnk, link = F(font_color='#0563C1', underline=1), 'Page'
    A, L, H = wb.add_worksheet('Résumé'), wb.add_worksheet('Liste'), wb.add_worksheet('Hypothèses')

    n = len(rows)
    for j, x in enumerate(head): L.write(0, j, x, hd)
    for i, r in enumerate(rows, 1):
        e = i + 1
        for j, k in enumerate(('id', 'bloc', 'fam', 'piece', 'ref')): L.write(i, j, r[k], wrap if j > 2 else txt)
        L.write_number(i, 5, r['q'], txt); L.write(i, 6, r['vague'], txt); L.write(i, 7, r['vend'], txt)
        if r['id'] in FX: L.write_formula(i, 8, FX[r['id']], est if r['kind'] == EST else eur, r['pu'])
        else: L.write_number(i, 8, r['pu'], est if r['kind'] == EST else inp)
        L.write_number(i, 9, r['n'], txt)
        L.write_formula(i, 10, f'=I{e}*J{e}', eur, r['tot'])
        for col, k, v in ((11, 'lo', 'low'), (12, 'hi', 'high')):
            L.write_formula(i, col, f'=K{e}' if r[k] is None else f'={r[k]}*J{e}', eur, r[v])
        L.write(i, 13, r['use'], txt)
        part = 0 if not r['in'] else min(1, r['q'] / r['qc']) if r['qc'] else 1
        L.write_formula(i, 14, f'=K{e}*{part:.6g}', eur, r['tot'] * part)
        L.write(i, 15, r['kind'], txt); L.write(i, 16, r['note'], wrap)
        if r['url'].startswith('http'): L.write_url(i, 17, r['url'], lnk, link)
    for a, w in zip('ABCDEFGHIJKLMNOPQR', (8, 10, 18, 46, 36, 9, 10, 26, 11, 10, 11, 11, 11, 18, 11, 20, 52, 7)): L.set_column(f'{a}:{a}', w)
    L.freeze_panes(1, 4); L.autofilter(0, 0, n, len(head) - 1); L.set_row(0, 32)
    L.set_landscape(); L.fit_to_pages(1, 0); L.repeat_rows(0)

    A.hide_gridlines(2); A.set_column('A:A', 44); A.set_column('B:E', 15)
    A.write('A1', 'Nano S : ce que coûte le prototype, livré à Paris', h1)
    A.write('A2', 'En euros TTC, port, douane et TVA compris. Prix du 31 décembre 2026.', txt)
    y = 3
    def table(title, key, col, vals):
        global y
        for j, x in enumerate((title, 'Total (€)', 'Au plus bas (€)', 'Au plus haut (€)', 'Part')): A.write(y, j, x, hdr if j else hd)
        a = y + 2
        for v, name in vals:
            y += 1; A.write(y, 0, name, txt)
            for j, (c, k) in enumerate((('K', 'tot'), ('L', 'low'), ('M', 'high')), 1):
                A.write_formula(y, j, f'=SUMIFS(Liste!${c}$2:${c}${n+1},Liste!${col}$2:${col}${n+1},"{v}")', big, S(k, **{key: v}))
            A.write_formula(y, 4, f'=B{y+1}/B{a+len(vals)}', F(num_format='0%'), S(**{key: v}) / S())
        y += 1; A.write(y, 0, 'Total', F(bold=True, top=1))
        for j, k in enumerate(('tot', 'low', 'high'), 1):
            c = 'ABCD'[j]; A.write_formula(y, j, f'=SUM({c}{a}:{c}{y})', tot0, S(k))
        A.write(y, 4, '', F(top=1)); y += 3
    table('Par ensemble', 'bloc', 'B', [('Robot', 'Robot nu, avec le pied fin'), ('Coque', 'Coque transparente'), ('Station', 'Station de recharge, plaque et récepteur')])
    table('Par commande', 'vague', 'G', [('0', 'Vague 0 : le premier moteur et ses essais'), ('1', 'Vague 1 : trois moteurs, tôles, premier réducteur'),
                                         ('2', 'Vague 2 : base, ordinateur, capteurs, batterie'), ('3', 'Vague 3 : deux réducteurs'), ('station', 'La station, en dernier')])
    table('À quoi ça sert', 'use', 'N', [('Robot', 'Pièces du robot, lots entiers'), ('Essais et outils', 'Essais et outils'), ('Port, douane, TVA', 'Port, douane, TVA')])
    table('Ce que valent les prix', 'kind', 'P', [(LU, 'Lu chez le vendeur le 31 décembre'), (LU26, 'Lu chez le vendeur le 26 décembre'), (EXT, 'Vu dans un moteur de recherche'), (EST, 'Estimé, aucun devis')])
    fam = sorted({r['vend'] for r in rows}, key=lambda v: -S(vend=v))
    table('Par vendeur', 'vend', 'H', [(v, v) for v in fam])
    A.set_portrait(); A.fit_to_pages(1, 1)

    H.set_column('A:A', 48); H.set_column('B:B', 12); H.set_column('C:C', 90)
    for j, x in enumerate(('Hypothèse', 'Valeur', 'D’où elle vient')): H.write(0, j, x, hd)
    for i, (a, b, c, nf) in enumerate((
            ('Dollars pour un euro', 1.0585, 'Taux de référence de la BCE, 31 décembre 2026', '0.0000'),
            ('Droits de douane sur les moteurs et le module', DUTY, 'Taux supposé, à confirmer dans TARIC', '0.0%'),
            ('TVA à l’importation', VAT, 'France', '0%'),
            ('Frais de dossier du transporteur (€)', FEE, 'Barème DHL Express France 2026, extrait de recherche', '0.00'),
            ('Port du premier ST-3200 (€)', 25, 'Supposé : le vendeur ne l’affiche qu’au panier', '0.00'),
            ('Port des trois autres (€)', 40, 'Supposé : le vendeur ne l’affiche qu’au panier', '0.00')), 1):
        H.write(i, 0, a, txt); H.write_number(i, 1, b, F(num_format=nf, font_color='#0000FF', bg_color='#FFFF00')); H.write(i, 2, c, txt)
    for i, x in enumerate(('Les cases jaunes se modifient, la liste suit.', 'Dans la liste, un prix sur fond clair est estimé. Un prix en bleu est saisi, un prix en noir est calculé.',
                           '« Dans le robot » compte la part des lots qui finit vraiment dans Nano : 2 vis sur un lot de 10 comptent pour un cinquième.',
                           'Pas compté : l’imprimante 3D, l’ordinateur, les outils de la maison (environ 275 € si tout manque), les pièces ratées, ton temps.',
                           'Hors total, en option : un cinquième ST-3200, un bras maître SO-101, les relais de secours.')): H.write(9 + i, 0, x, txt)
    wb.close()
