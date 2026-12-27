// A sock, as real cloth: a flat grid of N by M points that keep their distances (position based dynamics), pinched by the gripper, carried, then dropped onto what is in the bin.
// It is worked out as the scene goes, 60 pictures a second, always the same way: a picture only depends on u. In mm and seconds.
const N = 30, M = 8, n = N * M, PAS = 10, h = 1 / 60 / PAS, R = 6.5, FA = 3, FB = 2, E = 5.5      // R: how far a point stays from what it touches, FA, FB: how much finer it is drawn, E: half its thickness
const JAMBE = 150, TALON = 38, TOUR = 1.75, PIED = 142, LONG = JAMBE + TALON * TOUR + PIED, PINCE = 44      // the leg, the bend of the heel, the foot, and where it is pinched, from the top
const FACE = [[0, -11], [10, -1], [20, 10], [40, 31], [63, 49], [84, 70]], face = j => { const i = Math.max(1, FACE.findIndex(k => k[0] >= j)), [a, b] = [FACE[i - 1], FACE[i]]; return a[1] + (b[1] - a[1]) * (j - a[0]) / (b[0] - a[0]) }      // where the finger that moves is, for each j7, along z of the palm. The other one stays at -11

const lim = (x, a) => Math.min(a, Math.max(0, x))

export default function chaussette({ T, g, c, parts, paume, serre, matiere }) {
  const F = Math.round(c.s * 60), V3 = T.Vector3, v = new V3(), dim = (s, k) => {      // flat: x along the leg, y towards the toes
    const a = Math.min(Math.max(0, s - JAMBE) / TALON, TOUR), d = Math.max(0, s - JAMBE - TALON * TOUR), bout = Math.max(0, s - LONG + 34) / 34, l = (33 - 2 * Math.min(1, s / 40)) * Math.sqrt(1 - .94 * bout * bout), dos = 13 * Math.exp(-(((s - JAMBE - TALON * TOUR * .5) / 30) ** 2)), o = k * l - (k < 0 ? dos * -k : 0)
    const x = Math.min(s, JAMBE) + TALON * Math.sin(a) + d * Math.cos(a), y = TALON * (1 - Math.cos(a)) + d * Math.sin(a); return [x - o * Math.sin(a), y + o * Math.cos(a)]
  }
  const plat = []; for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) plat.push(dim(LONG * i / (N - 1), 2 * j / (M - 1) - 1))
  const L = []; const lie = (a, b, k) => L.push([a, b, Math.hypot(plat[a][0] - plat[b][0], plat[a][1] - plat[b][1]), k])
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * M + j; if (i < N - 1) lie(a, a + M, .02); if (j < M - 1) lie(a, a + 1, .02); if (i < N - 1 && j < M - 1) { lie(a, a + M + 1, .4); lie(a + 1, a + M, .4) } if (i < N - 2) lie(a, a + 2 * M, 5); if (j < M - 2) lie(a, a + 2, 4) }

  // what it falls on: the height of the bin and of the washing in it, every 6 mm
  const G = 6, K = 96, sol = new Float32Array(K * K), [cx, cy] = c.bac
  for (const m of parts[100]) { const p = m.geometry.attributes.position, ix = m.geometry.index, { start, count } = m.geometry.drawRange, t = [new V3(), new V3(), new V3()]
    for (let i = start; i < start + count; i += 3) { for (let k = 0; k < 3; k++) t[k].fromBufferAttribute(p, ix.getX(i + k)).add(m.position); const q = Math.max(1, Math.ceil(Math.max(t[0].distanceTo(t[1]), t[0].distanceTo(t[2]), t[1].distanceTo(t[2])) / 4))
      for (let a = 0; a <= q; a++) for (let b = 0; b <= q - a; b++) { v.copy(t[0]).multiplyScalar(q - a - b).addScaledVector(t[1], a).addScaledVector(t[2], b).divideScalar(q); const X = Math.round((v.x - cx) / G + K / 2), Y = Math.round((v.y - cy) / G + K / 2); if (X >= 0 && Y >= 0 && X < K && Y < K) sol[X * K + Y] = Math.max(sol[X * K + Y], v.z) } } }
  const haut = (x, y) => { const X = (x - cx) / G + K / 2, Y = (y - cy) / G + K / 2, i = Math.floor(X), j = Math.floor(Y); if (i < 0 || j < 0 || i > K - 2 || j > K - 2) return 0; const a = X - i, b = Y - j; return (sol[i * K + j] * (1 - a) + sol[(i + 1) * K + j] * a) * (1 - b) + (sol[i * K + j + 1] * (1 - a) + sol[(i + 1) * K + j + 1] * a) * b }

  // on the floor, where the hand will take it: its leg across the fingers
  const P = new Float32Array(3 * n), A = new Float32Array(3 * n), W = new Float32Array(n).fill(1), VI = new Float32Array(3 * n), but = new Float32Array(3 * n), avant = new Float32Array(3 * n), film = [], mains = [], main = k => mains[k] ??= paume(k / F).clone()
  const M0 = main(Math.round(c.pris[0] * F)), X0 = new V3(), Y0 = new V3(), Z0 = new V3(); M0.extractBasis(X0, Y0, Z0); const ou = new V3(-166.7, 0, 24).applyMatrix4(M0), ax = Math.hypot(Y0.x, Y0.y), ux = Y0.x / ax, uy = Y0.y / ax, s = c.sens || 1
  for (let i = 0; i < n; i++) { const x = plat[i][0] - PINCE, y = plat[i][1] * s, r = .93; P[3 * i] = ou.x + r * x * ux - r * y * uy; P[3 * i + 1] = ou.y + r * x * uy + r * y * ux; P[3 * i + 2] = 20 + 12 * Math.sin(x / 13 + y / 31) + 6 * Math.sin(y / 9 + x / 47) }
  let pris = null
  function pas(k) {      // from the picture k - 1 to k. Below 0 it only settles on the floor
    const u = k / F, tenu = k > 0 && u >= c.pris[0] && u < c.lache, q = tenu && main(k)
    if (tenu && !pris) { const inv = M0.clone().invert(); pris = []; for (let i = 0; i < n; i++) { v.set(P[3 * i], P[3 * i + 1], P[3 * i + 2]).applyMatrix4(inv); if (Math.abs(v.y) < 14 && v.z > -13 && v.z < 37) pris.push([i, v.x, v.y, v.z]) } }
    if (tenu) { const f = Math.min(37, face(serre(u)) - 2.5) + 9, r = Math.min(1, f / 46), pli = 23 * Math.sqrt(Math.max(0, 1 - r * r)); for (const [i, x, y, z] of pris) { const t = Math.min(1, Math.max(0, (z + 9) / 46)); v.set(x + pli * (1 - Math.abs(2 * t - 1)), y, -9 + (z + 9) * r).applyMatrix4(q); if (W[i]) { W[i] = 0; avant.set([P[3 * i], P[3 * i + 1], P[3 * i + 2]], 3 * i) } but[3 * i] = v.x; but[3 * i + 1] = v.y; but[3 * i + 2] = v.z } }
    else if (pris && u >= c.lache) for (const [i] of pris) W[i] = 1
    for (let e = 1; e <= PAS; e++) {
      A.set(P); for (let i = 0; i < n; i++) { const a = 3 * i; if (!W[i]) { for (let d = 0; d < 3; d++) P[a + d] = avant[a + d] + (but[a + d] - avant[a + d]) * e / PAS; continue } VI[a + 2] -= 9810 * h; for (let d = 0; d < 3; d++) { VI[a + d] *= 1 - 2.2 * h; P[a + d] += VI[a + d] * h } }
      for (const [a, b, l, m] of L) { const w = W[a] + W[b]; if (!w) continue; const i = 3 * a, j = 3 * b, x = P[j] - P[i], y = P[j + 1] - P[i + 1], z = P[j + 2] - P[i + 2], d = Math.sqrt(x * x + y * y + z * z) || 1e-6, f = (d - l) / d / (w + m), p = f * W[a], r = f * W[b]; P[i] += x * p; P[i + 1] += y * p; P[i + 2] += z * p; P[j] -= x * r; P[j + 1] -= y * r; P[j + 2] -= z * r }
      for (let i = 0; i < n; i++) { if (!W[i]) continue; const a = 3 * i, x = P[a], y = P[a + 1], H = haut(x, y); if (P[a + 2] >= H + R || P[a + 2] < H - 90) { if (P[a + 2] < R) P[a + 2] = R; continue }
        let nx = 0, ny = 0; if (H) { nx = -Math.max(-1.6, Math.min(1.6, (haut(x + 9, y) - haut(x - 9, y)) / 18)); ny = -Math.max(-1.6, Math.min(1.6, (haut(x, y + 9) - haut(x, y - 9)) / 18)) } const l = 1 / Math.sqrt(nx * nx + ny * ny + 1), d = Math.min(4, (H + R - P[a + 2]) * l); P[a] += nx * l * d; P[a + 1] += ny * l * d; P[a + 2] += l * d; const fr = .55; P[a] += (A[a] - P[a]) * fr; P[a + 1] += (A[a + 1] - P[a + 1]) * fr }
      for (let i = 0; i < 3 * n; i++) VI[i] = (P[i] - A[i]) / h
    }
    if (tenu) avant.set(but)
    if (u >= c.lache) for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { if (Math.abs((i / M | 0) - (j / M | 0)) < 4) continue; const a = 3 * i, b = 3 * j, x = P[b] - P[a], y = P[b + 1] - P[a + 1], z = P[b + 2] - P[a + 2], d = x * x + y * y + z * z; if (d > 121 || d < 1e-6) continue; const l = Math.sqrt(d), f = .3 * (11 - l) / l / 2; P[a] -= x * f; P[a + 1] -= y * f; P[a + 2] -= z * f; P[b] += x * f; P[b + 1] += y * f; P[b + 2] += z * f }
    if (k >= 0) film[k] = P.slice()
  }
  for (let k = -50; k <= 0; k++) pas(k)

  // drawn finer, with a thickness: two faces that meet at the edges
  const I = FA * (N - 1) + 1, J = FB * (M - 1) + 1, geo = new T.BufferGeometry(), pos = new Float32Array(6 * I * J), col = new Float32Array(6 * I * J), lum = new Uint8Array(4 * I * J).fill(255), ix = [], OR = new T.Color('#ff5a14'), CR = new T.Color('#fff1e2')
  const bord = (i, j) => j === 0 || j === J - 1 || i === I - 1, no = (f, i, j) => (f && !bord(i, j) ? I * J : 0) + i * J + j
  for (let i = 0; i < I - 1; i++) for (let j = 0; j < J - 1; j++) for (const f of [0, 1]) { const q = [no(f, i, j), no(f, i + 1, j), no(f, i + 1, j + 1), no(f, i, j + 1)]; if (f) q.reverse(); ix.push(q[0], q[1], q[2], q[0], q[2], q[3]) } for (let j = 0; j < J - 1; j++) ix.push(no(0, 0, j), no(0, 0, j + 1), no(1, 0, j + 1), no(0, 0, j), no(1, 0, j + 1), no(1, 0, j))
  for (let i = 0; i < I; i++) for (let j = 0; j < J; j++) { const l = LONG * i / (I - 1), k = 2 * j / (J - 1) - 1, net = x => lim(x / 4.5 + .5, 1), clair = Math.max(net(34 - Math.hypot(l - JAMBE - TALON * TOUR * .5, 33 * (k + 1))), net(l - LONG + 40), net(4.5 - Math.abs(l - 18)), net(4.5 - Math.abs(l - 34))), C = OR.clone().lerp(CR, clair); for (const f of [0, 1]) col.set([C.r, C.g, C.b], 3 * ((f ? I * J : 0) + i * J + j)) }
  geo.setAttribute('position', new T.BufferAttribute(pos, 3)); geo.setAttribute('color', new T.BufferAttribute(col, 3)); geo.setAttribute('lum', new T.BufferAttribute(lum, 2, true)); geo.setIndex(ix)
  const m = new T.Mesh(geo, matiere); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; g.add(m)
  const cat = (a, b, c, d, t) => b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))), Q = new Float32Array(3 * n), B = new Float32Array(3 * N * J), S = new Float32Array(3 * I * J)
  return u => {
    const t = lim(u * F, F), k = Math.floor(t), a = t - k; for (let i = film.length; i <= Math.min(F, k + 1); i++) pas(i)
    const p = film[k], q = film[Math.min(F, k + 1)]; for (let i = 0; i < 3 * n; i++) Q[i] = p[i] + (q[i] - p[i]) * a
    for (let i = 0; i < N; i++) for (let j = 0; j < J; j++) { const b = Math.min(M - 2, Math.floor(j / FB)), w = j / FB - b; for (let d = 0; d < 3; d++) { const f = x => Q[3 * (i * M + lim(x, M - 1)) + d]; B[3 * (i * J + j) + d] = cat(b ? f(b - 1) : 2 * f(0) - f(1), f(b), f(b + 1), b < M - 2 ? f(b + 2) : 2 * f(M - 1) - f(M - 2), w) } }
    for (let i = 0; i < I; i++) for (let j = 0; j < J; j++) { const b = Math.min(N - 2, Math.floor(i / FA)), w = i / FA - b; for (let d = 0; d < 3; d++) { const f = x => B[3 * (lim(x, N - 1) * J + j) + d]; S[3 * (i * J + j) + d] = cat(b ? f(b - 1) : 2 * f(0) - f(1), f(b), f(b + 1), b < N - 2 ? f(b + 2) : 2 * f(N - 1) - f(N - 2), w) } }
    const s_ = (i, j, d) => S[3 * (lim(i, I - 1) * J + lim(j, J - 1)) + d]
    for (let i = 0; i < I; i++) for (let j = 0; j < J; j++) {
      const ax = s_(i + 1, j, 0) - s_(i - 1, j, 0), ay = s_(i + 1, j, 1) - s_(i - 1, j, 1), az = s_(i + 1, j, 2) - s_(i - 1, j, 2), bx = s_(i, j + 1, 0) - s_(i, j - 1, 0), by = s_(i, j + 1, 1) - s_(i, j - 1, 1), bz = s_(i, j + 1, 2) - s_(i, j - 1, 2); let x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx; const l = Math.hypot(x, y, z) || 1
      const k = 2 * j / (J - 1) - 1, e = E * Math.sqrt(1 - k ** 4) * Math.sqrt(1 - Math.max(0, 1 - (I - 1 - i) / 6) ** 2) / l, o = 3 * (i * J + j), r = o + 3 * I * J, X = S[o], Y = S[o + 1], Z = S[o + 2]; pos[o] = X + x * e; pos[o + 1] = Y + y * e; pos[o + 2] = Z + z * e; pos[r] = X - x * e; pos[r + 1] = Y - y * e; pos[r + 2] = Z - z * e
    }
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals()
  }
}
