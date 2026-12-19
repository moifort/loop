# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Regression checks for the motor simulation, separate from the web viewer."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import mujoco as mj
import numpy as np

import forward as fw


def check(geometry):
    drive = fw.X_DRIVE/(geometry['wheelR']*.001)
    inverse = np.linalg.pinv(drive.T)
    for idx, factor in [(0,2),(7,2.5),(10,2.5)]:
        scene = geometry['cases'][idx]
        samples, held, q = fw.sample_targets(scene)
        empty = mj.MjModel.from_xml_string(fw.model_xml(drive))
        tcp, offset = fw.reference_points(empty,samples,held,q,geometry)
        print(scene['label'])
        peaks = []
        for dt in [.002,.001]:
            fw.STEP = dt
            models = [mj.MjModel.from_xml_string(fw.model_xml(drive,m,offset)) for m in (0,.5)]
            runs = [fw.simulate(models,inverse,held,q,tcp,s,parked=scene["id"] in (3,4)) for s in (1,factor)]
            peaks.append([r['peak'] for r in runs])
            print(dt,peaks[-1])
            assert all(not any(r['limited']) for r in runs)
            assert runs[0]['peak']<4 and runs[1]['peak']<1
            if idx==0 and dt==.002:
                n=16
                free=fw.simulate(models,inverse,held[:n],q[:n],tcp[:n],factor,disabled=True)
                assert free>30
                print('Unpowered deviation (mm)',round(float(free),1))
        np.testing.assert_allclose(*peaks,rtol=.02,atol=.2)


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'poses.json'
        if len(sys.argv)>1:
            path=Path(sys.argv[1])
        else:
            subprocess.run(['node',fw.HERE/'poses.cjs',path],check=True)
        check(json.loads(path.read_text()))
