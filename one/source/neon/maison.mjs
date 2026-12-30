// the house of light at the end of ?v2 (../../neon.js): points along the edges of what the rooms of the page hold, written in ../../maison.bin
//   node maison.mjs      needs puppeteer-core, Chrome and the page served on port 8766. Run it again when a room changes
import p from 'puppeteer-core'; import fs from 'fs'; import zlib from 'zlib'
setTimeout(() => { console.log('timeout'); process.exit(1) }, 100000)
const ETAGE = 2700, SALLES = [      // the room (film: of the opening, else of a card), where it goes (mm, One stands at 0) and how many points
  ['film3', -3480, 0, 0, 13000], ['film4', 0, 0, 0, 9000], ['film1', 2150, 300, 0, 10000],
  ['film0', -3700, 700, ETAGE, 9000], ['poussiere', -1300, 1000, ETAGE, 8000], ['film2', 1500, 500, ETAGE, 11000]]
const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage()
g.on('pageerror', e => console.log('!', e.message)); await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE', { timeout: 25000 })
const o = await g.evaluate(async S => {
  const V = await ONE.cartes(), out = []; let gr = 11; const hasard = () => (gr = gr * 16807 % 2147483647) / 2147483647
  for (const [nom, dx, dy, dz, nb] of S) {
    const l = nom.startsWith('film') ? ONE.PRES[+nom[4]].l : (await V.monte(nom)).g.children.filter(m => m.isMesh && m.geometry.index), seg = [], tri = []
    for (const m of l) {
      const G = m.geometry, { start, count } = G.drawRange, P = G.attributes.position, I = G.index, ids = new Map(), pts = [], fin = Math.min(start + count, I.count), E = new Map(), M = m.position
      const id = i => { const p = [P.getX(i) + M.x, P.getY(i) + M.y, P.getZ(i) + M.z], k = p.map(v => Math.round(v * 2)).join(); if (!ids.has(k)) { ids.set(k, pts.length); pts.push(p) } return ids.get(k) }
      for (let i = start; i < fin; i += 3) {
        const t = [0, 1, 2].map(k => id(I.getX(i + k))), [a, b, c] = t.map(k => pts[k]), u = b.map((v, k) => v - a[k]), w = c.map((v, k) => v - a[k]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], s = Math.hypot(...n); if (s < 1e-3) continue
        tri.push([a, b, c, s / 2]); for (let k = 0; k < 3; k++) { const x = t[k], y = t[(k + 1) % 3], c = x < y ? x + '_' + y : y + '_' + x; (E.get(c) || E.set(c, [pts[x], pts[y]]).get(c)).push(n.map(v => v / s)) }
      }
      for (const [a, b, n1, n2] of E.values()) if (!n2 || n1[0] * n2[0] + n1[1] * n2[1] + n1[2] * n2[2] < .8) seg.push([a, b, Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])])
    }
    const tire = (l, n, k, f) => { const s = [0]; for (const x of l) s.push(s.at(-1) + x[k]); for (let i = 0, j = 0; i < n; i++) { const u = (i + hasard()) / n * s.at(-1); while (j < l.length - 1 && s[j + 1] < u) j++; const p = f(l[j]); if (p[2] > 4) out.push([p[0] + dx, p[1] + dy, p[2] + dz, k === 2 ? 1 : 0]) } }
    tire(seg, Math.round(nb * .8), 2, ([a, b]) => { const u = hasard(); return a.map((v, k) => v + (b[k] - v) * u) }); tire(tri, Math.round(nb * .2), 3, ([a, b, c]) => { let u = hasard(), v = hasard(); if (u + v > 1) { u = 1 - u; v = 1 - v } return a.map((x, k) => x + (b[k] - x) * u + (c[k] - x) * v) })
  }
  return out.flatMap(p => p.map(Math.round))
}, SALLES)
const z = zlib.gzipSync(Buffer.from(Int16Array.from(o).buffer), { level: 9 }); fs.writeFileSync(new URL('../../maison.bin', import.meta.url), z); console.log(o.length / 4, 'points', z.length >> 10, 'KB'); await b.close(); process.exit(0)
