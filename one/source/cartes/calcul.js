// Works out the cloth of tissu.js: a flat grid of N by M points that keep their distances (position based dynamics), pinched by the gripper, carried, then dropped onto what is in the basket.
// 60 pictures a second, always the same way. In mm and seconds. The page never loads this: tissus.mjs writes the result in cartes/<name>.tissu.bin, which the page reads. On a phone the towel took two seconds a picture
const lim = (x, a) => Math.min(a, Math.max(0, x))
const PAS = 10, h = 1 / 60 / PAS, R = 6.5      // R: how far a point stays from what it touches
const FACE = [[0, -11], [10, -1], [20, 10], [40, 31], [63, 49], [84, 70]], face = j => { const i = Math.max(1, FACE.findIndex(k => k[0] >= j)), [a, b] = [FACE[i - 1], FACE[i]]; return a[1] + (b[1] - a[1]) * (j - a[0]) / (b[0] - a[0]) }      // where the finger that moves is, for each j7, along z of the palm. The other one stays at -11
/* N, M: the points along and across. plat: where each point is on the flat cloth, x, y. raide: how much each kind of link gives: along the threads, across them (diagonals), and every other point, along then across, which is what keeps it from folding.
   sol: what it falls on, { c: the middle, K: how many squares of 6 mm, l: the pieces, plafond: what is above does not count }. depart: where each point is before the hand comes, from its x, y on the cloth, the point under the hand and the direction across the fingers.
   attache: the points that never leave the hand, [which one, where it is in the palm]. vent: the speed of the air, from a point, x, y, z, and the time.
   air: how much the air slows it down, a second. repos: how many pictures it has to settle before the start. touche: [how close two points can come, from how many points apart, from which moment]. */
export function calcule({ T, c, paume, serre }, { N, M, plat, raide, sol: { c: [cx, cy], K: [KX, KY], l: pieces, plafond = 1e9 }, depart, attache, vent, touche: [pres, loin, des], air = 2.2, repos = 50 }) {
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
  return k => { for (let i = film.length; i <= k; i++) pas(i); return film[k] }
}
