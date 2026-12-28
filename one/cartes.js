// The cards. Under the mouse, each plays its own scene, live: the robot of the film, put in a room of source/cartes.
// Everything is a pure function of u: 0 is the still picture (source/cartes/images.mjs draws it from here), 1 the end. The mouse starts the scene, which plays once. Before 0, down to -1, is what came before the picture; the cards of the gallery start from there (de).
// Robot frame, in mm: One stands at 0, x forward, y away from the visitor, z up.
import { chaussette, torchon, drapeau, relit } from './tissu.js'
import { DUREE, regle, prepare, articule, tour, camera, voit, reperes } from './vision.js'
import * as R from './reseau.js'
const rad = Math.PI / 180, TAU = 2 * Math.PI
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u) }, adouci = u => u * u * u * (u * (u * 6 - 15) + 10), mel = (a, b, u) => a + (b - a) * u, fr = x => x - Math.floor(x)
const par = (a, b, c) => u => b + (c - a) / 2 * u + ((a + c) / 2 - b) * u * u      // from a to c, through b on the picture. b keeps to the middle half, or it would turn back
const P = [1000, 760], G = [2040, 760], F = [2136, 1140], T2 = [2040, 1800], L4 = [2840, 970], TOURNE = .26, CAP_T = u => 145 - 180 * sm(0, 1, u / TOURNE), LEVEE = 4, OR = '#ff5a14'      // P, G: a small card, a wide one, T2: a tall one, L4: one as wide as the page. The network has its own, One on its left edge, which every card shows. As wide as they get on a large screen: a narrower card keeps the height and loses both sides. F: a card of the gallery, with its words on the left
const autour = (r, a, z, [x, y] = [-261, 0]) => [x + r * Math.cos(a * rad), y + r * Math.sin(a * rad), z]      // on an arc around the axis of J2, a in degrees

/* geste: main, where the hand is, or what is wiped, along dir. envers: upside down. bascule: how far it has tipped over. f, how far the hand points down (degrees), j1, how far the S is tilted, 180 when One is folded, coude: the elbow up. j7, how open the fingers are. objet: where the thing is, when the hand does not have it. outil: what it holds, along the hand or along dir, rolled by a. tampon: a magnet holds it on the flat of the gripper, and it wipes at this point of the palm, large mm around.
   base: where One is on the floor, x, y, and where it looks (degrees), 0 0 0 if it is not said. vue: what the camera looks at, from where, and the height of the picture in mm. plus: what else is there, and how it moves. plie: One stays folded. vire: One turns on itself, its wheels too. cotes: the measures drawn over the picture (tailles), in the .cotes of the page. image: the still picture is this moment, not the start
   film: its cloth was worked out ahead (cartes/<name>.tissu.bin); 0: it is worked out here, never on the page. camera: in place of vue, when it moves. prepare: what must be worked out before the first picture. cotes also gets note, to write anything over the picture, and plan, to know where a point is on it. passes: the scene draws One itself, in its own way
   s: how long the scene takes, in seconds, 3 if it is not said. lin: the scene has its own pace. de: where it starts. suit: One comes from far: the shadows and the light go along with it, this share of the way. vue.dx: how far to the right of the middle, in widths of the picture. seule: it starts by itself when it comes to the middle of the screen (arrive)
   tel: the same scene on a phone: t, the whole card, three units to a pixel, words included, and its own view, which leaves their corner free (forme). loin: how far away One starts there. plat: how much of the floor the pieces take. vue.dy: how far down, in heights of the picture */
export const CARTES = {
  jouets: { s: 3, lin: true, decor: 'jouets', outil: '@0', plie: true, geste: range, vue: { c: [115, -150, 292], az: -80, el: 24, h: 1190, dx: 0.07 }, t: F, tel: { t: [954, 1308], vue: { c: [170, -150, 292], az: -80, el: 24, h: 1280 } } },
  poussiere: { s: 4.5, lin: true, decor: 'bibliotheque', outil: 'plumeau', tampon: [-315, 0, 70], base: [600 + 261 * Math.cos(55 * rad), -466 + 261 * Math.sin(55 * rad), 55], geste: u => ({ main: autour(981, mel(110, 71.5, adouci(u)), 1236, [600, -466]), dir: [0, 0, -1], f: 0, j6: 0, j7: 0 }), large: 60, plus: miettes, vue: { c: [610, 0, 830], az: -40, el: 10, h: 2020, dx: 0.07 }, t: F, tel: { t: [954, 1308], vue: { c: [610, 0, 900], az: -40, el: 10, h: 2160, dx: -.1 } } },
  lave_vaisselle: { s: 6, lin: true, decor: 'lave_vaisselle', outil: '@4', envers: true, base: [315 + 261 * Math.cos(60 * rad), -154 + 261 * Math.sin(60 * rad), 60], geste: charge, vue: { c: [40, 330, 590], az: -66, el: 38, h: 1870, dx: 0.13 }, t: F, tel: { t: [954, 1308], vue: { c: [40, 330, 590], az: -66, el: 38, h: 1870 } } },
  linge: { s: 5.5, lin: true, decor: 'buanderie', foule: 'linge', base: [0, 0, 180], geste: vide, pris: [.1, .17], lache: .868, plus: torchon, film: 1, vue: { c: [70, 420, 415], az: -66, el: 24, h: 1440, dx: 0.13 }, t: F, tel: { t: [954, 1308], vue: { c: [70, 420, 440], az: -66, el: 24, h: 1580, dx: .07 } } },
  tables: { s: 5, lin: true, decor: 'table', outil: 'lingette', tampon: [-100, 0, 63], base: [100, 0, 0], geste: u => { const [r, a] = TABLE(adouci(u)); return { main: autour(r, a, 741), dir: [0, 0, -1], f: 0, j6: 0, j7: 0 } }, large: 34, plus: miettes, vue: { c: [450, 0, 790], az: -76, el: 20, h: 1660, dx: 0.13 }, t: F, tel: { t: [954, 1308], vue: { c: [450, 0, 790], az: -76, el: 20, h: 1730, dx: .08 } } },
  garde: { de: -1, s: 5, decor: 'garde', base: u => [RONDE(u), 0, 0], geste: guette, plus: alerte, vue: { c: [185, 0, 1020], az: -76, el: 5, h: 2290 }, t: T2, tel: { t: [1059, 1440], vue: { c: [185, 0, 1040], az: -76, el: 5, h: 2400, dx: .02 } } },
  machines: { de: -1, decor: 'lancer', geste: u => ({ main: [613 - 90 * sm(.25, u < 0 ? 1 : .9, Math.abs(u)), 28, 779 + 16 * sm(.25, 1, Math.abs(u))], f: 0, j7: 0 }), plus: bouton, vue: { c: [430, 0, 640], az: -128, el: 14, h: 1700 }, t: G, tel: { t: [1059, 1200], vue: { c: [430, 0, 765], az: -128, el: 14, h: 1920 } } },
  vitres: { s: 6, lin: true, decor: 'vitre', outil: 'lingette', tampon: [-100, 0, 63], base: [400, -32, 40], geste: u => { const [x, z] = VITRE(mel(DEJA, 1, adouci(u))); return { main: [x, 537, z], dir: [0, 1, 0], f: -90, j6: 0, j7: 0 } }, plus: voile, vue: { c: [350, 250, 915], az: -52, el: 6, h: 2020 }, t: G, tel: { t: [1059, 1440], vue: { c: [350, 250, 1130], az: -52, el: 6, h: 2620, dx: -.215 } } },
  canape: { s: 6.5, lin: true, decor: 'canape', outil: '@0', base: u => [GLISSE(u) - 261, 261, 90], geste: dessous, vue: { c: [-40, 150, 360], az: -108, el: 9, h: 1360 }, t: G, tel: { t: [1059, 1050], vue: { c: [-40, 150, 580], az: -108, el: 9, h: 1900, dx: .06 } } },
  placards: { s: 4, lin: true, decor: 'placard', geste: pousse, plus: ({ parts }) => u => { parts[100][0].rotation.z = (PORTE(u) + 50) * rad }, vue: { c: [515, 100, 1000], az: -74, el: 7, h: 2340 }, t: T2, tel: { t: [1059, 1440], vue: { c: [515, 100, 1060], az: -74, el: 7, h: 2420 } } },
  sale: { s: 8.4, lin: true, decor: 'sale', suit: .5, base: u => [ROULE_S(u), 0, 0], geste: ramasse, pris: [.1, .155], lache: .85, bac: [690, 15], plus: chaussette, film: 1, vue: { c: [200, -60, 650], az: -76, el: 14, h: 1960 }, t: G, tel: { t: [1059, 1290], camera: u => { const e = roulant(u, .17, .56); return { c: [mel(-1380, 180, e), -60, mel(480, 1090, e)], az: -76, el: 14, h: mel(1620, 2500, e) } } } },
  chaussures: { s: 6.5, lin: true, decor: 'tapis', outil: '@1', debout: -90, base: u => [ROULE(u) + 261, 0, 0], geste: pose_, vue: { c: [190, -150, 330], az: -80, el: 14, h: 1240 }, t: G },
  dimensions: { s: 5.8, lin: true, q: deplie, vire: true, base: u => [0, 0, CAP_T(u)], cotes: tailles, camera: u => { const e = sm(-.1, .84, apres(u)); return { c: [0, 0, mel(322, 590, e)], az: -90, el: 9, h: mel(1215, 1830, e) } }, t: G, tel: { t: [1059, 1260], camera: u => { const e = sm(-.1, .84, apres(u)); return { c: [0, 0, mel(450, 710, e)], az: -90, el: 9, h: mel(1560, 1930, e), dx: mel(.16, .06, e) } } } },
  hauteur: { s: 6.4, lin: true, image: 1, suit: .5, base: u => [ROULE_H(u), 0, 0], q: (u, { nano }) => nano(u), outil: '@0', plus: colonne, cotes: hauteurs, vue: { c: [75, 0, 900], az: -78, el: 9, h: 2300 }, t: G, tel: { t: [1059, 1380], loin: -350, camera: u => { const e = roulant(u * 8, 3, 6.1); return { c: [mel(-390, 92, e), 0, mel(660, 1010, e)], az: -78, el: 9, h: mel(1760, 2300, e) } } } },
  portee: { s: 6, lin: true, image: .34, decor: 'portee', outil: '@4', debout: 35, base: [0, 261, 90], geste: loin, cotes: distance, vue: { c: [455, 60, 675], az: -118, el: 15, h: 1660 }, t: G, tel: { t: [1059, 1290], vue: { c: [455, 60, 860], az: -118, el: 15, h: 2040 } } },
  bras: { s: LEVEE, lin: true, seul: /^(bras|avant_bras|poignet|paume|doigt|cables_j[456])/, image: .74, outil: '@4', debout: 35, geste: souleve, cotes: poids, vue: { c: [340, 0, 1140], az: -80, el: 6, h: 900 }, t: P, tel: { t: [1059, 990], vue: { c: [262, 0, 1175], az: -80, el: 6, h: 950 } } },
  vision: { s: DUREE, lin: true, image: 1, seule: true, prepare, q: articule, base: u => [0, 0, tour(u)], camera, plus: voit, cotes: reperes, t: G, tel: { t: [1059, 1380], camera: u => { const v = camera(u); return { ...v, h: 1.3 * v.h, dx: .03, dy: .115 } } } },
  reseau: { s: R.DUREE, lin: true, image: 1, prepare: R.prepare, geste: R.geste, camera: R.camera, passes: R.reseau, t: [1300, 760], tel: { t: [1059, 1440], camera: u => ({ ...R.camera(u), h: 1760, dx: -.14, dy: .06 }) } },
  reparer: { pieces: true, t: L4, tel: { t: [1059, 1080], plat: 2800 } },
  autonomie: { plie: true, charge: true, vue: { c: [0, 0, 330], az: -72, el: 19, h: 1600 }, t: P },      // drawn on the page by autonomie.js, over the pictures made from here
  france: { s: 6, lin: true, geste: salue, plus: drapeau, film: 0, vue: { c: [-60, 0, 1490], az: -46, el: 9, h: 1700 }, t: [460, 400] },      // not a card: the avatar of the page, at the bottom right (source/cartes/avatar.mjs)
  app: { plie: true, vue: { c: [0, 0, 292], az: -62, el: 12, h: 1167 }, t: [1240, 1040] },      // not a card either: the picture on the iPhone
}
const RONDE = u => mel(-330, 70, sm(-1, .35, u))      // how far One is on its rounds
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
  const e = etape(u), v = e(.44, .66), a = 90 + 50 * v, r = 815 - 290 * e(.28, .46) + 105 * v, z = 339 + 37 * e(.17, .28) - 126 * e(.66, .84), X = [261, 0]
  return { main: autour(r, a, z + 45 * (1 - e(0, .09)) + 140 * e(.9, 1), X), f: 87, j1: 180, j6: 90, j7: 46 - 40 * e(.1, .17) + 40 * e(.84, .9), dir: [0, 0, -1], a: a - 90, objet: u < .17 ? autour(815, 90, 339, X) : u > .84 ? autour(630, 140, 250 - 50 * e(.84, .9), X) : null }
}
// under the sofa, as in the simulator too (Canapé, approche latérale): One folded, along the sofa, J2 at a right angle, the arm flat, 12 cm under the seat. The base slides sideways by 60 cm, the hand takes the ball, and back
const GLISSE = u => { const e = etape(u); return -600 * (1 - e(0, .38) + e(.5, .86)) }
function dessous(u) { const e = etape(u), v = e(.84, 1), x = GLISSE(u) + 843; return { main: [x, 0, 34 + 190 * v], f: 15.8 - 22 * v, j1: 180, j6: -90, coude: true, j7: 84 - 21 * e(.39, .48), objet: u < .48 ? [843, 0, 34] : null } }
// the shoes, as in the simulator again (Chaussures): One folded, its arm to the side, the hand upright, 444 mm from the axis of J2. Up by 16 cm, 80 cm of road, down on the mat
const ROULE = u => -500 + 800 * etape(u)(.3, .72)
function pose_(u) { const e = etape(u), x = ROULE(u), z = 60 + 164 * e(.17, .3) - 162.5 * e(.72, .84); return { main: [x, -444, z + 130 * (1 - e(0, .1)) + 164 * e(.9, 1)], f: 87, j1: 180, j6: 90, j7: 84 - 21 * e(.1, .17) + 21 * e(.84, .9), objet: u < .17 ? [-500, -444, 60] : u > .84 ? [300, -444, 61.5] : null } }
// the dirty washing: One folded, under the words of the card, takes the sock from the floor and rolls off with it to the right. There it rises along the path of the film, from the ball to the sink, up to the bin, and drops it in
const ROULE_S = u => LOIN_ * (1 - roulant(u, .17, .56)), LEVE = [.43, .8]
function ramasse(u, { P, auSol }) {
  const e = etape(u), j7 = 84 - 71 * e(.1, .155) + 60 * e(.85, .895), bas = auSol({ main: [182, -570, 30 + 120 * (1 - e(0, .095)) + 230 * e(.155, .27)], j7 }); if (u <= LEVE[0]) return { q: bas }
  const t = 9.1 + 7.2 * clamp((u - LEVE[0]) / (LEVE[1] - LEVE[0])) - .75 * e(.91, 1), T = 10.5, d = 1.4, v = (t - T + d) / d, q = {}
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
// made in France: One waves the flag as a person does, from the top left to the top right and back, three times. J2 carries the hand from side to side, J1 and the arm go along, the hand draws a flat eight. J5 and J6 lean the stick to the side the hand is on, a little later:
// 38 degrees to the right, then 38 to the left. They were solved for that, and are written here as waves [cos, sin] of the same turn. The fingers do not move: they hold the stick. It starts and ends to the right, where the wind spreads the whole flag and where it hides less of the page
const HAMPE = { j5: [75.6, [6, 1.3], [-2.5, -6.5]], j6: [-90.5, [34.1, 10.9], [-1.1, -.2]] }
function salue(u) {
  const f = 5.6 + TAU * 3 * roulant(u, 0, .96, .14), k = .93 + .07 * Math.sin(Math.PI * u) ** 2, on = (n, retard) => Math.cos(n * f - retard), q = { j1: -3 * on(1, 0), j2: 40 - 22 * k * on(1, 0), j3: 5 + 5 * on(2, .5), j4: -80 + 8 * on(2, .9), j7: 10 }
  for (const j in HAMPE) { const [m, ...l] = HAMPE[j]; q[j] = m + k * l.reduce((s, [a, b], n) => s + a * Math.cos((n + 1) * f) + b * Math.sin((n + 1) * f), 0) } return { q }
}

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
const cercle = (T, g, e, op, couleur = OR) => { const m = new T.Mesh(new T.RingGeometry(1 - e, 1, 160), new T.MeshBasicMaterial({ color: couleur, transparent: true, opacity: op, depthWrite: false, side: T.DoubleSide, forceSinglePass: true, toneMapped: false })); m.layers.set(1); m.renderOrder = 4; g.add(m); return m }
function bouton({ T, g }) {      // the button answers when it is pressed
  const l = [0, 1].map(i => { const m = cercle(T, g, i ? .3 : .07, 0); m.rotation.y = Math.PI / 2; m.position.set(633, 0, 775); return m })
  return u => { const p = clamp((u + .2) / 1.15); l.forEach((m, i) => { m.visible = p > 0 && p < 1; m.scale.setScalar(34 + 92 * p); m.material.opacity = (i ? .16 : .95) * (1 - p) ** 1.4 }) }
}
const ondes = (T, g, n, [r0, r1], place, vite = 1) => { const l = Array.from({ length: n }, (_, i) => [cercle(T, g, .016, 0), cercle(T, g, .045, 0)].map(m => (place(m), [m, i]))).flat(); return u => l.forEach(([m, i], k) => { const p = fr(i / n + u * vite); m.scale.setScalar(r0 + (r1 - r0) * p); m.material.opacity = (k % 2 ? .2 : .95) * (1 - p) ** 1.3 * Math.min(1, p * 9) }) }
// on its rounds: what it sweeps on the floor, around the middle of its base, the sound that comes from the detector, in arcs around it, and what the camera of the hand looks at, a cone. It closes on the detector and marks it
function alerte({ T, g, c }) {
  const s = new T.Group(), sol = ondes(T, s, 4, [240, 1500], m => m.position.set(0, 0, 4), 1.5), son = new T.Group(), orange = o => new T.MeshBasicMaterial({ color: OR, transparent: true, opacity: 0, depthWrite: false, side: T.DoubleSide, forceSinglePass: true, toneMapped: false, ...o }); g.add(s, son)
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
// « Compact, mais grand »: the gesture of Nano's technical page, with its own angles (nano/nano.js, checked on the CAD): the ball from the floor, a stretch of road, folded, then 1.80 m up. The stand comes out of the floor before the ball is over it. t: Nano's own time, second by second
const NANO = {
  j1: [[2.902, 180], [3.563, 0]], j2: [[.4, 0], [1.738, -90], [2.884, -90], [3.549, 0]],
  j3: [[.883, 111.7], [2.218, 77.85], [2.277, 74], [2.351, 69.72], [2.444, 65.06], [2.547, 60.92], [2.647, 58.01], [2.75, 56.22], [2.811, 58.01], [2.854, 60.92], [2.892, 65.06], [2.925, 69.72], [3.23, 24.79], [3.417, -33.09], [3.549, -58.25], [3.618, -57.58], [3.673, -55.03], [3.74, -48], [3.97, -48]],
  j4: [[.883, -130], [2.218, -121.06], [2.277, -123], [2.351, -124.5], [2.444, -125.53], [2.547, -126.03], [2.647, -126.17], [2.75, -125.1], [2.811, -126.17], [2.854, -126.03], [2.892, -125.53], [2.925, -124.5], [3.23, -130.09], [3.417, -92.64], [3.549, -42.98], [3.618, -29.81], [3.673, -24.4], [3.74, -31.5], [3.97, -31.5]],
  j5: [[.883, -100], [2.218, -46.79], [2.277, -41], [2.351, -35.22], [2.444, -29.52], [2.547, -24.89], [2.647, -21.84], [2.75, -21.12], [2.811, -21.84], [2.854, -24.89], [2.892, -29.52], [2.925, -35.22], [3.23, 24.94], [3.417, 93.25], [3.549, 105.23], [3.618, 93.39], [3.673, 87.93], [3.74, 89.5], [3.97, 89.5]],
  j6: [[.883, -90], [2.036, 0], [3.096, 0], [3.495, 90], [4.03, 90]], j7: [[1.441, 0], [2.185, 84], [2.544, 84], [2.767, 62], [3.75, 62], [3.8, 80], [4.03, 80]],
  socle: [[3.252, 0], [3.549, 1]], t: [[0, .4], [1, 1.2], [2, 1.95], [2.9, 2.75], [3.4, 2.91], [4.7, 2.99], [6, 3.3], [7.2, 3.74], [7.45, 3.8], [8, 3.95]]
}, SOL = [-261, -613.7, 34], HAUT_180 = [480, -18.9], pistes = {}, nano = (j, u) => pistes[j](j === 't' ? u * 8 : pistes.t(u * 8)), LOIN_ = -1500; let LOIN_H = -1390      // One starts this far, folded, under the words of the card (sale, hauteur: loin)
const roulant = (u, a, b, m = .3) => { const x = clamp((u - a) / (b - a)), k = 1 / (1 - m); return x < m ? k * x * x / m / 2 : x > 1 - m ? 1 - k * (1 - x) ** 2 / m / 2 : k * (x - m / 2) }, ROULE_H = u => LOIN_H * (1 - roulant(u * 8, 3, 6.1))      // a road: it sets off gently, keeps one speed, slows down gently
function colonne({ T, g, c, matiere }) {
  const m = new T.Mesh(new T.BoxGeometry(150, 150, 1800).translate(0, 0, -900), new T.MeshStandardMaterial({ color: '#f3f2ef', roughness: .5, clippingPlanes: matiere.clippingPlanes, clipShadows: true })); m.castShadow = m.receiveShadow = true; g.add(m)
  return u => { const h = nano('socle', u); m.visible = h > .002; m.position.set(...HAUT_180, 1800 * h) }
}
// the measures: from a to b, what is written, how visible, and on which side of the line. One folded turns on itself and its sizes turn with it: each side shows its own when it faces the visitor, and the height stands on the left, clear of the ring: at one end of the base, or on its side
const EN = window.__EN, metres = x => x.toFixed(2).replace('.', EN ? '.' : ',') + ' m'
function hauteurs(u, trait) { const h = nano('socle', u); trait(0, [620, -18.9, 0], [620, -18.9, 1800 * h], metres(1.8 * h), sm(.05, .2, h), 'd') }
// Compact unfolds as it would leave its charger: the way back of the film (straight from the open arm to PLI, checked on the CAD), read from its end. HAUT_S: the top of the S on this way, in mm
const OUVERT = { j1: 0, j2: 0, j3: 29, j4: -67, j5: 93, j6: -90, j7: 60 }, HAUT_S = [[.34, 771], [.5, 775], [.55, 801], [.6, 825], [.65, 840], [.7, 979], [.75, 1153], [.8, 1250], [.86, 1288]], apres = u => (u - TOURNE) / (1 - TOURNE), ouvre = u => .34 + .66 * clamp((apres(u) + .1) / 1.07); let hautS
function deplie(u, { PLI }) { const k = 1 - ouvre(u), q = {}; for (const j in OUVERT) q[j] = mel(OUVERT[j], PLI[j], adouci(clamp(k / (j === 'j1' ? .66 : .42)))); return q }
// the mug goes up, its weight hangs under it and counts up to what the hand carries. As soon as it is there the fingers open: it falls out of the picture, and the arm, lighter, springs up a little
const LACHE = .755, tombe = u => 4905 * (LEVEE * Math.max(0, u - LACHE)) ** 2
function souleve(u) {
  const e = adouci(clamp(u / .8)), h = Math.max(0, u - LACHE) * LEVEE, main = [640 - 70 * e * e, 0, 1080 + 260 * e], b = 26 * Math.exp(-4.5 * h) * Math.sin(13 * h)
  return { main: [main[0], 0, main[2] + b], f: 12 - 18 * e, j7: 67 + 17 * etape(u)(.72, .79), objet: h ? [main[0], 0, main[2] - tombe(u)] : null, bascule: 150 * h }
}
function poids(u, _, note, plan) { const [x, , z] = souleve(Math.min(u, LACHE)).main, [X, Y] = plan.vu([x + 4, 0, z - 52 - tombe(u)]), f = a => a.toFixed(1); note(0, { d: `M${f(X)} ${f(Y + 14)}V${f(Y + 74)}`, x: f(X), y: f(Y + 74), dy: '1.05em', texte: Math.round(50 * adouci(clamp(u / .72))) * 10 + ' g', o: u > .95 ? 0 : 1, ou: 'b' }) }
function tailles(u, trait) {
  const a = CAP_T(u) * rad, c = Math.cos(a), s = Math.sin(a), p = (x, y) => [x * c - y * s, x * s + y * c, 0], vu = f => sm(.12, .5, f)      // vu: how much a side faces the visitor, who is at -y
  const k = Math.abs(c), bout = k > .5, h = bout ? p(c > 0 ? -425 : 425, 0) : p(0, 265); const z = hautS(ouvre(u)); h[0] -= 210 * sm(0, .39, apres(u)) - 150 * sm(.68, .94, apres(u)); trait(0, h, [h[0], h[1], z], z < 995 ? Math.round(z / 10) + ' cm' : metres(z / 1000), bout ? sm(.5, .64, k) : 1 - sm(.36, .5, k), h[0] < 0 ? 'g' : 'd'); const y = c > 0 ? -205 : 205, x = s < 0 ? 395 : -395
  const o = 1 - sm(0, .19, apres(u)); trait(1, p(-325, y), p(325, y), '65 cm', o * vu(Math.abs(c)), 'b'); trait(2, p(x, -135), p(x, 135), '27 cm', o * vu(Math.abs(s)), 'b')      // once it opens, its height alone
}
// how far it reaches: a mug, 80 cm past the edge of a table 75 cm high. One stands along the table, as in the simulator (Débarrasser la table). Worked out with its masses of 27 December 2026 and 500 g in the hand, it could go to 86 cm there, and to 93 cm above a worktop
const BORD = 165, FOND = 965
function loin(u) {
  const e = etape(u), a = e(0, .3), r = e(.46, .92), x = mel(mel(740, FOND, a), 740, r), z = 797 + 250 * (1 - e(.04, .27)) + 40 * e(.38, .5) + 150 * r
  return { main: [x, 0, z], f: mel(mel(4, 22, a), 6, r), coude: true, j7: 84 - 17 * e(.3, .36), objet: u < .36 ? [FOND, 0, 797] : null }
}
function distance(u, trait) { const x = Math.min(FOND, u > .3 ? FOND : loin(u).main[0]), d = x - BORD; trait(0, [BORD, -80, 751], [x, -80, 751], Math.round(d / 10) + ' cm', 1, 'b') }

/* ---------- drawn with the film's own renderer, in a corner of its picture, then copied onto the card ---------- */
export default function cartes(K) {
  const { T, toile, rendu, scene, monde, C, LI, LOTS, nomL, pose, place, bras, contact, PRES, CHOSES, D, PLI, REPOS, REL, POSEE } = K, V3 = T.Vector3, M4 = T.Matrix4
  const cam = new T.PerspectiveCamera(24, 1, 100, 60000); cam.up.set(0, 0, 1); cam.layers.enable(1)
  const J = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'], LOCG = new V3(-166.7, 0, 18.9), MUG = new V3(-194.7, 0, 24.6), PLAT = new M4().makeTranslation(-100, 0, 36).multiply(new M4().makeRotationZ(Math.PI)), TMP = LI.map(() => new M4()), metal = LOTS[2].material, coul = new T.Color(), v1 = new V3(), v2 = new V3(), m1 = new M4(), m2 = new M4(), un = new V3(1, 1, 1)
  const lus = {}, chaud = K.CHOSES[2].material, lit = n => lus[n] ??= K.lire(`cartes/${n}.bin`).then(p => p[n])
  const chemin = { nano: u => Object.fromEntries(J.map(j => [j, nano(j, u)])), P: K.P, PLI, auSol: g => auSol(g) }; for (const j in NANO) pistes[j] = K.piste(...NANO[j]); hautS = K.piste(...HAUT_S); regle(K.piste)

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
    if (c.nom === 'hauteur') {      // the ball: on the floor, in the hand, on the stand
      const t = nano('t', u), a = t => pose(Object.fromEntries(J.map(j => [j, pistes[j](t)])), LI.map(() => new M4()))[nomL.paume].clone(); c.prise ??= a(2.75).invert().multiply(m2.makeRotationFromQuaternion(POSEE)).setPosition(LOCG); c.fin ??= a(3.757).multiply(c.prise).setPosition(...HAUT_180, 1834)
      return t <= 2.75 ? M.makeRotationFromQuaternion(POSEE).setPosition(SOL[0] + LOIN_H, SOL[1], SOL[2]) : t < 3.76 ? M.copy(main).multiply(c.prise) : M.copy(c.fin)
    }
    if (c.tampon) return M.copy(main).multiply(PLAT)
    const pt = v1.copy(c.envers ? MUG : LOCG).applyMatrix4(main), e = main.elements; if (g.objet) pt.set(...g.objet)
    if (c.outil[0] === '@') { M.makeRotationZ(((c.debout || 0) + (g.tour || 0)) * rad); if (g.sol) M.multiply(m2.makeRotationFromQuaternion(POSEE)); if (c.envers) M.multiply(m2.makeRotationX(Math.PI)); if (g.bascule) M.multiply(m2.makeRotationY(g.bascule * rad)); return M.setPosition(pt) }
    const X = g.dir ? new V3(...g.dir) : new V3(-e[0], -e[1], -e[2]).normalize(), Y = new V3(0, 0, 1).cross(X); if (Y.length() < .3) Y.set(0, 1, 0).addScaledVector(X, -X.y); Y.normalize()
    return M.makeBasis(X, Y, new V3().crossVectors(X, Y)).multiply(m2.makeRotationX((g.a || 0) * rad)).setPosition(pt)
  }

  /* ---------- a card: its room, its tool, what moves ---------- */
  const monte = (nom, refait) => CARTES[nom].monte ??= assemble(CARTES[nom], nom, refait)      // once only, however many ask for it. refait: works its cloth out again (tissus.mjs)
  async function assemble(c, nom, refait) {
    const [etoffe, salle, outil] = await Promise.all([c.film !== undefined && c.plus && (c.film && !refait ? K.brut(`cartes/${nom}.tissu.bin`).then(async b => ({ film: await relit(b, K.souffle) })) : import('./source/cartes/calcul.js').then(m => ({ calcule: (K, forme) => c.etoffe = m.calcule(K, forme) }))), c.decor && lit(c.decor), c.outil && c.outil[0] !== '@' && lit(c.outil), c.prepare?.({ T, C, LI, pose, nomL })]); if (c.charge) await K.installe
    const g = c.g = new T.Group(), parts = {}, piece = (l, dans) => { for (const { G, piv, d } of l) { const m = new T.Mesh(G, d === 9000 ? new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, toneMapped: false }) : K.matD); m.position.set(...piv); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; dans.add(m); (parts[d] ??= []).push(m) } }
    g.visible = false; monde.add(g); if (salle) piece(salle, g)
    if (c.outil) { const o = c.o = new T.Group(); o.matrixAutoUpdate = false; g.add(o); if (outil) piece(outil, o); else { const k = CHOSES[+c.outil[1]], m = new T.Mesh(k.geometry, k.material); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; o.add(m) } }
    await K.souffle(0, 5)
    c.bouge = c.plus?.({ ...etoffe, autour: K.autour, T, g, c, parts, PRES, C, LI, nomL, pose, plan: plan(c), matiere: chaud, serre: u => etat(c, u).q.j7, paume: u => { const { q, b } = etat(c, u); return m1.makeRotationZ(b[2] * rad).setPosition(b[0], b[1], 0).multiply(pose(q, TMP)[nomL.paume]) } })
    if (c.pieces) c.vol = envol()
    if (c.seul) c.listes = LOTS.map(L => L.niv.map(([d, n]) => { const m = new Int32Array(n); for (const b of C) if (b.lot === L && !c.seul.test(LI[b.l].n)) m[b.id] = 0; return [d, m] }))      // the other links are not drawn
    if (c.passes) c.rendu = c.passes({ T, g, C, LOTS, rendu, scene, monde, cam })
    return c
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
    const e = adouci(v); return { metal: mel(.2, .92, e), vue: { c: [20, 0, mel(0, 350, e)], az: mel(-90, -78, e), el: mel(60, 24, e), h: mel(c.plat, 1180, e), dy: c.plat > 1340 ? .09 : 0 } }
  }

  /* ---------- one picture of a card ---------- */
  let enChemin = false, sec = false      // enChemin: the scene is playing, another picture comes right after this one. sec: no new shadows (chauffe)
  let l = 0, h = 0, cadre = null      // cadre: the whole picture, in px, and where the part to draw is in it
  function vise(v) {
    const d = v.h / 2 / Math.tan(12 * rad), A = v.az * rad, E = v.el * rad
    const [L, H, x, y0] = cadre, o = x - (v.dx || 0) * L, y = y0 - (v.dy || 0) * H; cam.near = Math.max(60, d - 4500); cam.far = d + 9000; cam.position.set(v.c[0] + Math.cos(A) * Math.cos(E) * d, v.c[1] + Math.sin(A) * Math.cos(E) * d, v.c[2] + Math.sin(E) * d); cam.lookAt(...v.c); cam.updateMatrixWorld(); cam.setViewOffset(L, H, o, y, l, h)
  }
  const colle = (x, L, H) => x.drawImage(toile, 0, toile.height - h, l, h, 0, 0, L, H), feuille = (L, H) => Object.assign(document.createElement('canvas'), { width: L, height: H })
  // the plan of the picture, in units of c.t. vu: where a point of the room is on it. pose: puts a thing at x, y, as far as d, facing the visitor, taille wide
  const plan = c => ({
    get grand() { return c.t[0] < 1200 ? 1.4 : 1 },      // on a phone what is drawn on the picture is larger
    vu: p => { v1.set(...p).project(cam); return [((v1.x + 1) / 2 * l + cadre[2]) / cadre[0] * c.t[0], ((1 - v1.y) / 2 * h + cadre[3]) / cadre[1] * c.t[1]] },
    pose(o, x, y, d, taille) { const k = d.clone().sub(cam.position).dot(cam.getWorldDirection(v2)); v1.copy(d).project(cam); o.position.set((x / c.t[0] * cadre[0] - cadre[2]) / l * 2 - 1, 1 - (y / c.t[1] * cadre[1] - cadre[3]) / h * 2, v1.z).unproject(cam); o.quaternion.copy(cam.quaternion); o.scale.setScalar(taille * 2 * k * Math.tan(12 * rad) / c.t[1]) }
  })
  // what is written over the picture, a line d and a word: kept in c.traits (images.mjs), and drawn in the page if the card is there
  const note = c => (k, t) => {
    t.o = +t.o.toFixed(3); c.traits[k] = t; const g = c.svg?.children[k]; if (!g) return
    g.style.opacity = t.o; const [p, e] = g.children; p.setAttribute('d', t.d); e.setAttribute('x', t.x); e.setAttribute('y', t.y); e.setAttribute('text-anchor', { g: 'end', d: 'start', b: 'middle' }[t.ou] ?? 'middle'); if (e.textContent !== t.texte) e.textContent = t.texte
  }
  const trait = c => (k, a, b, texte, o, ou) => {      // a measure, from a to b
    const [A, B] = [a, b].map(plan(c).vu), X = B[0] - A[0], Y = B[1] - A[1], D = Math.hypot(X, Y) || 1, n = [-Y / D * 13, X / D * 13], f = (p, s) => `${(p[0] + s * n[0]).toFixed(1)} ${(p[1] + s * n[1]).toFixed(1)}`, m = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2]
    note(c)(k, { d: `M${f(A, 1)}L${f(A, -1)}M${f(A, 0)}L${f(B, 0)}M${f(B, 1)}L${f(B, -1)}`, x: (m[0] + (ou === 'g' ? -20 : ou === 'd' ? 20 : 0)).toFixed(1), y: (m[1] + (ou === 'b' ? .4 * Math.abs(Y) * clamp(1.45 - Math.abs(X) / 200) : 0)).toFixed(1), dy: ou === 'b' ? '1.5em' : '.35em', texte, o: D < 4 ? 0 : o, ou })
  }
  const vire = (q, a) => { for (const r of ['avant_gauche', 'arriere_gauche', 'avant_droite', 'arriere_droite']) q['tour_' + r] -= a * 324 / 48 }      // the wheels, when One turns on itself by a degrees
  function dessine(c, u, x, L, H, fin = 1, part = [L, H, 0, 0]) {
    const k = Math.min(fin * K.reste(), toile.width / L, toile.height / H), pr = rendu.getPixelRatio(); h = Math.round(H * k); cadre = part.map(a => a * k); let vue = c.camera ? c.camera(u) : c.vue, b0 = [0, 0, 0]; l = Math.round(L * k); c.traits ??= []
    let X = 0; K.cache(); c.g.visible = true
    const tire = v => { vise(v); if (c.rendu) c.rendu.tire(u); else rendu.render(scene, cam) }, o = c.rendu?.ombre(u) ?? 1, tout = () => { if (!sec) contact.voir(260 + X, 0, .62 * o, .2 * o, K.sombre, true, true, !enChemin, c.nom); rendu.setViewport(0, 0, l / pr, h / pr); rendu.setScissor(0, 0, l / pr, h / pr); rendu.setScissorTest(true); rendu.shadowMap.needsUpdate = !sec }
    x.clearRect(0, 0, L, H); x.imageSmoothingQuality = 'high'
    if (c.pieces) { const e = demonte(c, u); metal.metalness = e.metal; vue = e.vue }
    else {
      const e = etat(c, u), q = { ...e.q }; b0 = e.b; X = (c.suit || 0) * b0[0]; const [fait, cote] = depuis([0, 0, b0[2]], b0); K.roule(q, fait, 0, cote); if (c.camera || c.vire) vire(q, b0[2]); place(q, ...b0)
      if (c.o) { tenu(c, e.g, LI[nomL.paume].BL, c.o.matrix, u); c.o.matrixWorldNeedsUpdate = true }
      if (c.charge) K.chargeur(0, true, 1, 1, 1, .35)
    }
    K.eclaire(X, 1); vise(vue); c.bouge?.(u, cadre[1], b0, LI[nomL.paume].BL); c.rendu?.regle(u)
    tout(); const toutes = c.listes && LOTS.map(L => L.niv), listes = l => LOTS.forEach((L, i) => { L.niv = l[i]; K.dessine3(L, 0) }); if (toutes) { contact.cache(); listes(c.listes) }
    tire(vue); if (toutes) listes(toutes); c.cotes?.(u, trait(c), note(c), plan(c), C)
    colle(x, L, H)
    c.g.visible = false; metal.metalness = .92; rendu.setScissorTest(false); rendu.setViewport(0, 0, toile.width / pr, toile.height / pr)
  }
  for (const n in CARTES) CARTES[n].nom = n
  // on a phone a card has its own shape and its own view (tel in CARTES), and its own measures (.mini)
  const etroit = matchMedia('(max-width: 520px)')
  function forme(c, tel = etroit.matches) { c.large ??= { t: c.t, vue: c.vue, camera: c.camera, loin: -1390, plat: 1340 }; Object.assign(c, c.large, tel && c.tel); if (c.nom === 'hauteur') { LOIN_H = c.loin; c.prise = c.fin = null } c.svg = c.svgs?.[+(tel && !!c.svgs[1])]; return c }

  /* ---------- a card plays its scene once and stays at its end: under the mouse (lie, survol), when it comes to the middle of the screen (seule, arrive), or when the gallery says so (lance). ferme: its picture comes back ---------- */
  let actif = null, arret = false
  const api = { forme, get joue() { return !!actif && !actif.calme && !arret || enRoute() }, CARTES, monte, dessine, feuille, angles, etat, tenu, pose, TMP }
  function mesure(c) {      // the card shows its picture as object-fit: cover does, and only that part is drawn
    forme(c); const W = c.i.clientWidth, H = c.i.clientHeight, e = Math.max(W / c.t[0], H / c.t[1]), d = Math.min(2, devicePixelRatio, 2400 / W), [px, py] = getComputedStyle(c.photo).objectPosition.split(' ').map(a => parseFloat(a) / 100)
    c.L = Math.round(W * d); c.H = Math.round(H * d); c.part = [c.t[0] * e * d, c.t[1] * e * d, px * (c.t[0] * e - W) * d, py * (c.t[1] * e - H) * d]; if (c.im.width !== c.L || c.im.height !== c.H) { c.im.width = c.L; c.im.height = c.H }
  }
  function finit(c) { for (const s of c.svgs) s.innerHTML = s.tel; for (const e of [c.im, c.photo]) e.style.transition = 'opacity .35s'; c.i.classList.remove('vit'); c.montre = false; if (actif === c) actif = null; setTimeout(() => { if (!c.montre && actif !== c) c.im.width = c.im.height = 0 }, 500) }      // and its memory
  api.lance = async (nom, voulu = () => true) => {      // gives how long it takes
    const c = await monte(nom); if (!voulu()) return
    if (!c.im) { c.im = document.createElement('canvas'); c.x = c.im.getContext('2d'); c.photo.after(c.im) }
    c.temps = 0; c.calme = arret = false; mesure(c); actif = c; K.reveil(); return c.s || 3
  }
  // before the mouse comes: what a card draws with is compiled aside, then drawn small, one picture at a time, so that its first picture costs no more than the others
  api.chauffe = nom => CARTES[nom].chaud ??= monte(nom).then(async c => {
    const mat = c.rendu?.matieres, avant = LOTS.map(l => l.material), pret = []; pret.push(rendu.compileAsync(c.g, cam, scene))
    for (const l of mat?.() ?? []) { l.forEach((m, i) => { if (m) LOTS[i].material = m }); pret.push(rendu.compileAsync(monde, cam, scene)); LOTS.forEach((l, i) => l.material = avant[i]) }
    await Promise.all(pret).catch(() => {})
    const x = feuille(16, 16).getContext('2d'); for (const u of [.1, .3, .5, .7, .85, 1]) await K.amorce(() => { if (actif === c || c.montre) return; const { svg } = c; c.svg = null; sec = u > .1; dessine(c, u, x, 16, 16); sec = false; c.svg = svg })      // the shadows once: they cost more than the rest, and another card may be playing
  })
  api.pause = (a, nom) => { const c = CARTES[nom]; if (!a && c?.montre) actif = c; if (arret !== a) { arret = a; K.reveil() } }      // nom: the card that goes on, another one may have played since
  // on a touch screen (relais.js): a card starts, or goes on from where it stopped
  api.prend = (nom, voulu) => { const c = CARTES[nom]; if (!c.montre || c.temps >= 1) return api.lance(nom, voulu); actif = c; arret = false; K.reveil() }
  api.fige = nom => { if (actif === CARTES[nom]) actif = null }
  api.ferme = nom => { const c = CARTES[nom]; if (c.montre || actif === c) finit(c) }
  api.lie = (li, nom, survol) => {
    const c = CARTES[nom]; c.photo = li.querySelector('img'); c.i = c.photo.closest('i'); c.svgs = [...c.i.querySelectorAll('.cotes')]; for (const s of c.svgs) s.tel = s.innerHTML; forme(c); let dedans = false; if (!survol) return
    if (c.seule) arrive(li, c)
    li.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch') { if (c.seule && (performance.now() - defile < 250 || actif === c && !c.calme)) return; dedans = true; if (actif) finit(actif); api.lance(nom, () => dedans) } })
    li.addEventListener('pointerleave', () => { dedans = false; if (!c.seule) api.ferme(nom) }); if (!c.seule && li.matches(':hover')) { dedans = true; api.lance(nom, () => dedans) }      // the mouse was there before the scenes
  }
  // it plays once when its middle comes to the middle of the screen, and again if it has been out of sight. The mouse does not cut it short, and a card that slides under a still mouse does not start before its place
  let defile = 0
  function arrive(li, c) {
    let la = false, lu = false; addEventListener('scroll', () => defile = performance.now(), { passive: true })
    new IntersectionObserver(l => { la = l.at(-1).intersectionRatio >= .5; if (!la || lu || c.montre || actif === c) return; lu = true; if (actif) finit(actif); api.lance(c.nom, () => la || (lu = false)) }, { rootMargin: '-10% 0px -45%', threshold: .5 }).observe(li)
    new IntersectionObserver(l => { if (!l.at(-1).isIntersecting) { lu = false; api.ferme(c.nom) } }).observe(li)
  }
  // the last card goes with the page, down and up: u is how far the page has come, reached with a little delay
  let suivi = null
  api.suit = async (li, nom, tour) => {      // tour: on a touch screen it waits for its turn (relais.js), and comes apart while it is whole in sight
    const c = await monte(nom); c.x = (c.im = document.createElement('canvas')).getContext('2d'); c.photo.after(c.im); c.u = c.but = 0; suivi = c; let vue = false, libre = !tour
    const lit = () => { if (!vue || !libre) return; const r = li.getBoundingClientRect(), H = innerHeight, reste = document.documentElement.scrollHeight - H - scrollY, fin = Math.max(tour ? 66 : (H - r.height) / 2 - .06 * H, r.top - reste + 20), debut = Math.max(H - (tour ? 1 : .8) * r.height, fin + (tour ? 200 : 260)); c.but = clamp((debut - r.top) / (debut - fin)); if (!c.montre) c.u = c.but; K.reveil() }
    new IntersectionObserver(l => { vue = l.at(-1).isIntersecting; if (vue) { mesure(c); lit() } else { c.i.classList.remove('vit'); c.montre = false; c.but = c.u; c.im.width = c.im.height = 0 } }, { rootMargin: '10%' }).observe(li); addEventListener('scroll', lit, { passive: true })
    return { joue() { libre = true; lit() }, arrete() { libre = false; c.but = c.u } }
  }
  const enRoute = () => !!suivi?.im.width && (!suivi.montre || suivi.u !== suivi.but)
  api.taille = () => { for (const n in CARTES) if (CARTES[n].montre) { const c = CARTES[n]; mesure(c); dessine(c, c.u, c.x, c.L, c.H, 1, c.part) } K.reveil() }
  api.avance = dt => {
    if (enRoute()) { const c = suivi; c.u += (c.but - c.u) * (1 - Math.exp(-11 * dt)); if (Math.abs(c.but - c.u) < .0008) c.u = c.but; enChemin = c.montre && c.u !== c.but; dessine(c, c.u, c.x, c.L, c.H, 1, c.part); enChemin = false; if (!c.montre) { c.montre = true; c.i.classList.add('vit') } }
    if (!actif || actif.calme || arret) return
    const c = actif, de = c.de || 0; c.u = de + (1 - de) * (c.lin ? c.temps : sm(0, 1, c.temps)); enChemin = c.montre && c.temps < 1; dessine(c, c.u, c.x, c.L, c.H, 1, c.part); enChemin = false; if (c.temps >= 1) { c.calme = true; api.fini?.(c.nom) }
    c.temps = Math.min(1, c.temps + dt / (c.s || 3))
    if (!c.montre) { c.montre = true; for (const e of [c.im, c.photo]) e.style.transition = c.image ? 'opacity .35s' : ''; c.i.classList.add('vit') }
  }
  return api
}
