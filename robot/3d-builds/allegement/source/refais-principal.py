"""Base, main session: foot socket clipped in the window of the right bracket; charging post merged with the front left shell bracket; washer holes."""
from commun import *
from outils import solid as so
from pathlib import Path
O=Path(D).parent/'agents/principal/project';S=Path(D).parent/'agents/socle/project'
bx=lambda x0,x1,y0,y1,z0,z1:m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
H=m3.Manifold.batch_hull
# ---- foot socket. Window of the bracket: X 138..167, Z 57..152, plate Y -61.2..-57.2
pg=so(P,'prise_pied_fixe_poignee')
f=bx(133.5,164.8,-63.1,-61.4,104,138)+bx(164,171.5,-62.4,-61.4,104,138)                                           # flange outside
c=bx(153,166.8,-61.5,-57,104,138)+bx(138.2,141,-61.5,-54.2,107,135)             # core against X 167, snap leaf against X 138
fix=H([bx(160,166.8,-57,-56.9,106,136),bx(160,171,-56.9,-54.2,106,136)])        # fixed lip behind the plate
lip=H([bx(138.2,138.3,-56.9,-54.2,107,135),bx(136.6,136.7,-56.9,-56.3,107,135)])# snap 1.6 mm
gus=U([H([bx(147,153.2,-63.2,-61.4,z,z+3),bx(152.8,153.2,-80,-61.4,z,z+3)]) for z in(112.2,126.2)])
k=pg+f+c+fix+lip+gus
k-=U([M_(n,Q0) for n in('usb_pied','nappe_tronc','equerre_droite')])+so(P,'prise_pied_fixe_prises')*0 if 0 else m3.Manifold()
k=max(k.decompose(),key=lambda q:q.volume());save(k,O/'prise_pied_fixe_poignee.stl.txt')
t=(P/'prise_pied_fixe.part.txt').read_text().replace('Vissée au flanc.','Encliquetée dans la fenêtre de l’équerre droite, sans vis : l’alu reprend la traction.');(O/'prise_pied_fixe.part.txt').write_text(t)
# ---- charging post
a=so(S,'support_avant_gauche');b=so(P,'prise_charge_support')
pied=bx(153,187,104.4,118.4,49,57)+bx(174,187,79.8,105,53.05,59)+H([bx(177,184,82,105,58.9,59),bx(177,184,104,105,58.9,96)])
k=a+b+pied
for n in('sondes','cables_cassettes'):k-=U([M_(n,Q0).translate(d) for d in[(0,0,0),(.3,0,0),(-.3,0,0),(0,.3,0),(0,-.3,0),(0,0,.3),(0,0,-.3)]])
k-=U([(so(P,q)).translate(d) for q in('prise_charge_prise','prise_charge_interrupteur') for d in[(0,0,0),(.15,0,0),(-.15,0,0),(0,0,.15),(0,0,-.15)]])
d=k.decompose();print('support',[round(x.volume()) for x in d]);k=max(d,key=lambda q:q.volume());save(k,O/'support_avant_gauche.stl.txt')
t=(S/'support_avant_gauche.part.txt').read_text();m=float(re.search(r'mass ([\d.]+) g',t)[1]);t=re.sub(r'mass [\d.]+ g',f'mass {m*k.volume()/a.volume():.1f} g',t);t=t.replace('part "Support de carrosserie avant gauche"','part "Support avant gauche : carrosserie et prise de charge"');(O/'support_avant_gauche.part.txt').write_text(t)
t=(P/'prise_charge.part.txt').read_text();t=re.sub(r'  (color )?support .*\n','',t).replace('À gauche, loin du calculateur. 30 g','À gauche, loin du calculateur. Portée par support_avant_gauche');(O/'prise_charge.part.txt').write_text(t);print(t)
t=(P/'visserie_socle.part.txt').read_text();t=t.replace('circle(d: 12) - circle(d: 3.3)','circle(d: 12) - circle(d: 4.3)');(O/'visserie_socle.part.txt').write_text(t)
