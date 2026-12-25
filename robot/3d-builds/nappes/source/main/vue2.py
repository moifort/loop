import re
s=open('rendu.py').read();s=s[:s.index('F=np.diag')]
exec(s)
C6=[c for c in C if c[0]=='j6'and c[1]=='usb']
V=[('Passage des fils de J5 à J6, coupe horizontale',vue(T,((25,-60,330),(25,-10,0)),20,coupe=((0,0,-1),(0,0,-8)),cab=('j5','j6'))),
('Joue de J5, vue de dessous : le jour est fermé',vue(T,((60,-230,-260),(20,-8,0)),20,cab=('j5','j6')))]
o=Image.new('RGB',(2200,660),'white');d=ImageDraw.Draw(o);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',34)
for i,(t,im) in enumerate(V):d.text((i*1100+30,14),t,font=f,fill='#151515');o.paste(im,(i*1100+10,70))
o.save('cables.png')
