// One presents itself, by the scroll. Two robots: the O of « LINO » presents (P_), the second one comes in after it and does things (D_).
// Everything is a pure function of S, how far the page has come, in units of UNITE screens: scrolling back plays it backwards. Only the opening, the crowd and the waves of the charger follow the time.
// The gestures, the rooms and the measures are those of the cards of the home page (../cartes.js), the crowd is ../simulation.js: a change there shows here too.
import * as K from './moteur.js'
import cartes, { CARTES } from '../cartes.js'
import { camera as camVision } from '../vision.js'
const { T, $, $$, clamp, lerp, V3, M4, rad, doux, petit, sm, adouci, piste, bras, PLI, JOINTS, C, LI, LOTS, nomL, LOCG, CHOSES, pose, place, placeP, presente, contact, eclaire, rendu, scene, monde, cam, toile, sombre, souffle } = K
const EN = !!window.__EN, racine = document.documentElement, OR = '#ff5a14', part = (a, b, x) => adouci(clamp((x - a) / (b - a), 0, 1)), deg = Math.PI / 180

/* ---------- the acts, in their order: [name, the way that leads to it, how long it is] ---------- */
const UNITE = .62, A = {}, ORDRE = [['mot', 0, .3], ['salut', 1, 1.7], ['compact', .8, 2], ['haut', .9, 2.8], ['loin', .9, 1.5], ['dessous', .9, 1.6], ['partout', .8, 1.9],
  ['jouets', .9, 1.4], ['tables', .8, 1.4], ['lave_vaisselle', .8, 1.5], ['linge', .9, 1.5], ['essais', .9, 1.9], ['foule', .3, 4.4], ['vision', .15, 3.4], ['reseau', .7, 1.9], ['pieces', .9, 1.9], ['charge', .3, 1.7], ['fin', 1.1, .9]]
{ let s = 0; for (const [n, d, l] of ORDRE) { A[n] = { n, a: s += d, b: s += l } } }
const FIN = A.fin.b, dans = (n, S) => clamp((S - A[n].a) / (A[n].b - A[n].a), 0, 1), USAGES = ['jouets', 'tables', 'lave_vaisselle', 'linge']

/* ---------- the word: LINO, in mm. Its O is the robot. The L, the I and the N are those of the logo (its own outline, the same as in index.html), at the size where its O is the ring of the robot, and as far apart.
   With ?logo=clair the letters are off-white, as in the film of the home page. With ?logo=one (ROND) they are too, and the word is the one of the home page: round, the i and the n standing on the long foot of the L ---------- */
const ROND = document.documentElement.classList.contains('rond'), EP = 96, RG = { cz: 462, R: 309 }, MM = 2 * RG.R / 83.67, matL = new T.MeshStandardMaterial({ color: document.documentElement.classList.contains('clair') ? '#f3f2ef' : '#2a2a2c', roughness: .5, clippingPlanes: [new T.Plane(new V3(0, 0, 1), 0)], clipShadows: true }), GAUCHE = ROND ? -1425 : (9.02 - 323.54) * MM, CHOC = ROND ? -88 : (237.53 - 323.54) * MM + RG.R      // where the L starts, from the middle of its O; where the robot is when its ring touches the N (ROND: when its base touches the foot of the L)
const LETTRES = (() => {
  const L = 'M9.02 84H58.41V73.28H21.49V2.52H9.02Z', I = 'M118.82 2.52H106.35V84H118.82Z', N = 'M170.87 84H183.5V40.52C183.5 36.31 183.06 27.89 182.57 17.66C188.48 28.6 191.59 34.23 195.59 40.63L223.09 84H237.53V2.52H224.9V48.89C224.9 53.59 225.12 61.2 225.72 69.07C222.11 61.25 218.45 55.07 215.93 51.02L185.25 2.52H170.87Z'
  const forme = (d, x0) => { const s = new T.Shape(), X = x => (x - x0) * MM, Y = y => (84 - y) * MM; let x = 0, y = 0; for (const [, c, n] of d.matchAll(/([MHVLC])([^A-Z]+)/g)) { const v = n.trim().split(/[ ,]+/).map(Number); if (c === 'H') x = v[0]; else if (c === 'V') y = v[0]; else [x, y] = v.slice(-2); if (c === 'M') s.moveTo(X(x), Y(y)); else if (c === 'C') s.bezierCurveTo(X(v[0]), Y(v[1]), X(v[2]), Y(v[3]), X(x), Y(y)); else s.lineTo(X(x), Y(y)) } s.closePath(); return s }
  const geo = s => { const g = new T.ExtrudeGeometry(s, { depth: 88, bevelEnabled: true, bevelThickness: 12, bevelSize: 10, bevelOffset: -10, bevelSegments: 3, curveSegments: 16 }); g.translate(0, 0, -44); g.rotateX(Math.PI / 2); return g }
  const trait = f => { const s = new T.Shape(); f(s); return s }, boite = (x0, x1, y0, y1) => trait(s => { s.moveTo(x0, y0); s.lineTo(x1, y0); s.lineTo(x1, y1); s.lineTo(x0, y1); s.lineTo(x0, y0) })
  const n = h => trait(s => { const l = 540, Ro = l / 2, Ri = Ro - EP, c = h - Ro; s.moveTo(0, 0); s.lineTo(EP, 0); s.lineTo(EP, c); s.absarc(Ro, c, Ri, Math.PI, 0, true); s.lineTo(l - EP, 0); s.lineTo(l, 0); s.lineTo(l, c); s.absarc(Ro, c, Ro, 0, Math.PI - Math.acos((Ro - EP) / Ro), false); s.lineTo(EP, h); s.lineTo(0, h); s.lineTo(0, 0) })
  const l = () => trait(s => { s.moveTo(0, 0); s.lineTo(1012, 0); s.lineTo(1012, EP); s.lineTo(EP, EP); s.lineTo(EP, 770); s.lineTo(0, 770); s.lineTo(0, 0) })
  const mot = ROND ? [[l(), -1425, 1], [[boite(0, EP, 0, 439), boite(0, EP, 511, 607)], -1189, 164], [n(607), -953, 164]] : [[L, 9.02], [I, 106.35], [N, 170.87]].map(([d, x0]) => [forme(d, x0), (x0 - 323.54) * MM, RG.cz - RG.R + 1.09 * MM])
  return mot.map(([s, x, z]) => { const m = new T.Mesh(geo(s), matL); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; monde.add(m); return { m, x, z } })
})()

/* ---------- the scenes of the home page ---------- */
const file = []; let sale = true, simu = null, depart = { x: 0, y: 0, q: null }, vues = {}
const amorce = f => new Promise(r => { file.push(() => { f(); r() }); reveil() })
const cache = () => { for (const l of LETTRES) l.m.visible = false; for (const n in SCENES) if (SCENES[n].c) { SCENES[n].c.g.visible = false; if (SCENES[n].c.o) SCENES[n].c.o.visible = false } trace.visible = essais.g.visible = false; for (const o of CHOSES) o.visible = false; K.eteint() }
const charge = K.installe().catch(() => {}), brut = K.lireGzip
const commun = { ...K, rendu, monde, reveil: () => reveil(), PRES: [], REL: [], POSEE: new T.Quaternion().setFromEuler(new T.Euler(.35, .3, 0)), amorce, cache, installe: charge, reste: () => 1, brut, lire: u => brut(u).then(K.lirePieces) }
const V = cartes(commun), SCENES = {}      // the rooms, once they are there
const MUET = { clearRect() {}, drawImage() {} }      // cartes.js and simulation.js copy what they draw onto a card: here the picture is already where it must be
V.forme(CARTES.hauteur, false)

/* ---------- the states of a robot: the angles, where it is, where it looks ---------- */
const etat = (nom, u) => { const e = V.etat(CARTES[nom], u); return { q: e.q, b: e.b, g: e.g } }
// from one state to the next. When the S has to turn over it goes through the folded pose, the arm first, or it would come down through the base (../source/README.md). Folded, J2 leads the arm out of the ring, and comes back last
function mele(E, F, v) {
  const q = {}, plie = F.q.j1 > 90, avant = E.q.j1 > 90
  if (plie === avant) { const d = plie && Math.abs(E.q.j3 - PLI.j3) + Math.abs(E.q.j4 - PLI.j4) < 1, r = plie && Math.abs(F.q.j3 - PLI.j3) + Math.abs(F.q.j4 - PLI.j4) < 1; for (const j of JOINTS) q[j] = lerp(E.q[j], F.q[j], j === 'j2' ? part(r ? .3 : 0, d ? .7 : 1, v) : part(d ? .25 : 0, r ? .75 : 1, v)) }
  else {
    const [X, Y, w] = plie ? [E, F, v] : [F, E, 1 - v]      // always told as a fold
    for (const j of JOINTS) q[j] = lerp(lerp(X.q[j], PLI[j], j === 'j1' ? part(0, .66, w) : part(0, .44, w)), Y.q[j], j === 'j1' ? part(0, .66, w) : j === 'j2' ? part(.6, .88, w) : part(.68, 1, w))
  }
  const c = part(0, 1, v), [a, b] = [E.b, F.b], d = ((b[2] - a[2]) % 360 + 540) % 360 - 180; return { q, b: [lerp(a[0], b[0], c), lerp(a[1], b[1], c), a[2] + d * c] }
}
// a robot goes through its states: [from, to, what it is then]. In between it is on its way
const suite = l => S => { let i = 0; while (i < l.length - 1 && S >= l[i + 1][0]) i++; const [a, b, f] = l[i]; if (S <= b || i === l.length - 1) return f(clamp((S - a) / (b - a || 1), 0, 1)); const [c, , g] = l[i + 1]; return mele(f(1), g(0), (S - b) / (c - b)) }
const fixe = (q, b) => () => ({ q, b })

/* ---------- the camera: what it looks at, from where, the height of the picture in mm, and how far to the right and down of the middle, in shares of the picture. l: a wide window, p: an upright one, where w is how many mm must fit in the width ---------- */
const MILIEU = (GAUCHE + 325) / 2, v1 = new V3(), camS = cam.clone(); let W = 1, H = 1, portrait = false, loin1 = 3000, loin2 = 3000
function cadres() {
  const f = W / H, F = Math.min(f, .55), axes = $('#axes'), large = Math.max(1, 1.5 / f), v = (l, p) => { const o = portrait ? { ...l, dx: 0, dy: .11, ...p, h: Math.max((p?.w || 1500) / F, p?.h || 0) } : { dx: .17, dy: .03, ...l, h: l.h * large }; return { dx: 0, dy: 0, ...o } }
  CARTES.hauteur.large.loin = portrait ? -480 : -900; V.forme(CARTES.hauteur, false)
  // the word, in the middle. The same sizes are in presentation.css, for the letters of the loader (#attente)
  const mot = { c: [MILIEU, 0, 386], az: -90, el: 3, h: Math.max((325 - GAUCHE) / (portrait ? .86 : .62) / f, 2400), dx: 0, dy: portrait ? -.03 : -.02 }
  const R = [depart.x, depart.y], de = ([x, y, z]) => [x + R[0], y + R[1], z]
  vues = {
    mot, salut0: v({ c: [-450, 0, 760], az: -86, el: 6, h: 2650, dx: .17, dy: .11 }, { c: [-520, 0, 700], w: 2350, dx: .2, dy: .12 }), salut: v({ c: [-450, 0, 760], az: -86, el: 6, h: 2650, dx: 0, dy: .11 }, { c: [-520, 0, 700], w: 2350, dy: .12 }),
    compact: v({ c: [0, 0, 600], az: -90, el: 9, h: 2150 }, { c: [0, 0, 640], w: 1700, dx: .03 }),
    haut0: v({ c: [-200, -100, 640], az: -82, el: 12, h: 2150 }, { c: [-250, -100, 640], w: 1650 }), haut1: v({ c: [120, 0, 900], az: -76, el: 9, h: 2500, }, { c: [120, 0, 900], w: 1550, dx: -.05, dy: .07 }),
    loin: v({ c: [455, 60, 640], az: -118, el: 15, h: 2250, dy: -.01 }, { c: [455, 60, 640], w: 1950, dx: -.03 }), dessous: v({ c: [-40, 150, 470], az: -108, el: 9, h: 2250, dx: .13 }, { c: [-40, 150, 430], w: 1800 }),
    partout: v({ c: [250, -160, 150], az: -70, el: 36, h: 2900 }, { c: [250, -160, 150], w: 2000 }),
    jouets: v({ c: [200, -150, 480], az: -80, el: 20, h: 2250 }, { c: [120, -150, 400], w: 1900, dx: .06 }), tables: v({ c: [400, 0, 680], az: -76, el: 18, h: 2400, dx: .12, dy: .05 }, { c: [420, 0, 700], w: 1750, dx: .02 }),
    lave_vaisselle: v({ c: [40, 330, 590], az: -66, el: 28, h: 2500, dx: .19 }, { c: [40, 330, 590], w: 1750 }), linge: v({ c: [70, 420, 470], az: -66, el: 22, h: 2350 }, { c: [70, 420, 470], w: 1650 }),
    essais: v({ c: de([120, -200, 420]), az: -80, el: 17, h: 2100 }, { c: de([120, -200, 420]), w: 1850, dx: .1 }), foule: debutFoule(),
    reseau0: v({ c: [130, 0, 650], az: -52, el: 13, h: 1900 }, { c: [130, 0, 650], w: 1250 }), reseau1: v({ c: [170, 0, 670], az: -80, el: 8, h: 1700 }, { c: [170, 0, 660], w: 1200 }),
    pieces0: v({ c: [0, 0, 420], az: -78, el: 22, h: 1950 }, { c: [0, 0, 420], w: 1300 }), pieces1: v({ c: [20, 0, 0], az: -90, el: 58, h: 2560, dx: 0, dy: .13 }, { c: [20, 0, 0], az: 0, el: 64, w: 1700, h: 4700, dy: .1 }),
    charge: v({ c: [780, 0, 330], az: -74, el: 19, h: 2150 }, { c: [860, 0, 330], w: 1900, dx: .12 }),
  }
  if (!portrait) for (const n of ['haut0', 'haut1', 'loin', 'dessous']) vues[n].dy += Math.min(0, (axes.offsetTop - 24) / H - .907)      // a low window: up, clear of the angles written at the bottom
  const t = [[-1, 'mot'], [A.mot.b, 'mot'], [A.salut.a - .1, 'salut0'], [lerp(A.salut.a, A.salut.b, .26), 'salut0'], [lerp(A.salut.a, A.salut.b, .52), 'salut'], [A.salut.b, 'salut'], [A.compact.a - .15, 'compact'], [A.compact.b, 'compact'], [A.haut.a - .1, 'haut0'], [lerp(A.haut.a, A.haut.b, .3), 'haut0'], [lerp(A.haut.a, A.haut.b, .72), 'haut1'], [A.haut.b, 'haut1'],
    ...['loin', 'dessous', 'partout', ...USAGES, 'essais'].flatMap(n => [[A[n].a - .15, n], [A[n].b, n]]), [A.foule.a, 'foule'], [A.vision.a, 'foule'], [A.vision.b + .24, 'foule'], [A.vision.b + .27, 'reseau0'], [lerp(A.reseau.a, A.reseau.b, .1), 'reseau0'], [lerp(A.reseau.a, A.reseau.b, .85), 'reseau1'], [A.reseau.b, 'reseau1'],
    [A.pieces.a - .1, 'pieces0'], [lerp(A.pieces.a, A.pieces.b, .08), 'pieces0'], [lerp(A.pieces.a, A.pieces.b, .5), 'pieces1'], [lerp(A.pieces.a, A.pieces.b, .72), 'pieces1'], [A.pieces.b, 'pieces0'], [A.charge.a + .5, 'charge'], [A.charge.b, 'charge'], [A.fin.a - .1, 'mot'], [FIN, 'mot']]
  const L = v => [...v.c, v.az, v.el, Math.log(v.h), v.dx, v.dy]; RAIL = L(mot).map((_, i) => piste(...t.map(([s, n]) => [s, L(vues[n])[i]]))); loin1 = MILIEU + mot.h * f / 2 + 900; loin2 = vues.salut.c[0] + vues.salut.h * f * .72 + 900; peuple()      // loin1, loin2: out of the picture, on its right, when it shows the word and when the second robot comes in
}
let RAIL = []
const vue = S => { const [x, y, z, az, el, h, dx, dy] = RAIL.map(f => f(S)); return { c: [x, y, z], az, el, h: Math.exp(h), dx, dy } }
function vise(v, k = cam) {
  const d = v.h / 2 / Math.tan((v.f || 12) * rad), a = v.az * rad, e = v.el * rad; k.fov = 2 * (v.f || 12); k.aspect = W / H; k.near = Math.max(60, d - 5000); k.far = d + 9000
  k.position.set(v.c[0] + Math.cos(a) * Math.cos(e) * d, v.c[1] + Math.sin(a) * Math.cos(e) * d, v.c[2] + Math.sin(e) * d); k.lookAt(...v.c); k.setViewOffset(W, H, -v.dx * W, -v.dy * H, W, H); k.updateMatrixWorld()
}
// where the crowd starts from, as simulation.js sees it: One alone, seen by its own camera
function debutFoule() {
  const d = clamp((1 - W / H) / .5, 0, 1), h = 1480 * lerp(1, 1.75, d), o = simu?.cam.view; return { c: [90 + depart.x, -60, 400], az: -80 - 4 * d, el: 13, h, dx: .1 * (1 - d), dy: o ? -o.offsetY / o.fullHeight : .12 }
}

/* ---------- who does what, act by act ---------- */
let D_ = () => ({ q: PLI, b: [0, 0, 0] }), P_ = D_
const FUTE = { j1: 0, j3: 30, j4: -92, j5: 74, j6: 0, j7: 60 }      // open, at rest
function peuple() {
  const u = (n, x) => lerp(A[n].a, A[n].b, x), acte = (n, f) => [A[n].a, A[n].b, f], scene_ = n => u => etat(n, u), zero = [0, 0, 0]
  // the one who does things
  const roule = u => { const e = (a, b) => part(a, b, u); return [700 * e(0, .24) - 700 * e(.78, 1), -560 * e(.25, .5) + 560 * e(.78, 1), 360 * e(.51, .77)] }
  const bas = (r, z, f, k) => ({ j1: 180, j2: 0, ...bras({ r, z, f, haut: false, j6: 0 }), j6: 0, j7: 30, ...k })      // folded, the arm out, on the visitor's side
  D_ = suite([[-9, u('salut', .26), fixe(PLI, [loin2, 0, 0])], [u('salut', .56), u('salut', .6), fixe(PLI, zero)], [u('salut', .7), u('salut', .82), fixe(bas(470, 900, -74, { j2: -58, j7: 84 }), zero)], acte('compact', scene_('dimensions')), acte('haut', scene_('hauteur')), acte('loin', scene_('portee')), acte('dessous', scene_('canape')),
    acte('partout', u => ({ q: PLI, b: roule(u) })), ...USAGES.map(n => acte(n, scene_(n))), acte('essais', u => { const e = etat('jouets', tente(u)); return { ...e, q: u === 1 && depart.q || e.q, b: [depart.x, depart.y, 0] } }), [A.foule.a, A.foule.b, fixe(depart.q || PLI, [depart.x, depart.y, 0])],
    acte('vision', scene_('vision')), acte('reseau', u => etat('reseau', fil(u))), acte('pieces', fixe(PLI, zero)), acte('charge', u => ({ q: PLI, b: [900 * part(0, .42, u), 0, 0] })), [A.fin.a - .2, FIN + 9, fixe(PLI, [loin1 + 600, 0, 0])]])
  // the one who presents: at the left of the picture, folded, its arm out. It turns its hand to the words when they come, then to the other one
  const coin = (n, fx, fy, tourne = -28, pres = 250) => {      // the point of the floor seen there in the picture, no further than 2.4 m from what is looked at, no nearer than pres
    const v = vues[n]; vise(v, camS); v1.set(fx * 2 - 1, 1 - fy * 2, .5).unproject(camS).sub(camS.position).normalize(); const d = -camS.position.z / Math.min(-.02, v1.z), a = v.az * rad; let x = camS.position.x + v1.x * d - v.c[0], y = camS.position.y + v1.y * d - v.c[1]
    const prof = clamp(-x * Math.cos(a) - y * Math.sin(a), -pres, 2400), l = (fx - .5 - v.dx) * v.h * W / H * (1 + prof / (v.h / 2 / Math.tan(12 * rad))); return [v.c[0] - Math.sin(a) * l - Math.cos(a) * prof, v.c[1] + Math.cos(a) * l - Math.sin(a) * prof, v.az + 90 + tourne]
  }
  const MOTS = bas(480, 760, -66, { j2: -58, j7: 84 }), LUI = bas(830, 640, -14, { j2: -34, j7: 80 }), ECOUTE = bas(520, 520, 4, { j2: -56, j7: 40 })
  const fx = portrait ? .17 : .16, fy = portrait ? .64 : .9, l = [[-9, A.mot.b, fixe(PLI, zero)]], bonjour = portrait ? coin('salut', .29, .86) : coin('salut', .3, .88)
  l.push([A.salut.a - .15, u('salut', .36), u => { const w = 2 * Math.PI * 2.2 * u, e = sm(0, .12, u) * (1 - sm(.86, 1, u)); return { q: { ...FUTE, j1: 7, j2: 16, j3: 40, j4: -116 + 9 * e * Math.sin(w), j5: -6 + 27 * e * Math.sin(w - .7), j7: 88 }, b: [bonjour[0], bonjour[1], bonjour[2] - 25] } }], [u('salut', .55), u('salut', .95), fixe({ ...FUTE, j2: -14, j3: 34, j4: -46, j5: 10, j7: 84 }, bonjour)])
  for (const n of ['compact', 'haut0', 'haut1', 'loin', 'dessous', 'partout', ...USAGES]) {
    const h = n.startsWith('haut'), acte = h ? 'haut' : n, [a, b] = n === 'haut0' ? [0, .34] : n === 'haut1' ? [.6, 1] : [0, 1], c = coin(n, portrait && !LARGES.has(n) ? -.7 : fx, BAS.has(n) ? .93 : fy, -28, BAS.has(n) ? 800 : 250)      // upright, there is only room for both when the other one is folded
    const s = x => lerp(u(acte, a), u(acte, b), x); l.push([s(0) - .15, s(.12), fixe(MOTS, c)], [s(.12) + .3, Math.max(s(1), s(.12) + .4), fixe(n === 'compact' || n === 'partout' ? ECOUTE : LUI, c)])
  }
  const sort = (n, d) => coin(n, d, .8)
  l.push([A.essais.a - .1, u('essais', .55), fixe(MOTS, portrait ? coin('essais', fx, fy) : coin('essais', fx, .97, -28, 800))], [u('essais', .95), A.reseau.b + .1, fixe(PLI, sort('essais', -.5))])
  const pc = portrait ? coin('charge', -.7, .8) : coin('pieces1', .87, .32, -150), cc = coin('charge', fx, fy); l.push([A.reseau.b + .11, A.reseau.b + .12, fixe(PLI, sort('pieces0', 1.5))], [A.pieces.a, u('pieces', .12), fixe(MOTS, pc)], [u('pieces', .3), portrait ? A.charge.a : u('pieces', .75), fixe(ECOUTE, pc)], [A.charge.a + (portrait ? .5 : .35), u('charge', .35), fixe(LUI, cc)], [u('charge', .6), A.charge.b, fixe(MOTS, cc)], [A.fin.a, FIN + 9, fixe(PLI, zero)])
  P_ = suite(l)
}
const LARGES = new Set(['partout', 'jouets']), BAS = { has: n => !portrait && (n === 'dessous' || n === 'partout' || USAGES.includes(n)) }      // BAS: nearer and lower in the picture, under words that take more room
const tente = u => u < .52 ? part(.04, .5, u) : 1 - part(.56, .98, u), fil = u => u < .8 ? u / .8 : 1 - part(.8, 1, u)      // the gesture is tried there and back; the glass comes, then goes

/* ---------- the way One rolls, drawn on the floor ---------- */
const trace = (() => {
  const n = 300, p = new Float32Array(n * 6), ix = [], f = K.T, g = new T.BufferGeometry(), m = new T.Mesh(g, new T.MeshBasicMaterial({ color: OR, transparent: true, depthWrite: false, toneMapped: false, side: T.DoubleSide, forceSinglePass: true })); g.setAttribute('position', new T.BufferAttribute(p, 3)); for (let i = 0; i < n - 1; i++) ix.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2); g.setIndex(ix)
  m.frustumCulled = false; m.layers.set(1); m.renderOrder = 2; m.visible = false; monde.add(m)
  m.trace = (f, u) => { let ax = 1, ay = 0; for (let i = 0; i < n; i++) { const [x, y] = f(i / (n - 1)), [X, Y] = f(Math.min(1, (i + 1) / (n - 1))), d = Math.hypot(X - x, Y - y); if (d > .5) { ax = (X - x) / d; ay = (Y - y) / d } p.set([x - ay * 8, y + ax * 8, 4, x + ay * 8, y - ax * 8, 4], i * 6) } g.attributes.position.needsUpdate = true; m.fait = true }
  m.va = u => { g.setDrawRange(0, 6 * Math.round(u * (n - 1))) }; return m
})()

/* ---------- the tries: the way of the hand, wide of the mark at first, then closer and closer, and the right one at the end ---------- */
const essais = (() => {
  const g = new T.Group(); g.visible = false; monde.add(g); let u = null, fin = null; const ESSAIS = petit ? 70 : 110, PAS = 56, al = i => { const x = Math.sin(i * 91.17 + 3.3) * 43758.5453; return x - Math.floor(x) }
  const prepare = () => {
    const M = LI.map(() => new M4()), ch = Array.from({ length: PAS + 1 }, (_, i) => LOCG.clone().applyMatrix4(pose(etat('jouets', .15 + .66 * i / PAS).q, M)[nomL.paume])), p = [], n = []
    for (let i = 0; i < ESSAIS; i++) {
      const k = 330 * (1 - i / ESSAIS) ** 1.5 + 12, w = [0, 1, 2].map(j => [al(i * 7 + j) * 6.28, .7 + 1.3 * al(i * 5 + j + .4), (al(i * 3 + j + .2) - .5) * 1.4]), but = i % 3 ? 1 : .45 + .5 * al(i + .7)      // some of them stop on the way
      const pt = t => { const [a, b] = [Math.min(PAS, Math.floor(t * PAS)), t * PAS % 1], q = ch[a].clone().lerp(ch[Math.min(PAS, a + 1)], b), e = Math.sin(Math.min(1, t * 1.25) * Math.PI / 2); return [q.x, q.y, q.z].map((v, j) => Math.max(j === 2 ? 14 : -1e9, v + k * e * (w[j][2] + .55 * Math.sin(w[j][0] + t * 5 * w[j][1]) - .55 * Math.sin(w[j][0])))) }
      for (let j = 0; j < PAS * but; j++) { p.push(...pt(j / PAS), ...pt((j + 1) / PAS)); n.push(i, j / PAS, i, (j + 1) / PAS) }
    }
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(new Float32Array(p), 3)); G.setAttribute('no', new T.BufferAttribute(new Float32Array(n), 2)); u = { n: { value: 0 }, o: { value: 1 } }
    const m = new T.LineSegments(G, new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, toneMapped: false, vertexShader: `attribute vec2 no; uniform float n, o; varying vec4 c; void main() { float d = n - no.x, vu = step(no.y, d * .5), neuf = exp(-max(d - 2., 0.) * .35); c = vec4(mix(vec3(.5, .53, .6), vec3(1., .3, .06), max(neuf, .8 * smoothstep(${(ESSAIS * .75).toFixed(1)}, ${ESSAIS}., no.x))), vu * o * mix(.36, .95, neuf)); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`, fragmentShader: 'varying vec4 c; void main() { if (c.a < .01) discard; gl_FragColor = c; }' })); m.frustumCulled = false; m.layers.set(1); m.renderOrder = 6; g.add(m)
    fin = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(ch), 160, 5.5, 8), new T.MeshBasicMaterial({ color: OR, transparent: true, toneMapped: false })); fin.frustumCulled = false; fin.layers.set(1); fin.renderOrder = 7; g.add(fin)
  }
  return { g, va(x, o) { if (!u) prepare(); g.visible = o > .005; g.position.set(depart.x, depart.y, 0); u.n.value = (ESSAIS + 3) * clamp(x / .8, 0, 1); u.o.value = o; const f = part(.72, .95, x); fin.visible = f > 0; fin.material.opacity = o; fin.geometry.setDrawRange(0, 48 * Math.round(160 * f)) } }
})()

/* ---------- the measures and the marks, over the picture ---------- */
const COTES = $('#cotes'), REPERES = $('#reperes'), aPlan = p => { v1.set(...p).project(cam); return [(v1.x + 1) / 2 * W, (1 - v1.y) / 2 * H] }; let voile = 1
const f1 = x => x.toFixed(1), ecrit = (g, o, d, x, y, ou, texte) => { o = Math.round(o * 100) / 100; if (g.o !== o) g.style.opacity = g.o = o; if (!o) return; g.children[0].setAttribute('d', d); const e = g.children[1]; e.setAttribute('x', f1(x)); e.setAttribute('y', f1(y)); e.setAttribute('dy', ou === 'b' ? '1.35em' : '.35em'); e.setAttribute('text-anchor', { g: 'end', d: 'start', b: 'middle' }[ou]); if (e.textContent !== texte) e.textContent = texte }
const trait = (k, a, b, texte, o, ou) => { const [p, q] = [aPlan(a), aPlan(b)], X = q[0] - p[0], Y = q[1] - p[1], D = Math.hypot(X, Y) || 1, n = [-Y / D * 7, X / D * 7], f = (p, s) => `${f1(p[0] + s * n[0])} ${f1(p[1] + s * n[1])}`; ecrit(COTES.children[k], D < 3 ? 0 : o * voile, `M${f(p, 1)}L${f(p, -1)}M${f(p, 0)}L${f(q, 0)}M${f(q, 1)}L${f(q, -1)}`, (p[0] + q[0]) / 2 + (ou === 'g' ? -14 : ou === 'd' ? 14 : 0), (p[1] + q[1]) / 2 + (ou === 'b' ? .4 * Math.abs(Y) * clamp(1.45 - Math.abs(X) / 120, 0, 1) : 0), ou, texte) }
const plusRien = () => { for (const g of COTES.children) if (g.o !== 0) g.style.opacity = g.o = 0 }

/* ---------- the words: data-acte, data-de and data-a say when, in shares of an act (under 0 and over 1: on the way to it and from it) ---------- */
const MOTS = $$('[data-acte]').map(e => { const [n, m = n] = e.dataset.acte.split(' '), s = (n, x) => A[n].a + (A[n].b - A[n].a) * x; return { e, a: s(n, +e.dataset.de), b: e.dataset.a === undefined ? 1e9 : s(m, +e.dataset.a), o: -1 } })
const format = new Intl.NumberFormat(EN ? 'en-US' : 'fr-FR'), COMPTES = $$('[data-compte]').map(e => { const [n, a, b, but, dec = 0] = e.dataset.compte.split(' '); return { e, n, a: +a, b: +b, but: +but, dec: +dec } }), axes = $$('#axes li').map(e => [$('b', e), $('i', e)]), BORNES = [[0, 180], [-180, 180], [-100, 120], [-140, 0], [-110, 110], [-100, 100], [0, 90]]
const liste = $$('#usages li'); let nuit = -1
function parle(S, q) {
  for (const m of MOTS) { const i = sm(m.a, m.a + .22, S), s = sm(m.b - .22, m.b, S), o = Math.round(i * (1 - s) * 1000) / 1000; if (o === m.o) continue; m.o = o; m.e.style.opacity = o; m.e.style.visibility = o ? 'visible' : 'hidden'; m.e.style.transform = `translate3d(0,${((1 - i) * 36 - s * 26).toFixed(1)}px,0)` }
  for (const c of COMPTES) { const v = c.but * part(c.a, c.b, dans(c.n, S)), t = c.dec ? v.toFixed(c.dec).replace('.', EN ? '.' : ',') : format.format(Math.round(v)); if (c.t !== t) c.e.textContent = c.t = t }
  USAGES.forEach((n, i) => { const e = liste[i], la = S > A[n].a - .45 && S < (i < 3 ? A[USAGES[i + 1]].a - .45 : A[n].b + 1), fait = S > lerp(A[n].a, A[n].b, .86); if (e.la !== la) e.classList.toggle('la', e.la = la); if (e.fait !== fait) e.classList.toggle('fait', e.fait = fait) })
  if (S > A.haut.a - .6 && S < A.jouets.a) JOINTS.forEach((j, i) => { const v = Math.round(q[j]) || 0, [a, b] = BORNES[i], [t, l] = axes[i]; if (t.v === v) return; t.v = v; t.textContent = v + '°'; l.style.transform = `scaleX(${clamp((v - a) / (b - a), .01, 1).toFixed(3)})` })
  const s = $$('.sens li'), u = dans('vision', S); s.forEach((e, i) => { const la = u > [.04, .16, .5][i]; if (e.la !== la) e.classList.toggle('la', e.la = la) })
}
// the light goes out for what One sees: a veil over the picture hides the change, the studio is dark under it
const VOILE = $('#voile'), NUIT = $('#nuit'), BLANC = $('#blanc'); const met = (e, o) => { o = Math.round(o * 1000) / 1000; if (e.o !== o) { e.style.opacity = e.o = o; e.style.visibility = o ? 'visible' : 'hidden' } }
function eclairage(S) {
  const { a, b } = A.vision, f = A.foule; met(VOILE, Math.max(sm(f.b - .3, f.b, S) * (1 - sm(a, a + .5, S)), sm(b, b + .2, S) * (1 - sm(b + .28, b + .7, S)))); const n = S > f.b && S < b + .24; met(NUIT, +n); met(BLANC, sm(f.a, f.a + .4, S) * +(S < f.b + .1))
  const sombre = S > f.b - .15 && S < b + .24; if (sombre !== nuit) racine.classList.toggle('sombre', nuit = sombre)
}

// (200 and 204: three.js's ZeroFactor and SrcAlphaFactor, which ../vendor/three.js leaves out)
// for what One sees the room fills the picture: it stops short of the words. z: how far they go, in px, to the right (a wide window) or down (an upright one)
const zone = (() => {
  const s = new T.Scene(), k = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), u = { z: { value: new T.Vector3() } }, m = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, blending: T.CustomBlending, blendSrc: 200, blendDst: 204, vertexShader: 'varying vec2 p; void main() { p = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'varying vec2 p; uniform vec3 z; void main() { gl_FragColor = vec4(0., 0., 0., smoothstep(z.x, z.y, z.z > .5 ? 1. - p.y : p.x)); }' })); m.frustumCulled = false; s.add(m)
  return { mesure() { const e = $('.sens'), l = [...e.querySelectorAll('h2, li')].map(x => { const r = document.createRange(); r.selectNodeContents(x); return r.getBoundingClientRect() }), a = portrait ? (e.offsetTop + e.offsetHeight + 31) / H : (Math.max(...l.map(r => r.right)) + 28) / W, b = a + (portrait ? .1 : .13); u.z.value.set(a, b, +portrait); REPERES.style.maskImage = `linear-gradient(${portrait ? 180 : 90}deg, transparent ${(a * 100).toFixed(1)}%, #000 ${(b * 100).toFixed(1)}%)` },
    efface() { rendu.autoClear = false; rendu.render(s, k); rendu.autoClear = true } }
})()

/* ---------- one picture ---------- */
let t0 = 0, ouvert = 0, onde = 0; const OUVERTURE = 5.3      // seconds of the opening
const CLE = { haut: 'hauteur', compact: 'dimensions', loin: 'portee', dessous: 'canape' }, m1 = new M4(), un = new V3(1, 1, 1), vq = new T.Quaternion(), vp = new V3()
function roues(q, [x, y, cap]) { const c = Math.cos(cap * rad), s = Math.sin(cap * rad); K.roule(q, x * c + y * s, 0, y * c - x * s); for (const r of ['avant_gauche', 'arriere_gauche', 'avant_droite', 'arriere_droite']) q['tour_' + r] -= cap * 324 / 48 }
function salle(S) {      // the rooms come up through the floor and go down again, the thing in the hand comes and goes; laid down, it goes with the room
  for (const n in SCENES) {
    const { c, a, b, h, sansSalle } = SCENES[n]; if (!c) continue
    const e = part(a - .5, a - .05, S) * (1 - part(b + .05, b + .45, S)), u = n === 'essais' ? dans(n, S) : clamp((S - a) / (b - a), 0, 1), x = n === 'essais' ? tente(u) : u; if (e <= 0) continue
    c.g.visible = e > 0 && !sansSalle; if (c.o) c.o.visible = e > .01; c.g.position.z = -h * (1 - e)
    const g = V.etat(c, x).g, main = LI[nomL.paume].BL; if (c.o) { V.tenu(c, g || {}, main, c.o.matrix, x); if (n === 'essais') { c.o.matrix.elements[12] += g.objet ? depart.x : 0; c.o.matrix.elements[13] += g.objet ? depart.y : 0 } if (e < 1) { if (g?.objet || n === 'haut') c.o.matrix.elements[14] -= h * (1 - e); else c.o.matrix.multiply(m1.makeScale(e, e, e)) } c.o.matrixWorldNeedsUpdate = true }
    if (!sansSalle) c.bouge?.(x, H, V.etat(c, x).b, main); if (c.cotes) { voile = e * sm(a - .1, a + .1, S) * (1 - sm(b, b + .2, S)); c.cotes(x, trait) }
  }
}
function demonte(vol, v) { for (const { b, a, z, d } of vol) { const e = adouci(clamp((v - d) / .5, 0, 1)); vp.lerpVectors(a.p, z.p, e); vp.z += 110 * Math.sin(Math.PI * e) * (1 - .5 * e); vq.slerpQuaternions(a.q, z.q, e); m1.compose(vp, vq, un); b.lot.setMatrixAt(b.id, m1); b.M4.copy(m1) } }
let vol = null, dernier = '', jeu = ''
function image(S, dt) {
  const bouge = S !== image.S || ouvert < OUVERTURE || image.neuf; image.S = S; image.neuf = false; if (S !== image.p) { image.p = S }
  eclairage(S); plusRien()
  // the crowd draws itself, with its own camera
  if (S >= A.foule.a && S < A.foule.b + .05 && simu) { if (!image.foule) { image.foule = true; $('#foule').classList.add('la') } presente(false); contact.etendue(1); simu.avance(dt); parle(S, PLI); return }
  if (image.foule) { image.foule = false; $('#foule').classList.remove('la'); if (S < A.foule.a) { simu.temps = 0 } }
  const v = vue(S), E = D_(S), o = ouvert < OUVERTURE ? ouvre(S) : null, q = { ...E.q }, B = E.b
  // what One sees, and its network: the scenes of the cards, whole, with this page's camera
  const sens = S >= A.foule.b + .05 && S < A.vision.b + .24 ? 'vision' : S >= A.reseau.a && S <= A.reseau.b ? 'reseau' : ''
  if (sens && CARTES[sens].pret) {
    const c = CARTES[sens], u = sens === 'vision' ? dans('vision', S) : fil(dans('reseau', S)); presente(false); contact.etendue(1); K.niveler(0)
    const w = camVision(u), f = W / H; c.t = petit ? [W * 2.5, H * 2.5] : [W, H]; c.camera = () => sens === 'reseau' ? v : { ...w, h: portrait ? w.h * .92 / Math.min(.55, f) : w.h * 1.18 * Math.max(1, 1.5 / f), dx: portrait ? .09 : .15, dy: portrait ? .12 : .04 }
    c.svg = sens === 'vision' ? REPERES : null; if (sens === 'vision') REPERES.setAttribute('viewBox', `0 0 ${c.t[0]} ${c.t[1]}`); met(REPERES, sens === 'vision' ? 1 - sm(A.vision.b, A.vision.b + .14, S) : 0); eclaire(0)
    V.dessine(c, u, MUET, toile.width, toile.height, 1, [toile.width, toile.height, 0, 0]); if (sens === 'vision') zone.efface(); jeu = sens; parle(S, q); return
  }
  met(REPERES, 0); cache(); roues(q, B); place(q, ...B)
  const pc = S > A.pieces.a && S < A.pieces.b ? dans('pieces', S) : 0, defait = pc ? part(.04, .5, pc) * (1 - part(.72, .98, pc)) : 0; if (vol && defait > 0) demonte(vol, 1 - 1.12 * defait); LOTS[2].material.metalness = lerp(.92, .2, defait)
  const M = o?.P || P_(S), qp = { ...M.q }, loin = S > A.essais.b - .02 && S < (portrait ? A.charge.a : A.reseau.b + .2); if (!loin) { roues(qp, M.b); placeP(qp, ...M.b) } presente(!loin)
  // the letters go down through the floor, and come back at the end
  LETTRES.forEach(({ m, x, z }, i) => { const e = S < A.salut.a ? 1 - part(.12 + .09 * i, .62 + .09 * i, S) : part(A.fin.a - .35 + .09 * i, A.fin.a + .2 + .09 * i, S); m.visible = e > 0; m.position.set(x, 0, z - (1 - e) * 1.06 * 790 + (o ? o.saute(i) : 0)); m.rotation.y = o ? o.penche(i) : 0 })
  salle(S)
  if (S > A.partout.a - .1 && S < A.partout.b + .5) { if (!trace.fait) trace.trace(D_roule); trace.visible = true; trace.va(dans('partout', S)); trace.material.opacity = 1 - part(A.partout.b, A.partout.b + .4, S) }
  if (S > A.essais.a && S < A.foule.a + .1) { const x = dans('essais', S); essais.va(x, sm(0, .06, x) * (1 - sm(.88, .99, x))) }
  if (S > A.charge.a - .3 && S < A.fin.a) { const x = dans('charge', S), s = 1 - part(A.charge.b + .05, A.charge.b + .4, S); K.chargeur(900, true, part(.42, .52, x) * s, part(.45, .9, x) * s, part(A.charge.a - .3, A.charge.a + .1, S) * s, onde) }
  // two robots: their shadows are drawn around the middle of the two
  const seul = S < lerp(A.salut.a, A.salut.b, .3) || S > A.fin.a - .3, BO = seul ? M.b : B      // seul: the second robot is out of the picture
  vise(v); const pres = loin ? [B[0], B[1]] : [M.b[0], M.b[1]], ecartes = Math.hypot(pres[0] - BO[0], pres[1] - BO[1]), mot = S < A.salut.a || S > A.fin.a - .5, aplat = defait > 0, vaste = mot ? 1.62 : aplat ? 1.35 : clamp((ecartes + 1700) / 3500, 1, 1.62), cx = mot ? MILIEU + 300 : (pres[0] + BO[0]) / 2, cy = mot ? 0 : (pres[1] + BO[1]) / 2, loinP = ecartes > 4200
  contact.etendue(loinP && !mot ? 1 : Math.round(vaste * 10) / 10); const X = loinP && !mot ? BO[0] + 100 : cx, Y = loinP && !mot ? BO[1] : cy; eclaire(Math.round(X), 0, mot ? 1.5 : 1.25)
  K.niveler(petit ? 1 : 0); if (sens !== jeu) { jeu = sens; dernier = '' }
  contact.reste = false; contact.voir(X, Y, .62 * (1 - .35 * defait), .2 * (1 - .6 * defait), sombre, bouge, true, !image.court, 'film'); if (contact.reste) image.neuf = true
  rendu.shadowMap.needsUpdate = bouge; rendu.setScissorTest(false); rendu.render(scene, cam); parle(S, q)
}
const D_roule = u => { const e = (a, b) => part(a, b, u); return [700 * e(0, .24) - 700 * e(.78, 1), -560 * e(.25, .5) + 560 * e(.78, 1)] }
// the opening: L, I, N are there, the O is missing. It comes from the right, rolling, backwards and looking elsewhere: it bumps into the N, which rocks, has a look at it, then at the visitor, and folds itself up into the O
const DEPART = .35, HEURT = 1.75, RECUL = ROND ? 135 : 70, ARRIVE = (() => {
  const g = (r, z, f, j2, k) => ({ j1: 180, ...bras({ r, z, f, haut: false }), j2, j6: 0, j7: 30, ...k }), AILLEURS = g(620, 780, -8, -44), SURSAUT = g(540, 900, 20, -56, { j7: 85 }), LUI = ROND ? g(430, 660, -4, -122, { j7: 20 }) : g(490, 640, -4, -146, { j7: 20 }), VOUS = g(560, 720, 6, -84, { j7: 60 })
  return [[-9, HEURT, AILLEURS], [HEURT + .22, HEURT + .3, SURSAUT], [2.6, 3.15, LUI], [3.65, 4.25, VOUS], [5.3, 99, PLI]].map(([a, b, q]) => [a, b, () => ({ q, b: [0, 0, 0] })])
})()
const arrive = suite(ARRIVE)
function ouvre(S) {
  const t = ouvert, d = t - HEURT, w = part(.02, .55, S), r = clamp((t - DEPART) / (HEURT - DEPART), 0, 1), e = arrive(t), q = { ...e.q }
  const x = d < 0 ? lerp(loin1, CHOC, 1 - (1 - r) ** 1.5) : d < .6 ? lerp(CHOC, RECUL, 1 - (1 - d / .6) ** 2.4) : RECUL * (1 - part(4.3, 5.1, t))
  if (d < 0) { q.j5 += 5 * Math.sin(9 * t); q.j2 += 5 * Math.sin(4.2 * t) } else { const c = Math.exp(-5 * d) * Math.sin(17 * d); q.j3 += 9 * c * (1 - part(1.5, 2, d)); q.j5 -= 16 * c }
  const non = sm(2.7, 2.8, t) * (1 - sm(3.05, 3.15, t)), oui = sm(3.7, 3.8, t) * (1 - sm(4.15, 4.25, t)); q.j5 += 11 * non * Math.sin((t - 2.7) * 14) + 14 * oui * Math.sin((t - 3.7) * 13)      // it nods at the N, then at the visitor
  const E = { q, b: [x, 0, 0] }, F = P_(S), retard = ROND ? [0, .07, 0] : [.16, .09, 0], tourne = ROND ? [.006, .05, .13] : [.012, .03, .15], bond = ROND ? [0, 46, 30] : [34, 26, 0]
  return { P: w > 0 ? w < 1 ? mele(E, F, w) : F : E, penche: i => { const k = d - retard[i]; return k <= 0 ? 0 : -tourne[i] * Math.exp(-2.6 * k) * Math.abs(Math.sin(7.5 * k)) * (1 - w) }, saute: i => { const k = (d - retard[i] - .02) / .3; return k <= 0 || k >= 1 ? 0 : bond[i] * 4 * k * (1 - k) * (1 - w) } }
}

/* ---------- the page: it draws only when something moves ---------- */
const PISTE = $('#piste'), ZONE = $('#ecran'); let S = 0, but = 0, avant = 0, raf = 0, pret = false, finesse = 1, maxF = 1, lent = .012, nLents = 0, lastW = 0, uniteP = 600, visible = true
function lit() { const r = PISTE.getBoundingClientRect(); visible = r.bottom > 0; but = clamp(-r.top / uniteP, 0, FIN); if (Math.abs(but - S) > 5) { S = but; sale = true } reveil() }
function taille(force) {
  const w = innerWidth, h = ZONE.clientHeight; if (!force && petit && w === lastW && Math.abs(h - H) < 160) return
  lastW = W = w; H = h; portrait = W / H < .9; uniteP = UNITE * H; PISTE.style.height = Math.round(FIN * uniteP + H) + 'px'; COTES.setAttribute('viewBox', `0 0 ${W} ${H}`); racine.classList.toggle('debout', portrait)
  maxF = Math.min(devicePixelRatio, 2); finesse = force ? maxF : Math.min(finesse, maxF); rendu.setPixelRatio(finesse); rendu.setSize(W, H, false);
  cadres(); zone.mesure(); contact.sale(); trace.fait = false; image.neuf = sale = true; lit()
}
function pixels(f) { finesse = f; rendu.setPixelRatio(f); rendu.setSize(W, H, false); contact.sale(); image.neuf = sale = true }
let plein = 0
function ajuste(dt) {      // a machine that cannot keep up gets fewer pixels, as on the home page
  lent += (dt - lent) * .06; if (plein < 0 || lent < .024) { nLents = 0; return } if (++nLents < 25) return
  if (finesse > 1.25) { plein ||= lent; pixels(Math.max(1.25, finesse - .25)) } else if (plein && lent > .93 * plein) { plein = -1; pixels(maxF) } nLents = 0; lent = .014
}
function reveil() { if (!pret || raf || document.hidden) return; avant = performance.now(); raf = requestAnimationFrame(boucle) }
function boucle(n) {
  const vrai = Math.max(0, (n - avant) / 1000), dt = Math.min(.05, vrai); avant = n; raf = 0
  if (S !== but) { S = doux ? but : S + (but - S) * (1 - Math.exp(-7.5 * dt)); if (Math.abs(but - S) < .0006) S = but; sale = true }
  if (ouvert < OUVERTURE) { ouvert = doux ? OUVERTURE : Math.min(OUVERTURE, ouvert + dt); racine.classList.toggle('la', ouvert > 3.4); sale = true }
  const foule = S >= A.foule.a && S < A.foule.b + .05 && simu && !doux, onduls = S > A.charge.a + .8 && S < A.charge.b + .4 && !doux; if (onduls) { onde = (onde + dt * .55) % 1; sale = true } if (foule) sale = true
  if (file.length && !(S !== but && (image.un = !image.un))) { file.shift()(); image.neuf = sale = true }      // what an act will need, given to the graphics card one piece per picture
  if (sale && visible) { sale = false; image.court = S !== but || onduls; image(S, dt); if (image.neuf) sale = true; if (vrai > .003 && vrai < .08) foule ? simu.dens < finesse && pixels(simu.dens) : ajuste(vrai) }
  if ((sale && visible) || S !== but || file.length || ((foule || onduls) && visible) || ouvert < OUVERTURE) { if (!document.hidden && !raf) raf = requestAnimationFrame(boucle) }
}
addEventListener('scroll', lit, { passive: true }); addEventListener('resize', () => taille(false)); document.addEventListener('visibilitychange', () => { if (!document.hidden) reveil() })

/* ---------- the opening, then the rooms, one after the other, in the order of the page ---------- */
history.scrollRestoration = 'manual'; scrollTo(0, 0); taille(true); document.fonts.ready.then(() => zone.mesure()); chargement.va(.92); await rendu.compileAsync(scene, cam); image(0, 0); chargement.va(1); await chargement.fini; image.neuf = true
pret = true; racine.classList.add('pret'); setTimeout(() => $('#attente')?.remove(), 1200); reveil()
const sommet = g => { let h = 100; g.traverse(m => { if (!m.isMesh || !m.geometry.index) return; const { start: a, count: n } = m.geometry.drawRange, p = m.geometry.attributes.position, ix = m.geometry.index; for (let i = a; i < a + Math.min(n, ix.count); i += 3) h = Math.max(h, m.position.z + p.getZ(ix.getX(i))) }); return h }
async function salleDe(acte, nom = acte, plus) {
  const c = await V.monte(nom); c.g.visible = false; if (c.o) { monde.add(c.o); c.o.visible = false } SCENES[acte] = { c, a: A[acte].a, b: A[acte].b, h: 1.06 * sommet(c.g), ...plus }
  await rendu.compileAsync(scene, cam).catch(() => {}); image.neuf = sale = true; reveil()
}
const prets = (async () => {
  for (const n of ['compact', 'haut', 'loin', 'dessous', ...USAGES]) { await salleDe(n, CLE[n] || n).catch(e => console.warn(n, e)); await souffle(true) }
  SCENES.essais = { ...SCENES.jouets, a: A.essais.a, b: A.foule.a, sansSalle: true }
  await import('../simulation.js').then(m => {
    const e = $('#foule canvas'), boite = $('#foule'); e.getContext = () => MUET; boite.getBoundingClientRect = () => { const h = e.clientHeight || H; return { height: .88 * h + 1000, top: .12 * h - 1000 * dans('foule', S), bottom: 1 } }
    return m.default({ ...commun, lire: brut, niveau3: K.niveau3, place: (q, ...b) => { depart = { x: b[0], y: b[1], q: { ...q } }; place(q, ...b) }, eclaire: x => eclaire(x), doux, petit }, boite)
  }).then(async v => { simu = v; await amorce(() => { presente(false); contact.etendue(1); v.temps = 0; const h = toile.height; v.dessine(0, MUET, toile.width, h) }); cadres(); image.neuf = sale = true; reveil() }).catch(e => console.warn('foule', e))
  for (const n of ['vision', 'reseau']) await V.monte(n).then(async c => { c.g.visible = false; await V.chauffe(n); c.pret = true }).catch(e => console.warn(n, e)); await V.monte('reparer').then(c => { vol = c.vol }); image.neuf = sale = true; reveil()
})()
window.DUO = { A, FIN, get S() { return S }, va(x) { S = but = x; ouvert = OUVERTURE; racine.classList.add('la'); image.neuf = true; image(x, 0); if (image.neuf) image(x, 0) }, prets, ouvre(t, x = 0) { ouvert = t; S = but = x; image.neuf = true; image(x, 0) }, uniteP: () => uniteP, D: x => D_(x), P: x => P_(x), vue, SCENES, simu: () => simu, rendu }
