// 3D map from the C1 and the depth of V01, with the rules of exercise 05 (nano-ai-fusion.html): one point per 5 cm cube and
// per sensor, kept after two separate observations, nothing under 3 cm, depth images of 56 × 36 pixels twice a second.
const FUSION = (() => {
const CUBE = .05, LOW = .03, W = 56, H = 36, FOV = [90, 65], NEAR = .1, FAR = 5, ERROR = .005;
const RAMP = [[0, 37, 56, 123], [.22, 46, 109, 170], [.43, 19, 155, 162], [.61, 64, 174, 121], [.77, 218, 162, 43], [1.02, 204, 82, 43], [1.25, 199, 79, 44]];
function tint(z) {
  const n = Math.max(1, RAMP.findIndex(a => a[0] >= z)), b = RAMP[z > 1.25 ? RAMP.length - 1 : n], a = RAMP[(z > 1.25 ? RAMP.length - 1 : n) - 1], t = Math.min(1, Math.max(0, (z - a[0]) / (b[0] - a[0])));
  return [1, 2, 3].map(i => (a[i] + t * (b[i] - a[i])) / 255);
}
class Cloud {
  // Starts empty, or from what another map knew at a given time.
  constructor(from, until) { this.cubes = new Map(); this.stale = true; if (from) for (const [k, c] of from.cubes) if (c.when <= until) this.cubes.set(k, { ...c }); }
  add(sensor, points, time) {
    for (const [x, y, z] of points) {
      if (z < LOW) continue;
      const key = sensor + Math.floor(x / CUBE) + ',' + Math.floor(y / CUBE) + ',' + Math.floor(z / CUBE), c = this.cubes.get(key);
      if (!c) this.cubes.set(key, { sensor, x, y, z, n: 1, last: time, when: Infinity });
      else { c.x += x; c.y += y; c.z += z; c.n++; if (time !== c.last && c.when === Infinity) c.when = time; c.last = time; }
    }
    this.stale = true;
  }
  // Confirmed points in the order they were confirmed: x, y, z, red, green, blue.
  points() {
    if (!this.stale) return this.kept;
    const list = [...this.cubes.values()].filter(c => c.when < Infinity).sort((a, b) => a.when - b.when), data = new Float32Array(list.length * 6);
    list.forEach((c, i) => data.set([c.x / c.n, c.y / c.n, c.z / c.n, ...(c.sensor === 'C' ? [.11, .22, .41] : tint(c.z / c.n))], 6 * i));
    this.stale = false; return this.kept = { data, list };
  }
  upTo(time) { const { list } = this.points(); let a = 0, b = list.length; while (a < b) { const m = (a + b) >> 1; if (list[m].when <= time) a = m + 1; else b = m; } return a; }
}
// Depth pixels to points of the room. Pixels: distance along the axis on 16 bits, then 255 when it is not Nano itself.
function unproject(rgba, a, right, up, seed) {
  const out = [], u = Math.tan(FOV[0] * Math.PI / 360), v = Math.tan(FOV[1] * Math.PI / 360);
  for (let j = 0, k = 0; j < H; j++) for (let i = 0; i < W; i++, k += 4) {
    if (!rgba[k + 2]) continue;
    let d = (rgba[k] * 256 + rgba[k + 1]) / 65535 * 6; if (d < NEAR || d > FAR) continue;
    const r = Math.sin(k * 12.9898 + seed * 78.233) * 43758.5453; d += ERROR * ((r - Math.floor(r)) * 2 - 1);
    const s = (2 * (i + .5) / W - 1) * u * d, t = (2 * (j + .5) / H - 1) * v * d;
    out.push([0, 1, 2].map(n => a.at[n] + d * a.look[n] + s * right[n] + t * up[n]));
  }
  return out;
}
return { Cloud, tint, unproject, W, H, FOV, CUBE };
})();
