from pieces34 import *
import lire34
print('LAP',v(D['avant_bras'],D['avant_bras_2']),v(D['bras'],D['bras_2']))
for n,dx in(('vis_bras',0),('vis_avant_bras',-380)):
    m=lire34.L(n);m.apply_translation([dx,0,0]);c=M(m);print('LAP',n,c.status(),v(c,U(D['bras'],D['bras_2'],D['avant_bras'],D['avant_bras_2'])),'avant',v(c,U(B['bras'],B['bras_2'],B['avant_bras'],B['avant_bras_2'])))
