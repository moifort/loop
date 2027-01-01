// The page: reads robot.bin, places the detailed electronics, moves the camera, fills the texts
import * as T from '../vendor/three.js'
import { Studio, physique, voile, OMBRES, U } from './rendu.js'
import { Atelier, CONSTRUIT, COULEURS, incline, carteBras } from './composants.js'
import { roue, ROUES } from './roues.js'
import { FICHES, ZONES, BOUTS, DANS_LE_S } from './fiches.js'
import { FILS, charge, long, amp, el, puce, nomDe } from './fils.js'
const $ = s => document.querySelector(s), V = (x, y, z) => new T.Vector3(x, y, z), cv = $('#toile'), vue = $('#vue'), etat = $('#etat')
const params = new URLSearchParams(location.search), petit = () => innerWidth <= 860, leger = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 820
const E = { mode: params.get('mode') || 'coque', pose: +(params.get('pose') ?? 1), station: +(params.get('station') ?? 0), comp: null, zone: null }, vu = { pose: E.pose, elec: 0 }
const calme = matchMedia('(prefers-reduced-motion: reduce)').matches

// ================================================================ the file
async function lit(url) {
  const r = await fetch(url); if (!r.ok) throw Error(r.status); const total = +r.headers.get('content-length') || 5.2e6; let n = 0
  const c = r.body.pipeThrough(new TransformStream({ transform(b, k) { n += b.length; etat.lastElementChild.style.setProperty('--p', Math.min(96, 100 * n / total) + '%'); k.enqueue(b) } })).pipeThrough(new DecompressionStream('gzip')); return new Uint8Array(await new Response(c).arrayBuffer())
}
function geo(v, f) { // normals smoothed where the edge is under 28 degrees, then one point for all the corners that agree
  const n = f.length, nv = v.length / 3, F = new Float32Array(n), t0 = new Uint32Array(nv + 1), W = new Float32Array(n / 3), P = [], N = [], I = new Uint32Array(n)
  for (let i = 0; i < n; i += 3) { const a = f[i] * 3, b = f[i + 1] * 3, c = f[i + 2] * 3, ax = v[b] - v[a], ay = v[b + 1] - v[a + 1], az = v[b + 2] - v[a + 2], bx = v[c] - v[a], by = v[c + 1] - v[a + 1], bz = v[c + 2] - v[a + 2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, l = Math.hypot(x, y, z) || 1; F[i] = x / l; F[i + 1] = y / l; F[i + 2] = z / l; W[i / 3] = l }
  for (let i = 0; i < n; i++) t0[f[i] + 1]++; for (let i = 1; i < t0.length; i++) t0[i] += t0[i - 1]
  const pl = t0.slice(), L = new Uint32Array(n); for (let i = 0; i < n; i++) L[pl[f[i]]++] = i
  for (let s = 0; s < nv; s++) { const deb = P.length / 3; for (let k = t0[s]; k < t0[s + 1]; k++) { const a = L[k] - L[k] % 3; let x = 0, y = 0, z = 0; for (let q = t0[s]; q < t0[s + 1]; q++) { const b = L[q] - L[q] % 3; if (F[a] * F[b] + F[a + 1] * F[b + 1] + F[a + 2] * F[b + 2] > .883) { const w = W[b / 3]; x += F[b] * w; y += F[b + 1] * w; z += F[b + 2] * w } }
    const l = 32767 / (Math.hypot(x, y, z) || 1); x = Math.round(x * l); y = Math.round(y * l); z = Math.round(z * l); let j = deb; const fin = P.length / 3; while (j < fin && (Math.abs(N[j * 4] - x) > 90 || Math.abs(N[j * 4 + 1] - y) > 90 || Math.abs(N[j * 4 + 2] - z) > 90)) j++; if (j === fin) { P.push(v[s * 3] / 20, v[s * 3 + 1] / 20, v[s * 3 + 2] / 20); N.push(x, y, z, 0) } I[L[k]] = j } }
  return { P, N, I }
}
function fond(l) { // several parts of one finish on one link: one mesh
  let np = 0, ni = 0; for (const g of l) { np += g.P.length; ni += g.I.length } const P = new Float32Array(np), N = new Int16Array(np / 3 * 4), I = new Uint32Array(ni); let p = 0, i = 0
  for (const q of l) { P.set(q.P, p * 3); N.set(q.N, p * 4); for (let k = 0; k < q.I.length; k++) I[i++] = q.I[k] + p; p += q.P.length / 3 }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 4, true)); g.setIndex(new T.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g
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
const S = new Studio(cv, { leger }), objets = [], groupes = {}, comps = {}, mats = {}; let D, sale = 2
// a group: what fades together
const groupe = (cle, m) => mats[cle] ??= (() => { const [o, h] = MATIERE[m] || [{ color: GAINE, roughness: .55 }, {}], k = physique(o, h); k.userData.base = 1; k.userData.m = m; return k })()
const pose3 = new T.Matrix4()
function ajoute(mesh, l, info = {}) { mesh.matrixAutoUpdate = false; mesh.castShadow = mesh.receiveShadow = true; S.S.add(mesh); const x = { o: mesh, l, mailles: [], ...info }; mesh.traverse(k => { if (k.isMesh) { x.mailles.push(k); k.receiveShadow = true; k.customDepthMaterial = OMBRES; k.matrixAutoUpdate = false; k.material.userData.M0.value = lien(0, l); k.material.userData.M1.value = lien(1, l) } }); objets.push(x); if (x.p?.m === 'coque') S.peaux.push(mesh); return mesh }
const liens = [{}, {}], lien = (p, l) => liens[p][l] ??= (() => { const j = D.liens.indexOf(l); return j < 0 ? new T.Matrix4() : new T.Matrix4().set(...D.poses.at(p ? -1 : 0)[j], 0, 0, 0, 1) })() // where each link stands, folded and unfolded

function monte() {
  const lieu = n => new T.Matrix4().set(...D.lieux[n].M, 0, 0, 0, 1), fait = (id, l, f) => { const a = new Atelier(id).decale(DE[id]); f(a); a.fini(); ajoute(a.g, l, { c: id, det: a }); (comps[id] ??= []).push(a.g) }, C = CONSTRUIT, DE = D.deplace || {}, b = (...p) => D.bornes.filter(x => p.includes(x.p))
  fait('batterie', 'chassis', C.batterie); fait('fb', 'chassis', C.porte); fait('k1', 'chassis', C.relais); fait('conv5', 'chassis', C.conv5); fait('pi', 'chassis', C.pi); fait('cr', 'chassis', a => C.carte(a)); fait('rm', 'chassis', C.relaisRoues); fait('bornes', 'chassis', a => C.bornes(a, b('bornes', 'borne_12v', 'bornes_charge')))
  fait('frein', 'chassis', C.frein); fait('diode', 'chassis', C.diode); fait('prise', 'chassis', a => C.prise(a, DE)); fait('arret', 'chassis', C.arret); fait('lidar', 'chassis', C.lidar); fait('recepteur', 'chassis', C.recepteur)
  fait('bornesJ', 'chassis', a => C.bornes(a, b('bornes_j1'))); fait('bornesJ', 's2_1', a => C.bornes(a, b('bornes_j2'))); fait('bornesS', 's3_1', a => C.bornes(a, b('bornes_s3')))
  fait('gemini', 's3_1', a => C.gemini(a, incline(45))); fait('hub', 's3_1', a => C.hub(a, incline(43.5))); fait('conv3', 's3_1', a => C.convHub(a, incline(64))); fait('cb', 's3_1', a => C.carte(a, carteBras())); fait('cam', 'paume', a => C.cameraMain(a, lieu('camera_prise'), lieu('prise_camera')))
  for (const n in D.lieux) if (n.startsWith('moteur')) { const j = n.at(-1), gros = '1234'.includes(j) && n.length === 9, id = n.length === 9 ? 'j' + j : 'roues'; fait(id, D.lieux[n].l, a => { a.modele = j === '5' && !gros ? 'STS3250' : 'STS3215'; C.servo(a, lieu(n), gros) }) }
  // the wires of the base, one by one: several conductors run side by side
  for (const f of D.fils) { const P = [], n = f.p.length / 3; for (let i = 0; i < n; i++) P.push(V(f.p[i * 3], f.p[i * 3 + 1], f.p[i * 3 + 2])); const k = f.c.length, c = new T.CatmullRomCurve3(P, false, 'centripetal'), N = Math.max(8, n * 2), g = new T.Group(), fr = c.computeFrenetFrames(N, false), pts = c.getSpacedPoints(N)
    f.c.forEach((coul, i) => { const r = k > 1 ? Math.max(.62, f.r * .46) : Math.max(.7, f.r), t = pts.map((p, j) => { if (k < 2) return p; const an = j * .16 + i * 2 * Math.PI / k; return p.clone().addScaledVector(fr.normals[j], Math.cos(an) * r * 1.12).addScaledVector(fr.binormals[j], Math.sin(an) * r * 1.12) }), m = physique({ color: COULEURS[coul], roughness: coul === 'etain' ? .3 : .44, metalness: coul === 'etain' ? 1 : 0 }); m.userData.base = 1; const w = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(t, false, 'centripetal'), N, r, leger ? 8 : 12), m); w.castShadow = w.receiveShadow = true; w.geometry.computeBoundingSphere(); g.add(w) })
    ajoute(g, 'chassis', { fil: f.n, bouts: (BOUTS[f.n] || '').split(' ') }) }
}
const tous = () => lots.length ? [...objets, ...lots.flatMap(l => [l.plein, l.pale])] : objets
function place(t) { // the joints, from folded (0) to unfolded (1)
  const n = D.poses.length - 1, i = Math.min(n - 1, t * n | 0), k = t * n - i, A = D.poses[i], B = D.poses[i + 1]; D.M = {}
  D.liens.forEach((l, j) => { D.M[l] = new T.Matrix4().set(...A[j].map((a, c) => a + (B[j][c] - a) * k), 0, 0, 0, 1) }); for (const x of tous()) { x.o.matrix.copy(D.M[x.l] || pose3); x.o.matrixWorldNeedsUpdate = true } S.pose(t)
}

// the plain finishes of the electronics and the wires, link by link: two drawings instead of several hundred, what is there and what is faded. Each corner carries its colour
const lots = [], FADE = .12
function range() {
  const par = {}; for (const x of objets) if (!x.p) x.mailles = x.mailles.filter(k => { const m = k.material; if (m.isMeshPhysicalMaterial || m.map || m.alphaTest || m.userData.base < 1) return true; (par[x.l] ??= []).push([x, k]); k.layers.set(1); return false })
  for (const l in par) { let n = 0, ni = 0; for (const [, k] of par[l]) { n += k.geometry.attributes.position.count; ni += (k.geometry.index || k.geometry.attributes.position).count }
    const P = new Float32Array(n * 3), N = new Int16Array(n * 4), C = new Uint16Array(n * 4), F = new Uint8Array(n * 4), I = new Uint32Array(ni), bouts = [], sph = new T.Sphere(); let v = 0, i = 0
    for (const [x, k] of par[l]) { const g = k.geometry, p = g.attributes.position, q = g.attributes.normal, m = k.material, c = [m.color.r, m.color.g, m.color.b].map(a => Math.round(a * 65535)), i0 = i; P.set(p.array.subarray(0, p.count * 3), v * 3)
      for (let j = 0; j < p.count; j++) { const a = (v + j) * 4; N[a] = q.getX(j) * 32767; N[a + 1] = q.getY(j) * 32767; N[a + 2] = q.getZ(j) * 32767; C[a] = c[0]; C[a + 1] = c[1]; C[a + 2] = c[2]; C[a + 3] = 65535; F[a] = m.roughness * 255; F[a + 1] = m.metalness * 255 }
      const ix = g.index, t = ix ? ix.count : p.count; for (let j = 0; j < t; j++) I[i++] = (ix ? ix.array[j] : j) + v; v += p.count; bouts.push([x, i0, i]) }
    const A = { position: new T.BufferAttribute(P, 3), normal: new T.BufferAttribute(N, 4, true), color: new T.BufferAttribute(C, 4, true), aFini: new T.BufferAttribute(F, 4, true) }, fait = () => { const g = new T.BufferGeometry(); for (const a in A) g.setAttribute(a, A[a]); g.setIndex(new T.BufferAttribute(new Uint32Array(ni), 1)); g.boundingSphere = sph; const m = physique({ color: '#ffffff', roughness: 1, metalness: 1, vertexColors: true }, { lot: true }), o = new T.Mesh(g, m); ajoute(o, l, { lot: true }); return objets.pop() }
    new T.Box3().setFromBufferAttribute(A.position).getBoundingSphere(sph); const plein = fait(), pale = fait(); voile(pale.o, FADE); voile(plein.o, 1); plein.part = 1; pale.o.castShadow = false
    lots.push({ plein, pale, cle: '', trie() { const c = bouts.map(([x]) => !x.la ? 0 : x.a > .99 ? 1 : 2).join(''); if (c === this.cle) return; this.cle = c; [plein, pale].forEach((y, w) => { const a = y.o.geometry.index; let n = 0; bouts.forEach(([, d, f], j) => { if (+c[j] === w + 1) { a.array.set(I.subarray(d, f), n); n += f - d } }); a.needsUpdate = true; y.o.geometry.setDrawRange(0, n); y.la = y.o.visible = n > 0 }) } })
  }
}

// ================================================================ what is shown, and how much
const STRUCTURE = { coque: { clair: .5, tresse: 1 }, nue: { clair: .3, tresse: 1 }, elec: { clair: .07, blanc: .09, alu: .2, acier: .34, inox: .3, anneau: .5, galet: .16, noir: .2, silicone: .3, sangle: .12, orange: 0, tresse: 0, gris: .12, blancmat: 0 } }
// the kept light: done again only when what is shown changes
let cle = ''
function eclaire() {
  if (!D || !objets.length) return; const c = objets.map(x => x.la ? x.part.toFixed(1) : '-').join(''); if (c === cle) return; const premier = !cle; cle = c
  const M = new T.Matrix4(), place = p => { const b = new T.Box3(V(p ? -300 : -300, -130, 0), V(p ? 460 : 300, 130, p ? 1390 : 775)); if (E.station) b.union(new T.Box3(V(-180, -130, 0), V(0, 340, 40))); return { c: b.getCenter(V(0, 0, 0)), r: b.getSize(V(0, 0, 0)).length() / 2 + 12, M: x => x.l === 'station' || !(D.liens.includes(x.l)) ? M : lien(p, x.l) } }
  S.ombreurs = [...objets, ...lots.map(l => l.plein)]; S.prepare([place(0), place(1)], vu.pose); if (premier) { S.avance(32); S.avance(99) }
}
function aspect() {
  const el = E.mode === 'elec', sel = E.comp ? [E.comp] : E.zone ? dansZone(E.zone) : null, marques = sel ? sel.flatMap(k => FICHES[k].r) : [], touche = l => l.some(x => marques.includes(x)); vue.dataset.mode = E.mode
  for (const x of objets) { const p = x.p, o = x.o; let a = 1, vis = true
    if (p) { const m = p.m
      if (p.l === 'station') vis = !!E.station; if (p.s) vis = E.mode === 'coque'
      if (CABLES.includes(m)) { o.material.color.set(el ? VRAIE[m] : GAINE); if (sel) a = touche(DANS_LE_S[m].split(' ')) ? 1 : .1 }
      else { a = STRUCTURE[E.mode][m] ?? 1; if (el && (p.c || m === 'servo' || m === 'fiche')) a = sel ? (sel.includes(p.c) ? 1 : .13) : 1; if (el && p.l === 'station') a = m === 'gris' ? .14 : 1; if (el && p.l === 'station' && sel && E.zone !== 'station') a *= .3 }
      o.visible = vis = vis && a > .01; x.part = m === 'coque' ? .3 : a > .3 ? a : 0 }
    else if (x.c) { a = el && sel && !sel.includes(x.c) ? .13 : 1; vis = x.l !== 'station' || !!E.station; o.visible = vis; x.part = a > .3 ? 1 : 0 }
    else if (x.fil) { a = el && sel ? (touche(x.bouts) ? 1 : .1) : 1; x.part = a > .3 ? 1 : 0 }
    x.la = vis; x.a = a; for (const k of x.mailles) voile(k, a)
  }
  for (const l of lots) l.trie(); U.uPale.value.set(sel ? 1 : .7, sel ? .5 : .4) // the light of the faded parts: nothing shades them when one component is alone
  eclaire()
  boutons(); sale = 2
}
const boutons = () => document.querySelectorAll('.reglages button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v ? E.mode === b.dataset.v : b.dataset.t === 'plie' ? !E.pose : !!E.station))

// ================================================================ the eye
const oeil = { x: 0, y: 0, z: 600, d: 4400, a: -2.12, h: .13, s: 0, m: 0 }, but = { ...oeil }
const tan = () => Math.tan(S.cam.fov * Math.PI / 360)
function boite(ids) { const b = new T.Box3(), t = new T.Box3(); for (const x of objets) { const c = x.c || x.p?.c; if (!ids.includes(c)) continue; if (x.p) { t.copy(x.o.geometry.boundingBox).applyMatrix4(x.o.matrix); b.union(t) } else x.o.traverse(k => { if (k.isMesh) { k.geometry.boundingBox || k.geometry.computeBoundingBox(); b.union(t.copy(k.geometry.boundingBox).applyMatrix4(x.o.matrix)) } }) } return b }
function vise(b, marge, a, h) { // the eye that frames a box, beside the panel or above it
  const c = b.getCenter(V(0, 0, 0)), s = b.getSize(V(0, 0, 0)), L = s.length() * marge, w = S.cam.aspect, el = !!E.zone, libreW = el && !petit() ? Math.max(.45, 1 - 380 / innerWidth) : 1, libreH = el && petit() ? .46 : .84
  Object.assign(but, { x: c.x, y: c.y, z: c.z, d: Math.max(330, L / 2 / tan() / Math.min(libreH, w * libreW)), s: el && !petit() ? 372 / innerWidth : 0, m: el && petit() ? .22 : 0 }); if (a != null) { let q = a; while (q - oeil.a > Math.PI) q -= 2 * Math.PI; while (q - oeil.a < -Math.PI) q += 2 * Math.PI; but.a = q } if (h != null) but.h = h; sale = 1
}
const ENTIER = () => { const p = Math.min(1, vu.pose * 1.8), b = new T.Box3(V(-300, -130, 0), V(300 + 160 * p, 130, 775 + 615 * p)); if (E.station) b.union(new T.Box3(V(-180, -130, 0), V(0, 340, 40))); return b }
const PLAN = { socle: [-.95, .62], epaule: [-1.4, .12], haut: [-2.35, .26], bras: [-1.25, .2], main: [-1.15, .22], station: [-3.9, .45] }
function cadre(rapide) {
  if (E.comp) vise(boite([E.comp]), E.comp === 'roues' || E.comp === 'station' ? 1 : 1.75, ...FICHES[E.comp].vue)
  else if (E.zone) vise(boite(dansZone(E.zone)), 1.02, ...PLAN[E.zone])
  else { const b = ENTIER(), s = b.getSize(V(0, 0, 0)); vise(b, 1, ...(rapide >= 2 ? [-2.12, E.station ? .3 : .13] : [])); but.d = Math.max(s.z / 2 / tan() / (petit() ? .7 : E.station ? .68 : .76), Math.hypot(s.x * .88, s.y) / 2 / tan() / (S.cam.aspect * .88)) + 250; but.m = petit() ? .05 : .045 }
  if (rapide === 1) Object.assign(oeil, but)
}
const zoom = k => { but.d = Math.min(9000, Math.max(170, but.d * k)); sale = 1 }
const doigts = new Map(); let ecart = 0, tape = null
cv.onpointerdown = e => { doigts.set(e.pointerId, [e.clientX, e.clientY]); ecart = 0; tape = doigts.size === 1 ? [e.clientX, e.clientY, performance.now()] : null; if (e.pointerType === 'mouse') cv.setPointerCapture(e.pointerId) }
cv.onpointercancel = e => { doigts.delete(e.pointerId); ecart = 0; tape = null }
cv.onpointerup = e => { doigts.delete(e.pointerId); ecart = 0; if (tape && Math.hypot(e.clientX - tape[0], e.clientY - tape[1]) < 6 && performance.now() - tape[2] < 500) { const c = sous(e); aide(); if (!c) recule(); else if (E.zone) { if (c.comp) va(FICHES[c.comp].z, c.comp); else recule() } else va(c.zone) } tape = null }
cv.onpointermove = e => { const p = doigts.get(e.pointerId); if (!p) { if (e.pointerType === 'mouse') survol(e); return } nom.style.opacity = 0; const dx = e.clientX - p[0], dy = e.clientY - p[1]; p[0] = e.clientX; p[1] = e.clientY
  if (doigts.size > 1) { const [a, b] = [...doigts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (ecart) zoom(ecart / d); ecart = d; glisse(dx / 2, dy / 2) } else if (e.shiftKey || e.buttons === 2) glisse(dx, dy); else { but.a -= dx * .0065; but.h = Math.min(1.45, Math.max(.01, but.h + dy * .005)); sale = 1 } }
const glisse = (dx, dy) => { const k = oeil.d * tan() * 2 / cv.clientHeight; but.x += Math.sin(but.a) * dx * k; but.y -= Math.cos(but.a) * dx * k; but.z = Math.min(1500, Math.max(10, but.z + dy * k)); sale = 1 }
cv.addEventListener('touchend', e => e.preventDefault(), { passive: false }) // or the same touch would also press the card that has just opened under the finger
cv.oncontextmenu = e => e.preventDefault()
cv.addEventListener('wheel', e => { e.preventDefault(); nom.style.opacity = 0; zoom(Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * (e.ctrlKey ? .01 : .0028))) }, { passive: false })
cv.onpointerleave = () => { nom.style.opacity = 0 }; cv.ondblclick = () => { if (!E.zone) cadre(2) }
cv.onkeydown = e => { const k = { ArrowLeft: [-.14, 0], ArrowRight: [.14, 0], ArrowUp: [0, .09], ArrowDown: [0, -.09] }[e.key]; if (k) { but.a += k[0]; but.h = Math.min(1.45, Math.max(.01, but.h + k[1])); sale = 1; e.preventDefault() } else if (e.key === '+' || e.key === '=') zoom(.85); else if (e.key === '-') zoom(1.18); }
addEventListener('keydown', e => { if (e.key === 'Escape') recule() })
const rayon = new T.Raycaster(); rayon.layers.enableAll(); let dernier = 0
function sous(e) { // what is under the finger. The whole robot: a zone. Inside a zone: a component
  if (!D) return null; const r = cv.getBoundingClientRect(); rayon.setFromCamera(new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), S.cam); const l = objets.filter(x => x.o.visible && (!E.zone || x.c || x.p?.c)), h = rayon.intersectObjects(l.map(x => x.o), true); if (!h.length) return null
  const de = o => { while (o && !l.some(x => x.o === o)) o = o.parent; return l.find(x => x.o === o) }, x = de(h[0].object); if (!E.zone) return { zone: ZONE_DE(x.l) }
  const pres = h.map(k => de(k.object)).find(k => FICHES[k.c || k.p.c].z === E.zone) || x; return { comp: pres.c || pres.p.c } // what is faded does not stop the click
}
const nom = $('#nom')
function survol(e) { const t = performance.now(); if (t - dernier < 50) return; dernier = t; const c = sous(e), n = !c ? '' : c.zone ? zoneDe(c.zone).nom : c.comp === E.comp ? '' : FICHES[c.comp].nom; cv.classList.toggle('main', !!n); nom.style.opacity = n ? 1 : 0; if (n) { nom.textContent = n; nom.style.transform = `translate(${Math.min(e.clientX + 16, innerWidth - 220)}px,${e.clientY + 18}px)` } }
const aide = () => { etat.classList.remove('aide') } // the only hint of the page goes at the first touch

// ================================================================ loop: a plain picture while it moves, then the photo comes up
const taille = () => { const w = vue.clientWidth, h = vue.clientHeight, px = leger ? 1.6e6 : 5.2e6; S.taille(w, h, Math.min(devicePixelRatio, 2, Math.sqrt(px / w / h))); sale = 2 }
let avant = 0, tranquille = 0, lent = 0, vite = 0, tenu = 0, baisses = 0, pas = 1000 / 60
function cadence(ms) { // while it moves only: a computer that cannot keep up gets a slightly less sharp picture, never a jerky one. It is given back once, no more: the sharpness must not come and go. At rest the picture is always full size
  if (ms > 120) return; pas = Math.min(pas, Math.max(6.5, ms)); if (ms > Math.max(pas * 1.55, 12.5)) { lent++; vite = 0 } else if (++vite > 20) { lent = 0 }
  if (lent > 5 && S.part > .55) { S.finesse(Math.max(.55, S.part - .15)); lent = 0; baisses++; tenu = performance.now() } else if (baisses < 2 && vite > 240 && S.part < 1 && performance.now() - tenu > 6000) { S.finesse(Math.min(1, S.part + .15)); vite = 0; tenu = performance.now() }
}
function image(t) {
  requestAnimationFrame(image); const ms = t - avant, dt = Math.min(.05, ms / 1000); avant = t; if (document.hidden) return; let bouge = false
  if (vu.pose !== E.pose) { vu.pose = calme ? E.pose : vu.pose < E.pose ? Math.min(E.pose, vu.pose + dt / 4.2) : Math.max(E.pose, vu.pose - dt / 4.2); place(vu.pose); bouge = true; if (!E.zone) cadre() }
  // under the finger it follows at once, otherwise it glides
  const k = calme ? 1 : 1 - Math.exp(-dt * (doigts.size ? 22 : 7.5)); for (const c in oeil) { const e = but[c] - oeil[c], s = c === 'a' || c === 'h' || c === 's' || c === 'm' ? 2e-4 : .06; if (Math.abs(e) > s) { oeil[c] += e * k; bouge = true } else oeil[c] = but[c] }
  if (S.avance(leger ? 1 : 2)) sale ||= 1
  if (bouge || sale) { if (bouge && !tranquille) cadence(ms); sale = 0; tranquille = 0; camera(); S.bouge(); return }
  if (++tranquille > 3) S.repose()
}
function camera() {
  const c = S.cam, H = oeil.d * tan(), sx = oeil.s * H * c.aspect, dir = V(Math.cos(oeil.a) * Math.cos(oeil.h), Math.sin(oeil.a) * Math.cos(oeil.h), Math.sin(oeil.h)), d = V(-Math.sin(oeil.a), Math.cos(oeil.a), 0), haut = V(0, 0, 0).crossVectors(dir, d), t = V(oeil.x, oeil.y, oeil.z).addScaledVector(d, sx).addScaledVector(haut, -oeil.m * H * 2)
  c.position.copy(t).addScaledVector(dir, oeil.d); if (c.position.z < 14) c.position.z = 14; c.near = Math.max(12, oeil.d * .05); c.far = oeil.d + 9000; c.lookAt(t); c.updateProjectionMatrix(); c.updateMatrixWorld(); S.centre.set(oeil.x, oeil.y, oeil.z); S.rayon = Math.round(Math.min(1250, Math.max(150, H * Math.max(1, c.aspect) * 1.5)) / 10) * 10
}

// ================================================================ the zones of the robot, and the card of what was clicked
const ZONE_DE = l => l === 'station' ? 'station' : /^(chassis|roue)/.test(l) ? 'socle' : /^(s2_1|cables_j[12])/.test(l) ? 'epaule' : /^(s3_1|cables_j3)/.test(l) ? 'haut' : /^(bras|avant_bras|cables_j[45])/.test(l) ? 'bras' : 'main'
const dansZone = z => Object.keys(FICHES).filter(k => FICHES[k].z === z), zoneDe = z => ZONES.find(x => x.id === z)
let avantZone = 'coque'
function va(zone, comp = null) { // the whole robot, a zone, a component
  if (zone === 'station') comp = 'station'; if (zone && !E.zone) avantZone = E.mode; if (zone) { E.mode = 'elec'; if (zone === 'station') E.station = 1 } else if (E.zone) E.mode = avantZone
  E.zone = zone; E.comp = comp; nom.style.opacity = 0; ouvre(); aspect(); cadre(zone ? 0 : 3)
}
const recule = () => { if (E.comp && E.zone !== 'station') va(E.zone); else if (E.zone) va(null) }
function bouton(texte, f, c) { const b = el('button', texte, c); b.type = 'button'; b.onclick = f; return b }
function ouvre() {
  const f = $('#fiche'); f.hidden = !E.zone; vue.classList.toggle('ouvert', !!E.zone); if (!E.zone) return; f.textContent = ''; f.scrollTop = 0; const z = zoneDe(E.zone)
  f.append(bouton('‹ ' + (E.comp && E.zone !== 'station' ? z.nom : 'Tout le robot'), recule, 'retour'))
  if (!E.comp) { // a zone: what it is for, then what matters in it, with one figure each
    f.append(el('h2', z.nom), el('p', z.role, 'role')); const ligne = k => { const b = bouton(FICHES[k].nom, () => va(E.zone, k)); if (z.cles[k]) b.append(el('span', z.cles[k])); return b }, l = el('div', null, 'liste'), reste = dansZone(E.zone).filter(k => !(k in z.cles)); for (const k in z.cles) l.append(ligne(k)); f.append(l)
    if (reste.length) { const d = el('details'), m = el('div', null, 'liste'); for (const k of reste) m.append(ligne(k)); d.append(el('summary', `${reste.length} autres composants`), m); f.append(d) } return }
  const c = FICHES[E.comp]; f.append(el('h2', c.nom), el('p', c.ref, 'ref'), el('p', c.role, 'role')); const d = el('dl'); for (const [k, v] of c.q) d.append(el('dt', k), el('dd', v))
  if (c.prix) { const a = el('a', c.prix), v = el('dd'); a.href = c.lien; a.target = '_blank'; a.rel = 'noopener'; v.append(a); d.append(el('dt', 'Prix'), v) } f.append(d); if (c.note) f.append(el('p', c.note, 'note'))
  const L = FILS.fils.filter(x => c.r.includes(x[1].split('.')[0]) || c.r.includes(x[2].split('.')[0])); if (!L.length) return
  const t = el('details'), o = el('ol'), a = el('a', 'Tous les fils du robot', 'tous'); a.href = 'details.html#fils'; for (const x of L) { const li = el('li'), s = el('span'), ici = c.r.includes(x[1].split('.')[0]); s.append(`${ici ? 'Vers' : 'De'} ${nomDe(ici ? x[2] : x[1])}`, el('small', `${x[0]} · ${x[4]} · ${long(x[5])} · ${amp(x[6])}${x[7] > x[6] ? `, ${amp(x[7])} en pointe` : ''}`)); li.append(puce(x[3]), s); o.append(li) }
  t.append(el('summary', `${L.length} fil${L.length > 1 ? 's' : ''} branché${L.length > 1 ? 's' : ''}`), o, a); f.append(t)
}
for (const z of ZONES) $('#zones').append(bouton(z.nom, () => va(z.id))) // for the keyboard and the screen readers: seen only when reached
document.querySelector('.reglages').onclick = e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.v) E.mode = b.dataset.v; else if (b.dataset.t === 'plie') E.pose = E.pose ? 0 : 1; else E.station = E.station ? 0 : 1; aspect(); cadre(); if (b.dataset.t === 'station' && E.station) { but.a = -3.75; but.h = .32 } }

// ================================================================ start
new ResizeObserver(() => { taille(); cadre() }).observe(vue)
boutons()
try {
  const [b] = await Promise.all([lit('robot.bin'), charge()])
  const n = new DataView(b.buffer).getUint32(0, true), o = { b, i: 4 + n }; D = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))); let t0 = performance.now()
  const tas = new Map(); for (const p of D.pieces) { const g = piece(o, p), c = [p.m, p.c || '', p.l, p.s ? 1 : ''].join('|'); tas.has(c) ? tas.get(c).l.push(g) : tas.set(c, { p, l: [g] }); if (performance.now() - t0 > 60) { await new Promise(r => setTimeout(r)); t0 = performance.now() } }
  for (const [c, { p, l }] of tas) ajoute(new T.Mesh(fond(l), groupe(c, p.m)), p.l, { p }); tas.clear()
  for (const l in ROUES) { const g = roue(...ROUES[l]); for (const m in g) { g[m].computeBoundingBox(); g[m].computeBoundingSphere(); ajoute(new T.Mesh(g[m], groupe(`${m}|neuf|${l}`, m)), l, { p: { m, l, c: 'roues' } }) } }
  S.tous = tous; monte(); range(); S.givre(); taille(); place(E.pose); vu.pose = E.pose; ouvre(); aspect(); cadre(1); const c0 = params.get('c'), z0 = c0 ? FICHES[c0]?.z : params.get('zone'); if (zoneDe(z0)) { va(z0, c0); cadre(1) }
  for (const k of ['a', 'h', 'd']) if (params.has(k)) oeil[k] = but[k] = +params.get(k)
  etat.textContent = `${matchMedia('(pointer: coarse)').matches ? 'Touchez' : 'Cliquez sur'} une partie du robot`; etat.className = E.zone ? '' : 'aide'; etat.hidden = false; if (params.has('test')) window.studio = { S, U, E, oeil, but, objets, D }; requestAnimationFrame(image)
} catch (e) { console.error(e); etat.textContent = 'La 3D ne se charge pas. Rechargez la page, ou essayez un navigateur plus récent.' }
