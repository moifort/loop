// What One sees: the vision chapter of Nano's technical page (nano/nano.js), played again in a card of the grid, with its own angles and its own room.
// The LiDAR sweeps, the depth camera fills the volumes while One turns on itself, the hand camera finds the mug and the hand takes it. At the end, the names of the three sensors.
// Everything is a pure function of u, like the other scenes of cartes.js. t: Nano's own time. The room only exists as points: rays, thrown once at a few solids.
const rad = Math.PI / 180, TAU = 2 * Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u) }, mel = (a, b, u) => a + (b - a) * u
const J = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'], EN = typeof window !== 'undefined' && window.__EN, VERT = '#4dff9a', PRISE = 8.53
const CLES = {
  j1: [[7.09, 0], [8, 0]], j2: [[7.05, 0], [8, 0]],
  j3: [[7.12, 73.2], [7.96, 73.2], [8.3, 89.26], [8.37, 80.79], [8.42, 73.92], [8.48, 66.52], [8.53, 66.52], [8.6, 69.66], [8.72, 74.8], [8.76, 74.8]],
  j4: [[7.12, -105.9], [7.96, -105.9], [8.3, -76.85], [8.37, -64.41], [8.42, -55.07], [8.48, -44.69], [8.53, -44.69], [8.6, -59.71], [8.72, -90.45], [8.76, -90.45]],
  j5: [[7.12, 42.7], [7.96, 42.7], [8.3, -12.4], [8.37, -16.38], [8.42, -18.85], [8.48, -21.84], [8.53, -21.84], [8.6, -9.94], [8.72, 15.65], [8.76, 15.65]],
  j6: [[7.96, 0], [8.22, 90], [8.8, 90]], j7: [[7.96, 26], [8.22, 84], [8.48, 84], [8.53, 67], [8.84, 67]],
  cap: [[7.36, 0], [7.92, 360]], balaye: [[7.1, 0], [7.34, 1]],
  oeil: [[7.32, 0], [7.4, 1], [7.88, 1], [7.96, 0]], oeilMain: [[8.1, 0], [8.2, 1], [8.44, 1], [8.52, 0]], mug: [[8.2, 0], [8.4, 1], [8.76, 1], [8.88, 0]],
  t: [[0, 7.1], [1.2, 7.34], [3.7, 7.9], [4.65, 8.08], [5.9, 8.36], [6.7, 8.5], [7, 8.55], [7.45, 8.615], [8.35, 8.71], [8.5, 8.72]]      // seconds of the card -> t
}
// the camera: t, what it looks at, from where (degrees), the height of the picture in mm
const VUES = [[7.1, 330, 200, 560, -56, 31, 2760], [7.94, 330, 200, 600, -50, 24, 2620], [8.24, 380, 0, 830, -60, 14, 1720], [8.5, 470, 0, 850, -64, 12, 1240], [8.72, 170, 0, 760, -60, 11, 1720]]
export const DUREE = 10.5
const P = {}, quand = u => P.t(u * DUREE)
export const regle = piste => { for (const k in CLES) P[k] = piste(...CLES[k]); for (let i = 1; i < 7; i++) P['v' + i] = piste(...VUES.map(v => [v[0], i === 6 ? Math.log(v[i]) : v[i]])) }
export const articule = u => Object.fromEntries(J.map(j => [j, P[j](quand(u))])), tour = u => P.cap(quand(u))
export const camera = u => { const t = quand(u), v = i => P['v' + i](t); return { c: [v(1), v(2), v(3)], az: v(4), el: v(5), h: Math.exp(v(6)) } }

/* ---------- the room ---------- */
const MUG = { x: 640, y: -24.5, z: 720, r: 36, h: 92 }
const OBJETS = [      // name, bounding box, the solids it is made of: [box, centre, size] or [cylinder, x, y, z0, z1, r] or [ball, centre, r]
  [['Table', 'Table'], [[470, -450, 0], [1170, 450, 720]], [['b', 820, 0, 706, 700, 900, 28], ...[[500, -420], [500, 420], [1140, -420], [1140, 420]].map(([x, y]) => ['b', x, y, 346, 44, 44, 692]), ['b', 985, 230, 737, 210, 150, 34], ['b', 980, 236, 768, 190, 140, 28]]],
  [['Chaise', 'Chair'], [[1340, -270, 0], [1790, 170, 930]], [['b', 1560, -50, 450, 420, 420, 40], ['b', 1765, -50, 700, 40, 420, 460], ...[[1370, -240], [1370, 140], [1755, -240], [1755, 140]].map(([x, y]) => ['b', x, y, 215, 36, 36, 430])]],
  [['Canapé', 'Sofa'], [[-1150, 1400, 0], [850, 2280, 860]], [['b', -150, 1800, 230, 1640, 800, 400], ['b', -150, 2170, 560, 1640, 200, 600], ['b', -1060, 1840, 320, 180, 860, 600], ['b', 760, 1840, 320, 180, 860, 600], ['b', -560, 1990, 540, 480, 160, 380], ['b', 250, 1990, 540, 480, 160, 380]]],
  [['Plante', 'Plant'], [[-2080, 1420, 0], [-1380, 2120, 1420]], [['c', -1730, 1770, 0, 330, 165], ['c', -1730, 1770, 330, 700, 22], ['s', -1730, 1770, 900, 250], ['s', -1560, 1680, 1120, 170], ['s', -1880, 1880, 1160, 190], ['s', -1740, 1720, 1260, 160]]],
  [['Lampe', 'Lamp'], [[1230, 1660, 0], [1650, 2080, 1660]], [['c', 1440, 1870, 0, 24, 150], ['c', 1440, 1870, 24, 1330, 14], ['c', 1440, 1870, 1330, 1650, 205]]],
  [['Étagère', 'Shelf'], [[-2300, -900, 0], [-1970, 500, 1500]], [...[40, 400, 760, 1120, 1480].map(z => ['b', -2135, -200, z, 330, 1400, 30]), ['b', -2135, -885, 760, 330, 30, 1470], ['b', -2135, 485, 760, 330, 30, 1470], ['b', -2150, -560, 520, 220, 420, 210], ['b', -2150, 120, 870, 220, 500, 190], ['b', -2150, -300, 1230, 200, 360, 190], ['b', -2150, 200, 180, 240, 380, 250]]],
  [['Mug', 'Mug'], [[MUG.x - 36, MUG.y - 36, MUG.z], [MUG.x + 36, MUG.y + 36, MUG.z + MUG.h]], [['c', MUG.x, MUG.y, MUG.z, MUG.z + MUG.h, MUG.r]]]
]
const PIECE = [[-2300, 2500], [-1900, 2300]]
const SOLIDES = OBJETS.flatMap(([, , l], i) => l.map(([s, ...p]) => s === 'b' ? { s, i, a: [0, 1, 2].map(k => p[k] - p[k + 3] / 2), b: [0, 1, 2].map(k => p[k] + p[k + 3] / 2) } : { s, i, p }))
function rayon(o, d) {      // how far a ray goes, and what it touches (-1: the floor or a wall)
  let D = 1e9, O = -1
  if (d[2] < 0) D = -o[2] / d[2]; for (const k of [0, 1]) if (d[k]) { const e = (PIECE[k][d[k] > 0 ? 1 : 0] - o[k]) / d[k]; if (e > 0 && e < D) D = e }
  for (const { s, i, a, b, p } of SOLIDES) {
    if (s === 'b') { let u = 0, v = D; for (let k = 0; k < 3 && u < v; k++) { const q = 1 / (d[k] || 1e-9), x = (a[k] - o[k]) * q, y = (b[k] - o[k]) * q; u = Math.max(u, Math.min(x, y)); v = Math.min(v, Math.max(x, y)) } if (u > 0 && u < v) { D = u; O = i } }
    else if (s === 's') { const x = o[0] - p[0], y = o[1] - p[1], z = o[2] - p[2], h = x * d[0] + y * d[1] + z * d[2], q = h * h - (x * x + y * y + z * z - p[3] * p[3]), e = -h - Math.sqrt(q); if (q > 0 && e > 0 && e < D) { D = e; O = i } }
    else {
      const x = o[0] - p[0], y = o[1] - p[1], h = x * d[0] + y * d[1], A = d[0] * d[0] + d[1] * d[1], q = h * h - A * (x * x + y * y - p[4] * p[4]); if (q <= 0) continue
      let e = (-h - Math.sqrt(q)) / A; const z = o[2] + d[2] * e; if (z < p[2] || z > p[3]) { e = d[2] < 0 && o[2] > p[3] ? (p[3] - o[2]) / d[2] : -1; if (Math.hypot(x + d[0] * e, y + d[1] * e) > p[4]) e = -1 } if (e > 0 && e < D) { D = e; O = i }
    }
  }
  return [D, O]
}
const hasard = i => { const x = Math.sin(i * 12.9898) * 43758.5453; return x - Math.floor(x) }
let pret = null
// the points, each with { when it is seen, how far it is, what it belongs to }. Worked out little by little, so that the page keeps moving
export const prepare = ({ T, C, LI, pose }) => pret ??= (async () => {
  const M = pose(articule(.2), LI.map(() => new T.Matrix4())), oeil = f => { const b = C.find(b => b.f === f); return b.c.clone().applyMatrix4(b.loc).applyMatrix4(M[b.l]).toArray() }, li = oeil('lidar'), oe = oeil('camera_scene'), R = Math.hypot(oe[0], oe[1]), plan = [[], []], fond = [[], []], pres = [[], []]
  for (let i = 0; i < 1500; i++) { const a = i / 1500 * TAU, d = [Math.cos(a), Math.sin(a), 0], [D, o] = rayon(li, d), r = D * (1 + (hasard(i) - .5) * .006); plan[0].push(li[0] + d[0] * r, li[1] + d[1] * r, li[2]); plan[1].push(i / 1500, D / 4000, o) }
  const NA = 760, NE = 116; let quart = performance.now()
  for (let i = 0; i < NA; i++) {
    for (let j = 0; j < NE; j++) {
      const n = i * NE + j, a = (i + hasard(n) * .5) / NA * TAU, e = mel(-62, 24, (j + hasard(n + .5) * .5) / NE) * rad, d = [Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e)], s = [Math.cos(a) * R, Math.sin(a) * R, oe[2]], [D, o] = rayon(s, d), r = D * (1 + (hasard(n + .25) - .5) * .008), [x, y, z] = [0, 1, 2].map(k => s[k] + d[k] * r)
      if (o < 0 && (x > PIECE[0][1] - 60 || y < PIECE[1][0] + 60 || z > 1900 || x * x + y * y < 176400 || (y > PIECE[1][1] - 60 && x > 200 && x < 1200 && z > 950) || (x < PIECE[0][0] + 60 && y < -1050 && y > -1750 && z > 20))) continue      // the walls on the visitor's side, the window and the door stay open
      fond[0].push(x, y, z); fond[1].push(i / NA, clamp((D - 300) / 2700), o)
    }
    if (performance.now() - quart > 6) { await new Promise(r => setTimeout(r)); quart = performance.now() }
  }
  for (let i = 0; i < 5200; i++) { const x = 474 + 692 * hasard(i + .1), y = -446 + 892 * hasard(i + .2), r = Math.hypot(x - MUG.x, y - MUG.y); if (r < MUG.r || r > 470 || hasard(i + .3) < r / 520) continue; pres[0].push(x, y, MUG.z); pres[1].push(.25 + r / 700, .5, -1) }
  for (let i = 0; i < 2600; i++) { const a = hasard(i + .4) * TAU, z = hasard(i + .6) * MUG.h; pres[0].push(MUG.x + MUG.r * Math.cos(a), MUG.y + MUG.r * Math.sin(a), MUG.z + z); pres[1].push(z / MUG.h * .25, 0, 6) }
  return { li, l: [plan, fond, pres].map(p => p.map(a => new Float32Array(a))) }
})().then(n => pret = n)

/* ---------- what is drawn ---------- */
// an object is recognised just after the depth camera has passed over it; the mug, by the hand camera
const PASSE = OBJETS.map(([, [a, b]]) => ((Math.atan2(a[1] + b[1], a[0] + b[0]) / TAU + 1) % 1) * 360 + 34)
const connu = (i, t) => { const cap = P.cap(t); return i === 6 ? sm(8.18, 8.26, t) * (1 - sm(8.56, 8.62, t)) : sm(PASSE[i], PASSE[i] + 14, cap >= 359.9 ? 360 + sm(7.92, 7.99, t) * 80 : cap) * (t < 7.2 ? 0 : 1 - sm(8.06, 8.18, t)) }
// the three sensors: their body, their names, where these go (from the sensor, in units of the picture), and when they come
const CAPTEURS = [['camera_scene', [['Caméra', 'de profondeur'], ['Depth', 'camera']], -92, -34, 8.61], ['lidar', [['LiDAR'], ['LiDAR']], -74, -54, 8.63], ['camera_prise', [['Caméra', 'de la main'], ['Hand', 'camera']], 74, -104, 8.65]], TAILLE = 92      // of the wire frame
export function voit({ T, g, C, LI, nomL, pose, plan }) {
  const V3 = T.Vector3, uVue = { uPx: { value: 1 }, uLoin: { value: 1 }, uMug: { value: 0 }, uObj: { value: new Float32Array(8) } }, Z = new V3(0, 0, 1), Y = new V3(0, 1, 0), v = new V3(), q = new T.Quaternion(), corps = f => C.find(b => b.f === f), ou = b => v.copy(b.c).applyMatrix4(b.M4)
  const nuage = ([p, n], taille, teinte) => {
    const G = new T.BufferGeometry(), front = { value: 0 }; G.setAttribute('position', new T.BufferAttribute(p, 3)); G.setAttribute('info', new T.BufferAttribute(n, 3))
    const m = new T.Points(G, new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...uVue, uFront: front, uTaille: { value: taille } },
      vertexShader: `attribute vec3 info; uniform float uPx, uLoin, uMug, uFront, uTaille, uObj[8]; varying vec4 vC;
      void main() {
        float ne = step(info.x, uFront) * (info.z > 5.5 ? step(uMug, position.z) : 1.), neuf = ne * exp(-(uFront - info.x) * 22.), vu = info.z < 0. ? 0. : uObj[int(info.z + .5)];
        vec4 e = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * e;
        vec3 c = ${teinte}; vC = vec4(mix(c, vec3(1.), max(neuf * .85, vu * .6)), ne * (info.z < 0. ? .62 : .95) * mix(uLoin, 1., step(info.y, .24)));
        gl_PointSize = ne * clamp(uTaille * (1. + 1.4 * neuf + .35 * vu) * uPx / -e.z, 1.2, 14.);
      }`,
      fragmentShader: 'varying vec4 vC; void main() { float a = smoothstep(.5, .32, length(gl_PointCoord - .5)); if (a <= 0.) discard; gl_FragColor = vec4(vC.rgb, vC.a * a); }' }))
    m.frustumCulled = false; m.layers.set(1); m.renderOrder = 3; m.front = front; g.add(m); return m
  }
  const { li, l } = pret, N = [nuage(l[0], 19, 'vec3(.3, 1., .6)'), nuage(l[1], 13, 'mix(mix(vec3(1., .5, .2), vec3(1., .86, .36), smoothstep(0., .3, info.y)), vec3(.62, .8, 1.), smoothstep(.25, .85, info.y))'), nuage(l[2], 5, 'mix(vec3(1., .48, .2), vec3(1., .8, .62), step(.4, info.y))')]
  // the light of the cameras and of the LiDAR: it fades with the distance
  const verre = (G, f, color = '#fff') => { const p = G.attributes.position, c = new Float32Array(p.count * 4).fill(1); for (let i = 0; i < p.count; i++) c[i * 4 + 3] = f(p.getX(i), p.getY(i)); G.setAttribute('color', new T.BufferAttribute(c, 4)); const m = new T.Mesh(G, new T.MeshBasicMaterial({ color, vertexColors: true, transparent: true, side: T.DoubleSide, depthWrite: false, toneMapped: false })); m.renderOrder = 3; m.layers.set(1); m.frustumCulled = false; g.add(m); return m }
  const champ = (L, a, b) => verre(new T.CylinderGeometry(1, 0, L, 4, 12, true).rotateY(Math.PI / 4).translate(0, L / 2, 0).scale(Math.tan(a / 2 * rad) * L * Math.SQRT2, 1, Math.tan(b / 2 * rad) * L * Math.SQRT2), (x, y) => .55 * (1 - y / L) ** 1.3)
  const oeil = champ(1500, 58, 86), oeilMain = champ(420, 52, 52), faisceau = verre(new T.RingGeometry(40, 2700, 40, 1, 0, .8), (x, y) => .55 * (Math.atan2(y, x) / .8) ** 2, VERT), bas = new V3(1, 0, -1).normalize(), scene = corps('camera_scene'), prise = corps('camera_prise'); faisceau.position.set(...li)
  const mug = new T.Group(), matiere = new T.MeshStandardMaterial({ color: '#ff5a1f', roughness: .34, side: T.DoubleSide, clippingPlanes: [new T.Plane(new V3(0, 0, -1), 0)] }), { r, h } = MUG
  for (const G of [new T.LatheGeometry([[0, 0], [r - 6, 0], [r - 1, 2], [r, 7], [r, h - 2], [r - 1.6, h], [r - 3.4, h - 2], [r - 4, 8], [r - 9, 5], [0, 5]].map(p => new T.Vector2(...p)), 48).rotateX(Math.PI / 2), new T.TorusGeometry(23, 5.4, 14, 36, Math.PI).rotateZ(-Math.PI / 2).rotateX(Math.PI / 2).scale(.92, 1, 1.12).translate(r - 2, 0, h * .52).rotateZ(-.35)]) mug.add(new T.Mesh(G, matiere)); mug.matrixAutoUpdate = false; g.add(mug)
  const POSE = new T.Matrix4().makeTranslation(MUG.x, MUG.y, MUG.z), REL = pose(Object.fromEntries(J.map(j => [j, P[j](PRISE)])), LI.map(() => new T.Matrix4()))[nomL.paume].clone().invert().multiply(POSE)
  const fils = CAPTEURS.map(([f, noms, dx, dy, de]) => ({ ...fil(T, g, C.filter(b => b.f === f), f === 'lidar'), b: corps(f), dx, dy, de, deux: noms[0].length > 1 }))
  return (u, H, base, main) => {
    const t = quand(u), cap = P.cap(t), bal = P.balaye(t)
    uVue.uPx.value = H / 2 / Math.tan(12 * rad); uVue.uMug.value = t > PRISE ? 1e4 : MUG.z + (MUG.h + 2) * P.mug(t) - 1; uVue.uLoin.value = 1 - .55 * sm(8.06, 8.3, t); for (let i = 0; i < 7; i++) uVue.uObj.value[i] = i === 6 && t > PRISE - .1 ? 0 : connu(i, t)
    N[0].visible = bal > 0; N[0].front.value = bal * 1.02; N[1].front.value = t < 7.36 ? -1 : clamp((cap - 2) / 352) * 1.02; N[2].front.value = t < 8.08 ? -1 : sm(8.12, 8.42, t) * 1.1
    faisceau.visible = bal > 0 && bal < 1; faisceau.rotation.z = bal * TAU - .8; faisceau.material.opacity = Math.min(1, bal * 12, (1 - bal) * 12)
    const a = P.oeil(t), b = P.oeilMain(t); oeil.visible = a > 0; oeilMain.visible = b > 0
    if (a > 0) { oeil.position.copy(ou(scene)); oeil.quaternion.setFromAxisAngle(Z, cap * rad).multiply(q.setFromUnitVectors(Y, bas)); oeil.scale.setScalar(a); oeil.material.opacity = .8 * a }
    if (b > 0) { oeilMain.position.copy(ou(prise)); oeilMain.quaternion.setFromUnitVectors(Y, v.set(-1, 0, 0).transformDirection(prise.M4)); oeilMain.scale.setScalar(b); oeilMain.material.opacity = b }
    const m = P.mug(t); mug.visible = m > 0; t > PRISE ? mug.matrix.copy(main).multiply(REL) : mug.matrix.copy(POSE); mug.matrixWorldNeedsUpdate = true; matiere.clippingPlanes[0].constant = mug.matrix.elements[14] - 8 + (MUG.h + 24) * m
    const s = clamp((u * DUREE - 7.35) / (DUREE - 7.35)), angle = -.6 - TAU * (1 - s) ** 2.2
    for (const k of fils) { const o = sm(k.de, k.de + .06, t); k.m.visible = o > 0; if (!o) continue; const [X, Yp] = coude(plan.vu(ou(k.b)), k); plan.pose(k.m, X + Math.sign(k.dx) * (14 + TAILLE / 2), Yp, ou(k.b), TAILLE); k.tourne(angle, o) }
  }
}
// where the line from a sensor ends, beside its name
const coude = ([x, y], { dx, dy }) => [x + dx + Math.sign(dx) * 34, y + dy]
// a sensor as a wire frame, hidden lines hidden: the sharp edges of its own CAD, over a dark body
function fil(T, g, l, debout) {
  const p = [], ix = [], cles = new Map(), v = new T.Vector3(), R = new T.Matrix4().copy(l[0].R).transpose(); if (debout) R.premultiply(new T.Matrix4().makeRotationX(-Math.PI / 2))
  for (const b of l) { const G = b.lot.geometry, { vertexStart: v0, vertexCount: n, indexStart: i0, indexCount: m } = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id)), id = []; for (let i = 0; i < n; i++) { v.fromBufferAttribute(G.attributes.position, v0 + i).sub(l[0].c).applyMatrix4(R); const k = [v.x, v.y, v.z].map(a => Math.round(a * 12)).join(); if (!cles.has(k)) { cles.set(k, p.length / 3); p.push(v.x, v.y, v.z) } id.push(cles.get(k)) } for (let i = 0; i < m; i += 3) { const t = [0, 1, 2].map(k => id[G.index.getX(i0 + i + k) - v0]); if (new Set(t).size === 3) ix.push(...t) } }
  const at = i => new T.Vector3(p[3 * i], p[3 * i + 1], p[3 * i + 2]), bords = new Map(), s = [], lo = new T.Vector3(1e9, 1e9, 1e9), hi = lo.clone().negate(); for (let i = 0; i < p.length / 3; i++) { lo.min(at(i)); hi.max(at(i)) }
  for (let i = 0; i < ix.length; i += 3) { const t = [ix[i], ix[i + 1], ix[i + 2]], [a, b, c] = t.map(at), n = b.clone().sub(a).cross(c.clone().sub(a)).normalize(); for (let k = 0; k < 3; k++) { const x = t[k], y = t[(k + 1) % 3], e = Math.min(x, y) + '_' + Math.max(x, y), w = bords.get(e); if (w && w.dot(n) < .86) s.push(...at(x).toArray(), ...at(y).toArray()); bords.set(e, n) } }
  const m = new T.Group(), dedans = new T.Group(), c = lo.clone().add(hi).multiplyScalar(-.5), large = Math.hypot(hi.x - lo.x, hi.z - lo.z), o = { value: 0 }, geo = (a, i) => { const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(new Float32Array(a), 3)); if (i) G.setIndex(i); return G.translate(c.x, c.y, c.z) }, mat = (fs, x) => new T.ShaderMaterial({ uniforms: { o }, transparent: true, vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `uniform float o; void main() { gl_FragColor = ${fs}; }`, ...x })
  for (const [x, i] of [[new T.Mesh(geo(p, ix), mat('vec4(.24, .245, .265, o)', { side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 4 })), 5], [new T.LineSegments(geo(s), mat('vec4(1., 1., 1., o)')), 6]]) { x.renderOrder = i; x.layers.set(1); x.frustumCulled = false; dedans.add(x) }
  dedans.scale.setScalar(1 / large); m.add(dedans); m.visible = false; g.add(m)
  return { m, tourne(a, op) { dedans.rotation.set(.38, a, 0); o.value = op } }
}

/* ---------- over the picture: the brackets around what One recognises, their names, then the names of the sensors ---------- */
export function reperes(u, _, trait, note, plan, C) {
  const t = quand(u), f = x => x.toFixed(1), dit = l => l[EN ? 1 : 0]
  OBJETS.forEach(([nom, [a, b]], i) => {
    const o = connu(i, t), e = (1 - o) * 60 + (i === 6 ? 14 : 24); if (o < .004) return note(i, { d: '', x: 0, y: 0, dy: 0, texte: '', o: 0, ou: 'b' })
    const p = Array.from({ length: 8 }, (_, k) => plan.vu([k & 1 ? b[0] + e : a[0] - e, k & 2 ? b[1] + e : a[1] - e, k & 4 ? b[2] + e : Math.max(2, a[2] - e)])), h = p.slice(4).reduce((m, q) => q[1] < m[1] ? q : m); let d = ''
    p.forEach(([x, y], k) => { for (const c of [1, 2, 4]) { const [X, Y] = p[k ^ c]; d += `M${f(x)} ${f(y)}l${f((X - x) * .2)} ${f((Y - y) * .2)}` } })
    note(i, { d, x: f(clamp(h[0], 90, 1334)), y: f(Math.max(40, h[1] - 16)), dy: 0, texte: dit(nom), en: nom[1], o, ou: 'b' })
  })
  let k = 7
  for (const [n, noms, dx, dy, de] of CAPTEURS) {
    const b = C.find(b => b.f === n), o = sm(de, de + .06, t), [x, y] = plan.vu(b.c.clone().applyMatrix4(b.M4)), [X, Y] = coude([x, y], { dx, dy }), g = dx < 0, tx = f(X + Math.sign(dx) * (28 + TAILLE)), l = dit(noms)
    l.forEach((m, i) => note(k++, { d: i || !o ? '' : `M${f(x)} ${f(y)}L${f(x + dx)} ${f(Y)}H${f(X)}`, x: tx, y: f(Y), dy: l.length < 2 ? '.35em' : i ? '.92em' : '-.2em', texte: m, en: noms[1][i], o, ou: g ? 'g' : 'd' }))
  }
}
