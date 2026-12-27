// the cloth of the cards that have film: 1 in cartes.js, worked out by calcul.js in the page itself, written where the page reads it (relit, in tissu.js)
//   node tissus.mjs ../../cartes [name,name]        needs puppeteer-core, Chrome and the page served on port 8766. To run again when the gesture, the room or the cloth of the card changes
import p from 'puppeteer-core'; import fs from 'fs'; import zlib from 'zlib'
setTimeout(() => { console.log('timeout'); process.exit(1) }, 100000)
const [, , dst, seul] = process.argv, PAS = 2, E = .04      // one picture out of two is kept, 30 a second, to 0.04 mm
const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage()
g.on('pageerror', e => console.log('!', e.message)); await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE', { timeout: 25000 })
await g.evaluate(async () => { ONE.va(ONE.FIN); window.V = await ONE.cartes() })
for (const nom of seul ? seul.split(',') : await g.evaluate(() => Object.keys(V.CARTES).filter(n => V.CARTES[n].film))) {
  const d = await g.evaluate(async nom => { const c = await V.monte(nom, true), F = Math.round(c.s * 60), l = []; for (let k = 0; k <= F; k++) l.push(c.etoffe(k)); const u = new Uint8Array(await new Blob(l).arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return [l.length, btoa(s)] }, nom)
  const [f0] = d, B = Buffer.from(d[1], 'base64'), A = new Float32Array(B.buffer.slice(B.byteOffset, B.byteOffset + B.length)), n = A.length / f0 / 3, f = Math.floor((f0 - 1) / PAS) + 1, L = 3 * n * f, tete = Buffer.alloc(24), lo = Buffer.alloc(L), hi = Buffer.alloc(L), P = new Float32Array(L)
  tete.writeUInt16LE(n, 0); tete.writeUInt16LE(f, 2); tete.writeUInt16LE(PAS, 4); tete.writeFloatLE(E, 8); let k = 0
  for (let x = 0; x < 3; x++) {
    let a = 1e9, z = -1e9; for (let i = x; i < A.length; i += 3) { a = Math.min(a, A[i]); z = Math.max(z, A[i]) } const m = Math.fround((a + z) / 2); tete.writeFloatLE(m, 12 + 4 * x)
    for (let i = 0; i < n; i++) { let a = 0, b = 0; for (let t = 0; t < f; t++, k++) { const v = Math.round((A[3 * (t * PAS * n + i) + x] - m) / E), r = v - (t > 1 ? 2 * b - a : b); if (r < -32768 || r > 32767) throw Error('too far'); lo[k] = r & 255; hi[k] = r >> 8 & 255; a = b; b = v; P[3 * (t * n + i) + x] = m + v * E } }
  }
  // how far the pictures left out are from the ones the page will draw in their place
  let pire = 0, somme = 0, nb = 0; for (let t = 0; t + 1 < f; t++) { const w = [-.0625, .5625, .5625, -.0625], q = [Math.max(0, t - 1), t, t + 1, Math.min(f - 1, t + 2)]; for (let i = 0; i < n; i++) { let d = 0; for (let x = 0; x < 3; x++) { let s = 0; for (let j = 0; j < 4; j++) s += w[j] * P[3 * (q[j] * n + i) + x]; d += (s - A[3 * ((t * PAS + 1) * n + i) + x]) ** 2 } d = Math.sqrt(d); pire = Math.max(pire, d); somme += d; nb++ } }
  const o = zlib.gzipSync(Buffer.concat([tete, lo, hi]), { level: 9 }); fs.writeFileSync(`${dst}/${nom}.tissu.bin`, o); console.log(nom, n, 'points', f, 'pictures', o.length >> 10, 'KB; off by', (somme / nb).toFixed(2), 'mm,', pire.toFixed(1), 'at worst')
}
await b.close(); process.exit(0)
