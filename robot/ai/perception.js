// Nano 03. World and robot axes agree at zero yaw. The Mecanum base holds its heading.
// Units are metres and seconds. Positive X points towards V05 (opposite the drawing).
const Perception = (() => {
  const rad = Math.PI / 180,
    hypot = Math.hypot,
    clamp = (x, a, b) => Math.max(a, Math.min(x, b));
  const dist = (a, b) => hypot(a.x - b.x, a.y - b.y);
  const point = (x, y) => ({ x, y });
  const defaults = { lidar: true, count: 6, delay: 100, noise: 5, floor: 0, spacing: 165, yaw: 0 };
  const item = (kind, x, y, w, d, h) => ({ kind, x, y, w, d, h });
  function setup(mode = 'cup') {
    const table = item('table', -1.62, -1.13, 1.08, 1.04, 0.75);
    const washer = item('washer', -1.86, 1.39, 0.76, 0.8, 0.89);
    const chair = item('chair', 0.21, -0.98, 0.44, 0.44, 0.88);
    const toy = item('toy', -0.53, 0.06, 0.22, 0.17, 0.1);
    const post = item('post', 0, 0, 0.05, 0.05, 0.7);
    const shoe = item('shoe', 0, 0, 0.23, 0.12, 0.08);
    const step = item('step', 0, 0, 0.78, 0.26, -0.1);
    const drawer = item('drawer', 0, 0, 0.8, 0.25, 0.6);
    const side = ['post', 'toy', 'shoe', 'drawer', 'step', 'clear'].includes(mode);
    const objects = side
      ? [post, toy, shoe, drawer, step].filter((o) => o.kind === mode)
      : [
          table,
          washer,
          chair,
          toy,
          item('plant', 1.72, 1.68, 0.46, 0.46, 0.48),
          item('drawer', 0.58, 0.89, 0.76, 0.28, 0.6),
        ];
    if (side) for (const o of objects) o.x = o.y = 0;
    return {
      mode,
      objects,
      start: side ? point(0, -1.6) : point(1.47, -1.18),
      goal: side ? point(0, 1.6) : point(-0.46, 1.55),
      cupOffset: 0,
    };
  }
  const colors = {
    wall: [234, 233, 226],
    wood: [196, 155, 108],
    leg: [115, 85, 61],
    metal: [156, 170, 178],
    edge: [89, 102, 111],
    seat: [107, 143, 145],
    toy: [229, 155, 51],
    plant: [69, 116, 85],
    shoe: [80, 83, 115],
    cup: [210, 64, 35],
    target: [27, 139, 203],
    ceramic: [244, 241, 222],
  };
  function stations(scene) {
    const t = scene.objects.find((o) => o.kind === 'table'),
      w = scene.objects.find((o) => o.kind === 'washer');
    if (!t || !w) return {};
    return {
      pick: { x: t.x + 0.36, y: t.y + scene.cupOffset, z: 0.865 },
      drop: { x: w.x + 0.7, y: w.y, z: 0.703 },
      table: point(t.x + 0.97, t.y),
      rack: point(w.x + 1.31, w.y),
    };
  }
  // Geometric primitives are shared by the optical instruments and the independent scorer.
  function geometry(scene) {
    const shapes = [];
    const add = (x, y, w, d, lo, hi, mat, round = false) =>
      shapes.push({ x, y, u: w / 2, v: d / 2, lo, hi, mat, round });
    for (const s of [-1, 1]) {
      add(s * 2.52, 0, 0.04, 5.08, 0, 2.4, 'wall');
      add(0, s * 2.52, 5, 0.04, 0, 2.4, 'wall');
    }
    for (const { kind, x, y, w, d, h } of scene.objects) {
      if (kind === 'table' || kind === 'chair') {
        const chair = kind === 'chair',
          top = chair ? 0.46 : 0.75;
        for (const i of [-1, 1])
          for (const j of [-1, 1])
            add(x + i * (w / 2 - 0.055), y + j * (d / 2 - 0.055), 0.052, 0.052, 0, top, 'leg');
        add(x, y, w, d, top - 0.045, top, chair ? 'seat' : 'wood');
        if (chair) add(x, y + d / 2 - 0.02, w, 0.04, top, h, 'seat');
        else add(x - 0.22, y + 0.18, 0.24, 0.24, top, top + 0.018, 'ceramic', true);
      } else if (kind === 'washer') {
        add(x, y, w, d, 0, h, 'metal');
        add(x + 0.65, y, 0.54, 0.7, 0.082, 0.14, 'edge');
        add(x + 0.65, y, 0.54, 0.7, 0.65, 0.7, 'metal');
        for (const j of [-1, 1]) add(x + 0.65, y + j * 0.34, 0.54, 0.016, 0.7, 0.79, 'edge');
        add(x + 0.7, y, 0.13, 0.13, 0.7, 0.703, 'target');
      } else if (kind === 'drawer') {
        add(x, y, w, d, 0.38, h, 'wood');
        add(x, y + 0.07, w - 0.08, 0.09, 0.43, 0.48, 'leg');
      } else if (kind === 'step') add(x, y, w, d, h, 0, 'edge');
      else add(x, y, w, d, 0, h, kind === 'post' ? 'leg' : kind, kind === 'post' || kind === 'plant');
    }
    return shapes;
  }
  // First intersection of a parametric ray with a finite box or upright cylinder.
  function hit(b, x, y, z, dx, dy, dz, max) {
    const rx = b.x - x,
      ry = b.y - y;
    let a = 0,
      c = max;
    if (dz === 0) {
      if (z < b.lo || z > b.hi) return max;
    } else {
      const t = (b.lo - z) / dz,
        u = (b.hi - z) / dz;
      a = Math.max(0, Math.min(t, u));
      c = Math.min(max, Math.max(t, u));
      if (a > c) return max;
    }
    if (b.round) {
      const k = dx * dx + dy * dy,
        f = rx * dx + ry * dy;
      const det = f * f - k * (rx * rx + ry * ry - b.u * b.u);
      if (det < 0 || k < 1e-14) return max;
      const root = Math.sqrt(det);
      a = Math.max(a, (f - root) / k);
      c = Math.min(c, (f + root) / k);
    } else {
      const l = (rx - b.u) / dx,
        r = (rx + b.u) / dx;
      a = Math.max(a, Math.min(l, r));
      c = Math.min(c, Math.max(l, r));
      if (a > c) return max;
      const t = (ry - b.v) / dy,
        u = (ry + b.v) / dy;
      a = Math.max(a, Math.min(t, u));
      c = Math.min(c, Math.max(t, u));
    }
    return a <= c ? a : max;
  }
  const mask = [
    [0.374, 0.022],
    [0.448, 0.0565],
    [0.372, 0.0615],
  ].map(([x, y]) => Math.atan2(y, x));
  const rays = Array.from({ length: 360 }, (_, i) => {
    const a = i * rad,
      b = Math.abs(Math.PI - a);
    return { dx: Math.cos(a), dy: Math.sin(a), masked: b <= mask[0] || (b >= mask[1] && b <= mask[2]) };
  });
  // Candidate locations. The four-unit version splits its coverage between adjacent sides.
  function mounts(n, spacing = 165, yaw = 0) {
    const sensors = [];
    if (!n) return sensors;
    for (const s of [-1, 1]) {
      if (n > 4) sensors.push([s * 0.325, 0, s === 1 ? 0 : 180]);
      for (const i of [-1, 1])
        sensors.push([
          i * (n === 4 ? 0.31 : spacing / 1000),
          s * 0.135,
          s * (90 - (n === 4 ? 45 + yaw : yaw) * i),
        ]);
      if (n === 8) sensors.push([0, s * 0.135, s * 90]);
    }
    return sensors;
  }
  function random(seed) {
    let n = seed;
    return () => {
      n = (Math.imul(n, 1664525) + 1013904223) >>> 0;
      return n / 2147483648 - 1;
    };
  }
  function scan(shapes, p, config, rng) {
    const lidar = [],
      near = [];
    function trace(x, y, z, dx, dy, dz, range) {
      let t = range;
      for (const b of shapes) t = hit(b, p.x + x, p.y + y, z, dx || 1e-10, dy || 1e-10, dz, t);
      if (t >= range || t < 0.05) return null;
      t += config.noise * 0.001 * rng();
      return point(x + t * dx, y + t * dy);
    }
    if (config.lidar)
      for (const ray of rays) {
        lidar.push(ray.masked ? null : trace(0.26, 0, 0.153, ray.dx, ray.dy, 0, 8));
      }
    for (const [x, y, a] of mounts(config.count, config.spacing, config.yaw)) {
      for (let j = -4; j <= 4; j++) {
        const angle = (a + 5.625 * j) * rad,
          dx = Math.cos(angle),
          dy = Math.sin(angle);
        let best = null,
          range = 0.8;
        for (const pitch of [-12, 0, 12, 22]) {
          const dz = Math.tan(rad * pitch);
          const pt = trace(x, y, 0.069, dx, dy, dz, dz < 0 ? Math.min(range, -0.069 / dz) : range);
          if (pt) {
            best = pt;
            range = hypot(pt.x - x, pt.y - y);
          }
        }
        if (best) near.push({ ...best, sx: x, sy: y });
      }
    }
    return { lidar, near };
  }

  // Registered RGB-D pair. Ray parameter is depth along the optical axis.
  const root = Math.SQRT1_2,
    camX = 0.221 * root,
    camZ = 0.984 + camX;
  function camera(shapes, p, cup, width = 144, noise = 0, seed = 1) {
    const height = Math.round(width * 0.64),
      rgb = new Uint8ClampedArray(width * height * 4);
    const depth = new Float32Array(width * height),
      rng = random(seed);
    const list = shapes.slice();
    if (cup)
      list.push({
        x: cup.x,
        y: cup.y,
        u: 0.04,
        v: 0.04,
        lo: cup.z - 0.115,
        hi: cup.z,
        mat: 'cup',
        round: true,
      });
    const ox = p.x + camX,
      oy = p.y;
    for (let j = 0, k = 0; j < height; j++) {
      const v = ((2 * (j + 0.5)) / height - 1) * Math.tan(32.5 * rad);
      const dx = root * (v - 1),
        dz = -root * (1 + v);
      for (let i = 0; i < width; i++, k++) {
        const dy = (2 * (i + 0.5)) / width - 1;
        let t = -camZ / dz,
          best;
        for (const b of list) {
          const d = hit(b, ox, oy, camZ, dx, dy, dz, t);
          if (d < t) {
            t = d;
            best = b;
          }
        }
        const x = ox + t * dx,
          y = oy + t * dy,
          z = camZ + t * dz;
        const top = best && Math.abs(z - best.hi) < 1e-5;
        let col = best ? colors[best.mat] : [221, 220, 211];
        let f = best ? (top ? 1 : best.round ? 0.76 + (0.16 * (x - best.x)) / best.u : 0.8) : 1;
        if (
          !best &&
          (Math.abs(x * 2 - Math.round(x * 2)) < 0.009 || Math.abs(y * 2 - Math.round(y * 2)) < 0.009)
        )
          f = 0.85;
        if (best?.mat === 'wood') f += 0.025 * Math.cos(234 * y + Math.sin(7 * x));
        if (best?.mat === 'cup' && top && hypot(x - cup.x, y - cup.y) < 0.031) f = 0.68;
        for (let l = 0; l < 3; l++) rgb[4 * k + l] = col[l] * f;
        rgb[4 * k + 3] = 255;
        if (t >= 0.1 && t <= 5) depth[k] = t + rng() * noise * 0.001;
      }
    }
    return { rgb, depth, width, height };
  }
  // No object ID or ground-truth position is passed to the detector.
  function observe(frame) {
    const { width: w, height: h, rgb, depth } = frame;
    const red = [],
      blue = [],
      cloud = [];
    for (let k = 0; k < depth.length; k++) {
      const d = depth[k];
      if (!d) continue;
      const u = (2 * ((k % w) + 0.5)) / w - 1,
        v = ((2 * (Math.floor(k / w) + 0.5)) / h - 1) * Math.tan(32.5 * rad);
      const x = camX + d * root * (v - 1),
        y = d * u,
        z = camZ - d * root * (1 + v);
      const r = rgb[4 * k],
        g = rgb[4 * k + 1],
        b = rgb[4 * k + 2];
      if (r > 2.6 * g && g > b) red.push({ x, y, z });
      if (b > 3 * r && b > 1.3 * g) blue.push({ x, y, z });
      if (!(r > 2.6 * g && g > b) && k % 3 === 0 && d <= 3 && z > 0.2 && z < 1.6 && x < -0.32)
        cloud.push({ x, y });
    }
    function center(pts) {
      if (pts.length < 9) return null;
      const z = Math.max(...pts.map((p) => p.z));
      const top = pts.filter((p) => p.z > z - 0.012);
      if (top.length < 5) return null;
      const mean = (k) => top.reduce((v, p) => v + p[k], 0) / top.length;
      return { x: mean('x'), y: mean('y'), z: mean('z') };
    }
    return { cup: center(red), rack: center(blue), cloud };
  }

  // Closed-form IK from reach.py. Forward kinematics are used to score the grasp.
  function arm(target) {
    const { x, y, z } = target,
      pitch = 44 * rad,
      pan = Math.atan2(-y, 0.261 - x);
    const r = hypot(0.261 - x, y) - 0.261 - 0.145 * Math.cos(pitch),
      h = 1.245 - z - 0.145 * Math.sin(pitch);
    const c = (r * r + h * h - 0.38 ** 2 - 0.34 ** 2) / (2 * 0.38 * 0.34);
    if (Math.abs(c) > 1) return null;
    const e = -Math.acos(c),
      a = Math.atan2(h, r) - Math.atan2(0.34 * Math.sin(e), 0.38 + 0.34 * c);
    const q = [pan, a, e, pitch - a - e];
    return q.every((v, i) => v >= [-110, -80, -140, -95][i] * rad && v <= [110, 120, 50, 95][i] * rad)
      ? q
      : null;
  }
  function links(q) {
    const [pan, a, e, w] = q;
    let r = 0.261,
      z = 1.245;
    return [
      [0, 0],
      [0.38, a],
      [0.34, a + e],
      [0.145, a + e + w],
    ].map(([len, t]) => {
      r += len * Math.cos(t);
      z -= len * Math.sin(t);
      return { x: 0.261 - r * Math.cos(pan), y: -r * Math.sin(pan), z };
    });
  }
  // Register scans against straight surfaces learned at startup, in odometry coordinates.
  function landmarks(scan, p, key) {
    const bins = new Map();
    for (const q of scan)
      if (q) {
        const x = p[key] + q[key],
          i = Math.round(25 * x);
        if (!bins.has(i)) bins.set(i, []);
        bins.get(i).push(x);
      }
    const planes = [...bins.values()]
      .filter((v) => v.length >= 14)
      .map((v) => v.reduce((a, b) => a + b) / v.length);
    return planes.sort((a, b) => a - b).filter((_, i) => !i || i === planes.length - 1);
  }
  function correction(scan, p, key, planes) {
    const offsets = [];
    for (const a of planes)
      for (const pt of scan)
        if (pt) {
          const err = a - p[key] - pt[key];
          if (Math.abs(err) < 0.065) offsets.push(err);
        }
    if (offsets.length < 12) return 0;
    offsets.sort((a, b) => a - b);
    return 0.75 * offsets[Math.floor(offsets.length / 2)];
  }
  // 5 cm grid, unknown space traversable. Inflate by the fixed-heading footprint.
  const N = 121,
    idx = (p) => Math.round(p.x * 20) + 60 + N * (Math.round(p.y * 20) + 60);
  const pos = (i) => point(((i % N) - 60) / 20, (Math.floor(i / N) - 60) / 20);
  function route(map, start, goal) {
    const cells = new Uint8Array(N * N);
    for (const q of map.values()) {
      const c = idx(q);
      for (let j = c - 4 * N; j <= c + 4 * N; j += N) cells.fill(1, j - 7, j + 8);
    }
    const from = idx(start),
      to = idx(goal);
    if (cells[to]) return [];
    const queue = [from],
      scores = new Float32Array(N * N).fill(Infinity);
    const prev = new Int32Array(N * N).fill(-1),
      rank = new Float32Array(N * N);
    scores[from] = 0;
    const offsets = [1, -1, N, -N, N - 1, N + 1, 1 - N, -1 - N];
    while (queue.length) {
      queue.sort((a, b) => rank[b] - rank[a]);
      const i = queue.pop();
      if (i === to) {
        const path = [goal];
        for (let j = prev[i]; j !== from && j >= 0; j = prev[j]) path.unshift(pos(j));
        const short = [];
        let anchor = start;
        for (let j = 0; j < path.length; j++) {
          const end = path[j],
            n = Math.ceil(dist(anchor, end) * 100);
          for (let k = 1; k < n; k++) {
            if (
              j > 0 &&
              cells[
                idx(point(anchor.x + ((end.x - anchor.x) * k) / n, anchor.y + ((end.y - anchor.y) * k) / n))
              ] === 1
            ) {
              short.push(path[j - 1]);
              anchor = path[j - 1];
              break;
            }
          }
        }
        return [...short, goal];
      }
      cells[i] = 2;
      if (i % N < 1 || i % N >= N - 1 || i < N || i >= N * (N - 1)) continue;
      for (const d of offsets) {
        const j = i + d,
          diag = Math.abs(d) > 1 && Math.abs(d) !== N;
        if (cells[j]) continue;
        if (diag && (cells[i + Math.sign(d) * N] === 1 || cells[j - Math.sign(d) * N] === 1)) continue;
        const g = scores[i] + (diag ? Math.SQRT2 : 1);
        if (g >= scores[j] - 1e-5) continue;
        if (prev[j] === -1) queue.push(j);
        prev[j] = i;
        scores[j] = g;
        rank[j] = g + 20 * dist(pos(j), goal);
      }
    }
    return [];
  }
  function gap(p, shapes) {
    let min = Infinity;
    for (const b of shapes) {
      const x = Math.abs(p.x - b.x) - 0.325,
        y = Math.abs(p.y - b.y) - 0.135;
      const d = b.round
        ? hypot(Math.max(0, x), Math.max(0, y)) - b.u
        : hypot(Math.max(0, x - b.u), Math.max(0, y - b.v));
      min = Math.min(min, d);
    }
    return min;
  }
  const carry = { x: -0.455, y: -0.18, z: 1.04 };
  class Twin {
    constructor(scene = setup(), config = {}) {
      this.scene = scene;
      this.cfg = { ...defaults, ...config };
      this.rng = random(42);
      this.p = { ...scene.start };
      this.est = { ...this.p };
      this.odom = point(0, 0);
      this.vel = point(0, 0);
      this.omega = [0, 0];
      this.ticks = 0;
      this.trail = [];
      this.minGap = Infinity;
      this.done = false;
      this.held = false;
      this.q = arm(carry);
      this.phase = scene.mode === 'cup' ? 'table' : 'goal';
      this.refresh();
    }
    refresh() {
      this.shapes = geometry(this.scene);
      this.stops = stations(this.scene);
      if (!this.held && this.phase !== 'rack') this.cup = this.stops.pick;
      this.goal = this.stops[this.phase] || this.scene.goal;
      this.map = new Map();
      this.queue = [];
      this.path = [];
      this.planes ??= null;
      this.sample = null;
      this.blocked = 0;
      this.sense();
    }
    // Inject a physical obstacle ahead without updating the planner's map.
    surprise() {
      if (this.done || this.motion || !this.path.length) return false;
      let start = this.est,
        remaining = 0.92;
      for (const end of this.path) {
        const d = dist(start, end);
        if (d > remaining) {
          const x = start.x + ((end.x - start.x) * remaining) / d,
            y = start.y + ((end.y - start.y) * remaining) / d;
          if (
            dist({ x, y }, this.p) < 0.6 ||
            dist({ x, y }, this.goal) < 0.55 ||
            gap({ x, y }, this.shapes) < 0.035
          )
            return false;
          this.scene.objects.push(item('post', x, y, 0.05, 0.05, 0.7));
          this.shapes = geometry(this.scene);
          return true;
        }
        remaining -= d;
        start = end;
      }
      return false;
    }
    frame(width) {
      return camera(this.shapes, this.p, this.cup, width, this.cfg.noise, this.ticks + 1);
    }
    sense() {
      const measurement = scan(this.shapes, this.p, this.cfg, this.rng);
      const cloud = this.ticks % 5 === 0 ? observe(this.frame(56)).cloud : [];
      this.queue.push({ ...measurement, cloud, odom: { ...this.odom }, origin: { ...this.p } });
      if (this.queue.length <= this.cfg.delay / 100) return;
      const s = (this.sample = this.queue.shift());
      const p = point(this.est.x + s.odom.x - this.odom.x, this.est.y + s.odom.y - this.odom.y);
      if (!this.planes) this.planes = { x: landmarks(s.lidar, p, 'x'), y: landmarks(s.lidar, p, 'y') };
      for (const key of ['x', 'y']) {
        const delta = correction(s.lidar, p, key, this.planes[key]);
        p[key] += delta;
        this.est[key] += delta;
      }
      s.pose = p;
      for (const q of [...s.lidar, ...s.near, ...s.cloud])
        if (q) {
          const v = point(p.x + q.x, p.y + q.y);
          if (Math.max(Math.abs(v.x), Math.abs(v.y)) < 2.55) this.map.set(idx(v), v);
        }
      if (!this.motion && (this.ticks % 3 === 0 || !this.path.length))
        this.path = route(this.map, this.est, this.goal);
    }
    stop(reason, ok = false) {
      this.done = true;
      this.reason = reason;
      this.ok = ok;
    }
    // Two symmetric wheel pairs reduce drive.js to translation at constant yaw.
    drive(u, v) {
      const { mass, dt, inertia, limit, stall, speed, steps, command } = driveData;
      const [mu, k] = driveData.floors[this.cfg.floor],
        cap = (mu * mass * 9.81) / 4 / Math.SQRT2;
      const R = 0.048,
        scale = Math.max(R, (Math.abs(u) + Math.abs(v)) / command);
      for (let n = 0; n < steps * 2; n++) {
        let fx = 0,
          fy = 0;
        for (let i = 0; i < 2; i++) {
          const s = i * 2 - 1,
            w = this.omega[i],
            ratio = w / speed;
          const f = clamp(0.5 * k * (R * w - this.vel.x - s * this.vel.y), -cap, cap);
          const t = clamp(
            clamp(0.12 * ((u + s * v) / scale - w), -limit, limit),
            -Math.max(0, stall * (1 + ratio)),
            Math.max(0, stall * (1 - ratio)),
          );
          this.omega[i] += (dt * (t - R * f)) / inertia;
          fx += 2 * f;
          fy += 2 * s * f;
        }
        const dx = R * (this.omega[0] + this.omega[1]) * 0.5 * dt,
          dy = R * (this.omega[1] - this.omega[0]) * 0.5 * dt;
        this.vel.x += (dt * (fx - 2 * this.vel.x)) / mass;
        this.vel.y += (dt * (fy - 2 * this.vel.y)) / mass;
        this.p.x += dt * this.vel.x;
        this.p.y += dt * this.vel.y;
        this.est.x += dx;
        this.est.y += dy;
        this.odom.x += dx;
        this.odom.y += dy;
        const g = gap(this.p, this.shapes);
        this.minGap = Math.max(0, Math.min(g, this.minGap));
        if (g <= 0) {
          this.stop(this.scene.mode === 'step' ? 'Bord franchi' : 'Contact avec un obstacle');
          break;
        }
      }
    }
    tip() {
      const t = links(this.q).at(-1);
      return { x: t.x + this.p.x, y: t.y + this.p.y, z: t.z };
    }
    follow() {
      const t = this.tip();
      this.cup = { x: t.x, y: t.y, z: t.z + 0.045 };
    }
    gesture() {
      const m = this.motion;
      if (m.wait-- > 0) return;
      if (!m.actions) {
        const picking = this.phase === 'table',
          obs = observe(m.frame);
        const t = picking ? obs.cup : obs.rack;
        if (!t) return this.stop(picking ? 'Tasse hors de vue' : 'Repère du panier hors de vue');
        const above = { ...t, z: 1.005 },
          contact = { ...t, z: t.z + (picking ? -0.045 : 0.072) };
        m.actions = [
          [above, 'approach'],
          [contact, picking ? 'pick' : 'place'],
          [above, 'lift'],
          [carry, 'fold'],
        ];
      }
      const [target, action] = m.actions[0],
        q = arm(target);
      if (!q) return this.stop('Cible hors de portée');
      if (!m.start) {
        m.start = this.q;
        m.i = 0;
      }
      const u = ++m.i / 10,
        f = u * u * (3 - 2 * u);
      this.q = q.map((a, i) => m.start[i] + f * (a - m.start[i]));
      if (this.held) this.follow();
      if (u < 1) return;
      if (action === 'pick') {
        const t = this.tip();
        this.pickError = hypot(dist(t, this.cup), t.z + 0.045 - this.cup.z);
        if (this.pickError > 0.018) return this.stop('Prise manquée');
        this.held = true;
        this.follow();
      }
      if (action === 'place') {
        const target = this.stops.drop;
        this.dropError = dist(this.cup, target);
        if (this.dropError > 0.05 || Math.abs(this.cup.z - 0.115 - target.z) > 0.02)
          return this.stop('Hors du panier');
        this.cup.z = target.z + 0.115;
        this.held = false;
      }
      m.actions.shift();
      m.start = null;
      if (!m.actions.length) {
        this.motion = null;
        if (this.phase === 'rack') return this.stop('Tasse déposée', true);
        this.phase = 'rack';
        this.goal = this.stops.rack;
        this.path = [];
      }
    }
    step() {
      if (this.done) return;
      if (++this.ticks > 900) return this.stop('Temps écoulé');
      this.sense();
      if (this.motion) {
        this.gesture();
        return;
      }
      if (!this.path.length && this.sample) {
        if (++this.blocked >= 12) return this.stop('Passage bloqué');
      } else this.blocked = 0;
      while (this.path.length > 1 && dist(this.est, this.path[0]) < 0.045) this.path.shift();
      const next = this.path[0] || this.est;
      this.drive(2 * (next.x - this.est.x), 2 * (next.y - this.est.y));
      if (this.held) this.follow();
      this.trail.push({ p: { ...this.p }, est: { ...this.est } });
      if (this.done) return;
      if (dist(this.est, this.goal) < 0.01 && Math.max(...this.omega.map(Math.abs)) < 0.2) {
        if (this.phase === 'goal') {
          const ok = dist(this.p, this.goal) <= 0.05;
          return this.stop(ok ? 'Arrivée' : 'Arrêt hors tolérance', ok);
        }
        this.motion = { wait: this.cfg.delay / 100, frame: this.frame(240) };
      }
    }
  }
  const trials = ['post', 'shoe', 'toy', 'drawer', 'step'];
  function run(scene, config) {
    const sim = new Twin(scene, config);
    while (!sim.done) sim.step();
    return sim;
  }
  return {
    Twin,
    setup,
    stations,
    geometry,
    arm,
    links,
    scan,
    camera,
    observe,
    route,
    dist,
    gap,
    defaults,
    mounts,
    rays,
    trials,
    run,
  };
})();
