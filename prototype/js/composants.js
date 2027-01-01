// The electronics, modelled one by one from the makers' photos and data sheets, at the place the 3D of the prototype gives them. Millimetres, robot frame, z up.
import * as T from '../vendor/three.js'
import { physique } from './rendu.js'
import { COULEURS } from './fils.js'
export { COULEURS }
const NOM_COUL = COULEURS
const V = (x, y, z) => new T.Vector3(x, y, z), POLICE = '"Helvetica Neue", Helvetica, Arial, sans-serif'
export const alea = g => () => { g = g + 0x6D2B79F5 | 0; let t = Math.imul(g ^ g >>> 15, 1 | g); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 }
// ---- finishes: colour, roughness, metal, then what is special
const FINIS = {
  noir: ['#16171a', .46], noirmat: ['#1b1c1f', .78], noirbrillant: ['#0b0c0e', .16, 0, { clearcoat: .6, clearcoatRoughness: .08 }], gaine: ['#141518', .4], gris: ['#83878e', .5], grisfonce: ['#33363c', .5], blanc: ['#f3f3f1', .38], ivoire: ['#e9dfc6', .5], ceramique: ['#e9e7e1', .82],
  bleu: ['#0a63ad', .42], bleuborne: ['#1c6fc4', .36], vert: ['#3f9a55', .42], jaune: ['#f1c21b', .4], xt60: ['#f2c12c', .45], orange: ['#ff6a13', .38], rouge: ['#cf1f1c', .32, 0, { clearcoat: .5, clearcoatRoughness: .2 }], rougemat: ['#c3262a', .5], violet: ['#5b2a86', .4],
  acier: ['#c6c9ce', .3, 1], zinc: ['#b9bcc1', .42, 1], chrome: ['#dfe2e6', .1, 1], or: ['#e2b04a', .26, 1], laiton: ['#cda34a', .32, 1], cuivre: ['#c9784a', .34, 1], etain: ['#cfd1d4', .38, 1], alu: ['#c9ccd0', .42, 1], alunoir: ['#1a1b1e', .42, .7], silicium: ['#1d1e21', .3], ferrite: ['#26272a', .7], litz: ['#efece4', .8],
  cosse: ['#1f6fd0', .4], kapton: ['#d98a12', .25, 0, { clearcoat: .5 }], capsule: ['#9aa0a8', .3], condo: ['#c8a77c', .5], verre: ['#060709', .05, 0, { clearcoat: 1, clearcoatRoughness: .02 }], lentille: ['#0d1626', .03, .2, { clearcoat: 1, clearcoatRoughness: .01, iridescence: .8, iridescenceIOR: 1.8 }],
  limpide: ['#f4f8fb', .06, 0, { clearcoat: 1, clearcoatRoughness: .04 }, .22], fume: ['#2b2f35', .06, 0, { clearcoat: 1, clearcoatRoughness: .04 }, .3],
}
export function toile(w, h, dessine, k = 12) { // a printed label: w x h in mm, k pixels per mm
  const c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k); const x = c.getContext('2d'); x.scale(k, k); dessine(x, w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t
}
const ecrit = (x, s, X, Y, t, c = '#fff', a = 'left', g = 700) => { x.fillStyle = c; x.textAlign = a; x.textBaseline = 'middle'; x.font = `${g} ${t}px ${POLICE}`; x.fillText(s, X, Y) }

export class Atelier { // builds one component, one mesh per finish
  constructor(id) { this.id = id; this.g = new T.Group(); this.g.userData.comp = id; this.tas = {}; this.M = new T.Matrix4(); this.mats = [] }
  repere(M) { this.M = M || new T.Matrix4(); return this }
  met(g, f) { if (!g.index) g.setIndex([...Array(g.attributes.position.count).keys()]); for (const n of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(n)) g.deleteAttribute(n); g.applyMatrix4(this.M); (this.tas[f] ??= []).push(g); return this }
  bloc(x0, x1, y0, y1, z0, z1, f, r = .25) { const w = x1 - x0, h = y1 - y0, d = z1 - z0, g = r > 0 && Math.min(w, h, d) > 2.05 * r ? new T.RoundedBoxGeometry(w, h, d, r > 1.2 ? 5 : 2, r) : new T.BoxGeometry(w, h, d); return this.met(g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), f) }
  cyl(p, axe, r, h, f, { r2 = r, n = 36, ouvert = false } = {}) { const g = new T.CylinderGeometry(r2, r, h, n, 1, ouvert).translate(0, h / 2, 0), q = new T.Quaternion().setFromUnitVectors(V(0, 1, 0), V(...axe).normalize()); return this.met(g.applyQuaternion(q).translate(...p), f) }
  tour(p, axe, profil, f, n = 48) { const g = new T.LatheGeometry(profil.map(a => new T.Vector2(...a)), n), q = new T.Quaternion().setFromUnitVectors(V(0, 1, 0), V(...axe).normalize()); return this.met(g.applyQuaternion(q).translate(...p), f) }
  fil(P, r, f, n = 10) { const c = new T.CatmullRomCurve3(P.map(p => V(...p)), false, 'centripetal'); return this.met(new T.TubeGeometry(c, Math.max(6, P.length * 6), r, n), f) }
  galet(w, h, d, r, M, f, arete = .8) { const s = new T.Shape(), a = w / 2 - arete, b = h / 2 - arete, q = Math.max(.1, r - arete); s.moveTo(-a + q, -b); s.lineTo(a - q, -b); s.absarc(a - q, -b + q, q, -Math.PI / 2, 0); s.lineTo(a, b - q); s.absarc(a - q, b - q, q, 0, Math.PI / 2); s.lineTo(-a + q, b); s.absarc(-a + q, b - q, q, Math.PI / 2, Math.PI); s.lineTo(-a, -b + q); s.absarc(-a + q, -b + q, q, Math.PI, 1.5 * Math.PI)
    const g = new T.ExtrudeGeometry(s, { depth: d - 2 * arete, bevelEnabled: true, bevelThickness: arete, bevelSize: arete, bevelSegments: 4, curveSegments: 14 }).translate(0, 0, arete); return this.met(g.applyMatrix4(M), f) }
  vis(p, axe, r, h = .55 * r, f = 'acier') { const a = V(...axe).normalize(), b = V(...p).addScaledVector(a, h * .82); this.tour(p, axe, [[0, 0], [r, 0], [r, h * .5], [r * .8, h * .85], [0, h]], f, 24); const u = Math.abs(a.z) > .9 ? V(1, 0, 0) : V(0, 0, 1), w = V(0, 0, 0).crossVectors(a, u); for (const k of [u, w]) { const M = new T.Matrix4().makeBasis(k, V(0, 0, 0).crossVectors(a, k), a).setPosition(b); this.met(new T.BoxGeometry(r * 1.2, r * .24, h * .4).applyMatrix4(M), 'noirmat') } return this }
  image(t, c, u, v, w, h, o = {}) { const a = V(...u).normalize(), b = V(...v).normalize(), n = V(0, 0, 0).crossVectors(a, b), M = new T.Matrix4().makeBasis(a, b, n).setPosition(V(...c).addScaledVector(n, o.jeu ?? .06)), m = physique({ map: t, roughness: .45, ...o.m, transparent: false }); if (o.perce) { m.alphaTest = .5 } const g = new T.PlaneGeometry(w, h).applyMatrix4(M).applyMatrix4(this.M), k = new T.Mesh(g, m); m.userData.base = 1; this.mats.push(m); this.g.add(k); return this }
  fini() {
    for (const [f, l] of Object.entries(this.tas)) { const F = FINIS[f] || [NOM_COUL[f.slice(4)] || f, .42], m = physique({ color: F[0], roughness: F[1], metalness: F[2] || 0, ...F[3] }, { alpha: F[4] || 1 }); m.userData.base = F[4] || 1; this.mats.push(m); this.g.add(new T.Mesh(l.length > 1 ? T.mergeGeometries(l) : l[0], m)) }
    this.tas = {}; this.g.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.geometry.computeBoundingSphere() } }); return this
  }
}
const MAT = m => new T.Matrix4().set(...m, 0, 0, 0, 1), base = (x, y, z, o) => new T.Matrix4().makeBasis(V(...x), V(...y), V(...z)).setPosition(...o)

// ---- printed circuit: solder mask, tracks, vias, silk screen
function circuit(w, h, coul, graine, { textes = [], cadre = false, pastilles = 60 } = {}) {
  return toile(w, h, x => { const r = alea(graine), clair = new T.Color(coul).offsetHSL(0, .02, .05).getStyle(), fonce = new T.Color(coul).offsetHSL(0, 0, -.025).getStyle(); x.fillStyle = coul; x.fillRect(0, 0, w, h)
    for (let i = 0; i < 14; i++) { x.fillStyle = i % 2 ? fonce : clair; x.globalAlpha = .35; x.fillRect(r() * w, r() * h, 3 + r() * w * .25, 3 + r() * h * .25) } x.globalAlpha = 1
    x.strokeStyle = clair; x.lineCap = x.lineJoin = 'round'; for (let i = 0; i < w * h / 34; i++) { let a = r() * w, b = r() * h; x.lineWidth = r() > .85 ? .5 : .16; x.beginPath(); x.moveTo(a, b); for (let k = 0; k < 3; k++) { const l = 1 + r() * 7, d = Math.floor(r() * 8) * Math.PI / 4; a += l * Math.cos(d); b += l * Math.sin(d); x.lineTo(a, b) } x.stroke() }
    for (let i = 0; i < w * h / 26; i++) { const a = r() * w, b = r() * h; x.fillStyle = '#c9a45a'; x.beginPath(); x.arc(a, b, .22, 0, 7); x.fill(); x.fillStyle = '#1a1a1a'; x.beginPath(); x.arc(a, b, .1, 0, 7); x.fill() }
    x.strokeStyle = '#ffffffc8'; x.lineWidth = .12; for (let i = 0; i < pastilles; i++) { const a = r() * w, b = r() * h; x.strokeRect(a, b, 1.6, .9); if (r() > .5) ecrit(x, 'RCQUL'[Math.floor(r() * 5)] + Math.floor(r() * 60), a, b + 1.5, .75, '#ffffffc0', 'left', 500) }
    if (cadre) { x.lineWidth = .25; x.strokeRect(.5, .5, w - 1, h - 1) }
    for (const [s, a, b, t, c = '#fff', al = 'left', rot = 0, g = 700] of textes) { x.save(); x.translate(a, b); x.rotate(rot * Math.PI / 180); ecrit(x, s, 0, 0, t, c, al, g); x.restore() }
  }, 14)
}
function cms(a, x0, x1, y0, y1, z, n, graine, evite = []) { // the small parts: chips, capacitors, resistors, coils
  const r = alea(graine), pris = [...evite]; for (let i = 0, k = 0; i < n * 14 && k < n; i++) { const t = r(), gros = t > .92, puce = t > .72, w = gros ? 3.4 + r() * 2 : puce ? 1.7 + r() * 1.5 : 1.05, h = gros ? w : puce ? 1.6 + r() : .55, tourne = r() > .5, W = tourne ? h : w, H = tourne ? w : h, x = x0 + r() * (x1 - x0 - W), y = y0 + r() * (y1 - y0 - H)
    if (pris.some(p => x < p[1] + .25 && x + W > p[0] - .25 && y < p[3] + .25 && y + H > p[2] - .25)) continue
    pris.push([x, x + W, y, y + H]); k++; if (gros || puce) { a.bloc(x, x + W, y, y + H, z + .1, z + (gros ? 1 : .8), 'silicium', .08); const m = Math.max(2, Math.floor((tourne ? W : H) / .65)); for (let j = 0; j < m; j++) { const q = (j + .5) / m; if (tourne) { a.bloc(x + q * W - .13, x + q * W + .13, y - .45, y + H + .45, z, z + .22, 'etain', 0) } else a.bloc(x - .45, x + W + .45, y + q * H - .13, y + q * H + .13, z, z + .22, 'etain', 0) } }
    else { const c = r() > .45 ? 'condo' : 'noirmat', e = .24; a.bloc(x, x + W, y, y + H, z, z + .42, 'etain', 0); if (tourne) a.bloc(x - .01, x + W + .01, y + e, y + H - e, z, z + .46, c, 0); else a.bloc(x + e, x + W - e, y - .01, y + H + .01, z, z + .46, c, 0) } }
}
// ---- parts used several times. In all of them z is up from the board
function borneVis(a, x0, x1, y0, y1, z0, z1, n, f, sens = -1) { a.bloc(x0, x1, y0, y1, z0, z1, f, .35); for (let i = 0; i < n; i++) { const y = y0 + (i + .5) * (y1 - y0) / n, x = (x0 + x1) / 2; a.cyl([x, y, z1 - .7], [0, 0, 1], (y1 - y0) / n * .34, .72, 'zinc'); a.bloc(x - 1.2, x + 1.2, y - .22, y + .22, z1 - .1, z1 + .06, 'noirmat', 0); const X = sens < 0 ? x0 : x1; a.bloc(X - .06, X + .06, y - 1.25, y + 1.25, z0 + 1, z0 + 4, 'noirmat', 0) } }
function prise5264(a, x0, x1, y0, y1, z0, z1) { a.bloc(x0, x1, y0, y1, z0, z1, 'ivoire', .3); a.bloc(x0 - .05, x0 + 1, y0 + .9, y1 - .9, z0 + 1.1, z1 - .8, 'noirmat', 0); for (let i = 0; i < 3; i++) a.bloc(x0 - .1, x0 + 1.4, y0 + 1.7 + i * 2.5 - .3, y0 + 1.7 + i * 2.5 + .3, z0 + 2.3, z0 + 2.9, 'etain', 0) }
function usbA(a, x0, x1, y0, y1, z0, z1, bleu) { a.bloc(x0, x1, y0, y1, z0, z1, 'zinc', .3); for (const k of [0, 1]) { const m = (z1 - z0) / 2, b = z0 + k * m + 1.1, h = m - 2; void h; a.bloc(x1 - .4, x1 + .05, y0 + 1, y1 - 1, b, b + m - 2, 'noirmat', 0); a.bloc(x1 - .5, x1 + .1, y0 + 1.6, y1 - 1.6, b + (m - 2) * .52, b + (m - 2) * .84, bleu ? 'bleuborne' : 'noir', 0) } }

// ================================================================ the parts
export const CONSTRUIT = {
  batterie(a) {
    a.bloc(-91.5, 5.5, -39.5, 111.5, 52, 115.6, 'bleu', 5); a.bloc(-91.8, 5.8, -39.8, 111.8, 104.6, 105.3, 'noirmat', 0); a.bloc(-89, 3, -37, 109, 114, 117, 'bleu', 1.4)
    const t = toile(136, 78, (x, w, h) => { x.fillStyle = '#0d0e10'; x.beginPath(); x.roundRect(0, 0, w, h, 3); x.fill(); x.fillStyle = '#fff'; ecrit(x, '12V30 AV', 5, 11, 12, '#f0bd1c'); ecrit(x, '12V30Ah (323 Wh)', w - 5, 7.5, 5, '#fff', 'right'); ecrit(x, 'LI-ION BATTERY', w - 5, 13.5, 5, '#fff', 'right'); x.strokeStyle = '#8c8c8c'; x.lineWidth = .3; x.beginPath(); x.moveTo(0, 20); x.lineTo(w, 20); x.moveTo(74, 20); x.lineTo(74, h - 3); x.moveTo(0, 52); x.lineTo(74, 52); x.stroke(); ecrit(x, 'TECHNICAL INFORMATION', 5, 24.5, 3.2, '#f0bd1c')
      for (const [i, [k, v]] of [['Chemistry', 'Lithium ion'], ['Voltage', '9.0V-12.6V (11.1V nominal)'], ['Capacity', '323 Wh (12V30Ah)'], ['Max load', '15A continuous, 30A peak'], ['Charging', '12.6V max 10A, CC/CV']].entries()) { ecrit(x, k, 5, 30 + i * 4.5, 2.9, '#fff', 'left', 600); ecrit(x, v, 26, 30 + i * 4.5, 2.9, '#ddd', 'left', 400) }
      ecrit(x, 'SAFETY INSTRUCTION!', 5, 57, 3.2, '#f0bd1c'); for (let i = 0; i < 4; i++) { x.fillStyle = '#9a9a9a'; x.fillRect(5, 61.5 + i * 3.7, 60 - i * 7 % 17, .8) } ecrit(x, 'MANUFACTURER INFORMATION:', 78, 24.5, 3, '#f0bd1c'); ecrit(x, 'Rebelcell B.V.', 78, 29.5, 2.9, '#f0bd1c'); for (let i = 0; i < 3; i++) { x.fillStyle = '#9a9a9a'; x.fillRect(78, 33 + i * 3.4, 34 - i * 6, .8) }
      const r = alea(9), q = 26 / 25; x.fillStyle = '#fff'; x.fillRect(78, 46, 28, 28); x.fillStyle = '#000'; for (let i = 0; i < 25; i++) for (let j = 0; j < 25; j++) if (r() > .52) x.fillRect(79 + i * q, 47 + j * q, q, q); for (const [i, j] of [[0, 0], [18, 0], [0, 18]]) { x.fillStyle = '#fff'; x.fillRect(79 + i * q, 47 + j * q, 7 * q, 7 * q); x.fillStyle = '#000'; x.fillRect(79 + i * q, 47 + j * q, 7 * q, 7 * q); x.fillStyle = '#fff'; x.fillRect(79 + (i + 1) * q, 47 + (j + 1) * q, 5 * q, 5 * q); x.fillStyle = '#000'; x.fillRect(79 + (i + 2) * q, 47 + (j + 2) * q, 3 * q, 3 * q) }
      x.strokeStyle = '#fff'; x.lineWidth = .4; for (const [i, s] of ['IP67', 'CE', 'Li-ion'].entries()) { x.strokeRect(111, 46 + i * 10, 18, 8); ecrit(x, s, 120, 50.2 + i * 10, 4, '#fff', 'center') } }, 9)
    a.image(t, [-43, 36, 117], [0, 1, 0], [-1, 0, 0], 136, 78, { perce: true, m: { roughness: .3, clearcoat: .5 } })
    a.image(toile(118, 40, (x, w, h) => { x.fillStyle = '#0d0e10'; x.beginPath(); x.roundRect(0, 0, w, h, 2.5); x.fill(); ecrit(x, '12V30 AV', 6, 20, 15, '#f0bd1c'); ecrit(x, 'LI-ION', w - 6, 15, 7, '#fff', 'right'); ecrit(x, '323 Wh', w - 6, 26, 7, '#fff', 'right') }, 9), [5.5, 36, 80], [0, 1, 0], [0, 0, 1], 118, 40, { perce: true })
    for (const [y, f] of [[-29.5, 'rougemat'], [101.5, 'noir']]) { a.bloc(-93, -90, y - 7, y + 7, 79, 93, f, .8); a.bloc(-99, -92, y - .4, y + .4, 82.8, 89.2, 'laiton', 0); a.bloc(-104, -96.5, y - 2, y + 2, 81.6, 90.4, f, .9) }
  },
  porte(a) {
    a.bloc(-193, -109, -5, 119, 69, 93, 'noirmat', 3.5); for (const s of [0, 1]) a.bloc(s ? -122.4 : -181, s ? -121 : -179.6, 0, 114, 92.6, 95.4, 'noirmat', .3)
    const amp = { 10: ['#d8201c', '10'], 5: ['#c69a68', '5'], 0: null }, voies = [[25, 10], [41, 10], [57, 5], [73, 10]]
    for (const y of [9.5, 25, 41, 57, 73, 89, 104.5]) for (const x of [-187, -115]) { a.bloc(x - 5, x + 5, y - 5.6, y + 5.6, 92.7, 93.9, 'laiton', .2); a.vis([x, y, 93.9], [0, 0, 1], 3.9, 2.3, 'acier') }
    for (const y of [25, 41, 57, 73, 89, 104.5]) { a.bloc(-164, -138, y - 3.4, y + 3.4, 92.8, 96, 'noir', .3); const v = voies.find(v => v[0] === y); if (v) { const c = amp[v[1]]; a.bloc(-160.5, -141.5, y - 2.5, y + 2.5, 95.4, 104, c[0], .5); a.image(toile(16, 4.4, (x, w, h) => { x.fillStyle = c[0]; x.fillRect(0, 0, w, h); ecrit(x, c[1], w / 2, 2.4, 4, '#fff', 'center') }, 20), [-151, y, 104], [0, 1, 0].map((_, i) => [1, 0, 0][i]), [0, 1, 0], 16, 4.4) } }
    a.bloc(-181, -121, -2, 116, 95.6, 107, 'fume', 2.2)
    a.image(toile(56, 100, (x, w, h) => { for (let i = 0; i < 6; i++) { x.strokeStyle = '#ffffffb0'; x.lineWidth = .4; x.strokeRect(4, 6 + i * 15.8, w - 8, 9); ecrit(x, ['A · J1 J2', 'B · BRAS', 'C · ROUES', 'D · DIODE', '', ''][5 - i], 7, 10.7 + i * 15.8, 4.6, '#fff') } }, 10), [-151, 65, 107], [1, 0, 0], [0, 1, 0], 56, 100, { perce: true })
    for (const [y, f, X] of [[9.5, 'rougemat', -1], [25, 'rougemat', -1], [41, 'rougemat', -1], [57, 'rougemat', -1], [9.5, 'noir', 1], [25, 'noir', 1], [41, 'noir', 1], [57, 'noir', 1], [73, 'noir', 1], [89, 'noir', 1], [104.5, 'noir', 1]]) { const x = X < 0 ? -187 : -115; a.cyl([x, y, 96.2], [0, 0, 1], 4.6, .8, 'etain'); a.cyl([x + (X < 0 ? -.5 : .5), y - 4, 97.2], [X < 0 ? -.35 : .35, -1, .1], 2.1, 7, f) }
  },
  relais(a) {
    a.bloc(-183.5, -155.2, -104.5, -79.5, 68, 96.3, 'noir', 1.4); a.bloc(-183.7, -155, -81.6, -79.3, 67.8, 96.5, 'noirmat', .4)
    const t = toile(26, 26, (x, w, h) => { x.clearRect(0, 0, w, h); ecrit(x, 'DURAKOOL', 13, 5, 3.6, '#fff', 'center'); ecrit(x, 'DG85C-7011', 13, 10, 3, '#fff', 'center'); ecrit(x, '76-1012-DR', 13, 13.6, 3, '#fff', 'center'); ecrit(x, '12VDC', 13, 18.4, 3.2, '#fff', 'center'); ecrit(x, '80A', 13, 22.4, 3.2, '#fff', 'center') }, 24)
    a.image(t, [-169.35, -104.5, 82.15], [1, 0, 0], [0, 0, 1], 25, 25, { perce: true }); a.image(t, [-169.35, -92, 96.3], [1, 0, 0], [0, 1, 0], 22, 22, { perce: true })
    for (const [x0, x1, z0, z1, f] of [[-174.1, -164.6, 92.3, 93.5], [-174.1, -164.6, 84.3, 85.5], [-169.9, -168.8, 70.2, 79.8]].map(q => [...q, 'cuivre'])) a.bloc(x0, x1, -79.5, -68, z0, z1, f, 0)
    for (const x of [-177.8, -160.9]) a.bloc(x - .4, x + .4, -79.5, -68, 81.4, 87.7, 'cuivre', 0)
    for (const z of [84.95, 92.95]) { a.bloc(-175.1, -163.6, -76, -61, z - 2.2, z + 2.2, 'cosse', 1); a.cyl([-169.3, -62, z], [0, 1, 0], 2.5, 12, 'cosse') } a.bloc(-171.6, -167.1, -76, -61, 69.2, 80.8, 'cosse', 1); a.cyl([-169.3, -62, 75], [0, 1, 0], 2.5, 12, 'cosse')
    for (const x of [-177.8, -160.9]) { a.bloc(x - 2.3, x + 2.3, -76, -66, 80.7, 88.3, 'rougemat', .9); a.cyl([x, -67, 84.5], [0, 1, 0], 1.7, 9, 'rougemat') }
  },
  conv5(a) {
    a.bloc(-77, -14, -119.8, -103.8, 54, 81, 'noirmat', 1.6); a.bloc(-75, -16, -103.95, -103.6, 56, 79, 'noir', 0)
    const t = toile(55, 21, (x, w, h) => { x.fillStyle = '#e9eaec'; x.beginPath(); x.roundRect(0, 0, w, h, 1.2); x.fill(); ecrit(x, 'DC-DC', 3, 4.6, 4.4, '#15161a'); ecrit(x, '8–32 V  →  5 V  5 A', 3, 10.6, 4, '#15161a'); ecrit(x, 'USB-C', 3, 16.4, 4, '#c3262a'); ecrit(x, 'IP67', w - 3, 16.4, 3.4, '#15161a', 'right', 500) }, 16)
    a.image(t, [-45.5, -103.6, 67.5], [-1, 0, 0], [0, 0, 1], 55, 21, { perce: true }); a.image(t, [-45.5, -119.8, 67.5], [1, 0, 0], [0, 0, 1], 55, 21, { perce: true })
    a.cyl([-14.4, -111.8, 67], [1, 0, 0], 3.2, 7, 'gaine', { r2: 2.5 }); for (const [y, z, f] of [[-111, 62, 'rougemat'], [-113, 74, 'noir']]) a.cyl([-76.7, y, z], [-1, 0, 0], 1.5, 3, f)
  },
  pi(a) { // drawn on its own axes: x along the board from the SD card, y across it, z up; then stood on its edge
    a.repere(base([1, 0, 0], [0, 0, -1], [0, 1, 0], [30, -108.6, 112])); const z = 1.5
    a.bloc(0, 85, 0, 56, 0, 1.4, '#0c6b3d', .1); a.image(circuit(85, 56, '#0f7b47', 5, { textes: [['Raspberry Pi 5', 30, 40, 3], ['4GB', 30, 36, 2], ['© Raspberry Pi 2023', 60, 46.5, 1.4, '#fff', 'left', 0, 500], ['HDMI', 27, 9.6, 3], ['USB-C 5V 5A', 3, 10.4, 1.5], ['PCIe', 1.4, 30, 1.5]] }), [42.5, 28, 1.4], [1, 0, 0], [0, 1, 0], 85, 56, { m: { roughness: .3, clearcoat: .3 } })
    a.image(circuit(85, 56, '#0f7b47', 6, { pastilles: 70, textes: [['Raspberry Pi 5', 34, 30, 3.2], ['Made in the UK', 34, 34.6, 1.8, '#fff', 'left', 0, 500]] }), [42.5, 28, 0], [-1, 0, 0], [0, 1, 0], 85, 56, { m: { roughness: .3, clearcoat: .3 } })
    for (const [x, y] of [[3.5, 3.5], [61.5, 3.5], [3.5, 52.5], [61.5, 52.5]]) { a.cyl([x, y, 1.2], [0, 0, 1], 3, .28, 'or'); a.vis([x, y, 1.5], [0, 0, 1], 2.5, 1.6) }
    a.bloc(6.7, 15.7, -.5, 7, z, z + 3.2, 'zinc', .9); a.bloc(7.6, 14.8, -.6, .4, z + .6, z + 2.6, 'noirmat', 0); for (const x of [25.8, 39.2]) { a.bloc(x - 3.3, x + 3.3, -.6, 7, z, z + 3, 'zinc', .4); a.bloc(x - 2.6, x + 2.6, -.7, .4, z + .6, z + 2.4, 'noirmat', 0) }
    usbA(a, 68, 88, 40, 54, z, z + 16, false); usbA(a, 68, 88, 21, 35, z, z + 16, true); a.bloc(66, 88, 2, 18, z, z + 13.5, 'zinc', .3); a.bloc(87.6, 88.08, 4, 16, z + 2, z + 11, 'noirmat', 0); for (const y of [4.2, 14.2]) a.bloc(87.7, 88.15, y, y + 1.6, z + 11.4, z + 12.6, y < 9 ? 'jaune' : 'vert', 0)
    a.bloc(7, 58.5, 50, 55, z, z + 2.5, 'noirmat', 0); for (let i = 0; i < 20; i++) for (const y of [51.2, 53.8]) a.bloc(8.4 + i * 2.54 - .32, 8.4 + i * 2.54 + .32, y - .32, y + .32, z, z + 8.4, 'or', 0)
    for (const x of [49, 53.4]) { a.bloc(x, x + 2.6, 2, 19, z, z + 2.8, 'ivoire', .2); a.bloc(x + .4, x + 1.4, 2.4, 18.6, z + 2.7, z + 2.95, 'noirmat', 0) } a.bloc(1.2, 3.4, 22, 34, z, z + 1.6, 'noirmat', .2); a.bloc(-2, 13, 22, 34, -1.6, -.3, 'noir', .2)
    // passive cooler: a black plate over the processor and the memory, its fins
    a.bloc(12, 46, 20, 48, z + 2.4, z + 4.2, 'alunoir', .4); for (let i = 0; i < 12; i++) a.bloc(12.6 + i * 2.95, 13.8 + i * 2.95, 20.4, 47.6, z + 4, z + 10.4, 'alunoir', 0); a.bloc(22, 40, 19, 37, z, z + 2.5, 'chrome', .3)
    cms(a, 1, 66, 8, 49, z, 120, 21, [[12, 46, 20, 48], [48, 57, 1, 20], [0, 4, 21, 35]]); a.bloc(57.5, 62.5, 38, 43, z, z + 1, 'silicium', .1); a.bloc(59, 65.5, 24, 30, z, z + 1, 'silicium', .1)
    for (const [x, f] of [[9.7, 'fil_rouge'], [12.2, 'fil_noir'], [22.4, 'fil_blanc'], [24.9, 'fil_bleu'], [27.5, 'fil_vert'], [32.5, 'fil_noir']]) { a.bloc(x - 1.2, x + 1.2, 52.6, 55, z + 3, z + 14, 'noir', .2); a.fil([[x, 53.8, z + 13.6], [x + .4, 53.6, z + 17], [x + 3, 51, z + 20]], .7, f) }
    for (const [y, q, s] of [[47, 4, 0], [47, 12, 1], [28, 4, 0]]) { a.bloc(87, 101, y - 7.6, y + 7.6, z + q - 3.4, z + q + 3.4, 'noir', 1.2); void s }
    a.repere()
  },
  carte(a, M) { // Waveshare Bus Servo Adapter (A)
    a.repere(M); const x0 = -70.3, y0 = -101, z = 58.6; a.bloc(x0, x0 + 42, y0, y0 + 33, 57, z, '#0e0f11', .1)
    a.image(circuit(42, 33, '#101114', 33, { pastilles: 26, textes: [['Bus Servo Adapter (A)', 14, 30.6, 2.1], ['Waveshare', 14, 27.9, 1.7, '#fff', 'left', 0, 500], ['D V G', 10.4, 25.6, 1.8, '#fff', 'left', -90], ['D V G', 10.4, 17, 1.8, '#fff', 'left', -90], ['DC 6–12.6V', 10.4, 9, 1.7, '#fff', 'left', -90], ['USB', 31, 12, 1.8], ['A  B', 27, 3, 1.8]] }), [x0 + 21, y0 + 16.5, z], [1, 0, 0], [0, 1, 0], 42, 33, { m: { roughness: .28, clearcoat: .4 } })
    prise5264(a, -70.3, -61.3, -97.8, -89.4, z, 64.6); prise5264(a, -70.3, -61.3, -88.6, -80.2, z, 64.6); borneVis(a, -70.3, -61.3, -79.6, -71.2, z, 67.6, 2, 'vert')
    a.bloc(-35.3, -27.7, -89, -80, z, 61.9, 'zinc', 1.2); a.bloc(-28, -27.6, -88, -81, z + .7, z + 2.6, 'noirmat', 0); a.bloc(-54.3, -48, -93, -86.7, z, z + 2.8, 'gris', .5); a.image(toile(5, 3, (x, w, h) => { x.fillStyle = '#5d6168'; x.fillRect(0, 0, w, h); ecrit(x, '4R7', 2.5, 1.6, 2, '#eee', 'center') }, 30), [-51.1, -89.8, z + 2.8], [1, 0, 0], [0, 1, 0], 5, 3)
    a.bloc(-46.6, -42.3, -84, -79, z, z + 1.3, 'silicium', .1); for (const x of [-44.4, -41.8]) { a.bloc(x, x + 2.4, -76, -70.4, z, z + 2.5, 'noirmat', 0); a.bloc(x + .1, x + 2.3, -75.6, -70.8, z + 2.6, z + 8, 'jaune', .3) } for (let i = 0; i < 3; i++) a.bloc(-38 + i * 2.5 - .3, -38 + i * 2.5 + .3, -99.6, -99, z, z + 7, 'or', 0); a.bloc(-39.4, -31.6, -100.5, -98, z, z + 2.4, 'noirmat', 0)
    for (const [x, y] of [[-67.5, -99.2], [-31, -96], [-31, -71], [-58.6, -71]]) if (x > -60) { a.cyl([x, y, 53], [0, 0, 1], 2.4, 4, 'laiton', { n: 6 }); a.vis([x, y, z], [0, 0, 1], 2.2, 1.5) }
    cms(a, -60, -29, -99, -69, z, 60, 8, [[-55, -41, -94, -78], [-45, -38, -77, -70], [-40, -31, -101, -97], [-36, -27, -90, -79], [-34, -28, -74, -68], [-61.5, -55.5, -74, -68]]); a.repere()
  },
  relaisRoues(a) { // Pololu 2480
    a.bloc(-4, 25.2, -97, -71.6, 60, 61.6, '#12733a', .1); a.image(circuit(29.2, 25.4, '#178a49', 71, { pastilles: 10, textes: [['NO', 9.6, 5, 1.7], ['COM', 9.6, 12.4, 1.7], ['NC', 9.6, 20, 1.7], ['VDD GND EN', 27.8, 22, 1.5, '#fff', 'left', -90]] }), [10.6, -84.3, 61.6], [1, 0, 0], [0, 1, 0], 29.2, 25.4)
    borneVis(a, -4.2, 4, -92.3, -76.3, 61.6, 71.6, 3, 'bleuborne'); a.bloc(7, 21.6, -92.4, -76.2, 61.6, 80, 'noir', .7)
    const t = toile(15.5, 14, (x, w) => { ecrit(x, 'OMRON', 1, 3, 3.1); ecrit(x, 'G5LE-14', 1, 6.6, 2.4, '#ddd', 'left', 500); ecrit(x, '5VDC', 1, 9.4, 2.4, '#ddd', 'left', 500); ecrit(x, '10A 250VAC', 1, 12.2, 2, '#ddd', 'left', 500) }, 34); a.image(t, [14.3, -84.3, 80], [0, 1, 0], [-1, 0, 0], 15.5, 14, { perce: true }); a.image(t, [14.3, -92.4, 71], [1, 0, 0], [0, 0, 1], 13.6, 12.3, { perce: true })
    a.bloc(22.2, 24.6, -88.5, -80.5, 61.6, 64, 'noirmat', 0); for (const y of [-87, -84.5, -82]) a.bloc(23, 23.6, y - .3, y + .3, 61.6, 70, 'or', 0); for (const x of [-1.6, 22.8]) for (const y of [-94.6, -74]) a.vis([x, y, 61.6], [0, 0, 1], 2, 1.4); cms(a, 5, 24, -96, -93, 61.6, 6, 3)
  },
  bornes(a, l) { // WAGO 221: x across the ways, y towards the wires, z towards the levers
    for (const b of l) { a.repere(MAT(b.M)); const [w, d, h] = b.t, p = w / b.v, X = -w / 2, Y = d / 2, Z = h / 2
      a.bloc(X, -X, -Y, Y, -Z, Z - .9, 'limpide', .8); a.bloc(X + .9, -X - .9, -Y + 2, Y - 5.5, -Z + 1, -Z + 1.9, 'cuivre', 0); a.bloc(X + .8, -X - .8, -Y + 1.4, -Y + 2, -Z + 1, Z - 2.4, 'etain', 0)
      for (let i = 0; i < b.v; i++) { const x = X + (i + .5) * p; a.bloc(x - p / 2 + .35, x + p / 2 - .35, -Y + .5, Y * .36, Z - 2, Z, 'orange', .55); a.bloc(x - p / 2 + .9, x + p / 2 - .9, -Y + 3, Y - 6.5, -Z + 2, Z - 3, 'etain', .3); a.cyl([x, Y - .5, -Z + h * .38], [0, 1, 0], Math.min(2, p * .32), .55, 'noirmat', { n: 24 }); if (i) a.bloc(x - p / 2 - .2, x - p / 2 + .2, Y * .4, Y - .2, -Z + .4, Z - 1.4, 'limpide', 0) }
      a.image(toile(Math.min(w - 2, 15), 4, (x, L) => { ecrit(x, 'WAGO 221', L / 2, 2.1, 2.7, '#2a1204', 'center', 800) }, 26), [0, -Y * .32, Z], [-1, 0, 0], [0, -1, 0], Math.min(w - 2, 15), 4, { perce: true }) } a.repere()
  },
  frein(a) { a.bloc(-177.6, -129.6, -8.5, 4.5, 49, 62, 'ceramique', .5); a.image(toile(44, 10, x => { ecrit(x, 'SQP 15W 1ΩJ', 22, 5.2, 5.6, '#1b1b1b', 'center', 600) }, 14), [-153.6, -8.5, 55.6], [1, 0, 0], [0, 0, 1], 44, 10, { perce: true, m: { roughness: .8 } }); a.image(toile(44, 10, x => { ecrit(x, 'SQP 15W 1ΩJ', 22, 5.2, 5.6, '#1b1b1b', 'center', 600) }, 14), [-153.6, -2, 62], [1, 0, 0], [0, 1, 0], 44, 10, { perce: true, m: { roughness: .8 } }) },
  diode(a) { a.cyl([-198, 76, 103], [0, 1, 0], 2.65, 9.5, 'noir'); a.cyl([-198, 82.2, 103], [0, 1, 0], 2.7, 1.6, 'gris'); a.fil([[-198, 76, 103], [-198, 72, 103], [-196, 70.5, 100], [-190, 72, 97.4]], .55, 'etain'); a.fil([[-198, 85.5, 103], [-198, 91, 103.4], [-185, 92.5, 108.6], [-150, 90, 109], [-120, 90, 108], [-115, 89, 98]], .55, 'etain') },
  prise(a) {
    a.bloc(158.4, 166.2, 107.6, 131.6, 92.6, 108.8, 'xt60', 1.3); a.bloc(160, 164.6, 131.3, 131.7, 94.4, 107, 'noirmat', 0); for (const z of [96.9, 104.5]) a.cyl([162.3, 127, z], [0, 1, 0], 1.75, 4.8, 'or'); a.image(toile(14, 6, x => { ecrit(x, 'XT60', 7, 3.2, 4.4, '#7a5a00', 'center') }, 24), [158.4, 118, 100.7], [0, -1, 0], [0, 0, 1], 14, 6, { perce: true }); for (const [z, f] of [[96.5, 'rougemat'], [104.9, 'noir']]) a.cyl([162.3, 101, z], [0, 1, 0], 2.3, 8, f)
    a.bloc(169.4, 182.4, 108, 128, 96.5, 115.5, 'noir', .4); a.bloc(168.4, 183.4, 127.8, 129.8, 95.5, 116.5, 'noir', .8); const M = new T.Matrix4().makeRotationX(.16).setPosition(175.9, 129.4, 106); a.met(new T.RoundedBoxGeometry(10.4, 4.6, 16.4, 3, .7).applyMatrix4(M), 'noirbrillant'); a.image(toile(6, 14, x => { ecrit(x, 'I', 3, 3.4, 4.6, '#fff', 'center', 500); ecrit(x, 'O', 3, 10.6, 4.6, '#fff', 'center', 500) }, 24), [175.9, 131.9, 106], [-1, 0, 0], [0, -.16, 1], 6, 14, { perce: true, jeu: .02 }); for (const z of [106, 113]) { a.bloc(175.5, 176.3, 100, 108, z - 2.4, z + 2.4, 'etain', 0); a.bloc(173, 178.8, 93.5, 106, z - 2, z + 2, 'jaune', .8) }
  },
  arret(a) {
    a.cyl([258, 0, 119.6], [0, 0, 1], 15, 1.4, 'zinc'); a.tour([258, 0, 119.8], [0, 0, 1], [[15, 0], [15, 1.6], [14.3, 5], [13.2, 5.9], [11, 6]], 'chrome'); a.cyl([258, 0, 125], [0, 0, 1], 10.6, 20, 'rougemat'); a.cyl([258, 0, 126], [0, 0, 1], 10.9, 5, 'noirmat')
    a.tour([258, 0, 143.4], [0, 0, 1], [[10.4, 0], [19.2, .4], [20, 1.6], [20, 8.4], [19.3, 11.4], [17, 14], [13.5, 15.2], [12.6, 14.5], [0, 14.9]], 'rouge', 72)
    a.image(toile(24, 24, x => { x.strokeStyle = '#fff'; x.lineWidth = 1.1; for (let i = 0; i < 3; i++) { const t = i * 2.0944; x.beginPath(); x.arc(12, 12, 9, t, t + 1.35); x.stroke(); const e = t + 1.45; x.fillStyle = '#fff'; x.beginPath(); x.moveTo(12 + 9 * Math.cos(e + .16), 12 + 9 * Math.sin(e + .16)); x.lineTo(12 + 7.1 * Math.cos(e - .1), 12 + 7.1 * Math.sin(e - .1)); x.lineTo(12 + 10.9 * Math.cos(e - .1), 12 + 10.9 * Math.sin(e - .1)); x.fill() } }, 18), [258, 0, 158.4], [1, 0, 0], [0, 1, 0], 24, 24, { perce: true, jeu: .1 })
    a.cyl([258, 0, 112], [0, 0, 1], 11, 8, 'zinc'); a.bloc(243.5, 272.5, -15, 15, 104, 115.6, 'zinc', 1); for (const s of [-1, 1]) { const y0 = s < 0 ? -23.5 : 8.5; a.bloc(245, 271, y0, y0 + 15, 76.6, 105, 'noir', .8); a.image(toile(13, 8, x => { x.fillStyle = '#c3262a'; x.fillRect(0, 0, 13, 8); ecrit(x, s < 0 ? '11 · 12' : '21 · 22', 6.5, 4.2, 3.2, '#fff', 'center') }, 20), [245, s < 0 ? -16 : 16, 96], [0, -1, 0], [0, 0, 1], 13, 8); for (const x of [249.5, 266.5]) for (const q of [y0 + .2, y0 + 14.8]) a.cyl([x, q > 0 === s > 0 ? q : q, 82], [0, 0, 1], 0.01, .01, 'zinc'); for (const x of [250, 266]) { a.vis([x, s < 0 ? -23.5 : 23.5, 88], [0, s, 0], 2.9, 1.4, 'zinc') } } a.bloc(247, 269, -8, 8, 78, 105, 'noirmat', .6)
  },
  lidar(a) {
    a.bloc(-287.8, -232.2, -27.8, 27.8, 124, 146.3, 'noir', 5.2); a.cyl([-260, 0, 146], [0, 0, 1], 25.6, 1.2, 'noirmat', { n: 72 }); a.tour([-260, 0, 147.2], [0, 0, 1], [[25.2, 0], [25.2, 14], [24.6, 15.6], [22.6, 17.2], [0, 17.3]], 'noir', 96); a.cyl([-260, 0, 149.4], [0, 0, 1], 25.35, 10.2, 'verre', { n: 96, ouvert: true })
    a.image(toile(30, 30, x => { x.strokeStyle = '#4b4e55'; x.lineWidth = .35; x.beginPath(); x.arc(15, 15, 14, 0, 7); x.stroke(); ecrit(x, 'RPLIDAR', 15, 13.6, 4.4, '#8b9099', 'center'); ecrit(x, 'C1', 15, 18.6, 3.6, '#8b9099', 'center', 500) }, 16), [-260, 0, 164.5], [0, -1, 0], [1, 0, 0], 30, 30, { perce: true }); for (const s of [-1, 1]) for (const t of [-1, 1]) a.cyl([-260 + s * 23.6, t * 23.6, 146.1], [0, 0, 1], 1.7, .35, 'noirmat')
    a.bloc(-270, -250, -20, 20, 74.8, 76.2, '#12733a', .1); a.image(circuit(20, 40, '#178a49', 15, { pastilles: 14, textes: [['SLAMTEC', 3, 6, 2.4]] }), [-260, 0, 76.2], [1, 0, 0], [0, 1, 0], 20, 40); a.bloc(-264.5, -255.5, -20.6, -13, 76.2, 79.4, 'zinc', 1.1); a.bloc(-265, -255, 13, 19.5, 76.2, 82, 'ivoire', .3); a.bloc(-262.5, -257.5, -5, 0, 76.2, 77.3, 'silicium', .1); cms(a, -269, -251, -11, 11, 76.2, 26, 41, [[-263, -257, -6, 1]])
  },
  gemini(a, M) { // the CAD body, its glass and its eyes
    a.repere(M); const X = -916.75, z = 695.8; a.met(new T.ShapeGeometry(pilule(80.4, 19.2)).applyMatrix4(base([0, 1, 0], [0, 0, 1], [1, 0, 0], [X + .1, 0, z])), 'verre')
    a.met(new T.ExtrudeGeometry((() => { const s = pilule(83.4, 22); s.holes.push(pilule(80.6, 19.4)); return s })(), { depth: .5, bevelEnabled: false }).applyMatrix4(base([0, 1, 0], [0, 0, 1], [1, 0, 0], [X - .1, 0, z])), 'grisfonce')
    for (const [y, r] of [[-25, 6.6], [25, 6.6], [11, 4], [0, 3.2]]) { const p = [X + .15, y, z]; for (let i = 0; i < 4; i++) a.met(new T.TorusGeometry(r * (1 - i * .19), r * .035, 8, 48).applyMatrix4(base([0, 1, 0], [0, 0, 1], [1, 0, 0], p)), i ? 'noir' : 'grisfonce'); a.tour(p, [1, 0, 0], [[r * .42, .02], [r * .3, .35], [0, .5]], 'lentille', 32) } a.bloc(X + .1, X + .3, -11.4, -9.4, z - 2, z + 2, 'grisfonce', 0)
    a.image(toile(22, 6, x => { ecrit(x, 'ORBBEC', 11, 3.2, 4, '#8f949c', 'center', 600) }, 22), [-931, 0, 708.35], [0, 1, 0], [-1, 0, 0], 22, 6, { perce: true }); a.repere()
  },
  hub(a, M) {
    a.repere(M); const x0 = -974.1, cz = 690.7; a.galet(57.4, 52.4, 18, 8, base([0, 1, 0], [0, 0, 1], [1, 0, 0], [x0, .3, cz]), 'blanc', 1.6)
    a.image(toile(22, 22, x => { x.strokeStyle = '#d9d9d6'; x.fillStyle = '#dededb'; for (const [i, j, r] of [[11, 12, 2.6], [7.6, 10, 2.1], [14.4, 10, 2.1], [8.4, 14.6, 2.1], [13.6, 14.6, 2.1], [11, 17, 1.9], [11, 8, 1.7]]) { x.beginPath(); x.arc(i, j, r, 0, 7); x.fill() } x.beginPath(); x.ellipse(8.6, 4.4, 2.5, 1.2, .5, 0, 7); x.ellipse(13.4, 4.4, 2.5, 1.2, -.5, 0, 7); x.fill() }, 16), [x0, .3, cz], [0, -1, 0], [0, 0, 1], 22, 22, { perce: true })
    const fiche = (y0, y1, z0, z1, X0 = -967.9, X1 = -959.9) => { const haut = z0 > cz; a.bloc(X0, X1, y0, y1, haut ? z0 + 3 : z0, haut ? z1 : z1 - 3, 'noir', 1.6); a.bloc(X0 + 1.7, X1 - 1.8, y0 + 1.5, y1 - 1.5, haut ? z0 - 1 : z1 - 4, haut ? z0 + 4 : z1 + 1, 'zinc', .3) }
    fiche(2.9, 17.9, 629.5, 664.5); fiche(2.9, 17.9, 716.9, 751.9); fiche(-17.1, -2.1, 647.5, 664.5); a.bloc(-958.9, -943.9, -17.1, -2.1, 647.5, 656.5, 'noir', 1.6)
    a.fil([[-964, 29, 674], [-964, 38, 672], [-964, 41, 666], [-963.9, 37, 661]], 2.2, 'blanc'); a.fil([[-963.9, 29, 690], [-963.9, 38, 690.6], [-963.9, 44, 700], [-957, 40, 712], [-951, 28, 714], [-950.3, 20, 706]], 1.9, 'blanc'); a.bloc(-955.7, -944.9, 12, 28, 647, 705, 'blanc', 2); a.bloc(-954, -946.6, 14, 26, 629, 649, 'zinc', .4); a.bloc(-967.4, -960.4, 30.7, 42.7, 640, 664, 'noir', 2); a.repere()
  },
  convHub(a, M) {
    a.repere(M); a.bloc(-1167.2, -1160.2, -25, 10, 443.4, 457.4, 'noirbrillant', 1.6); a.cyl([-1163.7, -30, 447.4], [0, 1, 0], 3.1, 11, 'noirbrillant'); a.cyl([-1163.7, -30.1, 447.4], [0, 1, 0], 2.7, .3, 'zinc')
    const t = toile(28, 12, (x, w, h) => { x.fillStyle = '#101114'; x.fillRect(0, 0, w, h); ecrit(x, 'MASTER', 1, 2.8, 4, '#fff', 'left', 900); x.fillStyle = '#e8e8e8'; x.fillRect(1, 5, 14, 2.6); ecrit(x, 'BEC BOY', 8, 6.4, 2.3, '#101114', 'center', 900); ecrit(x, 'DC INPUT 5V-25V', 1, 9.2, 1.9); ecrit(x, '3A MAX 5A', 1, 11.1, 1.7); x.fillStyle = '#d2232a'; for (const [i, j] of [[18, 1.4], [19.4, 2.8], [20.8, 1.4], [20.8, 4.2]]) x.fillRect(i, j, 1.4, 1.4) }, 26)
    a.image(t, [-1160.2, -7, 450.4], [0, 1, 0], [0, 0, 1], 28, 12); a.image(t, [-1167.2, -7, 450.4], [0, -1, 0], [0, 0, 1], 28, 12); a.bloc(-1165, -1162.4, 10, 15.5, 444.2, 449.6, 'rouge', .4); a.repere()
  },
  cameraMain(a, M, M2) {
    a.repere(M); a.bloc(-83.6, -82, -16, 16, -23, 9, '#0f1012', .1); const t = circuit(32, 32, '#111215', 51, { pastilles: 18, textes: [['USB CAMERA', 3, 4, 2.2]] }); a.image(t, [-83.6, 0, -7], [0, -1, 0], [0, 0, 1], 32, 32); a.image(t, [-82, 0, -7], [0, 1, 0], [0, 0, 1], 32, 32)
    for (const y of [-14, 14]) for (const z of [-21, 7]) a.cyl([-84, y, z], [1, 0, 0], 1.9, 2.4, 'or'); a.bloc(-89.6, -83.6, -8, 8, -15, 1, 'noir', .5); a.cyl([-99.4, 0, -7], [1, 0, 0], 6, 10, 'noir'); for (let i = 0; i < 9; i++) a.met(new T.TorusGeometry(6.05, .22, 6, 40).applyMatrix4(base([0, 1, 0], [0, 0, 1], [1, 0, 0], [-90.4 - i * .9, 0, -7])), 'noirmat'); a.cyl([-107.4, 0, -7], [1, 0, 0], 8, 8.6, 'noir', { n: 48 }); a.cyl([-107.6, 0, -7], [1, 0, 0], 7, .3, 'noirmat', { n: 48 }); a.tour([-107.2, 0, -7], [-1, 0, 0], [[5.4, 0], [4, .7], [2, 1.2], [0, 1.35]], 'lentille')
    a.bloc(-82, -77.2, -5, 5, 2.3, 7.3, 'ivoire', .3); a.bloc(-82, -80.6, -4, 4, -11, -3, 'silicium', .1); a.repere(M2); a.repere()
  },
  recepteur(a) { // TE03 receiver, coil and its shield, protection board (to be drawn)
    a.bloc(15, 105, 14, 104, 92, 93.6, '#0f6b3a', .1); a.image(circuit(90, 90, '#14804a', 61, { pastilles: 90, textes: [['TE03-RX', 66, 80, 3.4], ['200W', 66, 84, 2.6]] }), [60, 59, 93.6], [1, 0, 0], [0, 1, 0], 90, 90); a.bloc(31, 87, 42, 84, 93.6, 97.4, 'alunoir', .3); for (let i = 0; i < 19; i++) for (let j = 0; j < 8; j++) a.bloc(32 + i * 2.95, 33.5 + i * 2.95, 42.4 + j * 5.2, 46 + j * 5.2, 97.2, 107.4, 'alunoir', 0)
    for (const [x, y] of [[92, 36], [78, 36], [94, 52], [94, 66], [94, 80], [64, 34]]) { a.cyl([x, y, 93.6], [0, 0, 1], 5, 10.6, 'violet'); a.cyl([x, y, 104], [0, 0, 1], 4.6, .4, 'alu') } a.bloc(90, 100, 14.1, 23.1, 93.6, 103.6, 'vert', .4); a.bloc(16, 27, 14.1, 23.1, 93.6, 103.6, 'ivoire', .4); a.cyl([24, 92, 93.6], [0, 0, 1], 8.5, 9, 'ferrite'); a.cyl([46, 93, 93.6], [0, 0, 1], 8.5, 9, 'ferrite'); cms(a, 17, 103, 16, 102, 93.6, 150, 77, [[30, 88, 41, 85], [58, 100, 28, 86], [88, 102, 13, 24], [14, 28, 13, 24], [14, 56, 83, 103]])
    a.bloc(-120, 0, -60, 60, 29.4, 31.4, 'ferrite', 1); for (let i = 0; i < 13; i++) { const c = 57 - i * 2.6, s = new T.CatmullRomCurve3(Array.from({ length: 48 }, (_, k) => { const t = k / 48 * 2 * Math.PI, q = 1 / Math.pow(Math.abs(Math.cos(t)) ** 5 + Math.abs(Math.sin(t)) ** 5, .2); return V(-60 + c * q * Math.cos(t), c * q * Math.sin(t), 28) }), true); a.met(new T.TubeGeometry(s, 96, 1.25, 8, true), 'litz') } a.bloc(-64, -56, -61, -24, 26.4, 26.8, 'kapton', 0)
    a.bloc(33, 101, -37, -9, 92, 93.6, '#274a9c', .1); a.image(circuit(68, 28, '#2c56b4', 88, { pastilles: 20, textes: [['PROTECTION', 4, 4, 3], ['à dessiner', 4, 24, 2.6, '#fff', 'left', 0, 500]] }), [67, -23, 93.6], [1, 0, 0], [0, 1, 0], 68, 28); borneVis(a, 90, 100, -16.7, -9.3, 93.6, 103.4, 2, 'vert', 1); borneVis(a, 33.1, 42, -28, -18, 93.6, 103.4, 2, 'vert'); a.bloc(79, 101, -37, -17.8, 93.6, 106, 'gris', .6); for (let i = 0; i < 4; i++) a.bloc(80 + i * 5.2, 84.4 + i * 5.2, -36, -20, 105.6, 110.6, 'orange', .5); for (const x of [52, 62, 72]) a.bloc(x - 2.5, x + 2.5, -23, -17, 93.6, 95.4, 'silicium', .1); a.bloc(48, 60, -36.9, -31, 93.6, 99.4, 'ivoire', .4); cms(a, 44, 78, -30, -10, 93.6, 30, 12, [[49, 75, -24, -16]])
  },
  servo(a, M, gros) { // on the CAD body: its label and its two sockets. y is the output axis
    a.repere(M); if (gros) { const t = toile(52, 34, (x, w, h) => { x.fillStyle = '#c2201f'; x.beginPath(); x.moveTo(0, 0); x.lineTo(8, 0); x.lineTo(2, h); x.lineTo(0, h); x.moveTo(w, 0); x.lineTo(w - 8, 0); x.lineTo(w - 2, h); x.lineTo(w, h); x.fill(); ecrit(x, 'FEETECH', w / 2, 11, 8, '#f4f4f4', 'center', 900); ecrit(x, 'ST-3200', w / 2, 20, 5, '#f4f4f4', 'center'); ecrit(x, '12V  TTL BUS SERVO', w / 2, 26.5, 2.7, '#c9c9c9', 'center', 500) }, 14); for (const s of [-1, 1]) a.image(t, [-16.6, 3, s * 15.02], [s, 0, 0], [0, 1, 0], 52, 34, { perce: true, m: { roughness: .3 } }); for (const s of [-1, 1]) a.bloc(-45, 11, -10.6, -9.8, s * 15 - .12, s * 15 + .12, 'rougemat', 0) }
    else { const t = toile(24, 15, (x, w, h) => { x.fillStyle = '#d9dadd'; x.fillRect(0, 0, w, h); x.fillStyle = '#c2201f'; x.fillRect(0, 0, w, 3.4); ecrit(x, 'FEETECH', w / 2, 1.8, 2.6, '#fff', 'center', 900); ecrit(x, a.modele || 'STS3215', w / 2, 7, 4, '#15161a', 'center'); ecrit(x, '12V 30KG  C018', w / 2, 11.6, 2, '#15161a', 'center', 500) }, 22); a.image(t, [-15, 0, 12.7], [1, 0, 0], [0, 1, 0], 24, 15) }
    a.repere()
  },
}
const pilule = (w, h) => { const s = new T.Shape(), r = h / 2, a = w / 2 - r; s.moveTo(-a, -r); s.lineTo(a, -r); s.absarc(a, 0, r, -Math.PI / 2, Math.PI / 2); s.lineTo(-a, r); s.absarc(-a, 0, r, Math.PI / 2, 1.5 * Math.PI); return s }
export const incline = th => { const t = th * Math.PI / 180, c = Math.cos(t), s = Math.sin(t); return new T.Matrix4().set(c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0, 0, 0, 0, 1) }
export const carteBras = () => incline(64).multiply(new T.Matrix4().set(0, 0, 1, -1221.2, 1, 0, 0, 52.3, 0, 1, 0, 508.3, 0, 0, 0, 1))
