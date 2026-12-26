"""the charging station, from its CAD solids to ../station.bin. usage: python station.py <solides.npz> ../station.bin
file: uint32 length of the JSON, the JSON (padded to 4 bytes), then for each part its vertices (3 uint16 + 1 pad), normals (3 int8 + 1 pad) and indices (uint16)"""
import sys, json, numpy as np, trimesh
D = np.load(sys.argv[1]); parts, data, o = [], [], 0
def add(b):
    global o
    b += b'\0' * (-len(b) % 4); data.append(b); p = o; o += len(b); return p
for n, c in dict(plaque='#d9dbe0', semelle='#3a3f47', bobine_emettrice='#ff5a1f', boitier_fond='#d9dbe0', boitier_capot='#d9dbe0', cable_plaque='#c4c8ce', pieds='#3a3f47', repere='#9aa1ab').items():
    m = trimesh.Trimesh(D[n + '|v'], D[n + '|f'])
    if n == 'cable_plaque': m = trimesh.util.concatenate([b for b in m.split(only_watertight=False) if np.ptp(b.vertices[:, 0]) > 200])      # only the sleeve shows
    if n in ('bobine_emettrice', 'repere'): z = 3.35 if n[0] == 'b' else 9.25; m.update_faces((m.vertices[m.faces][:, :, 2] > z).all(1)); m.remove_unreferenced_vertices()      # only the windings, only the squares of the tag
    m = trimesh.graph.smooth_shade(m, angle=np.radians(32)); v = m.vertices; lo, s = v.min(0), float(np.ptp(v, axis=0).max())
    q = np.zeros((len(v), 4), np.uint16); q[:, :3] = np.round((v - lo) / s * 65535); k = np.zeros((len(v), 4), np.int8); k[:, :3] = np.round(m.vertex_normals * 127)
    parts.append(dict(n=n, c=c, o=lo.round(3).tolist(), s=round(s, 4), nv=len(v), ni=len(m.faces) * 3, v=add(q.tobytes()), k=add(k.tobytes()), i=add(m.faces.astype(np.uint16).tobytes()))); print(n, len(v), len(m.faces), v.min(0).round(), v.max(0).round())
j = json.dumps(parts, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(sys.argv[2], 'wb').write(np.uint32(len(j)).tobytes() + j + b''.join(data))
