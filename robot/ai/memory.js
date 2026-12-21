// Exercise 04. A fixed heading and a common start frame are shared across visits.
const MemoryLab = ((P) => {
  const { N, idx, pos } = P.grid,
    size = N * N,
    { dist } = P;
  const destinations = {
    kitchen: { x: 2.42, y: -2.63, name: 'Cuisine' },
    bed: { x: -1.43, y: -2.13, name: 'Chambre' },
    bath: { x: 1.55, y: 1.98, name: 'Salle de bains' },
  };
  const variations = {
    still: 'Appartement initial',
    chair: 'Chaise déplacée',
    closed: 'Porte de cuisine fermée',
    people: 'Deux piétons',
    mixed: 'Chaise et piétons',
  };
  function world(destination, variation) {
    const s = P.setup('home', { people: ['people', 'mixed'].includes(variation) });

    s.goal = { ...destinations[destination] };
    if (['chair', 'mixed'].includes(variation))
      Object.assign(
        s.objects.find((o) => o.kind === 'chair'),
        { x: 0.18, y: -0.21 },
      );
    if (variation === 'closed')
      s.objects.push({ kind: 'partition', x: 2.3, y: -0.66, w: 0.9, d: 0.09, h: 2.1 });
    return s;
  }
  const point = (x, y) => ({ x, y });
  const neighborhood = Array.from({ length: 25 }, (_, i) => (i % 5) - 2 + N * (Math.floor(i / 5) - 2));
  const steps = [1, -1, N, -N, N - 1, N + 1, 1 - N, -1 - N];
  function inflate(blocked, key) {
    for (let i = key - 3 * N; i <= key + 3 * N; i += N) blocked.fill(1, i - 7, i + 8);
  }
  const inside = (i) => i % N > 6 && i % N < N - 7 && i > 6 * N && i < size - 6 * N;
  // Flood reachable cells on measured floor only.
  function flood(start, blocked, floor, target) {
    const queue = new Int32Array(size),
      parent = new Int32Array(size).fill(-1);
    let len = 1;
    queue[0] = start;
    parent[start] = start;
    for (let n = 0; n < len; n++) {
      const i = queue[n];
      if (i === target) break;
      for (const d of steps) {
        const j = i + d;
        if (!inside(j) || blocked[j] || parent[j] !== -1 || (floor && !floor[j])) continue;
        if (
          Math.abs(d) !== 1 &&
          Math.abs(d) !== N &&
          (blocked[i + Math.sign(d) * N] || blocked[j - Math.sign(d) * N])
        )
          continue;
        queue[len++] = j;
        parent[j] = i;
      }
    }
    return { queue: queue.subarray(0, len), parent };
  }
  function pathTo(parent, blocked, floor, start, goal) {
    const from = idx(start),
      to = idx(goal);
    if (parent[to] < 0) return [];
    const chain = [goal];
    for (let i = to; i !== from && parent[i] !== from; i = parent[i]) chain.unshift(pos(parent[i]));
    const out = [];
    let anchor = start;
    for (let j = 1; j < chain.length; j++) {
      const end = chain[j],
        n = Math.ceil(dist(anchor, end) * 60);
      for (let k = 1; k < n; k++) {
        const key = idx(
          point(anchor.x + ((end.x - anchor.x) * k) / n, anchor.y + ((end.y - anchor.y) * k) / n),
        );
        if (blocked[key] || (floor && !floor[key])) {
          anchor = chain[j - 1];
          out.push(anchor);
          break;
        }
      }
    }
    return [...out, goal];
  }
  // Estimate information gain from unknown cells along 32 virtual sight lines.
  const beams = Array.from({ length: 32 }, (_, i) => {
    const a = (2 * Math.PI * i) / 32;
    return Array.from(
      { length: 44 },
      (_, j) => Math.round((j + 1) * Math.cos(a)) + N * Math.round((j + 1) * Math.sin(a)),
    );
  });
  function frontier(queue, grid, start, visited) {
    let best = null,
      score = 0;
    for (const i of queue) {
      if ((i % N) % 4 || Math.floor(i / N) % 4) continue;
      const p = pos(i);
      if (dist(start, p) < 0.36 || visited.some((q) => dist(q, p) < 0.58)) continue;
      let unseen = 0;
      for (const beam of beams)
        for (const d of beam) {
          const j = i + 5 + d;
          if (!inside(j) || grid[j] === 2) break;
          if (!grid[j]) unseen++;
        }
      const value = unseen / (1 + 1.6 * dist(start, p));
      if (unseen > 135 && value > score) {
        best = p;
        score = value;
      }
    }
    return best;
  }
  // No floor-plan geometry is serialized. 0 unknown, 1 observed free, 2 C1 return.
  function save(m) {
    if (!m.survey || !m.ok) throw Error('Exploration incomplète');
    return JSON.stringify({
      v: 1,
      grid: Array.from(m.grid).join(''),
      planes: m.planes,
      visits: m.visits,
      seconds: m.ticks / 10,
      length: m.length,
    });
  }
  function load(json) {
    const d = JSON.parse(json);
    if (
      d.v !== 1 ||
      typeof d.grid !== 'string' ||
      d.grid.length !== size ||
      /[^012]/.test(d.grid) ||
      !['x', 'y'].every((k) => Array.isArray(d.planes[k]) && d.planes[k].every(Number.isFinite)) ||
      !Array.isArray(d.visits) ||
      !d.visits.every((p) => Number.isFinite(p.x) && Number.isFinite(p.y)) ||
      !Number.isFinite(d.seconds) ||
      !Number.isFinite(d.length)
    )
      throw Error('Carte incompatible');
    return { ...d, grid: Uint8Array.from(d.grid, Number) };
  }
  class Mission extends P.Twin {
    constructor({
      survey = false,
      destination = 'kitchen',
      variation = 'still',
      memory = null,
      floor = 0,
    } = {}) {
      super(world(destination, survey ? 'still' : variation), { floor, delay: 100 });
      this.survey = survey;
      this.destination = destination;
      this.variation = variation;
      this.memory = survey ? null : memory;
      this.grid = memory && !survey ? memory.grid.slice() : new Uint8Array(size);
      this.planes = this.memory ? structuredClone(memory.planes) : { x: [], y: [] };
      this.targets = [];
      this.history = [];
      this.yieldUntil = 0;
      this.extra = new Map();
      this.tried = [];
      this.visits = [{ ...this.est }];
      this.length = 0;
      this.goal = survey ? null : this.goal;
      this.returning = false;
      this.scanHits = new Set();
      this.changed = new Set();
    }
    register(s, p) {
      // Match long horizontal and vertical returns rather than isolated points.
      for (const axis of ['x', 'y']) {
        const other = axis === 'x' ? 'y' : 'x',
          planes = this.planes[axis],
          matches = [],
          newPlanes = [];
        for (let i = 0; i < s.lidar.length;) {
          const q = s.lidar[i++];
          if (!q) continue;
          let n = 1,
            sum = q[axis],
            end = q;
          while (i < s.lidar.length) {
            const r = s.lidar[i];
            if (!r || Math.abs(r[axis] - q[axis]) > 0.012 || Math.abs(r[other] - end[other]) > 0.18) break;
            sum += r[axis];
            end = r;
            n++;
            i++;
          }
          if (n < 7 || Math.abs(end[other] - q[other]) < 0.21) continue;
          const v = p[axis] + sum / n;
          const ref = planes.find((a) => Math.abs(a - v) < 0.032);
          if (ref !== undefined) matches.push(ref - v);
          else newPlanes.push(v);
        }
        matches.sort((a, b) => a - b);
        const delta = matches.length ? 0.65 * matches[Math.floor(matches.length / 2)] : 0;
        this.est[axis] += delta;
        p[axis] += delta;
        for (const v of newPlanes)
          if (!planes.some((a) => Math.abs(a - v - delta) < 0.05)) planes.push(v + delta);
      }
    }
    integrate(s, p) {
      // Carve rays up to the hit, leaving the endpoint occupied. A new ray
      // through an old occupied cell clears it in the working copy only.
      const offset = P.scanner(this.cfg).x,
        ox = p.x + offset,
        oy = p.y;
      const hits = this.scanHits;
      hits.clear();
      for (const q of s.lidar)
        if (q) {
          const dx = q.x - offset,
            dy = q.y;
          const n = Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)) * 25);
          for (let k = 0; k < n - 1; k++) {
            const i = idx(point(ox + (dx * k) / n, oy + (dy * k) / n));
            this.grid[i] = 1;
          }
          hits.add(idx(point(p.x + q.x, p.y + q.y)));
        }
      // Compare with the observed free space half a second ago. Yield when
      // several new returns approach the chassis, even before path planning.
      const past = this.history.length === 5 ? this.history.shift() : null;
      let incoming = 0;
      for (const key of hits) {
        if (
          past &&
          past[key] === 1 &&
          !neighborhood.some((d) => past[key + d] === 2) &&
          dist(pos(key), p) < 0.98
        )
          incoming++;
        this.grid[key] = 2;
        if (this.memory && this.memory.grid[key] === 1) {
          const ref = this.memory.grid;
          if (!steps.some((d) => ref[key + d] === 2)) this.changed.add(key);
        }
      }
      if (incoming >= 3) this.yieldUntil = this.ticks + 8;
      this.history.push(this.grid.slice());
      for (const i of this.changed) if (this.grid[i] !== 2) this.changed.delete(i);
      for (const q of [...s.near, ...s.cloud]) this.extra.set(idx(point(p.x + q.x, p.y + q.y)), this.ticks);
      for (const [i, t] of this.extra) if (this.ticks - t > 12) this.extra.delete(i);
    }
    plan() {
      const blocked = new Uint8Array(size);
      for (let i = 0; i < size; i++) if (this.grid[i] === 2) inflate(blocked, i);
      for (const i of this.extra.keys()) inflate(blocked, i);
      const floor = this.grid;
      const { queue, parent } = flood(idx(this.est), blocked, floor, this.survey ? null : idx(this.goal));
      if (this.survey && !this.returning) {
        if (
          !this.goal ||
          parent[idx(this.goal)] < 0 ||
          dist(this.est, this.goal) < 0.08 ||
          this.ticks - this.chosen > 650
        ) {
          if (this.goal) {
            this.visits.push({ ...this.est });
            this.tried.push(this.goal);
          }
          this.goal = frontier(queue, this.grid, this.est, this.visits.concat(this.tried));
          this.chosen = this.ticks;
          if (!this.goal) {
            this.returning = true;
            this.goal = this.scene.start;
          }
        }
      }
      let aim = this.goal;
      if (!this.survey && parent[idx(aim)] < 0 && !this.memory) {
        // Commit to an observed intermediate destination until a better route opens.
        if (!this.waypoint || parent[idx(this.waypoint)] < 0 || dist(this.est, this.waypoint) < 0.09) {
          if (this.waypoint) this.targets.push(this.waypoint);
          let score = Infinity;
          this.waypoint = null;
          for (const i of queue) {
            if ((i % N) % 3 || Math.floor(i / N) % 3) continue;
            const candidate = pos(i);
            if (dist(this.est, candidate) < 0.45 || this.targets.some((q) => dist(candidate, q) < 0.5))
              continue;
            const value = dist(candidate, this.goal) + 0.3 * dist(this.est, candidate);
            if (value < score) {
              score = value;
              this.waypoint = candidate;
            }
          }
        }
        if (this.waypoint) aim = this.waypoint;
      }
      this.path = pathTo(parent, blocked, floor, this.est, aim);
    }
    step() {
      if (this.done) return;
      if (this.ticks >= (this.survey ? 6000 : 1100)) return this.stop('Temps écoulé');
      this.ticks++;
      this.sense();
      if (this.ticks % 4 === 1) this.plan();
      if (this.ticks < this.yieldUntil) this.path = [];
      if (!this.path.length) {
        if (++this.blocked === 1) this.pauses++;
        if (this.blocked > 90) return this.stop('Passage bloqué');
      } else this.blocked = 0;
      while (this.path.length > 1 && dist(this.est, this.path[0]) < 0.045) this.path.shift();
      const next = this.path[0] || this.est;
      const prev = { ...this.p };
      this.drive(2 * (next.x - this.est.x), 2 * (next.y - this.est.y));
      this.length += dist(prev, this.p);
      this.trail.push({ p: { ...this.p }, est: { ...this.est } });
      if (this.done) return;
      const reached = dist(this.est, this.goal) < 0.01 && Math.max(...this.omega.map(Math.abs)) < 0.2;
      if (reached && (!this.survey || this.returning)) {
        const ok = dist(this.p, this.goal) <= 0.05;
        this.stop(ok ? (this.survey ? 'Retour au départ' : 'Arrivée') : 'Hors tolérance', ok);
      }
    }
  }
  function run(opts) {
    const m = new Mission(opts);
    while (!m.done) m.step();
    return m;
  }
  return { Mission, run, save, load, variations, destinations };
})(Perception);
