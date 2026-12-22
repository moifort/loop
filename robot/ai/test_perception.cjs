// Run from any directory with Node.js. No browser or external dependencies.
const assert = require('node:assert/strict');
const fs = require('node:fs'),
  path = require('node:path'),
  vm = require('node:vm');
const source = (file) => fs.readFileSync(path.join(__dirname, file), 'utf8');
const P = vm.runInThisContext(
  '(()=>{' + source('drive-data.js') + '\n' + source('perception.js') + '\nreturn Perception})()',
);
const origin = { x: 0, y: 0 };
const clean = { ...P.defaults, noise: 0, count: 0 };
const scan = (mode) => P.scan(P.geometry(P.setup(mode)), { x: 0, y: -1 }, clean, () => 0);
const empty = scan('clear');
assert.equal(empty.lidar.length, 360);
assert.equal(empty.lidar.filter((p) => !p).length, 11);
assert(Math.abs(empty.lidar[0].x - 2.5) < 1e-8);
assert.deepEqual(scan('toy'), empty);
assert.notDeepEqual(scan('post'), empty);
for (const n of [0, 4, 6, 8]) assert.equal(P.mounts(n).length, n);
const delayed = new P.Twin(P.setup('clear'), { delay: 300 });
for (let i = 0; i < 3; i++) {
  assert.equal(delayed.sample, null);
  delayed.step();
}
assert(delayed.sample);
assert.equal(P.observe(P.camera([], origin, null)).cup, null);
assert.equal(P.arm({ x: -2, y: 0, z: 1 }), null);
for (const point of [
  { x: -0.61, y: 0.1, z: 0.82 },
  { x: -0.455, y: -0.18, z: 1.04 },
]) {
  const tip = P.links(P.arm(point)).at(-1);
  assert(Math.hypot(P.dist(tip, point), tip.z - point.z) < 1e-8);
}
const blocked = P.route(new Map([[0, origin]]), { x: 0, y: -1 }, origin);
assert.deepEqual(blocked, []);
for (const lidar of [true, false]) {
  const sim = new P.Twin(P.setup('clear'), { lidar, count: 0 });
  while (sim.ticks < 30) sim.step();
  const size = sim.map.size;
  assert(sim.surprise());
  assert.equal(sim.map.size, size);
  while (!sim.done) sim.step();
  assert.equal(sim.ok, lidar);
  assert.equal(sim.minGap > 0, lidar);
}
console.log('Optics, delay, kinematics and unexpected obstacle passed');
for (const count of [0, 4, 6, 8]) {
  let success = 0;
  for (const mode of P.trials)
    for (const offset of [-0.25, -0.125, 0, 0.125, 0.25]) {
      const scene = P.setup(mode);
      scene.objects[0].x = offset;
      const sim = P.run(scene, { count });
      const ok = mode === 'post' || (count >= 6 && mode !== 'step');
      assert.equal(sim.ok, ok, JSON.stringify({ count, mode, offset, reason: sim.reason }));
      if (ok) {
        assert(sim.minGap > 0 && P.dist(sim.p, sim.goal) <= 0.05);
        success++;
      } else {
        // With four probes, the drawer at -0.25 m stops the robot 37 mm short: the trip still fails.
        const short = count === 4 && mode === 'drawer' && offset === -0.25;
        assert.equal(sim.minGap === 0, !short);
        assert.equal(sim.reason, short ? 'Passage bloqué' : mode === 'step' ? 'Bord franchi' : 'Contact avec un obstacle');
      }
    }
  console.log(count + ' V06 · ' + success + '/25');
}
for (const floor of [0, 1, 2])
  for (const offset of [-0.12, 0, 0.12]) {
    const scene = P.setup();
    scene.cupOffset = offset;
    const sim = P.run(scene, { floor });
    assert(sim.ok && !sim.held && sim.minGap > 0, sim.reason);
    assert(sim.pickError <= 0.018 && sim.dropError <= 0.05);
    assert(P.dist(sim.cup, P.stations(scene).drop) <= 0.05);
    console.log(floor, offset, sim.ticks / 10, sim.pickError.toFixed(4), sim.dropError.toFixed(4));
  }
