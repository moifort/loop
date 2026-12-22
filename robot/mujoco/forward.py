# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Simulate bounded Feetech motor torques. No hardware connection."""
import argparse
import base64
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import mujoco as mj
import numpy as np

from compute import HERE, SITE, CAP, RATIOS, pace, vec

# Equivalent wheel angles under the XLeRobot non-slip, fixed-heading assumption.
X_DRIVE = np.array([[-1,1],[1,1],[-1,-1],[1,-1]],float)
GEARS = np.r_[RATIOS,1,1]
LIMIT = np.r_[np.full(4,.980665), CAP, .980665,.980665]
STALL = np.r_[np.full(4,3), np.full(4,200/66.7), np.full(3,3)] * LIMIT
MAX_SPEED = np.r_[np.full(4,45), np.full(4,38), np.full(3,45)] * np.pi/30
# Controller hypotheses in generalized output coordinates, metres and radians.
KP = np.array([2600,2600,340,175,195,65,13,5,3])
KD = np.array([420,420,48,18,19,6,1.1,.19,.085])
STEP = .002


def model_xml(drive, mass=0., offset=None):
    root = ET.parse(HERE/"nano.xml").getroot()
    root.set('model','Nano S - eleven torque drives')
    root.find('option').set('timestep',str(STEP))
    root.find('option').set('integrator','implicitfast')
    wrist = root.find(".//body[@name='wrist']")
    def inertia(node, m, center, diag):
        element = node.find("inertial")
        if element is None:
            element = ET.SubElement(node,"inertial")
        element.attrib.update(mass=str(m),pos=vec(center),diaginertia=vec(diag))
    # Split the previous 110 g wrist and 120 g gripper, without adding mass.
    inertia(root.find(".//body[@name='wrist_drive']"),.055,[0,0,0],[.00002]*3)
    inertia(wrist,.055,[0,0,0],[.00002]*3)
    roll = ET.SubElement(wrist,'body',name='gripper')
    ET.SubElement(roll,'joint',axis='-1 0 0',name='wrist_roll')
    inertia(roll,.095,[-.10,0,0],[.00004,.00016,.00016])
    jaw = ET.SubElement(roll,'body',name='finger',pos='-.0845 .015745 -.021091')
    ET.SubElement(jaw,'joint',axis='0 -.9988154 .0486603',name='gripper')
    inertia(jaw,.025,[-.035,0,0],[.000005,.000018,.000018])
    ET.SubElement(jaw,'geom',type='capsule',fromto='0 0 0 -.075 0 0',size='.008',
                  contype='0',conaffinity='0')
    ET.SubElement(roll,'site',name='tcp',pos='-.145 0 0',size='.006')
    load = ET.SubElement(roll,'body',name='load',pos=vec(offset if offset is not None else [-.145,0,0]))
    inertia(load,mass,[0,0,0],[mass*.0003]*3)
    for joint, armature in zip(root.findall('.//worldbody//joint')[2:],
                                [.020,.012,.008,.004,.001,.0006,.00015],strict=True):
        joint.set('armature',str(armature))
    tendons = ET.SubElement(root,'tendon')
    drives = ET.SubElement(root,'actuator')
    for i, label in enumerate(['front_left','front_right','rear_left','rear_right']):
        tendon = ET.SubElement(tendons,'fixed',name=label)
        for axis, coef in zip(['forward','lateral'],drive[i],strict=True):
            ET.SubElement(tendon,'joint',joint=axis,coef=str(coef))
        ET.SubElement(drives,'motor',name=label+'_wheel',tendon=label)
    for i, joint in enumerate(root.findall('.//worldbody//joint')[2:]):
        ET.SubElement(drives,'motor',name=f'J{i+1}',joint=joint.get('name'))
    for motor, cap in zip(drives,LIMIT,strict=True):
        motor.set('ctrllimited','true')
        motor.set('ctrlrange',vec([-cap,cap]))
    ET.indent(root)
    return ET.tostring(root, encoding="unicode")+'\n'


def sample_targets(case):
    samples = [s for s in case['samples'] if s['ms']%20==0]
    assert all(s['ms']==i*20 for i,s in enumerate(samples))
    held = np.array([s['held'] for s in samples])
    positions = np.column_stack((np.array([s['base'] for s in samples])*.001,
                                 np.deg2rad([s['angles'] for s in samples])))
    return samples, held, positions


def reference_points(empty, samples, held, positions, geometry):
    # A separate kinematic data object establishes reference points only.
    ref = mj.MjData(empty)
    tcp, offsets = [], []
    for q,s,carry in zip(positions,samples,held,strict=True):
        ref.qpos[:] = q
        mj.mj_forward(empty,ref)
        tcp.append(ref.site('tcp').xpos.copy())
        if carry:
            x,z = np.array(s['point'])*.001
            point = [x-geometry['mid']*.001,0,z-geometry['c2']*.001]
            frame,grip = ref.body('s3'),ref.body('gripper')
            world = frame.xpos + frame.xmat.reshape(3,3)@point
            offsets.append(grip.xmat.reshape(3,3).T@(world-grip.xpos))
    assert np.max(np.ptp(offsets,axis=0)) < .00001
    return np.array(tcp),offsets[0]


def drive_control(d, drive_inv, target, velocity, command, motor_speed, disabled=False):
    """Apply the shared Feetech limits after mj_step1. Return a saturation mask."""
    wanted = KP*(target-d.qpos) + KD*(velocity-d.qvel) + d.qfrc_bias
    command[:4] = drive_inv@wanted[:2]
    command[4:] = wanted[2:]
    motor_speed[:4] = d.actuator_velocity[:4]
    motor_speed[4:] = d.qvel[2:]*GEARS
    # The straight-line limit applies in the motoring direction. Braking
    # stays nominal-limited. Never clamp the resulting position or speed.
    v = motor_speed/MAX_SPEED
    pos = np.minimum(LIMIT, np.maximum(0., STALL*(1-v)))
    neg = np.minimum(LIMIT, np.maximum(0., STALL*(1+v)))
    d.ctrl[:] = 0 if disabled else np.clip(command,-neg,pos)
    saturated = np.abs(command-d.ctrl)>1e-8
    return saturated


def simulate(models, drive_inv, held, positions, tcp, scale, disabled=False, parked=False):
    # The only assignment to simulated positions is the initial placement.
    d = mj.MjData(models[0])
    d.qpos[:] = positions[0]
    steps = round(.020*scale/STEP)
    assert np.isclose(steps*STEP,.020*scale)
    count = (len(positions)-1)*steps+1
    times = np.arange(count)/steps
    target = np.column_stack([np.interp(times,np.arange(len(y)),y) for y in positions.T])
    velocity = np.gradient(target,STEP,axis=0)
    velocity[[0,-1]]=0
    qlog, ctrl, speeds, errors = [], [], [], []
    motor_speed = np.empty(11)
    command = np.empty(11)
    bound = np.zeros(11,dtype=int)
    clipping = []
    max_util = np.zeros(11)
    if parked:
        assert not np.ptp(positions[:,:2],axis=0).any()
        inertia = np.empty((models[0].nv,models[0].nv))
    for k in range(count):
        j = k//steps
        # The two compiled models share state layout. Switching load never resets q or v.
        m = models[int(held[j])]
        mj.mj_step1(m,d)
        saturated = drive_control(d, drive_inv, target[k], velocity[k], command, motor_speed, disabled)
        if parked and not disabled:
            # Balance the arm reaction at the wheels without resetting the base.
            # Solve the joint rows of M qdd + bias = torque with zero base acceleration.
            mj.mj_fullM(m,d,inertia)
            qdd = np.linalg.solve(inertia[2:,2:],d.ctrl[4:]-d.qfrc_bias[2:])
            brake = drive_inv@(inertia[:2,2:]@qdd+d.qfrc_bias[:2])
            d.ctrl[:4] = np.clip(brake,-LIMIT[:4],LIMIT[:4])
            saturated[:4] = np.abs(brake-d.ctrl[:4])>1e-8
        if k+1<count:
            bound += saturated
        max_util = np.maximum(max_util,np.abs(d.ctrl)/LIMIT)
        if k%steps==0:
            clipping.append(sum(1<<int(i) for i in np.flatnonzero(saturated)))
            qlog.append(d.qpos.copy())
            ctrl.append(d.ctrl.copy())
            speeds.append(motor_speed.copy()*30/np.pi)
            errors.append(np.linalg.norm(d.site('tcp').xpos-tcp[j])*1000)
        if k+1<count:
            mj.mj_step2(m,d)
    assert np.isclose(d.time,(count-1)*STEP)
    if disabled:
        assert not np.any(ctrl)
        return max(errors)
    assert not any(w.number for w in d.warning)
    q = np.array(qlog)
    if parked:
        np.testing.assert_allclose(q[:,:2],positions[:,:2],atol=1e-8,rtol=0)
    torques, rpm = np.abs(ctrl), np.abs(speeds)
    assert np.all(torques<=LIMIT+1e-8)
    # Encode absolute simulated poses, independent of the animation setpoints.
    pack = np.column_stack((q*10000,
                            torques[:,4:]*1000,torques[:,:4].max(axis=1)*1000,
                            rpm[:,4:]*100,rpm[:,:4].max(axis=1)*100,
                            # A dropped arm can exceed the int16 range: store up to 327 mm, keep the true peak.
                            np.minimum(np.array(errors)*100,32767),clipping))
    # So can the angle of a joint it drags past its reference: shown at ±188° at most, only in a lost run.
    assert np.abs(q).max()<3.2767 or max(errors)>100
    pack[:,:9] = np.clip(pack[:,:9],-32767,32767)
    assert np.isfinite(pack).all() and np.abs(pack).max() < 32768
    result = dict(peak=round(float(max(errors)),2),at=int(np.argmax(errors))*20,
                  limited=[round(int(n)*STEP,3) for n in bound],
                  utilisation=max_util.round(4).tolist(),
                  samples=base64.b64encode(np.rint(pack).astype('<i2').tobytes()).decode('ascii'))
    return result


def trace(case, data, drive, drive_inv, xml):
    """Simulate one scenario with each payload at both paces."""
    empty = mj.MjModel.from_xml_string(xml)
    summary = []
    samples, held, q = sample_targets(case)
    tcp, offset = reference_points(empty,samples,held,q,data)
    factor = pace(case["id"])
    runs = {}
    for grams in (0,250,500,750,1000):
        loaded = mj.MjModel.from_xml_string(model_xml(drive,grams/1000,offset))
        assert np.isclose(loaded.body_mass.sum()-empty.body_mass.sum(),grams/1000)
        for scale in sorted({1,factor}):
            r = simulate([empty,loaded],drive_inv,held,q,tcp,scale,parked=case["id"] in (3,4))
            runs[f'{grams}/{scale}'] = r
            summary.append([case['label'],grams,scale,r['peak'],round(r['at']*scale/1000,3),
                            *r['limited']])
    return runs, summary


def generate(data):
    drive = X_DRIVE/(data['wheelR']*.001)
    drive_inv = np.linalg.pinv(drive.T)
    xml = model_xml(drive)
    empty = mj.MjModel.from_xml_string(xml)
    assert empty.nq==9 and empty.nu==11
    assert np.isclose(empty.body_mass.sum(),21.61)
    records, summary = {}, []
    with ProcessPoolExecutor(6) as pool:
        jobs = [pool.submit(trace,case,data,drive,drive_inv,xml) for case in data['cases']]
        for case, job in zip(data['cases'],jobs,strict=True):
            runs, rows = job.result()
            key = f"{case['id']}/{case['variant']}"
            records[key] = runs
            summary += rows
            print(key,case['label'],[runs[f'500/{s}']['peak'] for s in (1,pace(case['id']))],flush=True)
    assert len(records)==16
    (HERE/'nano-motors.xml').write_text(xml)
    with (HERE/'tracking.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f,delimiter=';',lineterminator='\n').writerows([
            ['Scénario','Charge (g)','Facteur de durée','Écart maximal (mm)','Instant (s)',
             *[f'Limitation {name} (s)' for name in ['AVG','AVD','ARG','ARD',*[f'J{i}' for i in range(1,8)]]]],*summary])
    output = json.dumps(records,separators=(',',':'))
    updated, count = re.subn(r'(<script id="forwardData" type="application/json">).*?(</script>)',
                             lambda m:m[1]+output+m[2],SITE.read_text())
    assert count==1
    SITE.write_text(updated)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--poses',type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        path = args.poses or Path(tmp)/'poses.json'
        if not args.poses:
            subprocess.run(['node',HERE/'poses.cjs',path],check=True)
        generate(json.loads(path.read_text()))
