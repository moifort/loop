// Loose bodies -> light web model: simplified within a set error, quantised, meshopt-packed.
// node alleger.mjs <folder of modele.py> <nano.bin> <nano.json>      needs: npm i meshoptimizer
import fs from 'fs'; import { gzipSync } from 'zlib'; import { MeshoptSimplifier as S, MeshoptEncoder as E } from 'meshoptimizer'
await S.ready; await E.ready; const [dir, bin, json] = process.argv.slice(2), J = JSON.parse(fs.readFileSync(dir + '/plat.json')), B = fs.readFileSync(dir + '/brut.bin').buffer
const err = f => /^(cable|faisceau)/.test(f) ? .4 : /^(roue|essieu)/.test(f) ? .22 : /^(vis|axes|mecanisme_j3|bornes|borne)/.test(f) ? .1 : /^s\d_|^bras|^avant_bras/.test(f) ? .2 : .15     // mm
const V = [], I = [], G = []; let o = 0, nv = 0, ni = 0, brut = 0
for (const g of J.geo) {
  const v = new Float32Array(B, o, g.nv * 8); o += g.nv * 32; const t = new Uint32Array(B, o, g.nt * 3); o += g.nt * 12; brut += g.nt
  const P = new Float32Array(g.nv * 3), A = new Float32Array(g.nv * 5); for (let i = 0; i < g.nv; i++) { P.set(v.subarray(i * 8, i * 8 + 3), i * 3); A.set(v.subarray(i * 8 + 3, i * 8 + 8), i * 5) }
  const e = err(g.f); let [ix] = S.simplifyWithAttributes(t, P, 3, A, 5, [.22, .22, .22, .6, .6], null, 0, e, ['ErrorAbsolute', 'Prune'])
  if (!ix.length) ix = t
  ix = new Uint32Array(ix); const [re, n] = E.reorderMesh(ix, true, true); let mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]
  for (let i = 0; i < g.nv; i++) if (re[i] !== 0xffffffff) for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], P[i * 3 + k]); mx[k] = Math.max(mx[k], P[i * 3 + k]) }
  const s = Math.max(...mx.map((x, k) => x - mn[k])) || 1, b = new ArrayBuffer(n * 12), U = new Uint16Array(b), b8 = new Uint8Array(b), i8 = new Int8Array(b)
  for (let i = 0; i < g.nv; i++) { const r = re[i]; if (r === 0xffffffff) continue; for (let k = 0; k < 3; k++) { U[r * 6 + k] = Math.round((P[i * 3 + k] - mn[k]) / s * 65535); i8[r * 12 + 8 + k] = Math.round(A[i * 5 + k] * 127) } b8[r * 12 + 6] = Math.round(A[i * 5 + 3] * 255); b8[r * 12 + 7] = Math.round(A[i * 5 + 4] * 255) }
  V.push(b8); I.push(ix); G.push({ f: g.f, nv: n, ni: ix.length, o: mn.map(x => +x.toFixed(3)), s: +s.toFixed(4), e: g.e, R: g.R, c: g.c }); nv += n; ni += ix.length
}
const vb = new Uint8Array(nv * 12), ib = new Uint32Array(ni); let a = 0, c = 0; for (const x of V) { vb.set(x, a); a += x.length } for (const x of I) { ib.set(x, c); c += x.length }
const ev = E.encodeVertexBuffer(vb, nv, 12), ei = E.encodeIndexBuffer(new Uint8Array(ib.buffer), ni, 4), z = gzipSync(Buffer.concat([ev, ei]), { level: 9 })
fs.writeFileSync(bin, z); fs.writeFileSync(json, JSON.stringify({ nv, ni, ev: ev.length, ei: ei.length, octets: z.length, geo: G, corps: J.corps, liens: J.liens, pieces: J.pieces, plat: J.plat, faisceau: J.faisceau }))
console.log(brut, 'triangles ->', ni / 3, ';', nv, 'vertices ;', (z.length / 1e6).toFixed(2), 'MB ; json', (fs.statSync(json).size / 1e3).toFixed(0), 'kB'); const T = {}; for (const g of G) T[g.f] = (T[g.f] || 0) + g.ni / 3
console.log(Object.entries(T).sort((a, b) => b[1] - a[1]).slice(0, 24).map(x => x.join(' ')).join(', '))
