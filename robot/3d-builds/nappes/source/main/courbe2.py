import re,io,contextlib,itertools,numpy as np
from spire import tambour
s=open('main.py').read();a=s.index('def bobine');b=s.index('for a,t in larges');c=s[a:b].replace('FA=(71','FA0=(71').replace(',j5=(RI,R5,190,212)','')
o=[]
for FA in itertools.product((69,70,71,72),(-8,-6.5,-5,-3.5),(76,78,80),(-6,-4,-2,0),(2,4,6)):
    ns=dict(np=np,tambour=tambour,FA=FA,RI=12.6,R6=31.,R5=27.,Y0=-18.6,Y1=-29.4,YF=-32.,FILS=[('usb',2.8),('puissance',1.8),('puissance',1.8),('bus',1.1),('bus',1.1)],tube=lambda *z:0)
    if 'CC' not in globals():CC=compile(c,'c','exec')
    f=io.StringIO()
    with contextlib.redirect_stdout(f):exec(CC,ns)
    L=re.findall(r'mini ([\d.]+) = ([\d.]+) d vers (.*)',f.getvalue());o.append((min(float(x[1]) for x in L[1:]),FA,L))
o.sort(key=lambda x:-x[0])
for x in o[:4]:print(x)
