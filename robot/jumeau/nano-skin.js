// Nano as drawn in the 3D plan (plan-3d-data.js), carried by the bodies of the MuJoCo run, and its two cameras.
// Plan: millimetres, X to the front, Z up. MuJoCo: metres, front along -X. Arm parts are drawn mirrored
// by setPose() in plan-3d.js, so they are here too.
const NANO = (() => {
const RAD = Math.PI / 180, bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
const S = ([x, y, z]) => [-x, -y, z], limb = ([x, y, z]) => [-x, -y, -z];
const under = (map, o) => ([x, y, z]) => map([x - o[0], y - o[1], z - o[2]]);
const BASE = S, S2 = under(S, [0, 0, 723]), S3 = under(S, [-261, 0, 984]);
const BEIGE = [218, 192, 154], TRAY = [196, 186, 170], DARK = [52, 54, 58], RUBBER = [38, 39, 42];

// Body, map to its frame, true when the map mirrors, colour. Null: hidden inside a shell.
function home(name) {
  if (/^(M|K|VX[89])/.test(name)) return null;
  if (name === 'VX1') return ['s3', S3, false, DARK];
  if (name === 'P-V01') return ['s3', S3, false, DARK];
  if (name === 'VX2') return ['wrist', limb, true, DARK];
  if (/^A/.test(name)) return [['upper_arm', 'lower_arm', 'wrist', 'wrist', 'wrist'][name[1] - 1], limb, true, BEIGE];
  if (/^S1/.test(name) || name === 'P1') return ['base', BASE, false, BEIGE];
  if (/^S2/.test(name) || name === 'P4') return ['s2', S2, false, BEIGE];
  if (/^S3/.test(name) || /^P[5-8]$/.test(name)) return ['s3', S3, false, BEIGE];
  return ['base', BASE, false, name === 'tray' || name === 'tray-mounts' ? TRAY : DARK];
}

// Vertices with normals, split where faces meet at more than 40 degrees.
function solid(m, map, mirrored) {
  const raw = new Int16Array(bytes(m.v)), f = new Uint16Array(bytes(m.f)), n = raw.length / 3, p = new Float32Array(raw.length);
  for (let i = 0; i < n; i++) p.set(map([raw[3 * i] / PLAN3D.scale, raw[3 * i + 1] / PLAN3D.scale, raw[3 * i + 2] / PLAN3D.scale]), 3 * i);
  if (mirrored) for (let i = 0; i < f.length; i += 3) [f[i + 1], f[i + 2]] = [f[i + 2], f[i + 1]];
  const T = f.length / 3, face = new Float32Array(T * 3), size = new Float32Array(T), start = new Uint32Array(n + 1);
  for (let t = 0; t < T; t++) {
    const [a, b, c] = [3 * f[3 * t], 3 * f[3 * t + 1], 3 * f[3 * t + 2]];
    const u = [p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2]], v = [p[c] - p[a], p[c + 1] - p[a + 1], p[c + 2] - p[a + 2]];
    const q = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...q) || 1;
    size[t] = l; for (let k = 0; k < 3; k++) { face[3 * t + k] = q[k] / l; start[f[3 * t + k] + 1]++; }
  }
  for (let i = 0; i < n; i++) start[i + 1] += start[i];
  const fill = start.slice(), around = new Uint32Array(f.length); for (let i = 0; i < f.length; i++) around[fill[f[i]]++] = i / 3 | 0;
  const position = new Float32Array(f.length * 3), normal = new Int8Array(f.length * 3);
  for (let i = 0; i < f.length; i++) {
    const t = 3 * (i / 3 | 0), q = [0, 0, 0];
    for (let j = start[f[i]]; j < start[f[i] + 1]; j++) { const o = 3 * around[j]; if (face[t] * face[o] + face[t + 1] * face[o + 1] + face[t + 2] * face[o + 2] > .77) for (let k = 0; k < 3; k++) q[k] += face[o + k] * size[around[j]]; }
    const l = Math.hypot(...q) || 1;
    // 5 per millimetre, the unit of TWIN.
    for (let k = 0; k < 3; k++) { position[3 * i + k] = p[3 * f[i] + k] * 5; normal[3 * i + k] = q[k] / l * 127; }
  }
  return { position, normal };
}
function build() {
  const list = [], add = (m, [body, map, mirrored, tint]) => list.push({ body, tint, label: m.name, camera: /V0?[12]$|VX/.test(m.name), ...solid(m, map, mirrored) });
  for (const m of PLAN3D.meshes) { const h = home(m.name); if (h) add(m, h); }
  // The four corners of the running gear, mirrored as in socle/running_gear.py.
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const m of PLAN3D.corner)
    add(m, ['base', ([x, y, z]) => BASE([sx * (x + 250), sy * y, z]), sx * sy < 0, m.name === 'wheel' ? RUBBER : DARK]);
  const total = list.reduce((s, m) => s + m.position.length, 0), position = new Float32Array(total), normal = new Int8Array(total), colour = new Uint8Array(total), parts = [];
  let at = 0;
  for (const m of list) { position.set(m.position, at); normal.set(m.normal, at); for (let i = 0; i < m.position.length; i++) colour[at + i] = m.tint[i % 3]; parts.push({ name: m.body, label: m.label, camera: m.camera, first: at / 3, count: m.position.length / 3 }); at += m.position.length; }
  return { position, normal, colour, parts };
}

// sensor_clearance.py and gen_capteurs.py: V01 at 135 degrees on the inner arch of S3 (radius 213), lens 8 mm behind the skin,
// looking 45 degrees down. V02 flush with the palm, turned to the grasp point, 123 mm after J5.
const c = Math.cos(45 * RAD), metres = v => v.map(e => e / 1000), lens = PLAN3D.lens, grasp = [123, 0, 0];
const cameras = {
  v01: { body: 's3', eye: metres(S3([-221 * c, 0, 984 + 221 * c])), look: S([c, 0, -c]), fov: [86, 55], near: .02 },
  v02: { body: 'wrist', eye: metres(limb(lens)), look: limb(grasp.map((v, i) => v - lens[i])), fov: [100, 68], near: .002 } };
for (const k of Object.values(cameras)) k.ratio = Math.tan(k.fov[0] / 2 * RAD) / Math.tan(k.fov[1] / 2 * RAD);
return { build, cameras };
})();
