// V05, RPLIDAR C1: one turn of the beam against the triangles of the room, at 153 mm from the floor.
// Datasheet: 5,000 points a second at 10 turns a second, 0.05 to 12 m, within 30 mm. Place: V05 in nano-bom.html.
const LIDAR = (() => {
const RAYS = 500, NEAR = .05, FAR = 12, ERROR = .03, HEIGHT = .153, AT = [.26, 0], TINT = '#b93815';
const kept = new Map();

// Where a run of triangles crosses the height of the beam: segments x1, y1, x2, y2.
function slice(count, vertex, m, height) {
  const out = [];
  for (let i = 0; i < count; i += 3) {
    const p = [vertex(i), vertex(i + 1), vertex(i + 2)].map(([x, y, z]) => m ? [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]] : [x, y, z]);
    const cut = [];
    for (let k = 0; k < 3; k++) { const a = p[k], b = p[(k + 1) % 3], u = a[2] - height, v = b[2] - height; if ((u < 0) !== (v < 0)) { const t = u / (u - v); cut.push(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])); } }
    if (cut.length === 4) out.push(...cut);
  }
  return out;
}
function nearest(x, y, dx, dy, segments, best) {
  for (let i = 0; i < segments.length; i += 4) {
    const ex = segments[i + 2] - segments[i], ey = segments[i + 3] - segments[i + 1], fx = segments[i] - x, fy = segments[i + 1] - y, d = dx * ey - dy * ex;
    if (Math.abs(d) < 1e-12) continue;
    const t = (fx * ey - fy * ex) / d, s = (fx * dy - fy * dx) / d;
    if (t > 0 && t < best && s >= 0 && s <= 1) best = t;
  }
  return best;
}
// Rays that Nano's own frame stops. Angles from the front, in the frame of the base (front along -X).
let blocked;
const ray = i => { const a = i * 2 * Math.PI / RAYS; return [-Math.cos(a), -Math.sin(a)]; };
const mask = own => { blocked = Array.from({ length: RAYS }, (_, i) => nearest(...AT, ...ray(i), own, .7) < .7); };
// The same turn always gives the same error.
const noise = (i, x, y) => { const v = Math.sin(i * 12.9898 + x * 781.233 + y * 397.17) * 43758.5453; return (v - Math.floor(v)) * 2 - 1; };

function scan(base, bodies) {
  const walls = [];
  for (const b of bodies) {
    let k = kept.get(b.key);
    if (!k || k.m !== b.matrix) kept.set(b.key, k = { m: b.matrix, s: slice(b.count, b.vertex, b.matrix, HEIGHT) });
    if (k.s.length) walls.push(k.s);
  }
  const all = walls.flat(), x = base[0] * AT[0] + base[4] * AT[1] + base[12], y = base[1] * AT[0] + base[5] * AT[1] + base[13], echoes = [];
  let silent = 0;
  for (let i = 0; i < RAYS; i++) {
    if (blocked[i]) continue;
    const [u, v] = ray(i), dx = base[0] * u + base[4] * v, dy = base[1] * u + base[5] * v, d = nearest(x, y, dx, dy, all, FAR);
    if (d >= FAR || d < NEAR) { silent++; continue; }
    const r = d + ERROR * noise(i, x, y);
    // Front and left of Nano, then the place in the room.
    echoes.push({ i, d, r, front: -r * u, left: -r * v, x: x + r * dx, y: y + r * dy });
  }
  return { echoes, silent, masked: blocked.filter(Boolean).length };
}

// The scan as the sensor gives it: Nano in the middle, its front at the top.
function plot(g, w, h, s, detail) {
  const px = detail ? Math.max(1, w / 800) : Math.max(1, w / 400), far = s.echoes.reduce((m, e) => Math.max(m, Math.abs(e.front), Math.abs(e.left) * h / w), 1);
  const half = Math.ceil(far * 1.06 * 2) / 2, k = h / 2 / half, X = w / 2, Y = h / 2;
  g.fillStyle = '#fbfaf8'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#dcd9d4';
  for (let i = 0; i < RAYS; i++) if (blocked[i]) { const a = -Math.PI / 2 - i * 2 * Math.PI / RAYS, b = Math.PI / RAYS; g.beginPath(); g.moveTo(X, Y); g.arc(X, Y, w, a - b, a + b); g.fill(); }
  g.strokeStyle = '#d9d6d0'; g.fillStyle = '#6b6b6b'; g.lineWidth = px; g.font = `${12 * px}px system-ui`;
  for (let r = 1; r * k < Math.hypot(X, Y); r++) { g.beginPath(); g.arc(X, Y, r * k, 0, 7); g.stroke(); if (detail && r * k < X - 30 * px) g.fillText(`${r} m`, X + r * k + 4 * px, Y - 5 * px); }
  g.strokeStyle = '#efc4b3'; g.lineWidth = .6 * px; g.beginPath(); for (const e of s.echoes) { g.moveTo(X, Y); g.lineTo(X - e.left * k, Y - e.front * k); } if (detail) g.stroke();
  // Outline of the base: 650 × 270 mm, the sensor 260 mm behind its middle.
  g.strokeStyle = '#171717'; g.lineWidth = 1.5 * px; g.beginPath(); g.roundRect(X - .135 * k, Y - (.26 + .325) * k, .27 * k, .65 * k, .04 * k); g.stroke();
  g.fillStyle = '#171717'; g.beginPath(); g.arc(X, Y, 3 * px, 0, 7); g.fill();
  g.fillStyle = TINT; for (const e of s.echoes) { g.beginPath(); g.arc(X - e.left * k, Y - e.front * k, (detail ? 2.4 : 1.6) * px, 0, 7); g.fill(); }
  if (detail) {
    const f = (v, d = 0) => v.toLocaleString('fr-FR', { minimumFractionDigits: d, maximumFractionDigits: d });
    g.fillStyle = '#171717'; g.font = `600 ${13 * px}px system-ui`; g.fillText('Avant de Nano ↑', 14 * px, 24 * px);
    g.font = `${13 * px}px system-ui`; g.fillText(`${s.echoes.length} échos sur ${RAYS} · ${f(s.masked * 360 / RAYS, 1)}° masqués par Nano · ${s.silent} sans retour`, 14 * px, h - 14 * px);
  }
}
return { slice, mask, scan, plot, HEIGHT };
})();
