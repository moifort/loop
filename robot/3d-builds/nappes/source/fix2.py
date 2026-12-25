from ecrire import *
base=[l.split('=')[0].split()[1] for l in (N/'main.asm.txt').read_text().split('\n') if l.startswith('  use ')]
j=json.loads((N/'try_it.tab.txt').read_text())
S_=['tiroir_energie','tiroir_calcul','vis_plateaux','carte_mere','calculateur','nappe_calcul','convertisseur','faisceau_convertisseur','faisceau_batterie','nappe_avant','nappe_arriere','carte_avant','carte_arriere','nappe_tronc','usb_pied','prise_pied_fixe','prise_pied_mobile','prise_charge','cables_cassettes']
j['design']['flexible']=[x for x in j['design']['flexible'] if x not in S_ and x in base];j['design']['standIns']={k:v for k,v in j['design']['standIns'].items() if k in base}
print(len(j['design']['flexible']),len(j['design']['standIns']));(N/'try_it.tab.txt').write_text(json.dumps(j,ensure_ascii=False))
c=solid(N,'couvercle_j2');v=solid(N,'vis_s2');k=big(c-gr(v,.25));print('couvercle_j2',round(c.volume()-k.volume()),'live K14 diff',round((c-solid(K14,'couvercle_j2')).volume()) if (K14/'couvercle_j2.stl.txt').exists() else 'pas dans K14',[[round(t) for t in q.bounding_box()] for q in v.decompose()]);save(k,N/'couvercle_j2.stl.txt')
(N/'bras_verrou.test.txt').unlink(missing_ok=True);[f.unlink() for f in N.glob('bras_verrou*')]
