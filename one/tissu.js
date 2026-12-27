// Cloth: a sock, a tea towel, stiffer, and a flag, held along its stick. Here are their shapes and how they are drawn. Where every point is, all along the scene, was worked out once and for all by source/cartes/calcul.js and is read from cartes/<name>.tissu.bin.
// A picture only depends on u.
/* N, M: the points along and across. FA, FB: how much finer it is drawn. epais: half the thickness, at a point of the fine grid. bord: where its two faces meet. couleur. The rest is for calcul.js */
function tissu(K, forme) {
  const { T, g, c, matiere } = K, { N, M, FA, FB, epais, bord, couleur } = forme, n = N * M, film = K.film, pas = film ? film.pas : 1, F = Math.round(c.s * 60) / pas, image = film ? k => film.P.subarray(3 * n * k, 3 * n * (k + 1)) : K.calcule(K, forme)

  // drawn finer, with a thickness: two faces that meet at the edges. A smooth curve goes through the points, along and across: each fine point is a sum of four of them, always the same ones
  const I = FA * (N - 1) + 1, J = FB * (M - 1) + 1, geo = new T.BufferGeometry(), pos = new Float32Array(6 * I * J), nor = new Float32Array(6 * I * J), col = new Float32Array(6 * I * J), lum = new Uint8Array(4 * I * J).fill(255), ix = []
  const no = (f, i, j) => (f && !bord(i, j, I, J) ? I * J : 0) + i * J + j
  for (let i = 0; i < I - 1; i++) for (let j = 0; j < J - 1; j++) for (const f of [0, 1]) { const q = [no(f, i, j), no(f, i + 1, j), no(f, i + 1, j + 1), no(f, i, j + 1)]; if (f) q.reverse(); ix.push(q[0], q[1], q[2], q[0], q[2], q[3]) } if (!bord(0, 1, I, J)) for (let j = 0; j < J - 1; j++) ix.push(no(0, 0, j), no(0, 0, j + 1), no(1, 0, j + 1), no(0, 0, j), no(1, 0, j + 1), no(1, 0, j))
  for (let i = 0; i < I; i++) for (let j = 0; j < J; j++) { const C = couleur(i / (I - 1), j / (J - 1)); for (const f of [0, 1]) col.set([C.r, C.g, C.b], 3 * ((f ? I * J : 0) + i * J + j)) }
  geo.setAttribute('position', new T.BufferAttribute(pos, 3)); geo.setAttribute('normal', new T.BufferAttribute(nor, 3)); geo.setAttribute('color', new T.BufferAttribute(col, 3)); geo.setAttribute('lum', new T.BufferAttribute(lum, 2, true)); geo.setIndex(ix); K.autour(geo)
  const m = new T.Mesh(geo, matiere); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; g.add(m)
  const poids = (n, F, L) => { const R = { i: new Uint16Array(4 * L), w: new Float32Array(4 * L) }; for (let k = 0; k < L; k++) { const b = Math.min(n - 2, Math.floor(k / F)), t = k / F - b, w = quatre(t), q = [b - 1, b, b + 1, b + 2]; if (!b) { w[1] += 2 * w[0]; w[2] -= w[0]; w[0] = 0; q[0] = 0 } if (b === n - 2) { w[2] += 2 * w[3]; w[1] -= w[3]; w[3] = 0; q[3] = n - 1 } R.i.set(q, 4 * k); R.w.set(w, 4 * k) } return R }
  const pi = poids(N, FA, I), pj = poids(M, FB, J), Q = new Float32Array(3 * n), B = new Float32Array(3 * N * J), S = new Float32Array(3 * I * J), IX = Uint16Array.from(ix), E = new Float32Array(I * J); for (let i = 0; i < I; i++) for (let j = 0; j < J; j++) E[i * J + j] = epais(i, j, I, J)
  return u => {
    const t = Math.min(F, Math.max(0, u * F)), k = Math.min(F - 1, Math.floor(t)), a = t - k, p = image(k), q = image(k + 1)
    if (!film) for (let i = 0; i < 3 * n; i++) Q[i] = p[i] + (q[i] - p[i]) * a
    else { const o = image(Math.max(0, k - 1)), r = image(Math.min(F, k + 2)), [w0, w1, w2, w3] = quatre(a); for (let i = 0; i < 3 * n; i++) Q[i] = o[i] * w0 + p[i] * w1 + q[i] * w2 + r[i] * w3 }
    for (let i = 0; i < N; i++) for (let j = 0; j < J; j++) { const e = 4 * j, o = 3 * (i * J + j), a = 3 * (i * M + pj.i[e]), b = 3 * (i * M + pj.i[e + 1]), c = 3 * (i * M + pj.i[e + 2]), d = 3 * (i * M + pj.i[e + 3]), w0 = pj.w[e], w1 = pj.w[e + 1], w2 = pj.w[e + 2], w3 = pj.w[e + 3]; for (let x = 0; x < 3; x++) B[o + x] = Q[a + x] * w0 + Q[b + x] * w1 + Q[c + x] * w2 + Q[d + x] * w3 }
    for (let i = 0; i < I; i++) { const e = 4 * i, a = 3 * J * pi.i[e], b = 3 * J * pi.i[e + 1], c = 3 * J * pi.i[e + 2], d = 3 * J * pi.i[e + 3], w0 = pi.w[e], w1 = pi.w[e + 1], w2 = pi.w[e + 2], w3 = pi.w[e + 3], o = 3 * J * i; for (let x = 0; x < 3 * J; x++) S[o + x] = B[a + x] * w0 + B[b + x] * w1 + B[c + x] * w2 + B[d + x] * w3 }
    const dos = 3 * I * J; for (let i = 0; i < I; i++) for (let j = 0; j < J; j++) {
      const o = 3 * (i * J + j), a = 3 * ((i ? i - 1 : 0) * J + j), b = 3 * ((i < I - 1 ? i + 1 : i) * J + j), c = 3 * (i * J + (j ? j - 1 : 0)), d = 3 * (i * J + (j < J - 1 ? j + 1 : j)), ax = S[b] - S[a], ay = S[b + 1] - S[a + 1], az = S[b + 2] - S[a + 2], bx = S[d] - S[c], by = S[d + 1] - S[c + 1], bz = S[d + 2] - S[c + 2]
      const x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, e = E[i * J + j] / (Math.sqrt(x * x + y * y + z * z) || 1), r = o + dos, X = S[o], Y = S[o + 1], Z = S[o + 2]; pos[o] = X + x * e; pos[o + 1] = Y + y * e; pos[o + 2] = Z + z * e; pos[r] = X - x * e; pos[r + 1] = Y - y * e; pos[r + 2] = Z - z * e
    }
    nor.fill(0); for (let i = 0; i < IX.length; i += 3) {      // the normals, from the triangles around each point
      const a = 3 * IX[i], b = 3 * IX[i + 1], c = 3 * IX[i + 2], ax = pos[c] - pos[b], ay = pos[c + 1] - pos[b + 1], az = pos[c + 2] - pos[b + 2], bx = pos[a] - pos[b], by = pos[a + 1] - pos[b + 1], bz = pos[a + 2] - pos[b + 2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx
      nor[a] += x; nor[a + 1] += y; nor[a + 2] += z; nor[b] += x; nor[b + 1] += y; nor[b + 2] += z; nor[c] += x; nor[c + 1] += y; nor[c + 2] += z
    }
    for (let i = 0; i < nor.length; i += 3) { const l = 1 / (Math.sqrt(nor[i] * nor[i] + nor[i + 1] * nor[i + 1] + nor[i + 2] * nor[i + 2]) || 1); nor[i] *= l; nor[i + 1] *= l; nor[i + 2] *= l }
    geo.attributes.position.needsUpdate = geo.attributes.normal.needsUpdate = true
  }
}
const lim = (x, a) => Math.min(a, Math.max(0, x)), quatre = t => [.5 * t * (-1 + t * (2 - t)), 1 + .5 * t * t * (-5 + 3 * t), .5 * t * (1 + t * (4 - 3 * t)), .5 * t * t * (t - 1)]      // Catmull-Rom: what each of four points in a row counts for, at t between the second and the third
// the file: how many points, how many pictures, one out of pas, the step in mm, the middle; then what is left once each point is guessed from its two last pictures, x, y and z apart, low bytes then high ones
export async function relit(brut, souffle) {
  const v = new DataView(brut.buffer, brut.byteOffset), n = v.getUint16(0, true), f = v.getUint16(2, true), pas = v.getUint16(4, true), e = v.getFloat32(8, true), P = new Float32Array(3 * n * f), L = 3 * n * f, o = brut.subarray(24)
  for (let d = 0, k = 0; d < 3; d++) { const m = v.getFloat32(12 + 4 * d, true); for (let i = 0; i < n; i++) { if (!(i & 15)) await souffle(0, 5); let a = 0, b = 0; for (let t = 0; t < f; t++, k++) { const r = ((o[k] | o[k + L] << 8) << 16 >> 16) + (t > 1 ? 2 * b - a : b); a = b; b = r; P[3 * (t * n + i) + d] = m + r * e } } }
  return { P, pas }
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
