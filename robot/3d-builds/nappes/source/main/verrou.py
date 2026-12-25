import numpy as np
C=9.81*(.30*.38+.5*.75+.5*.843+.6*.19+.4*.55);F=C/.0225;lev=3.3
print('couple %.1f N.m, effort %.0f N'%(C,F));print('doigt %.0f MPa (ancien %.0f)'%(F*lev/(np.pi*27/32),F*8.7/(np.pi*27/32)))
print('dent %.0f MPa'%(F*1.5*6/(3.6*2.7**2)));Lg=24;e=Lg/2+lev;print('appui du guide dans le plastique %.0f MPa'%(F*(1+6*e/Lg)/(8*Lg)))
print('3 M3 du pivot, cisaillement %.0f MPa'%(C/3/.005/5.03),'arbre 16 mm, torsion %.0f MPa'%(16*C*1e3/np.pi/15.9**3))
