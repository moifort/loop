#!/usr/bin/env -S uv run --no-project --python 3.13 --with numpy --with scipy python
"""Three odds for Nano, drawn from REGISTRE.csv. Every probability in that file is an estimate: so is the result.

p1 : the cause stops at least one of the seven points at the first complete trial, if nobody tests anything before
d  : the tests E1-E14, the checks after each bag or the slow start-up M1-M3 find it before the first complete trial
p3 : it still blocks once the remedy of the register is applied (so p3/p1 = how often the remedy fails)

1. first trial, no test before : p1            2. first complete trial after the waves : p1 [(1-d) + d p3/p1]
3. operational once the planned remedies are applied : p3
Risks of one group fall together: one common factor per group (Gaussian copula). The estimates themselves are drawn: each one
can be wrong alone, and all of them can be too rosy or too dark at once.
run: ./fiabilite.py            writes fiabilite.txt"""
import csv,sys;from pathlib import Path;import numpy as np
from scipy.stats import norm
ICI=Path(__file__).resolve().parent;N=4000;rng=np.random.default_rng(15)
RHO=dict(ST3200=.5,CANNELURE=.8,CHALEUR=.4,BLOC=.5,IMPRESSION=.5,COUCHES=.7,PRISE=.4,CABLAGE=.4)
SEUL,TOUS,SUR_D,SUR_R=.7,.5,.5,.6                      # spread of the estimates, logit (0.7: 10 % may be 5 or 18 %); d; log of the failure rate of remedies
T=[l for l in csv.DictReader(open(ICI/'REGISTRE.csv'),delimiter=';')];HORS=[l for l in T if l['groupe'] in('HORS CALCUL','ÉCARTÉ')];L=[l for l in T if l not in HORS]
P1,D,P3=(np.array([float(l[k]) for l in L]) for k in('proba_premier_essai','detection','proba_apres_remede'));R=P3/P1;G=np.array([l['groupe'] for l in L]);ID=[l['id'] for l in L]
assert (R<=1).all() and set(G)-{''}<=set(RHO) and len(set(ID))==len(ID)
z,w=np.polynomial.hermite_e.hermegauss(40);w=w/w.sum()
def aucun(q):
    """odds that nothing fails; q: (..., risks)"""
    q=np.clip(q,1e-12,1-1e-12);r=np.prod(1-q[...,G==''],-1)
    for g,rho in RHO.items():
        c=norm.ppf(1-q[...,G==g]);r=r*(w*np.prod(norm.cdf((c[...,None]-np.sqrt(rho)*z)/np.sqrt(1-rho)),-2)).sum(-1)
    return r
lg=lambda p:np.log(p/(1-p));ex=lambda x:1/(1+np.exp(-x))
def trois(p1,d,r):return p1,p1*((1-d)+d*r),p1*r
def tirer(n):
    m=len(L);p=ex(lg(P1)+SEUL*rng.normal(size=(n,m))+TOUS*rng.normal(size=(n,1)));d=np.where(D>0,ex(lg(np.clip(D,.01,.995))+SUR_D*rng.normal(size=(n,m))+SUR_D*rng.normal(size=(n,1))),0)
    return p,d,np.minimum(1,R*np.exp(SUR_R*rng.normal(size=(n,m))+SUR_R*rng.normal(size=(n,1))))
sortie=[]
def dit(*a):
    s=' '.join(map(str,a));print(s);sortie.append(s)
pc=lambda x:'< 0,1 %' if x<.001 else f'{100*x:.1f} %'.replace('.',',') if x<.02 else f'{100*x:.0f} %'
def controle():
    """the formula against a plain draw, and four cases whose answer is known"""
    n=400000;q=trois(P1,D,R)[2];x=np.zeros((n,len(L)),bool)
    for g in RHO:
        i=np.where(G==g)[0];y=np.sqrt(RHO[g])*rng.normal(size=(n,1))+np.sqrt(1-RHO[g])*rng.normal(size=(n,len(i)));x[:,i]=y>norm.ppf(1-q[i])
    i=np.where(G=='')[0];x[:,i]=rng.random((n,len(i)))<q[i];a,b=1-x.any(1).mean(),aucun(q);assert abs(a-b)<.004,(a,b)
    assert aucun(P1*0)>.999999 and aucun(np.where(np.arange(len(L))==3,1.,0.))<1e-6                      # nothing can fail; one thing surely fails
    assert aucun(q)>np.prod(1-q) and aucun(q)<1-q.max()                                                  # together is better than apart, never better than the worst alone
    return f'formule {b:.3f}, tirage direct {a:.3f} sur {n}'
def bilan(p,d,r):
    out=[]
    for nom,q in zip(('1. Premier essai, sans aucun essai avant','2. Premier essai complet, après les vagues','3. Opérationnel, remèdes prévus appliqués'),trois(p,d,r)):
        s=aucun(q);a,m,b=np.quantile(s,(.05,.5,.95));out.append(m);dit(f'{nom:45s} {pc(m):>8s}   entre {pc(a)} et {pc(b)}   défauts attendus : '+f'{q.sum(1).mean():.1f}'.replace('.',','))
    return out
if __name__=='__main__':
    dit(f'{len(L)} risques comptés, {len(HORS)} hors calcul ({", ".join(l["id"] for l in HORS)}). Contrôle : {controle()}.\n');p,d,r=tirer(N);m=bilan(p,d,r)
    q1,q2,q3=trois(P1,D,R);reste=P1*(1-D)/(1-D*P1)                                                         # what is left of a risk when its tests have said yes
    a,b=(np.quantile(aucun(x),(.05,.5,.95)) for x in(p*(1-d)/(1-d*p),p*(1-d)/(1-d*p)*r));dit(f'Si E1 à E14 et M1 à M3 disent tous oui : premier essai complet {pc(a[1])} ({pc(a[0])} à {pc(a[2])}) ; après remèdes {pc(b[1])} ({pc(b[0])} à {pc(b[2])})')
    for f in(4,):s=np.quantile(aucun(p*r/f),(.05,.5,.95));dit(f'Avec une seconde boucle de correction, qui échoue une fois sur {f} (estimé) : {pc(s[1])} ({pc(s[0])} à {pc(s[2])})')
    base=aucun(q3);b2=aucun(q2);dit('\nLes dix lignes qui pèsent le plus sur le chiffre 3 (valeurs du registre, sans tirage : '+pc(base)+')');g=[]
    for i in range(len(L)):x,y=q3.copy(),q2.copy();x[i]=y[i]=0;g.append((aucun(x)-base,aucun(y)/b2-1,i))
    g.sort(reverse=True)
    for k,(u,v,i) in enumerate(g[:10],1):dit(f'  {k:2d}. {ID[i]:5s} premier essai {pc(P1[i]):>5s}, après remède {pc(P3[i]):>6s}   sans elle : {100*u:+.1f} point(s)   {L[i]["ce_qui_echoue"][:74]}')
    dit('Sur le chiffre 2 (ce que les vagues ne voient pas bien) : '+', '.join(f'{ID[i]} (x{1+v:.2f})' for u,v,i in sorted(g,key=lambda t:-t[1])[:10]))
    # what each test is worth: without it, the first test of a risk finds nothing (d = 0); its own cost is what is bought for it and stays out of the robot
    COUT={'E1':19,'E2':33,'E3':107,'E4':0,'E5':0,'E6':0,'E7':14,'E8':0,'E9':0,'E10':0,'E11':0,'E12':0,'E13':0,'E14':0,'M1':0,'M2':0,'M3':0};import re
    V=[]
    for e,c in COUT.items():
        k=np.array([(re.findall(r'[EM]\d+',l['essai']) or [''])[0]==e and l['id']!='XX1' for l in L]);d0=np.where(k,0,D);V.append((b2/aucun(trois(P1,d0,R)[1]),e,c,k.sum()))
    V.sort(reverse=True);dit('\nCe que vaut chaque essai : le chiffre 2 est multiplié par (risques qu’il voit le premier ; € achetés pour lui seul, prix du 26 décembre) : '+', '.join(f'{e} x{v:.1f} ({n} ; {c} €)'.replace('.',',') for v,e,c,n in V))
    x=q3.copy();x[[i for _,_,i in g[:10]]]=0;dit(f'\nLes dix réglées pour de bon : {pc(aucun(x))}.')
    x[[i for _,_,i in g[:20]]]=0;dit(f'Les vingt : {pc(aucun(x))}. Les trente : {pc(aucun(np.where(np.isin(np.arange(len(L)),[i for _,_,i in g[:30]]),0,q3)))}.')
    k=1.
    while aucun(q3/k)<.98:k*=1.02
    dit(f'Pour 98 % : il faut que les remèdes échouent {k:.0f} fois moins souvent que prévu, partout. '+f'Il reste {q3.sum():.2f} défaut attendu, il en faut {(q3/k).sum():.3f}.'.replace('.',',',1).replace('0.0','0,0'))
    dit(f'Sans grouper les risques, le chiffre 3 vaudrait {pc(np.prod(1-q3))} au lieu de {pc(base)} (valeurs du registre).')
    (ICI/'fiabilite.txt').write_text('\n'.join(sortie)+'\n')
