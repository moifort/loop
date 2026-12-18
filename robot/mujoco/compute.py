# /// script
# requires-python = ">=3.11"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Build a reduced Nano MJCF and offline inverse-dynamics traces."""
import ast
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import mujoco as mj
import numpy as np

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "nano-s.html"
SO = "https://raw.githubusercontent.com/TheRobotStudio/SO-ARM100/141aea7bcac2744d92998e30268c413202a56f96/Simulation/SO101/so101_old_calib.xml"
XL = "https://raw.githubusercontent.com/Vector-Wangel/XLeRobot/7af6d56384391a04f5e9ec4978639eb59c0bf113/software/src/robots/xlerobot_mecanum/xlerobot.py"
RATIOS = np.array([3, 2, 2, 1, 1])
CAP = np.array([66.7*3*.9, 66.7*2*.9, 66.7*2*.9, 66.7, 10])*.0980665


def source(url, checksum):
    raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "45", url])
    if hashlib.sha256(raw).hexdigest() != checksum:
        raise ValueError("Upstream snapshot changed")
    return raw


def conventions(track):
    # Parse the pinned upstream definitions as data, never execute upstream code.
    root = ET.fromstring(source(SO, "2e2c8453613edc7291931dd12e236721d6520a0e0766afc2fccc399cd21b5d04"))
    joints = root.findall("./worldbody//joint[@name]")
    names = [j.get("name") for j in joints]
    assert names == ["shoulder_pan","shoulder_lift","elbow_flex","wrist_flex","wrist_roll","gripper"]
    spans = [round(np.rad2deg(np.diff(np.fromstring(j.get("range"), sep=" "))[0]), 3) for j in joints]
    tree = ast.parse(source(XL, "7b384a5296caf3e3d1c2ba138d41565ffc0f9266ed67976a8f97dba67d462775"))
    matrix = next(n.value.args[0] for n in ast.walk(tree) if isinstance(n, ast.Assign)
                  and getattr(n.targets[0], "attr", "") == "_mecanum_M")
    for row in matrix.elts:
        assert row.elts[2].id == "k_geom"
        row.elts[2] = ast.Constant(track)
    return names, spans, np.array(ast.literal_eval(matrix))


def vec(numbers):
    return " ".join(f"{n:.12g}" for n in numbers)


def build(data, names):
    # Crude distributed inertias, with masses and first moments from nano-s.html.
    root = ET.Element("mujoco", model="Nano S - Feetech")
    ET.SubElement(root, "compiler", angle="radian")
    ET.SubElement(root, "option", gravity="0 0 -9.81")
    world = ET.SubElement(root, "worldbody")
    ET.SubElement(world, "light", pos="0 0 3")
    masses = data["model"]
    def body(parent, name, pos, mass, center=(0,0,0), size=(.0598,.03,.065)):
        b = ET.SubElement(parent,"body",name=name,pos=vec(pos))
        dim = np.square(size)
        inertia = mass*(sum(dim)-dim)/12
        ET.SubElement(b,"inertial",pos=vec(center),mass=str(mass),diaginertia=vec(inertia))
        return b

    def link(b, start, end, radius, color=".75 .78 .78 1"):
        ET.SubElement(b,"geom",type="capsule",fromto=vec([*start,*end]),size=str(radius),
                      rgba=color,contype="0",conaffinity="0")

    def hinge(b, name, axis="0 -1 0"):
        ET.SubElement(b,"joint",name=name,type="hinge",axis=axis)

    fixed = sum(masses[k] for k in ("ballast","chassis","battery","wheels","drive","boards","s1","j1"))
    base = body(world,"base",[0,0,0],fixed,size=(.65,.27,.15))
    for name, direction in [("forward","1 0 0"),("lateral","0 1 0")]:
        ET.SubElement(base,"joint",name=name,axis=direction,type="slide")
    ET.SubElement(base,"geom",type="box",size=".325 .135 .072",pos="0 0 .096",contype="0",conaffinity="0")
    h = data["axis"]/1000
    r = data["mid"]/1000
    u, f = data["upperLength"]/1000, data["foreLength"]/1000
    c2, c3 = np.array(masses["centers"][1:])/1000
    s2 = body(base,"s2",[0,0,h],masses["s2"],[c2[0],0,c2[1]-h],(.28,.112,.28))
    hinge(s2,"tilt","1 0 0")
    body(s2,"pan_drive",[r,0,r],masses["j2"])
    s3 = body(s2,"s3",[r,0,r],masses["s3"],[c3[0]-r,0,c3[1]-h-r],(.31,.112,.28))
    hinge(s3,names[0],"0 0 1")
    body(s3,"shoulder_drive",[-r,0,r],masses["j3"])
    for b, x, z, start, end in [(base,0,h-r,90,256),(s2,0,r,-90,0),(s3,-r,0,0,100)]:
        a = np.deg2rad(np.linspace(start,end,18))
        points = np.column_stack((x+r*np.cos(a),np.zeros_like(a),z+r*np.sin(a)))
        for p,q in zip(points,points[1:]):
            link(b,p,q,.048)
    upper = body(s3,"upper_arm",[-r,0,r],masses["upper"],[-u/2,0,0],(u,.066,.04))
    hinge(upper,names[1])
    body(upper,"elbow_drive",[-u,0,0],masses["elbow"])
    fore = body(upper,"lower_arm",[-u,0,0],masses["fore"],[-f/2,0,0],(f,.058,.04))
    hinge(fore,names[2])
    body(fore,"wrist_drive",[-f,0,0],masses["wrist"])
    wrist = body(fore,"wrist",[-f,0,0],masses["grip"],[-.1,0,0],(.145,.055,.04))
    hinge(wrist,names[3])
    for b, l in [(upper,u),(fore,f),(wrist,.145)]:
        link(b,[0,0,0],[-l,0,0],.024,".22 .27 .30 1")
    ET.indent(root)
    return ET.tostring(root, encoding="unicode") + "\n"


def pace(scene_id):
    # A stationary base can produce tiny nonzero speeds after differentiation.
    return 2 if scene_id in (-1,0) else 2.5 if scene_id>=3 else 1


def evaluate(model, scene, geometry, matrix):
    samples = scene["samples"]
    assert len({s['az'] for s in samples}) == 1
    t = np.array([s["ms"] for s in samples])
    angles = np.deg2rad([s["angles"][:5] for s in samples])
    q = np.column_stack((np.array([s["base"] for s in samples])*.001, angles))
    # Release markers 1 ms before a change of state are not differentiation knots.
    knots = (t%20 == 0)
    def derivatives(x):
        a = x[knots]
        v = np.gradient(a,.02,axis=0,edge_order=2)
        acc = np.gradient(v,.02,axis=0,edge_order=2)
        return tuple(np.column_stack([np.interp(t,t[knots],col) for col in u.T]) for u in (v,acc))
    v, acc = derivatives(q)
    rpm = np.abs(v[:,2:])*RATIOS*(30/np.pi)
    wheel = np.max(np.abs(v[:,:2]@matrix[:,:2].T),axis=1)*(30/np.pi)/(geometry["wheelR"]*.001)
    d = mj.MjData(model)
    unit = np.zeros(model.nv)
    points = []
    for pos,s in zip(q,samples):
        d.qpos[:] = pos
        mj.mj_kinematics(model,d)
        # Exact centre of the payload from the scenario, in the S3 frame.
        x,z = np.array(s["point"])*.001
        offset = np.array([x-geometry["mid"]*.001,0,z-geometry["c2"]*.001])
        frame = d.body("s3")
        points.append(frame.xpos + frame.xmat.reshape(3,3)@offset)
    _, point_acc = derivatives(np.array(points))
    result = []
    for i,s in enumerate(samples):
        d.qpos[:] = q[i]
        d.qvel[:] = 0
        d.qacc[:] = 0
        mj.mj_inverse(model,d)
        gravity = d.qfrc_inverse[2:].copy()
        def payload(force):
            unit[:] = 0
            if s["held"]:
                mj.mj_applyFT(model,d,force*.5,np.zeros(3),points[i],model.body("wrist").id,unit)
            return unit[2:].copy()
        load = payload(-model.opt.gravity)
        np.testing.assert_allclose(abs(gravity+load),s["gravity"],atol=1e-7)
        d.qvel[:], d.qacc[:] = v[i],acc[i]
        mj.mj_inverse(model,d)
        inertia = d.qfrc_inverse[2:] - gravity
        moving = payload(point_acc[i])
        result.append(np.r_[gravity,load,inertia,moving,rpm[i],wheel[i],int(s["held"])])
    values = np.array(result)
    # Store signed millinewton metres and hundredths of an rpm, little endian.
    packed = np.rint(values * ([1000]*20+[100]*6+[1]))
    assert np.isfinite(packed).all() and np.abs(packed).max()<32768
    factor = pace(scene["id"])
    summary = []
    for scale in [1,factor]:
        torques = abs(values[:,:5]+values[:,5:10]+(values[:,10:15]+values[:,15:20])/scale**2)
        summary.append([round(float(x),3) for x in torques.max(axis=0)])
    print(scene["label"],summary[0],summary[1],round(wheel.max(),1))
    return dict(factor=factor,events=t[~knots].tolist(),
                samples=base64.b64encode(packed.astype("<i2").tobytes()).decode("ascii"))


def main():
    with tempfile.TemporaryDirectory() as temp:
        file = Path(temp)/"poses.json"
        if len(sys.argv)>1:
            file = Path(sys.argv[1])
        else:
            subprocess.run(["node",HERE/"poses.cjs",file],check=True)
        data = json.loads(file.read_text())
    names, spans, matrix = conventions((data["wx"]+data["wy"])*.001)
    xml = build(data,names)
    model = mj.MjModel.from_xml_string(xml)
    rows = {f"{s['id']}/{s['variant']}":evaluate(model,s,data,matrix) for s in data["cases"]}
    assert len(rows)==17
    all_angles = np.array([s["angles"][1:] for scene in data["cases"] for s in scene["samples"]])
    output = dict(capacity=CAP.tolist(), spans=spans, sweep=np.ptp(all_angles,axis=0).round(2).tolist(), rows=rows)
    (HERE/"nano.xml").write_text(xml)
    payload = json.dumps(output,separators=(',',':'))
    updated, count = re.subn(r'(<script id="dynData" type="application/json">).*?(</script>)',
                             lambda m:m[1]+payload+m[2],SITE.read_text())
    assert count==1
    SITE.write_text(updated)


if __name__=="__main__":
    main()
