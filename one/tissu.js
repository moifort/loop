// Real cloth: a flat grid of N by M points that keep their distances (position based dynamics), pinched by the gripper, carried, then dropped onto what is in the basket. A sock, a tea towel, stiffer, and a flag, held along its stick.
// It is worked out as the scene goes, 60 pictures a second, always the same way: a picture only depends on u. In mm and seconds.
const PAS = 10, h = 1 / 60 / PAS, R = 6.5      // R: how far a point stays from what it touches
const FACE = [[0, -11], [10, -1], [20, 10], [40, 31], [63, 49], [84, 70]], face = j => { const i = Math.max(1, FACE.findIndex(k => k[0] >= j)), [a, b] = [FACE[i - 1], FACE[i]]; return a[1] + (b[1] - a[1]) * (j - a[0]) / (b[0] - a[0]) }      // where the finger that moves is, for each j7, along z of the palm. The other one stays at -11
const lim = (x, a) => Math.min(a, Math.max(0, x))

/* N, M: the points along and across. FA, FB: how much finer it is drawn. plat: where each point is on the flat cloth, x, y. raide: how much each kind of link gives: along the threads, across them (diagonals), and every other point, along then across, which is what keeps it from folding.
   sol: what it falls on, { c: the middle, K: how many squares of 6 mm, l: the pieces, plafond: what is above does not count }. depart: where each point is before the hand comes, from its x, y on the cloth, the point under the hand and the direction across the fingers.
   attache: the points that never leave the hand, [which one, where it is in the palm]. vent: the speed of the air, from a point, x, y, z, and the time.
   air: how much the air slows it down, a second. repos: how many pictures it has to settle before the start. touche: [how close two points can come, from how many points apart, from which moment]. epais: half the thickness, at a point of the fine grid. bord: where its two faces meet. couleur */
function tissu({ T, g, c, paume, serre, matiere }, { N, M, FA, FB, plat, raide, sol: { c: [cx, cy], K: [KX, KY], l: pieces, plafond = 1e9 }, depart, attache, vent, touche: [pres, loin, des], air = 2.2, repos = 50, epais, bord, couleur }) {
  const F = Math.round(c.s * 60), n = N * M, V3 = T.Vector3, v = new V3()
  const L = []; const lie = (a, b, k) => k !== undefined && L.push([a, b, Math.hypot(plat[a][0] - plat[b][0], plat[a][1] - plat[b][1]), k]), [fil, biais, pli1, pli2, pli3] = raide
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * M + j; if (i < N - 1) lie(a, a + M, fil); if (j < M - 1) lie(a, a + 1, fil); if (i < N - 1 && j < M - 1) { lie(a, a + M + 1, biais); lie(a + 1, a + M, biais) } if (i < N - 2) lie(a, a + 2 * M, pli1); if (j < M - 2) lie(a, a + 2, pli2); if (i < N - 4) lie(a, a + 4 * M, pli3); if (j < M - 4) lie(a, a + 4, pli3) }

  // what it falls on: its height, every 6 mm
  const G = 6, sol = new Float32Array(KX * KY)
  for (const m of pieces) { const p = m.geometry.attributes.position, ix = m.geometry.index, { start, count } = m.geometry.drawRange, t = [new V3(), new V3(), new V3()]
    for (let i = start; i < start + count; i += 3) { for (let k = 0; k < 3; k++) t[k].fromBufferAttribute(p, ix.getX(i + k)).add(m.position); const q = Math.max(1, Math.ceil(Math.max(t[0].distanceTo(t[1]), t[0].distanceTo(t[2]), t[1].distanceTo(t[2])) / 4))
      for (let a = 0; a <= q; a++) for (let b = 0; b <= q - a; b++) { v.copy(t[0]).multiplyScalar(q - a - b).addScaledVector(t[1], a).addScaledVector(t[2], b).divideScalar(q); const X = Math.round((v.x - cx) / G + KX / 2), Y = Math.round((v.y - cy) / G + KY / 2); if (X >= 0 && Y >= 0 && X < KX && Y < KY && v.z < plafond) sol[X * KY + Y] = Math.max(sol[X * KY + Y], v.z) } } }
  const haut = (x, y) => { const X = (x - cx) / G + KX / 2, Y = (y - cy) / G + KY / 2, i = Math.floor(X), j = Math.floor(Y); if (i < 0 || j < 0 || i > KX - 2 || j > KY - 2) return 0; const a = X - i, b = Y - j; return (sol[i * KY + j] * (1 - a) + sol[(i + 1) * KY + j] * a) * (1 - b) + (sol[i * KY + j + 1] * (1 - a) + sol[(i + 1) * KY + j + 1] * a) * b }

  // where the hand will take it
  const P = new Float32Array(3 * n), A = new Float32Array(3 * n), W = new Float32Array(n).fill(1), VI = new Float32Array(3 * n), but = new Float32Array(3 * n), avant = new Float32Array(3 * n), film = [], mains = [], main = k => mains[k] ??= paume(k / F).clone()
  const M0 = main(attache ? 0 : Math.round(c.pris[0] * F)), X0 = new V3(), Y0 = new V3(), Z0 = new V3(); M0.extractBasis(X0, Y0, Z0); const ou = new V3(-166.7, 0, 24).applyMatrix4(M0), ax = Math.hypot(Y0.x, Y0.y), ux = Y0.x / ax, uy = Y0.y / ax
  for (let i = 0; i < n; i++) P.set(depart(...plat[i], ou, ux, uy), 3 * i)
  let pris = null; if (attache) { pris = attache; for (const [i, ...p] of pris) { W[i] = 0; v.set(...p).applyMatrix4(M0).toArray(P, 3 * i); v.toArray(avant, 3 * i) } }
  function pas(k) {      // from the picture k - 1 to k. Below 0 it only settles
    const u = k / F, tenu = attache || k > 0 && u >= c.pris[0] && u < c.lache, q = tenu && main(Math.max(0, k))
    if (tenu && !pris) { const inv = M0.clone().invert(); pris = []; for (let i = 0; i < n; i++) { v.set(P[3 * i], P[3 * i + 1], P[3 * i + 2]).applyMatrix4(inv); if (Math.abs(v.y) < 14 && v.z > -13 && v.z < 37) pris.push([i, v.x, v.y, v.z]) } }
    if (attache) for (const [i, ...p] of pris) v.set(...p).applyMatrix4(q).toArray(but, 3 * i)
    else if (tenu) { const f = Math.min(37, face(serre(u)) - 2.5) + 9, r = Math.min(1, f / 46), pli = 23 * Math.sqrt(Math.max(0, 1 - r * r)); for (const [i, x, y, z] of pris) { const t = Math.min(1, Math.max(0, (z + 9) / 46)); v.set(x + pli * (1 - Math.abs(2 * t - 1)), y, -9 + (z + 9) * r).applyMatrix4(q); if (W[i]) { W[i] = 0; avant.set([P[3 * i], P[3 * i + 1], P[3 * i + 2]], 3 * i) } but[3 * i] = v.x; but[3 * i + 1] = v.y; but[3 * i + 2] = v.z } }
    else if (pris && u >= c.lache) for (const [i] of pris) W[i] = 1
    for (let e = 1; e <= PAS; e++) {
      A.set(P); for (let i = 0; i < n; i++) { const a = 3 * i; if (!W[i]) { for (let d = 0; d < 3; d++) P[a + d] = avant[a + d] + (but[a + d] - avant[a + d]) * e / PAS; continue } VI[a + 2] -= 9810 * h; const s = vent?.(P[a], P[a + 1], P[a + 2], k / 60); for (let d = 0; d < 3; d++) { VI[a + d] *= 1 - air * h; if (s) VI[a + d] += s[d] * air * h; P[a + d] += VI[a + d] * h } }
      for (const [a, b, l, m] of L) { const w = W[a] + W[b]; if (!w) continue; const i = 3 * a, j = 3 * b, x = P[j] - P[i], y = P[j + 1] - P[i + 1], z = P[j + 2] - P[i + 2], d = Math.sqrt(x * x + y * y + z * z) || 1e-6, f = (d - l) / d / (w + m), p = f * W[a], r = f * W[b]; P[i] += x * p; P[i + 1] += y * p; P[i + 2] += z * p; P[j] -= x * r; P[j + 1] -= y * r; P[j + 2] -= z * r }
      for (let i = 0; i < n; i++) { if (!W[i]) continue; const a = 3 * i, x = P[a], y = P[a + 1], H = haut(x, y); if (P[a + 2] >= H + R || P[a + 2] < H - 90) { if (P[a + 2] < R) P[a + 2] = R; continue }
        let nx = 0, ny = 0; if (H) { nx = -Math.max(-1.6, Math.min(1.6, (haut(x + 9, y) - haut(x - 9, y)) / 18)); ny = -Math.max(-1.6, Math.min(1.6, (haut(x, y + 9) - haut(x, y - 9)) / 18)) } const l = 1 / Math.sqrt(nx * nx + ny * ny + 1), d = Math.min(4, (H + R - P[a + 2]) * l); P[a] += nx * l * d; P[a + 1] += ny * l * d; P[a + 2] += l * d; const fr = .55; P[a] += (A[a] - P[a]) * fr; P[a + 1] += (A[a + 1] - P[a + 1]) * fr }
      for (let i = 0; i < 3 * n; i++) VI[i] = (P[i] - A[i]) / h
    }
    if (tenu) avant.set(but)
    if (u >= des) for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { if (Math.abs((i / M | 0) - (j / M | 0)) < loin && (M < 2 * loin + 2 || Math.abs(i % M - j % M) < loin)) continue; const a = 3 * i, b = 3 * j, x = P[b] - P[a], y = P[b + 1] - P[a + 1], z = P[b + 2] - P[a + 2], d = x * x + y * y + z * z; if (d > pres * pres || d < 1e-6) continue; const l = Math.sqrt(d), f = .3 * (pres - l) / l / 2, r = f * W[i], w = f * W[j]; P[a] -= x * r; P[a + 1] -= y * r; P[a + 2] -= z * r; P[b] += x * w; P[b + 1] += y * w; P[b + 2] += z * w }
    if (k >= 0) film[k] = P.slice()
  }
  for (let k = -repos; k <= 0; k++) pas(k)

  // drawn finer, with a thickness: two faces that meet at the edges
  const I = FA * (N - 1) + 1, J = FB * (M - 1) + 1, geo = new T.BufferGeometry(), pos = new Float32Array(6 * I * J), col = new Float32Array(6 * I * J), lum = new Uint8Array(4 * I * J).fill(255), ix = []
  const no = (f, i, j) => (f && !bord(i, j, I, J) ? I * J : 0) + i * J + j
  for (let i = 0; i < I - 1; i++) for (let j = 0; j < J - 1; j++) for (const f of [0, 1]) { const q = [no(f, i, j), no(f, i + 1, j), no(f, i + 1, j + 1), no(f, i, j + 1)]; if (f) q.reverse(); ix.push(q[0], q[1], q[2], q[0], q[2], q[3]) } if (!bord(0, 1, I, J)) for (let j = 0; j < J - 1; j++) ix.push(no(0, 0, j), no(0, 0, j + 1), no(1, 0, j + 1), no(0, 0, j), no(1, 0, j + 1), no(1, 0, j))
  for (let i = 0; i < I; i++) for (let j = 0; j < J; j++) { const C = couleur(i / (I - 1), j / (J - 1)); for (const f of [0, 1]) col.set([C.r, C.g, C.b], 3 * ((f ? I * J : 0) + i * J + j)) }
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
      const e = epais(i, j, I, J) / l, o = 3 * (i * J + j), r = o + 3 * I * J, X = S[o], Y = S[o + 1], Z = S[o + 2]; pos[o] = X + x * e; pos[o + 1] = Y + y * e; pos[o + 2] = Z + z * e; pos[r] = X - x * e; pos[r + 1] = Y - y * e; pos[r + 2] = Z - z * e
    }
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals()
  }
}

/* ---------- the sock ---------- */
const JAMBE = 150, TALON = 38, TOUR = 1.75, PIED = 142, LONG = JAMBE + TALON * TOUR + PIED, PINCE = 44      // the leg, the bend of the heel, the foot, and where it is pinched, from the top
export function chaussette(K) {
  const { T, c, parts } = K, N = 30, M = 8, plat = [], OR = new T.Color('#ff5a14'), CR = new T.Color('#fff1e2'), sens = c.sens || 1, net = x => lim(x / 4.5 + .5, 1)
  const dim = (s, k) => {      // flat: x along the leg, y towards the toes
    const a = Math.min(Math.max(0, s - JAMBE) / TALON, TOUR), d = Math.max(0, s - JAMBE - TALON * TOUR), bout = Math.max(0, s - LONG + 34) / 34, l = (33 - 2 * Math.min(1, s / 40)) * Math.sqrt(1 - .94 * bout * bout), dos = 13 * Math.exp(-(((s - JAMBE - TALON * TOUR * .5) / 30) ** 2)), o = k * l - (k < 0 ? dos * -k : 0)
    const x = Math.min(s, JAMBE) + TALON * Math.sin(a) + d * Math.cos(a), y = TALON * (1 - Math.cos(a)) + d * Math.sin(a); return [x - o * Math.sin(a), y + o * Math.cos(a)]
  }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) plat.push(dim(LONG * i / (N - 1), 2 * j / (M - 1) - 1))
  return tissu(K, { N, M, FA: 3, FB: 2, plat, raide: [.02, .4, 5, 4], sol: { c: c.bac, K: [96, 96], l: parts[100] }, touche: [11, 4, c.lache],
    depart(X, Y, ou, ux, uy) { const x = X - PINCE, y = Y * sens, r = .93; return [ou.x + r * x * ux - r * y * uy, ou.y + r * x * uy + r * y * ux, 20 + 12 * Math.sin(x / 13 + y / 31) + 6 * Math.sin(y / 9 + x / 47)] },      // on the floor, its leg across the fingers
    bord: (i, j, I, J) => j === 0 || j === J - 1 || i === I - 1, epais: (i, j, I, J) => 5.5 * Math.sqrt(1 - (2 * j / (J - 1) - 1) ** 4) * Math.sqrt(1 - Math.max(0, 1 - (I - 1 - i) / 6) ** 2),
    couleur(a, b) { const l = LONG * a, k = 2 * b - 1; return OR.clone().lerp(CR, Math.max(net(34 - Math.hypot(l - JAMBE - TALON * TOUR * .5, 33 * (k + 1))), net(l - LONG + 40), net(4.5 - Math.abs(l - 18)), net(4.5 - Math.abs(l - 34)))) } })
}

/* ---------- the tea towel, a square, stiffer than the sock: crumpled on the washing of the drum, a corner over the edge. The hand takes it near its middle, it rubs on the edge on its way out ---------- */
const COTE = 290
export function torchon(K) {
  const { T, parts } = K, N = 25, plat = [], OR = new T.Color('#ff5a14'), C = Math.cos(.9), S = Math.sin(.9); for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) plat.push([COTE * (i / (N - 1) - .5), COTE * (j / (N - 1) - .5)])
  return tissu(K, { N, M: N, FA: 2, FB: 2, plat, raide: [.02, .08, .9, .9, 5], air: 3.4, sol: { c: [50, 640], K: [170, 160], l: Object.values(parts).flat(), plafond: 400 }, touche: [10, 3, 0],
    depart(X, Y, ou) { const x = X * C - Y * S, y = X * S + Y * C, r = .68; return [ou.x + r * x + 8, ou.y + r * y - 10, 352 + 24 * Math.sin(x / 17 + y / 60 + 1) + 24 * Math.sin(y / 21 - x / 50)] },
    bord: (i, j, I, J) => i === 0 || j === 0 || i === I - 1 || j === J - 1, epais: (i, j, I, J) => 3.8 * Math.sqrt(1 - Math.max(0, 1 - Math.min(i, j, I - 1 - i, J - 1 - j) / 2) ** 2), couleur: () => OR })
}

/* ---------- the French flag, on a stick that the fingers hold: 3 by 2, sewn along the stick. It follows with a delay. A light breeze, from behind One, opens it: blue, white, red from left to right for the visitor. It is steady at both ends, so that the flag stops as it started ---------- */
const LARGE = 390, HAUTE = 260, BATON = [-158, -6], BAS = -70, TETE = 490      // the stick, along y of the palm: where it is, from where to where
export function drapeau(K) {
  const { T, g, c } = K, N = 28, M = 17, plat = [], BBR = ['#000091', '#ffffff', '#e1000f'].map(k => new T.Color(k)); for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) plat.push([LARGE * i / (N - 1), HAUTE * j / (M - 1)])
  const mat = new T.MeshStandardMaterial({ color: '#d8d3ca', roughness: .45, clippingPlanes: K.matiere.clippingPlanes, clipShadows: true }), baton = new T.Group(); baton.matrixAutoUpdate = false; g.add(baton)
  for (const m of [new T.Mesh(new T.CylinderGeometry(5, 5, TETE - BAS, 20).translate(BATON[0], (TETE + BAS) / 2, BATON[1]), mat), new T.Mesh(new T.SphereGeometry(9.5, 24, 16).translate(BATON[0], TETE + 4, BATON[1]), mat)]) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; baton.add(m) }
  const flotte = tissu(K, { N, M, FA: 3, FB: 2, plat, raide: [.02, .2, 1.5, 1.5, 12], air: 7.5, sol: { c: [0, 0], K: [2, 2], l: [] }, touche: [0, 0, 9], repos: 240,
    attache: Array.from({ length: M }, (_, j) => [j, BATON[0], TETE - 8 - HAUTE + HAUTE * j / (M - 1), BATON[1]]),
    vent(x, y, z, t) { const k = lim(t / c.s / .1, 1) * (1 - lim((t / c.s - .7) / .16, 1)); return [1450 + 300 * k * Math.sin(2.6 * t), 60 + k * (460 * Math.sin(x / 62 - 9 * t) + 170 * Math.sin(z / 47 + 4.3 * t)), 0] },
    depart: (X, Y, ou) => [ou.x + .93 * X, ou.y + 9 * Math.sin(X / 34), ou.z + TETE - 8 - HAUTE + Y - .3 * X],
    bord: (i, j, I, J) => i === 0 || j === 0 || i === I - 1 || j === J - 1, epais: (i, j, I, J) => 1.5 * Math.min(1, i, j, I - 1 - i, J - 1 - j), couleur: a => BBR[Math.min(2, Math.floor(a * 3 + 1e-6))] })
  return (u, h, b, main) => { baton.matrix.copy(main); baton.matrixWorldNeedsUpdate = true; flotte(u) }
}
