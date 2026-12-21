// Rebuild the saved survey and all paired trials with --write.
const assert = require('node:assert/strict');
const fs = require('node:fs'),
  path = require('node:path'),
  vm = require('node:vm');
const src = (name) => fs.readFileSync(path.join(__dirname, name + '.js'), 'utf8');
const { M, P } = vm.runInThisContext(
  '(()=>{' +
    ['drive-data', 'perception', 'memory'].map(src).join('\n') +
    '\nreturn {M:MemoryLab,P:Perception}})()',
);
const survey = M.run({ survey: true });
assert.ok(survey.ok && survey.returning && survey.minGap > 0);
assert.throws(() => M.save(new M.Mission({ survey: true })));
const raw = M.save(survey),
  memory = M.load(raw);
assert.deepEqual(memory.grid, survey.grid);
assert.throws(() => M.load(raw.replace('"v":1', '"v":2')));
assert.throws(() => M.load(raw.replace('"grid":"0', '"grid":"x')));
assert.ok(!raw.includes('objects'));
for (const x of [-1, 1])
  for (const y of [-1, 1]) {
    assert(
      survey.trail.some(({ p }) => x * p.x > 0.5 && y * p.y > 1.1),
      'Survey missed a room',
    );
  }
const snapshot = JSON.stringify(memory);
const cases = [];
console.log(
  'Survey',
  memory.seconds,
  memory.length,
  survey.minGap,
  P.dist(survey.p, survey.goal),
  survey.grid.filter(Boolean).length,
);
for (const floor of [0, 1, 2]) {
  for (const [destination, variation] of [
    ['kitchen', 'still'],
    ['bed', 'still'],
    ['bath', 'still'],
    ['kitchen', 'chair'],
    ['kitchen', 'people'],
    ['kitchen', 'mixed'],
    ['kitchen', 'closed'],
  ]) {
    for (const known of [false, true]) {
      const opts = { floor, destination, variation };
      const sim = new M.Mission({ ...opts, memory: known ? memory : null });
      assert.equal(sim.grid.some(Boolean), known);
      let detected = false;
      while (!sim.done) {
        sim.step();
        if (known && variation !== 'still')
          for (const i of sim.changed) {
            const p = P.grid.pos(i);
            if (
              variation === 'closed'
                ? Math.abs(p.y + 0.66) < 0.12 && Math.abs(p.x - 2.3) < 0.38
                : variation === 'people'
                  ? Math.abs(Math.abs(p.y) - 1.42) < 0.27
                  : Math.abs(p.x - 0.18) < 0.3 && Math.abs(p.y + 0.21) < 0.3
            )
              detected = true;
          }
      }
      const result = {
        ...opts,
        known,
        reason: sim.reason,
        ok: sim.ok,
        seconds: sim.ticks / 10,
        metres: +sim.length.toFixed(3),
        contacts: Number(sim.minGap === 0),
        error: Math.round(1000 * P.dist(sim.p, sim.goal)),
        margin: Math.round(1000 * sim.minGap),
        pauses: sim.pauses,
      };
      cases.push(result);
      console.log(floor, destination, variation, known, sim.reason, result.seconds, result.margin, detected);
      assert.equal(JSON.stringify(memory), snapshot);
      assert.ok(sim.minGap > 0);
      if (known && variation !== 'still') assert(detected, 'Missing change in ' + variation);
      if (variation === 'closed') {
        assert.equal(sim.reason, known ? 'Passage bloqué' : 'Temps écoulé');
        assert.equal(sim.ok, false);
      } else assert(sim.ok && result.error <= 50);
    }
  }
}
const data = 'const memoryData = ' + JSON.stringify({ map: JSON.parse(raw), cases }) + ';\n';
if (process.argv.includes('--write')) fs.writeFileSync(path.join(__dirname, 'memory-data.js'), data);
else assert.ok(data === src('memory-data'), 'Reference data changed');
console.log(cases.length, 'trials checked');
