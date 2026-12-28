// The crowd of the section « Il s'entraîne seul » (simulation.js): the robot in three weights, the gestures of the cards as tables, the rooms, lighter.
//   node foule.mjs ../../simulation.bin        needs puppeteer-core, meshoptimizer, Chrome and the page served on port 8766
// The gestures come from cartes.js, played in the page itself: a gesture changed there changes here too, once this has run again.
import p from 'puppeteer-core'; import fs from 'fs'; import zlib from 'zlib'
import { MeshoptSimplifier as MS } from 'meshoptimizer/simplifier'; import { MeshoptEncoder as ME } from 'meshoptimizer/encoder'
const F = 48, ici = process.env.ONE || new URL('../../', import.meta.url).pathname, dst = process.argv[2]
await MS.ready; await ME.ready

/* ---------- the rooms: which scene, turned by cap so that its back is against a wall, and what stands around ---------- */
// The walls are at the back, y, and on the left, -x. mur: a hole in the back wall [x0, x1, z0, z1], in the room's own frame. plus: [kind, x, y, ...], from the corner of the two walls, x to the right, y towards us
const PIECES = [
  { n: 'jouets', gauche: 1050, plus: [['lit', 30, 20, 960, 1960], ['cadre', 1700, 1250, 520, 620], ['lampe', 1240, 230]] },
  { n: 'poussiere', plus: [['fauteuil', 260, 420, 35], ['cadre', 260, 1300, 620, 460]] },
  { n: 'lave_vaisselle', plus: [['cadre', 260, 1500, 380, 480]] },
  { n: 'linge', plus: [['etagere', 1750, 1450, 700], ['etagere', 1750, 1750, 700]] },
  { n: 'tables', plus: [['cadre', 500, 1300, 900, 600], ['plante', 260, 300]] },
  { n: 'machines', cap: 90, plus: [['etagere', 700, 1500, 1100], ['plante', 260, 300]] },
  { n: 'vitres', mur: true, plus: [['plante', 330, 330]] },
  { n: 'canape', cap: 90, plus: [['cadre', 900, 1250, 1000, 640], ['lampe', 330, 330]] },
  { n: 'placards', plus: [['cadre', 260, 1300, 460, 560]] },
  { n: 'chaussures', plus: [['banc', 200, 200, 900], ['cadre', 330, 1350, 420, 520]] },
  { n: 'portee', cap: 90, plus: [['cadre', 700, 1300, 820, 560], ['plante', 280, 280]] },
]

/* ---------- what the page knows: the bodies of the robot, and where each link and each thing is, all along each gesture ---------- */
const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage()
g.on('pageerror', e => console.log('!', e.message)); await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE', { timeout: 25000 })
const brut = await g.evaluate(async (noms, F) => {
  const { C, LI, nomL } = ONE, V = await ONE.cartes(), b64 = a => { const u = new Uint8Array(a.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s) }
  // the links that count: the cables go with the link they start from
  const VUS = ['chassis', 's2_1', 's3_1', 'bras', 'avant_bras', 'poignet', 'paume', 'doigt'], lien = LI.map((l, i) => { while (!VUS.includes(LI[i].n)) i = LI[i].p; return VUS.indexOf(LI[i].n) }), W0 = V.pose({ j1: 0, j2: 0, j3: 60, j4: -120, j5: 0, j6: 0, j7: 26 }, LI.map(l => l.W.clone()))
  const corps = C.map(b => {
    const G = b.lot.geometry, n1 = b.lot.niv[1], o = b.lot._multiDrawBytesPerElement, i0 = n1[0][b.id] / o, nb = n1[1][b.id], ix = G.index.array.slice(i0, i0 + nb), map = new Map(), I = new Uint32Array(nb), P = [], N = [], L = []
    const M = W0[nomL[VUS[lien[b.l]]]].clone().invert().multiply(W0[b.l]).multiply(b.loc), v = b.c.clone(), A = G.attributes
    for (let i = 0; i < nb; i++) { const k = ix[i]; if (!map.has(k)) { map.set(k, P.length / 3); v.fromBufferAttribute(A.position, k).applyMatrix4(M); P.push(v.x, v.y, v.z); v.fromBufferAttribute(A.normal, k).transformDirection(M); N.push(v.x, v.y, v.z); L.push(A.lum.getY(k)) } I[i] = map.get(k) }
    return { f: b.f, l: lien[b.l], c: b.c0, m: b.mat === 2 ? 1 : 0, fil: b.fil, P: b64(new Float32Array(P)), N: b64(new Float32Array(N)), L: b64(new Float32Array(L)), I: b64(I) }
  })
  const PLI = V.pose({ j1: 180, j2: 0, j3: 111.7, j4: -130, j5: -100, j6: -90, j7: 0 }, LI.map(l => l.W.clone())), pli = VUS.map(v => [...PLI[nomL[v]].elements]), M = LI[0].W.clone(), B = M.clone(), gestes = {}
  for (const n of noms) {
    const { foule } = V.CARTES[n]; if (foule) Object.assign(V.CARTES[n], { outil: foule, plus: null })      // real cloth in the card, a towel that keeps its shape here
    const c = await V.monte(n), T = [], de = c.de || 0, mobiles = c.g.children.filter(m => m !== c.o), avant = mobiles.map(m => m.rotation.z), Q = []
    c.bouge?.(.37, 1000, [0, 0, 0], LI[nomL.paume].BL); const porte = n === 'placards' ? mobiles.findIndex((m, i) => m.rotation.z !== avant[i]) : -1
    for (let k = 0; k < F; k++) {
      const u = de + (1 - de) * k / (F - 1), e = V.etat(c, u), W = V.pose(e.q, LI.map(l => l.W.clone())); B.makeRotationZ(e.b[2] * Math.PI / 180).setPosition(e.b[0], e.b[1], 0)
      for (const v of VUS) T.push(...M.copy(B).multiply(W[nomL[v]]).elements)
      if (c.o) T.push(...V.tenu(c, e.g, B.clone().multiply(W[nomL.paume]), M, u).elements); else T.push(...M.identity().elements)
      if (porte >= 0) { c.bouge(u, 1000, e.b, LI[nomL.paume].BL); const m = mobiles[porte]; m.updateMatrix(); T.push(...m.matrix.elements) } else T.push(...M.identity().elements)
      Q.push(['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'].map(j => e.q[j]))
    }
    gestes[n] = { T, Q, s: c.s || 3, decor: c.decor, outil: c.outil, porte }
  }
  return { corps, gestes, pli }
}, PIECES.map(p => p.n), F)
await b.close()
const de64 = (T, s) => { const b = Buffer.from(s, 'base64'); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)) }

/* ---------- meshes: { P, N, C (r g b lum, 0 to 1), M (metal), I } ---------- */
const hexa = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255)
function soude(M, pas = .05) {      // the same vertex only once
  const n = M.P.length / 3, vus = new Map(), map = new Uint32Array(n), P = [], N = [], C = [], K = []
  for (let i = 0; i < n; i++) { const k = [0, 1, 2].map(a => Math.round(M.P[i * 3 + a] / pas)).join() + [0, 1, 2].map(a => Math.round(M.N[i * 3 + a] * 3)).join() + Math.round(M.C[i * 4] * 64) + ',' + Math.round(M.C[i * 4 + 2] * 64); let v = vus.get(k); if (v === undefined) { vus.set(k, v = P.length / 3); for (let a = 0; a < 3; a++) { P.push(M.P[i * 3 + a]); N.push(M.N[i * 3 + a]) } for (let a = 0; a < 4; a++) C.push(M.C[i * 4 + a]); K.push(M.M ? M.M[i] : 0) } map[i] = v }
  return { P, N, C, M: K, I: M.I.map(i => map[i]) }
}
const unit = l => { const M = { P: [], N: [], C: [], M: [], I: [] }; for (const m of l) { const o = M.P.length / 3; for (const k of 'PNCM') for (const x of m[k]) M[k].push(x); for (const i of m.I) M.I.push(i + o) } return M }
function allege(M, cible, err, options = []) {
  if (M.I.length / 3 <= cible) return M
  const n = M.P.length / 3, A = new Float32Array(n * 6); for (let i = 0; i < n; i++) { A[i * 6] = M.N[i * 3]; A[i * 6 + 1] = M.N[i * 3 + 1]; A[i * 6 + 2] = M.N[i * 3 + 2]; A[i * 6 + 3] = M.C[i * 4]; A[i * 6 + 4] = M.C[i * 4 + 1]; A[i * 6 + 5] = M.C[i * 4 + 2] }
  const [ix] = MS.simplifyWithAttributes(new Uint32Array(M.I), new Float32Array(M.P), 3, A, 6, [.25, .25, .25, .6, .6, .6], null, Math.round(cible) * 3, err, options); return serre({ ...M, I: [...ix] })
}
function grossier(M, cible) { if (M.I.length / 3 <= cible) return M; const [ix] = MS.simplifySloppy(new Uint32Array(M.I), new Float32Array(M.P), 3, null, Math.round(cible) * 3, 1); return serre({ ...M, I: [...ix] }) }
function serre(M) {      // drops the vertices nobody uses
  const map = new Map(), R = { P: [], N: [], C: [], M: [], I: [] }
  for (const i of M.I) { let v = map.get(i); if (v === undefined) { map.set(i, v = R.P.length / 3); R.P.push(...M.P.slice(i * 3, i * 3 + 3)); R.N.push(...M.N.slice(i * 3, i * 3 + 3)); R.C.push(...M.C.slice(i * 4, i * 4 + 4)); R.M.push(M.M[i]) } R.I.push(v) } return R
}
const aire = M => { let s = 0; for (let t = 0; t < M.I.length; t += 3) { const [a, b, c] = [0, 1, 2].map(k => M.I[t + k] * 3), u = [0, 1, 2].map(k => M.P[b + k] - M.P[a + k]), v = [0, 1, 2].map(k => M.P[c + k] - M.P[a + k]); s += Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2 } return s }

/* ---------- the robot, link by link ---------- */
const PARTS = 8, corps = brut.corps.map(b => { const P = de64(Float32Array, b.P), L = de64(Float32Array, b.L), c = hexa(b.c), n = L.length, C = new Float32Array(n * 4); for (let i = 0; i < n; i++) C.set([...c, L[i]], i * 4); return { ...b, P, N: de64(Float32Array, b.N), C, M: new Float32Array(n).fill(b.m), I: de64(Uint32Array, b.I) } })
const taille = b => { let r = 0; const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < b.P.length; i++) { lo[i % 3] = Math.min(lo[i % 3], b.P[i]); hi[i % 3] = Math.max(hi[i % 3], b.P[i]) } for (let k = 0; k < 3; k++) r = Math.max(r, hi[k] - lo[k]); return r }
const robot = (mini, cible, err) => {
  const parts = Array.from({ length: PARTS }, (_, l) => { const s = corps.filter(b => b.l === l && taille(b) > mini); return s.length ? soude(unit(s)) : null }), S = parts.map(m => m ? Math.sqrt(aire(m)) * (1 + .4 * (parts.indexOf(m) > 2)) : 0), tot = S.reduce((a, b) => a + b, 0)
  return parts.map((m, l) => m && [l, allege(m, cible * S[l] / tot, err, ['Prune', 'Permissive'])]).filter(Boolean)
}
const N = +process.env.N0 || 22000
// from a little further, the shells and what shows of the base, without what is inside. Each triangle is flat: the page finds its normal while it draws (plat), so that a point shared by several triangles is worked out once, five times less work for the same picture
const partage = M => { const vus = new Map(), R = { P: [], N: [], C: [], M: [], I: [] }; for (let t = 0; t < M.I.length; t += 3) { const q = [0, 1, 2].map(k => { const i = M.I[t + k], c = [...M.P.slice(i * 3, i * 3 + 3).map(x => Math.round(x * 5)), ...M.C.slice(i * 4, i * 4 + 4).map(x => Math.round(x * 255)), M.M[i]].join(); let v = vus.get(c); if (v === undefined) { vus.set(c, v = R.P.length / 3); R.P.push(...M.P.slice(i * 3, i * 3 + 3)); R.N.push(...M.N.slice(i * 3, i * 3 + 3)); R.C.push(...M.C.slice(i * 4, i * 4 + 4)); R.M.push(M.M[i]) } return v }); if (q[0] !== q[1] && q[1] !== q[2] && q[2] !== q[0]) R.I.push(...q) } return R }
const DEHORS = /^(s1_|s2_[12]$|s3_[12]$|couvercle|support_hub|capot|bras|avant_bras|poignet$|paume$|doigt$|gant|cables_|faisceau_|cable_|embase_lidar|relais|fusibles|sangles|servo_|barre_acier|mecanisme_j|chassis|lest|cassette|platine|berceau|batterie|equerre|roue$|calculateur|arret_urgence|lidar|moteur_j[123]|camera_scene|porte_fusibles)/
const clair = (M, k = 1) => { for (let i = 0; i < M.C.length; i++) M.C[i] = i % 4 === 3 ? Math.max(.72, M.C[i]) : k * M.C[i]; return M }
// a wheel is 5,800 triangles of rollers: from there a drum, its rollers one lighter, one darker, with a light hub on both sides
function roue(x, y) {
  const M = { P: [], N: [], C: [], M: [], I: [] }, n = 14, Y = [y - 19, y + 19], V = (r, a, h, c) => { M.P.push(x + r * Math.cos(a), h, 48 + r * Math.sin(a)); M.N.push(0, 1, 0); M.C.push(...c, 1); M.M.push(0); return M.P.length / 3 - 1 }, T = (...i) => M.I.push(...i)
  for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, b = (i + 1) / n * 2 * Math.PI, c = hexa(i % 2 ? '#2a2c31' : '#565a62'), q = [V(48, a, Y[0], c), V(48, b, Y[0], c), V(48, b, Y[1], c), V(48, a, Y[1], c)]; T(q[0], q[1], q[2], q[0], q[2], q[3]); for (const [h, s] of [[Y[0], -1], [Y[1], 1]]) { T(V(48, a, h, c), V(48, b, h, c), V(0, 0, h, c)); if (i % 2) { const g = hexa('#c4c8ce'), d = 2 * Math.PI / n; T(V(25, a - d, h + s, g), V(25, b, h + s, g), V(0, 0, h + s, g)) } } }
  return M
}
const FILS = /^(cables?_|faisceau_)/
const milieu = cible => {      // the shells and the cables apart: together the cables, thin, are the first to go
  const lot = f => Array.from({ length: PARTS }, (_, l) => { const s = corps.filter(b => b.l === l && b.f !== 'roue' && DEHORS.test(b.f) && FILS.test(b.f) === f); return s.length ? soude(unit(s)) : null }), moins = (parts, cible) => { const S = parts.map(m => m ? Math.sqrt(aire(m)) : 0), tot = S.reduce((a, b) => a + b, 0); return parts.map((m, l) => m && allege(m, cible * S[l] / tot, .04, ['Prune', 'Permissive'])) }
  const A = moins(lot(false), cible * .7), B = moins(lot(true), cible * .3)
  return A.map((m, l) => { const t = [m, B[l], ...(l ? [] : [[-250, -102], [250, -102], [-250, 102], [250, 102]].map(p => roue(...p)))].filter(Boolean); return t.length && [l, clair(partage(unit(t)))] }).filter(Boolean)
}
// from very far, simple solids: each half of the S is an arc, measured on its shells with One folded, when they all make one ring around (0, 462); the arm is made of boxes, along each piece
const points = (l, re, W) => { const R = []; for (const b of corps) if (b.l === l && re.test(b.f)) for (let i = 0; i < b.P.length; i += 3) { const [x, y, z] = [b.P[i], b.P[i + 1], b.P[i + 2]]; R.push(W ? [0, 1, 2].map(k => W[k] * x + W[4 + k] * y + W[8 + k] * z + W[12 + k]) : [x, y, z]) } return R }, part = (l, q) => { const s = [...l].sort((a, b) => a - b); return s[Math.floor(q * (s.length - 1))] }
const OR = hexa('#ff5a1f'), BLANC = hexa('#f3f2ef'), NOIR = hexa('#2a2c31')
function pave(o, X, Y, Z, [x0, x1, y0, y1, z0, z1], c) { const M = boite(x0, x1, y0, y1, z0, z1, c), f = (A, d) => { for (let i = 0; i < A.length; i += 3) { const [a, b, e] = [A[i], A[i + 1], A[i + 2]]; for (let k = 0; k < 3; k++) A[i + k] = d * o[k] + a * X[k] + b * Y[k] + e * Z[k] } }; f(M.P, 1); f(M.N, 0); for (let i = 3; i < M.C.length; i += 4) M.C[i] = 1; return M }
function arc(l, re) {
  const W = brut.pli[l], inv = ([x, y, z], d = 1) => { const p = [x - d * W[12], y - d * W[13], z - d * W[14]]; return [0, 1, 2].map(k => W[k * 4] * p[0] + W[k * 4 + 1] * p[1] + W[k * 4 + 2] * p[2]) }, Q = points(l, re, W).map(([x, y, z]) => ({ a: Math.atan2(z - 462, x), r: Math.hypot(x, z - 462), y })), tri = Q.map(q => q.a).sort((a, b) => a - b); let trou = tri[0] + 2 * Math.PI - tri.at(-1), a0 = tri[0]; for (let i = 1; i < tri.length; i++) if (tri[i] - tri[i - 1] > trou) { trou = tri[i] - tri[i - 1]; a0 = tri[i] }
  const e = 2 * Math.PI - trou, n = Math.max(4, Math.round(e / .3)), y0 = part(Q.map(q => q.y), .02), y1 = part(Q.map(q => q.y), .98), M = { P: [], N: [], C: [], M: [], I: [] }, V = (a, r, y, N, c) => { M.P.push(...inv([r * Math.cos(a), y, 462 + r * Math.sin(a)])); M.N.push(...inv(N, 0)); M.C.push(...c, 1); M.M.push(0); return M.P.length / 3 - 1 }
  const R = Array.from({ length: n + 1 }, (_, i) => { const l = Q.filter(q => Math.abs(((q.a - a0 + 7 * Math.PI) % (2 * Math.PI)) - Math.PI - e * i / n) < e / n).map(q => q.r); return [part(l, .03), part(l, .97)] })
  for (let i = 0; i < n; i++) { const a = a0 + e * i / n, b = a0 + e * (i + 1) / n, [p, q] = [R[i], R[i + 1]], face = (l, c, N) => { const k = l.map(([a, r, y]) => V(a, r, y, N || [Math.cos(a) * (r > 261 ? 1 : -1), 0, Math.sin(a) * (r > 261 ? 1 : -1)], c)); M.I.push(k[0], k[1], k[2], k[0], k[2], k[3]) }
    face([[a, p[1], y0], [b, q[1], y0], [b, q[1], y1], [a, p[1], y1]], BLANC); face([[a, p[0], y0], [b, q[0], y0], [b, q[0], y1], [a, p[0], y1]], BLANC)
    for (const [y, s] of [[y0, -1], [y1, 1]]) { face([[a, p[0], y], [b, q[0], y], [b, q[1], y], [a, p[1], y]], BLANC, [0, s, 0]); face([[a, 239, y + 3 * s], [b, 239, y + 3 * s], [b, 262, y + 3 * s], [a, 262, y + 3 * s]], OR, [0, s, 0]) } }
  return M
}
function barre(l, re, c = BLANC) {      // a box along the longest direction of these bodies
  const P = points(l, re), n = P.length, m = [0, 1, 2].map(k => P.reduce((s, p) => s + p[k], 0) / n), K = [0, 1, 2].map(i => [0, 1, 2].map(j => P.reduce((s, p) => s + (p[i] - m[i]) * (p[j] - m[j]), 0) / n)); let X = [1, .7, .4]; for (let k = 0; k < 60; k++) { X = K.map(r => r.reduce((s, x, i) => s + x * X[i], 0)); const l = Math.hypot(...X); X = X.map(x => x / l) }
  const h = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].sort((a, b) => Math.abs(a.reduce((s, x, i) => s + x * X[i], 0)) - Math.abs(b.reduce((s, x, i) => s + x * X[i], 0)))[0], cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], u = cr(X, h), L = Math.hypot(...u), Y = u.map(x => x / L), Z = cr(X, Y), d = A => { const v = P.map(p => A.reduce((s, x, i) => s + x * p[i], 0)); return [part(v, .01), part(v, .99)] }
  return pave([0, 0, 0], X, Y, Z, [...d(X), ...d(Y), ...d(Z)], c)
}
const facettes = M => { const R = { P: [], N: [], C: [], M: [], I: [] }; for (let t = 0; t < M.I.length; t += 3) { const q = [0, 1, 2].map(k => M.I[t + k]), p = q.map(i => M.P.slice(i * 3, i * 3 + 3)), u = [0, 1, 2].map(k => p[1][k] - p[0][k]), v = [0, 1, 2].map(k => p[2][k] - p[0][k]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n); if (l < 1e-6) continue; q.forEach((i, k) => { R.I.push(R.P.length / 3); R.P.push(...p[k]); R.N.push(...n.map(x => x / l)); R.C.push(...M.C.slice(i * 4, i * 4 + 4)); R.M.push(M.M[i]) }) } return R }
const loin = () => { const base = corps.filter(b => !b.l && /^(chassis|lest|cassette|batterie|platine|berceau|roue$|equerre|arret_urgence|lidar|porte_fusibles|calculateur)/.test(b.f)); return [[0, unit([clair(facettes(grossier(soude(unit(base)), 230)), .62), arc(0, /^s1_/)])], [1, arc(1, /^s2_[12]$/)], [2, arc(2, /^s3_[12]$/)], [3, barre(3, /^bras/)], [4, barre(4, /^avant_bras/)], [5, barre(5, /^poignet$/)], [6, unit([barre(6, /^paume$/), barre(6, /^gant/, NOIR)])], [7, barre(7, /^gant/, NOIR)]] }
const LOTS = {}

/* ---------- the rooms ---------- */
function lis(f) {      // the format of source/film/decors.py
  const b = zlib.gunzipSync(fs.readFileSync(ici + f)); let q = 4 + b.readUInt32LE(0); const res = {}, lit = (T, n) => { const a = new T(b.buffer.slice(b.byteOffset + q, b.byteOffset + q + n * T.BYTES_PER_ELEMENT)); q += a.byteLength; return a }
  for (const h of JSON.parse(b.subarray(4, q))) {
    const P = lit(Int16Array, h.nv * 4), N = lit(Int8Array, h.nv * 4), C = lit(Uint8Array, h.nv * 4), I = lit(Uint16Array, h.ni); q += -q & 3
    res[h.n] = h.p.map(([x, y, z, d, i0, nb]) => { const M = { P: new Array(h.nv * 3), N: new Array(h.nv * 3), C: Array.from(C, v => v / 255), M: new Array(h.nv).fill(0), I: [...I.subarray(i0, i0 + nb)] }; for (let i = 0; i < h.nv; i++) for (let k = 0; k < 3; k++) { M.P[i * 3 + k] = P[i * 4 + k] * h.e; M.N[i * 3 + k] = N[i * 4 + k] / 127 } return { M: serre(M), piv: [x, y, z], d } })
  }
  return res
}
const FILM = lis('film.bin'), CHOSES = ['balle', 'chaussure', 'serviette', 'telecommande', 'tasse'], decale = (M, [x, y, z]) => { for (let i = 0; i < M.P.length; i += 3) { M.P[i] += x; M.P[i + 1] += y; M.P[i + 2] += z } return M }
const tourne = (M, cap, x = 0, y = 0, z = 0) => { const c = Math.cos(cap * Math.PI / 180), s = Math.sin(cap * Math.PI / 180); for (const A of [M.P, M.N]) for (let i = 0; i < A.length; i += 3) { const a = A[i], b = A[i + 1]; A[i] = a * c - b * s; A[i + 1] = a * s + b * c } return decale(M, [x, y, z]) }
// simple solids
const W = [.93, .93, .935], W1 = [.86, .865, .875], W2 = [.76, .77, .785], W3 = [.6, .615, .64]
function boite(x0, x1, y0, y1, z0, z1, c = W, l = 1) { const M = { P: [], N: [], C: [], M: [], I: [] }; for (const [a, s] of [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]]) { const o = M.P.length / 3, u = (a + 1) % 3, v = (a + 2) % 3, lo = [x0, y0, z0], hi = [x1, y1, z1]; for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { const p = []; p[a] = s > 0 ? hi[a] : lo[a]; p[u] = i ? hi[u] : lo[u]; p[v] = j ? hi[v] : lo[v]; M.P.push(...p); const n = [0, 0, 0]; n[a] = s; M.N.push(...n); M.C.push(...c, a === 2 && s < 0 ? .6 : l * (p[2] < z0 + 1 && a < 2 ? .8 : 1)); M.M.push(0) } M.I.push(...(s > 0 ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]).map(k => k + o)) } return M }
function rond(x, y, prof, c = W, n = 14) { const M = { P: [], N: [], C: [], M: [], I: [] }; for (let k = 0; k + 1 < prof.length; k++) { const [r0, z0] = prof[k], [r1, z1] = prof[k + 1], o = M.P.length / 3, L = Math.hypot(r1 - r0, z1 - z0) || 1; for (let i = 0; i <= n; i++) { const a = i / n * 2 * Math.PI, C = Math.cos(a), S = Math.sin(a); for (const [r, z] of [[r0, z0], [r1, z1]]) { M.P.push(x + r * C, y + r * S, z); M.N.push((z1 - z0) / L * C, (z1 - z0) / L * S, -(r1 - r0) / L); M.C.push(...c, .95); M.M.push(0) } } for (let i = 0; i < n; i++) { const a = o + 2 * i; M.I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3) } } return M }
Object.assign(LOTS, { robot0: robot(9, N, .02), robot1: milieu(5500), robot2: loin() })
const MEUBLES = {      // x: from the left wall, y: from the back wall, towards us
  lit: (x, y, L, l) => [boite(x, x + L, y, y + 60, 0, 900, W1), boite(x + 20, x + L - 20, y + 60, y + l, 90, 300, W2), boite(x + 30, x + L - 30, y + 64, y + l - 10, 300, 470, W), boite(x + 24, x + L - 24, y + 620, y + l + 4, 320, 500, W1), boite(x + 110, x + L / 2 - 50, y + 110, y + 480, 470, 590, W), boite(x + L / 2 + 50, x + L - 110, y + 110, y + 480, 470, 590, W)],
  cadre: (x, z, L, h) => [boite(x, x + L, 0, 34, z, z + h, W2), boite(x + 34, x + L - 34, 30, 40, z + 34, z + h - 34, W)],
  lampe: (x, y) => [rond(x, y, [[0, 0], [150, 0], [150, 22], [14, 26], [14, 1320], [0, 1320]], W2), rond(x, y, [[210, 1260], [150, 1560], [0, 1560]], W, 18)],
  plante: (x, y) => [rond(x, y, [[0, 0], [120, 0], [160, 300], [140, 300], [130, 260], [0, 260]], W1, 18), ...Array.from({ length: 9 }, (_, i) => { const a = i * 2.4, r = 90 + 50 * (i % 3), h = 560 + 95 * (i % 4), M = rond(0, 0, [[0, 0], [62, h * .35], [48, h * .7], [0, h]], W2, 5); for (let k = 0; k < M.P.length; k += 3) { const u = M.P[k + 2] / h; M.P[k] += x + Math.cos(a) * r * 1.7 * u * u; M.P[k + 1] = M.P[k + 1] * .4 + y + Math.sin(a) * r * 1.7 * u * u; M.P[k + 2] = 230 + M.P[k + 2] * (1 - .12 * u) } return M })],
  etagere: (x, z, L) => [boite(x, x + L, 0, 240, z, z + 30, W1), ...Array.from({ length: Math.floor(L / 150) }, (_, i) => boite(x + 40 + i * 150, x + 140 + i * 150 - 20 * (i % 3), 40, 190, z + 30, z + 130 + 60 * (i % 3), [W, W1, W2][i % 3]))],
  fauteuil: (x, y, a) => [boite(-380, 380, -370, 370, 110, 400, W), boite(-380, 380, 200, 390, 400, 860, W), boite(-420, -270, -370, 380, 110, 600, W1), boite(270, 420, -370, 380, 110, 600, W1)].map(m => { const M = tourne(m, a, x + 200, -(y + 100)); for (let k = 1; k < M.P.length; k += 3) { M.P[k] *= -1; M.N[k] *= -1 } M.I = M.I.map((_, i) => M.I[i - i % 3 + [0, 2, 1][i % 3]]); return M }),
  banc: (x, y, L) => [boite(x, x + L, y - 160, y + 200, 400, 450, W1), boite(x + 40, x + 90, y - 140, y + 180, 0, 400, W2), boite(x + L - 90, x + L - 40, y - 140, y + 180, 0, 400, W2)],
}
const TEX = 96, ombres = Buffer.alloc(TEX * TEX * PIECES.length), infos = []
function tache(l, [x0, x1, y0, y1], out) {      // the shadow of the furniture on the floor: what stands above it, the lower the darker, blurred
  const A = new Float32Array(TEX * TEX), S = 500000
  for (const M of l) { let t = 0; for (let i = 0; i < M.I.length; i += 3) { const [a, b, c] = [0, 1, 2].map(k => M.I[i + k] * 3), u = [0, 1, 2].map(k => M.P[b + k] - M.P[a + k]), v = [0, 1, 2].map(k => M.P[c + k] - M.P[a + k]), n = Math.min(4000, Math.ceil(Math.abs(u[0] * v[1] - u[1] * v[0]) / 2 / 220) + 1); for (let j = 0; j < n; j++) { let r = (t = (t + .61803398875) % 1), s = (j * .7548776662 + i * .13) % 1; if (r + s > 1) { r = 1 - r; s = 1 - s } const X = M.P[a] + r * u[0] + s * v[0], Y = M.P[a + 1] + r * u[1] + s * v[1], Z = M.P[a + 2] + r * u[2] + s * v[2], px = Math.floor((X - x0) / (x1 - x0) * TEX), py = Math.floor((Y - y0) / (y1 - y0) * TEX); if (Z < 4 || px < 0 || py < 0 || px >= TEX || py >= TEX) continue; const k = py * TEX + px; A[k] = Math.max(A[k], Math.exp(-Z / 420)) } } }
  const flou = (A, r) => { let B = A; for (let p = 0; p < 3; p++) for (const d of [1, TEX]) { const D = new Float32Array(TEX * TEX); for (let y = 0; y < TEX; y++) for (let x = 0; x < TEX; x++) { let s = 0; const c = d === 1 ? x : y; for (let k = -r; k <= r; k++) { const j = Math.min(TEX - 1, Math.max(0, c + k)); s += B[d === 1 ? y * TEX + j : j * TEX + x] } D[y * TEX + x] = s / (2 * r + 1) } B = D } return B }, a = flou(A, 1), b = flou(A, 4)
  for (let i = 0; i < TEX * TEX; i++) out[i] = Math.round(255 * Math.min(1, .62 * a[i] + .55 * b[i]))
}
// parts: 0 to 7 the links, 8 the thing in the hand, 9 the door, 10 what does not move, which has no table
const table = new Int16Array(PIECES.length * F * 10 * 12), ordre = [0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14]      // three rows of four, per part, per frame, per gesture. The turn by 1 / 16384, the place by 1 / 8 mm
for (const [i, R] of PIECES.entries()) {
  const G = brut.gestes[R.n], cap = R.cap || 0, D = lis(`cartes/${G.decor}.bin`)[G.decor], fixe = [], porte = []
  D.forEach(({ M, piv }, k) => k === G.porte ? porte.push(M) : fixe.push(decale(M, piv)))
  const objet = G.outil && (G.outil[0] === '@' ? FILM[CHOSES[+G.outil[1]]] : lis(`cartes/${G.outil}.bin`)[G.outil]).map(({ M, piv }) => decale(M, piv))
  // where everything is, once turned
  const c = Math.cos(cap * Math.PI / 180), s = Math.sin(cap * Math.PI / 180), box = [1e9, -1e9, 1e9, -1e9], voit = (x, y) => { box[0] = Math.min(box[0], x); box[1] = Math.max(box[1], x); box[2] = Math.min(box[2], y); box[3] = Math.max(box[3], y) }; for (const M of fixe) { if (cap) tourne(M, cap); for (let k = 0; k < M.P.length; k += 3) voit(M.P[k], M.P[k + 1]) }
  const mil = [0, 0]; for (let k = 0; k < F; k++) for (let q = 0; q < 10; q++) {
    const e = G.T.slice((k * 10 + q) * 16, (k * 10 + q + 1) * 16), m = [...e]; if (q < 9 || R.n === 'placards') for (const a of [0, 4, 8, 12]) { m[a] = e[a] * c - e[a + 1] * s; m[a + 1] = e[a] * s + e[a + 1] * c }
    if (!q) { voit(m[12] - 360, m[13] - 360); voit(m[12] + 360, m[13] + 360); mil[0] += m[12] / F; mil[1] += m[13] / F }
    for (let a = 0; a < 12; a++) table[((i * F + k) * 10 + q) * 12 + a] = Math.round(m[ordre[a]] * (a % 4 === 3 ? 8 : 16384))
  }
  // the room around it: the back wall touches the furniture, the left one keeps its distance
  const y1 = R.mur ? 640 : box[3] + 20, larg = Math.max(2700, box[1] - box[0] + 420), prof = Math.max(2500, y1 - box[2] + 200), x0 = (box[0] + box[1] - larg) / 2 - (R.gauche || 0), x1 = x0 + larg + (R.gauche || 0), y0 = y1 - prof, H = 2250, e = 60, B = [.955, .958, .965], A = [.9, .905, .915]
  const murs = R.mur ? [boite(x0, -540, y1 - 40, y1 + e, 0, H, B), boite(980, x1, y1 - 40, y1 + e, 0, H, B), boite(-540, 980, y1 - 40, y1 + e, 0, 455, B), boite(-540, 980, y1 - 40, y1 + e, 2180, H, B)] : [boite(x0, x1, y1, y1 + e, 0, H, B)]; murs.push(boite(x0 - e, x0, y0, y1 + e, 0, H, A))
  const autour = (R.plus || []).flatMap(([k, ...a]) => MEUBLES[k](...a)).map(M => { for (let k = 1; k < M.P.length; k += 3) { M.P[k] = y1 - M.P[k]; M.N[k] *= -1 } M.I = M.I.map((_, j) => M.I[j - j % 3 + [0, 2, 1][j % 3]]); return decale(M, [x0, 0, 0]) })
  tache([...fixe, ...autour], [x0, x1, y0, y1], ombres.subarray(i * TEX * TEX))
  const lourd = soude(unit(fixe), .1), salle = unit([allege(lourd, R.t || 2600, .012, ['Prune', 'Permissive']), ...murs, ...autour])
  LOTS['salle_' + R.n] = [[10, salle]]; if (porte.length) LOTS['salle_' + R.n].push([9, allege(soude(unit(porte), .1), 500, .02)])
  LOTS['objet_' + R.n] = objet ? [[8, allege(soude(unit(objet), .05), 320, .05, ['Prune', 'Permissive'])]] : []
  if (objet) LOTS['loin_' + R.n] = [[8, grossier(soude(unit(objet), .05), 60)]]
  infos.push({ n: R.n, s: G.s, sol: [x0, x1, y0, y1].map(Math.round), mil: mil.map(Math.round), q: i ? undefined : G.Q.map(q => q.map(x => +x.toFixed(3))) })
}

/* ---------- the file: a head in JSON, then the meshes, the tables and the shadows ---------- */
const tete = { F, TEX, pieces: infos, lots: {} }, bouts = [], met = a => bouts.push(Buffer.from(a.buffer, a.byteOffset, a.byteLength))
for (const [n, parts] of Object.entries(LOTS)) {
  const nv = parts.reduce((s, [, M]) => s + M.P.length / 3, 0), ni = parts.reduce((s, [, M]) => s + M.I.length, 0), P = new Int16Array(nv * 4), A = new Uint8Array(nv * 8), I = new Uint16Array(ni + ni % 2); if (nv > 65535) throw Error(n + ' ' + nv)
  let max = 1; for (const [, M] of parts) for (const x of M.P) max = Math.max(max, Math.abs(x)); const e = max / 32767; let v = 0, k = 0
  for (const [l, M] of parts) { for (const i of M.I) I[k++] = i + v; for (let i = 0; i < M.P.length / 3; i++, v++) { for (let a = 0; a < 3; a++) { P[v * 4 + a] = Math.round(M.P[i * 3 + a] / e); A[v * 8 + a] = Math.round(M.N[i * 3 + a] * 127) & 255; A[v * 8 + 4 + a] = Math.round(255 * M.C[i * 4 + a]) } P[v * 4 + 3] = l; A[v * 8 + 3] = Math.round(M.M[i] * 127); A[v * 8 + 7] = Math.round(255 * Math.min(1, M.C[i * 4 + 3] > 1 ? M.C[i * 4 + 3] / 255 : M.C[i * 4 + 3])) } }
  const J = Uint32Array.from(I.subarray(0, ni)), [ordre, reste] = ME.reorderMesh(J, true, false), P2 = new Int16Array(reste * 4), A2 = new Uint8Array(reste * 8); for (let i = 0; i < nv; i++) { const j = ordre[i]; if (j < reste) { P2.set(P.subarray(i * 4, i * 4 + 4), j * 4); A2.set(A.subarray(i * 8, i * 8 + 8), j * 8) } } I.set(J)      // in the order in which the graphics card finds most points already worked out
  tete.lots[n] = { nv: reste, ni, e, ...(n === 'robot1' && { plat: 1 }) }; met(P2); met(A2); met(I); console.log(n.padEnd(22), ni / 3 | 0, 'triangles', reste, 'points')
}
met(table); met(ombres)
const J = Buffer.from(JSON.stringify(tete)), n = Buffer.alloc(4), vide = Buffer.alloc(-(4 + J.length) & 3, 32); n.writeUInt32LE(J.length + vide.length)
const z = zlib.gzipSync(Buffer.concat([n, J, vide, ...bouts]), { level: 9 }); fs.writeFileSync(dst, z); console.log(z.length >> 10, 'KB'); process.exit(0)
