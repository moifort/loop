// The map of the Android phone, images/plan.webp: a made-up flat, its white furniture and its walls cut at 85 cm, seen from above and a little from the front, as the 3D maps of the robot vacuum cleaners.
//   node plan.mjs ../../images > plan.json        needs puppeteer-core, Chrome and the page served on port 8766
// It prints what index.html and one.css draw over it, in the units of the drawing (384 x 400, 1 m = 44): the last turn of the LiDAR (points, vue), the ways One has taken (chemin) and the last one (trajet). The rays are worked out in the same flat, 20 cm above the floor: they meet the legs of a table, not its top
import p from 'puppeteer-core'; import fs from 'fs'; import path from 'path'
setTimeout(() => { console.error('timeout'); process.exit(1) }, 100000)
const S = 44, EL = 64 * Math.PI / 180, OX = 7, OY = 21, L = 384, H = 400, OEIL = .2, HAUT = .85

/* ---------- the flat, in metres: x to the right, y down the picture, z up ---------- */
const boites = [], ronds = [], sols = [], C = { mur: '#f3f5f8', cap: '#7886a0', blanc: '#f7f7f6', gris: '#dfe2e7', fonce: '#6d7684', noir: '#3a404a', bois: '#e2cbb0', tissu: '#e9e7e3', vert: '#9cb8a0', orange: '#ff7a33' }
const b = (x0, y0, x1, y1, z0, z1, c = 'blanc', r = .02) => boites.push({ x0, y0, x1, y1, z0, z1, c: C[c] || c, r }), o = (x, y, r, z0, z1, c = 'blanc', r1 = r) => ronds.push({ x, y, r, z0, z1, c: C[c] || c, r1 })
const mur = (x0, y0, x1, y1) => { b(x0, y0, x1, y1, 0, HAUT, 'mur', 0); b(x0, y0, x1, y1, HAUT, HAUT + .02, 'cap', 0) }
const sol = (n, x0, y0, x1, y1, sorte, c) => sols.push({ n, x0, y0, x1, y1, sorte, c })
const E = .18, I = .1      // walls outside, inside
sol('salon', 3.65, .18, 8.22, 4.8, 'bois', '#ffd0b3'); sol('cuisine', .18, .7, 3.65, 3.25, 'carreaux', '#d5e3f3'); sol('entree', .18, 3.25, 3.65, 5.45, 'bois', '#dfd9ef'); sol('bain', .18, 5.45, 3.65, 7.7, 'carreaux', '#cfe9e2'); sol('chambre', 3.65, 4.8, 7.7, 9.02, 'bois', '#dde3ec')
// outside
mur(0, .52, 3.6 - I, .7); mur(3.5, 0, 8.4, E); mur(3.5, E, 3.7, .7); mur(8.22, E, 8.4, .8); mur(8.22, 2.5, 8.4, 4.98); mur(0, .7, E, 3.85); mur(0, 4.8, E, 7.88); mur(E, 7.7, 3.6, 7.88); mur(3.5, 7.88, 3.7, 9.2); mur(3.7, 9.02, 7.88, 9.2); mur(7.7, 4.8, 7.88, 6.0); mur(7.7, 7.6, 7.88, 9.02); mur(7.88, 4.8, 8.22, 4.98)
b(8.28, .8, 8.34, 2.5, 0, HAUT, '#cfe0ee', 0); b(7.76, 6.0, 7.82, 7.6, 0, HAUT, '#cfe0ee', 0)      // two windows down to the floor
b(.05, 3.85, .12, 4.8, 0, HAUT + .02, 'fonce', 0)      // the front door
// inside, with the ways through, and the doors left open
mur(3.6, .7, 3.7, 1.3); mur(3.6, 2.6, 3.7, 3.6); mur(3.6, 4.5, 3.7, 7.7); mur(E, 3.2, 1.9, 3.3); mur(2.75, 3.2, 3.6, 3.3); mur(E, 5.4, .75, 5.5); mur(1.6, 5.4, 3.6, 5.5); mur(3.7, 4.75, 4.1, 4.85); mur(4.95, 4.75, 7.7, 4.85)
b(1.6, 5.5, 1.64, 6.32, 0, HAUT, 'blanc', 0); b(4.95, 4.85, 4.99, 5.67, 0, HAUT, 'blanc', 0)
const pieds = (x0, y0, x1, y1, z, c = 'gris', r = .022) => { for (const x of [x0, x1]) for (const y of [y0, y1]) o(x, y, r, 0, z, c) }
const chaise = (x, y, d) => { pieds(x - .17, y - .17, x + .17, y + .17, .44, 'gris', .015); b(x - .21, y - .21, x + .21, y + .21, .44, .48, 'blanc', .03); const [i, j] = { n: [0, -1], s: [0, 1], e: [1, 0], o: [-1, 0] }[d]; b(i ? x + i * .2 - .02 : x - .21, j ? y + j * .2 - .02 : y - .21, i ? x + i * .2 + .02 : x + .21, j ? y + j * .2 + .02 : y + .21, .55, .85, 'blanc', .01) }
const plante = (x, y, k = 1) => { o(x, y, .15 * k, 0, .32 * k, 'blanc', .19 * k); for (let i = 0; i < 15; i++) { const a = i * 2.4, r = .06 + .017 * i; boites.push({ feuille: 1, x: x + r * k * Math.cos(a), y: y + r * k * Math.sin(a), z: (.46 + .022 * (15 - i)) * k, s: .13 * k, c: C.vert }) } }
// kitchen: worktop, sink, hob, fridge; the table and its chairs
b(.18, .7, 2.95, 1.28, .08, .86, 'blanc', .01); b(.16, .7, 2.97, 1.31, .86, .9, 'gris', .01); b(.62, .82, 1.12, 1.18, .895, .905, 'fonce', .06); b(1.75, .8, 2.35, 1.22, .895, .91, 'noir', .03); for (const [x, y] of [[1.9, .91], [2.2, .91], [1.9, 1.11], [2.2, 1.11]]) o(x, y, .07, .91, .915, 'fonce'); b(2.99, .7, 3.58, 1.32, .04, 1.25, 'blanc', .03)
b(.8, 2.0, 1.9, 2.7, .72, .76, 'bois', .05); pieds(.88, 2.08, 1.82, 2.62, .72); chaise(1.1, 1.86, 'n'); chaise(1.6, 1.86, 'n'); chaise(1.1, 2.84, 's'); chaise(1.6, 2.84, 's'); o(1.35, 2.35, .13, .76, .8, 'orange', .17)
// living room: the sofa and its cushions, the rug, a low table, an armchair, the television, the books, a lamp, a plant
b(4.95, 1.25, 7.2, 3.05, 0, .015, '#fff6ef', .06); b(5.0, .22, 7.15, 1.1, .1, .42, 'tissu', .06); b(5.0, .22, 7.15, .46, .42, .8, 'tissu', .07); for (const x of [5.0, 6.93]) b(x, .22, x + .22, 1.1, .3, .6, 'tissu', .07); for (const x of [5.24, 6.09]) b(x, .46, x + .83, 1.12, .4, .52, 'blanc', .06); b(5.32, .48, 5.68, .66, .52, .82, 'orange', .06)
b(5.55, 1.75, 6.6, 2.35, .34, .38, 'bois', .06); pieds(5.65, 1.83, 6.5, 2.27, .34); b(5.75, 1.9, 6.05, 2.12, .38, .42, 'gris', .01); o(6.35, 2.1, .06, .38, .48)
b(7.35, 1.5, 8.1, 2.3, .1, .42, 'tissu', .08); b(7.9, 1.5, 8.12, 2.3, .42, .78, 'tissu', .07); for (const y of [1.48, 2.14]) b(7.35, y, 8.1, y + .18, .3, .58, 'tissu', .06)
b(5.5, 4.38, 7.3, 4.74, .1, .45, 'blanc', .02); b(5.85, 4.62, 6.95, 4.66, .5, 1.1, 'noir', .01)
b(7.9, 2.75, 8.2, 4.5, 0, 1.2, 'blanc', .01); for (let i = 0; i < 15; i++) b(7.86, 2.83 + i * .11, 8.0, 2.83 + i * .11 + .075, .45, .7 + .05 * (i * 7 % 3), ['gris', 'fonce', 'bois', 'orange', 'gris'][i % 5], 0)
o(4.35, .55, .15, 0, .03, 'gris'); o(4.35, .55, .012, 0, 1.15, 'gris'); o(4.35, .55, .2, 1.0, 1.3, 'blanc', .14); plante(7.8, .62, 1.15)
// hall: the mat, a chest for the shoes, a stool, One's charger
b(.32, 4.0, .92, 4.66, 0, .02, 'fonce', .03); b(2.0, 5.05, 3.35, 5.38, .06, .82, 'blanc', .02); o(2.35, 5.2, .07, .82, 1.0, 'orange', .05); b(2.7, 5.12, 3.05, 5.3, .82, .86, 'bois', .02); o(3.3, 3.62, .17, .38, .44); pieds(3.2, 3.52, 3.4, 3.72, .38, 'gris', .015); o(.72, 3.72, .28, 0, .025, 'gris')
// bathroom: the bath, the basin, the toilet, the washing machine
b(.2, 6.95, 1.95, 7.68, 0, .55, 'blanc', .09); b(.3, 7.04, 1.84, 7.59, .545, .555, '#bcd6df', .2); b(3.12, 5.75, 3.58, 6.75, .3, .8, 'blanc', .02); b(3.18, 5.95, 3.52, 6.5, .795, .81, '#bcd6df', .12); b(3.36, 7.02, 3.58, 7.46, .3, .85, 'blanc', .04); o(3.18, 7.24, .2, .05, .42, 'blanc', .23); b(2.98, 7.06, 3.36, 7.42, .42, .45, 'gris', .16); b(.2, 5.53, .72, 6.1, .02, .85, 'blanc', .02); o(.46, 5.82, .14, .85, .855, 'gris'); b(1.0, 6.25, 1.5, 6.85, 0, .02, 'blanc', .05)
// bedroom: the bed, its two tables, the wardrobe, a desk and its chair, a plant
b(5.3, 5.85, 7.1, 7.95, 0, .015, '#f6f7fa', .06); b(5.62, 6.1, 7.66, 7.7, .12, .34, 'gris', .04); b(5.64, 6.12, 7.62, 7.68, .34, .56, 'blanc', .09); b(5.6, 6.09, 6.85, 7.71, .36, .6, '#cfd8e6', .08); for (const y of [6.24, 6.96]) b(7.12, y, 7.56, y + .6, .56, .7, 'blanc', .08); b(7.64, 6.0, 7.7, 7.8, 0, .85, 'bois', .01)
for (const y of [5.55, 7.88]) { b(7.3, y, 7.66, y + .38, .1, .48, 'blanc', .02); o(7.48, y + .19, .1, .5, .72, 'blanc', .07) }
b(4.6, 8.42, 6.7, 9.0, 0, 1.3, 'blanc', .01); for (const x of [5.3, 6.0]) b(x - .006, 8.41, x + .006, 9.0, .02, 1.305, 'gris', 0)
b(3.72, 6.5, 4.3, 7.8, .7, .74, 'bois', .02); pieds(3.78, 6.56, 4.24, 7.74, .7); b(3.8, 6.95, 3.84, 7.4, .78, 1.05, 'noir', .01); b(3.98, 7.0, 4.12, 7.35, .74, .76, 'gris', .01); chaise(4.55, 7.15, 'e'); plante(7.3, 8.65, .95)

/* ---------- the LiDAR ---------- */
let graine = 7; const al = () => (graine = graine * 16807 % 2147483647) / 2147483647, bruit = s => s * Math.sqrt(-2 * Math.log(al())) * Math.cos(2 * Math.PI * al())
function rayon(x, y, a) {
  const c = Math.cos(a), s = Math.sin(a); let t = 9
  for (const q of boites) if (!q.feuille && q.z0 <= OEIL && q.z1 >= OEIL) { const l = [(q.x0 - x) / c, (q.x1 - x) / c], m = [(q.y0 - y) / s, (q.y1 - y) / s], e = Math.max(Math.min(...l), Math.min(...m)), f = Math.min(Math.max(...l), Math.max(...m)); if (e > .1 && e <= f) t = Math.min(t, e) }
  for (const q of ronds) if (q.z0 <= OEIL && q.z1 >= OEIL) { const u = q.x - x, v = q.y - y, k = u * c + v * s, d = u * u + v * v - k * k; if (k > 0 && d < q.r * q.r) { const e = k - Math.sqrt(q.r * q.r - d); if (e > .1) t = Math.min(t, e) } }
  return t
}
const ecran = (x, y, z = 0) => [OX + x * S, OY + (y * Math.sin(EL) - z * Math.cos(EL)) * S], n1 = v => +v.toFixed(1), ICI = [5.05, 2.75]
const T = Array.from({ length: 360 }, (_, i) => { const a = (i + .5) * Math.PI / 180, t = rayon(...ICI, a); return [a, t, t + bruit(.012)] })
const points = T.filter((_, i) => i % 2 === 0).map(([a, , t]) => ecran(ICI[0] + t * Math.cos(a), ICI[1] + t * Math.sin(a), OEIL).map(Math.round))
const vue = 'M' + T.map(([a, t]) => ecran(ICI[0] + t * Math.cos(a), ICI[1] + t * Math.sin(a)).map(Math.round).join(' ')).filter((v, i, l) => v !== l[i - 1]).join('L') + 'Z'
const chemin = l => { const q = l.map(k => ecran(...k)); let s = 'M' + q[0].map(n1).join(' '); for (let i = 1; i < q.length - 1; i++) { const [a, c, d] = [q[i - 1], q[i], q[i + 1]], v = k => { const x = k[0] - c[0], y = k[1] - c[1], h = Math.hypot(x, y), r = Math.min(11, h / 2); return [c[0] + x / h * r, c[1] + y / h * r].map(n1).join(' ') }; s += `L${v(a)}Q${c.map(n1).join(' ')} ${v(d)}` } return s + 'L' + q.at(-1).map(n1).join(' ') }
const ROUTES = [[[.72, 3.95], [1.4, 4.35], [2.35, 4.2], [2.35, 3.0], [2.5, 1.62], [.5, 1.6], [.5, 3.02], [2.25, 3.05], [3.0, 2.0], [4.35, 2.0], [4.6, 1.2], [4.75, 3.25], [7.55, 3.3], [7.6, 2.55], [6.9, 2.6], [6.9, 3.75], [4.45, 4.1]], [[4.5, 4.1], [4.5, 5.8], [5.2, 5.6], [7.1, 5.3], [5.1, 6.1], [5.15, 8.1], [6.9, 8.1], [6.95, 8.0]], [[1.15, 4.4], [1.15, 5.9], [2.5, 6.1], [2.6, 7.3], [2.2, 6.6], [.6, 6.6]]]
const point = (x, y) => ecran(x, y).map(n1)
console.log(JSON.stringify({ surface: Math.round(sols.reduce((s, q) => s + (q.x1 - q.x0) * (q.y1 - q.y0), 0)), points, vue, chemin: ROUTES.map(chemin), trajet: chemin([[.72, 3.72], [1.5, 4.15], [3.6, 4.08], [4.5, 3.95], ICI]), ici: point(...ICI), base: point(.72, 3.72),
  noms: { Cuisine: point(2.95, 2.7), Entree: point(1.9, 3.75), Bain: point(2.3, 6.55), Chambre: point(5.95, 5.35), Salon: point(6.1, 3.62) }, jouets: [[4.35, 3.05], [5.6, 3.35], [6.95, 2.85], [4.45, 1.75], [7.5, 3.55]].map(k => point(...k)) }))

/* ---------- the picture: many lights, one after the other, are added up. That makes soft shadows ---------- */
const nav = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await nav.newPage(); g.on('pageerror', e => console.error('!', e.message)); g.on('console', m => m.type() === 'error' && console.error('>', m.text().slice(0, 400)))
await g.goto('http://localhost:8766/one/source/README.md')
const url = await g.evaluate(async (D) => {
  const T = await import('/one/vendor/three.js'), { S, EL, OX, OY, L, H, K } = D, W = L * K, h = H * K, rendu = new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true }); rendu.setPixelRatio(1); rendu.setSize(W, h, false); rendu.setClearColor(0, 0); rendu.shadowMap.enabled = true; rendu.shadowMap.type = T.PCFShadowMap; rendu.toneMapping = T.NoToneMapping
  const scene = new T.Scene(), mat = new Map(), M = c => { let m = mat.get(c); if (!m) mat.set(c, m = new T.MeshStandardMaterial({ color: c, roughness: 1 })); return m }, pose = m => { m.castShadow = m.receiveShadow = true; scene.add(m); return m }
  for (const q of D.boites) {
    if (q.feuille) { const m = pose(new T.Mesh(new T.SphereGeometry(q.s, 14, 10), M(q.c))); m.scale.set(1, 1, .55); m.position.set(q.x, -q.y, q.z); continue }
    const l = q.x1 - q.x0, p = q.y1 - q.y0, e = q.z1 - q.z0, r = Math.min(q.r, l / 2.01, p / 2.01); let G
    if (r < .004) G = new T.BoxGeometry(l, p, e).translate(0, 0, e / 2)
    else { const s = new T.Shape(), a = l / 2, b = p / 2; s.moveTo(-a + r, -b); s.lineTo(a - r, -b); s.absarc(a - r, -b + r, r, -Math.PI / 2, 0); s.lineTo(a, b - r); s.absarc(a - r, b - r, r, 0, Math.PI / 2); s.lineTo(-a + r, b); s.absarc(-a + r, b - r, r, Math.PI / 2, Math.PI); s.lineTo(-a, -b + r); s.absarc(-a + r, -b + r, r, Math.PI, 1.5 * Math.PI); const w = Math.min(r * .55, e * .3); G = new T.ExtrudeGeometry(s, { depth: e - 2 * w, bevelEnabled: true, bevelThickness: w, bevelSize: w, bevelOffset: -w, bevelSegments: 4, curveSegments: 8 }).translate(0, 0, w) }
    pose(new T.Mesh(G, M(q.c))).position.set((q.x0 + q.x1) / 2, -(q.y0 + q.y1) / 2, q.z0)
  }
  for (const q of D.ronds) { const m = pose(new T.Mesh(new T.CylinderGeometry(q.r1, q.r, q.z1 - q.z0, 32).rotateX(Math.PI / 2), M(q.c))); m.position.set(q.x, -q.y, (q.z0 + q.z1) / 2) }
  // the floors: planks laid along the room, or tiles
  let gr = 5; const al = () => (gr = gr * 16807 % 2147483647) / 2147483647
  for (const q of D.sols) {
    const P = 220, l = q.x1 - q.x0, p = q.y1 - q.y0, c = Object.assign(document.createElement('canvas'), { width: l * P, height: p * P }), x = c.getContext('2d'); x.fillStyle = q.c; x.fillRect(0, 0, c.width, c.height)
    const ton = (v, a) => { x.fillStyle = v < .5 ? `rgb(70 45 30 / ${a * (1 - 2 * v)})` : `rgb(255 255 255 / ${a * (2 * v - 1) * 1.6})` }
    if (q.sorte === 'bois') for (let j = 0, y = 0; y < p; j++, y += .15) for (let i = -al() * 1.4; i < l; i += 1.4) { ton(al(), .16); x.fillRect(i * P, y * P, 1.4 * P, .15 * P); for (let k = 0; k < 5; k++) { x.fillStyle = `rgb(90 60 40 / ${.03 + .04 * al()})`; x.fillRect(i * P, (y + .15 * al()) * P, 1.4 * P, 1 + 2 * al()) } x.fillStyle = 'rgb(70 50 40 / .26)'; x.fillRect(i * P, y * P, 1.4 * P, 1.6); x.fillRect(i * P, y * P, 1.6, .15 * P) }
    else for (let y = 0; y < p; y += .4) for (let i = 0; i < l; i += .4) { ton(al(), .07); x.fillRect(i * P, y * P, .4 * P, .4 * P); x.fillStyle = 'rgb(255 255 255 / .85)'; x.fillRect(i * P, y * P, .4 * P, 3); x.fillRect(i * P, y * P, 3, .4 * P) }
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; const m = new T.Mesh(new T.PlaneGeometry(l, p), new T.MeshStandardMaterial({ map: t, roughness: 1 })); m.receiveShadow = true; m.position.set((q.x0 + q.x1) / 2, -(q.y0 + q.y1) / 2, 0); scene.add(m)
  }
  // x = OX + X S, y = OY + (Y sin - z cos) S: the same as ecran(), above
  const cam = new T.OrthographicCamera(-L / 2 / S, L / 2 / S, H / 2 / S, -H / 2 / S, .1, 60), mx = (L / 2 - OX) / S, my = (H / 2 - OY) / S / Math.sin(EL); cam.up.set(0, 0, 1); cam.position.set(mx, -my - 30 * Math.cos(EL), 30 * Math.sin(EL)); cam.lookAt(mx, -my, 0)
  const sun = new T.DirectionalLight('#fff', Math.PI); sun.castShadow = true; sun.shadow.mapSize.set(3072, 3072); Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 40 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .012; sun.target.position.set(4.2, -4.6, 0); scene.add(sun, sun.target, new T.HemisphereLight('#ffffff', '#e4e9f2', 1.1))
  const f = Object.assign(document.createElement('canvas'), { width: W, height: h }), x = f.getContext('2d', { willReadFrequently: true }), A = new Float32Array(W * h * 4), lin = Float32Array.from({ length: 256 }, (_, i) => (i / 255) ** 2.2), N = D.N; let tot = 0
  for (let i = 0; i < N; i++) {      // two thirds: the sky, all around; one third: a large lamp on the left, on the side of the visitor
    const cle = i % 3 === 0, u = ((i * .754877666) % 1), v = ((i * .569840291) % 1); let d
    if (cle) d = [-.6 + .4 * (u - .5), -.34 + .4 * (v - .5), 1]; else { const a = 2 * Math.PI * u, z = Math.sqrt(1 - .93 * v), r = Math.sqrt(1 - z * z); d = [r * Math.cos(a), r * Math.sin(a), z] }
    const n = Math.hypot(...d), k = cle ? 1.3 : 1; sun.position.set(4.2 + d[0] / n * 20, -4.6 + d[1] / n * 20, d[2] / n * 20); rendu.render(scene, cam); x.clearRect(0, 0, W, h); x.drawImage(rendu.domElement, 0, 0); const o = x.getImageData(0, 0, W, h).data; tot += k * .35 + k * (cle ? 1 / Math.hypot(.6, .34, 1) : .72)
    for (let j = 0; j < o.length; j += 4) { A[j] += lin[o[j]] * k; A[j + 1] += lin[o[j + 1]] * k; A[j + 2] += lin[o[j + 2]] * k; A[j + 3] += o[j + 3] }
  }
  const im = x.createImageData(W, h), G = 1.12 / tot; for (let j = 0; j < A.length; j += 4) { for (let c = 0; c < 3; c++) { const v = A[j + c] * G; im.data[j + c] = 255 * Math.min(1, (v < .8 ? v : .8 + .2 * (1 - Math.exp(-(v - .8) / .2)))) ** (1 / 2.2) } im.data[j + 3] = A[j + 3] / N } x.putImageData(im, 0, 0)
  const s = Object.assign(document.createElement('canvas'), { width: L * 2, height: H * 2 }), y = s.getContext('2d'); y.imageSmoothingQuality = 'high'; y.shadowColor = 'rgb(30 42 66 / .34)'; y.shadowBlur = 26; y.shadowOffsetY = 9; y.drawImage(f, 0, 0, L * 2, H * 2); return s.toDataURL('image/webp', .84)
}, { boites, ronds, sols, S, EL, OX, OY, L, H, K: 4, N: +process.argv[3] || 150 })
fs.writeFileSync(path.resolve(process.argv[2], 'plan.webp'), Buffer.from(url.split(',')[1], 'base64')); await nav.close(); process.exit(0)
