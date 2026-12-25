"""After any base or arm rewrite: viewer list under 100 names, shoulder-test faces put back on the current mesh."""
import json,re
N='../neuf/project/'
p=N+'try_it.tab.txt';t=open(p).read()
B="tiroir_energie tiroir_calcul vis_plateaux carte_mere calculateur nappe_calcul convertisseur faisceau_convertisseur faisceau_batterie nappe_avant nappe_arriere carte_avant carte_arriere prise_pied_fixe prise_pied_mobile nappe_tronc usb_pied cables_cassettes prise_charge".split()
def f(m):
    l=json.loads(m[0]);return json.dumps([x for x in l if x not in B])
t=re.sub(r'\[[^\[\]]{900,}\]',f,t,count=1);open(p,'w').write(t)
p=N+'test_shoulder.test.txt';T=json.load(open(p))
q=lambda *v:[f'{x} mm' for x in v]
T['clamps'][0]['faces']=[q(-173.594,51.934,1190.787)];T['clamps'][1]['faces']=[q(-180.335,-51.935,1191.941)]
T['forces'][0]['faces']=[q(7.812,47.121,1246.744)]
T['forces'][1]['faces']=[q(-21.454,-48.276,1226.251),q(18.332,-48.280,1223.860),q(18.708,-47.017,1266.428)]
json.dump(T,open(p,'w'),ensure_ascii=False,indent=1)
T['forces'][0]['force']=[0,0,'-14.9 N'];T['forces'][0]['torque']=[0,'13610 N·mm',0];T['forces'][1]['force']=[0,0,'-14.9 N']
json.dump(T,open(p,'w'),ensure_ascii=False,indent=1)
T['clamps']=[c for c in T['clamps'] if c['name'] not in('Manchon intérieur','Manchon extérieur')]   # curved faces cannot rest
json.dump(T,open(p,'w'),ensure_ascii=False,indent=1)
T['clamps']=[c for c in T['clamps'] if c['name'].startswith('Vis') or c['name']=='Appui du joint']   # the sleeve sides are read as rounded
T['forces'][1]['faces']=[q(-10.556,-49.55,1219.516)];T['forces'][1]['name']='Capot J3'
json.dump(T,open(p,'w'),ensure_ascii=False,indent=1)
p=N+'try_it.tab.txt';t=open(p).read();t=re.sub(r'("drive": "j5", "to": -?\d+(?:\.\d+)?, "most": )"0\.98 N·m"',r'\1"1.63 N·m"',t);open(p,'w').write(t);print('j5',t.count('1.63 N·m'))
