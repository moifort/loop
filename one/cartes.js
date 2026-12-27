// The cards. Under the mouse, each plays its own scene, live: the robot of the film, put in a room of source/cartes.
// Everything is a pure function of u: 0 is the still picture (source/cartes/images.mjs draws it from here), 1 the end. The mouse starts the scene, which plays once. Before 0, down to -1, is what came before the picture; the cards of the gallery start from there (de).
// Robot frame, in mm: One stands at 0, x forward, y away from the visitor, z up.
import chaussette from './tissu.js'
const rad = Math.PI / 180, TAU = 2 * Math.PI, S = (u, k = 1) => Math.sin(TAU * k * u), O = (u, k = 1) => (1 - Math.cos(TAU * k * u)) / 2      // O: there and back, 0 at both ends
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u) }, adouci = u => u * u * u * (u * (u * 6 - 15) + 10), mel = (a, b, u) => a + (b - a) * u, fr = x => x - Math.floor(x)
const par = (a, b, c) => u => b + (c - a) / 2 * u + ((a + c) / 2 - b) * u * u      // from a to c, through b on the picture. b keeps to the middle half, or it would turn back
const P = [700, 760], G = [1424, 760], F = [2136, 1140], T2 = [1424, 1800], L4 = [2136, 970], OR = '#ff5a14'      // P, G: a small card, a wide one, T2: a tall one, L4: one as wide as the page. F: a card of the gallery, with its words on the left
const autour = (r, a, z, [x, y] = [-261, 0]) => [x + r * Math.cos(a * rad), y + r * Math.sin(a * rad), z]      // on an arc around the axis of J2, a in degrees

/* geste: main, where the hand is, or what is wiped, along dir. envers: upside down. f, how far the hand points down (degrees), j1, how far the S is tilted, 180 when One is folded, coude: the elbow up. j7, how open the fingers are. objet: where the thing is, when the hand does not have it. outil: what it holds, along the hand or along dir, rolled by a. tampon: a magnet holds it on the flat of the gripper, and it wipes at this point of the palm, large mm around.
   base: where One is on the floor, x, y, and where it looks (degrees), 0 0 0 if it is not said. vue: what the camera looks at, from where, and the height of the picture in mm. plus: what else is there, and how it moves. plie: One stays folded. autre: a second One, folded, on the left of the picture, which turns. cotes: the measures drawn over the picture (tailles), in the .cotes of the page. image: the still picture is this moment, not the start
   s: how long the scene takes, in seconds, 3 if it is not said. lin: the scene has its own pace. de: where it starts. vue.dx: how far to the right of the middle, in widths of the picture */
export const CARTES = {
  jouets: { s: 3, lin: true, decor: 'jouets', outil: '@0', plie: true, geste: range, vue: { c: [115, -150, 292], az: -80, el: 24, h: 1190, dx: 0.07 }, t: F },
  poussiere: { s: 4.5, lin: true, decor: 'bibliotheque', outil: 'plumeau', tampon: [-315, 0, 70], base: [600 + 261 * Math.cos(55 * rad), -466 + 261 * Math.sin(55 * rad), 55], geste: u => ({ main: autour(981, mel(110, 71.5, adouci(u)), 1236, [600, -466]), dir: [0, 0, -1], f: 0, j6: 0, j7: 0 }), large: 60, plus: miettes, vue: { c: [610, 0, 830], az: -40, el: 10, h: 2020, dx: 0.07 }, t: F },
  lave_vaisselle: { s: 6, lin: true, decor: 'lave_vaisselle', outil: '@4', envers: true, base: [315 + 261 * Math.cos(60 * rad), -154 + 261 * Math.sin(60 * rad), 60], geste: charge, vue: { c: [40, 330, 590], az: -66, el: 38, h: 1870, dx: 0.13 }, t: F },
  linge: { s: 5.5, lin: true, decor: 'buanderie', outil: 'linge', base: [0, 0, 180], geste: vide, vue: { c: [70, 420, 415], az: -66, el: 24, h: 1440, dx: 0.13 }, t: F },
  tables: { s: 5, lin: true, decor: 'table', outil: 'lingette', tampon: [-100, 0, 63], base: [100, 0, 0], geste: u => { const [r, a] = TABLE(adouci(u)); return { main: autour(r, a, 741), dir: [0, 0, -1], f: 0, j6: 0, j7: 0 } }, large: 34, plus: miettes, vue: { c: [450, 0, 790], az: -76, el: 20, h: 1660, dx: 0.13 }, t: F },
  garde: { de: -1, s: 5, decor: 'garde', base: u => [RONDE(u), 0, 0], geste: guette, plus: alerte, vue: { c: [185, 0, 1020], az: -76, el: 5, h: 2290 }, t: T2 },
  machines: { de: -1, decor: 'lancer', geste: u => ({ main: [613 - 90 * sm(.25, u < 0 ? 1 : .9, Math.abs(u)), 28, 779 + 16 * sm(.25, 1, Math.abs(u))], f: 0, j7: 0 }), plus: bouton, vue: { c: [430, 0, 640], az: -128, el: 14, h: 1700 }, t: G },
  vitres: { s: 6, lin: true, decor: 'vitre', outil: 'lingette', tampon: [-100, 0, 63], base: [400, -32, 40], geste: u => { const [x, z] = VITRE(mel(DEJA, 1, adouci(u))); return { main: [x, 537, z], dir: [0, 1, 0], f: -90, j6: 0, j7: 0 } }, plus: voile, vue: { c: [390, 250, 1300], az: -52, el: 6, h: 1440 }, t: G },
  canape: { s: 6.5, lin: true, decor: 'canape', outil: '@0', base: u => [GLISSE(u) - 261, 261, 90], geste: dessous, vue: { c: [-40, 150, 360], az: -108, el: 9, h: 1360 }, t: G },
  placards: { s: 4, lin: true, decor: 'placard', geste: pousse, plus: ({ parts }) => u => { parts[100][0].rotation.z = (PORTE(u) + 50) * rad }, vue: { c: [515, 100, 1000], az: -74, el: 7, h: 2340 }, t: T2 },
  sale: { s: 7, lin: true, decor: 'sale', base: u => [ROULE_S(u), 0, 0], geste: ramasse, pris: [.12, .185], lache: .765, bac: [690, 15], plus: chaussette, vue: { c: [200, -60, 650], az: -76, el: 14, h: 1960 }, t: G },
  chaussures: { s: 6.5, lin: true, decor: 'tapis', outil: '@1', debout: -90, base: u => [ROULE(u) + 261, 0, 0], geste: pose_, vue: { c: [190, -150, 330], az: -80, el: 14, h: 1240 }, t: G },
  dimensions: { s: 6.4, lin: true, image: 1, autre: { vue: { c: [0, 0, 850], az: -90, el: 9, h: 2260, dx: -.19 }, tour: u => -35 - 360 * sm(0, 1, u) }, q: (u, { nano }) => nano(u), outil: '@0', plus: colonne, cotes: tailles, vue: { c: [0, 0, 850], az: -78, el: 9, h: 2260, dx: .145 }, t: L4 },
  portee: { s: 6, lin: true, image: .34, decor: 'portee', outil: '@4', debout: 35, base: [0, 261, 90], geste: loin, cotes: distance, vue: { c: [455, 60, 675], az: -118, el: 15, h: 1660 }, t: G },
  autonomie: { plie: true, charge: true, vue: { c: [58, 0, 330], az: -72, el: 19, h: 1600 }, t: P },
  bras: { outil: '@4', debout: 35, geste: u => ({ main: [700 - 120 * u * u, 0, 1190 + 170 * u], f: 8 - 14 * u, j7: 67 }), vue: { c: [430, 0, 1190], az: -76, el: 8, h: 960 }, t: P },
  vision: { geste: u => ({ main: autour(901, 15 * S(u, .25), 1230), f: 16, j7: 30 }), plus: voit, vue: { c: [640, 300, 760], az: -66, el: 15, h: 2050 }, t: G },
  ia: { geste: u => ({ main: [640 + 105 * u, 130 * u, HAUT(u)], f: 18 - 14 * u, j7: 30 }), filtre: /^(calculateur|cable|faisceau_|carte|hub_usb|camera_)/, teinte: b => b.f === 'calculateur' || b.mat === 3, onde: true, lueur: 'calculateur', vue: { c: [60, 0, 660], az: -74, el: 9, h: 1560 }, t: G },
  connecte: { s: 6, lin: true, image: 1, decor: 'connecte', geste: u => { const v = adouci(clamp((u - .3) / .5)); return { main: autour(mel(640, 700, v), mel(-14, 24, v), mel(1180, 1290, v)), f: mel(14, -4, v), j7: 26 } }, plus: maison, vue: { c: [20, 0, 665], az: -76, el: 7, h: 2700 }, t: T2 },
  reparer: { pieces: true, t: L4 },
}
const HAUT = par(1050, 1330, 1240), JAUGE = par(0, .72, 1), IMPULSION = par(-.25, .4, 1.25), RONDE = u => mel(-330, 70, sm(-1, .35, u))      // the height of a hand that shows itself, how full the battery, how far the impulse has come, how far One is on its rounds
// the way of the cloth: rows of length L, e apart, each back from the one before, with a half turn between them. The same speed all along
const lacet = (u, L, e, n) => { let d = clamp(u) * (n * L + (n - 1) * Math.PI * e / 2); for (let k = 0; ; k++) { const r = k % 2; if (d <= L || k === n - 1) return [r ? L - d : d, k * e]; d -= L; const a = 2 * d / e; if (a < Math.PI) return [(r ? 0 : L) + (r ? -1 : 1) * e / 2 * Math.sin(a), k * e + e / 2 * (1 - Math.cos(a))]; d -= Math.PI * e / 2 } }
const TABLE = u => { const [d, k] = lacet(u, 351, 140, 2); return [985 - k, 13 - d / 351 * 22] }, DEJA = .13, VITRE = u => { const [d, k] = lacet(u, 280, 140, 4); return [400 + d, 1735 - k] }      // on the table: the distance from J2 and the angle. On the pane: x and z, and how far it has gone on the picture

// a toy, taken from the floor and put at the bottom of the basket. One does not move, only its arm: down, the fingers close, up and round, down into the basket, the fingers open, up again. u goes from 0 to 1 here, the time itself
const JOUET = [40, -570, 34], PANIER = [470, -470, 46], CAP = p => Math.atan2(p[1], p[0] + 261) / rad, LOIN = p => Math.hypot(p[0] + 261, p[1]), etape = u => (a, b) => adouci(clamp((u - a) / (b - a)))
function range(u) {
  const e = etape(u), v = e(.3, .62), cap = mel(CAP(JOUET), CAP(PANIER), v), z = 150 - 116 * e(0, .15) + 206 * e(.21, .42) + (PANIER[2] - 240) * e(.54, .77) + 200 * e(.84, 1)
  return { sol: true, main: autour(mel(LOIN(JOUET), LOIN(PANIER), v), cap, z), j7: 84 - 21 * e(.14, .21) + 21 * e(.77, .85), objet: u < .21 ? JOUET : u > .77 ? PANIER : null, tour: cap - CAP(JOUET) }
}
// the two gestures of the simulator (robot/nano-s.html), at its own distances. A mug, from the sink to the rack of the dishwasher: straight up, J2 turns by 60 degrees, then the S tilts (J1) while the arm goes down, the hand upright all along
const EVIER = [315, -154], penche = (r, h) => { const l = Math.hypot(658, 25), R = Math.hypot(261, 522), d = Math.hypot(r, h); return (Math.atan2(522, 261) - Math.atan2(h, r) - Math.acos(clamp((d * d + R * R - l * l) / (2 * d * R), -1, 1))) / rad }      // the shoulder keeps its distance from the wrist
function charge(u) {
  const e = etape(u), a = 90 + 60 * e(.31, .53), bas = e(.5, .8), r = mel(895, 756, bas), z = 752 + 243 * e(.17, .33) - 755 * bas, haut = z + 74 + 120 * (1 - e(0, .1)) + 170 * e(.87, 1), pose = (r, a, z) => autour(r, a, z + 46, EVIER)
  return { main: autour(r + 5.7, a, haut, EVIER), f: 90, j1: bas && -penche(r + 24.6, haut + 167 - 723), j6: 0, coude: true, j7: 84 - 12 * e(.1, .16) + 12 * e(.8, .87), objet: u < .16 ? pose(895, 90, 752) : u > .8 ? pose(756, 150, 240) : null, tour: a - 90 }
}
// the washing: One folded along the machine, the hand upright in the drum. Up, out, J2 turns by 50 degrees, down into the basket
function vide(u) {
  const e = etape(u), v = e(.44, .66), a = 90 + 50 * v, r = 815 - 290 * e(.28, .46) + 105 * v, z = 339 + 37 * e(.17, .28) - 176 * e(.66, .84), X = [261, 0]
  return { main: autour(r, a, z + 45 * (1 - e(0, .09)) + 190 * e(.9, 1), X), f: 87, j1: 180, j6: 90, j7: 46 - 40 * e(.1, .17) + 40 * e(.84, .9), dir: [0, 0, -1], a: a - 90, objet: u < .17 ? autour(815, 90, 339, X) : u > .84 ? autour(630, 140, 200, X) : null }
}
// under the sofa, as in the simulator too (Canapé, approche latérale): One folded, along the sofa, J2 at a right angle, the arm flat, 12 cm under the seat. The base slides sideways by 60 cm, the hand takes the ball, and back
const GLISSE = u => { const e = etape(u); return -600 * (1 - e(0, .38) + e(.5, .86)) }
function dessous(u) { const e = etape(u), v = e(.84, 1), x = GLISSE(u) + 843; return { main: [x, 0, 34 + 190 * v], f: 15.8 - 22 * v, j1: 180, j6: -90, coude: true, j7: 84 - 21 * e(.39, .48), objet: u < .48 ? [843, 0, 34] : null } }
// the shoes, as in the simulator again (Chaussures): One folded, its arm to the side, the hand upright, 444 mm from the axis of J2. Up by 16 cm, 80 cm of road, down on the mat
const ROULE = u => -500 + 800 * etape(u)(.3, .72)
function pose_(u) { const e = etape(u), x = ROULE(u), z = 60 + 164 * e(.17, .3) - 162.5 * e(.72, .84); return { main: [x, -444, z + 130 * (1 - e(0, .1)) + 164 * e(.9, 1)], f: 87, j1: 180, j6: 90, j7: 84 - 21 * e(.1, .17) + 21 * e(.84, .9), objet: u < .17 ? [-500, -444, 60] : u > .84 ? [300, -444, 61.5] : null } }
// the dirty washing: One folded takes the sock from the floor, then rises along the path of the film, from the ball to the sink, while it rolls up to the bin, and drops it in there. The film's own 7 s, in half the time; its beginning is made again, because there One does not stop
const ROULE_S = u => -240 * (1 - etape(u)(.23, .64)), LEVE = [.195, .7]
function ramasse(u, { P, auSol }) {
  const e = etape(u), j7 = 84 - 71 * e(.12, .185) + 60 * e(.765, .81), bas = auSol({ main: [182, -570, 30 + 120 * (1 - e(0, .11))], j7 }); if (u <= LEVE[0]) return { q: bas }
  const t = 9.1 + 7.2 * clamp((u - LEVE[0]) / (LEVE[1] - LEVE[0])) - .75 * e(.84, 1), T = 10.5, d = 1.4, v = (t - T + d) / d, q = {}
  for (const j in bas) q[j] = t >= T ? P[j](t) : bas[j] * (2 * v ** 3 - 3 * v * v + 1) + P[j](T) * (3 * v * v - 2 * v ** 3) + (P[j](T + .01) - P[j](T - .01)) / .02 * d * (v ** 3 - v * v)
  return { q: { ...q, j7 } }
}
// the cupboard door, in degrees: open, then pushed shut. ECART: how far the hand keeps from it, so that the finger always touches it and no more
const PORTE = u => -50 * (1 - etape(u)(.04, .84)), L_ECART = [[-50, 4], [-45, 2.2], [-40, .5], [-35, -1], [-30, -2.3], [-25, -1.2], [-20, 1.5], [-15, 4.1], [-10, 6.8], [-5, 9.5], [0, 12.1]]
const ECART = a => { const i = Math.max(1, L_ECART.findIndex(k => k[0] >= a)), [p, q] = [L_ECART[i - 1], L_ECART[i]]; return mel(p[1], q[1], clamp((a - p[0]) / (q[0] - p[0]))) }
function pousse(u) { const p = PORTE(u), a = (p - 2.97) * rad, e = ECART(p) + 90 * etape(u)(.86, 1); return { main: [430 + 367 * Math.cos(a) + e * Math.sin(p * rad), 260 + 367 * Math.sin(a) - e * Math.cos(p * rad), 1240], f: 0, j7: 0 } }
// on its rounds: the hand looks to one side, to the other, then up at the alarm
const BIP = [680, 0, 1927]
function guette(u) { const v = sm(-.35, .45, u), a = 26 * Math.sin(3.6 * (u + 1)) * (1 - v), m = autour(mel(690, 610, v), a, mel(1180, 1330, v)), x = m[0] + RONDE(u); return { main: [x, m[1], m[2]], f: mel(2, -Math.atan2(BIP[2] - m[2], BIP[0] - x) / rad, v), j7: 34 } }

/* ---------- what moves around One ---------- */
// the haze on the pane, with its drops, wiped off along the way of the cloth
function voile({ T, g, c }) {
  const X = [251, 859], Z = [561, 2119], k = .7, L = Math.round((X[1] - X[0]) * k), H = Math.round((Z[1] - Z[0]) * k), feuille = () => Object.assign(document.createElement('canvas'), { width: L, height: H }), sale = feuille(), im = feuille(), x = im.getContext('2d'), s = sale.getContext('2d'); let h = 11; const al = () => (h = (h * 16807) % 2147483647) / 2147483647
  s.fillStyle = 'rgb(196 202 209 / .62)'; s.fillRect(0, 0, L, H); for (let i = 0; i < 90; i++) { const a = al() * L, b = al() * H, r = 30 + 90 * al(), d = s.createRadialGradient(a, b, 0, a, b, r), n = i % 2 ? '255 255 255' : '150 160 172'; d.addColorStop(0, `rgb(${n} / .16)`); d.addColorStop(1, `rgb(${n} / 0)`); s.fillStyle = d; s.fillRect(0, 0, L, H) }
  for (let i = 0; i < 150; i++) { const a = al() * L, b = al() * H, r = 1.6 + 2.4 * al(), q = i % 3 ? 0 : 30 + 130 * al(); s.fillStyle = 'rgb(255 255 255 / .75)'; if (q) s.fillRect(a - r * .4, b - q, r * .8, q); s.beginPath(); s.ellipse(a, b, r, r * 1.35, 0, 0, TAU); s.fill() }
  const tex = new T.CanvasTexture(im); tex.colorSpace = T.SRGBColorSpace; const m = new T.Mesh(new T.PlaneGeometry(X[1] - X[0], Z[1] - Z[0]), new T.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false })); m.rotation.x = Math.PI / 2; m.position.set((X[0] + X[1]) / 2, 538, (Z[0] + Z[1]) / 2); m.layers.set(1); m.renderOrder = 3; g.add(m)
  return u => {
    x.globalCompositeOperation = 'copy'; x.drawImage(sale, 0, 0); x.globalCompositeOperation = 'destination-out'; x.lineCap = x.lineJoin = 'round'; const fin = mel(DEJA, 1, adouci(u))
    x.beginPath(); for (let i = 0; i <= 120; i++) { const [a, b] = VITRE(fin * i / 120); x.lineTo((a - X[0]) * k, (Z[1] - b) * k) } for (const [l, o] of [[158, .35], [150, .6], [140, 1]]) { x.lineWidth = l * k; x.globalAlpha = o; x.stroke() } x.globalAlpha = 1; tex.needsUpdate = true
  }
}
// each small heap goes when what wipes covers it, that is when it comes within large mm
function miettes({ parts, c }) {
  const l = Object.keys(parts).filter(k => +k).map(k => { const m = parts[k], p = m[0].position; let u = 0; while (u < 1) { const [x, y] = c.geste(u).main; if (Math.hypot(x - p.x, y - p.y) < c.large) break; u += .002 } return { m, u } })
  return u => { for (const { m, u: a } of l) for (const o of m) o.visible = u < a }
}
const cercle = (T, g, e, op, couleur = OR) => { const m = new T.Mesh(new T.RingGeometry(1 - e, 1, 160), new T.MeshBasicMaterial({ color: couleur, transparent: true, opacity: op, depthWrite: false, side: T.DoubleSide, toneMapped: false })); m.layers.set(1); m.renderOrder = 4; g.add(m); return m }
function bouton({ T, g }) {      // the button answers when it is pressed
  const l = [0, 1].map(i => { const m = cercle(T, g, i ? .3 : .07, 0); m.rotation.y = Math.PI / 2; m.position.set(633, 0, 775); return m })
  return u => { const p = clamp((u + .2) / 1.15); l.forEach((m, i) => { m.visible = p > 0 && p < 1; m.scale.setScalar(34 + 92 * p); m.material.opacity = (i ? .16 : .95) * (1 - p) ** 1.4 }) }
}
const ondes = (T, g, n, [r0, r1], place, vite = 1) => { const l = Array.from({ length: n }, (_, i) => [cercle(T, g, .016, 0), cercle(T, g, .045, 0)].map(m => (place(m), [m, i]))).flat(); return u => l.forEach(([m, i], k) => { const p = fr(i / n + u * vite); m.scale.setScalar(r0 + (r1 - r0) * p); m.material.opacity = (k % 2 ? .2 : .95) * (1 - p) ** 1.3 * Math.min(1, p * 9) }) }
// on its rounds: what the LiDAR sweeps on the floor, the sound that comes from the detector, in arcs around it, and what the camera of the hand looks at, a cone. It closes on the detector and marks it
function alerte({ T, g, c }) {
  const s = new T.Group(), sol = ondes(T, s, 4, [240, 1500], m => m.position.set(-262, 0, 4), 1.5), son = new T.Group(), orange = o => new T.MeshBasicMaterial({ color: OR, transparent: true, opacity: 0, depthWrite: false, side: T.DoubleSide, toneMapped: false, ...o }); g.add(s, son)
  son.position.set(...BIP); son.rotation.set(Math.PI / 2, 0, 0); son.rotation.order = 'ZXY'; son.rotation.z = (c.vue.az + 90) * rad      // it faces the visitor
  const arcs = Array.from({ length: 10 }, (_, i) => { const m = new T.Mesh(new T.RingGeometry(i % 2 ? .93 : .974, 1, 90, 1, Math.PI * 1.13, Math.PI * .74), orange()); m.layers.set(1); m.renderOrder = 4; son.add(m); return m })
  const coins = new T.Group(); for (const [x, y] of [[1, 1], [-1, 1], [-1, -1], [1, -1]]) for (const [w, h] of [[32, 7], [7, 32]]) { const m = new T.Mesh(new T.PlaneGeometry(w, h), orange({ depthTest: false })); m.position.set(x * (92 - w / 2), y * (92 - h / 2), 0); m.layers.set(1); m.renderOrder = 6; coins.add(m) } son.add(coins)
  const un = { o: { value: 1 }, p: { value: 0 } }, n = 72, L = 1, G = new T.LatheGeometry([[.0001, 0], [.25, .25], [.5, .5], [.75, .75], [1, 1]].map(([r, y]) => new T.Vector2(r, y)), n)      // the cone: its tip at 0, along y
  const cone = new T.Mesh(G, new T.ShaderMaterial({ uniforms: un, transparent: true, depthWrite: false, side: T.DoubleSide, toneMapped: false, vertexShader: 'varying float v; varying vec3 n, w; void main() { v = position.y; vec4 q = modelViewMatrix * vec4(position, 1.); n = normalMatrix * normal; w = -q.xyz; gl_Position = projectionMatrix * q; }', fragmentShader: 'uniform float o, p; varying float v; varying vec3 n, w; void main() { float b = 1. - abs(dot(normalize(n), normalize(w))), s = 0.; for (int i = 0; i < 3; i++) { float d = fract(p + float(i) / 3.) - v; s += exp(-d * d * 1400.); } gl_FragColor = linearToOutputTexel(vec4(1., .102, .007, o * (1. - smoothstep(.55, 1., v)) * (.10 + .34 * b * b + .34 * s * (1. - v)))); }' })); cone.layers.set(1); cone.renderOrder = 5; cone.matrixAutoUpdate = false; cone.frustumCulled = false; g.add(cone)
  const X = new T.Vector3(), Y = new T.Vector3(), Z = new T.Vector3(), O_ = new T.Vector3()
  return (u, h, b, main) => {
    s.position.x = b[0]; sol(u); arcs.forEach((m, i) => { const p = fr(((i >> 1) + .35) / 5 + u * 3); m.scale.setScalar(80 + 365 * p); m.material.opacity = (i % 2 ? .2 : .95) * (1 - p) ** 1.2 * Math.min(1, p * 9) })
    const v = sm(.05, .45, u); coins.visible = v > .01; coins.scale.setScalar(1.7 - .7 * v); for (const m of coins.children) m.material.opacity = v
    main.extractBasis(Y, X, Z); Y.negate(); O_.set(-112, 0, 4).applyMatrix4(main); const loin = mel(760, O_.distanceTo(X.set(...BIP)) + 40, sm(-.35, .45, u)), r = loin * mel(.36, .27, v); X.crossVectors(Y, Z).normalize(); cone.matrix.makeBasis(X.multiplyScalar(r), Y.multiplyScalar(loin), Z.multiplyScalar(r)).setPosition(O_); cone.matrixWorldNeedsUpdate = true; un.p.value = fr(2.6 * u)
  }
}
// what One is connected to: a word is heard by the speaker, the order goes to One, then from One to the blind, which comes down, and to the lamp, which lights up
function maison({ T, g, c, parts }) {
  const P = [[-150, 0, 190], [740, -250, 640], [575, 460, 1880], [-640, 330, 1420]].map(p => new T.Vector3(...p)), lien = (a, b, h, t0) => { const m = a.clone().lerp(b, .42); m.z = Math.max(a.z, b.z) + h; const l3 = Array.from({ length: 25 }, (_, i) => { const t = i / 24, w = 1 - t; return a.clone().multiplyScalar(w * w).addScaledVector(m, 2 * t * w).addScaledVector(b, t * t) }), un = { o: { value: 0 }, p: { value: 0 } }, l = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(l3), 120, 4, 8), new T.ShaderMaterial({ uniforms: un, transparent: true, depthWrite: false, toneMapped: false, vertexShader: 'varying float v; void main() { v = uv.x; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform float o, p; varying float v; void main() { float d = p - v, q = d < 0. ? exp(-d * d * 9000.) : exp(-d * 9.); gl_FragColor = linearToOutputTexel(vec4(1., .102, .007, o * step(v, p) * (.5 + .5 * q))); }' })); l.layers.set(1); l.renderOrder = 4; l.frustumCulled = false; g.add(l); return u => { const p = clamp((u - t0) / .2); un.p.value = p * 1.6; un.o.value = Math.min(1, p * 8); return p } }
  const vers = [lien(P[1], P[0], 420, .16), lien(P[0], P[2], 260, .36), lien(P[0], P[3], 520, .42)], son = new T.Group(), arcs = [0, 1, 2, 3].map(i => { const m = cercle(T, g, i % 2 ? .06 : .02, 0); g.remove(m); son.add(m); return [m, i] }); son.position.copy(P[1]).setZ(652); g.add(son)
  const [tissu] = parts[100], [barre] = parts[200], z = barre.position.z, lueur = new T.Mesh(parts[300][0].geometry, new T.MeshBasicMaterial({ color: '#ffd3a1', transparent: true, opacity: 0, toneMapped: false, side: T.DoubleSide, depthWrite: false })); lueur.position.copy(parts[300][0].position); lueur.layers.set(1); lueur.renderOrder = 2; g.add(lueur)
  const f = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), x = f.getContext('2d'), d = x.createRadialGradient(64, 64, 0, 64, 64, 64); for (const [a, o] of [[0, .62], [.25, .36], [.55, .1], [1, 0]]) d.addColorStop(a, `rgb(255 190 120 / ${o})`); x.fillStyle = d; x.fillRect(0, 0, 128, 128); const tex = new T.CanvasTexture(f); tex.colorSpace = T.SRGBColorSpace
  const halo = new T.Mesh(new T.PlaneGeometry(1150, 1150), new T.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0, depthWrite: false, toneMapped: false })); halo.position.set(P[3].x, P[3].y, 1420); halo.rotation.set(Math.PI / 2 - c.vue.el * rad, 0, 0); halo.rotation.order = 'ZXY'; halo.rotation.z = (c.vue.az + 90) * rad; halo.layers.set(1); halo.renderOrder = 3; g.add(halo)
  return u => {
    arcs.forEach(([m, i]) => { const p = clamp((u - .05 * (i >> 1)) / .2); m.visible = p > 0 && p < 1; m.scale.setScalar(70 + 230 * p); m.material.opacity = (i % 2 ? .22 : .95) * (1 - p) ** 1.3 * Math.min(1, p * 9) }); for (const l of vers) l(u)
    const b = mel(.07, .72, adouci(clamp((u - .54) / .4))); tissu.scale.z = b; barre.position.z = z + 36 - 1130 * b; const a = sm(.62, .78, u); lueur.material.opacity = .85 * a; halo.material.opacity = a; lueur.visible = halo.visible = a > 0
  }
}
// what One sees: the living room of the film, as nothing but points, orange when near. A wave goes through them, from the LiDAR outwards
function voit({ T, g, PRES }) {
  const P = [], K = [], Z = [], v = [0, 1, 2].map(() => new T.Vector3()), n = new T.Vector3(), e = new T.Vector3(), o0 = new T.Vector3(40, 0, 1180), or = new T.Color(OR), cl = new T.Color('#ffb48f'), gr = new T.Color('#aeb6c0'), c = new T.Color(); let h = 7; const al = () => (h = (h * 16807) % 2147483647) / 2147483647
  for (const m of PRES[3].l) { const G = m.geometry, p = G.attributes.position, ix = G.index, { start, count } = G.drawRange; for (let i = start; i < start + count; i += 3) { for (let k = 0; k < 3; k++) v[k].fromBufferAttribute(p, ix.getX(i + k)).add(m.position); n.copy(v[1]).sub(v[0]).cross(e.copy(v[2]).sub(v[0])); const A = n.length() / 2; if (A < .01) continue
    let q = A / 1500; q = Math.floor(q) + (al() < q % 1 ? 1 : 0); for (let k = 0; k < q; k++) { let a = al(), b = al(); if (a + b > 1) { a = 1 - a; b = 1 - b } e.copy(v[0]).addScaledVector(v[1], a).addScaledVector(v[2], b).addScaledVector(v[0], -a - b); e.x += 420; e.y += 60; const d = e.distanceTo(o0), u = clamp((d - 700) / 1500), pres = Math.abs(e.z - 118) < 9; P.push(e.x, e.y, e.z); (pres ? c.copy(or) : u < .5 ? c.copy(or).lerp(cl, u * 2) : c.copy(cl).lerp(gr, u * 2 - 1)); K.push(c.r, c.g, c.b); Z.push(pres ? 1.7 : 1) } } }
  const G = new T.BufferGeometry(), un = { front: { value: 0 }, px: { value: 1 } }; G.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); G.setAttribute('color', new T.BufferAttribute(new Float32Array(K), 3)); G.setAttribute('t', new T.BufferAttribute(new Float32Array(Z), 1))
  const m = new T.Points(G, new T.ShaderMaterial({ uniforms: un, vertexColors: true, toneMapped: false, vertexShader: 'uniform float front, px; attribute float t; varying vec3 k; void main() { float o = exp(-pow((distance(position.xy, vec2(-262., 0.)) - front) / 130., 2.)); k = mix(color, vec3(1., .102, .007), .96 * o); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_PointSize = px * t * (1. + .55 * o); }', fragmentShader: 'varying vec3 k; void main() { if (length(gl_PointCoord - .5) > .5) discard; gl_FragColor = linearToOutputTexel(vec4(k, 1.)); }' })); m.layers.set(1); m.frustumCulled = false; g.add(m)
  const sol = ondes(T, g, 3, [240, 1150], m => m.position.set(-262, 0, 4), 1.5), front = par(300, 1500, 3600)
  return (u, h) => { sol(u); un.px.value = 7 * h / 760; un.front.value = front(u) }
}
// « Compact, mais grand »: the gesture of Nano's technical page, with its own angles (nano/nano.js, checked on the CAD): the ball from the floor, then 1.80 m up. The stand comes out of the floor before the ball is over it. t: Nano's own time, second by second
const NANO = {
  j1: [[2.902, 180], [3.563, 0]], j2: [[.4, 0], [1.738, -90], [2.884, -90], [3.549, 0]],
  j3: [[.883, 111.7], [2.218, 77.85], [2.277, 74], [2.351, 69.72], [2.444, 65.06], [2.547, 60.92], [2.647, 58.01], [2.75, 56.22], [2.811, 58.01], [2.854, 60.92], [2.892, 65.06], [2.925, 69.72], [3.23, 24.79], [3.417, -33.09], [3.549, -58.25], [3.618, -57.58], [3.673, -55.03], [3.74, -48], [3.97, -48]],
  j4: [[.883, -130], [2.218, -121.06], [2.277, -123], [2.351, -124.5], [2.444, -125.53], [2.547, -126.03], [2.647, -126.17], [2.75, -125.1], [2.811, -126.17], [2.854, -126.03], [2.892, -125.53], [2.925, -124.5], [3.23, -130.09], [3.417, -92.64], [3.549, -42.98], [3.618, -29.81], [3.673, -24.4], [3.74, -31.5], [3.97, -31.5]],
  j5: [[.883, -100], [2.218, -46.79], [2.277, -41], [2.351, -35.22], [2.444, -29.52], [2.547, -24.89], [2.647, -21.84], [2.75, -21.12], [2.811, -21.84], [2.854, -24.89], [2.892, -29.52], [2.925, -35.22], [3.23, 24.94], [3.417, 93.25], [3.549, 105.23], [3.618, 93.39], [3.673, 87.93], [3.74, 89.5], [3.97, 89.5]],
  j6: [[.883, -90], [2.036, 0], [3.096, 0], [3.495, 90], [4.03, 90]], j7: [[1.441, 0], [2.185, 84], [2.544, 84], [2.767, 62], [3.75, 62], [3.8, 80], [4.03, 80]],
  socle: [[3.252, 0], [3.549, 1]], t: [[0, .4], [1, 1.2], [2, 1.95], [2.9, 2.75], [4.2, 3.27], [5.55, 3.74], [5.8, 3.8], [6.4, 3.95]]
}, SOL = [-261, -613.7, 34], HAUT_180 = [480, -18.9], pistes = {}, nano = (j, u) => pistes[j](j === 't' ? u * 6.4 : pistes.t(u * 6.4))
function colonne({ T, g, c, matiere }) {
  const m = new T.Mesh(new T.BoxGeometry(150, 150, 1800).translate(0, 0, -900), new T.MeshStandardMaterial({ color: '#f3f2ef', roughness: .5, clippingPlanes: matiere.clippingPlanes, clipShadows: true })); m.castShadow = m.receiveShadow = true; g.add(m)
  return u => { const h = nano('socle', u); m.visible = h > .002; m.position.set(...HAUT_180, 1800 * h) }
}
// the measures: from a to b, what is written, how visible, and on which side of the line. vue: 1 for the One on the left, which turns, and whose three sizes turn with it: each side shows its own when it faces the visitor
const EN = window.__EN, metres = x => x.toFixed(2).replace('.', EN ? '.' : ',') + ' m'
function tailles(u, vue, trait) {
  if (!vue) { const h = nano('socle', u); trait(3, [-430, 0, 0], [-430, 0, 1288], metres(1.29), sm(3.5, 3.6, nano('t', u)), 'g'); return trait(4, [620, -18.9, 0], [620, -18.9, 1800 * h], metres(1.8 * h), sm(.05, .2, h), 'd') }
  const a = CARTES.dimensions.autre.tour(u) * rad, c = Math.cos(a), s = Math.sin(a), p = (x, y) => [x * c - y * s, x * s + y * c, 0], vu = f => sm(.12, .5, f)      // vu: how much a side faces the visitor, who is at -y
  trait(0, [-440, 0, 0], [-440, 0, 771], '77 cm', 1, 'g'); const y = c > 0 ? -205 : 205, x = s < 0 ? 395 : -395
  trait(1, p(-325, y), p(325, y), '65 cm', vu(Math.abs(c)), 'b'); trait(2, p(x, -135), p(x, 135), '27 cm', vu(Math.abs(s)), 'b')
}
// how far it reaches: a mug, 80 cm past the edge of a table 75 cm high. One stands along the table, as in the simulator (Débarrasser la table). Worked out with its masses of 27 December 2026 and 500 g in the hand, it could go to 86 cm there, and to 93 cm above a worktop
const BORD = 165, FOND = 965
function loin(u) {
  const e = etape(u), a = e(0, .3), r = e(.46, .92), x = mel(mel(740, FOND, a), 740, r), z = 797 + 250 * (1 - e(.04, .27)) + 40 * e(.38, .5) + 150 * r
  return { main: [x, 0, z], f: mel(mel(4, 22, a), 6, r), coude: true, j7: 84 - 17 * e(.3, .36), objet: u < .36 ? [FOND, 0, 797] : null }
}
function distance(u, vue, trait) { const x = Math.min(FOND, u > .3 ? FOND : loin(u).main[0]), d = x - BORD; trait(0, [BORD, -80, 751], [x, -80, 751], Math.round(d / 10) + ' cm', 1, 'b') }

/* ---------- drawn with the film's own renderer, in a corner of its picture, then copied onto the card ---------- */
export default function cartes(K) {
  const { T, toile, rendu, scene, monde, C, LI, LOTS, nomL, pose, place, bras, contact, PRES, CHOSES, D, PLI, REPOS, REL, POSEE } = K, V3 = T.Vector3, M4 = T.Matrix4
  const cam = new T.PerspectiveCamera(24, 1, 100, 60000); cam.up.set(0, 0, 1); cam.layers.enable(1)
  const J = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'], LOCG = new V3(-166.7, 0, 18.9), MUG = new V3(-194.7, 0, 24.6), PLAT = new M4().makeTranslation(-100, 0, 36).multiply(new M4().makeRotationZ(Math.PI)), TMP = LI.map(() => new M4()), metal = LOTS[2].material, coul = new T.Color(), v1 = new V3(), v2 = new V3(), m1 = new M4(), m2 = new M4(), un = new V3(1, 1, 1)
  const lus = {}, chaud = K.CHOSES[2].material, lit = n => lus[n] ??= K.lire(`cartes/${n}.bin`).then(p => p[n])
  const chemin = { nano: u => Object.fromEntries(J.map(j => [j, nano(j, u)])), P: K.P, auSol: g => auSol(g) }; for (const j in NANO) pistes[j] = K.piste(...NANO[j])

  // the angles of the joints, until bout, a point of the palm, is where it is wanted. The S is tilted by j1 around x, 723 mm up: seen from it, J2 is upright and the arm in its plane
  function angles({ main, f, j7, j1 = 0, j6 = -90, bout = LOCG, coude }) {
    const c = Math.cos(j1 * rad), s = Math.sin(j1 * rad), but = new V3(...main), pt = new V3(), A = Math.atan2(main[1], main[0] + 261), dz = -Math.sin(f * rad), dx = Math.cos(f * rad) * Math.cos(A), dy = Math.cos(f * rad) * Math.sin(A); let q
    for (let i = 0; i < 12; i++) { const h = but.z - 723, x = but.x + 261, y = but.y * c + h * s, z = 723 - but.y * s + h * c, r = Math.hypot(x, y); q = { j1, j2: -Math.atan2(y, x) / rad, j6, j7, ...bras({ r, z, f: Math.atan2(dy * s - dz * c, (dx * x + (dy * c + dz * s) * y) / r) / rad, haut: true, j6, coude }) }; pose(q, TMP); but.add(v1.set(...main)).sub(pt.copy(bout).applyMatrix4(TMP[nomL.paume])) }
    return q
  }
  // what the magnet holds lies flat on what it wipes: the wrist turns (j6) until the flat of the gripper looks along dir
  function aPlat(c, g, b) {
    const bout = c.bout ??= new V3(...c.tampon), d = new V3(...depuis([0, 0, b[2]], g.dir)), main = depuis(b, g.main), x = new V3(), y = new V3(), z = new V3(); let { j6 } = g, q
    for (let i = 0; i < 4; i++) { q = angles({ ...g, main, bout, j6 }); pose(q, TMP)[nomL.paume].extractBasis(x, y, z); const e = Math.atan2(d.dot(y), d.dot(z)) / rad; if (Math.abs(e) < .01) break; j6 -= e }
    return q
  }
  const auSol = ({ main: [x, y, z], j7 }) => { const r = Math.sqrt((x + 261) ** 2 + y * y - 18.9 ** 2); return { j1: 180, j2: (Math.atan2(y, x + 261) - Math.atan2(18.9, r)) / rad, ...bras({ r, z, f: 75, haut: false, j6: 90 }), j6: 90, j7 } }      // One folded, the hand down to the floor on the visitor's side, as in the film
  const socle = (c, u) => typeof c.base === 'function' ? c.base(u) : c.base || [0, 0, 0], depuis = ([a, b, cap], [x, y, z]) => { const c = Math.cos(cap * rad), s = Math.sin(cap * rad); return [(x - a) * c + (y - b) * s, (y - b) * c - (x - a) * s, z] }      // a point of the room, seen from One
  function etat(c, u) {      // q: the angles, b: the base, g: the gesture
    const g = c.geste?.(u, chemin), b = socle(c, u); if (!g) return { g, b, q: c.q ? c.q(u, chemin) : c.plie ? PLI : REPOS }; if (g.sol) return { g, b, q: auSol(g) }; if (g.q) return { g, b, q: g.q }
    return { g, b, q: c.tampon ? aPlat(c, g, b) : angles({ ...g, main: depuis(b, g.main) }) }
  }
  function tenu(c, g, main, M, u) {      // where the thing in the hand is, from the palm
    if (c.autre) {      // the ball: on the floor, in the hand, on the stand
      const t = nano('t', u), a = u => pose(chemin.nano(u), LI.map(() => new M4()))[nomL.paume].clone(); c.prise ??= a(.4531).invert().multiply(m2.makeRotationFromQuaternion(POSEE)).setPosition(LOCG); c.fin ??= a(.88).multiply(c.prise).setPosition(...HAUT_180, 1834)
      return t <= 2.75 ? M.makeRotationFromQuaternion(POSEE).setPosition(...SOL) : t < 3.76 ? M.copy(main).multiply(c.prise) : M.copy(c.fin)
    }
    if (c.tampon) return M.copy(main).multiply(PLAT)
    const pt = v1.copy(c.envers ? MUG : LOCG).applyMatrix4(main), e = main.elements; if (g.objet) pt.set(...g.objet)
    if (c.outil[0] === '@') { M.makeRotationZ(((c.debout || 0) + (g.tour || 0)) * rad); if (g.sol) M.multiply(m2.makeRotationFromQuaternion(POSEE)); if (c.envers) M.multiply(m2.makeRotationX(Math.PI)); return M.setPosition(pt) }
    const X = g.dir ? new V3(...g.dir) : new V3(-e[0], -e[1], -e[2]).normalize(), Y = new V3(0, 0, 1).cross(X); if (Y.length() < .3) Y.set(0, 1, 0).addScaledVector(X, -X.y); Y.normalize()
    return M.makeBasis(X, Y, new V3().crossVectors(X, Y)).multiply(m2.makeRotationX((g.a || 0) * rad)).setPosition(pt)
  }

  /* ---------- a card: its room, its tool, what moves ---------- */
  async function monte(nom) {
    const c = CARTES[nom]; if (c.pret) return c
    const [salle, outil] = await Promise.all([c.decor && lit(c.decor), c.outil && c.outil[0] !== '@' && lit(c.outil)]); if (c.charge) await K.installe
    if (c.pret) return c
    const g = c.g = new T.Group(), parts = {}, piece = (l, dans) => { for (const { G, piv, d } of l) { const m = new T.Mesh(G, d === 9000 ? new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, toneMapped: false }) : K.matD); m.position.set(...piv); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; dans.add(m); (parts[d] ??= []).push(m) } }
    g.visible = false; monde.add(g); if (salle) piece(salle, g)
    if (c.outil) { const o = c.o = new T.Group(); o.matrixAutoUpdate = false; g.add(o); if (outil) piece(outil, o); else { const k = CHOSES[+c.outil[1]], m = new T.Mesh(k.geometry, k.material); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; o.add(m) } }
    c.bouge = c.plus?.({ T, g, c, parts, PRES, matiere: chaud, serre: u => etat(c, u).q.j7, paume: u => { const { q, b } = etat(c, u); return m1.makeRotationZ(b[2] * rad).setPosition(b[0], b[1], 0).multiply(pose(q, TMP)[nomL.paume]) } })
    if (c.filtre) {      // the pieces that matter, alone: a list of what to draw for each material
      c.teints = C.filter(b => c.filtre.test(b.f) && c.teinte(b)); for (const L of LOTS) L.niv[nom] = [L.niv[0][0], new Int32Array(L.niv[0][1])]
      for (const b of C) if (!c.filtre.test(b.f)) b.lot.niv[nom][1][b.id] = 0
      if (c.onde) { const R = { chassis: .06, s2_1: .25, s3_1: .46, bras: .66, avant_bras: .82, poignet: .93, paume: 1 }, N = { j1: .15, j2: .35, j3: .56, j4: .74, j5: .88, j6: .97 }; for (const b of c.teints) b.loin = b.f === 'calculateur' ? 0 : R[LI[b.l].n] ?? N[LI[b.l].n.split('_')[1]]; c.fil = c.teints.filter((b, i, l) => b.loin === 0 || b.f.startsWith('cables_') && l.findIndex(x => x.loin === b.loin && x.f.startsWith('cables_')) === i).sort((a, b) => a.loin - b.loin) }
    }
    if (c.pieces) c.vol = envol()
    c.pret = true; return c
  }
  function envol() {      // every piece flat on the floor, as on the technical page of Nano (aplat, in nano.js), and in its place on the folded robot
    const PL = D.plat[0], F = D.faisceau, m4 = () => new M4(), SF = m4().makeTranslation(PL.s[0], PL.s[1], F.hi[1] + 3).multiply(m4().makeRotationZ(PL.s[2] ? Math.PI / 2 : 0)).multiply(m4().makeRotationX(-Math.PI / 2)).multiply(m4().makeTranslation(-(F.lo[0] + F.hi[0]) / 2, 0, -(F.lo[2] + F.hi[2]) / 2))
    const A = pose(REPOS, LI.map(m4)), B = pose(PLI, LI.map(m4)), sort = M => { const p = new V3(), q = new T.Quaternion(), s = new V3(); M.decompose(p, q, s); return { p, q, s } }
    const l = C.map((b, i) => { const p = PL.p[i], a = b.fil ? SF.clone().multiply(A[b.l]).multiply(b.loc) : m4().makeTranslation(p[0], p[1], b.e[2] / 2 + .5).multiply(m4().makeRotationZ(p[2] ? Math.PI / 2 : 0)).multiply(m4().copy(b.R).transpose()).multiply(m4().makeTranslation(-b.c.x, -b.c.y, -b.c.z)), z = B[b.l].clone().multiply(b.loc), h = b.c.clone().applyMatrix4(z).z; return { b, a: sort(a), z: sort(z), h } })
    const H = Math.max(...l.map(x => x.h)); l.forEach((x, i) => { x.d = .5 * clamp(x.h / H) * .8 + .1 * ((i * .618) % 1) }); return l      // from the base up
  }
  function demonte(c, u) {      // whole on the picture, then taken apart from the top down, until every piece lies on the floor
    const v = 1 - clamp(1.12 * u), q = new T.Quaternion(), p = new V3()
    for (const { b, a, z, d } of c.vol) { const e = adouci(clamp((v - d) / .5)); p.lerpVectors(a.p, z.p, e); p.z += 110 * Math.sin(Math.PI * e) * (1 - .5 * e); q.slerpQuaternions(a.q, z.q, e); m1.compose(p, q, un); b.lot.setMatrixAt(b.id, m1); b.M4.copy(m1) }
    const e = adouci(v); return { metal: mel(.2, .92, e), vue: { c: [20, 0, mel(0, 350, e)], az: mel(-90, -78, e), el: mel(60, 24, e), h: mel(1340, 1180, e) } }
  }

  /* ---------- one picture of a card ---------- */
  let l = 0, h = 0, d0 = 0, cadre = null      // cadre: the whole picture, in px, and where the part to draw is in it. d0: where the half that is drawn starts in that part
  function vise(v) {
    const d = v.h / 2 / Math.tan(12 * rad), A = v.az * rad, E = v.el * rad
    const [L, H, x, y] = cadre, o = x - (v.dx || 0) * L; cam.near = Math.max(60, d - 4500); cam.far = d + 9000; cam.position.set(v.c[0] + Math.cos(A) * Math.cos(E) * d, v.c[1] + Math.sin(A) * Math.cos(E) * d, v.c[2] + Math.sin(E) * d); cam.lookAt(...v.c); cam.updateMatrixWorld(); cam.setViewOffset(L, H, o + d0, y, l, h)
  }
  const colle = (x, L, H, k = L / l) => x.drawImage(toile, 0, toile.height - h, l, h, d0 * k, 0, l * k, H), feuille = (L, H) => Object.assign(document.createElement('canvas'), { width: L, height: H })
  // a measure over the picture: kept in c.traits, and drawn in the page if the card is there
  const trait = (c, dx) => (k, a, b, texte, o, ou) => {
    const [A, B] = [a, b].map(p => { v1.set(...p).project(cam); return [((v1.x + 1) / 2 * l + d0 + cadre[2]) / cadre[0] * c.t[0], ((1 - v1.y) / 2 * h + cadre[3]) / cadre[1] * c.t[1]] }), X = B[0] - A[0], Y = B[1] - A[1], D = Math.hypot(X, Y) || 1, n = [-Y / D * 13, X / D * 13], f = (p, s) => `${(p[0] + s * n[0]).toFixed(1)} ${(p[1] + s * n[1]).toFixed(1)}`, m = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], g = c.svg?.children[k]
    const t = c.traits[k] = { d: `M${f(A, 1)}L${f(A, -1)}M${f(A, 0)}L${f(B, 0)}M${f(B, 1)}L${f(B, -1)}`, x: (m[0] + (ou === 'g' ? -20 : ou === 'd' ? 20 : 0)).toFixed(1), y: m[1].toFixed(1), dy: ou === 'b' ? '1.5em' : '.35em', texte, o: +(D < 4 ? 0 : o).toFixed(3), ou }
    if (g) { g.style.opacity = t.o; const [p, e] = g.children; p.setAttribute('d', t.d); e.setAttribute('x', t.x); e.setAttribute('y', t.y); if (e.textContent !== texte) e.textContent = texte }
  }
  function dessine(c, u, x, L, H, fin = 1, part = [L, H, 0, 0]) {
    const k = Math.min(fin, toile.width / L, toile.height / H), pr = rendu.getPixelRatio(); h = Math.round(H * k); cadre = part.map(a => a * k); let vue = c.vue, b0 = [0, 0, 0]; const large = Math.round(L * k), moitie = c.autre ? clamp(Math.round(cadre[0] * .5 - cadre[2]), 1, large - 1) : 0; l = large; d0 = 0; c.traits ??= []
    K.cache(); c.g.visible = true; K.eclaire(0, 1)
    const tire = v => { vise(v); rendu.render(scene, cam) }, tout = () => { contact.voir(260, 0, .62, .2, K.sombre, true, true, true); rendu.setViewport(0, 0, l / pr, h / pr); rendu.setScissor(0, 0, l / pr, h / pr); rendu.setScissorTest(true); rendu.shadowMap.needsUpdate = true }
    x.clearRect(0, 0, L, H); x.imageSmoothingQuality = 'high'
    if (c.autre) {      // the two halves, one after the other: there is only one robot
      l = moitie; c.g.visible = false; const a = c.autre.tour(u), q = { ...PLI }; K.roule(q, 0, 0); for (const r of ['avant_gauche', 'arriere_gauche', 'avant_droite', 'arriere_droite']) q['tour_' + r] -= a * 324 / 48
      place(q, 0, 0, a); tout(); tire(c.autre.vue); c.cotes(u, 1, trait(c)); colle(x, L, H, L / large); c.g.visible = true; d0 = moitie; l = large - moitie
    }
    if (c.pieces) { const e = demonte(c, u); metal.metalness = e.metal; vue = e.vue }
    else {
      const e = etat(c, u), q = { ...e.q }; b0 = e.b; const [fait, cote] = depuis([0, 0, b0[2]], b0); K.roule(q, fait, 0, cote); place(q, ...b0)
      if (c.o) { tenu(c, e.g, LI[nomL.paume].BL, c.o.matrix, u); c.o.matrixWorldNeedsUpdate = true }
      if (c.charge) K.chargeur(0, true, 1, JAUGE(u), 1, fr(1.25 * u + .1))
    }
    const front = IMPULSION(u)      // onde: an impulse goes from the computer, 0, to the hand, 1
    c.bouge?.(u, cadre[1], b0, LI[nomL.paume].BL)
    if (c.filtre) for (const b of c.teints) { const f = c.onde ? Math.exp(-(((b.loin - front) / .1) ** 2)) : 0; b.lot.setColorAt(b.id, coul.set(OR).multiplyScalar((b.mat === 3 ? 1.5 : 2.4) * (1 + f))) }
    tout()
    tire(vue); c.cotes?.(u, 0, trait(c))
    if (c.filtre) {      // the whole robot, pale, then only the pieces that matter
      x.globalAlpha = .2; colle(x, L, H); x.globalAlpha = 1
      const halo = (p, r, f) => { p.project(cam); const X = (p.x + 1) / 2 * L, Y = (1 - p.y) / 2 * H, g = x.createRadialGradient(X, Y, 0, X, Y, H * r); g.addColorStop(0, `rgba(255,90,20,${.45 * f})`); g.addColorStop(.4, `rgba(255,90,20,${.15 * f})`); g.addColorStop(1, 'rgba(255,90,20,0)'); x.fillStyle = g; x.fillRect(0, 0, L, H) }
      if (c.lueur) { const b = c.teints.find(b => b.f === c.lueur); halo(v1.copy(b.c).applyMatrix4(b.M4), .2, .8 + .35 * Math.cos(TAU * u)) }
      if (c.onde && front > 0 && front < 1) { const k = c.fil, i = Math.max(1, k.findIndex(b => b.loin >= front)), a = k[i - 1], b = k[i]; halo(v1.copy(a.c).applyMatrix4(a.M4).lerp(v2.copy(b.c).applyMatrix4(b.M4), (front - a.loin) / (b.loin - a.loin || 1)), .13, 1.5 * Math.min(1, 6 * front, 6 * (1 - front))) }
      contact.cache(); for (const B of LOTS) K.dessine3(B, c.nom); tire(vue); colle(x, L, H); for (const B of LOTS) K.dessine3(B, 0); for (const b of c.teints) b.lot.setColorAt(b.id, coul.set(b.c0))
    } else colle(x, L, H, L / large)
    c.g.visible = false; metal.metalness = .92; rendu.setScissorTest(false); rendu.setViewport(0, 0, toile.width / pr, toile.height / pr)
  }
  for (const n in CARTES) CARTES[n].nom = n

  /* ---------- a card plays its scene once and stays at its end: under the mouse (lie, survol), or when the gallery says so (lance). ferme: its picture comes back ---------- */
  let actif = null, arret = false
  const api = { get joue() { return !!actif && !actif.calme && !arret }, CARTES, monte, dessine, feuille, angles, etat, tenu, pose, TMP }
  function mesure(c) {      // the card shows its picture as object-fit: cover does, and only that part is drawn
    const W = c.i.clientWidth, H = c.i.clientHeight, e = Math.max(W / c.t[0], H / c.t[1]), d = Math.min(2, devicePixelRatio, 2400 / W), [px, py] = getComputedStyle(c.photo).objectPosition.split(' ').map(a => parseFloat(a) / 100)
    c.L = Math.round(W * d); c.H = Math.round(H * d); c.part = [c.t[0] * e * d, c.t[1] * e * d, px * (c.t[0] * e - W) * d, py * (c.t[1] * e - H) * d]; if (c.im.width !== c.L || c.im.height !== c.H) { c.im.width = c.L; c.im.height = c.H }
  }
  function finit(c) { if (c.svg) c.svg.innerHTML = c.svg0; for (const e of [c.im, c.photo]) e.style.transition = 'opacity .35s'; c.i.classList.remove('vit'); c.montre = false; if (actif === c) actif = null; setTimeout(() => { if (!c.montre && actif !== c) c.im.width = c.im.height = 0 }, 500) }      // and its memory
  api.lance = async (nom, voulu = () => true) => {      // gives how long it takes
    const c = await monte(nom); if (!voulu()) return
    if (!c.im) { c.im = document.createElement('canvas'); c.x = c.im.getContext('2d'); c.photo.after(c.im) }
    c.temps = 0; c.calme = arret = false; mesure(c); actif = c; K.reveil(); return c.s || 3
  }
  api.pause = a => { if (arret !== a) { arret = a; K.reveil() } }
  api.ferme = nom => { const c = CARTES[nom]; if (c.montre || actif === c) finit(c) }
  api.lie = (li, nom, survol) => {
    const c = CARTES[nom]; c.photo = li.querySelector('img'); c.i = c.photo.closest('i'); c.svg = c.i.querySelector('.cotes'); c.svg0 = c.svg?.innerHTML; let dedans = false; if (!survol) return
    li.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch') { dedans = true; if (actif) finit(actif); api.lance(nom, () => dedans) } })
    li.addEventListener('pointerleave', () => { dedans = false; api.ferme(nom) }); if (li.matches(':hover')) { dedans = true; api.lance(nom, () => dedans) }      // the mouse was there before the scenes
  }
  api.taille = () => { for (const n in CARTES) if (CARTES[n].montre) { const c = CARTES[n]; mesure(c); dessine(c, c.u, c.x, c.L, c.H, 1, c.part) } K.reveil() }
  api.avance = dt => {
    const c = actif, de = c.de || 0; c.u = de + (1 - de) * (c.lin ? c.temps : sm(0, 1, c.temps)); dessine(c, c.u, c.x, c.L, c.H, 1, c.part); if (c.temps >= 1) c.calme = true
    c.temps = Math.min(1, c.temps + dt / (c.s || 3))
    if (!c.montre) { c.montre = true; for (const e of [c.im, c.photo]) e.style.transition = c.image ? 'opacity .35s' : ''; c.i.classList.add('vit') }
  }
  return api
}
