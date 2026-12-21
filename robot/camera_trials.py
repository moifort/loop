"""Compare four sight lines using the adapted 500 g trajectories from audit.cjs --vision.

Coordinates are the viewer's (the arm extends toward -X). Only robot and room
meshes occlude the target landmark. This is not a depth or recognition test.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from sensor_clearance import _ray_distances

# Freeze the original S3 / D405 comparison published in camera-trials.csv.
V01_PITCH, V01_RECESS = 30, 8


def pose(xyz, degrees=0, axis=(0, 0, 1), pivot=(0, 0, 0)):
    mat = np.eye(4)
    mat[:3, :3] = Rotation.from_rotvec(np.radians(degrees) * np.array(axis)).as_matrix()
    mat[:3, 3] = np.add(xyz, pivot) - mat[:3, :3] @ pivot
    return mat


def frames(p, data, offset):
    """Same kinematic chain and mesh order as mujoco/clearance.py."""
    zero = (0, 0, 0)
    tilt = pose(zero, p['tilt'], (1, 0, 0), (0, 0, data['axis']))
    head = tilt @ pose(zero, p['twist'], pivot=(data['mid'], 0, 0))

    def arm(pt, angle):
        return head @ pose((pt[0], 0, pt[1]), angle, (0, -1, 0))

    wrist = arm(p['wrist'], p['tool'])
    roll = wrist @ pose(zero, p['roll'], (1, 0, 0), (0, -2.05, 0))
    jaw = roll @ pose(zero, p['jaw'], (0, -.9988154, -.0486603), (84.5, 15.74488, 21.09095))
    base = pose((-p['depth'], p['y'], 0), p['azimuth'])
    return base, [np.eye(4), np.eye(4), tilt, head, arm(data['shoulder'], p['a']),
                  arm(p['elbow'], p['b']), wrist, roll, jaw, np.linalg.inv(base) @ pose((*offset, 0))]


def working(case, ms, p):
    task = case['id']
    fraction = ms / case['poses'][-1][0]
    if task == -1:
        return True
    if task == 2:
        return .13 <= fraction <= .87
    if task == 0:
        return .42 <= fraction <= .58 if 'n2' in case['key'] else .44 <= fraction <= .91
    return p['held'] >= 0


def landmark(task, p, base, mats, meshes):
    if task == -1:
        return (mats[6] @ [145, 0, 0, 1])[:3]
    if task in (0, 2):
        # Lowest finger vertex for the floor, foremost one for the window.
        axis = 0 if task == 2 else 2
        tips = []
        for mat, pts in zip(mats[7:9], meshes[7:9]):
            pt = pts[np.argmin(pts @ mat[axis, :3])]
            tips.append(mat[:3, :3] @ pt + mat[:3, 3])
        return min(tips, key=lambda a: a[axis])
    target = np.array(p['items'][p['held']], dtype=float)
    # Glass / mug centre, fabric fold or shoe tab in the scene.
    target[2] += {1: 43, 3: 46, 6: 46, 4: 69, 5: 117}[task]
    return base[:3, :3].T @ (target - base[:3, 3])


def visibility(meshes, mats, targets, mount, origin, forward, right, fov, steer=False):
    """Cast only rays in the nominal colour frustum, in each mesh's own frame."""
    axes = mats[:, mount, :3, :3]
    eye = axes @ origin + mats[:, mount, :3, 3]
    delta = targets - eye
    local = np.einsum('nji,nj->ni', axes, delta)
    fwd = local @ forward
    side = local @ right
    up = local @ np.cross(right, forward)
    if steer:
        # Ideal instantaneous tracking, rotation around V01's horizontal axis.
        angle = np.clip(np.arctan2(up, fwd), 0, np.pi / 2)
        fwd, up = fwd*np.cos(angle)+up*np.sin(angle), up*np.cos(angle)-fwd*np.sin(angle)
    h, v = np.tan(np.radians(fov) / 2)
    visible = (np.abs(side) <= h*fwd) & (np.abs(up) <= v*fwd) & (fwd > 0)
    distance = np.linalg.norm(delta, axis=1)
    if mount == 6:
        visible &= (distance >= 70) & (distance <= 500)
    for i, mesh in enumerate(meshes):
        idx = np.flatnonzero(visible)
        if not len(idx):
            break
        if not len(mesh):
            continue
        transform = mats[idx, i, :3, :3]
        origins = np.einsum('nji,nj->ni', transform, eye[idx] - mats[idx, i, :3, 3])
        dirs = np.einsum('nji,nj->ni', transform, delta[idx] / distance[idx, None])
        # The uncut S3 mesh still covers V01. Assume a clear port at the lens.
        offset = 16 if i == 3 and mount == 3 and origin[0] > 100 else 0
        hits = _ray_distances(mesh.reshape(-1, 3, 3), origins + offset * dirs, dirs)
        visible[idx[hits + offset < distance[idx] - 5]] = False
    return visible


def measure(case, data, robot):
    room = np.asarray(data['rooms'].get(case['room'], [])).reshape(-1, 3)
    meshes = robot + [room]
    transforms, goals = [], []
    for ms, p in case['poses']:
        if working(case, ms, p):
            base, mats = frames(p, data, case['offset'])
            transforms.append(mats)
            goals.append(landmark(case['id'], p, base, mats, meshes))
    args = meshes, np.asarray(transforms), np.asarray(goals)
    pitch = np.radians(V01_PITCH)
    direction = np.array([-np.cos(pitch), 0, -np.sin(pitch)])
    centre = np.array([0, 0, 984]) - (213 + V01_RECESS) * direction
    main = (3, centre, direction, [0, 1, 0], [86, 55])
    fixed = visibility(*args, *main)
    moving = visibility(*args, *main, steer=True)
    # B: second virtual camera on the outer cheek near J3, looking up.
    high = np.radians(25)
    upper = visibility(*args, 3, [55, -72, 1233], [-np.cos(high), 0, np.sin(high)], [0, 1, 0], [86, 55])
    # C: D405 before roll, 40 mm along tool and 60 mm sideways, aiming at 145 mm.
    def wrist_camera(y):
        look = np.array([105, -y, 0])
        return (6, [40, y, 0], look / np.linalg.norm(look), [0, 0, 1], [87, 58])

    close = wrist_camera(60)
    wrist = visibility(*args, *close)
    assert np.all(~fixed | moving)
    marks = [fixed, moving, fixed | upper, fixed | wrist]
    # At contact the finger can hide the surface. Also check two landmarks
    # 50 mm to either side along the horizontal tangent of the work surface.
    nearby = ['', '']
    if case['id'] in (0, 2):
        tangent = args[1][:, 3, :3, 1].copy()
        tangent[:, 2] = 0
        tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
        seen = np.zeros((2, len(fixed)), dtype=bool)
        for side in (-50, 50):
            shifted = args[2] + side * tangent
            seen |= visibility(meshes, args[1], shifted, *main)
            for i, camera in enumerate((close, wrist_camera(-60))):
                seen[i] |= visibility(meshes, args[1], shifted, *camera)
        nearby = seen.sum(axis=1)
    return [case['label'], len(fixed), *(int(mask.sum()) for mask in marks), *nearby]


def compare(path):
    data = json.loads(Path(path).read_text())
    points = np.asarray(data['points']).reshape(-1, 3)
    groups = data['groups']
    cut = [6, data['lidEnd'], groups[1][0], data['upperStart'], groups[2][0]]
    robot = [points[a:b] for a, b in zip(cut, cut[1:])]
    robot.extend(points[a:a+n] for a, n in groups[2:])
    assert len(data['cases']) == 16 and len(robot) == 9, 'Run audit.cjs with --vision'
    out = csv.writer(sys.stdout, delimiter=';', lineterminator='\n')
    out.writerow(['Trajet', 'Échantillons', 'V01 fixe', 'A · Orientable', 'B · Deux sur S3',
                  'C · S3 et poignet', 'C · Voisinage à 50 mm', 'C inversé · Voisinage à 50 mm'])
    for case in data['cases']:
        assert len(case['runs']) == 1 and case['runs'][0]['auto'] and case['runs'][0]['grams'] == 500
        out.writerow(measure(case, data, robot))


if __name__ == '__main__':
    compare(sys.argv[1])
