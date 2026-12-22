"""Reproject audit.cjs --vision poses onto the original 145 mm gripper meshes.

Compare nominal RGB rays, not depth or image recognition. Millimetres, degrees.
The projected gripper replaces the viewer's SO-101 without re-solving motion.
"""
import csv
import json
from pathlib import Path
import sys

import numpy as np

from camera_trials import frames, landmark, pose, visibility, working
from gen_capteurs import (V01_FOV_RGB, V01_RECESS, V01_THETA, V02_FOV,
                          reference_parts)

# Keep this historical benchmark on its original palm and tool centre.
V02_GRASP = np.array([145., 0., 0.])
V02_PALM_POS = np.array([94., 5., 0.])


def scene(theta):
    angle = np.radians(180 - theta)
    look = np.array([-np.cos(angle), 0, -np.sin(angle)])
    eye = np.array([0, 0, 984]) - (213 + V01_RECESS) * look
    return (3, eye, look, [0, 1, 0], V01_FOV_RGB)


def palm(y):
    start = V02_PALM_POS.copy()
    start[1] = y
    axis = V02_GRASP - start
    axis /= np.linalg.norm(axis)
    right = np.cross([0, 0, 1], axis)
    # Start just outside the planar face to avoid self-intersection at t=0.
    return (7, start + .01 * axis, axis, right / np.linalg.norm(right), V02_FOV)


def samples(case):
    poses = case['poses']
    for i, (ms, p) in enumerate(poses):
        if working(case, ms, p):
            yield 'Passe' if case['id'] in (0, 2) else 'Transport', p
        elif case['id'] not in (0, 2):
            # For each pickup use the current position of the next object.
            for then, after in poses[i+1:]:
                if then - ms > 1000:
                    break
                if after['held'] >= 0:
                    yield 'Approche', dict(p, held=after['held'])
                    break


def evaluate(case, data, robot):
    room = np.asarray(data['rooms'][case['room']]).reshape(-1, 3)
    meshes = robot + [room]
    transforms, goals, phases = [], [], []
    for phase, p in samples(case):
        base, mats = frames(p, data, case['offset'])
        mats[8] = mats[7] @ pose((0, 0, 0), p['jaw'], (0, -1, 0), (84.5, 0, 15.5))
        phases.append(phase)
        transforms.append(mats)
        goals.append(landmark(case['id'], p, base, mats, meshes))
    mats, goals, phases = map(np.asarray, (transforms, goals, phases))
    cameras = [scene(V01_THETA), palm(V02_PALM_POS[1]), scene(150), scene(165), palm(-5), palm(0), palm(4), palm(6)]
    def test(target):
        return np.array([visibility(meshes, mats, target, *cam) for cam in cameras])

    exact = test(goals)
    masks = [(phase, phases == phase, exact) for phase in dict.fromkeys(phases)]
    if case['id'] in (0, 2):
        tangent = mats[:, 3, :3, 1].copy()
        tangent[:, 2] = 0
        tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
        sides = test(goals - 50*tangent) | test(goals + 50*tangent)
        masks.append(('Voisinage', phases == 'Passe', sides))
    for phase, mask, (s, p, a, b, l, r, inner, outer) in masks:
        counts = [int(x[mask].sum()) for x in (s, p, s | p, a, b, l, r, inner, outer)]
        yield [case['label'], phase, int(mask.sum()), *counts]


def compare(path):
    data = json.loads(Path(path).read_text())
    points = np.asarray(data['points']).reshape(-1, 3)
    groups = data['groups']
    cut = [6, data['lidEnd'], groups[1][0], data['upperStart'], groups[2][0]]
    robot = [points[a:b] for a, b in zip(cut, cut[1:])]
    robot.extend(points[a:a+n] for a, n in groups[2:4])
    robot.extend(np.asarray(m.triangles).reshape(-1, 3) for m in reference_parts(0))
    writer = csv.writer(sys.stdout, delimiter=';', lineterminator='\n')
    writer.writerow(['Geste','Phase','Poses',f'V01 {V01_THETA:g}°', f'V02 {V02_PALM_POS[1]:+g} mm', 'Duo',
                     'V01 150°', 'V01 165°', 'V02 −5 mm', 'V02 centre', 'V02 +4 mm', 'V02 +6 mm'])
    assert len(data['cases']) == 16
    for case in data['cases']:
        assert len(case['runs']) == 1 and case['runs'][0]['auto'] and case['runs'][0]['grams'] == 500
        if case['id'] >= 0:
            writer.writerows(evaluate(case, data, robot))


if __name__ == '__main__':
    compare(sys.argv[1])
