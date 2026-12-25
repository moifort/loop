"""Rejouable : PYTHONPATH=W/w W/w/run.sh W/agents/socle/refais.py. Part de live/project, écrit agents/socle/project."""
import os;os.environ.pop('PROJ',None)
from commun import *
import re
OUT=os.path.dirname(os.path.abspath(__file__))+'/project/'
def B(x0,x1,y0,y1,z0,z1):
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));return m3.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def F(x0,x1,y0,y1,z0,z1,r=6):
    "fenêtre verticale (axe Z) à coins ronds"
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));r=min(r,(x1-x0)/2-.01,(y1-y0)/2-.01)
    return m3.CrossSection.square([x1-x0-2*r,y1-y0-2*r]).offset(r,m3.JoinType.Round,2,40).extrude(z1-z0).translate([x0+r,y0+r,z0])
def maison(y0,y1,z0,z1,s):
    "fenêtre d'axe X, toit à 45 degrés et faîte plat de 6 mm, coins ronds"
    m=(y0+y1)/2;h=(y1-y0)/2-3;p=[[y0,z0],[y1,z0],[y1,z1-h],[m+3,z1],[m-3,z1],[y0,z1-h]]
    c=m3.CrossSection([p]).offset(-3,m3.JoinType.Miter,2,40).offset(3,m3.JoinType.Round,2,40)
    k=c.extrude(5).transform(np.array([[0,0,1,298],[1,0,0,0],[0,1,0,0.]]))
    return k if s>0 else k.mirror([1,0,0])
N={}
for n,s in(('cassette_avant',1),('cassette_arriere',-1)):
    k=K(n);C=[];P_=[]
    if s<0:
        # anciennes fentes, en partie sous la colonne du LiDAR : rebouchées avant la vraie fenêtre
        P_+=[B(-256,-224,y*14,y*36,61.02,66.38) for y in(1,-1)]
        k=k+U(P_);P_=[]
    for y in(1,-1):
        C+=[F(s*228,s*256,y*13,y*33,31,35.3),F(s*228,s*256,y*41,y*61,31,35.3)]      # sol sous les moteurs, posé sur l'alu
        C+=[B(s*274.8,s*283,y*62.5,y*82,35.5,58.5)]                                    # dos des blocs de palier
        C+=[maison(*sorted((y*14.5,y*37.5)),38.5,62,s)]
    C+=[maison(-6.5,6.5,38.5,52,s),F(s*216,s*262,-6,6,31,35.3)]
    C+=[F(s*284.5,s*295.5,y*a,y*b,31,35.3) for y in(1,-1) for a,b in((14.5,37.5),(46.5,73))]
    if s>0:
        C+=[F(229,254,-34.5,34.5,57.5,66.6),F(229,254,42.5,61,60.9,66.6),F(229,254,-61,-42.5,60.9,66.6)]
        # languette : peigne et barre d'une ancienne version
        C+=[B(139,157.2,-52,52,61.7,67)]+[B(139,145.9,a,b,54.3,67) for a,b in((-47,-42),(-2.5,2.5),(34,39))]
        C+=[B(150,157.2,a,b,53.7,67) for a,b in((-49.5,-11.5),(-7.6,7.6),(11.4,22.4))]
        C+=[F(161,184,-49,-16,48,54)]
    else:
        C+=[F(-178,-120,-39,39,48,54)]                                                 # cadre du convertisseur
        C+=[F(-262,-243,-15,15,57.5,66.6),F(-231.5,-217.5,-20,20,60.9,66.6)]
        C+=[F(-254,-229,y0,y0+33,60.9,66.6) for y0 in(28,-61)]
        C+=[B(-197.3,-187,82,103.9,50,67),B(-201,-197.2,82,103.9,63.05,67),B(-201,-187,103.8,107.5,65.9,67)]  # appui de l'ancien flanc gauche
    k=k-U(C)
    # carte de raccordement : quatre plots, un bord fixe, un clip
    ya,yb=(-66,-40.5) if s>0 else(-64,-38.5)
    P_+=[B(s*a,s*(a+5),b,b+5,66.3,69.46) for a in(213.5,256.5) for b in(ya+1,yb-6)]
    P_+=[B(s*262.25,s*264.5,-56,-48,66.3,72.4),B(s*261.4,s*262.3,-56,-48,71.3,72.4)]
    P_+=[B(s*246.5,s*253.5,ya-1.45,ya-.2,66.3,72.4),B(s*246.5,s*253.5,ya-.3,ya+.55,71.3,72.4)]
    N[n]=k+U(P_)
f=K('flanc_droit')
f=f-U([B(-112,112,-75.55,-70,53,69),B(122,134,-80,-74,74,103),B(-56,-46,-80,-74,123.5,127),B(96,106,-80,-74,123.5,127)])
f=f+U([B(a,a+21,-78.4,-76.1,34,51) for a in(-70.5,49.5)]+[B(a,a+8,-75.7,-71.9,111.2,113.4) for a in(76,100)])
N['flanc_droit']=f
N['tiroir_energie']=K('tiroir_energie')-U([B(-201,-156,-90,-70,60,131),B(-56,-46,-83,-78,123.5,127)])
N['tiroir_calcul']=K('tiroir_calcul')-B(96,106,-83,-78,123.5,127)+U([B(a,a+5.5,-84.55,-79.6,b,b+5) for a,b in((60.3,70.7),(60.3,120.2),(134.3,70.7),(134.3,120.2))])
for a,s in(('avant',1),('arriere',-1)):
    for c,y in(('gauche',1),('droite',-1)):
        n=f'support_{a}_{c}';N[n]=K(n)+U([B(s*158.2,s*171.8,y*118.5,y*120.53,62.2,65.4),B(s*158.2,s*171.8,y*118.5,y*120.53,75.2,77.8)])
MASSES={}
try:MASSES=__import__('json').load(open(OUT+'../masses.json'))
except Exception:pass
if __name__=='__main__':
    for n,k in N.items():
        d=sorted(k.decompose(),key=lambda q:-q.volume())
        if len(d)>1:print('  !',n,'morceaux',[(round(q.volume(),2),[round(v,1) for v in q.bounding_box()]) for q in d[1:]])
        k=d[0] if all(q.volume()<20 for q in d[1:]) else k
        cav=sum(1 for c in tri_(k).split(only_watertight=False) if c.volume<0)
        b=k.bounding_box();print(n,'vol',round(K(n).volume()),'->',round(k.volume()),'cavités',cav,'taille',[round(b[i+3]-b[i],1) for i in range(3)])
        save(k,OUT+n+'.stl.txt')
        t=(P/f'{n}.part.txt').read_text()
        if n in MASSES:t=re.sub(r'mass [\d.]+ g',f'mass {MASSES[n]} g',t)
        if n=='flanc_droit':t=t.replace('// Coiffe la barre, guide les nappes, porte les deux plateaux électriques','// Deux pattes dans les fentes du lest, deux appuis pour la nappe du tronc, porte les deux plateaux électriques')
        if n.startswith('tiroir'):t=re.sub(r'// Une seule vis M4 en haut\.?','// Crochets en bas, un lien velcro en haut, aucune vis.',t)
        if n in MASSES or n[0] in'ft':open(OUT+n+'.part.txt','w').write(t)
