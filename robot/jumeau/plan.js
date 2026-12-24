// The map Nano saves, seen from above, as it fills up during its first visit. SCAN comes from setup_scan.py. Metres.
const PLAN = (() => {
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
const at = new Int16Array(bytes(SCAN.points)), when = new Uint16Array(bytes(SCAN.when)), sensor = new Uint8Array(bytes(SCAN.sensor));
const floor = new Uint16Array(bytes(SCAN.grid.floor)), path = new Int16Array(bytes(SCAN.path)), error = new Uint16Array(bytes(SCAN.error));
const points = Array.from(when, (w, i) => ({ sensor: sensor[i] ? 'V' : 'C', x: at[3 * i] / 5000, y: at[3 * i + 1] / 5000, z: at[3 * i + 2] / 5000, n: 1, when: w }));
const { lo, cell, shape, stand, room } = SCAN.grid;
const upTo = t => { let a = 0, b = when.length; while (a < b) { const m = (a + b) >> 1; if (when[m] <= t) a = m + 1; else b = m; } return a; };

function draw(g, w, h, t, base, detail) {
  const px = detail ? Math.max(1, w / 800) : Math.max(1, w / 400), k = Math.min(w / 4.3, h / 5.15), X = w / 2 - .72 * k, Y = h / 2 - .08 * k;
  const P = (x, y) => [X + x * k, Y - y * k], done = t >= SCAN.stages.at(-1).frame;
  g.fillStyle = '#e4e2de'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < shape[0]; i++) for (let j = 0; j < shape[1]; j++) {
    if (floor[i * shape[1] + j] > t || room[i][j] === '0' && j * cell + lo[1] > SCAN.door[0][1]) continue;
    const [x, y] = P(lo[0] + i * cell, lo[1] + (j + 1) * cell); g.fillStyle = done && stand[i][j] === '1' ? '#cfe8dc' : '#fff'; g.fillRect(x, y, cell * k + .6, cell * k + .6);
  }
  const n = upTo(t), r = .021 * k;
  for (const s of ['V', 'C']) for (let i = 0; i < n; i++) if (points[i].sensor === s) { const p = points[i], [x, y] = P(p.x, p.y), c = s === 'C' ? [.11, .22, .41] : FUSION.tint(p.z); g.fillStyle = `rgb(${c.map(v => Math.round(v * 255))})`; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  g.strokeStyle = '#ad481b'; g.lineWidth = 2 * px; g.setLineDash([6 * px, 5 * px]); g.beginPath(); g.moveTo(...P(...SCAN.door[0])); g.lineTo(...P(...SCAN.door[1])); g.stroke(); g.setLineDash([]);
  g.strokeStyle = '#171717'; g.lineWidth = 1.5 * px; g.beginPath(); for (let f = 0; f <= Math.min(t, path.length / 2 - 1); f += 2) g.lineTo(...P(path[2 * f] / 5000, path[2 * f + 1] / 5000)); g.stroke();
  g.font = `600 ${11 * px}px system-ui`; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (detail) SCAN.stops.forEach((s, i) => { if (s.frame > t) return; const [x, y] = P(s.x, s.y); g.fillStyle = '#171717'; g.beginPath(); g.arc(x, y, 9 * px, 0, 7); g.fill(); g.fillStyle = '#fff'; g.fillText(i + 1, x, y); });
  const [x, y] = P(...base); g.strokeStyle = '#171717'; g.lineWidth = 2 * px; g.beginPath(); g.roundRect(x - .135 * k, y - .325 * k, .27 * k, .65 * k, .04 * k); g.stroke();
  g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  if (detail) {
    const [a, b] = P(...SCAN.door[1]); g.fillStyle = '#ad481b'; g.font = `600 ${13 * px}px system-ui`; g.fillText('Seuil', a + 10 * px, b + 5 * px);
    g.fillStyle = '#171717'; g.font = `${13 * px}px system-ui`;
    [['#1d3768', 'Contour, C1'], ['#40ae79', 'Hauteurs, V01'], ['#fff', 'Sol vu'], ...(done ? [['#cfe8dc', 'Centre de Nano possible']] : []), ['#e4e2de', 'Inconnu']].forEach(([c, text], i) => { const q = (22 + 20 * i) * px; g.fillStyle = c; g.fillRect(14 * px, q - 10 * px, 12 * px, 12 * px); g.strokeStyle = '#0003'; g.lineWidth = px; g.strokeRect(14 * px, q - 10 * px, 12 * px, 12 * px); g.fillStyle = '#171717'; g.fillText(text, 32 * px, q); });
  }
}
return { draw, points, upTo, error };
})();
