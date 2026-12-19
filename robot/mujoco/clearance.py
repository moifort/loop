# /// script
# requires-python = ">=3.12"
# dependencies = ["python-fcl==0.7.0.11", "numpy==2.5.5"]
# ///
"""Measure the meshes of the offline viewer, in mm. No robot connection."""
import json
import re
from concurrent.futures import ProcessPoolExecutor
from math import sin, cos, radians
from pathlib import Path
import sys
import numpy as np
import fcl


def mesh(points):
    model = fcl.BVHModel()
    model.beginModel(len(points)//3, len(points))
    model.addSubModel(points, np.arange(len(points), dtype=np.int32).reshape(-1, 3))
    model.endModel()
    return fcl.CollisionObject(model)


def rot(angle, n, origin=(0, 0, 0)):
    x, y, z = n
    c, s = cos(radians(angle)), sin(radians(angle))
    m = np.eye(4)
    m[:3, :3] = np.eye(3)*c+(1-c)*np.outer(n, n)+s*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    m[:3, 3] = origin-m[:3, :3]@origin
    return m


def translate(x, y, z):
    m = np.eye(4)
    m[:3, 3] = [x, y, z]
    return m


def place(obj, m):
    obj.setTransform(fcl.Transform(m[:3, :3], m[:3, 3]))


def distance(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


def setup(filename):
    global data, rooms, items, robot, vertices
    data = json.loads(Path(filename).read_text())
    v = np.asarray(data.pop('points')).reshape(-1, 3)
    groups = data['groups']
    upper = data['upperStart']
    # The first six vertices are the ground plane. Wheel meshes are at zero spin.
    vertices = [v[6:data['lidEnd']], v[data['lidEnd']:groups[1][0]],
                v[groups[1][0]:upper], v[upper:groups[2][0]]]
    vertices.extend(v[a:a+n] for a, n in groups[2:])
    robot = [mesh(v) for v in vertices]
    items = {int(k): mesh(np.asarray(pts).reshape(-1, 3)) for k, pts in data.pop('items').items()}
    rooms = {k: mesh(np.asarray(pts).reshape(-1, 3)) for k, pts in data.pop('rooms').items()}


def measure(index):
    case = data['cases'][index]
    room = rooms.get(case['room'])
    glass = rooms.get('glass') if case['id'] == 2 else None
    minima = {}
    names = ['socle','S1','S2','S3','bras','avant-bras','poignet','doigt fixe','doigt mobile']

    def record(key, value, pair):
        if key not in minima or minima[key][0] > value:
            minima[key] = (float(value), ms, pair)

    held = []
    for ms, p in case.pop('poses'):
        tilt = rot(p['tilt'], [1,0,0], [0,0,data['axis']])
        twist = tilt@rot(p['twist'], [0,0,1], [data['mid'],0,0])

        def spin(pt, angle):
            return twist@translate(pt[0],0,pt[1])@rot(angle,[0,-1,0])

        wrist = spin(p['wrist'],p['tool'])
        roll = wrist@rot(p['roll'],[1,0,0],[0,-2.05,0])
        grip = roll@rot(p['jaw'],[0,-.9988154,-.0486603],[84.5,15.74488,21.09095])
        transforms = [tilt,twist,spin(data['shoulder'],p['a']),spin(p['elbow'],p['b']),wrist,roll,grip]
        for i, transform in enumerate(transforms, 2):
            place(robot[i], transform)
            z = (vertices[i]@transform[2,:3]).min()+transform[2,3]
            record('floor', z, names[i])
        if room:
            world = translate(-p['depth'],p['y'],0)@rot(p['azimuth'],[0,0,1])
            relative = np.linalg.inv(world)@translate(*case['offset'],0)
            place(room, relative)
            if glass:
                place(glass, relative)
            for i, part in enumerate(robot):
                gap = distance(part, room)
                if glass:
                    # Only the glass is an intended contact surface.
                    record('frame', gap, names[i])
                    gap = min(gap, distance(part, glass))
                record('tool' if i >= 7 else 'room', gap, names[i])
            for k, xyz in enumerate(p.get('items', [])):
                item = items[case['id']]
                place(item, np.linalg.inv(world)@translate(*xyz)@rot(p.get('itemYaw',0),[0,0,1]))
                # Exclude intended contact at pickup and placement from the transit check.
                if k == p['held']:
                    fingers = [distance(robot[j], item) for j in (7,8)]
                    held.append((ms, *fingers))
                    if case["id"] == 3:
                        # Omit only the first and last 5 mm of contact with the sink and rack.
                        in_transit = xyz[2] > (755 if xyz[0] < -530 else 245)
                    elif case["id"] == 4:
                        in_transit = xyz[2] > (275 if xyz[0] > 1020 else 17)
                    else:
                        in_transit = xyz[2] > {1:905,5:10,6:755}[case["id"]]
                    if in_transit:
                        record('transit', distance(item,room), 'objet / meuble')
                for i, part in enumerate(robot[:7]):
                    record('object', distance(part,item), names[i])
        # Ignore adjacent joints and the interior of the wrist/gripper assembly.
        for i in range(2,len(robot)):
            for j in range(min(i-1, 6)):
                record('self', distance(robot[i],robot[j]), names[i]+' / '+names[j])
    if held:
        case['hold'] = dict(frames=len(held), both=sum(a<=0 and b<=0 for _,a,b in held),
                            maxGap=max(max(a,b) for _,a,b in held))
    case['minima'] = minima
    print(case['label'], {k:(round(v[0],3),v[2]) for k,v in minima.items()}, flush=True)
    return case


def publish(result):
    report = Path(__file__).with_name('validation.html')
    packed = json.dumps(result, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    html, count = re.subn(r'(<script type="application/json" id="data">).*?(</script>)',
                          lambda m: m[1]+packed+m[2], report.read_text())
    assert count == 1
    report.write_text(html)


if __name__ == '__main__':
    source = sys.argv[1]
    result = json.loads(Path(source).read_text())
    del result['points'], result['rooms'], result['items']
    with ProcessPoolExecutor(4, initializer=setup, initargs=(source,)) as pool:
        result['cases'] = list(pool.map(measure, range(len(result['cases']))))
    Path(sys.argv[2]).write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    publish(result)
