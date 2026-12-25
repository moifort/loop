"""Every screw against its surroundings. audit_vis.py [filter] : per screw, slab by slab (1 mm), what surrounds it.
Letter = material around the shank within 1.2 mm : P plastic, M metal, C cable (!), . air. Head first. 'tete' = is anything under the head."""
from commun import *
from collections import Counter
flt=sys.argv[1] if len(sys.argv)>1 else ''
PET={n for n in uses if 'PETG' in (P/f'{uses[n][0]}.txt').read_text()}
CAB={n for n in uses if n.startswith(('cables','nappe','faisceau','usb_pied'))}
skip=lambda n:n.startswith(('coque','cables_j','gaine')) or n in VIS
O={n:M_(n,Q0) for n in uses if not skip(n)};B={n:k.bounding_box() for n,k in O.items()}
tot=Counter()
for v in VIS:
    if flt and flt not in v:continue
    for i,s in enumerate(sorted(M_(v,Q0).decompose(),key=lambda k:tuple(round(x) for x in k.bounding_box()))):
        if s.volume()<3:continue
        t=tri_(s);I=t.moment_inertia;w,e=np.linalg.eigh(I);ax=max(range(3),key=lambda i:np.ptp(t.vertices@e[:,i]) if True else 0);d=e[:,ax]
        c=t.center_mass;h=(t.vertices-c)@d;r_=lambda a,b:np.linalg.norm(np.cross(t.vertices[(h>=a)&(h<=b)]-c,d),axis=1)
        # head at the end with the largest radius
        L=np.ptp(h);ra,rb=r_(h.min(),h.min()+.25*L),r_(h.max()-.25*L,h.max())
        if len(ra)==0 or len(rb)==0:continue
        if rb.max()>ra.max()+.2:d=-d;h=-h
        R=max(ra.max(),rb.max());rs=np.percentile(r_h:=np.linalg.norm(np.cross(t.vertices[h>h.min()+.6*L]-c,d),axis=1),60) if (h>h.min()+.6*L).any() else R
        p0=c+d*h.min();bb=s.bounding_box();near=[n for n in O if bbx(bb,B[n],2)]
        prof='';who=Counter()
        z=0.
        while z<L-.2:
            a=p0+d*z;ring=cylindre(a,d,1.,rs+1.2)-cylindre(a-d*.1,d,1.2,rs+.25);V=ring.volume();best=('.',0,None);cum=0
            for n in near:
                x=(ring^O[n]).volume()
                if x>.02*V:cum+=x;who[n]+=x/V
                if x>best[1]:best=('C' if n in CAB else 'P' if n in PET else 'M',x,n)
            prof+=best[0] if cum>.35*V else (best[0].lower() if cum>.08*V else '.');z+=1.
        k=prof.replace('p','P').replace('m','M');air=k.count('.');inner=k.strip('.').count('.')
        tail=len(k)-len(k.rstrip('.'));head=len(k)-len(k.lstrip('.'))
        f=[]
        if air==len(k):f.append('DANS LE VIDE')
        elif tail>=3:f.append(f'bout nu {tail} mm')
        if inner>=2:f.append(f'jour {inner} mm')
        if 'C' in k or 'c' in k:f.append('CÂBLE')
        if any(n in prof for n in 'pm') and prof.count('p')+prof.count('m')>.4*len(prof):f.append('flanc ouvert')
        clash={n:round((s^O[n]).volume(),1) for n in near};clash={n:x for n,x in clash.items() if x>1}
        tot['vis']+=1;tot['défaut']+=bool(f)
        print(f"{v}[{i}] Ø{2*rs:.1f} tête Ø{2*R:.1f} L{L:.0f} centre {c.round(0).astype(int).tolist()} axe {d.round(2).tolist()} [{prof}] {dict((n,round(x,1)) for n,x in who.most_common(3))} pénètre {clash} {' ; '.join(f) or 'ok'}")
print(dict(tot))
