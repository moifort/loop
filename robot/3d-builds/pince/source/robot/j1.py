"""J1 in the dishwasher pose of the bench: how much the new hand adds, from its mass, its centre and the grip point."""
import json,math
a,n=[json.load(open(f'couple_{k}.json')) for k in('actuel','neuf')];g=9.81
print('moment main+charge autour de J5 : %.3f -> %.3f N.m'%((a['S']+500*a['X'])*g*1e-6,(n['S']+500*n['X'])*g*1e-6),'masse +%.0f g'%(n['M']-a['M']))
for L in(.6,.7,.8):print('J5 à %.1f m de J1 : J1 +%.2f N.m, soit +%.1f points sur 17,66'%(L,d:=((n['M']-a['M'])*1e-3*g*L+((n['S']+500*n['X'])-(a['S']+500*a['X']))*g*1e-6),d/17.66*100))
