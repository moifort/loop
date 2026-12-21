// Common projection and scan acquisition for exercises 05 and 06.
const DiscoveryLab = ((P, M) => {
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
        if (t > 0 && sq(camera[0] + a * t - x) + sq(b * t - y) + sq(camera[2] + c * t - z) < r * r)
          return null;
      }
      return [a, b, c];
    });
  }
  const key = (x, y, z) =>
    Math.floor(x * 20) + 100 + 200 * (Math.floor(y * 20) + 100 + 200 * Math.floor(z * 20));
  class Mapping {
    constructor(turn = 0, live = null) {
      this.turn = turn;
      this.live = live;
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
      if (v.count === 2) {
        v.time = t;
        if (this.live) {
          v.point = [0, 0, 0, t];
          this.live[layer].push(v.point);
        }
      }
      if (v.point) {
        v.point[0] = mm(v.x / v.count);
        v.point[1] = mm(v.y / v.count);
        v.point[2] = mm(v.z / v.count);
      }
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
  // Exercise 05 checks clearance on a completed survey. Exercise 06 only
  // uses the observations already available at this instant of the first visit.
  function canPan(p, grid) {
    const center = P.grid.idx({ x: p.x + 0.261, y: p.y });
    for (let a = -11; a <= 11; a++)
      for (let b = -11; b <= 11; b++) {
        if (a * a + b * b <= 121 && grid[center + a + b * P.grid.N] !== 1) return false;
      }
    return true;
  }
  class Discovery {
    constructor({ prior = null, inspect = true } = {}) {
      this.prior = prior;
      this.inspect = inspect;
      this.survey = new M.Mission({ survey: true });
      this.cloud = { lidar: [], vision: [], lateral: [], track: [], seconds: Infinity };
      this.map = new Mapping(0, [this.cloud.lidar, this.cloud.vision]);
      this.sides = [-1, 1].map((turn) => new Mapping(turn, [null, this.cloud.lateral]));
      this.scheduled = new Set();
      this.stations = [];
    }
    step() {
      const { survey, map, sides, cloud } = this;
      if (survey.done) return;
      // With 100 ms delay the next delivered scan was captured at the current pose.
      const depth = survey.ticks % 5 === 0 ? survey.frame(56) : null;
      const inspect =
        this.inspect && survey.ticks % 10 === 0 && canPan(survey.est, this.prior?.grid ?? survey.grid);
      const extra = inspect ? sides.map((m) => sideFrame(survey, m.turn)) : null;
      if (extra) {
        this.scheduled.add(survey.ticks / 10);
        this.stations.push({ ...survey.est });
      }
      survey.step();
      if (!survey.sample) return;
      map.add(survey.sample, depth, survey.ticks);
      if (extra) sides.forEach((m, i) => m.add(survey.sample, extra[i], survey.ticks));
      if (survey.ticks % 10 === 1) cloud.track.push([mm(survey.est.x), mm(survey.est.y)]);
    }
  }
  return { Discovery, mm, sq, rad, camera, envelope, poses, key, canPan };
})(Perception, MemoryLab);
