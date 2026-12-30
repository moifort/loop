// the neon tubes of ?v2 (../../neon.js): the outline of each link of One seen from the side, 12 mm around it, written in ../../neon.json
//   node tubes.mjs [picture.svg]      needs puppeteer-core, Chrome and the page served on port 8766. Run it again when the robot changes
// Everything of One turns in one plane (J2 at 0, J6 at -90), the one the film is seen from: an outline per link, in that link's own axes, follows every gesture
import p from 'puppeteer-core'; import fs from 'fs'
setTimeout(() => { console.log('timeout'); process.exit(1) }, 100000)
const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage()
g.on('pageerror', e => console.log('!', e.message)); await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE', { timeout: 25000 })
const res = await g.evaluate(() => {
  ONE.va(ONE.FIN); const { C, LI, nomL } = ONE, X0 = ONE.P.x(ONE.FIN), PX = 2, W = 1100, H = 850, OX = -600, OZ = -140      // PX: mm in a pixel
  // the links that make one outline, the closing (mm: what is narrower is filled) and the smallest hole kept (mm²)
  const G = [['chassis', ['chassis', 'roue_avant_gauche', 'roue_arriere_gauche', 'roue_avant_droite', 'roue_arriere_droite'], 26, 1e9], ['s2_1', ['s2_1', 's3_1'], 26, 1e9], ['bras', ['bras'], 26, 1e9], ['avant_bras', ['avant_bras'], 26, 1e9], ['poignet', ['poignet', 'paume', 'doigt'], 10, 1e9]]
  return G.map(([n, l, F, TROU]) => {
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d'); c.fillStyle = '#000'; let y0 = 1e9
    for (const b of C) { if (b.fil || !l.includes(LI[b.l].n)) continue
      const { indexStart: s, indexCount: k } = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id)), P = b.lot.geometry.attributes.position, I = b.lot.geometry.index, e = b.M4.elements; c.beginPath()
      for (let i = s; i < s + k; i++) { const v = I.getX(i), x = P.getX(v), y = P.getY(v), z = P.getZ(v), X = e[0] * x + e[4] * y + e[8] * z + e[12] - X0, Y = e[1] * x + e[5] * y + e[9] * z + e[13], Z = e[2] * x + e[6] * y + e[10] * z + e[14]; y0 = Math.min(y0, Y); c[(i - s) % 3 ? 'lineTo' : 'moveTo']((X - OX) / PX, (Z - OZ) / PX); if ((i - s) % 3 === 2) { c.closePath(); c.fill(); c.beginPath() } } }
    const d = c.getImageData(0, 0, W, H).data, m = new Uint8Array(W * H); for (let i = 0; i < m.length; i++) m[i] = d[i * 4 + 3] > 100
    const dist = f => { const o = new Float32Array(W * H).fill(1e6); for (let i = 0; i < o.length; i++) if (f(i)) o[i] = 0      // two passes, in pixels
      const q = [[-1, 0, 1], [0, -1, 1], [-1, -1, 1.414], [1, -1, 1.414]]; for (const s of [1, -1]) for (let a = 0; a < o.length; a++) { const i = s > 0 ? a : o.length - 1 - a, x = i % W, y = (i / W) | 0; for (const [dx, dy, w] of q) { const X = x + s * dx, Y = y + s * dy; if (X >= 0 && Y >= 0 && X < W && Y < H) o[i] = Math.min(o[i], o[Y * W + X] + w) } } return o }
    const d1 = dist(i => m[i]), R1 = (F + 12) / PX, d2 = dist(i => d1[i] > R1), R2 = F / PX, A = 5; let v = Float32Array.from(d2, x => Math.max(-1, Math.min(1, (x - R2) / A)))      // closed, then 12 mm wider
    for (let n = 0; n < 3; n++) for (const pas of [1, W]) { const o = v.slice(); for (let i = 4 * W; i < v.length - 4 * W; i++) { let s = 0; for (let k = -4; k <= 4; k++) s += o[i + k * pas]; v[i] = s / 9 } }
    // the line where it goes through 0, followed square after square
    const seg = new Map(), pt = (x, y, X, Y) => { const a = v[y * W + x], b = v[Y * W + X], u = a / (a - b); return [x + (X - x) * u, y + (Y - y) * u] }, cle = p => p.map(x => x.toFixed(3)).join()
    for (let y = 0; y < H - 1; y++) for (let x = 0; x < W - 1; x++) { const q = [[x, y], [x + 1, y], [x + 1, y + 1], [x, y + 1]], s = q.map(([x, y]) => v[y * W + x] > 0), p = []; for (let i = 0; i < 4; i++) if (s[i] !== s[(i + 1) % 4]) p.push([pt(...(s[i] ? [...q[i], ...q[(i + 1) % 4]] : [...q[(i + 1) % 4], ...q[i]])), s[i]]); for (const [a, dedans] of p) if (dedans) { const z = p.find(k => !k[1]); seg.set(cle(a), [a, z[0]]) } }
    const L = []; while (seg.size) { let [k, [a]] = seg.entries().next().value; const l = []; while (seg.has(k)) { const [p, q] = seg.get(k); seg.delete(k); l.push(p); k = cle(q) } L.push(l) }
    for (let i = 0; i < L.length; i++) for (let j = 0; j < L.length; j++) if (i !== j && L[i] && L[j] && Math.hypot(L[i].at(-1)[0] - L[j][0][0], L[i].at(-1)[1] - L[j][0][1]) < 2 && Math.hypot(L[i].at(-1)[0] - L[i][0][0], L[i].at(-1)[1] - L[i][0][1]) > 2) { L[i].push(...L[j]); L.splice(j, 1); i = -1; break }      // a line cut where it goes through a corner exactly
    const aire = l => l.reduce((s, p, i) => { const q = l[(i + 1) % l.length]; return s + p[0] * q[1] - q[0] * p[1] }, 0) / 2 * PX * PX, T = L.map(l => [l, Math.abs(aire(l))]).sort((a, b) => b[1] - a[1]).filter((x, i) => !i || x[1] > TROU)
    const inv = LI[nomL[n]].BL.clone().invert().elements, rep = T.map(([l]) => {      // a point every 14 mm, smoothed, in the axes of the link
      const s = [0]; for (let i = 1; i <= l.length; i++) s.push(s[i - 1] + Math.hypot(l[i % l.length][0] - l[i - 1][0], l[i % l.length][1] - l[i - 1][1])); const N = Math.round(s.at(-1) * PX / 14); let r = [], j = 0
      for (let i = 0; i < N; i++) { const u = s.at(-1) * i / N; while (s[j + 1] < u) j++; const f = (u - s[j]) / (s[j + 1] - s[j] || 1), a = l[j], z = l[(j + 1) % l.length]; r.push([a[0] + (z[0] - a[0]) * f, a[1] + (z[1] - a[1]) * f]) }
      for (let k = 0; k < 2; k++) r = r.map((p, i) => { const a = r.at(i - 1), z = r[(i + 1) % N]; return [(a[0] + 2 * p[0] + z[0]) / 4, (a[1] + 2 * p[1] + z[1]) / 4] })
      return r.map(([x, z]) => [x * PX + OX + X0, y0 - 9, z * PX + OZ])
    })
    return { n, vu: rep.map(r => r.map(p => [Math.round(p[0] - X0), Math.round(p[2])])), l: rep.map(r => r.map(([x, y, z]) => [0, 1, 2].map(i => +(inv[i] * x + inv[i + 4] * y + inv[i + 8] * z + inv[i + 12]).toFixed(1)))) }
  })
})
fs.writeFileSync(new URL('../../neon.json', import.meta.url), JSON.stringify(res.map(({ n, l }) => ({ n, l }))))
if (process.argv[2]) fs.writeFileSync(process.argv[2], `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-600 -1650 2000 1700" width="1000" height="850" style="background:#000">${res.map((r, i) => r.vu.map(l => `<path d="M${l.map(([x, z]) => x + ' ' + -z).join('L')}Z" fill="none" stroke="hsl(${i * 70} 90% 60%)" stroke-width="7"/>`).join('')).join('')}</svg>`)
for (const r of res) console.log(r.n, r.l.map(l => l.length)); await b.close(); process.exit(0)
