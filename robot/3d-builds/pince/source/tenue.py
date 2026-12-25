"""Does the grip hold? MuJoCo, hand fixed in space, gravity pulled in 6 directions, object free, J7 at a constant torque.
Contact pieces are convex slices of the drawn solids. Friction and masses are assumptions."""
import sys,numpy as np,mujoco as mj
from charge import *
from itertools import product
def tranches(k,x0,x1,n):
    out=[]
    for a,b in zip(np.linspace(x0,x1,n+1)[:-1],np.linspace(x0,x1,n+1)[1:]):
        q=k^bx(a,b,-40,40,-60,60)
        if q.volume()>5:out.append(np.array(q.hull().to_mesh().vert_properties)[:,:3])
    return out
def modele(fixe,mobile,obj,mu,sol='0.004 1'):
    """fixe, mobile: lists of convex point sets (mm); obj: xml geom + inertia"""
    me='';gf='';gm=''
    for i,p in enumerate(fixe):me+=f'<mesh name="f{i}" vertex="{" ".join("%.5f"%v for v in (p/1e3).ravel())}"/>';gf+=f'<geom type="mesh" mesh="f{i}" friction="{mu} .003 .0001" solref="{sol}" condim="4"/>'
    H=np.array([HX,0,HZ])
    for i,p in enumerate(mobile):me+=f'<mesh name="m{i}" vertex="{" ".join("%.5f"%v for v in ((p-H)/1e3).ravel())}"/>';gm+=f'<geom type="mesh" mesh="m{i}" mass=".003" friction="{mu} .003 .0001" solref="{sol}" condim="4"/>'
    return f'''<mujoco><option timestep=".001" integrator="implicitfast" cone="elliptic" impratio="10"/><asset>{me}</asset><worldbody><body name="main">{gf}</body>
<body name="doigt" pos="{HX/1e3} 0 {HZ/1e3}"><joint name="j7" type="hinge" axis="0 -1 0" damping=".02" armature=".002"/><inertial pos="0.03 0 0" mass=".03" diaginertia="2e-5 2e-5 2e-5"/>{gm}</body>
{obj}</worldbody><actuator><motor joint="j7" gear="1"/></actuator></mujoco>'''
def cyl(d,m,x,L=100):return f'<body name="o" pos="{x/1e3} 0 {(ZP+d/2+.3)/1e3}"><freejoint/><geom type="cylinder" size="{d/2e3} {L/2e3}" euler="90 0 0" mass="{m}" friction="{MU} .003 .0001" solref="0.004 1" condim="4"/></body>'
def plat(t,m,x,l=80):return f'<body name="o" pos="{x/1e3} 0 {(ZP+t/2+.3)/1e3}"><freejoint/><geom type="box" size="{l/2e3} .05 {t/2e3}" mass="{m}" friction="{MU} .003 .0001" solref="0.004 1" condim="4"/></body>'
DIRS=[(0,0,-1),(0,0,1),(0,1,0),(0,-1,0),(1,0,0),(-1,0,0)]
def essai(fx,mo,obj,a0,T,g,mu):
    m=mj.MjModel.from_xml_string(modele(fx,mo,obj,mu));d=mj.MjData(m);d.qpos[0]=np.radians(a0);m.opt.gravity[:]=0
    for _ in range(900):d.ctrl[0]=-T;mj.mj_step(m,d)                     # close, no weight yet
    o=mj.mj_name2id(m,mj.mjtObj.mjOBJ_BODY,'o');e=1e3*np.linalg.norm(d.xpos[o]-m.body_pos[o]);p=d.xpos[o].copy();R=d.xmat[o].copy().reshape(3,3)
    for i in range(1500):
        m.opt.gravity[:]=np.array(g)*9.81*min(1,i/300);d.ctrl[0]=-T;mj.mj_step(m,d)
    dp=1e3*np.linalg.norm(d.xpos[o]-p);da=np.degrees(np.arccos(np.clip((np.trace(R.T@d.xmat[o].reshape(3,3))-1)/2,-1,1)));assert np.isfinite(dp);return (999 if e>25 else dp),da,np.degrees(d.qpos[0])       # e: thrown out while closing
if __name__=='__main__':
    MU=float(sys.argv[1]);vers=sys.argv[2]
    if vers=='neuf':fx=tranches(S['paume']+S['gant_fixe'],130,190,12);mo=tranches(S['gant_mobile']+(S['doigt']^bx(131,200,-40,40,-60,60)),131,190,10)
    else:fx=tranches(AV['paume']^bx(112,170,-40,40,-60,0),112,166,10);mo=tranches(AV['doigt']^bx(131,170,-40,40,-60,60),131,162,8)
    cas=[('tige Ø12 0,1 kg',lambda x:cyl(12,.1,x),30),('boîte 20 mm 0,3 kg',lambda x:plat(20,.3,x),40),('flacon Ø45 0,3 kg',lambda x:cyl(45,.3,x),58 if vers!='neuf' else 60),('canette Ø66 0,35 kg',lambda x:cyl(66,.35,x),78),('verre Ø70 0,5 kg',lambda x:cyl(70,.5,x),79)]
    X={'neuf':[178,172,172,168,168],'actuel':[156,150,166,170,170]}[vers]
    for (n,o,a0),x in zip(cas,X):
        L=[]
        for T in(.2,.35,.5,.75,.98):
            R=[essai(fx,mo,o(x),a0,T,g,MU) for g in DIRS];bad=sum(p>5 or a>15 for p,a,_ in R);L.append(f'{T} N.m : {6-bad}/6')
            if not bad:break
        print(vers,'µ',MU,n,'|',' · '.join(L),'| au dernier couple : glissement %.1f mm, bascule %.0f°, J7 à %.0f°'%(max(r[0] for r in R),max(r[1] for r in R),R[0][2]),flush=True)
