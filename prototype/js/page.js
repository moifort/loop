// The page: reads robot.bin, places the detailed electronics, moves the camera, fills the texts
import * as T from '../vendor/three.js'
import { Studio, physique, profondeur, FOND } from './rendu.js'
import { Atelier, CONSTRUIT, COULEURS, incline, carteBras } from './composants.js'
import { FICHES, ZONES, BOUTS, DANS_LE_S } from './fiches.js'
const $ = s => document.querySelector(s), V = (x, y, z) => new T.Vector3(x, y, z), cv = $('#toile'), vue = $('#vue'), etat = $('#etat')
const params = new URLSearchParams(location.search), petit = () => innerWidth <= 860, leger = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 820
const E = { mode: params.get('mode') || 'coque', pose: +(params.get('pose') ?? 1), station: +(params.get('station') ?? 0), comp: null, zone: null }, vu = { pose: E.pose, elec: 0 }
const calme = matchMedia('(prefers-reduced-motion: reduce)').matches

// ================================================================ the file
async function lit(url) {
  const r = await fetch(url); if (!r.ok) throw Error(r.status); const total = +r.headers.get('content-length') || 5.2e6; let n = 0
  const c = r.body.pipeThrough(new TransformStream({ transform(b, k) { n += b.length; etat.lastElementChild.style.setProperty('--p', Math.min(96, 100 * n / total) + '%'); k.enqueue(b) } })).pipeThrough(new DecompressionStream('gzip')); return new Uint8Array(await new Response(c).arrayBuffer())
}
function geo(v, f) { // flat triangles, normals smoothed where the edge is under 28 degrees
  const n = f.length, P = new Float32Array(n * 3), N = new Int16Array(n * 3), F = new Float32Array(n), t0 = new Uint32Array(v.length / 3 + 1), W = new Float32Array(n)
  for (let i = 0; i < n; i++) { const a = f[i] * 3; P[i * 3] = v[a] / 20; P[i * 3 + 1] = v[a + 1] / 20; P[i * 3 + 2] = v[a + 2] / 20 }
  for (let i = 0; i < n; i += 3) { const o = i * 3, ax = P[o + 3] - P[o], ay = P[o + 4] - P[o + 1], az = P[o + 5] - P[o + 2], bx = P[o + 6] - P[o], by = P[o + 7] - P[o + 1], bz = P[o + 8] - P[o + 2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, l = Math.hypot(x, y, z) || 1; F[i] = x / l; F[i + 1] = y / l; F[i + 2] = z / l; W[i] = l }
  for (let i = 0; i < n; i++) t0[f[i] + 1]++; for (let i = 1; i < t0.length; i++) t0[i] += t0[i - 1]
  const pl = t0.slice(), L = new Uint32Array(n); for (let i = 0; i < n; i++) L[pl[f[i]]++] = i - i % 3
  for (let i = 0; i < n; i++) { const a = i - i % 3; let x = 0, y = 0, z = 0; for (let k = t0[f[i]]; k < t0[f[i] + 1]; k++) { const b = L[k]; if (F[a] * F[b] + F[a + 1] * F[b + 1] + F[a + 2] * F[b + 2] > .883) { x += F[b] * W[b]; y += F[b + 1] * W[b]; z += F[b + 2] * W[b] } } const l = 32767 / (Math.hypot(x, y, z) || 1); N[i * 3] = x * l; N[i * 3 + 1] = y * l; N[i * 3 + 2] = z * l }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3, true)); g.computeBoundingSphere(); g.computeBoundingBox(); return g
}
function piece(o, p) { // zigzag varints: x, y, z deltas, then the indices
  const B = o.b; let i = o.i; const s = () => { let r = 0, k = 0, x; do { x = B[i++]; r |= (x & 127) << k; k += 7 } while (x > 127); return r & 1 ? -((r + 1) >> 1) : r >> 1 }
  const v = new Int32Array(p.nv * 3), f = new Uint32Array(p.nf * 3); for (let c = 0; c < 3; c++) { let a = 0; for (let k = 0; k < p.nv; k++) v[k * 3 + c] = a += s() }
  let h = 0; for (let k = 0; k < f.length; k++) { const x = f[k] = h - s(); if (x === h) h++ } o.i = i; return geo(v, f)
}

// ================================================================ the finishes of the printed and machined parts
const GAINE = '#ff6a08', MATIERE = {
  coque: [{ color: '#ffffff', roughness: .24, transmission: .94, ior: 1.32, thickness: 1.1, attenuationColor: new T.Color('#f4f8fa'), attenuationDistance: 9, specularIntensity: .9, sheen: 0 }, { couches: .2, peau: 1 }],
  blancmat: [{ color: '#f1f0ed', roughness: .55 }, { couches: .2 }], blanc: [{ color: '#efeeea', roughness: .5 }, { couches: .2 }], clair: [{ color: '#dce1e4', roughness: .26, clearcoat: .25, clearcoatRoughness: .3 }, { couches: .2, bord: 1 }], gris: [{ color: '#c4bfb5', roughness: .58 }, { couches: .2 }],
  orange: [{ color: '#ff5f0a', roughness: .4 }, { couches: .2 }], alu: [{ color: '#c3c7cc', roughness: .4, metalness: 1 }], acier: [{ color: '#6d7177', roughness: .5, metalness: .9 }], inox: [{ color: '#b9bdc2', roughness: .3, metalness: 1 }], anneau: [{ color: '#a6aab0', roughness: .34, metalness: 1 }],
  noir: [{ color: '#1c1d20', roughness: .58 }], silicone: [{ color: '#85898f', roughness: .85 }], servo: [{ color: '#1b1c1f', roughness: .42, metalness: .15 }], fiche: [{ color: '#eee6d2', roughness: .5 }], sangle: [{ color: '#22242a', roughness: .95, sheen: .4, sheenRoughness: .6 }], galet: [{ color: '#212226', roughness: .78 }], tresse: [{ color: GAINE, roughness: .8 }],
  ferrite: [{ color: '#a8653a', roughness: .5, metalness: .5 }], pcb: [{ color: '#14784a', roughness: .4 }], pcbbleu: [{ color: '#2c56b4', roughness: .4 }], gaineplate: [{ color: '#25272b', roughness: .8 }], repere: [{ color: '#b9b4a9', roughness: .75 }], bloc: [{ color: '#191a1d', roughness: .5 }],
}
const CABLES = ['plus', 'moins', 'signal', 'usb'], VRAIE = { plus: COULEURS.rouge, moins: '#1b1c1f', signal: '#eeede9', usb: '#3b3e45' }
const S = new Studio(cv, { leger }), objets = [], groupes = {}, comps = {}, mats = {}, points = []; let D, sale = 2
// a group: what fades together
const groupe = (cle, m) => mats[cle] ??= (() => { const [o, h] = MATIERE[m] || [{ color: GAINE, roughness: .55 }, {}], k = physique(o, h); k.userData.base = 1; k.userData.m = m; return k })()
const voile = (m, a) => { m.userData.alpha.value = a * (m.userData.base ?? 1) }
const pose3 = new T.Matrix4()
function ajoute(mesh, l, info = {}) { mesh.matrixAutoUpdate = false; mesh.castShadow = mesh.receiveShadow = true; S.S.add(mesh); objets.push({ o: mesh, l, ...info }); return mesh }

function monte() {
  const lieu = n => new T.Matrix4().set(...D.lieux[n].M, 0, 0, 0, 1), fait = (id, l, f) => { const a = new Atelier(id); f(a); a.fini(); ajoute(a.g, l, { c: id, det: a }); (comps[id] ??= []).push(a.g) }, C = CONSTRUIT, b = (...p) => D.bornes.filter(x => p.includes(x.p))
  fait('batterie', 'chassis', C.batterie); fait('fb', 'chassis', C.porte); fait('k1', 'chassis', C.relais); fait('conv5', 'chassis', C.conv5); fait('pi', 'chassis', C.pi); fait('cr', 'chassis', a => C.carte(a)); fait('rm', 'chassis', C.relaisRoues); fait('bornes', 'chassis', a => C.bornes(a, b('bornes', 'borne_12v', 'bornes_charge')))
  fait('frein', 'chassis', C.frein); fait('diode', 'chassis', C.diode); fait('prise', 'chassis', C.prise); fait('arret', 'chassis', C.arret); fait('lidar', 'chassis', C.lidar); fait('recepteur', 'chassis', C.recepteur)
  fait('bornesJ', 'chassis', a => C.bornes(a, b('bornes_j1'))); fait('bornesJ', 's2_1', a => C.bornes(a, b('bornes_j2'))); fait('bornesS', 's3_1', a => C.bornes(a, b('bornes_s3')))
  fait('gemini', 's3_1', a => C.gemini(a, incline(45))); fait('hub', 's3_1', a => C.hub(a, incline(43.5))); fait('conv3', 's3_1', a => C.convHub(a, incline(64))); fait('cb', 's3_1', a => C.carte(a, carteBras())); fait('cam', 'paume', a => C.cameraMain(a, lieu('camera_prise'), lieu('prise_camera')))
  for (const n in D.lieux) if (n.startsWith('moteur')) { const j = n.at(-1), gros = '1234'.includes(j) && n.length === 9, id = n.length === 9 ? 'j' + j : 'roues'; fait(id, D.lieux[n].l, a => { a.modele = j === '5' && !gros ? 'STS3250' : 'STS3215'; C.servo(a, lieu(n), gros) }) }
  // the wires of the base, one by one: several conductors run side by side
  for (const f of D.fils) { const P = [], n = f.p.length / 3; for (let i = 0; i < n; i++) P.push(V(f.p[i * 3], f.p[i * 3 + 1], f.p[i * 3 + 2])); const k = f.c.length, c = new T.CatmullRomCurve3(P, false, 'centripetal'), N = Math.max(8, n * 2), g = new T.Group(), fr = c.computeFrenetFrames(N, false), pts = c.getSpacedPoints(N)
    f.c.forEach((coul, i) => { const r = k > 1 ? Math.max(.62, f.r * .46) : Math.max(.7, f.r), t = pts.map((p, j) => { if (k < 2) return p; const an = j * .16 + i * 2 * Math.PI / k; return p.clone().addScaledVector(fr.normals[j], Math.cos(an) * r * 1.12).addScaledVector(fr.binormals[j], Math.sin(an) * r * 1.12) }), m = physique({ color: COULEURS[coul], roughness: coul === 'etain' ? .3 : .44, metalness: coul === 'etain' ? 1 : 0 }); m.userData.base = 1; const w = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(t, false, 'centripetal'), N, r, leger ? 8 : 12), m); w.castShadow = w.receiveShadow = true; w.geometry.computeBoundingSphere(); g.add(w) })
    ajoute(g, 'chassis', { fil: f.n, bouts: (BOUTS[f.n] || '').split(' ') }) }
}
function place(t) { // the joints, from folded (0) to unfolded (1)
  const n = D.poses.length - 1, i = Math.min(n - 1, t * n | 0), k = t * n - i, A = D.poses[i], B = D.poses[i + 1]; D.M = {}
  D.liens.forEach((l, j) => { D.M[l] = new T.Matrix4().set(...A[j].map((a, c) => a + (B[j][c] - a) * k), 0, 0, 0, 1) }); for (const x of objets) { x.o.matrix.copy(D.M[x.l] || pose3); x.o.matrixWorldNeedsUpdate = true }
}

// ================================================================ what is shown, and how much
const STRUCTURE = { coque: { clair: .5, tresse: 1 }, nue: { clair: .3, tresse: 1 }, elec: { clair: .07, blanc: .09, alu: .2, acier: .34, inox: .3, anneau: .5, galet: .16, noir: .2, silicone: .3, sangle: .12, orange: 0, tresse: 0, gris: .12, blancmat: 0 } }
function aspect() {
  const el = E.mode === 'elec', sel = E.comp, marques = sel ? FICHES[sel].r : [], touche = l => l.some(x => marques.includes(x)); vue.dataset.mode = E.mode
  for (const x of objets) { const p = x.p, o = x.o; let a = 1, vis = true
    if (p) { const m = p.m
      if (p.l === 'station') vis = !!E.station; if (p.s) vis = E.mode === 'coque'
      if (CABLES.includes(m)) { o.material.color.set(el ? VRAIE[m] : GAINE); if (sel) a = touche(DANS_LE_S[m].split(' ')) ? 1 : .1 }
      else { a = STRUCTURE[E.mode][m] ?? 1; if (el && (p.c || m === 'servo' || m === 'fiche')) a = sel ? (p.c === sel ? 1 : .13) : 1; if (el && p.l === 'station') a = m === 'gris' ? .14 : 1; if (el && p.l === 'station' && sel && sel !== 'station') a *= .3 }
      voile(o.material, a); o.visible = vis && a > .01; o.customDepthMaterial = profondeur(p.m === 'coque' ? .3 : a < .3 ? .05 : Math.round(a * 10) / 10); o.castShadow = p.m === 'coque' || a > .3 }
    else if (x.c) { a = el && sel && sel !== x.c ? .13 : 1; for (const m of x.det.mats) voile(m, a); o.traverse(k => { if (k.isMesh) { k.castShadow = a > .3; k.customDepthMaterial = profondeur(k.material.userData.base < 1 ? .2 : 1) } }) }
    else if (x.fil) { a = el && sel ? (touche(x.bouts) ? 1 : .1) : 1; for (const k of o.children) { voile(k.material, a); k.castShadow = a > .3; k.customDepthMaterial = profondeur(1) } }
  }
  boutons(); sale = 2
}
const boutons = () => document.querySelectorAll('.reglages button').forEach(b => b.setAttribute('aria-pressed', String(E[b.parentNode.dataset.r]) === b.dataset.v))

// ================================================================ the eye
const oeil = { x: 0, y: 0, z: 600, d: 4400, a: -2.12, h: .13, s: 0, m: 0 }, but = { ...oeil }
const tan = () => Math.tan(S.cam.fov * Math.PI / 360)
function boite(ids) { const b = new T.Box3(), t = new T.Box3(); for (const x of objets) { const c = x.c || x.p?.c; if (!ids.includes(c)) continue; if (x.p) { t.copy(x.o.geometry.boundingBox).applyMatrix4(x.o.matrix); b.union(t) } else x.o.traverse(k => { if (k.isMesh) { k.geometry.boundingBox || k.geometry.computeBoundingBox(); b.union(t.copy(k.geometry.boundingBox).applyMatrix4(x.o.matrix)) } }) } return b }
function vise(b, marge, a, h) { // the eye that frames a box, beside the panel or above it
  const c = b.getCenter(V(0, 0, 0)), s = b.getSize(V(0, 0, 0)), L = s.length() * marge, w = S.cam.aspect, el = E.mode === 'elec', libreW = el && !petit() ? Math.max(.45, 1 - 400 / innerWidth) : 1, libreH = el && petit() ? .42 : .8
  Object.assign(but, { x: c.x, y: c.y, z: c.z, d: Math.max(330, L / 2 / tan() / Math.min(libreH, w * libreW)), s: el && !petit() ? .5 * 392 / innerWidth * 2 : 0, m: el && petit() ? .24 : 0 }); if (a != null) { let q = a; while (q - oeil.a > Math.PI) q -= 2 * Math.PI; while (q - oeil.a < -Math.PI) q += 2 * Math.PI; but.a = q } if (h != null) but.h = h; sale = 1
}
const ENTIER = () => { const p = E.pose, b = new T.Box3(V(p ? -300 : -300, -130, 0), V(p ? 460 : 300, 130, p ? 1390 : 775)); if (E.station) b.union(new T.Box3(V(-180, -130, 0), V(0, 340, 40))); return b }
const PLAN = { socle: [-.95, .62], epaule: [-1.4, .12], haut: [-2.35, .26], bras: [-1.25, .2], main: [-1.15, .22], station: [-3.9, .45] }
function cadre(rapide) {
  if (E.comp) vise(boite([E.comp]), E.comp === 'roues' || E.comp === 'station' ? 1 : 1.75, ...FICHES[E.comp].vue)
  else if (E.zone) vise(boite(Object.keys(FICHES).filter(k => FICHES[k].z === E.zone)), 1.02, ...PLAN[E.zone])
  else { const b = ENTIER(), s = b.getSize(V(0, 0, 0)); vise(b, 1, ...(rapide === 2 ? [-2.12, E.station ? .3 : .13] : [])); const lw = E.mode === 'elec' && !petit() ? 1 - 400 / innerWidth : 1, lh = petit() ? (E.mode === 'elec' ? .43 : .6) : E.station ? .64 : .76; but.d = Math.max(s.z / 2 / tan() / lh, Math.hypot(s.x * .88, s.y) / 2 / tan() / (S.cam.aspect * lw * .84)) + 250; if (petit() && E.mode !== 'elec') but.m = .03 }
  if (rapide === 1) Object.assign(oeil, but)
}
const zoom = k => { but.d = Math.min(9000, Math.max(170, but.d * k)); sale = 1 }
function choisit(id) { E.comp = id; if (id) { E.zone = FICHES[id].z; E.mode = 'elec'; if (FICHES[id].z === 'station') E.station = 1 } ; ouvre(); aspect(); requestAnimationFrame(() => cadre()) }
const doigts = new Map(); let ecart = 0, tape = null
cv.onpointerdown = e => { doigts.set(e.pointerId, [e.clientX, e.clientY]); ecart = 0; tape = doigts.size === 1 ? [e.clientX, e.clientY, performance.now()] : null; if (e.pointerType === 'mouse') cv.setPointerCapture(e.pointerId) }
cv.onpointercancel = e => { doigts.delete(e.pointerId); ecart = 0; tape = null }
cv.onpointerup = e => { doigts.delete(e.pointerId); ecart = 0; if (tape && Math.hypot(e.clientX - tape[0], e.clientY - tape[1]) < 6 && performance.now() - tape[2] < 500) { const c = sous(e); if (c) choisit(c); else if (E.comp) { E.comp = null; ouvre(); aspect(); cadre() } } tape = null }
cv.onpointermove = e => { const p = doigts.get(e.pointerId); if (!p) { if (e.pointerType === 'mouse' && E.mode !== 'coque') survol(e); return } const dx = e.clientX - p[0], dy = e.clientY - p[1]; p[0] = e.clientX; p[1] = e.clientY
  if (doigts.size > 1) { const [a, b] = [...doigts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (ecart) zoom(ecart / d); ecart = d; glisse(dx / 2, dy / 2) } else if (e.shiftKey || e.buttons === 2) glisse(dx, dy); else { but.a -= dx * .0065; but.h = Math.min(1.45, Math.max(.01, but.h + dy * .005)); sale = 1 } }
const glisse = (dx, dy) => { const k = oeil.d * tan() * 2 / cv.clientHeight; but.x += Math.sin(but.a) * dx * k; but.y -= Math.cos(but.a) * dx * k; but.z = Math.min(1500, Math.max(10, but.z + dy * k)); sale = 1 }
cv.oncontextmenu = e => e.preventDefault()
cv.addEventListener('wheel', e => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); zoom(Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * .008)) }, { passive: false }) // the wheel alone scrolls the page
cv.onkeydown = e => { const k = { ArrowLeft: [-.14, 0], ArrowRight: [.14, 0], ArrowUp: [0, .09], ArrowDown: [0, -.09] }[e.key]; if (k) { but.a += k[0]; but.h = Math.min(1.45, Math.max(.01, but.h + k[1])); sale = 1; e.preventDefault() } else if (e.key === '+' || e.key === '=') zoom(.85); else if (e.key === '-') zoom(1.18); else if (e.key === 'Escape' && E.comp) { E.comp = null; ouvre(); aspect(); cadre() } }
const rayon = new T.Raycaster(); let dernier = 0
function sous(e) { if (E.mode === 'coque' || !D) return null; const r = cv.getBoundingClientRect(); rayon.setFromCamera(new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), S.cam); const l = objets.filter(x => (x.c || x.p?.c) && x.o.visible); const h = rayon.intersectObjects(l.map(x => x.o), true)[0]; if (!h) return null; let o = h.object; while (o && !l.some(x => x.o === o)) o = o.parent; const x = l.find(x => x.o === o); return x ? x.c || x.p.c : null }
function survol(e) { const t = performance.now(); if (t - dernier < 70) return; dernier = t; cv.classList.toggle('main', !!sous(e)) }

// ================================================================ loop: a plain picture while it moves, then the photo comes up
const taille = () => { const w = vue.clientWidth, h = vue.clientHeight, px = leger ? 1.6e6 : 5.2e6; S.taille(w, h, Math.min(devicePixelRatio, 2, Math.sqrt(px / w / h))); sale = 2 }
let avant = 0, visible = true, tranquille = 0
function image(t) {
  requestAnimationFrame(image); const dt = Math.min(.05, (t - avant) / 1000); avant = t; if (!visible || document.hidden) return; let bouge = false
  if (vu.pose !== E.pose) { vu.pose = calme ? E.pose : vu.pose < E.pose ? Math.min(E.pose, vu.pose + dt / 4.2) : Math.max(E.pose, vu.pose - dt / 4.2); place(vu.pose); bouge = true; if (vu.pose === E.pose && (E.comp || E.zone)) cadre() }
  const k = calme ? 1 : 1 - Math.exp(-dt * 6.5); for (const c in oeil) { const e = but[c] - oeil[c], s = c === 'a' || c === 'h' || c === 's' || c === 'm' ? 2e-4 : .06; if (Math.abs(e) > s) { oeil[c] += e * k; bouge = true } else oeil[c] = but[c] }
  if (bouge || sale) { sale = 0; tranquille = 0; camera(); S.bouge(); etiquettes(); return }
  if (++tranquille > 3) S.repose()
}
function camera() {
  const c = S.cam, H = oeil.d * tan(), sx = oeil.s * H * c.aspect, dir = V(Math.cos(oeil.a) * Math.cos(oeil.h), Math.sin(oeil.a) * Math.cos(oeil.h), Math.sin(oeil.h)), d = V(-Math.sin(oeil.a), Math.cos(oeil.a), 0), haut = V(0, 0, 0).crossVectors(dir, d), t = V(oeil.x, oeil.y, oeil.z).addScaledVector(d, sx).addScaledVector(haut, -oeil.m * H * 2)
  c.position.copy(t).addScaledVector(dir, oeil.d); if (c.position.z < 14) c.position.z = 14; c.near = Math.max(12, oeil.d * .05); c.far = oeil.d + 9000; c.lookAt(t); c.updateProjectionMatrix(); c.updateMatrixWorld(); S.centre.set(oeil.x, oeil.y, oeil.z); S.rayon = Math.round(Math.min(1250, Math.max(150, H * Math.max(1, c.aspect) * 1.5)) / 10) * 10
}

// ================================================================ the marks on the picture
const R = $('#reperes'), centre = {}
function reperes() {
  R.textContent = ''; points.length = 0; if (E.mode !== 'elec' || !D) return
  if (!E.zone) for (const [z, n] of ZONES) { if (z === 'station' && !E.station) continue; const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.onclick = () => { E.zone = z; ouvre(); aspect(); cadre() }; R.append(b); points.push({ b, ids: Object.keys(FICHES).filter(k => FICHES[k].z === z) }) }
  else for (const k in FICHES) if (FICHES[k].z === E.zone && k !== E.comp && !(E.comp && petit())) { const b = document.createElement('button'), s = document.createElement('span'); b.type = 'button'; b.className = 'point'; s.textContent = FICHES[k].nom; b.append(s); b.setAttribute('aria-label', FICHES[k].nom); b.onclick = () => choisit(k); R.append(b); points.push({ b, ids: [k] }) }
}
const pv = V(0, 0, 0), w0 = V(0, 0, 0)
function etiquettes() { const w = vue.clientWidth, h = vue.clientHeight, lim = E.mode === 'elec' && !petit() ? w - 400 : w - 8, bas = E.mode === 'elec' && petit() ? h * .62 : h - 80
  for (const p of points) { boite(p.ids).getCenter(w0); pv.copy(w0).project(S.cam); p.x = (pv.x + 1) / 2 * w; p.y = (1 - pv.y) / 2 * h }
  if (E.zone) for (let t = 0; t < 24; t++) for (let i = 0; i < points.length; i++) for (let j = 0; j < i; j++) { const a = points[i], b = points[j], dx = a.x - b.x || .1, dy = a.y - b.y || .1, d = Math.hypot(dx, dy); if (d < 25) { const k = (25 - d) / 2 / d; a.x += dx * k; a.y += dy * k; b.x -= dx * k; b.y -= dy * k } } // marks never sit on each other
  for (const p of points) { const { x, y } = p, la = x > 8 && x < lim && y > 56 && y < bas; p.b.style.visibility = la ? 'visible' : 'hidden'; p.b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%)` } }

// ================================================================ the panel
let FILS = { noms: {}, fils: [] }; const nb = (x, d = 2) => x.toLocaleString('fr-FR', { maximumFractionDigits: d }), long = m => m < 1 ? `${Math.round(m * 100)} cm` : `${nb(m)} m`, amp = a => a === 0 ? '–' : a < .1 ? `${Math.round(a * 1000)} mA` : `${nb(a)} A`
const teinte = c => COULEURS[c] || (c === 'USB' ? '#3b3e45' : c.startsWith('patte') ? COULEURS.etain : '#999'), el = (n, t, c) => { const e = document.createElement(n); if (t != null) e.textContent = t; if (c) e.className = c; return e }, puce = c => { const i = el('i', null, 'c'); i.style.background = teinte(c); return i }
const vers = r => { const k = r.split('.')[0]; for (const i in FICHES) if (FICHES[i].r.includes(k)) return i; return null }, nomDe = r => FILS.noms[r.split('.')[0]] || r
function ouvre() {
  const p = $('#panneau'), f = $('#fiche'), l = $('#liste'); p.hidden = E.mode !== 'elec'; l.hidden = !!E.comp; f.hidden = !E.comp; reperes(); if (p.hidden) return
  if (!E.comp) { l.textContent = ''; if (E.zone) { const b = el('button', 'Tout le robot'); b.type = 'button'; b.onclick = () => { E.zone = null; ouvre(); aspect(); cadre() }; l.append(b) }
    for (const [z, n] of ZONES) { if (E.zone && z !== E.zone) continue; l.append(el('h3', n)); for (const k in FICHES) if (FICHES[k].z === z) { const b = el('button', FICHES[k].nom); b.type = 'button'; b.onclick = () => choisit(k); l.append(b) } } p.scrollTop = 0; return }
  const c = FICHES[E.comp]; f.textContent = ''; const b = el('button', '‹ ' + ZONES.find(z => z[0] === c.z)[1], 'retour'); b.type = 'button'; b.onclick = () => { E.comp = null; ouvre(); aspect(); cadre() }; f.append(b, el('h3', c.nom), el('p', c.ref, 'ref'), el('p', c.role, 'role')); const d = el('dl'); for (const [k, v] of c.q) d.append(el('dt', k), el('dd', v)); f.append(d); if (c.note) f.append(el('p', c.note, 'note'))
  if (c.prix) { const q = el('p', null, 'prix'), a = el('a', 'Voir chez le vendeur'); a.href = c.lien; a.target = '_blank'; a.rel = 'noopener'; q.append(el('span', c.prix), a); f.append(q) }
  const L = FILS.fils.filter(x => c.r.includes(x[1].split('.')[0]) || c.r.includes(x[2].split('.')[0])); if (L.length) { f.append(el('h4', `${L.length} fil${L.length > 1 ? 's' : ''} branché${L.length > 1 ? 's' : ''}`)); const o = el('ol'); for (const x of L) { const li = el('li'), s = el('span'), ici = c.r.includes(x[1].split('.')[0]); s.append(`${ici ? 'Vers' : 'De'} ${nomDe(ici ? x[2] : x[1])}`, el('small', `${x[0]} · ${x[4]} · ${long(x[5])} · ${amp(x[6])}${x[7] > x[6] ? `, ${amp(x[7])} en pointe` : ''}`)); li.append(puce(x[3]), s); o.append(li) } f.append(o) } p.scrollTop = 0
}
document.querySelector('.reglages').onclick = e => { const b = e.target.closest('button'); if (!b) return; const r = b.parentNode.dataset.r; if (r === 'mode') { E.mode = b.dataset.v; E.comp = null; E.zone = null } else if (r === 'pose') { E.pose = +b.dataset.v } else E.station = E.station ? 0 : 1; if (r === 'station' && !E.station && E.zone === 'station') E.zone = E.comp = null; ouvre(); aspect(); if (r === 'station' && E.station && !E.comp && !E.zone) { cadre(); but.a = -3.75; but.h = .32 } else cadre() }
document.querySelector('.zoom').onclick = e => { const b = e.target.closest('button'); if (!b) return; if (+b.dataset.z) zoom(+b.dataset.z); else { E.comp = E.zone = null; ouvre(); aspect(); cadre(2) } }

// ================================================================ the texts under the picture
const va = k => { choisit(k); vue.scrollIntoView({ behavior: calme ? 'auto' : 'smooth' }) }
function textes() {
  const CH = [['Les moteurs', 'L’arrêt d’urgence les coupe d’un coup, sans passer par l’ordinateur.', [['', 'batterie|Batterie|12 V', '', 'f1|F1|25 A', '', 'bornes|Borne W1', '', 'k1|Relais|arrêt d’urgence', '', 'fb|Porte-fusibles'], ['Voie A', '|Fusible|10 A', '', 'j1|J1', '', 'j2|J2'], ['Voie B', '|Fusible|10 A', '', 'bornesS|Tête', '', 'j3|J3', '', 'j4|J4', '', 'f4|F4|7,5 A', '', 'j5|J5', '', 'j6|J6', '', 'j7|J7'], ['Voie C', '|Fusible|5 A', '', 'rm|Relais des roues', '', 'cr|Carte des roues', '', 'roues|Quatre roues'], ['Voie D', '|Fusible|10 A', '', 'diode|Diode de protection']]],
    ['L’ordinateur', 'Il reste allumé quand on coupe les moteurs.', [['', 'bornes|Borne W1', '', 'f2f3|F2|5 A', '', 'prise|Interrupteur', 'jaune', 'conv5|Convertisseur|12 V vers 5 V', '', 'pi|Raspberry Pi 5'], ['', 'bornesS|Tête', '', 'conv3|Convertisseur|12 V vers 5 V', '', 'hub|Hub USB']]],
    ['La charge', 'Par la prise aujourd’hui, sans fil plus tard.', [['', 'prise|Prise du chargeur|12,6 V, 4 A', '', 'f2f3|F3|5 A', '', 'bornes|Borne W1', '', 'batterie|Batterie'], ['', 'station|Station|48 V', 'vide', 'recepteur|Récepteur|12,3 V, 2 A', '', 'batterie|Batterie']]],
    ['Les ordres', 'L’ordinateur voit, décide, et parle aux moteurs.', [['', 'lidar|LiDAR', 'usb', 'pi|Raspberry Pi 5', 'usb', 'cr|Carte des roues', 'blanc', 'roues|Quatre roues'], ['', 'gemini|Caméra de tête', 'usb', 'hub|Hub USB', 'usb', 'pi|Raspberry Pi 5'], ['', 'cam|Caméra de la main', 'usb', 'hub|Hub USB', 'usb', 'cb|Carte du bras', 'blanc', 'j1|J1 à J7']]]]
  const h = $('#chemins'); for (const [t, s, rangs] of CH) { const c = el('div', null, 'chemin'); c.append(el('h3', t), el('p', s)); for (const r of rangs) { const g = el('div', null, 'rang'); r.forEach((x, i) => { if (!i) { if (x) g.append(el('span', x, 'etiq')); return } if (i % 2 === 0) { const f = el('i'); if (x === 'usb') f.className = 'usb'; else f.style.setProperty('--f', x === 'vide' ? '#ff641455' : x === 'blanc' ? '#c9cacf' : COULEURS[x] || COULEURS.rouge); g.append(f); return } const [k, n, q] = x.split('|'), b = el('button', n); b.type = 'button'; if (q) b.append(el('small', q)); b.onclick = () => va(k || 'fb'); g.append(b) }); c.append(g) } h.append(c) }
  const M = [['j1', 'J1', 'plie le buste', 87], ['j2', 'J2', 'incline la tête', 34], ['j3', 'J3', 'lève le bras', 40], ['j4', 'J4', 'plie le coude', 71], ['j5', 'J5', 'monte la main', 0], ['j6', 'J6', 'tourne la main', 0], ['j7', 'J7', 'ferme la pince', 0], ['roues', 'Quatre roues', 'roulent, tournent, vont de côté', 0]], tb = $('#tmoteurs tbody')
  for (const [k, n, f, c] of M) { const tr = el('tr'), b = el('button', n), F = FICHES[k], td = el('td'), J = el('div', null, 'jauge'); b.type = 'button'; b.onclick = () => va(k); td.append(b); if (c) { const i = el('i'); i.style.setProperty('--v', c + '%'); if (c > 80) i.style.setProperty('--k', '#d23c10'); J.append(i, `${c} %`) } const q = el('td'); q.append(c ? J : '–'); tr.append(td, el('td', f), el('td', F.ref.replace(' et réducteur', ', réducteur')), el('td', (F.q.find(x => x[0].startsWith('Couple')) || ['', ''])[1], 'n'), q); tb.append(tr) }
  const R = { rouge: 'le plus', noir: 'le retour, 0 V', jaune: 'le 12 V de l’interrupteur', orange: 'le 12 V de l’arrêt d’urgence', bleu: 'l’arrêt, lu par l’ordinateur', vert: 'le 3,3 V de l’ordinateur', blanc: 'les ordres', USB: 'les données USB' }; for (const c in R) { const li = el('li'); li.append(puce(c), `${c[0].toUpperCase() + c.slice(1)} : ${R[c]}`); $('#couleurs').append(li) }
  const t = $('#tfils tbody'), L = FILS.fils.map(x => { const tr = el('tr'), bout = r => { const d = el('td'), k = vers(r), n = nomDe(r); if (k) { const b = el('button', n); b.type = 'button'; b.onclick = () => va(k); d.append(b) } else d.append(n); d.append(el('small', ' ' + r)); return d }, c = el('td', null, 'n'); c.append(puce(x[3]), x[3]); tr.append(el('td', x[0], 'n'), bout(x[1]), bout(x[2]), c, el('td', x[4], 'n'), el('td', long(x[5]), 'n'), el('td', amp(x[6]), 'n'), el('td', amp(x[7]), 'n')); t.append(tr); return [tr, sansAccent([x[0], x[1], x[2], nomDe(x[1]), nomDe(x[2]), x[3], x[4]].join(' '))] })
  const filtre = () => { const m = sansAccent($('#cherche').value).split(/\s+/).filter(Boolean); let n = 0; for (const [tr, s] of L) { const ok = m.every(a => s.includes(a)); tr.hidden = !ok; n += ok } $('#compte').textContent = n ? `${n} fil${n > 1 ? 's' : ''}` : 'Aucun fil ne correspond' }; $('#cherche').oninput = filtre; filtre()
}
const sansAccent = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')

// ================================================================ start
new IntersectionObserver(e => { visible = e.at(-1).isIntersecting }, { threshold: .02 }).observe(vue)
new ResizeObserver(() => { taille(); cadre() }).observe(vue)
boutons()
try {
  const [b, f] = await Promise.all([lit('robot.bin'), fetch('fils.json').then(r => r.json())]); FILS = f; textes()
  const n = new DataView(b.buffer).getUint32(0, true), o = { b, i: 4 + n }; D = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))); let t0 = performance.now()
  for (const p of D.pieces) { const g = piece(o, p), c = CABLES.includes(p.m) ? 'cable-' + p.m : p.m + '|' + (p.c || ''); ajoute(new T.Mesh(g, groupe(c, p.m)), p.l, { p }); if (performance.now() - t0 > 60) { await new Promise(r => setTimeout(r)); t0 = performance.now() } }
  monte(); taille(); place(E.pose); vu.pose = E.pose; ouvre(); aspect(); cadre(1); if (params.get('c')) { choisit(params.get('c')); cadre(1) } else if (params.get('zone')) { E.mode = 'elec'; E.zone = params.get('zone'); ouvre(); aspect(); cadre(1) }
  for (const k of ['a', 'h', 'd']) if (params.has(k)) oeil[k] = but[k] = +params.get(k)
  etat.hidden = true; etat.style.display = 'none'; if (params.has('test')) window.studio = { S, E, oeil, but, objets, D }; requestAnimationFrame(image)
} catch (e) { console.error(e); etat.textContent = 'La 3D ne se charge pas. Rechargez la page, ou essayez un navigateur plus récent.' }
