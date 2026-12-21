// Exercise 05. Replay the exact drive and sensors from 04, then score independently.
const fs = require('node:fs'),
  path = require('node:path'),
  vm = require('node:vm'),
  assert = require('node:assert/strict');
const src = (f) => fs.readFileSync(path.join(__dirname, f + '.js'), 'utf8');
const { M, P, ref } = vm.runInThisContext(
  '(()=>{' +
    ['drive-data', 'perception', 'memory', 'memory-data'].map(src).join('\n') +
    '\n return {M:MemoryLab,P:Perception,ref:memoryData}})()',
);
const mm = (v) => Math.round(1000 * v);
const sq = (x) => x * x;
const rad = Math.PI / 180;
const R = Math.SQRT1_2;
const camera = [0.221 * R, 0, 0.984 + 0.221 * R];
// Neutral S, drawn in the simulation's +X convention. Samples at most 10 mm apart.
function envelope(q) {
  const body = [],
    arm = [];
  for (const [z, start, end, sign] of [
    [0.462, -75, 90, -1],
    [0.984, -90, 90, 1],
  ]) {
    for (let a = start; a <= end; a += 2)
      body.push([sign * 0.261 * Math.cos(a * rad), 0, z + 0.261 * Math.sin(a * rad), 0.056]);
  }
  const links = P.links(q);
  for (let i = 1; i < links.length; i++) {
    const a = links[i - 1],
      b = links[i],
      n = Math.ceil(Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) / 0.01);
    for (let k = 0; k <= n; k++)
      arm.push(['x', 'y', 'z'].map((f) => a[f] + (k / n) * (b[f] - a[f])).concat(i === 3 ? 0.04 : 0.024));
  }
  return { body, arm, links };
}
const poses = [
  ['Socle et S', null],
  ['Bras horizontal', [0, 0, 0, 0]],
  ['Bras incliné à 30°', [0, 30 * rad, 0, 0]],
  ['Repli long', [0, -75 * rad, -130 * rad, 15 * rad]],
  ['Repli compact', [0, -65 * rad, -120 * rad, 75 * rad]],
];
// Directions for the registered 56 x 36 depth frames. The optical opening itself
// is clear. Reject pixels that would cross the lower S or the chassis.
// Quarter-turns around J2. The world stays axis-aligned in each virtual camera frame.
function rotate(x, y, turn) {
  if (!turn) return [x, y];
  return [0.261 - y * turn, (x - 0.261) * turn];
}
function sideFrame(m, turn) {
  const shapes = m.shapes.map((s) => {
    const [x, y] = rotate(s.x - m.p.x, s.y - m.p.y, -turn);
    return { ...s, x, y, u: s.v, v: s.u };
  });
  return P.camera(shapes, { x: 0, y: 0 }, null, 56, m.cfg.noise, 5000 + m.ticks + turn);
}
function rays(w, h, turn) {
  const hull = envelope(poses[1][1]).body.filter(([, , z]) => z < 1.04);
  return Array.from({ length: w * h }, (_, i) => {
    const v = (((Math.floor(i / w) + 0.5) * 2) / h - 1) * Math.tan(32.5 * rad),
      a = R * (v - 1),
      b = (((i % w) + 0.5) * 2) / w - 1,
      c = -R * (1 + v);
    const stop = (0.169 - camera[2]) / c;
    const [bx, by] = rotate(camera[0] + a * stop, b * stop, turn);
    if (Math.abs(bx) < 0.325 && Math.abs(by) < 0.135) return null;
    for (const [u, v, z, r] of hull) {
      const [x, y] = rotate(u, v, -turn);
      const t = ((x - camera[0]) * a + y * b + (z - camera[2]) * c) / (a * a + b * b + c * c);
      if (t > 0 && sq(camera[0] + a * t - x) + sq(b * t - y) + sq(camera[2] + c * t - z) < r * r) return null;
    }
    return [a, b, c];
  });
}
const key = (x, y, z) =>
  Math.floor(x * 20) + 100 + 200 * (Math.floor(y * 20) + 100 + 200 * Math.floor(z * 20));
class Mapping {
  constructor(turn = 0) {
    this.turn = turn;
    this.cells = [new Map(), new Map()];
    this.frames = 0;
  }
  put(layer, x, y, z, t) {
    const cells = this.cells[layer],
      k = key(x, y, z);
    let v = cells.get(k);
    if (!v) {
      v = { count: 0, x: 0, y: 0, z: 0 };
      cells.set(k, v);
    }
    if (t === v.last) return;
    v.last = t;
    v.count++;
    v.x += x;
    v.y += y;
    v.z += z;
    if (v.count === 2) v.time = t;
  }
  add(scan, frame, t) {
    const { x, y } = scan.pose;
    if (!this.turn) for (const q of scan.lidar) if (q) this.put(0, x + q.x, y + q.y, 0.153, t);
    if (!frame) return;
    this.frames++;
    this.dirs ??= rays(frame.width, frame.height, this.turn);
    for (let i = 0; i < frame.depth.length; i++) {
      const d = frame.depth[i],
        dir = this.dirs[i];
      if (!d || !dir) continue;
      const z = camera[2] + d * dir[2];
      if (z < 0.03) continue;
      const [u, v] = rotate(camera[0] + d * dir[0], d * dir[1], this.turn);
      this.put(1, x + u, y + v, z, t);
    }
  }
  points(layer) {
    const out = [];
    for (const v of this.cells[layer].values())
      if (v.count >= 2) out.push([mm(v.x / v.count), mm(v.y / v.count), mm(v.z / v.count), v.time]);
    return out.sort((a, b) => a[3] - b[3]);
  }
}
// Only propose a pan if the previously measured C1 grid is clear around J2.
const prior = M.load(JSON.stringify(ref.map));
const scheduled = new Set();
function canPan(p) {
  const center = P.grid.idx({ x: p.x + 0.261, y: p.y });
  for (let a = -12; a <= 12; a++)
    for (let b = -12; b <= 12; b++) {
      if (a * a + b * b <= 121 && prior.grid[center + a + b * P.grid.N] !== 1) return false;
    }
  return true;
}
const survey = new M.Mission({ survey: true }),
  map = new Mapping(),
  sides = [new Mapping(-1), new Mapping(1)],
  track = [];
while (!survey.done) {
  // With 100 ms delay the next delivered scan was captured at the current pose.
  const depth = survey.ticks % 5 === 0 ? survey.frame(56) : null;
  const extra =
    survey.ticks % 10 === 0 && canPan(survey.est) ? sides.map((m) => sideFrame(survey, m.turn)) : null;
  if (extra) scheduled.add(survey.ticks / 10);
  survey.step();
  if (!survey.sample) continue;
  map.add(survey.sample, depth, survey.ticks);
  if (extra) sides.forEach((m, i) => m.add(survey.sample, extra[i], survey.ticks));
  if (survey.ticks % 10 === 1) track.push([mm(survey.est.x), mm(survey.est.y)]);
}
assert(survey.ok && survey.grid.join('') === ref.map.grid);
const lidar = map.points(0),
  vision = map.points(1),
  all = lidar.concat(vision);
console.log('Verified survey', survey.ticks, map.frames, lidar.length, vision.length);
assert(vision.length > 1000 && lidar.every((p) => p[2] === 153));
// Only the scorer below receives the apartment geometry.
const objects = survey.scene.objects,
  shapes = survey.shapes;
function gap(x, y, z, s) {
  const dx = Math.abs(s.x - x),
    dy = Math.abs(s.y - y),
    dz = Math.max(0, z - s.hi, s.lo - z);
  return s.round
    ? Math.hypot(Math.max(0, Math.hypot(dx, dy) - s.u), dz)
    : Math.sqrt(sq(Math.max(0, dx - s.u)) + sq(Math.max(0, dy - s.v)) + sq(dz));
}
function index(points) {
  const cells = new Map();
  for (const [x, y, z] of points) {
    const k = key(x / 1000, y / 1000, z / 1000);
    if (!cells.has(k)) cells.set(k, []);
    cells.get(k).push([x / 1000, y / 1000, z / 1000]);
  }
  return (x, y, z) => {
    const k = key(x, y, z);
    for (let i = -1; i <= 1; i++)
      for (let j = -1; j <= 1; j++)
        for (let n = -1; n <= 1; n++) {
          const a = cells.get(k + i + 200 * j + 40000 * n);
          if (a && a.some(([u, v, w]) => sq(x - u) + sq(y - v) + sq(z - w) <= 0.05 ** 2)) return true;
        }
    return false;
  };
}
const lateral = sides.flatMap((m) => m.points(1)).sort((a, b) => a[3] - b[3]);
const seen = index(lidar),
  fused = index(all),
  expanded = index(all.concat(lateral));
// Sample exposed furniture surfaces at 5 cm spacing, including sides below tops.
// Exclude the underside, walls, floor and surfaces above the lens.
function score() {
  const counts = [0, 0, 0, 0],
    blind = [];
  function check(x, y, z, nx, ny, nz) {
    if (z > camera[2] || shapes.some((b) => gap(x + nx * 0.003, y + ny * 0.003, z + nz * 0.003, b) === 0))
      return;
    counts[0]++;
    const laser = seen(x, y, z);
    if (laser) counts[1]++;
    const base = fused(x, y, z),
      full = expanded(x, y, z);
    if (base) counts[2]++;
    if (full) counts[3]++;
    if (!laser) blind.push([mm(x), mm(y), mm(z), base ? 1 : full ? 2 : 3]);
  }
  function sample(length, fn) {
    const n = Math.ceil(length / 0.05);
    for (let i = 0; i < n; i++) fn((length * (i + 0.5)) / n);
  }
  for (const s of shapes) {
    if (s.mat === 'wall') continue;
    sample(2 * s.u, (i) =>
      sample(2 * s.v, (j) => {
        const x = i - s.u,
          y = j - s.v;
        if (!s.round || x * x + y * y <= s.u * s.u) check(x + s.x, y + s.y, s.hi, 0, 0, 1);
      }),
    );
    sample(s.hi - s.lo, (k) => {
      const z = s.lo + k;
      if (s.round)
        sample(2 * Math.PI * s.u, (a) => {
          const x = Math.cos(a / s.u),
            y = Math.sin(a / s.u);
          check(s.x + x * s.u, s.y + y * s.u, z, x, y, 0);
        });
      else
        for (const sign of [-1, 1]) {
          sample(2 * s.u, (i) => check(s.x + i - s.u, s.y + sign * s.v, z, 0, sign, 0));
          sample(2 * s.v, (j) => check(s.x + sign * s.u, s.y + j - s.v, z, sign, 0, 0));
        }
    });
  }
  return { counts, blind };
}
const coverage = score();
console.log('Surface samples', coverage.counts);
// Associate known furniture footprints for evaluation only. Find the strongest
// height band in the interior, without using the target height.
const measure = (cloud) =>
  ['table', 'bed', 'sofa', 'counter', 'bath', 'washer'].map((kind) => {
    const { x, y, w, d, h } = objects.find((o) => o.kind === kind);
    const region = cloud.filter(
      ([a, b]) => Math.abs(a - x * 1000) < w * 500 && Math.abs(b - y * 1000) < d * 500,
    );
    const inner = region.filter(
      ([a, b]) => Math.abs(a - x * 1000) < w * 500 - 55 && Math.abs(b - y * 1000) < d * 500 - 55,
    );
    const hist = new Map();
    for (const [, , z] of inner) {
      let bin = Math.round(z / 20);
      hist.set(bin, (hist.get(bin) || 0) + 1);
    }
    const peak = [...hist].sort((a, b) => b[1] - a[1])[0];
    const band = peak ? region.filter((p) => Math.abs(p[2] - 20 * peak[0]) < 15) : [];
    const span = (i) => Math.max(...band.map((p) => p[i])) - Math.min(...band.map((p) => p[i]));
    const valid = peak && peak[1] >= 10 && span(0) > 100 && span(1) > 100;
    return {
      kind,
      actual: [mm(w), mm(d), mm(h)],
      observed: valid
        ? [span(0), span(1), band.map((p) => p[2]).sort((a, b) => a - b)[Math.floor(band.length / 2)]]
        : null,
    };
  });
const dims = measure(vision),
  extended = measure(vision.concat(lateral));
console.log(dims, extended, lateral.length);
function audit(run, posture) {
  const e = envelope(poses[posture][1] || poses[1][1]);
  let min = Infinity,
    first = null,
    part;
  const sections = [['S', e.body]];
  if (posture) sections.push(['Bras', e.arm]);
  for (const [i, { p }] of run.trail.entries()) {
    for (const s of shapes) {
      if (Math.abs(p.x - s.x) > s.u + 1.4 || Math.abs(p.y - s.y) > s.v + 0.75) continue;
      for (const [name, pts] of sections)
        for (const [x, y, z, r] of pts) {
          if (z > s.hi + r + Math.max(0, min)) continue;
          const d = gap(p.x + x, p.y + y, z, s) - r;
          if (d < min) min = d;
          if (d <= 0 && !first) {
            first = [i, mm(p.x + x), mm(p.y + y), mm(z)];
            part = name;
          }
        }
    }
  }
  return { posture, first, part, margin: Math.max(0, mm(Math.min(run.minGap, min))) };
}
const routes = [];
for (const destination of ['kitchen', 'bed', 'bath']) {
  const run = M.run({ destination, memory: M.load(JSON.stringify(ref.map)) });
  assert(run.ok);
  const tests = poses.map((_, i) => audit(run, i));
  console.log(destination, tests);
  routes.push({ destination, tests, points: run.trail.map(({ p }) => [mm(p.x), mm(p.y)]) });
}
const explorationTest = audit(survey, 4);
console.log('Exploration', explorationTest);
// Check sampled static envelopes for both lateral views, independently of the depth reconstruction.
function sweepScore() {
  const positions = [survey.scene.start, ...survey.trail.filter((_, i) => i % 10 === 9).map((a) => a.p)];
  const invalid = new Set();
  const { body, arm } = envelope(poses[4][1]);
  for (let deg = -90; deg <= 90; deg += 5) {
    const a = deg * rad,
      ca = Math.cos(a),
      sa = Math.sin(a);
    const pts = body
      .filter((p) => p[2] > 0.984)
      .concat(arm)
      .map(([x, y, z, r]) => [0.261 + (x - 0.261) * ca - y * sa, (x - 0.261) * sa + y * ca, z, r]);
    for (const p of positions) {
      if (invalid.has(p)) continue;
      for (const s of shapes) {
        if (s.hi < 0.928 || Math.abs(p.x - s.x) > s.u + 0.8 || Math.abs(p.y - s.y) > s.v + 0.55) continue;
        if (pts.some(([x, y, z, r]) => gap(p.x + x, p.y + y, z, s) <= r)) {
          invalid.add(p);
          break;
        }
      }
    }
  }
  return [
    positions.length,
    invalid.size,
    scheduled.size,
    positions.filter((p, i) => scheduled.has(i) && invalid.has(p)).length,
  ];
}
const sweep = sweepScore();
console.log('Sweep', sweep);
const model = poses.map(([name, q]) => {
  const { body, links } = envelope(q || poses[1][1]);
  return {
    body: body.map((p) => p.slice(0, 3).map(mm)),
    links: q ? links.map((p) => [mm(p.x), mm(p.y), mm(p.z)]) : [],
  };
});
const data = {
  sweep,
  explorationTest,
  lidar,
  vision,
  lateral,
  extended,
  model,
  track,
  frames: map.frames,
  counts: coverage.counts,
  blind: coverage.blind,
  dims,
  routes,
  poses: poses.map((p) => p[0]),
  seconds: survey.ticks / 10,
};
assert.equal(map.frames, 687);
assert(
  lateral.length > 0 &&
    coverage.counts[1] < coverage.counts[2] &&
    coverage.counts[2] < coverage.counts[3] &&
    coverage.counts[3] < coverage.counts[0],
);
for (let mode = 0; mode < 3; mode++)
  assert(coverage.blind.filter((p) => p[3] > mode).length === coverage.counts[0] - coverage.counts[mode + 1]);
assert(sweep[2] > 0 && sweep[3] === 0 && !explorationTest.first);
assert(extended.filter((d) => d.observed).length > dims.filter((d) => d.observed).length);
assert(lidar.concat(vision, lateral).every((p) => p.every(Number.isFinite) && p[3] <= survey.ticks));
assert(dims[0].observed && Math.abs(dims[0].observed[2] - dims[0].actual[2]) < 10);
assert(routes.every((r) => !r.tests[0].first && r.tests[1].first && r.tests[2].first));
assert(routes.every((r) => r.tests[3].first && !r.tests[4].first));
const file = 'const fusionData = ' + JSON.stringify(data) + ';\n';
if (process.argv.includes('--write')) fs.writeFileSync(path.join(__dirname, 'fusion-data.js'), file);
else assert.ok(src('fusion-data') === file, 'Reference results changed');
