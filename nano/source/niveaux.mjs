// Adds two lighter index lists to nano.bin, on the same vertices: 1 = the robot seen from afar (0.8 mm), 2 = its shadows (2.5 mm). Run after alleger.mjs; safe to run again.
// node niveaux.mjs <nano.bin> <nano.json>      needs: npm i meshoptimizer
import fs from 'fs'; import { gzipSync, gunzipSync } from 'zlib'; import { MeshoptSimplifier as S, MeshoptEncoder as E, MeshoptDecoder as D } from 'meshoptimizer'
await S.ready; await E.ready; await D.ready; const [bin, json] = process.argv.slice(2), J = JSON.parse(fs.readFileSync(json)), B = gunzipSync(fs.readFileSync(bin)), base = B.subarray(0, J.ev + J.ei)
const vb = new Uint8Array(J.nv * 12), ib = new Uint8Array(J.ni * 2); D.decodeVertexBuffer(vb, J.nv, 12, B.subarray(0, J.ev)); D.decodeIndexBuffer(ib, J.ni, 2, B.subarray(J.ev, J.ev + J.ei))
const U = new Uint16Array(vb.buffer), N = new Int8Array(vb.buffer), I = new Uint16Array(ib.buffer), fois = J.geo.map((_, i) => J.corps.filter(c => c.g === i).length)
J.niv = []; const flux = [base]; for (const g of J.geo) g.li = []
for (const [e, w] of [[.8, .18], [2.5, .001]]) {
  const l = []; let v0 = 0, i0 = 0, dessine = 0
  J.geo.forEach((g, k) => {
    const P = new Float32Array(g.nv * 3), A = new Float32Array(g.nv * 3); for (let i = 0; i < g.nv; i++) for (let c = 0; c < 3; c++) { P[i * 3 + c] = U[(v0 + i) * 6 + c] / J.q.p * g.s; A[i * 3 + c] = N[(v0 + i) * 12 + 8 + c] / J.q.n }
    const t = new Uint32Array(I.subarray(i0, i0 + g.ni)); let r = S.simplifyWithAttributes(t, P, 3, A, 3, [w, w, w], null, 0, e, ['ErrorAbsolute', 'Prune', 'Permissive'])[0]; if (!r.length) r = t
    g.li.push(r.length); l.push(...r); dessine += fois[k] * r.length / 3; v0 += g.nv; i0 += g.ni
  })
  const x = Uint16Array.from(l), z = E.encodeIndexBuffer(new Uint8Array(x.buffer), x.length, 2); flux.push(z); J.niv.push({ ni: x.length, ei: z.length }); console.log(e, 'mm:', Math.round(dessine), 'triangles drawn')
}
const z = gzipSync(Buffer.concat(flux), { level: 9 }); J.octets = z.length; fs.writeFileSync(bin, z); fs.writeFileSync(json, JSON.stringify(J)); console.log((z.length / 1e6).toFixed(2), 'MB')
