// Nano, one continuous shot driven by the scroll. The robot is the real CAD (nano.bin, nano.json, built by source/).
// Robot frame, in mm: x forward, y left, z up. Time t is the section number plus how far it has scrolled.
import * as T from './vendor/three.js'

/* ---------- start all network & wasm loads immediately in parallel with WebGL setup ---------- */
let octets = 2700000
async function lireGzip(u, suivi) {
  const r = await fetch(u); if (!r.ok) throw Error(u)
  const tot = +r.headers.get('content-length') || 0; let c = 0
  const ts = new TransformStream({ transform(ch, ctrl) { c += ch.byteLength; suivi?.(c, tot); ctrl.enqueue(ch) } })
  return new Uint8Array(await new Response(r.body.pipeThrough(ts).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
}
const pJson = fetch('nano.json').then(r => { if (!r.ok) throw Error('nano.json'); return r.json() }).then(d => { octets = d.octets || octets; return d })
const pBin = lireGzip('nano.bin', (c, tot) => chargement.va(.06 + .68 * Math.min(1, c / (tot || octets))))
let pGare = null
const fetchGare = () => (pGare ||= fetch('station.bin').then(r => { if (!r.ok) throw Error('station.bin'); return r.arrayBuffer() }))
const pMeshopt = T.MeshoptDecoder.ready

const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)], EN = !!window.__EN
const { clamp, lerp, smoothstep } = T.MathUtils, V3 = T.Vector3, M4 = T.Matrix4, Q4 = T.Quaternion, rad = Math.PI / 180
const doux = matchMedia('(prefers-reduced-motion: reduce)').matches, petit = matchMedia('(pointer: coarse)').matches
const sm = (a, b, t) => smoothstep(t, a, b)

/* ---------- the story: tracks of [time, value]. One smooth curve goes through the keys (monotone cubic): it only rests where two keys are equal ---------- */
const courbe = (T, V) => {
  const n = T.length, h = [], d = [], p = Array(n).fill(0)
  for (let i = 0; i < n - 1; i++) { h[i] = T[i + 1] - T[i]; d[i] = (V[i + 1] - V[i]) / h[i] }
  for (let i = 1; i < n - 1; i++) if (d[i - 1] * d[i] > 0) { const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]; p[i] = (a + b) / (a / d[i - 1] + b / d[i]) }
  let i = 0
  return t => {
    if (t <= T[0]) return V[0]; if (t >= T[n - 1]) return V[n - 1]
    while (i < n - 2 && T[i + 1] < t) i++; while (i > 0 && T[i] > t) i--
    const u = (t - T[i]) / h[i], w = 1 - u
    return V[i] * (1 + 2 * u) * w * w + p[i] * h[i] * u * w * w + V[i + 1] * u * u * (3 - 2 * u) - p[i + 1] * h[i] * u * u * w
  }
}
const piste = (...k) => courbe(k.map(a => a[0]), k.map(a => a[1]))
const BALLE = { x: 440, y: -613.7 }, ICI = BALLE.x + 261, GARE = ICI + 950      // where the orange comes to rest, like a full stop after the word, and where Nano stops to reach it. It stays there to put it on the stand. GARE: its charging plate, straight ahead; everything after happens there
const PLI = { j1: 180, j2: 0, j3: 111.7, j4: -130, j5: -100, j6: -90, j7: 0 }
const P = {
  // joints, in degrees. The arm sets off for the orange while Nano still rolls and its sizes (COTES) are being read. Poses solved on the CAD: the floor and 1.80 m are really reached, and the hand comes straight down with a finger on each side of the orange. The fingers close during the last 25 mm and the hand leaves at once: no stop. The stand is up before the orange comes over it
  j1: piste([2.902, 180], [3.563, 0], [5.7, 0], [5.98, 180], [6.83, 180], [7.09, 0], [10.52, 0], [10.7, 180]),
  j2: piste([.4, 0], [1.738, -90], [2.884, -90], [3.549, 0], [5.74, 0], [5.87, -90], [5.96, -90], [6.12, 0], [6.7, 0], [6.85, -90], [6.93, -90], [7.05, 0]),
  j3: piste([.883, 111.7], [2.218, 77.85], [2.277, 74], [2.351, 69.72], [2.444, 65.06], [2.547, 60.92], [2.647, 58.01], [2.75, 56.22], [2.811, 58.01], [2.854, 60.92], [2.892, 65.06], [2.925, 69.72], [3.23, 24.79], [3.417, -33.09], [3.549, -58.25], [3.618, -57.58], [3.673, -55.03], [3.74, -48], [3.97, -48], [4.26, 24], [5.66, 24], [5.81, 102], [5.94, 80], [6.07, 111.7], [6.75, 111.7], [6.87, 80], [6.99, 102], [7.12, 73.2], [7.96, 73.2], [8.3, 89.26], [8.37, 80.79], [8.42, 73.92], [8.48, 66.52], [8.53, 66.52], [8.6, 69.66], [8.72, 74.8], [8.76, 74.8], [9.02, 73.2], [10.52, 73.2], [10.7, 111.7]),
  j4: piste([.883, -130], [2.218, -121.06], [2.277, -123], [2.351, -124.5], [2.444, -125.53], [2.547, -126.03], [2.647, -126.17], [2.75, -125.1], [2.811, -126.17], [2.854, -126.03], [2.892, -125.53], [2.925, -124.5], [3.23, -130.09], [3.417, -92.64], [3.549, -42.98], [3.618, -29.81], [3.673, -24.4], [3.74, -31.5], [3.97, -31.5], [4.26, -46], [5.66, -46], [5.81, -124], [5.94, -118], [6.07, -130], [6.75, -130], [6.87, -118], [6.99, -124], [7.12, -105.9], [7.96, -105.9], [8.3, -76.85], [8.37, -64.41], [8.42, -55.07], [8.48, -44.69], [8.53, -44.69], [8.6, -59.71], [8.72, -90.45], [8.76, -90.45], [9.02, -105.9], [10.52, -105.9], [10.7, -130]),
  j5: piste([.883, -100], [2.218, -46.79], [2.277, -41], [2.351, -35.22], [2.444, -29.52], [2.547, -24.89], [2.647, -21.84], [2.75, -21.12], [2.811, -21.84], [2.854, -24.89], [2.892, -29.52], [2.925, -35.22], [3.23, 24.94], [3.417, 93.25], [3.549, 105.23], [3.618, 93.39], [3.673, 87.93], [3.74, 89.5], [3.97, 89.5], [4.26, 0], [5.66, 0], [5.81, 10], [5.94, -52], [6.07, -100], [6.75, -100], [6.87, -52], [6.99, 10], [7.12, 42.7], [7.96, 42.7], [8.3, -12.4], [8.37, -16.38], [8.42, -18.85], [8.48, -21.84], [8.53, -21.84], [8.6, -9.94], [8.72, 15.65], [8.76, 15.65], [9.02, 42.7], [10.52, 42.7], [10.7, -100]),
  j6: piste([.883, -90], [2.036, 0], [3.096, 0], [3.495, 90], [4.03, 90], [4.2, 0], [5.94, 0], [6.07, -90], [6.75, -90], [6.87, 0], [7.96, 0], [8.22, 90], [8.8, 90], [9.02, 0], [10.52, 0], [10.7, -90]),
  j7: piste([1.441, 0], [2.185, 84], [2.544, 84], [2.767, 62], [3.75, 62], [3.8, 80], [4.03, 80], [4.16, 26], [5.94, 26], [6.07, 0], [6.75, 0], [6.87, 26], [7.96, 26], [8.22, 84], [8.48, 84], [8.53, 67], [8.84, 67], [9.02, 26], [10.52, 26], [10.7, 0]),
  // base on the floor
  x: piste([0, 0], [1.3, ICI], [5.98, ICI], [6.34, GARE]), vx: piste([5.7, ICI], [6.04, GARE]), y: piste([.06, 0], [.6, -70], [1.2, 0]), cap: piste([0, 0], [.5, -17], [1.12, 0], [7.36, 0], [7.92, 360]),
  suit: piste([0, 0], [.02, 0], [.7, 1]),                                                     // 1: the camera follows the robot right away
  lettres: piste([0, 1], [.62, 0], [11.36, 0], [11.88, 1]),                                // they sink into the floor, and at the end they come back up
  bleu: piste([3.97, 0], [4.3, 1], [11.5, 1], [11.86, 0]), encre: piste([4.1, 0], [4.13, 1], [11.66, 1], [11.7, 0]),
  e: piste([3.95, 0], [4.26, 1], [5.6, 1], [5.601, 0]),                                          // the whole robot opens; it closes again body by body (ferme, claque, visse)
  verre: piste([9.04, -60], [9.52, 1420], [9.74, 1420], [9.98, -60]),      // verre: height of the line under which the robot is glass
  // what Nano sees: the room goes dark, the LiDAR sweeps, the depth camera fills the volumes while Nano turns, the hand camera finds the mug
  nerf: piste([9.08, 0], [9.36, 1], [9.74, 1], [9.9, 0]), nuit: piste([6.86, 0], [7.14, 1], [9.74, 1], [9.98, 0]), balaye: piste([7.1, 0], [7.34, 1]), nuage: piste([8.8, 1], [9.0, 0]),
  oeil: piste([7.32, 0], [7.4, 1], [7.88, 1], [7.96, 0]), oeilMain: piste([8.1, 0], [8.2, 1], [8.44, 1], [8.52, 0]), mug: piste([8.2, 0], [8.4, 1], [8.76, 1], [8.88, 0]),
  gare: piste([5.8, 0], [5.98, 1], [6.76, 1], [6.88, 0]), onde: piste([6.31, 0], [6.36, 1], [6.74, 1], [6.82, 0]), charge: piste([6.34, 0], [6.4, .08], [6.6, .92], [6.66, 1]),      // the charging station, the current, and how full Nano is (the ring on the floor and the counter)
  k: piste([9.96, 0], [10.5, 1], [10.76, 1], [11.62, 0]),
  socle: piste([3.252, 0], [3.549, 1], [3.96, 1], [4.13, 0]),                                       // the stand, as high as the hand can put something down
}
// « Conçu pour durer »: Nano rises as it opens, and is put together in the air: every body slams home at once, like a door (ferme, at CLAQUE), the four wheels
// snap on one after the other (ROUE_T), the screws drive in from the base up (visse). Only then, locked in one block, it drops (LACHE) and lands with all its
// weight at VERROU: no jump before, no rebound after. The shockwave (onde), one kick of the camera (choc) and of the title (ressort) take the hit
const BOND = 3.99, FRONT = 4.27, CLAQUE = 4.42, LACHE = 5.4, VERROU = 5.46, HAUT = 190, TOURS = 6, ROUE_T = [4.93, 4.98, 5.03, 5.08]
const ferme = t => { const u = clamp((t - FRONT) / (CLAQUE - FRONT), 0, 1); return u ** 2.2 }      // leaves the top at once and lands at full speed
const claque = (b, t) => clamp((t - ROUE_T[b.roueN] + .1) / .1, 0, 1) ** 3
const visse = (b, t) => clamp((t - 4.9 - .28 * (1 - b.dE) - .04 * b.h) / .12, 0, 1)
const jaillit = u => u <= 0 ? 0 : u >= 1 ? 1 : sm(0, 1, u ** .8)
const enAir = t => t <= BOND || t >= VERROU ? 0 : HAUT * (t < LACHE ? sm(BOND, FRONT + .04, t) : 1 - ((t - LACHE) / (VERROU - LACHE)) ** 2)      // up while it opens, then gravity alone
const secousse = (t, d, n) => { const u = (t - VERROU) / d; return u <= 0 || u >= 1 ? 0 : Math.exp(-4 * u) * Math.sin(u * n * Math.PI) * (1 - u) }
const choc = t => secousse(t, .15, 2), ressort = t => secousse(t, .15, 3)
const FIN = 12

/* ---------- the camera: what to look at, from where, how much must fit, and in which part of the screen ---------- */
// t, target, azimuth, elevation, width and height to fit, then screen area [x0 y0 x1 y1] in landscape and in portrait
const L0 = [0, 0, 1, 1], LD = [.42, .07, .97, .95], PH = [.04, .04, .96, .62], LM = [.2, .09, .86, .92], PM = [.05, .08, .95, .82]      // LM, PM: no text on the screen, Nano takes the middle
const CAM = [
  { t: 0, c: 'point', az: -90, el: 3, a: [.06, .08, .94, .84], p: [.06, .08, .95, .78] },
  { t: .01, c: 'point', az: -90, el: 3, a: [.06, .08, .94, .84], p: [.06, .08, .95, .78] },
  { t: .72, c: [0, -90, 370], az: -47, el: 13, w: 1240, h: 1080, a: LM, p: PM, m: { c: [60, -40, 370], w: 1480 } },      // three quarters: height, length and width read at once
  { t: 1.36, c: [-35, -170, 370], az: -39, el: 13, w: 1240, h: 1050, a: LM, p: PM, m: { c: [50, -130, 370], w: 1530 } },
  { t: 2.1, c: [-60, -230, 370], az: -34, el: 13, w: 1190, h: 960, a: LM, p: PM, m: { c: [40, -200, 370], w: 1560 } },
  { t: 2.8, c: [-90, -270, 345], az: -30, el: 12, w: 1200, h: 900, a: LM, p: PM, m: { c: [20, -240, 345], w: 1580 } },
  { t: 3.36, c: [90, -30, 930], az: -52, el: 7, w: 1500, h: 2160, a: [.38, .07, .88, .95], p: [.03, .04, .78, .62] },
  { t: 3.72, c: [130, 0, 970], az: -60, el: 5, w: 1500, h: 2140, a: [.38, .07, .88, .95], p: [.03, .04, .78, .62] },
  { t: 3.95, c: [130, 0, 970], az: -68, el: 5, w: 1500, h: 2140, a: [.38, .07, .88, .95], p: [.03, .04, .78, .62] },
  { t: 4.22, c: [420, 0, 1130], az: -66, el: 10, w: 2450, h: 2620, a: [.31, .02, 1.09, .97], p: [.02, .05, .98, .86], f: 30, m: { c: [400, 0, 1080], w: 2050, h: 2700 } },      // the top of the leap: no rest there either
  { t: 4.64, c: [220, 0, 790], az: -61, el: 9, w: 1600, h: 1800, a: LD, p: [.04, .05, .96, .72], f: 28 },
  { t: 5.34, c: [200, 0, 775], az: -57, el: 7, w: 1500, h: 1760, a: LD, p: PH, f: 26 },
  { t: 5.47, c: [200, 0, 775], az: -57, el: 7, w: 1500, h: 1760, a: LD, p: PH, f: 26 },      // still during the fall, then closer
  { t: 5.635, c: [200, 0, 690], az: -56, el: 7, w: 1500, h: 1560, a: LD, p: PH, f: 26 },
  { t: 5.68, c: [200, 0, 690], az: -56, el: 7, w: 1500, h: 1560, a: LD, p: PH, f: 26 },
  { t: 5.86, c: [90, -60, 600], az: -48, el: 11, w: 1560, h: 1560, a: LD, p: PH, f: 24 },
  { t: 6.08, c: [-230, 0, 350], az: -44, el: 15, w: 1660, h: 1120, a: LD, p: PH, f: 24 },
  { t: 6.42, c: [0, 0, 330], az: -37, el: 16, w: 1300, h: 1000, a: LD, p: PH, f: 24 },
  { t: 6.7, c: [0, 0, 330], az: -34, el: 16, w: 1300, h: 1000, a: LD, p: PH, f: 24 },
  { t: 6.93, c: [20, 0, 640], az: -42, el: 13, w: 1560, h: 1640, a: LD, p: PH, f: 24 },
  { t: 7.2, c: [260, 200, 420], az: -56, el: 33, w: 4700, h: 3300, a: [.26, .02, 1.04, 1], p: [-.12, .03, 1.12, .6], f: 30 },
  { t: 7.94, c: [260, 200, 520], az: -50, el: 25, w: 4600, h: 3100, a: [.26, .02, 1.04, 1], p: [-.12, .03, 1.12, .6], f: 30 },
  { t: 8.24, c: [400, 0, 830], az: -60, el: 14, w: 1500, h: 1350, a: LD, p: PH, f: 26, m: { c: [330, 0, 700], w: 1500, h: 1600 } },
  { t: 8.5, c: [500, 0, 840], az: -64, el: 12, w: 1050, h: 960, a: LD, p: PH, f: 26, m: { c: [380, 0, 760], w: 1240, h: 1400 } },
  { t: 8.74, c: [380, 0, 740], az: -60, el: 11, w: 1500, h: 1560, a: LD, p: PH, f: 26, m: { c: [330, 0, 680], w: 1450, h: 1650 } },
  { t: 9.3, c: [130, 0, 655], az: -34, el: 6, w: 1150, h: 1420, a: LD, p: PH, f: 22 },
  { t: 9.8, c: [130, 0, 655], az: -58, el: 8, w: 1150, h: 1420, a: LD, p: PH, f: 22 },
  { t: 10.44, c: 'plat', az: -90, el: 89.5, a: [.03, .14, .97, .915], p: [.04, .17, .96, .915] },
  { t: 10.76, c: 'plat', az: -90, el: 89.5, a: [.03, .14, .97, .915], p: [.04, .17, .96, .915] },
  { t: 11.6, c: [-760, 0, 380], az: -80, el: 14, w: 3000, h: 1900, a: L0, p: [.02, .06, .98, .9], m: { c: [-320, 0, 720], w: 1750, h: 2400 } },
  { t: 11.95, c: 'mot', az: -90, el: 3, a: [.06, .08, .94, .86], p: [.08, .1, .92, .82] },
  { t: 13, c: 'mot', az: -90, el: 3, a: [.06, .08, .94, .86], p: [.08, .1, .92, .82] },
]

/* ---------- the exploded view: offsets in mm, in the robot frame of the unfolded pose ---------- */
const CHAINE = 's1_4 s1_3 s1_2 s1_1 J1 s2_1 s2_2 J2 s3_1 s3_2 J3 bras bras_2 J4 avant_bras avant_bras_2 J5 poignet J6 paume doigt'.split(' ')
const ECART = [0, 62, 62, 62, 96, 96, 62, 96, 96, 62, 100, 104, 60, 84, 84, 50, 66, 70, 60, 70, 66]
// part name -> [link of the chain it follows, own offset]
const SUIT = [
  [/^s\d_\d|^bras(_2)?$|^avant_bras(_2)?$|^poignet$|^paume$|^doigt$/, f => f, [0, 0, 0]],
  [/^(moteur_j1|mecanisme_j1)/, 'J1', [0, 0, 0]], [/^(moyeu_j1|vis_moyeu_j1|cale)/, 'J1', [-95, 0, 0]], [/^couvercle_j1/, 'J1', [30, -150, 40]],
  [/^(moteur_j2|mecanisme_j2)/, 'J2', [0, 0, 0]], [/^(moyeu_j2|vis_moyeu_j2)/, 'J2', [0, 0, 95]], [/^couvercle_j2/, 'J2', [-60, -150, 0]],
  [/^(moteur_j3|mecanisme_j3)/, 'J3', [0, 210, 0]], [/^(capot_j3|roulement_j3|butee_j3)/, 'J3', [0, -150, 0]], [/^(pivot_j3|embase_j3)/, 'J3', [0, -80, 0]], [/^couvercle_s3|^vis_tambours_s3/, 's3_2', [0, -150, 0]],
  [/^(tiroir_gemini|vis_tiroir)/, 's3_1', [130, 0, -130]], [/^camera_scene/, 's3_1', [190, 0, -190]], [/^(support_hub|vis_hub)/, 's3_1', [-120, 0, 120]], [/^(hub_usb|carte_bras|convertisseur_hub|bornes_s3)/, 's3_1', [-200, 0, 190]],
  [/^vis_s1|^vis_j1s2/, 's1_2', [0, -120, 0]], [/^vis_s2|^vis_j2s3/, 's2_1', [0, -120, 0]], [/^vis_s3/, 's3_2', [0, -120, 0]],
  [/^couvercles_bras|^vis_tambours_bras/, 'bras', [0, -140, 0]], [/^vis_bras/, 'bras_2', [0, -90, 0]], [/^(servo_st3200|bague_j4)/, 'J4', [0, 120, 0]], [/^(capot_j4|disque_j4)/, 'J4', [0, -130, 0]],
  [/^couvercles_avant_bras|^vis_tambours_avant/, 'avant_bras', [0, -140, 0]], [/^vis_avant_bras/, 'avant_bras_2', [0, -90, 0]], [/^servo_j5/, 'J5', [0, 110, 0]], [/^(capot_j5|visserie_poignet)/, 'J5', [0, -120, 0]],
  [/^visserie_paume/, 'paume', [0, -90, 0]], [/^(camera_prise|prise_camera|tiroir_camera)/, 'paume', [50, 0, -110]], [/^gant_fixe/, 'paume', [60, 0, 60]], [/^gant_mobile/, 'doigt', [60, 0, 60]], [/^visserie_doigt/, 'doigt', [0, -90, 0]],
]
// base: everything goes straight up in layers, or straight out along an axle. offset, then distance to the side (away from the middle)
const BASE = [
  [/^visserie_socle/, [0, 0, -135]], [/^chassis/, [0, 0, -75]], [/^lest/, [0, 0, 0]], [/^cassette/, [0, 0, 0]],
  [/^roue/, [0, 0, 0], 330], [/^essieu/, [0, 0, 0], 200], [/^palier/, [0, 0, 0], 95], [/^servo_st3215/, [0, 0, 85]], [/^plots/, [0, 0, 45]], [/^lien/, [0, 0, 125]],
  [/^equerre/, [0, 0, 70], 60], [/^axes_pied/, [0, -190, 70]], [/^(berceau|platine)/, [0, 0, 60]], [/^barre_acier/, [0, 0, 60]],
  [/^(porte_fusibles|batterie|fusible)/, [0, 0, 235]], [/^sangles/, [0, 0, 300]], [/^(support_avant_gauche|bornes_charge)/, [0, 110, 60]], [/^prise_charge/, [0, 175, 60]],
  [/^support_arret/, [0, 0, 85]], [/^arret_urgence/, [0, 0, 165]], [/^(embase_lidar|adaptateur)/, [0, 0, 85]], [/^vis_lidar/, [0, 0, 125]], [/^lidar/, [0, 0, 165]], [/^(faisceau|cable_)/, [0, 0, 175]],
]
const MODULE = 150                                                                            // the front and rear wheel modules slide out, all on the plane of the wheels

let bouchee = performance.now()
const _mc = new MessageChannel(), _mq = []
_mc.port1.onmessage = () => { const f = _mq.shift(); if (f) f() }
const souffle = (force, ms = 12) => (force || performance.now() - bouchee > ms) ? new Promise(r => { _mq.push(() => { bouchee = performance.now(); r() }); _mc.port2.postMessage(0) }) : undefined

/* ---------- renderer and light ---------- */
const toile = $('#nano'), rendu = new T.WebGLRenderer({ canvas: toile, antialias: true, alpha: true, powerPreference: 'high-performance' })
rendu.debug.checkShaderErrors = false
rendu.shadowMap.enabled = true; rendu.shadowMap.autoUpdate = false; rendu.shadowMap.type = T.BasicShadowMap; rendu.toneMapping = T.NeutralToneMapping; rendu.setClearColor(0, 0); rendu.localClippingEnabled = true
// soft shadow: 6 blocker + 12 Vogel-disk taps turned per pixel, wider as the caster gets further
T.ShaderChunk.shadowmap_pars_fragment = T.ShaderChunk.shadowmap_pars_fragment.replace(/float depth = textureLod\( shadowMap, shadowCoord\.xy, 0\.0 \)\.r;[\s\S]*?#endif/, `
  float a0 = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2831853, bl = 0., nb = 0.;
  for (int i = 0; i < 6; i++) { float r = sqrt((float(i) + .5) / 6.), th = float(i) * 2.3999632 + a0; float d = textureLod(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r * shadowRadius * 1.4 / shadowMapSize, 0.).r; if (d < shadowCoord.z) { bl += d; nb += 1.; } }
  if (nb > 0.) { float pen = clamp((shadowCoord.z - bl / nb) * 26., .06, 1.) * shadowRadius; shadow = 0.;
    for (int i = 0; i < 12; i++) { float r = sqrt((float(i) + .5) / 12.), th = float(i) * 2.3999632 + a0; shadow += step(shadowCoord.z, textureLod(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r * pen / shadowMapSize, 0.).r); } shadow /= 12.; }`)
const scene = new T.Scene(), cam = new T.PerspectiveCamera(20, 1, 100, 60000), monde = new T.Group(); cam.up.set(0, 0, 1); scene.add(monde)
const cle = new T.DirectionalLight('#fff', 2.3), contre = new T.DirectionalLight('#fff', .9), ciel = new T.HemisphereLight('#fff', '#dfe3ea', .55); scene.add(cle, cle.target, contre, contre.target, ciel); ciel.position.set(0, 0, 1)
cle.castShadow = true; cle.shadow.mapSize.set(petit ? 1024 : 2048, petit ? 1024 : 2048); cle.shadow.radius = petit ? 7 : 15; cle.shadow.bias = -.0004; cle.shadow.normalBias = 1.6; Object.assign(cle.shadow.camera, { left: -1700, right: 1700, top: 1700, bottom: -1700, near: 200, far: 8200 })
{ // studio: big soft boxes around a grey room
  const s = new T.Scene(), pg = new T.PlaneGeometry(1, 1), ms = []
  s.background = new T.Color(.42, .43, .45)
  const box = (w, h, x, y, z, i) => { const mt = new T.MeshBasicMaterial({ color: new T.Color(i, i, i), side: T.DoubleSide }), m = new T.Mesh(pg, mt); ms.push(mt); m.scale.set(w, h, 1); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m) }
  box(16, 16, 0, 0, 20, 5); box(6, 22, -20, -8, 6, 5.5); box(3, 20, 20, -6, 5, 7); box(20, 4, 0, 22, 8, 3); box(30, 30, 0, 0, -20, .5)
  const p = new T.PMREMGenerator(rendu); scene.environment = p.fromScene(s, .035).texture; p.dispose(); pg.dispose(); for (const mt of ms) mt.dispose()
}
await souffle(true)
const uni = { uE: { value: 0 }, uB: { value: 0 }, uV: { value: -60 } }
const mat = (o, ao = 1) => { const m = new T.MeshStandardMaterial(o); m.onBeforeCompile = s => { Object.assign(s.uniforms, uni); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 lum; varying vec2 vLum;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLum = lum;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vLum; uniform float uE, uB;').replace('#include <aomap_fragment>', `
  float lu = mix(vLum.y, vLum.x, uE); lu = mix(1., lu, ${ao.toFixed(2)}); lu = mix(lu, 1., smoothstep(1., 1.2, diffuseColor.r)); reflectedLight.indirectDiffuse *= lu * mix(vec3(1.), vec3(.86, .93, 1.12), uB * (1. - lu)); reflectedLight.indirectSpecular *= lu * lu; reflectedLight.directDiffuse *= mix(.55, 1., lu); reflectedLight.directSpecular *= lu;`) }; return m }
// opaque materials (no discard -> full Early-Z) swapped to cut materials only while the glass scan line is active
const ZV = ['#include <project_vertex>', '#include <project_vertex>\nvZ = (modelMatrix * batchingMatrix * vec4(transformed, 1.)).z;']
const coupee = m => { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vZ;\nvoid main() {').replace(...ZV); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float vZ;\nvoid main() {\nif (vZ < uV) discard;').replace('uniform float uE,', 'uniform float uV, uE,').replace('#include <opaque_fragment>', 'if (uV > -50.) outgoingLight += vec3(1., .42, .16) * exp(-(vZ - uV) / 7.) * 1.6;\n#include <opaque_fragment>') }; return m }
// the nerve signal at a length s of cable: x, the orders leaving the computer (a front and its tail, every 1050 mm); y, the senses coming back (every 1700 mm). k stretches the tail
const uNerf = { uPh: { value: 0 }, uNe: { value: 0 }, uV: uni.uV }
const ONDE_GLSL = 'vec2 ondes(float s, float k) { float a = fract(uPh - s / 1050.) * 1050., b = fract(uPh * .5 + .3 + s / 1700.) * 1700.; return vec2(exp(-a / (120. * k)) + exp((a - 1050.) / 70.), .75 * (exp(-b / (90. * k)) + exp((b - 1700.) / 70.))); }\n'
const vive = m => { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); Object.assign(s.uniforms, uNerf); s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vZ, vS; attribute float nerf; uniform float uV, uPh, uNe;\n' + ONDE_GLSL + 'void main() {').replace('#include <begin_vertex>', '#include <begin_vertex>\nvS = nerf; vec2 no = ondes(nerf, 1.); transformed += objectNormal * (1.3 + uNe * 1.6 * max(no.x, no.y)) * step((batchingMatrix * vec4(position, 1.)).z, uV);').replace(...ZV); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float vZ, vS; uniform float uPh, uNe;\n' + ONDE_GLSL + 'void main() {').replace('uniform float uE,', 'uniform float uV, uE,').replace('#include <opaque_fragment>', 'float vif = smoothstep(uV + 2., uV - 60., vZ); outgoingLight = mix(outgoingLight, diffuseColor.rgb * (.75 + .5 * max(dot(normal, normalize(vViewPosition)), 0.)), vif * .8); float bas = uNe * vif * smoothstep(230., 130., vZ); vec2 no = ondes(vS, 1.) * uNe * vif * (1. - .72 * bas); outgoingLight = mix(mix(outgoingLight * (1. - .5 * uNe * vif), vec3(.16, .13, .36), .74 * bas), vec3(1.2, .78, .44), .85 * clamp(no.x, 0., 1.)); outgoingLight = mix(outgoingLight, vec3(.42, .74, 1.15), clamp(no.y, 0., 1.) * (1. - clamp(no.x, 0., 1.)));\n#include <opaque_fragment>') }; return m }
const MATS_PLEIN = [mat({ roughness: .46 }), mat({ roughness: .38 }), mat({ roughness: .42, metalness: .92 }), mat({ roughness: .5 }, .7)]
const MATS_COUPE = [coupee(mat({ roughness: .46 })), coupee(mat({ roughness: .38 })), coupee(mat({ roughness: .42, metalness: .92 })), vive(mat({ roughness: .5 }, .7))]
const VERRE = new T.MeshBasicMaterial({ color: '#eaf0ff', transparent: true, depthWrite: false }); VERRE.onBeforeCompile = s => { s.uniforms.uV = uni.uV; s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vZ; varying vec3 vN, vP;\nvoid main() {').replace('#include <project_vertex>', ZV[1] + '\nvN = normalMatrix * mat3(batchingMatrix) * normal; vP = -mvPosition.xyz;'); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float vZ; varying vec3 vN, vP; uniform float uV;\nvoid main() {\nif (vZ > uV) discard;').replace('#include <opaque_fragment>', 'float bord = 1. - abs(dot(normalize(vN), normalize(vP))); diffuseColor.a = .022 + .34 * pow(bord, 2.6);\n#include <opaque_fragment>') }

/* ---------- floor: the key light's shadow, plus a soft contact shadow seen from below (cached when static) ---------- */
const sol = new T.Mesh(new T.PlaneGeometry(30000, 30000), new T.ShadowMaterial({ opacity: .16 })); sol.receiveShadow = true; scene.add(sol)
const sombre = new T.Color()
let LOTS = [], niveau = 0      // which index list is drawn: 0 all, 1 from afar (phones), 2 shadows
const NIV_OMBRE = 2, dessine3 = (L, n) => { L._multiDrawStarts = L.niv[n][0]; L._multiDrawCounts = L.niv[n][1] }, niveler = n => { for (const L of LOTS) dessine3(L, n) }
const contact = (() => {
  const N1 = petit ? 192 : 256, N2 = petit ? 128 : 192, R = 3600, RO = 5400, o = { type: T.HalfFloatType }
  const a = new T.WebGLRenderTarget(N1, N1, o), b = new T.WebGLRenderTarget(N1, N1, o), c = new T.OrthographicCamera(-R / 2, R / 2, R / 2, -R / 2, 0, 700)
  const a2 = new T.WebGLRenderTarget(N2, N2, o), b2 = new T.WebGLRenderTarget(N2, N2, o), c2 = new T.OrthographicCamera(-RO / 2, RO / 2, RO / 2, -RO / 2, 0, 1700)
  const prof = new T.MeshDepthMaterial({ side: T.DoubleSide }); prof.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace(/gl_FragColor = vec4\( vec3\( 1\.0 - fragCoordZ \), opacity \);/, 'gl_FragColor = vec4(vec3(0.), pow(1. - fragCoordZ, 5.));') }; prof.depthTest = prof.depthWrite = false; prof.transparent = true
  // 9-tap hardware-bilinear Gaussian + smooth border feather so the shadow plane never shows a hard clipped edge
  const flou = new T.ShaderMaterial({
    uniforms: { m: { value: null }, d: { value: new T.Vector2() } },
    vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `varying vec2 u;uniform sampler2D m;uniform vec2 d;void main(){
      float s = texture2D(m, u).a * .10910
        + (texture2D(m, u + d * 1.4733).a + texture2D(m, u - d * 1.4733).a) * .19984
        + (texture2D(m, u + d * 3.4378).a + texture2D(m, u - d * 3.4378).a) * .14071
        + (texture2D(m, u + d * 5.4030).a + texture2D(m, u - d * 5.4030).a) * .07484
        + (texture2D(m, u + d * 7.3692).a + texture2D(m, u - d * 7.3692).a) * .03006;
      vec2 b = smoothstep(0., .12, min(u, 1. - u));
      gl_FragColor = vec4(0., 0., 0., s * b.x * b.y);}`,
    depthTest: false, depthWrite: false, blending: T.NoBlending
  })
  const ombre = new T.MeshDepthMaterial({ side: T.DoubleSide, transparent: true, depthTest: false, depthWrite: false, blending: T.CustomBlending, blendEquation: T.MaxEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor }); ombre.onBeforeCompile = s => { s.uniforms.pente = { value: new T.Vector2(-1500 / 3900, 2600 / 3900) }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec2 pente; varying float haut;').replace('#include <project_vertex>', '#include <project_vertex>\nhaut = -mvPosition.z; gl_Position = projectionMatrix * vec4(mvPosition.xy + pente * haut, mvPosition.z, 1.);'); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float haut;\nvoid main() {').replace(/gl_FragColor = vec4\( vec3\( 1\.0 - fragCoordZ \), opacity \);/, 'gl_FragColor = vec4(0., 0., 0., haut < 0. ? 0. : mix(1., .42, clamp(haut / 1300., 0., 1.)));') }
  const plein = new T.Mesh(new T.PlaneGeometry(2, 2), flou), sc = new T.Scene(), cc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); plein.frustumCulled = false; sc.add(plein)
  const nappe = new T.Mesh(new T.PlaneGeometry(R, R), new T.MeshBasicMaterial({ map: a.texture, transparent: true, depthWrite: false, opacity: .5 })); nappe.renderOrder = 1; scene.add(nappe)
  const douce = new T.Mesh(new T.PlaneGeometry(RO, RO), new T.MeshBasicMaterial({ map: a2.texture, transparent: true, depthWrite: false })); scene.add(douce); for (const m of [nappe, douce]) { m.scale.x = -1; m.material.side = T.DoubleSide }
  const pas1 = [1.4 * N1 / 512, 1.5 * N1 / 512], pas2 = [1.0 * N2 / 256, 1.9 * N2 / 256]
  let lx1 = 1e9, ly1 = 1e9, lx2 = 1e9, ly2 = 1e9, ok1 = false, ok2 = false, tour = false
  const tire = (mat, ca, A, B, N, x, y, pas) => {
    ca.position.set(x, y, 0); ca.up.set(0, 1, 0); ca.lookAt(x, y, 100); ca.updateMatrixWorld()
    scene.overrideMaterial = mat; rendu.setRenderTarget(A); rendu.clear(); rendu.render(scene, ca); scene.overrideMaterial = null
    for (const r of pas) {
      flou.uniforms.m.value = A.texture; flou.uniforms.d.value.set(r / N, 0); rendu.setRenderTarget(B); rendu.render(sc, cc)
      flou.uniforms.m.value = B.texture; flou.uniforms.d.value.set(0, r / N); rendu.setRenderTarget(A); rendu.render(sc, cc)
    }
  }
  return {
    sale() { ok1 = ok2 = false },
    voir(x, y, force, portee, teinte, poseSale, ferme, tout) {
      if (poseSale) ok1 = ok2 = false
      const f1 = force > .01, f2 = portee > .01
      nappe.material.opacity = force; douce.material.opacity = portee; douce.material.color.copy(teinte)
      let maj1 = f1 && (!ok1 || Math.abs(x - lx1) > 1.5 || Math.abs(y - ly1) > 1.5)
      let maj2 = f2 && (!ok2 || Math.abs(x - lx2) > 1.5 || Math.abs(y - ly2) > 1.5)
      if (petit && !tout && maj1 && maj2) { if (tour = !tour) maj1 = false; else maj2 = false; sale = true }      // a phone draws the two floor shadows in turn
      if (maj1 || maj2) {
        const v = sol.visible, sh = rendu.shadowMap.autoUpdate, w3 = LOTS[3] && LOTS[3].visible
        sol.visible = nappe.visible = douce.visible = rendu.shadowMap.autoUpdate = false
        if (ferme && LOTS[3]) LOTS[3].visible = false
        niveler(2)
        if (maj1) { nappe.position.set(x, y, 1); tire(prof, c, a, b, N1, x, y, pas1); lx1 = x; ly1 = y; ok1 = true }
        if (maj2) { douce.position.set(x, y + 260, .5); tire(ombre, c2, a2, b2, N2, x, y + 260, pas2); lx2 = x; ly2 = y; ok2 = true }
        rendu.setRenderTarget(null); rendu.shadowMap.autoUpdate = sh; sol.visible = v; niveler(niveau)
        if (LOTS[3]) LOTS[3].visible = w3
      }
      nappe.visible = f1; douce.visible = f2
    }
  }
})()

/* ---------- the word: n, a, n drawn with the ring's own radii; the robot is the o ---------- */
const RG = { cz: 462, R: 309, r: 213 }, EP = RG.R - RG.r, ESP = 104, LN = 540
const lettres = new T.Group(); monde.add(lettres)
const matL = new T.MeshStandardMaterial({ color: '#c6cad3', roughness: .42, clippingPlanes: [new T.Plane(new V3(0, 0, 1), 0)], clipShadows: true })      // cut at the floor: a letter can come up through it
const extr = s => { const g = new T.ExtrudeGeometry(s, { depth: 88, bevelEnabled: true, bevelThickness: 12, bevelSize: 10, bevelOffset: -10, bevelSegments: 3, curveSegments: 32 }); g.translate(0, 0, -44); g.rotateX(Math.PI / 2); return g }
function dessine() {
  const H = 2 * RG.R, n = new T.Shape(), Ro = LN / 2, Ri = Ro - EP, h = H - Ro
  n.moveTo(0, 0); n.lineTo(EP, 0); n.lineTo(EP, h); n.absarc(Ro, h, Ri, Math.PI, 0, true); n.lineTo(LN - EP, 0); n.lineTo(LN, 0); n.lineTo(LN, h); n.absarc(Ro, h, Ro, 0, Math.PI - Math.acos((Ro - EP) / Ro), false); n.lineTo(EP, H); n.lineTo(0, H); n.lineTo(0, 0)
  const a = new T.Shape(), R = RG.R, an = Math.acos((R - EP) / R); a.moveTo(2 * R, 0); a.lineTo(2 * R, 2 * R); a.lineTo(2 * R - EP, 2 * R); a.absarc(R, R, R, an, 2 * Math.PI - an, false); a.lineTo(2 * R - EP, 0); a.lineTo(2 * R, 0); const trou = new T.Path(); trou.absarc(R, R, RG.r, 0, Math.PI * 2, true); a.holes.push(trou)
  const gn = extr(n), ga = extr(a); return ['n', 'a', 'n'].map(k => { const m = new T.Mesh(k === 'n' ? gn : ga, matL); m.castShadow = m.receiveShadow = true; m.userData.l = k === 'n' ? LN : 2 * RG.R; lettres.add(m); return m })
}
const LET = dessine(); let MOT = { c: [0, 0, 0], w: 1, h: 1 }, POINT = MOT      // the word alone, and the same, still in the middle of the screen, with room for the orange at its end
function compose(portrait) {
  const bas = RG.cz - RG.R, w = LET.map(m => m.userData.l), go = -RG.R
  if (portrait) { const x3 = go - ESP - w[2], pas = 2 * RG.R + 190, x1 = x3; LET[2].position.set(x3, 0, bas); LET[0].position.set(x1, 0, bas + pas); LET[1].position.set(x1 + w[0] + ESP, 0, bas + pas); MOT = { c: [(x3 + RG.R) / 2, 0, (bas + pas + 2 * RG.R) / 2], w: RG.R - x3, h: bas + pas + 2 * RG.R } }
  else { let x = go; for (const i of [2, 1, 0]) { x -= ESP + w[i]; LET[i].position.set(x, 0, bas) } MOT = { c: [(x + RG.R) / 2, 0, 400], w: RG.R - x, h: 800 } }
  POINT = { ...MOT, w: 2 * Math.max(MOT.w / 2, (BALLE.x + 33 - MOT.c[0]) * 1.03) }
  for (const m of LET) m.userData.z = m.position.z
}

/* ---------- props: an orange and a stand 1.80 m high, that comes up out of the floor ---------- */
const ecorce = (() => {      // peel, stem and navel, so that one can see it roll
  const c = (l, h) => Object.assign(document.createElement('canvas'), { width: l, height: h }), a = c(256, 128), b = c(256, 128), x = a.getContext('2d'), y = b.getContext('2d'); let g = 7; const al = () => (g = g * 16807 % 2147483647) / 2147483647
  x.fillStyle = '#ff6a13'; x.fillRect(0, 0, 256, 128); y.fillStyle = '#808080'; y.fillRect(0, 0, 256, 128)
  for (let i = 0; i < 480; i++) { const v = Math.acos(1 - 2 * al()) / Math.PI * 128, e = 1 / Math.max(.12, Math.sin(v / 128 * Math.PI)), u = al() * 256, r = .6 + al() * .65; x.fillStyle = al() < .5 ? '#f25d0826' : '#ff842e30'; x.beginPath(); x.ellipse(u, v, r * 2.4 * e, r * 2.4, 0, 0, 7); x.fill(); y.fillStyle = '#5c5c5c'; y.beginPath(); y.ellipse(u, v, r * e, r, 0, 0, 7); y.fill() }
  x.fillStyle = '#d9540a'; x.fillRect(0, 6.5, 256, 2.5); x.fillStyle = '#4c7a34'; for (let u = 0; u < 256; u++) x.fillRect(u, 0, 1, 4.25 + 2 * Math.sin(u / 256 * Math.PI * 10)); x.fillStyle = '#8c5a2b'; x.fillRect(0, 0, 256, 2.25); x.fillStyle = '#c94f0a'; x.fillRect(0, 124.5, 256, 3.5)
  const map = new T.CanvasTexture(a), bump = new T.CanvasTexture(b); map.colorSpace = T.SRGBColorSpace; map.anisotropy = bump.anisotropy = 4; return { map, bumpMap: bump, bumpScale: .6, roughness: .5 }
})()
const orange = new T.Mesh(new T.SphereGeometry(33, 28, 20).rotateX(Math.PI / 2), new T.MeshStandardMaterial(ecorce)); orange.castShadow = orange.receiveShadow = true; monde.add(orange)
const colonne = new T.Mesh(new T.BoxGeometry(150, 150, 1800).translate(0, 0, -900), new T.MeshStandardMaterial({ color: '#f3f2ef', roughness: .5, clippingPlanes: [new T.Plane(new V3(0, 0, 1), 0)], clipShadows: true })); colonne.castShadow = colonne.receiveShadow = true; monde.add(colonne)

// the opening's fall, in real time: from above the frame onto the shoulder of a letter, then over to the floor beside Nano, where it rolls to a stop. 0 is the hit on the letter
const POSEE = new Q4().setFromEuler(new T.Euler(.75, .35, 0)), CHUTE = { l: [], de: 0, fin: 1, z0: 0, vz: 0, lettre: 2, dx: 1, dy: 0 }, G_CHUTE = 7000, axeB = new V3()
function prepareChute(haut) {
  const L = CHUTE.lettre = portrait ? 0 : 2, m = LET[L].position, R = LN / 2, f = 9 * rad, pas = 1 / 240
  const x0 = m.x + R + (R + 33) * Math.sin(f), y0 = -52, z0 = m.z + 2 * RG.R - R + (R + 33) * Math.cos(f), dx = BALLE.x - x0, dy = BALLE.y - y0, D = Math.hypot(dx, dy)
  const h = Math.max(780, haut - z0), V = Math.sqrt(2 * G_CHUTE * h)
  const distV = v => { let d = 0, z = z0, vz = V * .5, sol = false; for (let n = 0; n < 2400 && v > 0; n++) { d += v * pas; if (sol) v -= 640 * pas; else { vz -= G_CHUTE * pas; z += vz * pas; if (z < 33) { z = 33; vz *= -.5; v *= .86; if (vz < 240) sol = true } } } return d }
  const joue = v => { const l = []; let d = 0, z = z0, vz = V * .5, a = 0, sol = false; for (let n = 0; n < 2400 && v > 0; n++) { l.push([d, z, a]); d += v * pas; a += v * pas / 33 * (sol ? 1 : .45); if (sol) v -= 640 * pas; else { vz -= G_CHUTE * pas; z += vz * pas; if (z < 33) { z = 33; vz *= -.5; v *= .86; if (vz < 240) sol = true } } } return l }
  let a = 50, b = 6000; for (let i = 0; i < 26; i++) { const v = (a + b) / 2; if (distV(v) > D) b = v; else a = v }
  Object.assign(CHUTE, { l: joue(a), de: -Math.sqrt(2 * h / G_CHUTE), x0, y0, z0, dx: dx / D, dy: dy / D }); CHUTE.fin = (CHUTE.l.length - 1) * pas
}
function chute(s, o) {
  const l = CHUTE.l, n = l.length - 1, u = clamp(s * 240, 0, n), i = Math.min(Math.floor(u), n - 1), f = u - i, d = lerp(l[i][0], l[i + 1][0], f)
  if (s >= CHUTE.fin) o.position.set(BALLE.x, BALLE.y, 33)
  else o.position.set(CHUTE.x0 + CHUTE.dx * d, CHUTE.y0 + CHUTE.dy * d, s < 0 ? CHUTE.z0 + G_CHUTE / 2 * (CHUTE.de ** 2 - (s - CHUTE.de) ** 2) : lerp(l[i][1], l[i + 1][1], f))
  o.quaternion.setFromAxisAngle(axeB.set(-CHUTE.dy, CHUTE.dx, 0), lerp(l[i][2], l[i + 1][2], f) - l[n][2] + Math.min(0, s) * 3).multiply(POSEE)
}

/* ---------- what the three sensors see (deferred until vision chapter / background warmup) ---------- */
const degrade = (g, f) => { const p = g.attributes.position, c = new Float32Array(p.count * 4).fill(1); for (let i = 0; i < p.count; i++) c[i * 4 + 3] = f(p.getX(i), p.getY(i), p.getZ(i)); g.setAttribute('color', new T.BufferAttribute(c, 4)); return g }
const verre = () => new T.MeshBasicMaterial({ color: '#fff', vertexColors: true, transparent: true, side: T.DoubleSide, depthWrite: false }), pose3 = (g) => { const m = new T.Mesh(g, verre()); m.renderOrder = 3; monde.add(m); return m }
const champ = (l, a, b) => { const g = new T.CylinderGeometry(1, 0, l, 4, 12, true).rotateY(Math.PI / 4).translate(0, l / 2, 0); g.scale(Math.tan(a / 2 * rad) * l * Math.SQRT2, 1, Math.tan(b / 2 * rad) * l * Math.SQRT2); return pose3(degrade(g, (x, y) => .55 * (1 - y / l) ** 1.3)) }
cam.layers.enable(1)      // light only: kept out of the floor-shadow passes

/* ---------- await parallel downloads & decode ---------- */
const [D, buf] = await Promise.all([pJson, pBin, pMeshopt])
const qM = D.q || { p: 65535, a: 255, n: 127, i: 4 }, qP = qM.p || 65535, qA = qM.a || 255, qN = qM.n || 127, iBytes = qM.i || 4
let vb = new Uint8Array(D.nv * 12), ib = new Uint8Array(D.ni * iBytes), nib = []
T.MeshoptDecoder.decodeVertexBuffer(vb, D.nv, 12, buf.subarray(0, D.ev)); await souffle()
T.MeshoptDecoder.decodeIndexBuffer(ib, D.ni, iBytes, buf.subarray(D.ev, D.ev + D.ei)); await souffle()
{ let o = D.ev + D.ei; for (const v of D.niv) { const x = new Uint16Array(v.ni); T.MeshoptDecoder.decodeIndexBuffer(new Uint8Array(x.buffer), v.ni, 2, buf.subarray(o, o += v.ei)); nib.push(x) } await souffle() }      // the same bodies with fewer triangles (source/niveaux.mjs): seen from afar, and for the shadows

/* ---------- links: the robot folds with its real joints ---------- */
const m43 = a => { const m = new M4(), e = m.elements; for (let c = 0; c < 4; c++) for (let r = 0; r < 3; r++) e[c * 4 + r] = a[c * 3 + r]; e[15] = 1; return m }
const LI = D.liens.map(l => ({ ...l, A: l.A && m43(l.A), B: l.B && m43(l.B), W: new M4(), BL: new M4(), IQ: new Q4() })), rz = new M4()
const nomL = Object.fromEntries(LI.map((l, i) => [l.n, i]))
function pose(q, out) { for (let i = 0; i < LI.length; i++) { const l = LI[i], W = out ? out[i] : l.W; if (l.p < 0) { W.identity(); continue } rz.makeRotationZ((q[l.j] || 0) * l.r * rad); W.copy(out ? out[l.p] : LI[l.p].W).multiply(l.A).multiply(rz).multiply(l.B) } return out }
const REPOS = { j1: 0, j2: 0, j3: 60, j4: -120, j5: 0, j6: 0, j7: 26 }, neuves = () => LI.map(() => new M4()), W0 = pose(REPOS, neuves()), WE = pose({ ...REPOS, j3: 24, j4: -46 }, neuves())

/* ---------- bodies: one batch per material, one matrix per body ---------- */
const C = D.corps.map(b => { const g = D.geo[b.g], loc = m43(b.M), mir = loc.determinant() < 0; if (mir) loc.multiply(new M4().makeScale(1, -1, 1)); const c = new V3(...g.c); if (mir) c.y *= -1; return { ...b, c0: b.c, mat: b.c === '#ff5a1f' ? 3 : b.mat, geo: g, mir, loc, c, R: m43([...[0, 1, 2].map(k => [0, 3, 6].map(r => g.R[r + k] * (mir && r === 3 ? -1 : 1) * (mir && k === 1 ? -1 : 1))).flat(), 0, 0, 0]), e: g.e, off: new V3(), fil: b.f.startsWith('cables_'), M4: new M4() } })
{ // geometry (pre-populated bounds skip Three.js per-vertex scans; unrolled dequantization)
  const uv = new Uint16Array(vb.buffer), i8 = new Int8Array(vb.buffer), idxAll = iBytes === 2 ? new Uint16Array(ib.buffer) : new Uint32Array(ib.buffer)
  let a = 0, i = 0, l1 = 0, l2 = 0; for (const g of D.geo) { g.v0 = a; g.i0 = i; g.l0 = [l1, l2]; a += g.nv; i += g.ni; l1 += g.li[0]; l2 += g.li[1] }
  const cles = new Map(), MB = MATS_PLEIN.map(() => ({ nv: 0, ni: 0, n: 0, l: [] }))
  for (const b of C) { const k = b.g + (b.mir ? 'm' : '') + '/' + b.mat, B = MB[b.mat]; B.n++; if (!cles.has(k)) { cles.set(k, null); B.nv += b.geo.nv; B.ni += b.geo.ni + b.geo.li[0] + b.geo.li[1]; B.l.push([k, b]) } }
  const _pg = new T.PlaneGeometry(1, 1); _pg.computeBoundingBox(); _pg.computeBoundingSphere()
  const Box3 = _pg.boundingBox.constructor, Sphere = _pg.boundingSphere.constructor; _pg.dispose()
  const aoMul = 255 / qA, nMul = 127 / qN, grandSphere = new Sphere(new V3(), 1e5), tmpBox = new Box3(), tmpSph = new Sphere()
  let faits = 0; for (const [m, B] of MB.entries()) {
    const L = B.lot = new T.BatchedMesh(B.n, B.nv, B.ni, MATS_PLEIN[m]); L.castShadow = L.receiveShadow = true; L.frustumCulled = false; L.sortObjects = false; L.perObjectFrustumCulled = false; L.boundingSphere = grandSphere; monde.add(L); LOTS[m] = L
    for (const [k, b] of B.l) {
      await souffle(); chargement.va(.74 + .18 * faits++ / cles.size)
      const g = b.geo, nv = g.nv, sy = b.mir ? -1 : 1, kP = g.s / qP, ox = g.o[0], oy = g.o[1], oz = g.o[2]
      const p = new Float32Array(nv * 3), n = new Int8Array(nv * 4), l = new Uint8Array(nv * 2)
      for (let i = 0, o = g.v0; i < nv; i++, o++) {
        const uo = o * 6, bo = o * 12, i3 = i * 3, i4 = i * 4, i2 = i * 2
        p[i3] = ox + uv[uo] * kP; p[i3 + 1] = sy * (oy + uv[uo + 1] * kP); p[i3 + 2] = oz + uv[uo + 2] * kP
        n[i4] = Math.round(i8[bo + 8] * nMul); n[i4 + 1] = Math.round(sy * i8[bo + 9] * nMul); n[i4 + 2] = Math.round(i8[bo + 10] * nMul)
        l[i2] = Math.round(vb[bo + 6] * aoMul); l[i2 + 1] = Math.round(vb[bo + 7] * aoMul)
      }
      const ix = new Uint16Array(g.ni + g.li[0] + g.li[1]); ix.set(idxAll.subarray(g.i0, g.i0 + g.ni)); ix.set(nib[0].subarray(g.l0[0], g.l0[0] + g.li[0]), g.ni); ix.set(nib[1].subarray(g.l0[1], g.l0[1] + g.li[1]), g.ni + g.li[0])
      if (b.mir) for (let i = 0; i < ix.length; i += 3) { const x = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = x }
      const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(p, 3)); G.setAttribute('normal', new T.BufferAttribute(n, 4, true)); G.setAttribute('lum', new T.BufferAttribute(l, 2, true)); G.setIndex(new T.BufferAttribute(ix, 1))
      const y0 = b.mir ? -(oy + g.s) : oy, y1 = b.mir ? -oy : oy + g.s
      tmpBox.min.set(ox, y0, oz); tmpBox.max.set(ox + g.s, y1, oz + g.s)
      tmpSph.center.set(ox + g.s * .5, (y0 + y1) * .5, oz + g.s * .5); tmpSph.radius = g.s * .87
      G.boundingBox = tmpBox; G.boundingSphere = tmpSph
      const id = L.addGeometry(G), q = L._geometryInfo[id]; cles.set(k, id); q.indexCount = q.count = g.ni      // the lighter lists lie just behind the full one
    }
  }
  const col = new T.Color(); for (const b of C) { b.lot = LOTS[b.mat]; b.id = b.lot.addInstance(cles.get(b.g + (b.mir ? 'm' : '') + '/' + b.mat)); b.lot.setColorAt(b.id, col.set(b.c0)) }
  vb = ib = null; nib.length = 0
  for (const L of LOTS) {      // what multiDraw draws, for each of the three lists
    L._updateDrawParameters(cam, L.geometry, L.material); const n = L._instanceInfo.length
    L.niv = [[L._multiDrawStarts, L._multiDrawCounts], [new Int32Array(n), new Int32Array(n)], [new Int32Array(n), new Int32Array(n)]]
  }
  for (const b of C) { const { indexStart: i0 } = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id)), o = b.lot._multiDrawBytesPerElement, [, n1, n2] = b.lot.niv, g = b.geo; n1[0][b.id] = (i0 + g.ni) * o; n1[1][b.id] = g.li[0]; n2[0][b.id] = (i0 + g.ni + g.li[0]) * o; n2[1][b.id] = g.li[1] }
  for (const L of LOTS) { L.onBeforeShadow = () => dessine3(L, NIV_OMBRE); L.onAfterShadow = () => dessine3(L, niveau) }
}

// lazy height calculation (only used by NANO.va in console / inspection scripts — reads directly from BatchedMesh so vb/ib can be freed)
let CRETE = null
function calcHauteur() {
  if (!CRETE) {
    CRETE = C.filter(b => /^s[23]_\d$/.test(b.f))
    for (const b of CRETE) {
      const { vertexStart: v0, vertexCount: nv } = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id)), pos = b.lot.geometry.attributes.position.array
      const s = new Set(), v = []
      for (let i = 0; i < nv; i++) { const o = (v0 + i) * 3; v.push([pos[o], pos[o + 1], pos[o + 2]]) }
      for (let k = 0; k < 160; k++) { const z = 1 - (k + .5) / 80, r = Math.sqrt(1 - z * z), a = k * 2.3999632, x = Math.cos(a) * r, y = Math.sin(a) * r; let m = -1e9, n = 0; for (let i = 0; i < v.length; i++) { const d = v[i][0] * x + v[i][1] * y + v[i][2] * z; if (d > m) { m = d; n = i } } s.add(n) }
      b.crete = [...s].map(i => v[i])
    }
  }
  let h = 0; for (const b of CRETE) { const [, , a, , , , c, , , , d, , , , f] = b.M4.elements; for (const [x, y, z] of b.crete) h = Math.max(h, a * x + c * y + d * z + f) }
  return h
}

/* ---------- the charging station (source/station.py): built lazily after opening ---------- */
const RJ = 640, VERT = '#4dff9a', gare = new T.Group(), ONDES = [], GARE_CORPS = []; gare.position.x = GARE; gare.visible = false; monde.add(gare)
let gareOK = false, gareCharg = false, BATTERIE = null
function initGareBuf(o) {
  if (gareOK) return; gareOK = true
  const n = new Uint32Array(o, 0, 1)[0], z = 4 + n
  for (const p of JSON.parse(new TextDecoder().decode(new Uint8Array(o, 4, n)))) {
    const v = new Uint16Array(o, z + p.v, p.nv * 4), k = new Int8Array(o, z + p.k, p.nv * 4), xyz = new Float32Array(p.nv * 3); for (let i = 0; i < p.nv; i++) for (let c = 0; c < 3; c++) xyz[i * 3 + c] = p.o[c] + v[i * 4 + c] / 65535 * p.s
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(xyz, 3)); G.setAttribute('normal', new T.BufferAttribute(k, 4, true)); G.setIndex(new T.BufferAttribute(new Uint16Array(o, z + p.i, p.ni), 1))
    const bob = p.n === 'bobine_emettrice', m = new T.Mesh(G, new T.MeshStandardMaterial({ color: p.c, roughness: .55, transparent: true, emissive: bob ? VERT : '#000' })); m.castShadow = m.receiveShadow = !bob; if (/^(boitier|pieds)/.test(p.n)) { m.rotation.z = Math.PI; m.position.set(28, 110, 0) }; if (p.n === 'cable_plaque') continue; if (bob) { m.position.z = 3.2; m.scale.z = .5; gare.bobine = m } else GARE_CORPS.push(m); gare.add(m)
  }
  const fil = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([[8, 0, 5], [60, 0, 3.4], [330, 0, 3.4], [395, 0, 12]].map(p => new V3(...p))), 32, 3.2, 8), new T.MeshStandardMaterial({ color: '#c4c8ce', roughness: .5, transparent: true })); fil.castShadow = true; GARE_CORPS.push(fil); gare.add(fil)
  const cercle = (r0, r1, c, o) => { const m = new T.Mesh(new T.RingGeometry(r0, r1, 180, 1, Math.PI * .75, -2 * Math.PI), new T.MeshBasicMaterial({ color: c, toneMapped: false, transparent: true, opacity: o, depthWrite: false, side: T.DoubleSide })); m.position.z = 5; m.renderOrder = 5; m.layers.set(1); gare.add(m); return m }
  gare.piste = cercle(RJ - 9, RJ + 9, '#fff', .26); gare.jauge = [[9, 1], [20, .24], [38, .13], [62, .07]].map(([l, o]) => { const m = cercle(RJ - l, RJ + l, VERT, o); m.userData.o = o; return m }); gare.tete = new T.Mesh(new T.RingGeometry(0, 24, 32), new T.MeshBasicMaterial({ color: VERT, toneMapped: false, transparent: true, depthWrite: false })); gare.tete.layers.set(1); gare.tete.renderOrder = 6; gare.add(gare.tete)
  for (let i = 0; i < 4; i++) { const m = new T.Mesh(new T.RingGeometry(.93, 1, 80), new T.MeshBasicMaterial({ color: VERT, toneMapped: false, transparent: true, depthWrite: false, side: T.DoubleSide })); m.position.set(-60, 0, 12); m.renderOrder = 4; m.layers.set(1); gare.add(m); ONDES.push(m) }
  // battery glow in the base: fills vertically with charge and breathes gently in emerald green (#4dff9a)
  const bBat = C.find(b => b.f === 'batterie')
  if (bBat) {
    const G = new T.BufferGeometry(), S = bBat.lot.geometry, { indexStart, indexCount } = bBat.lot.getGeometryRangeAt(bBat.lot.getGeometryIdAt(bBat.id))
    G.setAttribute('position', S.attributes.position); G.setAttribute('normal', S.attributes.normal); G.setAttribute('lum', S.attributes.lum); G.setIndex(S.index); G.setDrawRange(indexStart, indexCount)
    const u = { uOn: { value: 0 }, uCh: { value: 0 }, uBat: { value: 0 }, uC: { value: bBat.c }, uZ0: { value: bBat.geo.o[2] }, uH: { value: bBat.geo.e[2] } }
    const corps = new T.Mesh(G, new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2,
      vertexShader: 'uniform float uZ0, uH; attribute vec2 lum; varying vec3 vO; varying float vL, vH; void main() { vL = lum.y; vO = normal; vH = clamp((position.z - uZ0) / uH, 0., 1.); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: 'uniform float uOn, uCh, uBat; varying vec3 vO; varying float vL, vH; void main() { float lim = uCh * 1.12, fill = 1. - smoothstep(lim - .12, lim, vH), front = exp(-abs(vH - uCh) * 26.) * smoothstep(0., .08, uCh) * (1. - smoothstep(.92, 1., uCh)); vec3 o = abs(normalize(vO)); float f = (o.z > .7 ? 1. : o.y > .7 ? .86 : .7) * mix(.68, 1., vL); vec3 c = mix(vec3(.18, .92, .52), vec3(.52, 1., .74), .3 + .5 * uBat) * f + vec3(.45, 1., .72) * front * .55; float a = uOn * fill * (.84 + .14 * uBat); if (a <= .004) discard; gl_FragColor = vec4(c, a); }' }))
    const lueur = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, blending: T.AdditiveBlending,
      vertexShader: 'uniform vec3 uC; uniform float uBat; varying vec2 vU; void main() { vU = position.xy * 2.; vec4 m = modelViewMatrix * vec4(uC, 1.); m.xy += position.xy * (300. + 65. * uBat); gl_Position = projectionMatrix * m; }',
      fragmentShader: 'uniform float uOn, uCh, uBat; varying vec2 vU; void main() { float r = max(0., 1. - length(vU)); gl_FragColor = vec4(.3, 1., .6, r * r * (.24 + .26 * uBat) * uOn * (.2 + .8 * uCh)); }' }))
    for (const m of [corps, lueur]) { m.matrixAutoUpdate = false; m.frustumCulled = false; m.visible = false; m.layers.set(1); monde.add(m) }
    corps.renderOrder = 3; lueur.renderOrder = 4
    BATTERIE = { b: bBat, u, l: [corps, lueur] }
  }
  lastGa = -1
}
function ensureGare() {
  if (gareOK || gareCharg) return
  gareCharg = true
  fetchGare().then(o => { const pose = () => { if ((INTRO.joue || bouge) && t < 5.5) { setTimeout(pose, 150); return } initGareBuf(o); if (P.gare(t) > 0) { sale = true; reveil() } }; pose() }).catch(() => { gareCharg = false })
}
// the ring of the lock
const onde = new T.Mesh(new T.RingGeometry(.965, 1, 96), new T.MeshBasicMaterial({ color: '#fff', transparent: true, depthWrite: false })); onde.layers.set(1); onde.visible = false; onde.renderOrder = 4; monde.add(onde)

/* ---------- where each body goes when the robot opens (computed lazily before ch. 2 or in background) ---------- */
function axeVis(b) {
  const { vertexStart: v0, vertexCount: nv } = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id)), pos = b.lot.geometry.attributes.position.array
  const a = new V3(b.R.elements[0], b.R.elements[1], b.R.elements[2]).normalize(), p = new V3(), q = new V3(); let h = 0, k = 0
  for (let i = 0; i < nv; i++) { const o = (v0 + i) * 3; p.set(pos[o] - b.c.x, pos[o + 1] - b.c.y, pos[o + 2] - b.c.z); const d = p.dot(a), r = q.copy(p).addScaledVector(a, -d).length(); if (d > b.e[0] * .3) h = Math.max(h, r); if (d < -b.e[0] * .3) k = Math.max(k, r) }
  if (k > h) a.negate(); return { a, l: a.clone().transformDirection(b.loc), d: 130 + b.e[0] * 1.6 }
}
const centre = (b, W = WE) => b.c.clone().applyMatrix4(b.loc).applyMatrix4(W[b.l])
let eclateOK = false, VIS_CORPS = []
function ensureEclate() {
  if (eclateOK) return; eclateOK = true
  const parF = {}; for (const b of C) (parF[b.f] ||= []).push(b); const tete = n => ({ J1: 'moteur_j1', J2: 'moteur_j2', J3: 'moteur_j3', J4: 'servo_st3200', J5: 'servo_j5', J6: 'servo_main' })[n] || n
  const Z = {}; let o = new V3(0, 0, 300), av = null; CHAINE.forEach((n, i) => { const c = centre(parF[tete(n)][0]); if (av) o = o.clone().add(c.clone().sub(av).normalize().multiplyScalar(ECART[i] * .74)); Z[n] = o; av = c })
  const inv = LI.map((_, i) => new Q4().setFromRotationMatrix(WE[i]).invert())
  for (const b of C) {
    const c = centre(b); b.C = c; let v = new V3()
    if (b.fil || /^bornes_j/.test(b.f)) v.copy(Z.J2)
    else if (b.f === 'servo_main') v.copy(Z[b.u === 'moteur_j6' ? 'J6' : 'paume']).add(new V3(0, 120, 0))
    else { const s = SUIT.find(r => r[0].test(b.f)); if (s) v.copy(Z[typeof s[1] === 'string' ? s[1] : s[1](b.f)]).add(new V3(...s[2])); else { const r = BASE.find(r => r[0].test(b.f)) || [0, [0, 0, 115]]; v.set(...r[1]); if (r[2]) v.y += Math.sign(c.y) * r[2]; if (/^lest/.test(b.f)) v.z = (c.z - 40.5) * 6; if (Math.abs(c.x) > 203) v.x += Math.sign(c.x) * MODULE } }
    if (/^vis/.test(b.f) && !/socle|platine|lidar|hub|tiroir$/.test(b.f)) { const a = new V3(b.R.elements[0], b.R.elements[1], b.R.elements[2]).transformDirection(b.loc).transformDirection(WE[b.l]); if (Math.abs(a.y) > .7) v.y += Math.sign(c.y || -1) * 60; if (/^vis_s/.test(b.f)) v.y = Math.sign(c.y) * 150 }
    b.roule = /^roue_/.test(LI[b.l].n); b.monde = v.clone(); b.off = b.roule ? v : v.applyQuaternion(inv[b.l]); b.q = b.off.clone()
    b.roueN = b.roule || /^essieu/.test(b.f) ? (c.y > 0 ? 0 : 2) + (c.x > 0 ? 0 : 1) : -1
    if (b.f === 'roue') { b.rayon = new V3(b.c.x, 0, b.c.z - 48); if (b.rayon.length() > 12) b.rayon.setLength(34); else b.rayon = null }
    if (/^vis/.test(b.f) && b.e[0] > 1.15 * b.e[1] && b.e[2] > .6 * b.e[1]) { b.vis = axeVis(b); VIS_CORPS.push(b) }
  }
  const zm = Math.max(...C.map(b => b.C.z)); for (const b of C) { b.dE = b.fil ? .1 : 1 - b.C.z / zm; b.dR = b.C.z / zm; b.h = (Math.sin(b.g * 91.7 + b.C.x) * 43758.5) % 1; b.h -= Math.floor(b.h); b.coque = /^s\d_\d$/.test(b.f) }
}

/* ---------- where each body lies when everything is flat (computed lazily) ---------- */
let feuille = -1, PL = D.plat[0]
function aplat(i) {
  if (feuille === i) return; feuille = i; PL = D.plat[i]; const F = D.faisceau, m = new M4(), K = new M4(), cx = (F.lo[0] + F.hi[0]) / 2, cz = (F.lo[2] + F.hi[2]) / 2, t = PL.s[2]
  const SF = new M4().makeTranslation(PL.s[0], PL.s[1], F.hi[1] + 3).multiply(new M4().makeRotationZ(t ? Math.PI / 2 : 0)).multiply(new M4().makeRotationX(-Math.PI / 2)).multiply(new M4().makeTranslation(-cx, 0, -cz))
  const s = new V3(), r = new M4(), rt = new M4()
  for (let n = 0; n < C.length; n++) {
    const b = C[n]; b.kp ||= new V3(); b.kq ||= new Q4(); const p = PL.p[n]
    if (b.fil) { K.copy(SF).multiply(W0[b.l]).multiply(b.loc).decompose(b.kp, b.kq, s); b.dK = .5 + PL.s[0] / PL.w; continue }
    r.makeRotationZ(p[2] ? Math.PI / 2 : 0).multiply(rt.copy(b.R).transpose()); K.makeTranslation(p[0], p[1], b.e[2] / 2 + .5).multiply(r).multiply(m.makeTranslation(-b.c.x, -b.c.y, -b.c.z)); K.decompose(b.kp, b.kq, s); b.px = p[0]; b.py = p[1]; b.pt = p[2]; b.dK = clamp(.5 + p[0] / PL.w, 0, 1)
  }
}

/* ---------- the screws turn orange while they drive in (updates screws only) ---------- */
const coul = new T.Color()
let teinte = 0
const VIF = new T.Color('#ff5a1f').multiplyScalar(1.3)                                         // above 1 on purpose: the shader then drops the baked shade of the screw's hole
function teinter(t) {
  const v = Math.round(sm(4.08, 4.24, t) * (1 - sm(VERROU, VERROU + .12, t)) * 1000) / 1000
  if (v === teinte) return
  if (v > 0) ensureEclate()
  teinte = v
  for (let i = 0; i < VIS_CORPS.length; i++) { const b = VIS_CORPS[i]; coul.set(b.c0); if (v) coul.lerp(VIF, v); b.lot.setColorAt(b.id, coul) }
}

/* ---------- one frame ---------- */
const m1 = new M4(), m2 = new M4(), p1 = new V3(), q1 = new Q4(), s1 = new V3(1, 1, 1), v1 = new V3(), base = new M4(), basq = new Q4(), axeZ = new V3(0, 0, 1), roues = [1, 1, -1, -1], GL = [-1, 1, 1, -1]
const LOCG = new V3(-166.7, 0, 18.9), etat = { x: 0, y: 0, cap: 0 }, JOINTS = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'], ROUES_K = ['tour_avant_gauche', 'tour_arriere_gauche', 'tour_avant_droite', 'tour_arriere_droite']
const CAM_SCENE = C.find(b => b.f === 'camera_scene'), CAM_PRISE = C.find(b => b.f === 'camera_prise'), LIDAR_B = C.find(b => b.f === 'lidar'), DIR_SCENE = new V3(1, 0, -1).normalize(), DIR_PRISE = new V3(-1, 0, 0), AXE_Y = new V3(0, 1, 0)
const qCur = {}, POSE = { x: 480, y: -18.9, z: 1800 }, adouci = u => u * u * u * (u * (u * 6 - 15) + 10)
// once in the hand, it turns with the hand (precomputed once)
const MAINS = neuves(), mainA = t => { const o = {}; for (const k of JOINTS) o[k] = P[k](t); return pose(o, MAINS)[nomL.paume] }
const MAIN_39 = mainA(3.76).clone(), PRISE_Q = new Q4().setFromRotationMatrix(mainA(2.75)).invert().multiply(POSEE)
let survol = null, coupeActif = false, lastGa = -1, ondePhase = 0, nerfPhase = .2
let pT = -1, pIB = -1, pIL0 = -1, pIL2 = -1, pSV = null, pSE = -1, pFE = -1

/* ---------- what Nano sees: a living room that only exists as points (deferred & zero-alloc raycast) ---------- */
const MUG = { x: 640, y: -24.5, z: 720, r: 36, h: 92 }, PRISE = 8.53
const OBJETS = [      // name, bounding box, the solids it is made of: [box, centre, size] or [cylinder, x, y, z0, z1, r] or [ball, centre, r]
  ['Table', [[470, -450, 0], [1170, 450, 720]], [['b', 820, 0, 706, 700, 900, 28], ...[[500, -420], [500, 420], [1140, -420], [1140, 420]].map(([x, y]) => ['b', x, y, 346, 44, 44, 692]), ['b', 985, 230, 737, 210, 150, 34], ['b', 980, 236, 768, 190, 140, 28]]],
  [EN ? 'Chair' : 'Chaise', [[1340, -270, 0], [1790, 170, 930]], [['b', 1560, -50, 450, 420, 420, 40], ['b', 1765, -50, 700, 40, 420, 460], ...[[1370, -240], [1370, 140], [1755, -240], [1755, 140]].map(([x, y]) => ['b', x, y, 215, 36, 36, 430])]],
  [EN ? 'Sofa' : 'Canapé', [[-1150, 1400, 0], [850, 2280, 860]], [['b', -150, 1800, 230, 1640, 800, 400], ['b', -150, 2170, 560, 1640, 200, 600], ['b', -1060, 1840, 320, 180, 860, 600], ['b', 760, 1840, 320, 180, 860, 600], ['b', -560, 1990, 540, 480, 160, 380], ['b', 250, 1990, 540, 480, 160, 380]]],
  [EN ? 'Plant' : 'Plante', [[-2080, 1420, 0], [-1380, 2120, 1420]], [['c', -1730, 1770, 0, 330, 165], ['c', -1730, 1770, 330, 700, 22], ['s', -1730, 1770, 900, 250], ['s', -1560, 1680, 1120, 170], ['s', -1880, 1880, 1160, 190], ['s', -1740, 1720, 1260, 160]]],
  [EN ? 'Lamp' : 'Lampe', [[1230, 1660, 0], [1650, 2080, 1660]], [['c', 1440, 1870, 0, 24, 150], ['c', 1440, 1870, 24, 1330, 14], ['c', 1440, 1870, 1330, 1650, 205]]],
  [EN ? 'Shelf' : 'Étagère', [[-2300, -900, 0], [-1970, 500, 1500]], [...[40, 400, 760, 1120, 1480].map(z => ['b', -2135, -200, z, 330, 1400, 30]), ['b', -2135, -885, 760, 330, 30, 1470], ['b', -2135, 485, 760, 330, 30, 1470], ['b', -2150, -560, 520, 220, 420, 210], ['b', -2150, 120, 870, 220, 500, 190], ['b', -2150, -300, 1230, 200, 360, 190], ['b', -2150, 200, 180, 240, 380, 250]]],
  ['Mug', [[MUG.x - 36, MUG.y - 36, MUG.z], [MUG.x + 36, MUG.y + 36, MUG.z + MUG.h]], [['c', MUG.x, MUG.y, MUG.z, MUG.z + MUG.h, MUG.r]]],
]
const PIECE = { x0: -2300, x1: 2500, y0: -1900, y1: 2300 }
const NUAGES = [], uVue = { uPx: { value: 1 }, uFin: { value: 1 }, uLoin: { value: 1 }, uMug: { value: 0 }, uTexte: { value: new T.Vector4() }, uObj: { value: new Float32Array(8) } }
function nuage(P0, I0, taille, teinte) {
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P0 instanceof Float32Array ? P0 : new Float32Array(P0), 3)); g.setAttribute('info', new T.BufferAttribute(I0 instanceof Float32Array ? I0 : new Float32Array(I0), 3))
  const front = { value: 0 }, m = new T.Points(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...uVue, uFront: front, uTaille: { value: taille } },
    vertexShader: `attribute vec3 info; uniform float uPx, uFin, uLoin, uMug, uFront, uTaille, uObj[8]; uniform vec4 uTexte; varying vec4 vC;
    void main() {
      float ne = step(info.x, uFront) * (info.z > 5.5 ? step(uMug, position.z) : 1.), neuf = ne * exp(-(uFront - info.x) * 22.); float vu = info.z < 0. ? 0. : uObj[int(info.z + .5)];
      vec3 p = position; p.z += (1. - uFin) * (1. - uFin) * 260. * fract(info.x * 917.3); vec4 e = modelViewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * e;
      vec3 c = ${teinte}; c = mix(c, vec3(1.), max(neuf * .85, vu * .6)); vC = vec4(c, ne * uFin * (info.z < 0. ? .62 : .95) * mix(uLoin, 1., step(info.y, .24)));
      vec2 n = gl_Position.xy / gl_Position.w; vC.a *= mix(.07, 1., smoothstep(uTexte.x, uTexte.y, uTexte.z * n.x + uTexte.w * n.y));
      gl_PointSize = ne * clamp(uTaille * (1. + 1.4 * neuf + .35 * vu) * uPx / -e.z, 1.2, 14.);
    }`,
    fragmentShader: 'varying vec4 vC; void main() { vec2 q = gl_PointCoord - .5; float a = smoothstep(.5, .32, length(q)); if (a <= 0.) discard; gl_FragColor = vec4(vC.rgb, vC.a * a); }' }))
  m.frustumCulled = false; m.layers.set(1); m.renderOrder = 3; m.visible = false; m.position.x = GARE; m.front = front; monde.add(m); NUAGES.push(m); return m
}
let visionOK = false, VUES = null, N_LIDAR = null, N_FOND = null, N_PRES = null, faisceau = null, mug = null, mugM = null, MUG_M = null, MUG_REL = null
const qCap = new Q4(), touche = { d: 0, o: -1 }
let _vBoxes, _vSpheres, _vCyls, _vState = null
function prepRayon() {
  if (_vBoxes) return
  const B = [], S = [], K = []
  OBJETS.forEach((o, i) => {
    for (const p of o[2]) {
      if (p[0] === 'b') B.push(p[1] - p[4] * .5, p[1] + p[4] * .5, p[2] - p[5] * .5, p[2] + p[5] * .5, p[3] - p[6] * .5, p[3] + p[6] * .5, i)
      else if (p[0] === 's') S.push(p[1], p[2], p[3], p[4] * p[4], i)
      else K.push(p[1], p[2], p[3], p[4], p[5] * p[5], i)
    }
  })
  _vBoxes = new Float64Array(B); _vSpheres = new Float64Array(S); _vCyls = new Float64Array(K)
}
function rayon3(ox, oy, oz, dx, dy, dz) {
  const ix = 1 / (dx || 1e-9), iy = 1 / (dy || 1e-9), iz = 1 / (dz || 1e-9)
  let D = 1e9, O = -1
  if (dz) { const d = -oz * iz; if (d > 0 && d < D) D = d }
  if (dx) { let d = (PIECE.x0 - ox) * ix; if (d > 0 && d < D) D = d; d = (PIECE.x1 - ox) * ix; if (d > 0 && d < D) D = d }
  if (dy) { let d = (PIECE.y0 - oy) * iy; if (d > 0 && d < D) D = d; d = (PIECE.y1 - oy) * iy; if (d > 0 && d < D) D = d }
  const B = _vBoxes
  for (let k = 0; k < B.length; k += 7) {
    let u = (B[k] - ox) * ix, w = (B[k + 1] - ox) * ix, a = u < w ? u : w, b = u < w ? w : u
    u = (B[k + 2] - oy) * iy; w = (B[k + 3] - oy) * iy; if (u < w) { if (u > a) a = u; if (w < b) b = w } else { if (w > a) a = w; if (u < b) b = u }
    if (a >= b || b <= 0 || a >= D) continue
    u = (B[k + 4] - oz) * iz; w = (B[k + 5] - oz) * iz; if (u < w) { if (u > a) a = u; if (w < b) b = w } else { if (w > a) a = w; if (u < b) b = u }
    if (a < b && a > 0 && a < D) { D = a; O = B[k + 6] }
  }
  const S = _vSpheres
  for (let k = 0; k < S.length; k += 5) {
    const x = ox - S[k], y = oy - S[k + 1], z = oz - S[k + 2], b = x * dx + y * dy + z * dz, q = b * b - (x * x + y * y + z * z - S[k + 3])
    if (q > 0) { const d = -b - Math.sqrt(q); if (d > 0 && d < D) { D = d; O = S[k + 4] } }
  }
  const K = _vCyls, ca = dx * dx + dy * dy
  for (let k = 0; k < K.length; k += 6) {
    const x = ox - K[k], y = oy - K[k + 1], b = x * dx + y * dy, q = b * b - ca * (x * x + y * y - K[k + 4])
    if (q > 0) {
      let d = 1e9
      const e = (-b - Math.sqrt(q)) / ca, z = oz + dz * e
      if (z > K[k + 2] && z < K[k + 3]) d = e
      else if (dz < 0 && oz > K[k + 3]) { const f = (K[k + 3] - oz) * iz, fx = x + dx * f, fy = y + dy * f; if (fx * fx + fy * fy < K[k + 4]) d = f }
      if (d > 0 && d < D) { D = d; O = K[k + 5] }
    }
  }
  touche.d = D; touche.o = O; return D
}
function visionStep(budgetMs) {
  if (visionOK) return true
  const t0 = performance.now(), hasard = i => { const x = Math.sin(i * 12.9898) * 43758.5453; return x - Math.floor(x) }
  if (!_vState) {
    prepRayon()
    VUES = [champ(1500, 58, 86), champ(420, 52, 52)]; for (const m of VUES) { m.layers.set(1); m.visible = false }
    const M = (b, q) => new V3().copy(b.c).applyMatrix4(m1.copy(pose(q, neuves())[b.l]).multiply(b.loc)), q0 = {}; for (const k of JOINTS) q0[k] = P[k](7.5)
    const li = M(LIDAR_B, q0), oe = M(CAM_SCENE, q0), R0 = Math.hypot(oe.x, oe.y)
    const NL = 1500, A = new Float32Array(NL * 3), I = new Float32Array(NL * 3)
    for (let i = 0; i < NL; i++) { const a = i / NL * 2 * Math.PI, dx = Math.cos(a), dy = Math.sin(a), d = rayon3(li.x, li.y, li.z, dx, dy, 0) * (1 + (hasard(i) - .5) * .006), i3 = i * 3; A[i3] = li.x + dx * d; A[i3 + 1] = li.y + dy * d; A[i3 + 2] = li.z; I[i3] = i / NL; I[i3 + 1] = d / 4000; I[i3 + 2] = touche.o }
    N_LIDAR = nuage(A, I, 19, 'vec3(.3, 1., .6)'); N_LIDAR.o = li
    const NA = petit ? 520 : 860, NE = petit ? 84 : 130
    _vState = { oe, R0, NA, NE, i: 0, A: new Float32Array(NA * NE * 3), I: new Float32Array(NA * NE * 3), n: 0 }
    if (budgetMs > 0 && performance.now() - t0 >= budgetMs) return false
  }
  const st = _vState, { oe, R0, NA, NE, A, I } = st
  while (st.i < NA) {
    const i = st.i++
    for (let j = 0; j < NE; j++) {
      const n = i * NE + j, a = (i + hasard(n) * .5) / NA * 2 * Math.PI, e = lerp(-62, 24, (j + hasard(n + .5) * .5) / NE) * rad
      const ce = Math.cos(e), ca = Math.cos(a), sa = Math.sin(a), dx = ca * ce, dy = sa * ce, dz = Math.sin(e), ox = ca * R0, oy = sa * R0
      const d = rayon3(ox, oy, oe.z, dx, dy, dz) * (1 + (hasard(n + .25) - .5) * .008), x = ox + dx * d, y = oy + dy * d, z = oe.z + dz * d
      if (touche.o < 0 && (x > PIECE.x1 - 60 || y < PIECE.y0 + 60 || z > 1900 || x * x + y * y < 176400 || (y > PIECE.y1 - 60 && x > 200 && x < 1200 && z > 950) || (x < PIECE.x0 + 60 && y < -1050 && y > -1750 && z > 20))) continue
      const p = st.n; A[p] = x; A[p + 1] = y; A[p + 2] = z; I[p] = i / NA; I[p + 1] = clamp((d - 300) / 2700, 0, 1); I[p + 2] = touche.o; st.n = p + 3
    }
    if (budgetMs > 0 && (i & 31) === 31 && performance.now() - t0 >= budgetMs) return false
  }
  N_FOND = nuage(A.subarray(0, st.n).slice(), I.subarray(0, st.n).slice(), 13, 'mix(mix(vec3(1., .5, .2), vec3(1., .86, .36), smoothstep(0., .3, info.y)), vec3(.42, .72, 1.), smoothstep(.25, .85, info.y))')
  const AP = [], IP = []
  for (let i = 0; i < 5200; i++) { const x = 474 + 692 * hasard(i + .1), y = -446 + 892 * hasard(i + .2), r = Math.hypot(x - MUG.x, y - MUG.y); if (r < MUG.r || r > 470 || hasard(i + .3) < r / 520) continue; AP.push(x, y, MUG.z); IP.push(.25 + r / 700, .5, -1) }
  for (let i = 0; i < 2600; i++) { const a = hasard(i + .4) * 2 * Math.PI, z = hasard(i + .6) * MUG.h; AP.push(MUG.x + MUG.r * Math.cos(a), MUG.y + MUG.r * Math.sin(a), MUG.z + z); IP.push(z / MUG.h * .25, 0, 6) }
  N_PRES = nuage(AP, IP, 5, 'mix(vec3(1., .48, .2), vec3(1., .8, .62), step(.4, info.y))')
  faisceau = pose3(degrade(new T.RingGeometry(40, 2700, 40, 1, 0, .8), (x, y) => .55 * (Math.atan2(y, x) / .8) ** 2)); faisceau.layers.set(1); faisceau.visible = false; faisceau.material.color.set(VERT)
  mug = new T.Group(); mugM = new T.MeshStandardMaterial({ color: '#ff5a1f', roughness: .34, side: T.DoubleSide, clippingPlanes: [new T.Plane(new V3(0, 0, -1), 0)] })
  { const { r, h } = MUG, g = new T.LatheGeometry([[0, 0], [r - 6, 0], [r - 1, 2], [r, 7], [r, h - 2], [r - 1.6, h], [r - 3.4, h - 2], [r - 4, 8], [r - 9, 5], [0, 5]].map(p => new T.Vector2(...p)), 48).rotateX(Math.PI / 2), a = new T.TorusGeometry(23, 5.4, 14, 36, Math.PI).rotateZ(-Math.PI / 2).rotateX(Math.PI / 2).scale(.92, 1, 1.12).translate(r - 2, 0, h * .52); for (const G of [g, a]) mug.add(new T.Mesh(G, mugM)); mug.children[1].rotation.z = -.35; mug.visible = false; mug.matrixAutoUpdate = false; monde.add(mug) }
  MUG_M = new M4().makeTranslation(MUG.x, MUG.y, MUG.z); MUG_REL = mainA(PRISE).clone().invert().multiply(MUG_M)
  _vState = null; visionOK = true; return true
}
function ensureVision() { if (!visionOK) visionStep(0) }
function regard(t) {
  if (!visionOK) return
  const fin = P.nuage(t), actif = t > 7.05 && t < 9.05 && fin > 0, bal = P.balaye(t), prof = clamp((etat.cap - 2) / 352, 0, 1)
  for (const n of NUAGES) n.visible = actif
  if (actif) {
    uVue.uPx.value = rendu.getPixelRatio() * H / 2 / Math.tan(cam.fov * rad / 2); uVue.uFin.value = fin; uVue.uMug.value = t > PRISE ? 1e4 : MUG.z + (MUG.h + 2) * P.mug(t) - 1; uVue.uLoin.value = 1 - .62 * sm(8.06, 8.3, t); if (portrait) uVue.uTexte.value.set(-.42, -.12, 0, 1); else uVue.uTexte.value.set(-.42, -.08, 1, 0)
    N_LIDAR.front.value = bal * 1.02; N_FOND.front.value = t < 7.36 ? -1 : prof * 1.02; N_PRES.front.value = t < 8.08 ? -1 : sm(8.12, 8.42, t) * 1.1
    for (let i = 0; i < OBJETS.length; i++) uVue.uObj.value[i] = OBJETS[i].vu = repere(i, t)
    if (t > PRISE - .1) uVue.uObj.value[6] = 0
  }
  faisceau.visible = actif && bal > 0 && bal < 1; if (faisceau.visible) { faisceau.position.set(etat.x + N_LIDAR.o.x, N_LIDAR.o.y, N_LIDAR.o.z); faisceau.rotation.z = bal * 2 * Math.PI - .8; faisceau.material.opacity = Math.min(1, bal * 12, (1 - bal) * 12) }
  const vs = P.oeil(t), vm = P.oeilMain(t); VUES[0].visible = vs > 0; VUES[1].visible = vm > 0
  if (vs > 0) { VUES[0].position.copy(CAM_SCENE.c).applyMatrix4(CAM_SCENE.M4); VUES[0].quaternion.setFromAxisAngle(axeZ, etat.cap * rad).multiply(qCap.setFromUnitVectors(AXE_Y, DIR_SCENE)); VUES[0].scale.setScalar(vs); VUES[0].material.opacity = vs * .8 }
  if (vm > 0) { VUES[1].position.copy(CAM_PRISE.c).applyMatrix4(CAM_PRISE.M4); v1.copy(DIR_PRISE).transformDirection(CAM_PRISE.M4).normalize(); VUES[1].quaternion.setFromUnitVectors(AXE_Y, v1); VUES[1].scale.setScalar(vm); VUES[1].material.opacity = vm }
  const v = P.mug(t); mug.visible = v > 0 && t > 8 && t < 9
  if (mug.visible) { mug.matrix.copy(base).multiply(t > PRISE ? m1.copy(LI[nomL.paume].W).multiply(MUG_REL) : MUG_M); mug.matrixWorldNeedsUpdate = true; mugM.clippingPlanes[0].constant = mug.matrix.elements[14] - 8 + (MUG.h + 24) * v }
}
// an object is recognised just after the depth camera has passed over it; the mug, by the hand camera
const PASSE = OBJETS.map(([, [a, b]]) => { const x = (a[0] + b[0]) / 2, y = (a[1] + b[1]) / 2; return ((Math.atan2(y, x) / 2 / Math.PI + 1) % 1) * 360 + 34 })
const repere = (i, t) => i === 6 ? sm(8.16, 8.24, t) * (1 - sm(8.56, 8.62, t)) : sm(PASSE[i], PASSE[i] + 14, etat.cap >= 359.9 ? 360 + sm(7.92, 7.99, t) * 80 : etat.cap) * (t < 7.2 ? 0 : 1 - .999 * sm(i ? 8.06 : 8.3, i ? 8.2 : 8.4, t))

/* ---------- « Un condensé de technologie »: the signal runs along the real cables (deferred) ---------- */
let nerfOK = false, CERVEAU = null
function ensureNerf() {
  if (nerfOK) return; nerfOK = true
  const o = {}; for (const j of JOINTS) o[j] = P[j](9.6)
  const PO = pose(o, neuves()), pas = 14, cles = new Map(), cel = [], lot = LOTS[3], pos = lot.geometry.attributes.position, nerf = new Float32Array(pos.count), deja = new Set(), v = new V3(), M = new M4(), refsI = [], refsC = []
  for (const b of C) if (b.mat === 3) {
    const g = lot.getGeometryIdAt(b.id), { vertexStart: v0, vertexCount: n } = lot.getGeometryRangeAt(g); if (deja.has(g)) continue; deja.add(g)
    M.multiplyMatrices(PO[b.l], b.loc)
    for (let i = v0; i < v0 + n; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(M); const X = Math.round(v.x / pas) + 200, Y = Math.round(v.y / pas) + 200, Z = Math.round(v.z / pas) + 20, k = X * 1e6 + Y * 1e3 + Z
      let c = cles.get(k); if (!c) { c = { X, Y, Z, x: 0, y: 0, z: 0, n: 0, d: 1e9, fait: false }; cles.set(k, c); cel.push(c) }
      c.x += v.x; c.y += v.y; c.z += v.z; c.n++; refsI.push(i); refsC.push(c)
    }
  }
  for (let i = 0; i < cel.length; i++) { const c = cel[i]; c.x /= c.n; c.y /= c.n; c.z /= c.n }
  const bCalc = C.find(b => b.f === 'calculateur')
  const tete = v.copy(bCalc.c).applyMatrix4(M.multiplyMatrices(PO[bCalc.l], bCalc.loc)).clone()
  const ecart = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z)
  const file = []
  const pousse = c => { let i = file.push(c) - 1; while (i) { const p = (i - 1) >> 1; if (file[p].d <= c.d) break; file[i] = file[p]; i = p } file[i] = c }
  const tire = () => { const h = file[0], c = file.pop(); if (file.length) { let i = 0; for (;;) { let j = 2 * i + 1; if (j >= file.length) break; if (j + 1 < file.length && file[j + 1].d < file[j].d) j++; if (file[j].d >= c.d) break; file[i] = file[j]; i = j } file[i] = c } return h }
  let p0 = cel[0]; for (const c of cel) if (ecart(c, tete) < ecart(p0, tete)) p0 = c
  p0.d = 0; pousse(p0); const faits = []
  let reste = cel.slice()
  for (;;) {
    while (file.length) {
      const c = tire(); if (c.fait) continue; c.fait = true; faits.push(c)
      for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let e = -1; e < 2; e++) { const w = cles.get((c.X + a) * 1e6 + (c.Y + b) * 1e3 + c.Z + e); if (w && !w.fait) { const d = c.d + ecart(c, w); if (d < w.d) { w.d = d; pousse(w) } } }
    }
    let wIdx = 0; for (let i = 0; i < reste.length; i++) if (!reste[i].fait) reste[wIdx++] = reste[i]
    reste.length = wIdx; if (!wIdx) break
    let m = 1e9, A, B; for (let i = 0; i < wIdx; i += 2) for (let j = 0; j < faits.length; j += 3) { const r = reste[i], f = faits[j], dx = r.x - f.x, dy = r.y - f.y, dz = r.z - f.z, d = dx * dx + dy * dy + dz * dz; if (d < m) { m = d; A = r; B = f } }
    A.d = B.d + Math.sqrt(m); pousse(A)
  }
  for (let i = 0; i < refsI.length; i++) nerf[refsI[i]] = refsC[i].d
  lot.geometry.setAttribute('nerf', new T.BufferAttribute(nerf, 1))
  // the brain: Raspberry Pi stays solid in the glass robot and beats as each wave leaves it
  const G = new T.BufferGeometry(), S = bCalc.lot.geometry, { indexStart, indexCount } = bCalc.lot.getGeometryRangeAt(bCalc.lot.getGeometryIdAt(bCalc.id)), u = { ...uNerf, uBat: { value: 0 }, uC: { value: bCalc.c } }
  G.setAttribute('position', S.attributes.position); G.setAttribute('normal', S.attributes.normal); G.setAttribute('lum', S.attributes.lum); G.setIndex(S.index); G.setDrawRange(indexStart, indexCount)
  const corps = new T.Mesh(G, new T.ShaderMaterial({ uniforms: u,
    vertexShader: 'uniform vec3 uC; uniform float uBat; attribute vec2 lum; varying vec3 vN, vP, vO; varying float vZ, vL; void main() { vL = lum.x; vO = normal; vec3 p = uC + (position - uC) * (1.04 + .07 * uBat); vec4 m = modelViewMatrix * vec4(p, 1.); vZ = (modelMatrix * vec4(p, 1.)).z; vN = normalMatrix * normal; vP = -m.xyz; gl_Position = projectionMatrix * m; }',
    fragmentShader: 'uniform float uBat, uNe, uV; varying vec3 vN, vP, vO; varying float vZ, vL; void main() { if (vZ > uV) discard; vec3 o = abs(normalize(vO)); float f = (o.y > .7 ? .8 : o.z > .7 ? 1. : .42) * mix(.3, 1., vL * vL); vec3 c = mix(vec3(.78, .27, .07), vec3(1., .74, .42), uBat); gl_FragColor = vec4(mix(vec3(.05, .09, .3), c, uNe) * f, 1.);\n#include <colorspace_fragment>\n}' }))
  const lueur = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, blending: T.AdditiveBlending,
    vertexShader: 'uniform vec3 uC; uniform float uBat; varying vec2 vU; void main() { vU = position.xy * 2.; vec4 m = modelViewMatrix * vec4(uC, 1.); m.xy += position.xy * (330. + 70. * uBat); gl_Position = projectionMatrix * m; }',
    fragmentShader: 'uniform float uBat, uNe; varying vec2 vU; void main() { float r = max(0., 1. - length(vU)); gl_FragColor = vec4(1., .5, .18, r * r * (.14 + .3 * uBat) * uNe); }' }))
  for (const m of [corps, lueur]) { m.matrixAutoUpdate = false; m.frustumCulled = false; m.visible = false; monde.add(m) } lueur.layers.set(1); lueur.renderOrder = 4
  CERVEAU = { b: bCalc, u, l: [corps, lueur] }
}

function figure(t, force) {
  const e = P.e(t), k = P.k(t), st = P.socle(t), ga = P.gare(t), lt = P.lettres(t), uV = P.verre(t), on = P.onde(t)
  const x = P.x(t), y = P.y(t), cap = P.cap(t), ouvre = .55 * (1 - INTRO.pieces)
  if (e > 0 || k > 0) ensureEclate()
  if (k > 0 && feuille !== (portrait ? 1 : 0)) aplat(portrait ? 1 : 0)
  if (ga > 0 || t > 5.5) ensureGare()
  if (t > 7.0 && t < 9.08) ensureVision()
  if (t > 8.55 && t < 8.9) ensureFil()
  if (uV > -50 || P.nerf(t) > 0) ensureNerf()
  uni.uE.value = Math.max(e * (1 - sm(FRONT + .08, CLAQUE, t)), k); uni.uB.value = P.bleu(t); uni.uV.value = uV
  // swap opaque (Early-Z) vs clipped materials only on transition
  const estCoupe = uV > -50; if (estCoupe !== coupeActif) { coupeActif = estCoupe; const M = estCoupe ? MATS_COUPE : MATS_PLEIN; for (let i = 0; i < 4; i++) LOTS[i].material = M[i] }
  teinter(t)

  const oVis = t < 4.2 && INTRO.balle > CHUTE.de
  const poseSale = force || t !== pT || (oVis && INTRO.balle !== pIB) || (lt > 0 && (INTRO.lettres[0] !== pIL0 || INTRO.lettres[2] !== pIL2)) || survol !== pSV || survolE !== pSE || feuille !== pFE
  if (poseSale) {
    pT = t; pIB = INTRO.balle; pIL0 = INTRO.lettres[0]; pIL2 = INTRO.lettres[2]; pSV = survol; pSE = survolE; pFE = feuille
    for (let i = 0; i < JOINTS.length; i++) qCur[JOINTS[i]] = P[JOINTS[i]](t)
    const av = x / 48 / rad, cote = y / 48 / rad, tour = cap * 324 / 48
    for (let i = 0; i < 4; i++) qCur[ROUES_K[i]] = roues[i] * av + roues[i] * GL[i] * cote - tour
    pose(qCur); base.compose(p1.set(x, y, enAir(t)), basq.setFromAxisAngle(axeZ, cap * rad), v1.set(1, 1, 1)); etat.x = x; etat.y = y; etat.cap = cap
    for (let i = 0; i < LI.length; i++) {
      const l = LI[i]; l.BL.copy(base).multiply(l.W)
      if (e || ouvre) l.IQ.setFromRotationMatrix(l.W).invert()
    }
    const sortie = t > 10.7, assemble = e && t > FRONT, simple = !e && !ouvre && !k
    for (let i = 0; i < C.length; i++) {
      const b = C[i], l = LI[b.l], BL = l.BL
      if (simple) {
        m1.copy(BL).multiply(b.loc)
      } else {
        const de = b.dE * .45, part = e, ec = part <= 0 ? 0 : e && t < FRONT ? jaillit(((t - BOND) / (FRONT - BOND) - de * .6) / (1 - de * .6)) : part >= 1 ? 1 : sm(de, de + .55, part), ff = assemble ? ec * (1 - ferme(t)) : ec, ee = assemble && b.roueN >= 0 ? ec * (1 - claque(b, t)) : ff
        let dx = b.off.x * ee, dy = b.off.y * ee, dz = b.off.z * ee
        const vv = assemble && b.vis ? 1 - visse(b, t) : 0, sortVis = vv * (ec - ff) * (b.vis ? b.vis.d : 0); if (sortVis) { dx += b.vis.l.x * sortVis; dy += b.vis.l.y * sortVis; dz += b.vis.l.z * sortVis }
        if (ouvre && !b.coque) { const f = ouvre * (.5 + b.h * .5); dx += b.off.x * f; dy += b.off.y * f; dz += b.off.z * f }
        if (b.roule && (dx || dy || dz)) { v1.set(dx, dy, dz).applyQuaternion(l.IQ); dx = v1.x; dy = v1.y; dz = v1.z }
        if (b.rayon && ff) { dx += b.rayon.x * ff; dy += b.rayon.y * ff; dz += b.rayon.z * ff }
        if (dx || dy || dz) m1.copy(BL).multiply(m2.makeTranslation(dx, dy, dz)).multiply(b.loc)
        else m1.copy(BL).multiply(b.loc)
        if (e && b.vis) { const g = 1 + 1.3 * (assemble ? vv : ec); m1.multiply(m2.makeTranslation(b.c.x, b.c.y, b.c.z)).multiply(m2.makeRotationAxis(b.vis.a, vv * TOURS * 2 * Math.PI)).multiply(m2.makeScale(g, g, g)).multiply(m2.makeTranslation(-b.c.x, -b.c.y, -b.c.z)) }
        if (k > 0) {
          const d = (sortie ? b.dR : b.dK) * .5 + b.h * .08, kk = k >= 1 ? 1 : sm(sortie ? .42 - d * .7 : d, sortie ? 1 - d * .7 : d + .42, k)
          m1.decompose(p1, q1, v1); p1.lerp(v1.set(b.kp.x + x, b.kp.y + y, b.kp.z), kk); p1.z += Math.sin(kk * Math.PI) * (sortie ? 120 : 60) * (.4 + b.h); q1.slerp(b.kq, kk)
          if (survol === b) p1.z += 60 * survolE
          m1.compose(p1, q1, s1)
        }
      }
      b.lot.setMatrixAt(b.id, m1); b.M4.copy(m1)
    }
    // the orange: on the floor, in the hand, then on the stand
    orange.visible = oVis
    if (oVis) {
      const main = LI[nomL.paume].BL, pris = t > 2.75 && t < 3.76; orange.scale.setScalar(1 - sm(4.06, 4.18, t) * .999)
      if (t <= 2.75) chute(INTRO.balle, orange)
      else { if (pris) orange.position.copy(LOCG).applyMatrix4(main); else orange.position.set(ICI + POSE.x, POSE.y, POSE.z * st + 33 * orange.scale.z); orange.quaternion.setFromRotationMatrix(pris ? main : MAIN_39).multiply(PRISE_Q) }
    }
    colonne.visible = st > .002; if (colonne.visible) colonne.position.set(ICI + POSE.x, POSE.y, POSE.z * st)
    lettres.visible = lt > 0
    if (lettres.visible) {
      lettres.position.x = t > 5 ? etat.x : 0
      for (let i = 0; i < 3; i++) { const m = LET[i], debout = adouci(clamp(lt * 1.5 - (2 - i) * .25, 0, 1)), u = t < 5 ? INTRO.lettres[i] * debout : debout, b = i === CHUTE.lettre && INTRO.balle > 0 && t < 5 ? 24 * Math.exp(-5.5 * INTRO.balle) * Math.sin(INTRO.balle * 21) : 0; m.visible = u > 0; m.position.z = m.userData.z - b + (1 - u) * (portrait && i < 2 ? 1500 : -1.12 * (m.userData.z + 2 * RG.R)) }
    }
  }
  // layer-1 overlays (excluded from shadows): charging coil/waves & sensor FOV cones
  if (gareOK && ga !== lastGa) {
    lastGa = ga; gare.visible = ga > 0; const tr = ga < .999
    if (ga > 0) for (const m of GARE_CORPS) { m.material.opacity = ga; m.material.transparent = tr }
  }
  if (gareOK && gare.visible) {
    const ch = P.charge(t), aT = Math.PI * .75 - 2 * Math.PI * ch; gare.piste.material.opacity = .26 * ga; gare.tete.visible = ch > 0; gare.tete.material.opacity = ga; for (const m of gare.jauge) { m.visible = ch > 0; m.material.opacity = ga * m.userData.o; m.geometry.setDrawRange(0, 6 * Math.round(180 * ch)) } gare.tete.position.set(RJ * Math.cos(aT), RJ * Math.sin(aT), 6)
    gare.bobine.visible = on > 0
    if (on > 0) { gare.bobine.material.opacity = on; gare.bobine.material.emissiveIntensity = 1.4 * on }
    for (let i = 0; i < 4; i++) { const m = ONDES[i]; m.visible = on > 0; if (on > 0) { const u = (((t - 6.3) * 4 + ondePhase + i / 4) % 1 + 1) % 1; m.scale.setScalar(90 + 500 * u); m.material.opacity = on * .8 * (1 - u) ** 1.5 * Math.min(1, u * 8) } }
  }
  if (BATTERIE) {
    const ch = P.charge(t), act = on > .004 && ch > .004
    BATTERIE.u.uOn.value = on; BATTERIE.u.uCh.value = ch; BATTERIE.u.uBat.value = .5 + .5 * Math.sin(ondePhase * 2 * Math.PI)
    for (const m of BATTERIE.l) { m.visible = act; if (act) { m.matrix.copy(BATTERIE.b.M4); m.matrixWorldNeedsUpdate = true } }
  }
  const oc = (t - VERROU) / .17; onde.visible = oc > 0 && oc < 1; if (onde.visible) { onde.position.set(x, y, 4); onde.scale.setScalar(300 + 1500 * (1 - (1 - oc) ** 2.4)); onde.material.opacity = .7 * (1 - oc) ** 2 }
  regard(t)
  if (nerfOK) {
    const ne = P.nerf(t); uNerf.uNe.value = ne; uNerf.uPh.value = nerfPhase; CERVEAU.u.uBat.value = (.5 + .5 * Math.cos((nerfPhase - .03) * 2 * Math.PI)) ** 1.6
    for (const m of CERVEAU.l) { m.visible = ne > .004; if (m.visible) { m.matrix.copy(CERVEAU.b.M4); m.matrixWorldNeedsUpdate = true } }
  }
  return poseSale
}

// the opening, driven by the clock: Nano starts closed and centered, then the camera steps back, the letters rise and the orange falls. 1 means done
const INTRO = { s: 0, joue: false, camera: 1, pieces: 1, lettres: [1, 1, 1], texte: 1, ombre: 1, balle: 99, presse: false }
function ouverture(s) { const v = (a, d) => clamp((s - a) / d, 0, 1), sort = u => 1 - (1 - u) ** 4; INTRO.s = s; INTRO.pieces = 1; INTRO.ombre = adouci(v(.05, .95)); INTRO.camera = adouci(v(.45, 2.05)); INTRO.lettres[0] = sort(v(1.22, 1.55)); INTRO.lettres[1] = sort(v(1.06, 1.55)); INTRO.lettres[2] = sort(v(.9, 1.55)); INTRO.texte = adouci(v(2.15, .9)); INTRO.balle = Math.min(s - 2.5, CHUTE.fin); INTRO.joue = s < 2.6 + CHUTE.fin; if (!INTRO.joue) INTRO.presse = false }

/* ---------- camera ---------- */
let W = 1, H = 1, Hv = 1, portrait = false, orbite = { a: 0, e: 0, va: 0, ve: 0, ta: 0, te: 0 }
let RAIL = [], lastLx = 1e9, lastLy = 1e9
const vCam = new Float64Array(9), cCam = [0, 0, 0]
// upright, the picture stops where the chapter's text really begins: [from, to, which .txt]. The flat view is the other way round, its text is above
const BORDS = [[0, .01, 0], [3.36, 3.95, 1], [5.3, 5.86, 2], [6.42, 6.7, 3], [8.24, 8.74, 4], [9.3, 9.8, 5], [10.44, 10.98, 6]]
function cadreTexte(k) {
  const z = [...k.p], b = BORDS.find(b => k.t >= b[0] && k.t <= b[1]); if (!b) return z
  const x = [...$$('.txt')[b[2]].children]
  if (b[2] === 6) z[1] = Math.max(z[1], Math.max(...x.map(e => e.offsetTop + e.offsetHeight)) / Hv + .02)
  else z[3] = Math.min(z[3], x[0].offsetTop / Hv - .02)
  return z
}
function rail() {
  const pl = D.plat[portrait ? 1 : 0], lieu = { mot: MOT, point: POINT, plat: { c: [0, 0, 0], w: pl.w + 40, h: pl.h + 40 } }
  const K = CAM.map(k => { k = { ...k, ...(lieu[k.c] || {}), ...(portrait && k.m || {}) }; const z = portrait ? cadreTexte(k) : k.a; return [...k.c, k.az, k.el, Math.log(Math.max(k.w / (z[2] - z[0]) / W, k.h / (z[3] - z[1]) / Hv)), (z[0] + z[2]) / 2, (z[1] + z[3]) / 2 * Hv / H, k.f || 20] })
  RAIL = K[0].map((_, n) => courbe(CAM.map(k => k.t), K.map(k => k[n])))
}
const bleuC = new T.Color('#1f5bff'), bleuP = new T.Color('#cfdcff'), bleuN = new T.Color('#001a66')
function cadre(t) {
  for (let i = 0; i < 9; i++) vCam[i] = RAIL[i](t)
  if (INTRO.camera < 1) {
    const ic = INTRO.camera
    vCam[0] = lerp(0, vCam[0], ic); vCam[1] = lerp(0, vCam[1], ic); vCam[2] = lerp(RG.cz, vCam[2], ic)
    vCam[3] = lerp(-90, vCam[3], ic); vCam[4] = lerp(0, vCam[4], ic); vCam[5] = lerp(Math.log(2 * RG.R / ANNEAU.d), vCam[5], ic)
    vCam[6] = lerp(ANNEAU.x / W, vCam[6], ic); vCam[7] = lerp(ANNEAU.y / H, vCam[7], ic); vCam[8] = lerp(2 * Math.atan(RG.R / ANNEAU.d * H / 4125) / rad, vCam[8], ic)
  }
  vCam[5] -= .045 * choc(t)
  const f = P.suit(t), cx = vCam[0] + (t > 5.5 ? P.vx(t) : etat.x * f), cy = vCam[1] + etat.y * f, cz = vCam[2]; cCam[0] = cx; cCam[1] = cy; cCam[2] = cz
  const az = vCam[3] + orbite.a, el = clamp(vCam[4] + orbite.e, -2, 89.5), dist = Math.exp(vCam[5]) * H / 2 / Math.tan(vCam[8] * rad / 2), A = az * rad, E = el * rad
  cam.fov = vCam[8]; cam.aspect = W / H; cam.setViewOffset(W, H, W / 2 - vCam[6] * W, H / 2 - vCam[7] * H, W, H); cam.near = Math.max(50, dist - 5000); cam.far = dist + 9000
  cam.position.set(cx + Math.cos(A) * Math.cos(E) * dist, cy + Math.sin(A) * Math.cos(E) * dist, cz + Math.sin(E) * dist); cam.up.set(0, 0, 1)
  if (el > 80) cam.up.set(-Math.cos(A), -Math.sin(A), 0).lerp(axeZ, clamp((89 - el) / 9, 0, 1) * .5).normalize()
  cam.lookAt(cx, cy, cz); cam.updateMatrixWorld(); cam.updateProjectionMatrix()
  // anchor key light to word center during opening pullback, and to robot once letters leave: zero shadow swimming or unnecessary shadow rerenders
  const lx = lettres.visible ? (t < .05 ? MOT.c[0] : cx) : etat.x, ly = lettres.visible ? (t < .05 ? 0 : cy * .5) : etat.y * .5, bl = P.bleu(t)
  const lumSale = Math.abs(lx - lastLx) > 1 || Math.abs(ly - lastLy) > 1
  if (lumSale) { lastLx = lx; lastLy = ly; cle.target.position.set(lx, ly, 500); cle.position.set(lx - 1500, -2600, 3900); contre.target.position.copy(cle.target.position); contre.position.set(lx + 2600, 2600, 1500); cle.target.updateMatrixWorld(); contre.target.updateMatrixWorld() }
  ciel.groundColor.set('#cfd5de').lerp(bleuC, bl); ciel.color.set('#ffffff').lerp(bleuP, bl * .4); ciel.intensity = lerp(.72, .75, bl); scene.environmentIntensity = lerp(.56, .5, bl); cle.intensity = lerp(1.75, 1.65, bl); contre.intensity = lerp(.55, .9, bl)
  cle.shadow.radius = (petit ? 7 : 15) * (t > 10 && t < 11.5 ? .4 : 1); sombre.set('#0a1430').lerp(bleuN, bl)
  const kk = P.k(t); sol.material.opacity = lerp(.13, .3, bl) * kk; sol.visible = kk > 0; sol.material.color.copy(sombre)
  return lumSale
}

/* ---------- text, labels, blue disc (zero forced reflows, dirty-checked DOM writes) ---------- */
const SEC = $$('main > section'), FICHE = SEC[SEC.length - 1], TXT = $$('.txt').map(el => { const s = el.closest('section'), d = (k, v) => +(el.dataset[k] ?? s.dataset[k] ?? v); return { el, i: +s.dataset.i, a: d('a', .12), z: d('z', .86), large: el.classList.contains('large'), fixe: el.classList.contains('sens') } }), fond = $('#bleu'), racineS = document.documentElement, hautBox = $('#haut'), haut = $('#haut b'), cote = $('#cote'), traceFill = $('#trace .prog'), traceB = $('#trace .bille'), traceR = $('#trace .roule')
const ETI = $$('.eti').map(el => ({ el, de: +el.dataset.de, fin: +el.dataset.fin, b: () => C.filter(b => new RegExp(el.dataset.p).test(b.f + '@' + b.u))[+el.dataset.n || 0], dx: +el.dataset.x, dy: +el.dataset.y, px: +(el.dataset.px ?? el.dataset.x / 2), py: +(el.dataset.py ?? el.dataset.y / 2), ligne: $('#fils').appendChild(document.createElementNS('http://www.w3.org/2000/svg', 'path')), _w: 0, _vis: false, _o: -1, _t: '', _d: '' }))
const projOut = { x: 0, y: 0 }, proj = v => { v1.copy(v).project(cam); projOut.x = (v1.x + 1) / 2 * W; projOut.y = (1 - v1.y) / 2 * H; return projOut }
// the size of Nano folded: dimension lines in the robot's own frame. Shown while Nano comes and picks the orange up: the top of the S does not move until it unfolds (771 mm up to t 2.95)
const COTES = [['z', 77, [385, 195, 0], [385, 195, 771], .2, 2.8], ['x', 65, [-325, -200, 0], [325, -200, 0], .2, 2.8], ['y', 27, [390, -135, 0], [390, 135, 0], .2, 2.8]].map(([k, cm, a, b, de, fin]) => { const el = $(`.mesure[data-c=${k}]`); return { k, cm, de, fin, a: new V3(...a), b: new V3(...b), ligne: $(`#fils [data-c=${k}]`), el, bEl: $('b', el), n: -1, o: 0, w: 0, h: 0 } })
function cotes(t, cache) {
  for (let i = 0; i < COTES.length; i++) {
    const c = COTES[i]
    const o = Math.round(sm(c.de, c.de + .08, t) * (1 - sm(c.fin, c.fin + .1, t)) * cache * 1000) / 1000, x = clamp((t - c.de) / .26, 0, 1), u = x * x * (3 - 2 * x)
    if (o !== c.o) { c.o = o; c.el.style.visibility = o ? 'visible' : 'hidden'; c.el.style.opacity = c.ligne.style.opacity = o }
    if (!o) continue
    const n = Math.round(c.cm * u); if (n !== c.n) { c.n = n; c.bEl.textContent = n }
    let p = proj(p1.copy(c.a).applyMatrix4(base)); const x0 = p.x, y0 = p.y; p = proj(p1.lerpVectors(c.a, c.b, u).applyMatrix4(base)); const x1 = p.x, y1 = p.y
    const l = Math.hypot(x1 - x0, y1 - y0) || 1, k = 5 / l, nx = (y0 - y1) * k, ny = (x1 - x0) * k, f = v => v.toFixed(1)
    c.ligne.setAttribute('d', `M${f(x0 - nx)} ${f(y0 - ny)}L${f(x0 + nx)} ${f(y0 + ny)}M${f(x0)} ${f(y0)}L${f(x1)} ${f(y1)}M${f(x1 - nx)} ${f(y1 - ny)}L${f(x1 + nx)} ${f(y1 + ny)}`)
    const w = c.w, h = c.h
    c.el.style.transform = c.k === 'z' ? `translate3d(${f(Math.min((x0 + x1) / 2 + (portrait ? 10 : 14), W - w - 8))}px,${f((y0 + y1) / 2 - h / 2)}px,0)` : `translate3d(${f((x0 + x1) / 2 - w / 2)}px,${f((y0 + y1) / 2 + 12 + Math.abs(y1 - y0) / l * w / 2)}px,0)`
  }
}
// the brackets around what Nano recognises, and their names
const BOITES = OBJETS.map(([n, [a, b]], i) => { const el = document.body.appendChild(document.createElement('span')), ligne = $('#fils').appendChild(document.createElementNS('http://www.w3.org/2000/svg', 'path')); el.className = 'objet'; el.textContent = n; el.ariaHidden = 'true'; ligne.setAttribute('class', 'boite'); if (i === 6) { ligne.style.stroke = el.style.color = 'var(--orange)' } return { el, ligne, a, b, o: 0, w: 0 } }), COIN = new Float64Array(16), noir = $('#noir'); let lastNoir = -1
for (const l of ETI) { l.ligne.setAttribute('class', 'fil-capteur'); l.ombre = l.ligne.cloneNode(); l.ombre.setAttribute('class', 'fil-capteur ombre'); l.ligne.before(l.ombre) }

// the sensor beside its name: a wire frame of its real CAD, turning on itself (deferred init + flat typed arrays + 1x Z-buffer + ~30fps cadence)
const INCL = .38, COS_INCL = Math.cos(INCL), SIN_INCL = Math.sin(INCL)
let filOK = false, FIL = []
function measureFil() {
  const dpr = Math.min(devicePixelRatio, 2)
  for (let i = 0; i < FIL.length; i++) {
    const f = FIL[i], w = f.cv.clientWidth, h = f.cv.clientHeight
    f._w = w; f._h = h; f._dpr = dpr
    if (w) {
      const cw = Math.round(w * dpr), ch = Math.round(h * dpr)
      if (f.cv.width !== cw || f.cv.height !== ch) { f.cv.width = cw; f.cv.height = ch }
      const zw = Math.ceil(w), zh = Math.ceil(h)
      if (!f.Z || f.Z.length !== zw * zh) { f.Z = new Float32Array(zw * zh); f._zw = zw; f._zh = zh }
    }
  }
}
function ensureFil() {
  if (filOK) return; filOK = true
  FIL = ETI.filter(l => $('canvas', l.el)).map(l => {
    const cv = $('canvas', l.el), P3 = [], F3 = [], bs = C.filter(b => new RegExp(l.el.dataset.p).test(b.f + '@' + b.u)), c0 = bs[0].c, R = bs[0].geo.R, z = l.el.dataset.haut === 'z', cles = new Map()
    for (const b of bs) {
      const { vertexStart: v0, vertexCount: nv, indexStart: i0, indexCount: ni } = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id))
      const pos = b.lot.geometry.attributes.position.array, idx = b.lot.geometry.index.array, id = new Int32Array(nv)
      for (let i = 0; i < nv; i++) {
        const o = (v0 + i) * 3, px = pos[o] - c0.x, py = pos[o + 1] - c0.y, pz = pos[o + 2] - c0.z
        const qx = px * R[0] + py * R[3] + pz * R[6], qy = px * R[1] + py * R[4] + pz * R[7], qz = px * R[2] + py * R[5] + pz * R[8]
        const vx = qx, vy = z ? qz : qy, vz = z ? -qy : qz
        const k = `${Math.round(vx * 12)},${Math.round(vy * 12)},${Math.round(vz * 12)}`
        let n = cles.get(k); if (n === undefined) { cles.set(k, n = P3.length / 3); P3.push(vx, vy, vz) } id[i] = n
      }
      for (let i = 0; i < ni; i += 3) { const a = id[idx[i0 + i] - v0], b1 = id[idx[i0 + i + 1] - v0], c = id[idx[i0 + i + 2] - v0]; if (a !== b1 && b1 !== c && a !== c) F3.push(a, b1, c) }
    }
    const nv = P3.length / 3, nf = F3.length / 3
    let mnx = 1e9, mxx = -1e9, mny = 1e9, mxy = -1e9, mnz = 1e9, mxz = -1e9
    for (let i = 0; i < P3.length; i += 3) {
      const x = P3[i], y = P3[i + 1], zz = P3[i + 2]
      if (x < mnx) mnx = x; if (x > mxx) mxx = x; if (y < mny) mny = y; if (y > mxy) mxy = y; if (zz < mnz) mnz = zz; if (zz > mxz) mxz = zz
    }
    const mx = (mnx + mxx) * .5, my = (mny + mxy) * .5, mz = (mnz + mxz) * .5
    const P3x = new Float32Array(nv), P3y = new Float32Array(nv), P3z = new Float32Array(nv)
    let ray = 0, maxY = 0
    for (let i = 0; i < nv; i++) {
      const x = P3[i * 3] - mx, y = P3[i * 3 + 1] - my, zz = P3[i * 3 + 2] - mz
      P3x[i] = x; P3y[i] = y; P3z[i] = zz
      const r = Math.hypot(x, zz); if (r > ray) ray = r; const ay = Math.abs(y); if (ay > maxY) maxY = ay
    }
    const Nx = new Float32Array(nf), Ny = new Float32Array(nf), Nz = new Float32Array(nf), F3a = new Uint16Array(F3)
    const E = new Map()
    for (let i = 0; i < nf; i++) {
      const a = F3a[i * 3], b = F3a[i * 3 + 1], c = F3a[i * 3 + 2]
      const ex = P3x[b] - P3x[a], ey = P3y[b] - P3y[a], ez = P3z[b] - P3z[a]
      const fx = P3x[c] - P3x[a], fy = P3y[c] - P3y[a], fz = P3z[c] - P3z[a]
      let nx = ey * fz - ez * fy, ny = ez * fx - ex * fz, nz = ex * fy - ey * fx
      const L = Math.hypot(nx, ny, nz) || 1; Nx[i] = nx / L; Ny[i] = ny / L; Nz[i] = nz / L
      const tri = [a, b, c]
      for (let j = 0; j < 3; j++) { const u = tri[j], v = tri[(j + 1) % 3], k = u < v ? u * 1e5 + v : v * 1e5 + u, e = E.get(k); if (e) e[3] = i; else E.set(k, [u, v, i, -1]) }
    }
    const A = []
    for (const e of E.values()) {
      if (e[3] < 0) continue
      const i = e[2], j = e[3], vif = (Nx[i] * Nx[j] + Ny[i] * Ny[j] + Nz[i] * Nz[j]) < .86 ? 1 : 0
      A.push(e[0], e[1], i, j, vif)
    }
    const haut = maxY * COS_INCL + ray * SIN_INCL; cv.style.aspectRatio = (ray / haut).toFixed(3)
    return { l, cv, g: cv.getContext('2d'), P3x, P3y, P3z, F3: F3a, Nx, Ny, Nz, Ae: new Int32Array(A), ray, haut, a: -.6, _acc: 0, fait: false, X: new Float32Array(nv), Y: new Float32Array(nv), D: new Float32Array(nv), V: new Uint8Array(nf), Z: null, _w: 0, _h: 0, _zw: 0, _zh: 0, _dpr: 1, _vSeg: new Float32Array(4096), _hSeg: new Float32Array(4096) }
  })
  for (const l of ETI) { l._w = l.el.offsetWidth; l._h = l.el.offsetHeight }
  measureFil()
}
function tourne(dt) {
  if (!filOK) return
  for (let fi = 0; fi < FIL.length; fi++) {
    const f = FIL[fi]
    if (!f.l._vis) { f.a = -.6; f.fait = false; f._acc = 0; continue }
    if (doux && f.fait) continue
    f._acc += dt
    if (f.fait && f._acc < .032) continue      // ~30 fps on slow 60px icon: silky smooth at half the CPU
    const step = f.fait ? f._acc : 0; f._acc = 0; f.fait = true
    if (!doux) f.a += step * .9
    const w = f._w, h = f._h, dpr = f._dpr; if (!w) continue
    const zw = f._zw, zh = f._zh, c = Math.cos(f.a), s = Math.sin(f.a), k = Math.min((w * .5 - 1.5) / f.ray, (h * .5 - 1.5) / f.haut)
    const hw = w * .5, hh = h * .5, { g, P3x, P3y, P3z, F3, Nx, Ny, Nz, Ae, X, Y, D, V, Z } = f
    const nv = P3x.length, nf = Nx.length
    for (let i = 0; i < nv; i++) {
      const px = P3x[i], py = P3y[i], pz = P3z[i], z = pz * c - px * s
      X[i] = hw + (px * c + pz * s) * k; Y[i] = hh - (py * COS_INCL - z * SIN_INCL) * k; D[i] = py * SIN_INCL + z * COS_INCL
    }
    for (let i = 0; i < nf; i++) V[i] = (Nz[i] * c - Nx[i] * s) * COS_INCL + Ny[i] * SIN_INCL > 0 ? 1 : 0
    Z.fill(-1e9)
    for (let i = 0, fi3 = 0; i < nf; i++, fi3 += 3) {
      if (!V[i]) continue
      const a = F3[fi3], b = F3[fi3 + 1], e = F3[fi3 + 2]
      const ax = X[a], ay = Y[a], bx = X[b], by = Y[b], ex = X[e], ey = Y[e]
      const S = (bx - ax) * (ey - ay) - (by - ay) * (ex - ax)
      if (S > -1e-4 && S < 1e-4) continue
      const x0 = Math.max(0, Math.ceil(ax < bx ? (ax < ex ? ax : ex) : (bx < ex ? bx : ex)))
      const x1 = Math.min(zw - 1, Math.floor(ax > bx ? (ax > ex ? ax : ex) : (bx > ex ? bx : ex)))
      const y0 = Math.max(0, Math.ceil(ay < by ? (ay < ey ? ay : ey) : (by < ey ? by : ey)))
      const y1 = Math.min(zh - 1, Math.floor(ay > by ? (ay > ey ? ay : ey) : (by > ey ? by : ey)))
      if (x0 > x1 || y0 > y1) continue
      const invS = 1 / S, dvx = (ey - ay) * invS, dvy = -(ex - ax) * invS, dqx = -(by - ay) * invS, dqy = (bx - ax) * invS
      const da = D[a], dba = D[b] - da, dea = D[e] - da
      let vy = (x0 - ax) * dvx + (y0 - ay) * dvy, qy = (x0 - ax) * dqx + (y0 - ay) * dqy
      for (let y = y0, row = y0 * zw; y <= y1; y++, row += zw, vy += dvy, qy += dqy) {
        let v = vy, q = qy
        for (let x = x0; x <= x1; x++, v += dvx, q += dqx) {
          if (v < 0 || q < 0 || v + q > 1) continue
          const d = da + dba * v + dea * q, o = row + x
          if (d > Z[o]) Z[o] = d
        }
      }
    }
    let vn = 0, hn = 0, vSeg = f._vSeg, hSeg = f._hSeg
    for (let p = 0; p < Ae.length; p += 5) {
      const ti = Ae[p + 2], tj = Ae[p + 3], vif = Ae[p + 4]
      const vi = V[ti], vj = V[tj]
      if (!vif && vi === vj) continue
      const a = Ae[p], b = Ae[p + 1], xa = X[a], ya = Y[a], da = D[a], dx = X[b] - xa, dy = Y[b] - ya, dd = D[b] - da
      const n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / 3.5)), face = vi | vj, invN = 1 / n
      for (let m = 0; m < n; m++) {
        const u = m * invN, v = (m + 1) * invN, o = (u + v) * .5
        let vis = false
        if (face) {
          const sx = Math.round(xa + dx * o), sy = Math.round(ya + dy * o), sd = da + dd * o + .65
          outer: for (let jj = -1; jj <= 1; jj++) {
            const yy = sy + jj; if (yy < 0 || yy >= zh) { vis = true; break }
            const row = yy * zw
            for (let ii = -1; ii <= 1; ii++) { const xx = sx + ii; if (xx < 0 || xx >= zw || Z[row + xx] < sd) { vis = true; break outer } }
          }
        }
        const x1 = xa + dx * u, y1 = ya + dy * u, x2 = xa + dx * v, y2 = ya + dy * v
        if (vis) {
          if (vn + 4 > vSeg.length) { const nb = new Float32Array(vSeg.length * 2); nb.set(vSeg); vSeg = f._vSeg = nb }
          vSeg[vn] = x1; vSeg[vn + 1] = y1; vSeg[vn + 2] = x2; vSeg[vn + 3] = y2; vn += 4
        } else {
          if (hn + 4 > hSeg.length) { const nb = new Float32Array(hSeg.length * 2); nb.set(hSeg); hSeg = f._hSeg = nb }
          hSeg[hn] = x1; hSeg[hn + 1] = y1; hSeg[hn + 2] = x2; hSeg[hn + 3] = y2; hn += 4
        }
      }
    }
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineCap = 'round'
    if (hn) { g.globalAlpha = .13; g.lineWidth = .6; g.beginPath(); for (let i = 0; i < hn; i += 4) { g.moveTo(hSeg[i], hSeg[i + 1]); g.lineTo(hSeg[i + 2], hSeg[i + 3]) } g.stroke() }
    if (vn) { g.globalAlpha = 1; g.lineWidth = w > 90 ? 1.1 : .9; g.beginPath(); for (let i = 0; i < vn; i += 4) { g.moveTo(vSeg[i], vSeg[i + 1]); g.lineTo(vSeg[i + 2], vSeg[i + 3]) } g.stroke() }
  }
}
const SENS = $$('.sens li').map(el => ({ el, de: +el.dataset.de, fin: +el.dataset.fin }))
function reperes(t) {
  const n = Math.round(P.nuit(t) * 500) / 500; if (n !== lastNoir) { lastNoir = n; noir.style.opacity = n }
  for (const s of SENS) { const a = t >= s.de && t < s.fin; if (a !== s.a) { s.a = a; s.el.classList.toggle('actif', a) } const v = t >= 8.62; if (v !== s.v) { s.v = v; s.el.classList.toggle('vu', v) } }      // vu: at the end the three sensors light up together, with their labels on the robot
  const vif = t > 7.05 && t < 8.9
  for (let i = 0; i < BOITES.length; i++) {
    const c = BOITES[i], o = vif ? Math.round((OBJETS[i].vu || 0) * 1000) / 1000 : 0
    if (o !== c.o) { c.o = o; c.el.style.visibility = o ? 'visible' : 'hidden'; c.el.style.opacity = c.ligne.style.opacity = o }
    if (!o) continue
    const g = (1 - o) * 60 + (i === 6 ? 14 : 24); let d = '', hx = 0, hy = 1e9
    for (let k = 0; k < 8; k++) { p1.set(GARE + (k & 1 ? c.b[0] + g : c.a[0] - g), k & 2 ? c.b[1] + g : c.a[1] - g, k & 4 ? c.b[2] + g : Math.max(2, c.a[2] - g)); const q = proj(p1); COIN[k * 2] = q.x; COIN[k * 2 + 1] = q.y; if (k & 4 && q.y < hy) { hy = q.y; hx = q.x } }
    for (let k = 0; k < 8; k++) for (const e of [1, 2, 4]) { const x = COIN[k * 2], y = COIN[k * 2 + 1], X = COIN[(k ^ e) * 2], Y = COIN[(k ^ e) * 2 + 1]; d += `M${x.toFixed(1)} ${y.toFixed(1)}l${((X - x) * .2).toFixed(1)} ${((Y - y) * .2).toFixed(1)}` }
    c.ligne.setAttribute('d', d); c.el.style.transform = `translate3d(${clamp(hx - c.w / 2, 8, W - c.w - 8).toFixed(1)}px,${Math.max(8, hy - 26).toFixed(1)}px,0)`
  }
}
let fondEtat = '', estNuit = false, estFin = false, lastHaut = -1, lastTrace = '', coteVis = false, coteO = -1, coteD = '', hautTr = ''
const auto = $('#auto'), hAuto = $('#auto b'); let lastPlein = -1, estPlein = false
function habille(t) {
  for (const s of TXT) {
    const x = s.el, i = s.i, o = (i ? 1 : INTRO.texte) * Math.min(sm(s.a, s.a + .14, t - i), 1 - sm(s.z, s.z + .12, t - i))
    if (o <= .005) {
      if (s.vis) { s.vis = false; s.o = 0; x.style.opacity = '0'; x.style.visibility = 'hidden' }
      continue
    }
    if (!s.vis) { s.vis = true; x.style.visibility = 'visible' }
    const or = Math.round(o * 1000) / 1000; if (or !== s.o) { s.o = or; x.style.opacity = or }
    if (i && !s.large && !s.fixe) { const k = clamp(((s.a + s.z + .12) / 2 - (t - i)) / Math.max(1, s.z - s.a), -1, 1), ty = Math.round(k * 260) * .5 - (i === 4 ? Math.round(ressort(t) * 68) * .5 : 0); if (ty !== s.ty) { s.ty = ty; x.style.transform = `translate3d(0,${ty}px,0)` } }
  }
  const b = P.bleu(t)
  if (b <= 0) { if (fondEtat !== 'off') { fondEtat = 'off'; fond.style.visibility = 'hidden' } }
  else if (b >= 1) { if (fondEtat !== 'full') { fondEtat = 'full'; fond.style.visibility = 'visible'; fond.style.clipPath = 'none' } }
  else {
    const c = proj(p1.set(etat.x, etat.y, t > 8 ? RG.cz : 723)), R = Math.hypot(Math.max(c.x, W - c.x), Math.max(c.y, H - c.y)) + 20
    const cp = `circle(${(b * R).toFixed(1)}px at ${c.x.toFixed(1)}px ${c.y.toFixed(1)}px)`
    if (fondEtat === 'off') fond.style.visibility = 'visible'
    if (cp !== fondEtat) { fondEtat = cp; fond.style.clipPath = cp }
  }
  const plein = Math.round(P.charge(t) * 400) / 400, pl = plein >= 1 && t > 5.5 && t < 7.2
  if (plein !== lastPlein) { lastPlein = plein; hAuto.textContent = Math.floor(plein * 8 + 1e-6); auto.style.setProperty('--plein', plein) }
  if (pl !== estPlein) { estPlein = pl; auto.classList.toggle('plein', pl) }
  reperes(t)
  const nuit = P.encre(t) > .5; if (nuit !== estNuit) { estNuit = nuit; racineS.classList.toggle('nuit', nuit) }
  // the orange runs around the small Nano, the same distance for every chapter; it leans ahead while the scroll is being pushed
  const prog = clamp(rang(t) + traceElan, 0, 1).toFixed(4)
  if (prog !== lastTrace) { lastTrace = prog; const a = prog * 2 * Math.PI; traceFill.style.strokeDasharray = `${prog} 2`; traceB.setAttribute('transform', `translate(${(32 + 21 * Math.sin(a)).toFixed(2)} ${(31.5 + 21 * Math.cos(a)).toFixed(2)})`); traceR.setAttribute('transform', `rotate(${(-prog * 1300).toFixed(1)})`) }
  const kEti = portrait ? clamp(W / 420, 1, 2) : Math.min(1, W / 1500), orbCache = Math.abs(orbite.a) > 50 ? 0 : 1
  cotes(t, orbCache)
  // live vertical ruler + height readout right beside the 180 cm column as it rises
  if (hautBox && cote) {
    const st = P.socle(t), oC = sm(.01, .08, st) * (1 - sm(4.02, 4.18, t)) * orbCache
    if (oC <= .005) {
      if (coteVis) { coteVis = false; coteO = 0; hautBox.style.visibility = 'hidden'; hautBox.style.opacity = cote.style.opacity = '0' }
    } else {
      if (!coteVis) { coteVis = true; hautBox.style.visibility = 'visible' }
      const or = Math.round(oC * 1000) / 1000; if (or !== coteO) { coteO = or; hautBox.style.opacity = cote.style.opacity = or }
      const hv = Math.round(POSE.z * st / 10); if (hv !== lastHaut) { lastHaut = hv; haut.textContent = hv }
      const xCol = ICI + POSE.x + 108, pB = proj(p1.set(xCol, 0, 0)), xb = pB.x, yb = pB.y
      const pT = proj(p1.set(xCol, 0, POSE.z * st)), xt = pT.x, yt = pT.y
      const xL = Math.round(clamp(Math.max(xb, xt) + (portrait ? 10 : 18), 20, W - (portrait ? 78 : 148)) * 2) * .5
      const yB = Math.round(yb * 2) * .5, yT = Math.round(yt * 2) * .5, tk = portrait ? 4 : 5
      const d = `M${xL - tk} ${yB}H${xL + tk}M${xL} ${yB}V${yT}M${xL - tk} ${yT}H${xL + tk}`
      if (d !== coteD) { coteD = d; cote.setAttribute('d', d) }
      const hx = Math.round((xL + (portrait ? 9 : 16)) * 2) * .5
      const hy = Math.round(clamp(yT - (portrait ? 11 : 18), 18, Math.max(18, yB - (portrait ? 26 : 44))) * 2) * .5
      const tr = `translate3d(${hx}px,${hy}px,0)`; if (tr !== hautTr) { hautTr = tr; hautBox.style.transform = tr }
    }
  }
  for (const l of ETI) {
    const o = Math.min(sm(l.de, l.de + .06, t), 1 - sm(l.fin, l.fin + .06, t)) * orbCache
    if (o <= .005) {
      if (l._vis) { l._vis = false; l._o = 0; l.el.style.visibility = 'hidden'; l.el.style.opacity = l.ligne.style.opacity = l.ombre.style.opacity = '0' }
      continue
    }
    const b = l.corps ||= l.b(); if (!b) continue
    if (!l._vis) { l._vis = true; l.el.style.visibility = 'visible' }
    const or = Math.round(o * 1000) / 1000; if (or !== l._o) { l._o = or; l.el.style.opacity = l.ligne.style.opacity = or; l.ombre.style.opacity = or * .5 }
    // the leader leaves the sensor at a slant, then runs flat to the name: to the right (x > 0) or to the left
    const c = proj(p1.copy(b.c).applyMatrix4(b.M4)), w = l._w, h = l._h, serre = l.el.dataset.serre && (portrait ? H <= 760 : W < 1200), [ox, oy] = serre ? l.el.dataset[portrait ? 'court' : 'serre'].split(' ') : portrait ? [l.px, l.py] : [l.dx, l.dy], dx = ox * kEti, dy = oy * kEti, sg = dx < 0 ? -1 : 1, plat = (portrait ? 14 : 30) * kEti
    const X = Math.round(sg > 0 ? Math.min(c.x + dx + plat + 9, W - w - 12) : Math.max(c.x + dx - plat - 9 - w, 12)), ky = Math.round(clamp(c.y + dy, 12 + h / 2, H - h / 2 - 12)) + .5, Y = Math.round(ky - h / 2)
    const tr = `translate3d(${X}px,${Y}px,0)`; if (tr !== l._t) { l._t = tr; l.el.style.transform = tr }
    const f = v => v.toFixed(1), gx = sg > 0 ? X - 9 : X + w + 9, kx = sg > 0 ? Math.min(c.x + dx, gx - 10) : Math.max(c.x + dx, gx + 10); let D = Math.hypot(kx - c.x, ky - c.y) || 1
    if (l.el.dataset.r) { const r = l.el.dataset.r * H / 2 / Math.tan(cam.fov * rad / 2) / v1.copy(b.c).applyMatrix4(b.M4).distanceTo(cam.position) / D; c.x += (kx - c.x) * r; c.y += (ky - c.y) * r; D *= 1 - r }      // from the edge of the part, not from its middle
    // drawn from the sensor outwards as it comes
    const L = D + Math.abs(gx - kx), fait = o * L, u = Math.min(1, fait / D), d = `M${f(c.x)} ${f(c.y)}L${f(lerp(c.x, kx, u))} ${f(lerp(c.y, ky, u))}` + (fait > D ? `L${f(kx + sg * (fait - D))} ${f(ky)}` : '')
    if (d !== l._d) { l._d = d; l.ligne.setAttribute('d', d + `M${f(c.x)} ${f(c.y)}h.01`); l.ombre.setAttribute('d', d) }
  }
}

/* ---------- loop: on-demand rAF (0% CPU when idle), section-triggered autonomous animations, free .fiche scroll ---------- */
// End (hero stop) of each chapter's animation (t value; null = .fiche spec sheet top)
const ETAPES = [0, 3.95, 5.64, 6.68, 8.72, 9.66, 10.72, 12, null]
const rang = x => { const n = ETAPES.length - 2; for (let i = 1; i <= n; i++) if (x <= ETAPES[i]) return (i - 1 + (x - ETAPES[i - 1]) / (ETAPES[i] - ETAPES[i - 1])) / n; return 1 }
let traceElan = 0
const aise = w => { const a = .08, u = Math.min(1, (w < a ? w * w / 2 / a : w - a / 2) / (1 - a / 2)); return .55 * u * u * (6 - 8 * u + 3 * u * u) + .45 * (1 - (1 - u) ** 3) }      // answers at once but without a jolt (a tenth of a second or two), lands slowly
// each section starts at time data-i and covers data-d units of it
function yPourT(x) {
  if (x === null) return FICHE._y
  if (x >= FIN) x = FIN
  let i = 0; while (i < SEC.length - 2 && SEC[i + 1]._i <= x) i++
  const s = SEC[i]; return s._y + clamp((x - s._i) / s._d, 0, 1) * s._h
}
function tPourY(y) {
  let i = 0; for (; i < SEC.length - 1; i++) if (y + 1 < SEC[i + 1]._y) break
  const s = SEC[i]; return Math.min(s._i + clamp((y - s._y) / s._h, 0, 1) * s._d, FIN)
}
// the long plays, seconds -> t. 1: Nano fetches the orange, unfolds and puts it 1.80 m up. 2: it opens, closes again and locks. 3: it folds, parks on its plate and charges. 4: it unfolds, looks at the room and takes the mug
const ALLURES = [null, piste([-.3, -.25], [0, 0], [.7, .44], [1.5, .9], [2.35, 1.46], [3.37, 2.2], [4, 2.75], [5.3, 3.27], [6.65, 3.74], [6.9, 3.8], [7.4, 3.95]), piste([-.3, 3.85], [0, 3.95], [.2, 4.05], [.69, 4.27], [1.02, 4.42], [1.5, 4.64], [1.8, 4.83], [3.05, 5.29], [3.25, 5.35], [3.5, 5.4], [3.72, 5.46], [4.7, 5.64]), piste([-.3, 5.6], [0, 5.64], [2.3, 6.03], [2.55, 6.09], [4, 6.34], [4.3, 6.37], [6.3, 6.65], [6.6, 6.68]), piste([-.3, 6.66], [0, 6.68], [1.9, 7.08], [3.4, 7.34], [6.6, 7.9], [7.8, 8.08], [9.4, 8.36], [10.4, 8.5], [10.8, 8.55], [11.35, 8.615], [12.5, 8.71], [12.7, 8.72])], DUREES = [0, 7.4, 4.7, 6.6, 12.7]
const secondes = (x, n) => { let a = 0, b = DUREES[n]; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (ALLURES[n](m) < x) a = m; else b = m } return (a + b) / 2 }
const rampe = u => { const a = .012, r = .06, k = 1 / (1 - (a + r) / 2); return u < a ? k * u * u / 2 / a : u > 1 - r ? 1 - k * (1 - u) ** 2 / 2 / r : k * (u - a / 2) }      // off at once, a soft stop
function etapeProche(y) {
  const s13 = FICHE; if (s13 && y >= s13._y - 20) return ETAPES.length - 1
  const tc = tPourY(y); let best = 0, md = 1e9
  for (let i = 0; i < ETAPES.length - 1; i++) { const d = Math.abs(tc - ETAPES[i]); if (d < md) { md = d; best = i } }
  return best
}
let vise = 0, t = 0, tAv = 0, sale = true, survolE = 0, avant = 0, lent = .012, nLents = 0, nRapides = 0, rafId = 0, pret = false, lastPulse = 0
let maxFinesse = Math.min(devicePixelRatio, 2), finesse = maxFinesse, bouge = false, ficheCouvre = false
let lastWheelAt = 0, paveJusqua = 0, navIdx = -1, navFin = 0, dernAct = 0, sensScroll = 0, touchActif = false
let estJoue = false, enCours = false, joueDir = 0, finJeuA = 0, cranCharge = 0, contreCharge = 0, cranElan = 0
const lenis = new T.Lenis({
  autoRaf: false, lerp: .16, smoothWheel: !doux,
  virtualScroll(e) {
    if (e.event.type !== 'wheel') return !enCours && geste.mode !== 1 && geste.mode !== 2      // false: lenis would stop the animation at the first touch
    reveil()
    const ev = e.event, now = performance.now(), dtW = now - lastWheelAt; lastWheelAt = now
    const ady = Math.abs(ev.deltaY), dy = e.deltaY, dir = Math.sign(dy)
    let estPave = false
    if (ev.deltaMode !== 0) { paveJusqua = 0; lenis.options.lerp = .11 }
    else if (ev.deltaX !== 0 || !Number.isInteger(ev.deltaY) || (ady > 0 && ady < 40)) { paveJusqua = now + 400; lenis.options.lerp = .28; estPave = true }
    else if (now < paveJusqua) { lenis.options.lerp = .28; estPave = true }
    else { estPave = dtW <= 32 || ady < 48; lenis.options.lerp = estPave ? .25 : .11 }
    if (doux || !dir) return

    const s13 = FICHE, y = lenis.animatedScroll
    // free scroll inside .fiche; crossing back up past .fiche top launches the return animation to step 12
    if (!enCours && s13 && y >= s13._y - 4) {
      if (dir > 0 || y > s13._y + 12) { cranCharge = 0; return }
      // at the very top of .fiche scrolling UP: glide back out to the completed "nano" word
      if (ev.cancelable) ev.preventDefault()
      vaEtape(ETAPES.length - 2)
      return false
    }

    // 1. A chapter animation is currently playing autonomously: ignore scroll in the same direction so it finishes cleanly
    if (enCours) {
      if (ev.cancelable) ev.preventDefault()
      if (dir !== joueDir) {
        contreCharge += dy
        if (Math.abs(contreCharge) >= (estPave ? 130 : 100)) {
          contreCharge = 0
          vaEtape(navIdx + dir)
        }
      } else {
        contreCharge = 0; cranElan = ady
      }
      return false
    }

    // 2. Just landed at the end of a chapter: absorb any leftover macOS trackpad inertia from the previous gesture
    if (now - finJeuA < 320 && dtW < 55 && (ady < cranElan || ady <= 14)) {
      cranElan = Math.min(cranElan * .92, ady)
      if (ev.cancelable) ev.preventDefault()
      return false
    }

    // 3. Seated at a chapter: gentle elastic resistance, then once pushed past the light threshold, play the next/previous section to completion
    const curIdx = etapeProche(y)
    const cible = clamp(curIdx + dir, 0, ETAPES.length - 1)
    if (cible === curIdx) { cranCharge = 0; return }
    if (cranCharge && Math.sign(cranCharge) !== dir) cranCharge = 0
    cranCharge += dy; cranElan = ady; dernAct = now
    const seuil = estPave ? 95 : 70
    if (Math.abs(cranCharge) < seuil) {
      // light tactile give before the section animation takes over
      const yBase = yPourT(ETAPES[curIdx]), u = Math.abs(cranCharge) / seuil, give = dir * (u ** .82) * 38
      lenis.scrollTo(clamp(yBase + give, 0, document.documentElement.scrollHeight - innerHeight), { lerp: .28, force: true })
      if (ev.cancelable) ev.preventDefault()
      return false
    }
    cranCharge = 0; contreCharge = 0
    if (ev.cancelable) ev.preventDefault()
    vaEtape(cible)
    return false
  }
})
function reveil() {
  if (!pret || rafId || document.hidden) return
  const now = performance.now()
  avant = now
  lenis.time = now - 1000 / 60
  rafId = requestAnimationFrame(boucle)
}
function vaEtape(idx) {
  idx = clamp(idx, 0, ETAPES.length - 1); navIdx = idx; cranCharge = 0; contreCharge = 0; dernAct = 0
  if (INTRO.joue) { INTRO.presse = true; if (attente.isConnected) attente.remove() }
  const but = yPourT(ETAPES[idx]), yCur = lenis.animatedScroll
  if (Math.abs(but - yCur) < 2) { enCours = false; navIdx = -1; return }
  const tBut = ETAPES[idx] ?? FIN + .55, tCur = tPourY(yCur)
  joueDir = but > yCur ? 1 : -1; enCours = !doux
  const long = [1, 2, 3, 4].find(n => Math.min(tBut, tCur) >= ETAPES[n - 1] - .01 && Math.max(tBut, tCur) <= ETAPES[n] + .01), s0 = long && secondes(tCur, long), s1 = long && secondes(tBut, long)
  const dur = doux ? 0 : long ? Math.max(.6, Math.abs(s1 - s0) * (joueDir > 0 ? 1 : .45)) : ETAPES[idx] === null ? 1.15 : clamp(.5 + Math.abs(tBut - tCur) * 2.2, .7, 3.4)
  navFin = performance.now() + dur * 1000 + 80
  lenis.scrollTo(but, { duration: dur, easing: long ? u => u >= 1 ? 1 : (yPourT(ALLURES[long](lerp(s0, s1, rampe(u)))) - yCur) / (but - yCur) : aise, immediate: doux, force: true, onComplete() { enCours = false; navIdx = -1; finJeuA = performance.now(); dernAct = 0; reveil() } })
  reveil()
}
// one chapter on or back, from the arrow of the page or of the keyboard
function avance(sens) {
  const y = lenis.animatedScroll
  if (navIdx >= 0) { vaEtape(navIdx + sens); return }
  if (sens < 0 && y > yPourT(FIN) + 40) { vaEtape(ETAPES.length - 2); return }
  const cur = tPourY(y)
  if (sens > 0) {
    const idx = ETAPES.findIndex(v => v === null || v > cur + .06)
    vaEtape(idx < 0 ? ETAPES.length - 1 : idx)
  } else {
    let idx = 0; for (let i = ETAPES.length - 2; i >= 0; i--) if (ETAPES[i] < cur - .06) { idx = i; break }
    vaEtape(idx)
  }
}
function lis() {
  const y = lenis.animatedScroll
  vise = tPourY(y)
  const s13 = FICHE, fin = s13 ? y + H >= s13._y + 4 : vise >= FIN
  if (fin !== estFin) { estFin = fin; racineS.classList.toggle('fin', fin) }
  const cov = !!s13 && y >= s13._y + 2; if (cov !== ficheCouvre) { ficheCouvre = cov; if (!cov) sale = true }
}
let ANNEAU, lastW = 0
function taille(force) {
  // Hv: the height really in sight, where the text stands. On a phone the picture goes on behind the browser's bar, but nothing must be framed there
  const nw = innerWidth, nh = toile.clientHeight || innerHeight, hv = Math.min(nh, $('.txt').clientHeight || nh)
  if (!force && petit && nw === lastW && Math.abs(nh - H) < 160 && Math.abs(hv - Hv) < 24) return      // ignore mobile URL-bar height jitter
  lastW = nw; W = nw; H = nh; Hv = hv; portrait = W / H < .9; maxFinesse = Math.min(devicePixelRatio, 2); finesse = Math.min(finesse, maxFinesse)
  rendu.setPixelRatio(finesse); rendu.setSize(W, H, false); compose(portrait); prepareChute(MOT.c[2] + 60 + (portrait ? .43 : .46) * H * Math.max(POINT.w / (portrait ? .89 : .88) / W, MOT.h / (portrait ? .7 : .76) / Hv)); if (feuille >= 0) aplat(portrait ? 1 : 0); rail(); $('#fils').setAttribute('viewBox', `0 0 ${W} ${H}`)
  const a = $('#attente .anneau')?.getBoundingClientRect()
  if (a && a.width) ANNEAU = { x: a.x + a.width / 2, y: a.y + a.height / 2, d: a.width * 2 * RG.R / 640 }
  else { const d = Math.min(H * .44, W * .58); ANNEAU = { x: W / 2, y: H / 2 - d * .12, d: d * 2 * RG.R / 640 } }
  SEC.forEach(s => { s._i = +s.dataset.i; s._d = +(s.dataset.d ?? 1); s._y = s.offsetTop; s._h = s.offsetHeight })
  for (const l of ETI) { l._w = l.el.offsetWidth; l._h = l.el.offsetHeight }
  for (const c of COTES) { const prev = c.bEl.textContent; c.bEl.textContent = c.cm; c.w = c.el.offsetWidth; c.h = c.el.offsetHeight; c.bEl.textContent = prev }
  for (const c of BOITES) c.w = c.el.offsetWidth
  if (filOK) measureFil()
  lenis.resize(); lis(); pT = -1; lastLx = 1e9; contact.sale(); sale = true; reveil()
}
const sceneVis = [], mondeVis = []
function enVerre() {      // second pass, over the first: the shells only, as glass (zero allocations)
  for (let i = 0; i < scene.children.length; i++) { const o = scene.children[i]; sceneVis[i] = o.visible; o.visible = o === monde }
  for (let i = 0; i < monde.children.length; i++) { const o = monde.children[i]; mondeVis[i] = o.visible; o.visible = o === LOTS[0] || o === LOTS[1] || o === LOTS[2] }
  scene.overrideMaterial = VERRE; rendu.autoClear = false; rendu.render(scene, cam); scene.overrideMaterial = null; rendu.autoClear = true
  for (let i = 0; i < scene.children.length; i++) scene.children[i].visible = sceneVis[i]
  for (let i = 0; i < monde.children.length; i++) monde.children[i].visible = mondeVis[i]
}
function renderScene() {
  const fullGlass = uni.uV.value >= 1400
  if (fullGlass) {
    LOTS[0].visible = LOTS[1].visible = LOTS[2].visible = false
    rendu.render(scene, cam)
    LOTS[0].visible = LOTS[1].visible = LOTS[2].visible = true
    enVerre()
  } else {
    rendu.render(scene, cam)
    if (uni.uV.value > -50) enVerre()
  }
}
function image(muet, force) {
  const poseSale = figure(t, force), lumSale = cadre(t)
  if (petit) { const mm = Math.exp(vCam[5]) / finesse, n = mm > (niveau ? 1 : 1.15) ? 1 : 0; if (n !== niveau) niveler(niveau = n) }      // under one pixel of difference
  const kk = P.k(t), ee = P.e(t) * (1 - sm(FRONT + .08, CLAQUE, t)), bl = P.bleu(t), sSol = (1 - ee * (1 - kk)) * INTRO.ombre * (1 - .75 * clamp((P.verre(t) + 60) / 1480, 0, 1))
  const sx = lettres.visible ? (t < .05 ? MOT.c[0] : lerp(cCam[0], etat.x, t < 5 ? sm(.05, .62, t) : 0)) : etat.x
  contact.voir(sx, cCam[1] * .3, lerp(.62, .5, bl) * sSol, lerp(.2, .42, bl) * sSol * (1 - kk), sombre, poseSale, !kk && !ee, force)
  if ((poseSale || lumSale || force) && uni.uV.value < 1400) rendu.shadowMap.needsUpdate = true
  renderScene(); if (!muet) habille(t)
}
function imagePulse(on, ne) {      // lightweight rest-state redraw: skips pose, camera, shadows and DOM
  if (on > .01 && gareOK && gare.visible) {
    for (let i = 0; i < 4; i++) { const m = ONDES[i], u = (((t - 6.3) * 4 + ondePhase + i / 4) % 1 + 1) % 1; m.scale.setScalar(90 + 500 * u); m.material.opacity = on * .8 * (1 - u) ** 1.5 * Math.min(1, u * 8) }
    if (BATTERIE) BATTERIE.u.uBat.value = .5 + .5 * Math.sin(ondePhase * 2 * Math.PI)
  }
  if (ne > .004 && nerfOK) {
    uNerf.uPh.value = nerfPhase; CERVEAU.u.uBat.value = (.5 + .5 * Math.cos((nerfPhase - .03) * 2 * Math.PI)) ** 1.6
  }
  renderScene()
}
function boucle(ici) {
  const brut = Math.max(0, (ici - avant) / 1000), dt = Math.min(.05, brut); avant = ici
  lenis.raf(ici)
  if (INTRO.joue) { ouverture(INTRO.s + (INTRO.presse || vise > .015 ? dt * 4 : dt)); if (vise > .1 && attente.isConnected) attente.remove(); sale = true }
  if (t !== vise) { tAv = t; t = vise; sale = true } else tAv = t
  if (enCours !== estJoue) { estJoue = enCours; racineS.classList.toggle('joue', enCours); if (enCours) racineS.classList.add('revu') }
  const o = orbite, f = Math.exp(-4.4 * dt), vit = dt > 0 ? Math.abs(t - tAv) / dt : 0; bouge = vit > .02 || Math.abs(lenis.velocity) > .5
  if (!o.tient) { if (bouge && Math.abs(o.a) + Math.abs(o.e) > .02) { o.a *= f; o.e *= f; o.va = 0; sale = true } else if (Math.abs(o.va) > .02) { o.a += o.va * dt * 60; o.va *= f; sale = true } }
  const sv = survol ? 1 : 0; if (Math.abs(sv - survolE) > .008) { survolE += (sv - survolE) * (1 - Math.exp(-13 * dt)); sale = true } else if (survolE !== sv) { survolE = sv; sale = true }
  // if a user stopped mid-section (via touch or scrollbar), automatically finish that section's animation; a tiny incomplete wheel nudge springs softly back
  if (enCours && ici > navFin && Math.abs(lenis.velocity) < .2) { enCours = false; navIdx = -1 }
  if (!doux && !enCours && !touchActif && !orbite.tient && !INTRO.joue && dernAct > 0 && ici - dernAct > 170 && Math.abs(lenis.velocity) < .65) {
    const s13 = FICHE, y = lenis.animatedScroll
    if (!s13 || y < s13._y - 20) {
      if (Math.abs(cranCharge) > 0) {
        const yB = yPourT(ETAPES[etapeProche(y)])
        cranCharge = 0; dernAct = 0
        if (Math.abs(yB - y) > 2) lenis.scrollTo(yB, { duration: .24, easing: u => 1 - (1 - u) ** 3, force: true })
      } else {
        const pr = etapeProche(y)
        if (Math.abs(yPourT(ETAPES[pr]) - y) < 24) { dernAct = 0 }
        else {
          let cible = -1
          if (sensScroll >= 0) {
            cible = ETAPES.findIndex(v => v !== null && v > t + .01)
            if (cible < 0) cible = ETAPES.length - 2
          } else {
            if (y > yPourT(FIN) + 40) cible = ETAPES.length - 2      // out of .fiche: the word first
            else for (let i = ETAPES.length - 2; i >= 0; i--) if (ETAPES[i] < t - .01) { cible = i; break }
            if (cible < 0) cible = 0
          }
          if (cible >= 0 && Math.abs(yPourT(ETAPES[cible]) - y) > 4) vaEtape(cible)
          else dernAct = 0
        }
      }
    } else { cranCharge = 0; dernAct = 0 }
  }
  const el = cranCharge && !enCours ? clamp(cranCharge / 95, -1, 1) * .035 : 0
  if (Math.abs(el - traceElan) > .0004) { traceElan += (el - traceElan) * (1 - Math.exp(-16 * dt)); sale = true } else traceElan = el

  const onVal = !doux && !document.hidden && !ficheCouvre ? P.onde(t) : 0
  const neVal = !doux && !document.hidden && !ficheCouvre ? P.nerf(t) : 0
  let pulse = false
  if (onVal > .01) { ondePhase = (ondePhase + dt * .55) % 1; pulse = true }
  if (neVal > .004) { nerfPhase = (nerfPhase + dt * .6) % 2; pulse = true }
  if (!document.hidden && !ficheCouvre && filOK) tourne(dt)

  let renduFait = false
  if (sale && !ficheCouvre) {
    sale = false; image(); renduFait = true; lastPulse = ici
  } else if (pulse && !ficheCouvre) {
    if (ici - lastPulse >= 15) { lastPulse = ici; imagePulse(onVal, neVal); renduFait = true }
  } else {
    sale = false
  }
  if (renduFait && brut > .003 && brut < .08) {
    lent += (brut - lent) * .06
    if (lent > .024 && finesse > 1.25) { if (++nLents > 24) { finesse = Math.max(1.25, finesse - .25); nLents = nRapides = 0; lent = .014; rendu.setPixelRatio(finesse); rendu.setSize(W, H, false); sale = true } }
    else if (lent < .014 && finesse < maxFinesse) { if (++nRapides > 90) { finesse = Math.min(maxFinesse, finesse + .25); nRapides = nLents = 0; rendu.setPixelRatio(finesse); rendu.setSize(W, H, false); sale = true } }
    else { nLents = 0; nRapides = 0 }
  }
  const visFil = !doux && !ficheCouvre && filOK && FIL.some(f => f.l._vis)
  const actif = sale || INTRO.joue || enCours || lenis.isAnimating || Math.abs(lenis.velocity) > .01 || o.tient || Math.abs(o.a) + Math.abs(o.e) + Math.abs(o.va) > .02 || Math.abs(sv - survolE) > .001 || dernAct > 0 || Math.abs(traceElan) > .0004 || pulse || visFil
  rafId = 0
  if (actif && !document.hidden) rafId = requestAnimationFrame(boucle)
}

/* ---------- hand: turn the robot, or point at a part once it is flat ---------- */
const bulle = $('#bulle'), bulleB = $('b', bulle), bulleS = $('span', bulle), rayon = new V3()
function piece(ev) {
  if (P.k(t) < 1) return null; if (feuille < 0) aplat(portrait ? 1 : 0)
  rayon.set(ev.clientX / W * 2 - 1, 1 - ev.clientY / H * 2, .5).unproject(cam).sub(cam.position).normalize(); const d = -cam.position.z / rayon.z, x = cam.position.x + rayon.x * d - etat.x, y = cam.position.y + rayon.y * d - etat.y; let m = null, s = 1e9
  for (const b of C) { if (b.fil) continue; const a = (b.pt ? b.e[1] : b.e[0]) / 2 + 5, c = (b.pt ? b.e[0] : b.e[1]) / 2 + 5; if (Math.abs(x - b.px) < a && Math.abs(y - b.py) < c && a * c < s) { m = b; s = a * c } }
  if (!m && Math.abs(x - PL.s[0]) < 340 && Math.abs(y - PL.s[1]) < 560) m = 'fil'; return m
}
const NOM = { fil: EN ? { titre: 'Main harness, from base to hand', matiere: 'Copper and silicone', achat: true } : { titre: 'Le faisceau, du socle à la main', matiere: 'Cuivre et silicone', achat: true } }
const TITRES_EN = EN ? {
  chassis: 'Base · 4 mm aluminum plate', lest: 'Steel ballast in three plates', equerre_pied: 'Base · aluminum S-foot bracket',
  cassette_avant: 'Front wheel module', cassette_arriere: 'Rear wheel module', palier_roue: '3D-printed wheel block',
  axes_pied: 'Two M6 S-foot pins', support_avant_gauche: 'Front-left mount: XT60 port, switch, two terminals',
  bornes_charge: 'Charging port lever terminals: W7, W8 (221-412)', prise_charge: 'XT60 charging port and main switch',
  batterie: '12 V 30 Ah Li-ion battery', sangles: 'Two 30 mm hook-and-loop straps', berceau_batterie: 'Cradle: battery, ballast bar, Pi, wheel board',
  faisceau_roues: 'Harness: wheels', faisceau_commande: 'Harness: control', vis_platine: 'Base electronics hardware',
  relais_roues: 'Wheel relay, Pololu 2480', diode_frein: 'TVS diode 1.5KE15A', bride_frein: 'Brake resistor clamp',
  resistance_frein: 'Brake resistor 1 Ω, 15 W, SQP15', borne_12v: 'Switched 12 V and e-stop lever terminals: W3, WR (221-413)',
  bornes: 'Lever terminals: W1 (221-615), W2, W5, W6 (221-412)', fusibles_fils: 'F2 switch (5 A) and F3 charge fuses',
  fusible_f1: 'F1 main battery fuse: cuts all power', barre_acier: 'Ballast: six 150 × 60 × 5 steel plates',
  convertisseur_5v: '12 V to 5 V, 5 A USB-C converter', platine: 'Board tray: fuses, relay, terminals, brake resistor',
  calculateur: 'Raspberry Pi 5 and heatsink', cartes_servo: 'Waveshare Bus Servo Adapter (A), wheels',
  porte_fusibles: '6-way fuse block with 0 V busbar', relais: '12 V 80 A changeover relay and terminals',
  adaptateur_lidar: 'LiDAR USB adapter', plots_moteurs: 'Wheel motor thermal pads', faisceau_batterie: 'Harness: battery',
  faisceau_charge: 'Harness: charging', faisceau_arret: 'Harness: e-stop', faisceau_s: 'Harness: S-column',
  faisceau_usb: 'Harness: USB', cable_usb_roues: 'Cable: wheels USB', cable_lidar: 'Cable: LiDAR',
  cable_alim_pi: 'Cable: Pi power', cable_roues_avant: 'Cable: front wheels', cable_roues_arriere: 'Cable: rear wheels',
  lien_avant: 'Front wheel motors link', lien_arriere: 'Rear wheel motors link', arret_urgence: 'Emergency stop Schneider XB4BS8444',
  support_arret: 'Emergency stop collar', visserie_socle: 'Base hardware: 8 M6 and 8 M4', lidar: 'RPLIDAR C1 LiDAR and mount',
  vis_lidar: 'LiDAR screws', embase_lidar: 'LiDAR base', servo_st3215: 'Servo ST-3215-C018', roue: 'Mecanum wheel Ø96',
  essieu_roue: 'Wheel axle: goBILDA 1911 shaft, Hyper Hub 1310, two 608-2RS',
  s1_1: 'S1, part 1 of 4', s1_2: 'S1, part 2 of 4', s1_3: 'S1, part 3 of 4', s1_4: 'S1, part 4 of 4',
  vis_s1: 'S1 M4 screws (one per split, three for J1 plate)', vis_j1s2: 'J1-S2 joint screws',
  moyeu_j1: '3D-printed J1 hub', cale_butee_j1: 'J1 floating stop shim', vis_moyeu_j1: 'J1 hub hardware',
  couvercle_j1: 'J1 structural cover', mecanisme_j1: 'J1 actuator cradle', moteur_j1: 'J1 unit: ST-3200 and 14/18/50 planetary (4.57:1)',
  s2_1: 'S2, part 1 of 2', s2_2: 'S2, part 2 of 2', vis_s2: 'S2 M4 screws (one per split, three for J2 plate)',
  moyeu_j2: '3D-printed J2 hub', vis_moyeu_j2: 'J2 hub hardware', vis_j2s3: 'J2-S3 joint screws',
  couvercle_j2: 'J2 structural cover', mecanisme_j2: 'J2 actuator cradle', moteur_j2: 'J2 unit: ST-3200 and 14/18/50 planetary (4.57:1)',
  s3_1: 'S3, part 1 of 2', s3_2: 'S3, part 2 of 2', vis_s3: 'S3 M4 screws', mecanisme_j3: 'J3 mount in S3',
  capot_j3: 'J3 drum cover', butee_j3: 'J3 mechanical stop', roulement_j3: 'J3 bearing, 6802-2RS (15 × 24 × 5)',
  couvercle_s3: 'S3 cable channel cover', tiroir_gemini: 'Gemini camera drawer', vis_tiroir: 'Gemini drawer screws: one M4 × 16, nut, two M3 × 6',
  vis_tambours_s3: 'J3 cover and channel screws, S3 side', camera_scene: 'Depth camera Orbbec Gemini 335',
  support_hub: 'Top-of-S mount: hub, terminals, arm board, converter', convertisseur_hub: 'Hub 5 V converter, MASTER C1690',
  carte_bras: 'Waveshare Bus Servo Adapter (A), arm', bornes_s3: 'Top-of-S terminals: MH (221-415), PH (221-413), Q5, Q0 (221-412)',
  hub_usb: 'Official Raspberry Pi USB 3 hub and plugs', vis_hub: 'Top-of-S mount screws',
  bras: 'Upper arm, part 1 of 2', bras_2: 'Upper arm, part 2 of 2', vis_bras: 'Upper arm M4 screws',
  embase_j3: 'J3 pivot base, 2 mm sheet', pivot_j3: '3D-printed J3 pivot', couvercles_bras: 'Upper arm channel covers',
  vis_tambours_bras: 'J3 drum and channel screws, arm side', moteur_j3: 'J3 unit: ST-3200 and 14/18/50 planetary (4.57:1)',
  servo_st3200: 'Servo ST-3200-C001', bague_j4: 'J4 rear ring', avant_bras: 'Forearm, part 1 of 2', avant_bras_2: 'Forearm, part 2 of 2',
  vis_avant_bras: 'Forearm M4 screws', capot_j4: 'J4 drum cover', disque_j4: 'J4 output disc, supplied with servo',
  couvercles_avant_bras: 'Forearm channel covers', vis_tambours_avant_bras: 'J4 cover and channel screws',
  servo_j5: 'J5 servo STS3250', poignet: 'Wrist', capot_j5: 'J5 drum cover', visserie_poignet: 'Wrist horn and screws',
  servo_main: 'Hand servo ST-3215-C018', paume: 'Palm and fixed finger', gant_fixe: 'Fixed finger pad',
  camera_prise: 'Hand camera, 32 × 32 mm USB module', prise_camera: 'Palm USB-C socket', tiroir_camera: 'Hand camera drawer',
  visserie_paume: 'Palm horn and screws', doigt: 'Moving finger', gant_mobile: 'Moving finger pad', visserie_doigt: 'Finger horns and screws',
  bornes_j1: 'J1 lever terminals: +, −, signal (221-413)', bornes_j2: 'J2 lever terminals: +, −, signal (221-413)',
} : null
let bulleCible = null, bulleW = 0
function montre(b, ev) {
  if (survol !== b && b !== 'fil') { survol = b; survolE = 0; sale = true; reveil() }
  if (b === 'fil') survol = null
  if (!b) { bulle.hidden = true; bulleCible = null; return }
  if (b !== bulleCible) {
    bulleCible = b; const f = b === 'fil' ? NOM.fil : D.pieces[b.f]; bulle.hidden = false
    bulleB.textContent = EN ? (b === 'fil' ? f.titre : TITRES_EN[b.f] || f.titre) : f.titre.replace(/^Câbles : /, 'Faisceau : ').replace(/ · pièce/, ', pièce')
    const masse = f.masse && (f.masse >= 1000 ? (EN ? (f.masse / 1000).toFixed(1) : (f.masse / 1000).toFixed(1).replace('.', ',')) + ' kg' : f.masse < 1 ? (EN ? 'under 1 g' : 'moins d’un gramme') : Math.round(f.masse) + ' g')
    const orig = f.achat ? (EN ? 'off-the-shelf' : 'du commerce') : f.matiere === 'PETG' || f.matiere === 'TPU 95A' ? (EN ? '3D printed' : 'imprimé en 3D') : (EN ? 'custom-made' : 'fabriqué sur plan')
    bulleS.textContent = [MATIERE[f.matiere] || f.matiere, masse, orig].filter(Boolean).join(' · ')
    bulleW = bulle.offsetWidth
  }
  bulle.style.transform = `translate3d(${clamp(ev.clientX + 18, 10, W - bulleW - 10)}px,${clamp(ev.clientY - 66, 10, H - 80)}px,0)`
}
const MATIERE = EN
  ? { '304 stainless': 'Stainless steel', '1018 steel': 'Steel', 'DD11 steel': 'Steel', Steel: 'Steel', 'TPU 95A': 'Flexible TPU', FR4: 'PCB', Copper: 'Copper', Aluminium: 'Aluminum', '6082-T6': 'Aluminum', '5754-H111': 'Aluminum', 'Aluminium 6082-T6': 'Aluminum', '6061-T6': 'Aluminum', 'Li-ion': 'Lithium-ion', PC: 'Polycarbonate', PA: 'Polyamide', PA66: 'Polyamide', Ceramic: 'Ceramic', Nylon: 'Nylon', Epoxy: 'Epoxy', 'Câble silicone': 'Silicone cable' }
  : { '304 stainless': 'Inox', '1018 steel': 'Acier', 'DD11 steel': 'Acier', Steel: 'Acier', 'TPU 95A': 'TPU souple', FR4: 'Carte électronique', Copper: 'Cuivre', Aluminium: 'Aluminium', '6082-T6': 'Aluminium', '5754-H111': 'Aluminium', 'Aluminium 6082-T6': 'Aluminium', '6061-T6': 'Aluminium', 'Li-ion': 'Lithium-ion', PC: 'Polycarbonate', PA: 'Polyamide', PA66: 'Polyamide', Ceramic: 'Céramique', Nylon: 'Nylon', Epoxy: 'Époxy' }
let px = 0, py = 0
addEventListener('pointerdown', e => { cranCharge = 0; dernAct = 0; if (e.target.closest('a,button,.fiche')) return; if (P.k(t) >= 1) { montre(piece(e), e); return } orbite.tient = true; orbite.va = 0; px = e.clientX; py = e.clientY; racineS.classList.add('tient'); reveil() })
addEventListener('pointermove', e => { if (orbite.tient) { const dx = e.clientX - px, dy = e.clientY - py; px = e.clientX; py = e.clientY; orbite.a -= dx * .28; orbite.va = -dx * .28; if (e.pointerType === 'mouse') orbite.e = clamp(orbite.e + dy * .2, -25, 60); sale = true; reveil() } else if (e.pointerType === 'mouse') { if (P.k(t) >= 1) montre(piece(e), e); else if (survol || !bulle.hidden) { survol = null; bulle.hidden = true; bulleCible = null; sale = true; reveil() } } })
for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { if (orbite.tient) { orbite.tient = false; racineS.classList.remove('tient'); reveil() } })
let lastY = 0
lenis.on('scroll', () => { const y = lenis.animatedScroll; lis(); if (Math.abs(y - lastY) > 1) { if (!enCours) { sensScroll = Math.sign(y - lastY); dernAct = performance.now() } lastY = y; if (survol || !bulle.hidden) { survol = null; bulle.hidden = true; bulleCible = null } } reveil() })
addEventListener('scroll', () => { lis(); reveil() }, { passive: true })
// a finger does what the arrow does: a short pull with some give, then the chapter plays at its own pace. The browser's own scroll (and its inertia) would fight with it, so it only keeps the last part of the page
const geste = { x: 0, y: 0, mode: 0 }      // mode: 0 not known yet, 1 ours, 2 played, 3 the browser's
addEventListener('touchstart', e => { touchActif = true; geste.x = e.touches[0].clientX; geste.y = e.touches[0].clientY; geste.mode = doux || e.touches.length > 1 ? 3 : 0; reveil() }, { passive: true })
addEventListener('touchmove', e => {
  if (geste.mode === 3 || e.touches.length > 1) { geste.mode = 3; return }
  const dy = geste.y - e.touches[0].clientY, dx = geste.x - e.touches[0].clientX, dir = Math.sign(dy), y = lenis.animatedScroll
  if (!geste.mode) {
    if (Math.abs(dx) > Math.abs(dy) || !dir || (!enCours && y >= FICHE._y - 4 && (dir > 0 || y > FICHE._y + 12))) { geste.mode = 3; return }
    geste.mode = 1; if (orbite.tient) { orbite.tient = false; racineS.classList.remove('tient') }
  }
  if (e.cancelable) e.preventDefault()
  if (geste.mode === 2 || !dir || lenis.isStopped) return
  if (enCours) { if (dir === joueDir) { if (Math.abs(dy) > 20) geste.mode = 2 } else if (Math.abs(dy) > 60) { geste.mode = 2; vaEtape(navIdx + dir) } return }
  const ici = etapeProche(y), cible = clamp(ici + dir, 0, ETAPES.length - 1); if (cible === ici) return
  if (Math.abs(dy) < 44) { cranCharge = dy; dernAct = performance.now(); lenis.scrollTo(Math.max(0, yPourT(ETAPES[ici]) + dir * (Math.abs(dy) / 44) ** .82 * 38), { lerp: .28, force: true }); reveil(); return }
  geste.mode = 2; vaEtape(cible)
}, { passive: false })
for (const n of ['touchend', 'touchcancel']) addEventListener(n, () => { touchActif = false; if (geste.mode === 1 && !enCours) dernAct = performance.now(); reveil() }, { passive: true })
addEventListener('keydown', e => {
  if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || lenis.isStopped) return
  if (e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return
  const k = e.key
  if (k !== 'ArrowDown' && k !== 'ArrowUp' && k !== 'PageDown' && k !== 'PageUp' && k !== 'Home' && k !== 'End') return
  e.preventDefault(); if (e.repeat) return
  if (k === 'Home') { vaEtape(0); return }
  if (k === 'End') { vaEtape(ETAPES.length - 1); return }
  const bas = k === 'ArrowDown' || k === 'PageDown', s13 = FICHE, y = lenis.animatedScroll
  // inside .fiche: allow smooth scrolling to the footer on Down, or back to .fiche top before leaving on Up
  if (s13 && y >= s13._y - 4) {
    const maxY = document.documentElement.scrollHeight - innerHeight
    if (bas) { if (y < maxY - 4) { lenis.scrollTo(maxY, { duration: doux ? 0 : .6, easing: aise, immediate: doux, force: true }); reveil() } return }
    if (y > s13._y + 40) { lenis.scrollTo(s13._y, { duration: doux ? 0 : .6, easing: aise, immediate: doux, force: true }); reveil(); return }
    vaEtape(ETAPES.length - 2); return
  }
  avance(bas ? 1 : -1)
}, { capture: true })
addEventListener('resize', () => taille(false))
document.addEventListener('visibilitychange', () => { racineS.classList.toggle('cache', document.hidden); if (!document.hidden) reveil() })
document.fonts?.ready.then(() => {
  SEC.forEach(s => { s._y = s.offsetTop; s._h = s.offsetHeight })
  for (const l of ETI) { l._w = l.el.offsetWidth; l._h = l.el.offsetHeight }
  for (const c of COTES) { const prev = c.bEl.textContent; c.bEl.textContent = c.cm; c.w = c.el.offsetWidth; c.h = c.el.offsetHeight; c.bEl.textContent = prev }
  for (const c of BOITES) c.w = c.el.offsetWidth
  if (filOK) measureFil()
  lenis.resize()
})

/* ---------- background progressive warmup: prepares chapters 2–6 quietly after opening ---------- */
const idle = fn => typeof requestIdleCallback === 'function' ? requestIdleCallback(fn, { timeout: 400 }) : setTimeout(fn, 100)
// what comes next is built, then rehearsed, in the order of the page: each new thing is drawn once while the page rests, and covered by the right picture before the
// screen shows it, so its first real appearance costs nothing. Nothing big happens while something moves; what is needed sooner is built on demand
const repete = x => () => { const ici = t; t = x; image(true, true); t = ici; image(true, true); sale = true; return true }
const PREPARE = [
  () => { ensureEclate(); return true }, repete(4.2), () => gareOK, repete(5.85), repete(6.36), repete(6.5), () => visionStep(petit ? 4 : 6), repete(7.05), repete(7.3), repete(8.1), repete(8.4),
  () => { ensureFil(); return true }, () => { ensureNerf(); return true }, repete(9.2), repete(9.6), () => { if (feuille < 0) aplat(portrait ? 1 : 0); return true }, repete(10.3), repete(11.6)
]
function prechauffe() {
  ensureGare(); let n = 0
  const suite = () => {
    if (n >= PREPARE.length) return
    if (document.hidden || INTRO.joue || bouge || enCours || ficheCouvre || orbite.tient || touchActif || !PREPARE[n]()) { setTimeout(suite, document.hidden ? 500 : 60); return }
    n++; setTimeout(suite, 40)
  }
  setTimeout(suite, 300)
}

/* ---------- opening: the loader's picture gives way to the same Nano in 3D as the orange flies off, then the camera steps back ---------- */
const attends = s => new Promise(r => setTimeout(r, s * 1000)), attente = $('#attente')
history.scrollRestoration = 'manual'; scrollTo(0, 0); taille(true); await rendu.compileAsync(scene, cam); chargement.va(.96); ouverture(99); image(true, true)      // the letters and the orange, once, behind the loader
t = vise = tAv = 0; ouverture(doux ? 99 : 0); image(false, true); lenis.stop(); chargement.va(1); await chargement.fini
function entre() { pret = true; racineS.classList.add('pret'); lenis.start(); ouverture(doux ? 99 : 0); sale = true; reveil() }
entre(); setTimeout(() => attente.remove(), 1200); prechauffe()
$('#suite').addEventListener('click', () => { if (!lenis.isStopped) avance(1) })
$('#revoir').addEventListener('click', async e => { e.preventDefault(); enCours = false; navIdx = -1; cranCharge = 0; contreCharge = 0; dernAct = 0; racineS.classList.add('repart'); await attends(.45); racineS.classList.remove('pret', 'revu'); lenis.scrollTo(0, { immediate: true, force: true }); t = vise = tAv = 0; ficheCouvre = false; await attends(.1); racineS.classList.remove('repart'); entre() })
window.NANO = { orange, get t() { return t }, ETAPES, vaEtape, INTRO, ouverture(s) { ouverture(s); INTRO.joue = false; image(false, true) }, va(x) { enCours = false; navIdx = -1; cranCharge = 0; contreCharge = 0; dernAct = 0; vise = t = tAv = x; image(false, false); if (filOK) tourne(0); reveil(); return calcHauteur() }, C, P, CAM, cam, orbite, D, regarde(a) { Object.assign(orbite, a); image(false, false); reveil() },
  boite(re, x) { t = vise = tAv = x; image(false, true); const o = [1e9, 1e9, -1e9, -1e9]; for (const b of C) if (new RegExp(re).test(b.f)) for (let i = 0; i < 8; i++) { const e = [i & 1 ? .5 : -.5, i & 2 ? .5 : -.5, i & 4 ? .5 : -.5]; p1.copy(b.c); for (let k = 0; k < 3; k++) p1.addScaledVector(v1.fromArray(b.R.elements, k * 4), e[k] * b.e[k]); const p = proj(p1.applyMatrix4(b.M4)); o[0] = Math.min(o[0], p.x / W); o[1] = Math.min(o[1], p.y / H); o[2] = Math.max(o[2], p.x / W); o[3] = Math.max(o[3], p.y / H) } return o.map(v => +v.toFixed(3)) } }
