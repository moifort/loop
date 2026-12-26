// The home page: one day with Nano, in one continuous shot. The orange of the opening lifts off and becomes the sun, a house builds itself around the robot,
// and the light of that day is a real one (source/maison). The robot is the real CAD, the same files as the technical page (caracteristiques/, nano.js).
// Robot frame, in mm: x forward, y left, z up. Time t is in seconds, from the first move to the last.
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
const sm = (a, b, t) => smoothstep(t, a, b), adouci = u => u * u * u * (u * (u * 6 - 15) + 10)

/* ---------- tracks of [time, value]. One smooth curve goes through the keys (monotone cubic): it only rests where two keys are equal ---------- */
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

/* ---------- the arm: from where the hand must be to the angles of the joints ---------- */
// r: distance of the grip from J2's axis, z: its height, f: how far the hand points down (degrees), haut: S unfolded or folded. Checked against the CAD's own links (NANO.verifie)
const L1 = 380, L2 = 340, L3 = 166.7, EPAULE = 261, DECAL = 18.9
function bras({ r, z, f, haut = true, j6 = 0 }) {
  const sg = haut ? -1 : 1, a3 = (haut ? f : -f) * rad, d = Math.abs(j6) < 45 ? DECAL : 0
  const X = r - EPAULE - L3 * Math.cos(a3) + d * Math.sin(a3) * (haut ? 1 : 1), Y = sg * (z - (haut ? 1245 : 201)) - L3 * Math.sin(a3) - d * Math.cos(a3)
  const c = clamp((X * X + Y * Y - L1 * L1 - L2 * L2) / (2 * L1 * L2), -1, 1), a4 = -Math.acos(c), a1 = Math.atan2(Y, X) - Math.atan2(L2 * Math.sin(a4), L1 + L2 * Math.cos(a4))
  return { j3: a1 / rad, j4: a4 / rad, j5: (a3 - a1 - a4) / rad }
}

/* ---------- the day. Each chapter starts at one of these seconds; the page rests at the end of each ---------- */
const AUBE = 0, MATIN = 8, JEUX = 17.6, VITRE = 28.4, SOIR = 38.6, NUIT = 49, DEMAIN = 59.5, FIN = 65
const ETAPES = [0, MATIN, JEUX, VITRE, SOIR, NUIT, DEMAIN, FIN, null]
const BALLE = { x: 440, y: -613.7 }      // where the orange comes to rest in the opening
const PLI = { j1: 180, j2: 0, j3: 111.7, j4: -130, j5: -100, j6: -90, j7: 0 }, DEBOUT = { j1: 0, j2: 0, j3: 73.2, j4: -105.9, j5: 42.7, j6: 0, j7: 26 }
const JOINTS = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'], CLES = Object.fromEntries(JOINTS.map(j => [j, []])), P = {}
const le = d => (...k) => piste(...k.map(([s, v]) => [d + s, v]))                       // a track whose keys are written in seconds of its chapter
const suite = (...l) => piste(...l.flatMap(([d, ...k]) => k.map(([s, v]) => [d + s, v])))      // several chapters, one after the other: [start, [second, value]...]
const jalon = (t, q) => { for (const j in q) CLES[j].push([t, q[j]]) }

// things and where they are. The house itself is in source/maison/maison.py
const VITRE_Y = 1940, YV = 1450, GANT = { l: 215, h: 125, e: 26 }, FEN = { x0: -415, x1: 408, z0: 392, z1: 2108 }, RAIES = [292, 96, -100, -298], ZHAUT = 1985, ZBAS = 560
const QUAI = { x: -950, y: 1330 }
const TASSE = { x: 1290, y: -268.9, z: 720, r: 36, h: 92 }, EVIER = { x: 1850, y: 1500, z: 903 }, BAC = { x: -1822, y: -80 }, AXE = { x: -1250, y: 250 }      // AXE: the axis the folded arm turns around while Nano picks the toys up
const JOUETS = [{ a: -113, r: 640, z: 7.5, h: 30, n: 'cube' }, { a: -84, r: 668, z: 7.5, h: 34, n: 'balle' }, { a: -57, r: 612, z: 7.5, h: 30, n: 'auto' }]
const PRISES = [3.75, 6.05, 8.25].map(s => JEUX + s), LACHERS = [4.95, 7.2, 9.35].map(s => JEUX + s), A_BAC = -153

// the base: x and y on the floor, and which way it faces
P.x = suite([AUBE, [0, 0]], [MATIN, [.2, 0], [2, 657], [3.8, 657], [4.7, 500], [5.7, 1120], [6.9, EVIER.x - 18.9], [8.1, EVIER.x - 18.9]], [JEUX, [0, EVIER.x - 18.9], [1.3, 1050], [3.1, AXE.x + 261]], [VITRE, [.3, AXE.x + 261], [2.5, RAIES[0]], [4.25, RAIES[0]], [4.6, RAIES[1]], [5.7, RAIES[1]], [6.05, RAIES[2]], [7.15, RAIES[2]], [7.5, RAIES[3]], [8.9, RAIES[3]]], [SOIR, [.2, RAIES[3]], [2.2, -760], [5.9, -760], [8.2, -330]], [NUIT, [.7, -330], [2.2, 100], [2.9, 100], [4.9, QUAI.x]], [DEMAIN, [.9, QUAI.x], [4.2, -260]])
P.y = suite([AUBE, [0, 0]], [MATIN, [.2, 0], [1.8, -250], [3.8, -250], [4.7, -140], [5.8, 600], [6.9, 867], [8.1, 867], [9.2, 780]], [JEUX, [0, 780], [1.4, 660], [3.1, AXE.y]], [VITRE, [.3, AXE.y], [2.5, YV], [8.65, YV], [9.7, 1250]], [SOIR, [.2, 1250], [2.2, 1000], [5.9, 1000], [8.2, 330]], [NUIT, [.7, 330], [2.2, 700], [3.4, 700], [4.9, QUAI.y], [10, QUAI.y]], [DEMAIN, [.3, QUAI.y], [1.9, 760], [4.2, 760]])
P.cap = suite([AUBE, [0, 0]], [MATIN, [4.1, 0], [6.5, 90], [9.4, 90]], [JEUX, [.5, 90], [2.7, 0]], [VITRE, [.4, 0], [2.3, 90], [8.9, 90]], [SOIR, [.2, 90], [2.1, 0], [5.8, 0], [8, -90]], [NUIT, [.7, -90], [2.4, -180], [10, -180]], [DEMAIN, [1.6, -180], [4.2, -110]])

// folding and unfolding, as on the technical page: these paths were checked on the CAD, contact by contact. u goes from 0 to 1
const DEPLIE = { j1: piste([.216, 180], [.919, 0]), j2: piste([0, 0], [.27, -90], [.486, -90], [.81, 0]), j3: piste([.084, 111.7], [.324, 80], [.649, 102], [1, 73.2]), j4: piste([.084, -130], [.324, -118], [.649, -124], [1, -105.9]), j5: piste([.084, -100], [.324, -52], [.649, 10], [1, 42.7]), j6: piste([.084, -90], [.324, 0], [1, 0]), j7: piste([.084, 0], [.324, 26], [1, 26]) }
function plie(t0, t1, sens, n = 22) { for (let i = 0; i <= n; i++) { const u = i / n, q = {}; for (const j of JOINTS) q[j] = DEPLIE[j](sens > 0 ? u : 1 - u); jalon(lerp(t0, t1, u), q) } }
// a gesture of the hand, given in space: the joints follow
function tend(t0, t1, f, pas = 1 / 10) { const n = Math.ceil((t1 - t0) / pas); for (let i = 0; i <= n; i++) { const t = lerp(t0, t1, i / n), g = f(t), q = bras(g); q.j2 = (g.haut === false ? 1 : -1) * (g.a || 0); jalon(t, q) } }
// where a point of the room is for the arm: its direction and its distance from J2's axis, whatever the base is doing
function vise2(t, X, Y) { const c = P.cap(t) * rad, ax = P.x(t) - 261 * Math.cos(c), ay = P.y(t) - 261 * Math.sin(c), dx = X - ax, dy = Y - ay; let a = Math.atan2(dy, dx) / rad - P.cap(t); a = ((a + 540) % 360) - 180; return { a, r: Math.hypot(dx, dy) } }

{ // AUBE: it wakes up and waves
  jalon(0, PLI); plie(AUBE + 2.6, AUBE + 5.2, 1)
  const r = le(AUBE), R = r([5.2, 641], [6.1, 700], [7, 700], [7.9, 641]), Z = r([5.2, 773.9], [6.1, 1500], [7, 1500], [7.9, 773.9]), F = r([5.2, 10], [6.1, -62], [7, -62], [7.9, 10])
  // DEBOUT, written as a place in space: r 641, z 774, hand 10 degrees down
  const D0 = debout(); tend(AUBE + 5.4, AUBE + 7.9, t => ({ r: lerp(D0.r, 700, sm(AUBE + 5.4, AUBE + 6.3, t) - sm(AUBE + 7, AUBE + 7.9, t)), z: lerp(D0.z, 1500, sm(AUBE + 5.4, AUBE + 6.3, t) - sm(AUBE + 7, AUBE + 7.9, t)), f: lerp(10, -58, sm(AUBE + 5.4, AUBE + 6.3, t) - sm(AUBE + 7, AUBE + 7.9, t)) }))
  for (const [s, v] of [[5.6, 0], [6.15, 34], [6.45, -30], [6.75, 30], [7.05, -18], [7.5, 0]]) CLES.j6.push([AUBE + s, v])
  for (const [s, v] of [[5.6, 26], [6.2, 62], [7, 62], [7.7, 26]]) CLES.j7.push([AUBE + s, v])
}
function debout() { const a1 = 73.2 * rad, a2 = a1 - 105.9 * rad, a3 = 10 * rad; return { r: 261 + L1 * Math.cos(a1) + L2 * Math.cos(a2) + L3 * Math.cos(a3) - DECAL * Math.sin(a3), z: 1245 - L1 * Math.sin(a1) - L2 * Math.sin(a2) - L3 * Math.sin(a3) - DECAL * Math.cos(a3) } }
{ // MATIN: the mug, from the table to the kitchen
  const D0 = debout(), g = le(MATIN), zt = TASSE.z + 50.1, ze = EVIER.z + 50.1
  const R = g([.5, D0.r], [2.1, 752], [2.95, 894.7], [3.5, 894.7], [4.4, 742], [6.4, 742], [7.2, 894.7], [8.25, 894.7], [9.1, 728], [9.5, D0.r]), Z = g([.5, D0.z], [1.9, zt], [3.45, zt], [4.3, 990], [6.4, 1070], [7.1, 1050], [7.9, ze], [8.3, ze], [9.1, 1010], [9.5, D0.z]), F = g([.5, 10], [1.9, 0], [8.4, 0], [9.5, 10])
  tend(MATIN + .5, MATIN + 9.5, t => ({ r: R(t), z: Z(t), f: F(t), j6: 90 }))
  for (const [s, v] of [[.4, 0], [1.6, 90], [8.7, 90], [9.5, 0]]) CLES.j6.push([MATIN + s, v])
  for (const [s, v] of [[.5, 26], [1.8, 84], [3, 84], [3.35, 67], [8.05, 67], [8.4, 84], [9.5, 26]]) CLES.j7.push([MATIN + s, v])
}
{ // JEUX: Nano folds on its way, then turns its arm like a crane, toy after toy
  jalon(JEUX + .3, DEBOUT); jalon(JEUX + .95, { j1: 0, j2: -45, j3: 102, j4: -124, j5: 10, j6: 0, j7: 26 }); jalon(JEUX + 1.2, { j2: -90 }); jalon(JEUX + 1.75, { j3: 92, j4: -121, j5: -20 }); jalon(JEUX + 2.35, { j1: 180, j3: 80, j4: -118, j5: -52, j6: 0 })
  const A = [], R = [], Z = [], J7 = [[2.35, 26], [3.2, 84]]; JOUETS.forEach((o, i) => { const p = PRISES[i] - JEUX, l = LACHERS[i] - JEUX; A.push([p - .42, o.a], [p + .3, o.a], [l - .32, A_BAC], [l + .18, A_BAC]); R.push([p - .42, o.r], [p + .3, o.r], [l - .3, 660], [l + .16, 660]); Z.push([p - .5, 190], [p - .1, o.z + o.h], [p + .08, o.z + o.h], [p + .5, 400], [l - .3, 350], [l + .1, 350], [l + .5, 400]); J7.push([p - .14, 84], [p + .08, 63], [l - .04, 63], [l + .12, 84]) })
  const n = JOUETS.length - 1; A.unshift([2.75, -90]); R.unshift([2.75, 600]); Z.unshift([2.75, 420]); A.push([10.4, -118]); R.push([10.4, 600]); Z.push([10.4, 430]); J7.push([10.4, 40])
  const a = le(JEUX)(...A), r = le(JEUX)(...R), z = le(JEUX)(...Z)
  tend(JEUX + 2.75, JEUX + 10.4, t => ({ a: a(t), r: r(t), z: z(t), f: 90, haut: false }), 1 / 12); for (const [s, v] of J7) CLES.j7.push([JEUX + s, v]); jalon(JEUX + 10.4, { j6: 0, j1: 180 })
}
const penche = piste([560, 42], [1010, 40], [1160, 27], [1310, 12], [1385, 0], [1640, -20], [1985, -50]), ZG = le(VITRE)([2.7, 1720], [3.1, ZHAUT], [3.25, ZHAUT], [4.25, ZBAS], [4.6, ZBAS], [5.7, ZHAUT], [6.05, ZHAUT], [7.15, ZBAS], [7.5, ZBAS], [8.65, ZHAUT], [9.3, 1700])
{ // VITRE: it unfolds on its way, then goes up and down the glass, sliding sideways on its wheels between two passes
  jalon(VITRE + .1, { j1: 180, j2: -118, j6: 0, j7: 40 }); jalon(VITRE + .75, { j2: -90, j3: 80, j4: -118, j5: -52 }); jalon(VITRE + .7, { j1: 180 }); jalon(VITRE + 1.35, { j3: 100, j4: -123, j5: 0 }); jalon(VITRE + 1.55, { j2: -90 }); jalon(VITRE + 1.95, { j1: 0 }); jalon(VITRE + 2.1, { j2: 0 })
  const rg = VITRE_Y - GANT.e - 26 - (YV - 261)
  tend(VITRE + 2.55, VITRE + 9.3, t => { const s = t - VITRE; return { r: rg - 90 * (1 - sm(2.6, 3.05, s)) - 60 * sm(8.7, 9.3, s), z: ZG(t), f: penche(ZG(t)) } })
  jalon(VITRE + 9.3, { j6: 0, j7: 40 }); jalon(VITRE + 1, { j7: 20 }); jalon(VITRE + 8.9, { j7: 20 }); CLES.j7.sort((a, b) => a[0] - b[0])
}
const CUEILLE = { t: SOIR + 5.05, x: 120, y: 1000, z: 1290 }      // where the sun sets: in the hand
{ // SOIR: it reaches for the sun, and brings an orange back
  const g = le(SOIR), R0 = g([1.2, 760], [2.5, 760], [4.15, 780], [5.05, 1141], [5.4, 1141], [6.2, 860], [7.3, 800], [8.6, 930], [10, 930]), Z = g([1.2, 1100], [2.5, 1200], [5.05, CUEILLE.z], [5.4, CUEILLE.z], [6.5, 1180], [8.6, 1150], [10, 1150]), F = g([1.2, 0], [2.5, -4], [5.05, 0], [10, 0])
  tend(SOIR + 1.2, SOIR + 9, t => ({ r: R0(t), z: Z(t), f: F(t) }))
  for (const [s, v] of [[1.2, 0], [9, 0]]) CLES.j6.push([SOIR + s, v])
  for (const [s, v] of [[1.2, 30], [3.2, 84], [4.95, 84], [5.25, 62], [10.1, 62]]) CLES.j7.push([SOIR + s, v])
}
{ // NUIT: it gives the orange, folds, and parks on its plate
  const D0 = debout(); tend(NUIT + .5, NUIT + 1.9, t => { const u = sm(NUIT + .5, NUIT + 1.9, t); return { r: lerp(930, D0.r, u), z: lerp(1150, D0.z, u), f: 10 * u } }); for (const [s, v] of [[.1, 62], [.45, 84], [1.8, 26]]) CLES.j7.push([NUIT + s, v]); CLES.j6.push([NUIT + 1.9, 0])
  plie(NUIT + 1.95, NUIT + 4.2, -1)
}
{ // DEMAIN: up again
  plie(DEMAIN + 1.5, DEMAIN + 4, 1)
}
for (const j of JOINTS) { const l = CLES[j].sort((a, b) => a[0] - b[0]).filter((k, i, L) => !i || k[0] - L[i - 1][0] > 1e-4); P[j] = courbe(l.map(k => k[0]), l.map(k => k[1])) }

// wheels: how far each one has rolled. The base can go any way it likes, so its way is added up, in its own frame
const ROULE = (() => { const pas = 1 / 30, n = Math.ceil(FIN / pas) + 1, av = new Float32Array(n), co = new Float32Array(n); for (let i = 1; i < n; i++) { const t = i * pas, c = P.cap(t) * rad, dx = P.x(t) - P.x(t - pas), dy = P.y(t) - P.y(t - pas); av[i] = av[i - 1] + dx * Math.cos(c) + dy * Math.sin(c); co[i] = co[i - 1] - dx * Math.sin(c) + dy * Math.cos(c) } return t => { const u = clamp(t / pas, 0, n - 1.001), i = Math.floor(u), f = u - i; return [lerp(av[i], av[i + 1], f), lerp(co[i], co[i + 1], f)] } })()

Object.assign(P, {
  lettres: piste([.1, 1], [1.5, 0]),                                                    // the word sinks into the floor
  bati: piste([1, 0], [5.4, 1.25]),                                                    // the house: 0 nothing, 1.25 all there
  // the hour: shown at the top right, and what the light follows
  heure: suite([AUBE, [0, 6.6], [6, 8]], [MATIN, [0, 8], [9.6, 8.4]], [JEUX, [.1, 8.4], [2.6, 11], [10.8, 11.3]], [VITRE, [.1, 11.3], [2.2, 15], [10.2, 15.25]], [SOIR, [.1, 15.25], [2.6, 19], [10.4, 20.2]], [NUIT, [0, 20.2], [4, 22], [5.6, 23], [9.4, 30.5], [10.5, 30.6]], [DEMAIN, [0, 30.6], [4, 32]]),
  // the light that comes in: where from (azimuth, height), how strong. 0 to 1 second: the opening's own light, which swings around with the orange
  saz: suite([AUBE, [.15, -120], [4.6, -225]], [MATIN, [9.6, -225]], [JEUX, [.1, -225], [2.6, -257]], [VITRE, [0, -257], [2.2, -286]], [SOIR, [0, -286], [2.6, -300], [6.4, -304]], [NUIT, [2, -304], [2.2, -252], [10.4, -246]], [DEMAIN, [.6, -246], [.8, -225]]),
  sel: suite([AUBE, [.15, 48.6], [4.6, 25]], [MATIN, [9.6, 25]], [JEUX, [.1, 25], [2.6, 44]], [VITRE, [0, 44], [2.2, 35]], [SOIR, [0, 35], [2.6, 13], [6.4, 7]], [NUIT, [2, 7], [2.2, 34], [10.4, 38]], [DEMAIN, [.6, 38], [.8, 25]]),
  soleil: suite([AUBE, [.6, 1.75], [2, 2.6], [5, 4.6]], [JEUX, [0, 4.6], [2.6, 4.4]], [VITRE, [0, 4.4], [2.2, 4.2], [3.2, 4.2], [8.7, 5]], [SOIR, [0, 5], [2.6, 5.4], [3.8, 5.2], [6, .35], [7, 0]], [NUIT, [2.4, 0], [5.6, 1.7], [10.2, 1.7]], [DEMAIN, [.6, 0], [3.4, 4.6]]),
  s0: suite([AUBE, [1.5, 0], [4.6, 1]], [JEUX, [.1, 1], [2.4, 0]], [DEMAIN, [.8, 0], [3, 1]]), s1: suite([JEUX, [.1, 0], [2.4, 1]], [VITRE, [0, 1], [2.1, 0]]), s2: suite([VITRE, [0, 0], [2.1, 1]], [SOIR, [0, 1], [2.5, 0]]), s3: suite([SOIR, [0, 0], [2.5, 1], [10, 1]]),
  jour: suite([AUBE, [1, .98], [5, 1.02]], [JEUX, [0, 1.02], [2.6, 1.06]], [SOIR, [0, 1.06], [2.8, .7], [4.4, .6], [6.8, .3]], [NUIT, [1, .3], [5.6, .17], [10.4, .18]], [DEMAIN, [0, .18], [3.4, 1.04]]),      // the light of the sky, all around
  lampe: suite([SOIR, [5.2, 0], [6.6, 1]], [NUIT, [4.7, 1], [5.5, 0]]),
  // the orange as the sun. ciel: 0 where it lies, 1 in the sky; sx, sy: where in the picture; sr: its size there; feu: how much it shines
  ciel: suite([AUBE, [.25, 0], [3.4, 1]], [SOIR, [3.1, 1], [5.02, 0]]), feu: suite([AUBE, [.3, 0], [1.5, 1]], [SOIR, [4.6, 1], [5.5, 0]]),
  moufle: suite([VITRE, [2, 0], [2.5, 1]], [SOIR, [.4, 1], [.8, 0]]),
  ess: le(VITRE)([3.25, 0], [4.25, 1], [4.6, 1], [5.7, 2], [6.05, 2], [7.15, 3], [7.5, 3], [8.65, 4]),
  offre: le(NUIT)([.25, 0], [1.35, 1]),
  lune: suite([NUIT, [3.6, 0], [6, 1], [10.4, 1]], [DEMAIN, [0, 1], [1.2, 0]]), gare: suite([NUIT, [1.4, 0], [2.6, 1]], [DEMAIN, [2.2, 1], [3.4, 0]]), onde: suite([NUIT, [5, 0], [5.5, 1], [9.3, 1], [10, .5], [10.5, .5]], [DEMAIN, [0, .5], [.8, 0]]), charge: suite([NUIT, [4.9, 0], [5.5, .06], [9.2, .97], [9.5, 1]], [DEMAIN, [.4, 1], [1.2, 0]]),
})
const ESSUIE = t => { const u = P.ess(t); return u }

/* ---------- the camera: what to look at (in the room), from where, how much must fit, and in which part of the screen ---------- */
// t, target, azimuth, elevation, width and height to fit, then screen area [x0 y0 x1 y1] in landscape and in portrait; m: other values on a portrait screen
const DR = [.36, .06, .98, .95], PH = [.03, .06, .97, .64]
const CAM = [
  { t: 0, c: 'point', az: -90, el: 3, a: [.06, .08, .94, .84], p: [.06, .08, .95, .78] },
  { t: .12, c: 'point', az: -90, el: 3, a: [.06, .08, .94, .84], p: [.06, .08, .95, .78] },
  { t: 2.4, c: [-60, 260, 860], az: -83, el: 9, w: 5200, h: 2700, a: [.12, .1, .96, .94], p: [-.3, .08, 1.3, .8], f: 23 },
  { t: 5.4, c: [-150, 260, 1080], az: -76, el: 12, w: 7300, h: 3100, a: [.31, .1, .99, .96], p: [-.5, .08, 1.35, .66], f: 26, m: { c: [-60, 200, 1050] } },
  { t: 8, c: [-150, 260, 1080], az: -73, el: 12, w: 7100, h: 3050, a: [.31, .1, .99, .96], p: [-.5, .08, 1.35, .66], f: 26, m: { c: [-60, 200, 1050] } },
  // MATIN: along the table, then to the kitchen
  { t: 10.2, c: [900, -150, 760], az: -64, el: 9, w: 2300, h: 1750, a: DR, p: PH, f: 28 },
  { t: 11.6, c: [1000, -200, 800], az: -72, el: 9, w: 1900, h: 1500, a: DR, p: PH, f: 28 },
  { t: 14.4, c: [1500, 720, 950], az: -124, el: 11, w: 2500, h: 1900, a: DR, p: PH, f: 28 },
  { t: 16.4, c: [1720, 1020, 1000], az: -135, el: 11, w: 2100, h: 1650, a: DR, p: PH, f: 28 },
  { t: 17.6, c: [1700, 1000, 960], az: -137, el: 11, w: 2300, h: 1800, a: DR, p: PH, f: 28 },
  // JEUX: over the rug
  { t: 20.6, c: [-1250, 0, 430], az: -62, el: 22, w: 2300, h: 1500, a: DR, p: PH, f: 28 },
  { t: 24, c: [-1330, -40, 400], az: -70, el: 22, w: 2050, h: 1350, a: DR, p: PH, f: 28 },
  { t: 28.4, c: [-1380, -40, 400], az: -80, el: 21, w: 2050, h: 1350, a: DR, p: PH, f: 28 },
  // VITRE: beside the glass
  { t: 31.2, c: [-60, 1560, 1170], az: -58, el: 2, w: 2000, h: 2080, a: DR, p: PH, f: 44, m: { az: -80, el: 4, f: 30 } },
  { t: 37.4, c: [-80, 1560, 1170], az: -68, el: 2, w: 2000, h: 2080, a: DR, p: PH, f: 44, m: { az: -84, el: 4, f: 30 } },
  { t: 38.6, c: [-80, 1560, 1170], az: -69, el: 2, w: 2000, h: 2080, a: DR, p: PH, f: 44, m: { az: -85, el: 4, f: 30 } },
  // SOIR: the sun in the window, then the orange, for you
  { t: 41.2, c: [-150, 1000, 1240], az: -90, el: 1, w: 2100, h: 1650, a: DR, p: PH, f: 28 },
  { t: 43.6, c: [-110, 1000, 1240], az: -90, el: 1, w: 1900, h: 1500, a: DR, p: PH, f: 28 },
  { t: 44.6, c: [-110, 1000, 1240], az: -90, el: 1, w: 1900, h: 1500, a: DR, p: PH, f: 28 },
  { t: 47.2, c: [-330, 0, 1110], az: -76, el: 4, w: 1100, h: 1000, a: DR, p: PH, f: 30 },
  { t: 49, c: [-330, -150, 1130], az: -68, el: 4, w: 700, h: 640, a: DR, p: PH, f: 30 },
  // NUIT: under the moon
  { t: 51.2, c: [-120, 560, 900], az: -72, el: 8, w: 2700, h: 2100, a: DR, p: PH, f: 28 },
  { t: 53.6, c: [-800, 1330, 700], az: -72, el: 14, w: 2900, h: 2100, a: DR, p: PH, f: 28 },
  { t: 56, c: [-900, 1330, 820], az: -72, el: 15, w: 2200, h: 1950, a: DR, p: PH, f: 28 },
  { t: 59.5, c: [-900, 1330, 800], az: -78, el: 15, w: 2050, h: 1850, a: DR, p: PH, f: 28 },
  { t: 63.4, c: [-150, 260, 1080], az: -74, el: 12, w: 7100, h: 3050, a: [.37, .1, .99, .96], p: [-.5, .08, 1.35, .66], f: 26, m: { c: [-60, 200, 1050] } },
  { t: 65, c: [-150, 260, 1080], az: -72, el: 12, w: 6900, h: 3000, a: [.37, .1, .99, .96], p: [-.5, .08, 1.35, .66], f: 26, m: { c: [-60, 200, 1050] } },
]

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

const uni = { uE: { value: 0 }, uB: { value: 0 } }
const mat = (o, ao = 1) => { const m = new T.MeshStandardMaterial(o); m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 lum; varying vec2 vLum;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLum = lum;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vLum;').replace('#include <aomap_fragment>', `
  float lu = mix(1., vLum.y, ${ao.toFixed(2)}); reflectedLight.indirectDiffuse *= lu; reflectedLight.indirectSpecular *= lu * lu; reflectedLight.directDiffuse *= mix(.55, 1., lu); reflectedLight.directSpecular *= lu;`) }; return m }
const MATS_PLEIN = [mat({ roughness: .46 }), mat({ roughness: .38 }), mat({ roughness: .42, metalness: .92 }), mat({ roughness: .5 }, .7)]

/* ---------- soft contact shadow on the floor, seen from below (cached when static) ---------- */
const sol = { visible: false }, sombre = new T.Color()
let LOTS = [], niveau = 0      // which index list is drawn: 0 all, 1 from afar (phones), 2 shadows
const NIV_OMBRE = 2, dessine3 = (L, n) => { L._multiDrawStarts = L.niv[n][0]; L._multiDrawCounts = L.niv[n][1] }, niveler = n => { for (const L of LOTS) dessine3(L, n) }
const maison = new T.Group(); maison.visible = false; scene.add(maison)
let zS = 0      // the shadows lie on the rug too, once the house is there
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
        const v = maison.visible, hv = halo.visible, sh = rendu.shadowMap.autoUpdate, w3 = LOTS[3] && LOTS[3].visible
        maison.visible = halo.visible = nappe.visible = douce.visible = rendu.shadowMap.autoUpdate = false
        if (ferme && LOTS[3]) LOTS[3].visible = false
        niveler(2)
        if (maj1) { nappe.position.set(x, y, zS + 1); tire(prof, c, a, b, N1, x, y, pas1); lx1 = x; ly1 = y; ok1 = true }
        if (maj2) { douce.position.set(x, y + 260, zS + .5); tire(ombre, c2, a2, b2, N2, x, y + 260, pas2); lx2 = x; ly2 = y; ok2 = true }
        rendu.setRenderTarget(null); rendu.shadowMap.autoUpdate = sh; maison.visible = v; halo.visible = hv; niveler(niveau)
        if (LOTS[3]) LOTS[3].visible = w3
      }
      nappe.visible = f1; douce.visible = f2
    }
  }
})()

/* ---------- the word: n, a, n drawn with the ring's own radii; the robot is the o ---------- */
const RG = { cz: 462, R: 309, r: 213 }, EP = RG.R - RG.r, ESP = 104, LN = 540
const lettres = new T.Group(); monde.add(lettres)
const matL = new T.MeshStandardMaterial({ color: '#f3f2ef', roughness: .5, clippingPlanes: [new T.Plane(new V3(0, 0, 1), 0)], clipShadows: true })      // cut at the floor: a letter can come up through it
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

/* ---------- props ---------- */
const ecorce = (() => {      // peel, stem and navel, so that one can see it roll
  const c = (l, h) => Object.assign(document.createElement('canvas'), { width: l, height: h }), a = c(256, 128), b = c(256, 128), x = a.getContext('2d'), y = b.getContext('2d'); let g = 7; const al = () => (g = g * 16807 % 2147483647) / 2147483647
  x.fillStyle = '#ff6a13'; x.fillRect(0, 0, 256, 128); y.fillStyle = '#808080'; y.fillRect(0, 0, 256, 128)
  for (let i = 0; i < 480; i++) { const v = Math.acos(1 - 2 * al()) / Math.PI * 128, e = 1 / Math.max(.12, Math.sin(v / 128 * Math.PI)), u = al() * 256, r = .6 + al() * .65; x.fillStyle = al() < .5 ? '#f25d0826' : '#ff842e30'; x.beginPath(); x.ellipse(u, v, r * 2.4 * e, r * 2.4, 0, 0, 7); x.fill(); y.fillStyle = '#5c5c5c'; y.beginPath(); y.ellipse(u, v, r * e, r, 0, 0, 7); y.fill() }
  x.fillStyle = '#d9540a'; x.fillRect(0, 6.5, 256, 2.5); x.fillStyle = '#4c7a34'; for (let u = 0; u < 256; u++) x.fillRect(u, 0, 1, 4.25 + 2 * Math.sin(u / 256 * Math.PI * 10)); x.fillStyle = '#8c5a2b'; x.fillRect(0, 0, 256, 2.25); x.fillStyle = '#c94f0a'; x.fillRect(0, 124.5, 256, 3.5)
  const map = new T.CanvasTexture(a), bump = new T.CanvasTexture(b); map.colorSpace = T.SRGBColorSpace; map.anisotropy = bump.anisotropy = 4; return { map, bumpMap: bump, bumpScale: .6, roughness: .5 }
})()
const orange = new T.Mesh(new T.SphereGeometry(33, 28, 20).rotateX(Math.PI / 2), new T.MeshStandardMaterial(ecorce)); orange.castShadow = orange.receiveShadow = true; monde.add(orange)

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

/* ---------- the house: one mesh, its light computed beforehand (source/maison), the sun and its shadows live ---------- */
const X0 = -3200, X1 = 2900, Y0 = -1400, Y1 = 1900, HM = 2600, TROU = [-1350, 450, 350, 2150]
const VERT = '#4dff9a', uM = { uBat: { value: 0 }, uLum: { value: null }, uSoleil: { value: new V3(0, 1, 0) }, uEss: { value: 0 }, uSale: { value: 0 }, uVert: { value: 0 }, uPose: { value: 0 }, uPlat: { value: new T.Color() }, uQuai: { value: new T.Vector2(QUAI.x, QUAI.y) } }
// how clean the right-hand pane is at a point: Nano's passes, one after the other, up and down
const PROPRE = `uniform float uEss, uSale; float propre(vec2 p) { float c = 0.; for (int i = 0; i < 4; i++) { float k = clamp(uEss - float(i), 0., 1.); if (k <= 0.) continue; float x = ${RAIES[0].toFixed(1)} - float(i) * ${((RAIES[0] - RAIES[3]) / 3).toFixed(1)}, a = i == 0 || i == 2 ? 1. : 0., z = mix(a > .5 ? ${ZHAUT.toFixed(1)} : ${ZBAS.toFixed(1)}, a > .5 ? ${ZBAS.toFixed(1)} : ${ZHAUT.toFixed(1)}, k), z0 = a > .5 ? ${(ZHAUT + 70).toFixed(1)} : z - 62., z1 = a > .5 ? z - 62. : z + 62.;
  float lo = a > .5 ? z1 : ${(ZBAS - 70).toFixed(1)}, hi = a > .5 ? z0 : z1; c = max(c, (1. - smoothstep(98., 112., abs(p.x - x))) * smoothstep(lo - 9., lo + 9., p.y) * (1. - smoothstep(hi - 9., hi + 9., p.y))); } return mix(1., c, uSale); }\n`
const POUSSE = 'uniform float uBat; attribute vec3 piv; attribute vec2 del; vec3 pousse(vec3 p) { float u = clamp((uBat - del.x) / .28, 0., 1.), v = 1. - u, l = 1. - v * v * v, b = 1. + 2.2 * -v * v * v + 1.2 * v * v; if (del.y < .5) return piv + (p - piv) * (u <= 0. ? 0. : b); if (del.y < 1.5) return vec3(piv.xy + (p.xy - piv.xy) * l, p.z); if (del.y < 2.5) return vec3(p.xy, p.z * l); return vec3(p.xy, piv.z + (p.z - piv.z) * l); }\n'
const CARTES = ['ciel', 'soleil0', 'soleil1', 'soleil2', 'soleil3', 'lampe'], ECHELLE = [1.25, .5, .5, .5, .5, 1]
let maisonOK = false, melange = null, vitre = null, abris = null, attendue = -1
const lireGz = async u => { const r = await fetch(u); if (!r.ok) throw Error(u); return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() }
async function batir() {
  const [o, ...im] = await Promise.all([lireGz('maison.bin'), ...CARTES.map(n => new Promise((ok, non) => { const i = new Image(); i.onload = () => ok(i.decode ? i.decode().then(() => i) : i); i.onerror = non; i.src = `maison/${n}.webp` }))])
  const n = new Uint32Array(o, 0, 1)[0], { nv, ni } = JSON.parse(new TextDecoder().decode(new Uint8Array(o, 4, n))); let q = 4 + n
  const lit = (Type, k) => { const a = new Type(o, q, nv * k); q += a.byteLength; return a }
  const p = lit(Int16Array, 4), uv = lit(Uint16Array, 2), pi = lit(Int16Array, 4), no = lit(Int8Array, 4), co = lit(Uint8Array, 4), ix = new Uint16Array(o, q, ni)
  const pos = new Float32Array(nv * 3), piv = new Float32Array(nv * 3), del = new Float32Array(nv * 2), col = new Float32Array(nv * 3), c = new T.Color()
  for (let i = 0; i < nv; i++) { for (let k = 0; k < 3; k++) { pos[i * 3 + k] = p[i * 4 + k] / 4; piv[i * 3 + k] = pi[i * 4 + k] } del[i * 2] = pi[i * 4 + 3] / 1000; del[i * 2 + 1] = no[i * 4 + 3]; c.setRGB(co[i * 4] / 255, co[i * 4 + 1] / 255, co[i * 4 + 2] / 255, T.SRGBColorSpace); col.set([c.r, c.g, c.b], i * 3) }
  await souffle(true)
  const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(pos, 3)); G.setAttribute('normal', new T.BufferAttribute(no, 4, true)); G.setAttribute('color', new T.BufferAttribute(col, 3)); G.setAttribute('luv', new T.BufferAttribute(uv, 2, true)); G.setAttribute('piv', new T.BufferAttribute(piv, 3)); G.setAttribute('del', new T.BufferAttribute(del, 2)); G.setIndex(new T.BufferAttribute(ix, 1))
  // the light maps are mixed once per change into a single one, in the colours of the hour
  const cartes = im.map(i => { const t = new T.CanvasTexture(i); t.generateMipmaps = false; t.minFilter = T.LinearFilter; return t })
  const cible = new T.WebGLRenderTarget(petit ? 1024 : 1536, petit ? 1024 : 1536, { type: T.HalfFloatType, depthBuffer: false }), sc = new T.Scene(), cc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), um = { m: { value: cartes }, k: { value: CARTES.map(() => new V3()) } }
  const plan = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: um, depthTest: false, depthWrite: false, blending: T.NoBlending, vertexShader: 'varying vec2 u; void main() { u = vec2(uv.x, uv.y); gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `varying vec2 u; uniform sampler2D m[6]; uniform vec3 k[6]; void main() { vec3 c, s = vec3(0.); ${CARTES.map((_, i) => `if (k[${i}].x + k[${i}].z > 0.) { c = texture2D(m[${i}], u).rgb; s += c * c * k[${i}]; }`).join(' ')} gl_FragColor = vec4(s, 1.); }` })); plan.frustumCulled = false; sc.add(plan)
  let sig = ''; melange = K => { const s = K.map(v => v.map(x => x.toFixed(4)).join()).join(';'); if (s === sig) return; sig = s; K.forEach((v, i) => um.k.value[i].set(...v).multiplyScalar(ECHELLE[i])); rendu.setRenderTarget(cible); rendu.render(sc, cc); rendu.setRenderTarget(null) }
  uM.uLum.value = cible.texture
  const M = new T.MeshStandardMaterial({ vertexColors: true, roughness: .8, side: T.DoubleSide, shadowSide: T.BackSide }); M.onBeforeCompile = s => {
    Object.assign(s.uniforms, uM)
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 luv; centroid varying vec2 vLuv; varying vec3 vM;\n' + POUSSE).replace('#include <begin_vertex>', 'vec3 transformed = pousse(position); vLuv = luv; vM = transformed;')
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\ncentroid varying vec2 vLuv; varying vec3 vM; uniform sampler2D uLum; uniform vec3 uSoleil; uniform float uVert, uPose; uniform vec3 uPlat; uniform vec2 uQuai;\n' + PROPRE)
      .replace('#include <lights_fragment_begin>', `
  float so = 1.;
  #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
    so = getShadow(directionalShadowMap[0], directionalLightShadows[0].shadowMapSize, directionalLightShadows[0].shadowIntensity, directionalLightShadows[0].shadowBias, directionalLightShadows[0].shadowRadius, vDirectionalShadowCoord[0]);
  #endif
  if (uSale > 0. && so > 0. && vM.y < ${VITRE_Y}. && uSoleil.y > .01) { vec3 q = vM + uSoleil * ((${VITRE_Y}. - vM.y) / uSoleil.y); if (q.x > ${FEN.x0}. && q.x < ${FEN.x1}.) so *= mix(.34, 1., propre(q.xz)); }
  float nl = max(dot(normal, directionalLights[0].direction), 0.);
  vec3 lum = mix(uPlat, texture2D(uLum, vLuv).rgb, uPose);      // while the furniture is on its way, the floor does not show its shade yet
  float dq = length(vM.xy - uQuai); lum += vec3(.16, 1., .5) * uVert * (exp(-dq * dq / 260000.) * (vM.z < 20. ? 1. : .5 * exp(-vM.z / 500.)));
  reflectedLight.directDiffuse = diffuseColor.rgb * directionalLights[0].color * nl * so * RECIPROCAL_PI;
  reflectedLight.indirectDiffuse = diffuseColor.rgb * lum;`).replace('#include <lights_fragment_maps>', '').replace('#include <lights_fragment_end>', '').replace('#include <aomap_fragment>', '')
  }
  const corps = new T.Mesh(G, M); corps.castShadow = corps.receiveShadow = true; corps.frustumCulled = false
  const pr = new T.MeshDepthMaterial(); pr.onBeforeCompile = s => { s.uniforms.uBat = uM.uBat; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + POUSSE).replace('#include <begin_vertex>', 'vec3 transformed = pousse(position);') }; corps.customDepthMaterial = pr
  maison.add(corps)
  // what nobody sees but stops the sun: the ceiling and the wall on the visitor's right. They close in from the back while the walls go up
  const nul = new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: T.DoubleSide }), A = new T.Mesh(new T.BoxGeometry(X1 - X0 + 400, Y1 - Y0 + 120, 20).translate((X0 + X1) / 2, -(Y1 - Y0 + 120) / 2, 0), nul), Bq = new T.Mesh(new T.BoxGeometry(20, Y1 - Y0 + 120, HM).translate(0, -(Y1 - Y0 + 120) / 2, HM / 2), nul)
  A.position.set(0, Y1 + 120, HM + 10); Bq.position.set(X1 + 12, Y1 + 120, 0); abris = [A, Bq]
  // and outside, behind the walls, so that no sun slips in under them
  const mur = (x0, x1, y0, y1, z0, z1) => new T.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 + 200), [ta, tb, tc, td] = TROU, YE = Y1 + 130, XE = X0 - 130
  for (const g of [mur(XE, ta - 40, YE, YE + 30, -200, HM), mur(tb + 40, X1, YE, YE + 30, -200, HM), mur(ta - 40, tb + 40, YE, YE + 30, -200, tc - 60), mur(ta - 40, tb + 40, YE, YE + 30, td + 40, HM), mur(XE - 30, XE, Y0, YE + 30, -200, HM)]) { const m = new T.Mesh(g, nul); m.position.z = -200; abris.push(m) }
  for (const m of abris) { m.castShadow = true; m.frustumCulled = false; maison.add(m) }
  // the pane: finger marks, dust, and what Nano has not wiped yet
  const cv = Object.assign(document.createElement('canvas'), { width: 420, height: 880 }), x = cv.getContext('2d'); let g = 11; const al = () => (g = g * 16807 % 2147483647) / 2147483647
  x.fillStyle = '#b4b4b4'; x.fillRect(0, 0, 420, 880); for (let i = 0; i < 150; i++) { const px = al() * 420, py = al() * 880, r = 30 + al() * 130, gr = x.createRadialGradient(px, py, 0, px, py, r), v = al() < .5 ? '255,255,255' : '70,70,70'; gr.addColorStop(0, `rgba(${v},.12)`); gr.addColorStop(1, `rgba(${v},0)`); x.fillStyle = gr; x.fillRect(0, 0, 420, 880) }
  x.fillStyle = 'rgba(255,255,255,.35)'; for (let i = 0; i < 900; i++) { x.beginPath(); x.arc(al() * 420, al() * 880, .5 + al() * 1.1, 0, 7); x.fill() } x.strokeStyle = 'rgba(255,255,255,.16)'; x.lineWidth = 2; for (let i = 0; i < 26; i++) { const px = al() * 420, py = al() * 500; x.beginPath(); x.moveTo(px, py); x.lineTo(px + (al() - .5) * 8, py + 80 + al() * 220); x.stroke() }
  // someone has drawn a smile on it
  x.globalCompositeOperation = 'multiply'; x.strokeStyle = '#2a2a2a'; x.lineCap = 'round'; x.lineWidth = 15; x.beginPath(); x.arc(170, 470, 74, 0, 7); x.stroke(); x.beginPath(); x.arc(170, 478, 38, .35, 2.8); x.stroke(); for (const d of [-24, 24]) { x.beginPath(); x.moveTo(170 + d, 444); x.lineTo(170 + d, 456); x.stroke() }
  const film = new T.CanvasTexture(cv), VM = new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uEss: uM.uEss, uSale: uM.uSale, f: { value: film }, c: { value: new T.Color('#cdc8bd') }, uBat: uM.uBat }, vertexShader: 'varying vec2 u; varying vec3 w; uniform float uBat; void main() { u = uv; vec3 p = position; p.z *= clamp((uBat - .36) / .28, 0., 1.); w = p; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }', fragmentShader: 'varying vec2 u; varying vec3 w; uniform sampler2D f; uniform vec3 c;\n' + PROPRE + 'void main() { float d = texture2D(f, u).r, s = 1. - propre(w.xz); gl_FragColor = vec4(c, s * (.2 + .72 * d) + .012); }' })
  const PG = new T.PlaneGeometry(FEN.x1 - FEN.x0, FEN.z1 - FEN.z0).rotateX(Math.PI / 2).translate((FEN.x0 + FEN.x1) / 2, VITRE_Y, (FEN.z0 + FEN.z1) / 2); vitre = new T.Mesh(PG, VM); vitre.renderOrder = 2; vitre.layers.set(1); vitre.frustumCulled = false; maison.add(vitre)
  maisonOK = true; lastTM = ''; sale = true
}
let lastTM = ''

/* ---------- the things Nano handles ---------- */
const TOUT = [], prop = (g, o) => { const m = new T.Mesh(g, new T.MeshStandardMaterial({ roughness: .5, ...o })); m.castShadow = m.receiveShadow = true; return m }
const boite = (l, p, h, r) => { const s = new T.Shape(), a = l / 2 - r, b = p / 2 - r; s.moveTo(-a, -b); s.lineTo(a, -b); s.lineTo(a, b); s.lineTo(-a, b); s.closePath(); return new T.ExtrudeGeometry(s, { depth: h - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelSegments: 3, curveSegments: 4 }).translate(0, 0, r) }
const tasse = new T.Group(); { const { r, h } = TASSE, m = { color: '#3f69d8', roughness: .34, side: T.DoubleSide }, g = new T.LatheGeometry([[0, 0], [r - 6, 0], [r - 1, 2], [r, 7], [r, h - 2], [r - 1.6, h], [r - 3.4, h - 2], [r - 4, 8], [r - 9, 5], [0, 5]].map(p => new T.Vector2(...p)), 48).rotateX(Math.PI / 2), a = new T.TorusGeometry(23, 5.4, 14, 36, Math.PI).rotateZ(-Math.PI / 2).rotateX(Math.PI / 2).scale(.92, 1, 1.12).translate(r - 2, 0, h * .52), anse = prop(a, m); anse.rotation.z = -.35; tasse.add(prop(g, m), anse) }
const jouet = JOUETS.map(o => {
  const G = new T.Group()
  if (o.n === 'cube') { G.add(prop(boite(58, 58, 58, 6), { color: '#f2b632' })); G.children[0].rotation.z = .02 }
  if (o.n === 'balle') { G.add(prop(new T.SphereGeometry(34, 32, 22).translate(0, 0, 34), { color: '#2f62e0', roughness: .38 })); const b = prop(new T.CylinderGeometry(34.3, 34.3, 11, 48, 1, true).rotateX(Math.PI / 2), { color: '#fff', roughness: .4 }); b.position.z = 34; b.scale.setScalar(.99); G.add(b); G.rotation.set(0, 0, 0) }
  if (o.n === 'auto') { G.add(prop(boite(112, 50, 30, 9).translate(0, 0, 12), { color: '#e4553f' }), prop(boite(58, 44, 26, 9).translate(-6, 0, 38), { color: '#f7efe2' })); for (const x of [-32, 32]) for (const y of [-25, 25]) { const w = prop(new T.CylinderGeometry(14, 14, 9, 24), { color: '#3a3430', roughness: .7 }); w.position.set(x, y, 14); G.add(w) } }
  return G
})
const gant = new T.Group(); { const c = prop(boite(GANT.l, GANT.h, GANT.e, 9).rotateX(-Math.PI / 2).translate(0, 0, 0), { color: '#3f69d8', roughness: .95 }), s = prop(boite(GANT.l - 30, GANT.h - 34, 16, 6).rotateX(-Math.PI / 2).translate(0, -10, 0), { color: '#f4f1ea', roughness: .6 }); gant.add(c, s) }
for (const g of [tasse, ...jouet, gant]) { g.visible = false; g.matrixAutoUpdate = false; monde.add(g); TOUT.push(g) }

/* ---------- the sun that is an orange, and the moon ---------- */
const lueurMat = c => new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { c: { value: new T.Color(c) }, o: { value: 0 } }, vertexShader: 'varying vec2 u; void main() { u = position.xy * 2.; vec4 m = modelViewMatrix * vec4(0., 0., 0., 1.); float s = length(modelMatrix[0].xyz); m.xy += position.xy * s; gl_Position = projectionMatrix * m; }', fragmentShader: 'varying vec2 u; uniform vec3 c; uniform float o; void main() { float r = length(u), a = max(0., 1. - r); a = a * a * (.32 + .68 * a * a); gl_FragColor = vec4(c, a * o);\n#include <colorspace_fragment>\n}' })
const halo = new T.Mesh(new T.PlaneGeometry(1, 1), lueurMat('#ff9a4a')), lune = new T.Mesh(new T.SphereGeometry(1, 40, 28), new T.MeshBasicMaterial({ color: '#fdf6e6', toneMapped: false, transparent: true })), haloL = new T.Mesh(new T.PlaneGeometry(1, 1), lueurMat('#b9c9ff'))
for (const m of [halo, lune, haloL]) { m.visible = false; m.frustumCulled = false; m.layers.set(1); scene.add(m) } halo.renderOrder = -2; haloL.renderOrder = -2; lune.renderOrder = -1
orange.layers.enable(1)

/* ---------- the charging station (source/station.py): built lazily after opening ---------- */
const RJ = 470, gare = new T.Group(), ONDES = [], GARE_CORPS = []; gare.position.set(QUAI.x, QUAI.y, 0); gare.rotation.z = Math.PI; gare.visible = false; monde.add(gare)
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
  const cercle = (r0, r1, c, o) => { const m = new T.Mesh(new T.RingGeometry(r0, r1, 180, 1, Math.PI * .75, -2 * Math.PI), new T.MeshBasicMaterial({ color: c, toneMapped: false, transparent: true, opacity: o, depthWrite: false, side: T.DoubleSide })); m.position.z = 11; m.renderOrder = 5; m.layers.set(1); gare.add(m); return m }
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
  fetchGare().then(o => { const pose = () => { if (INTRO.joue || bouge) { setTimeout(pose, 150); return } initGareBuf(o); if (P.gare(t) > 0) { sale = true; reveil() } }; pose() }).catch(() => { gareCharg = false })
}

/* ---------- one frame ---------- */
const m1 = new M4(), m2 = new M4(), p1 = new V3(), q1 = new Q4(), v1 = new V3(), v2 = new V3(), base = new M4(), basq = new Q4(), axeZ = new V3(0, 0, 1), roues = [1, 1, -1, -1], GL = [-1, 1, 1, -1]
const LOCG = new V3(-166.7, 0, 18.9), etat = { x: 0, y: 0, cap: 0 }, ROUES_K = ['tour_avant_gauche', 'tour_arriere_gauche', 'tour_avant_droite', 'tour_arriere_droite']
const qCur = {}, MAINS = neuves(), UN = new V3(1, 1, 1)
// the hand in the room at any moment
const socleA = (t, m) => m.compose(p1.set(P.x(t), P.y(t), 0), basq.setFromAxisAngle(axeZ, P.cap(t) * rad), UN), mainA = t => { const o = {}; for (const k of JOINTS) o[k] = P[k](t); return socleA(t, new M4()).multiply(pose(o, MAINS)[nomL.paume]) }
const grip = t => LOCG.clone().applyMatrix4(mainA(t))
// what the hand holds: [thing, taken at, let go at, where it was, where it ends up]
const TENUS = []
{
  const pr = MATIN + 3.36, po = MATIN + 8.1, M0 = new M4().makeTranslation(TASSE.x, TASSE.y, TASSE.z), rel = mainA(pr).invert().multiply(M0), M1 = mainA(po).multiply(rel); TENUS.push({ g: tasse, pr, po, M0, rel, M1, fin: M1, chute: 0, de: AUBE + 4.2 })
  JOUETS.forEach((o, i) => {
    const pr = PRISES[i] + .06, po = LACHERS[i] + .03, G = grip(pr), M0 = new M4().makeRotationZ((o.n === 'auto' ? o.a + 90 + P.cap(pr) : o.a) * rad).setPosition(G.x, G.y, o.z), rel = mainA(pr).invert().multiply(M0), M1 = mainA(po).multiply(rel), z = M1.elements[14], fz = [22, 26, 62][i], d = [[-40, 26], [44, 16], [-4, -34]][i], fin = new M4().makeRotationFromEuler(new T.Euler([.1, 0, .5][i], [-.12, 0, .3][i], [.9, 0, 2.2][i])).setPosition(BAC.x + d[0], BAC.y + d[1], fz)
    TENUS.push({ g: jouet[i], pr, po, M0, rel, M1, fin, chute: Math.sqrt(2 * (z - fz) / 9810), de: AUBE + 4.4 + i * .12 })
  })
}
const qa = new Q4(), qb = new Q4(), pa = new V3(), pb = new V3()
function objets(t) {
  const main = LI[nomL.paume].BL
  for (const o of TENUS) {
    const v = maisonOK ? clamp((t - o.de) / .35, 0, 1) : 0; o.g.visible = v > 0; if (!v) continue
    if (t < o.pr) o.g.matrix.copy(o.M0); else if (t < o.po) o.g.matrix.copy(main).multiply(o.rel)
    else if (!o.chute || t > o.po + o.chute) o.g.matrix.copy(o.fin)
    else { const u = (t - o.po) / o.chute; o.M1.decompose(pa, qa, v1); o.fin.decompose(pb, qb, v1); pa.set(lerp(pa.x, pb.x, u), lerp(pa.y, pb.y, u), lerp(pa.z, pb.z, u * u)); o.g.matrix.compose(pa, qa.slerp(qb, u), UN) }
    if (v < 1) { const w = 1 - v, s = 1 + 2.2 * -w * w * w + 1.2 * w * w; o.g.matrix.multiply(m1.makeScale(s, s, s)) }
    o.g.matrixWorldNeedsUpdate = true
  }
  const mo = maisonOK ? P.moufle(t) : 0; gant.visible = mo > 0
  if (gant.visible) {      // always upright, and flat on the glass while it wipes
    const G = v2.copy(LOCG).setX(LOCG.x - 24).applyMatrix4(main), c = sm(VITRE + 2.75, VITRE + 3.1, t) * (1 - sm(VITRE + 8.7, VITRE + 9.05, t)); q1.setFromAxisAngle(axeB.set(0, 0, 1), P.cap(t) * rad - Math.PI / 2); if (c) G.y = lerp(G.y, VITRE_Y - 5 - GANT.e / 2, c)
    gant.matrix.compose(G, q1, v1.setScalar(mo)); gant.matrixWorldNeedsUpdate = true
  }
}

// the orange: it falls in the opening, lifts off, shines all day out there, sets in Nano's hand, and ends up in yours. On the screen its way is worked out from the picture, so that the sun is where it must be on any screen
const ASTRE = [      // t, x and y in the picture, radius (part of its height), landscape then portrait
  [0, .5, .8, .012, .5, .7, .012], [3.4, .54, .16, .046, .36, .25, .028], [MATIN, .53, .12, .046, .34, .25, .028], [MATIN + 2, .3, -.3, .04, .2, -.3, .03], [SOIR - .5, .98, -.3, .05, .9, -.2, .035], [SOIR + 1.4, .86, .12, .05, .86, .1, .036], [SOIR + 3.2, .76, .3, .052, .74, .26, .036], [SOIR + 5.02, .7, .5, .05, .6, .4, .036], [DEMAIN - .1, .3, .7, .04, .24, .5, .03], [DEMAIN + .1, .3, .5, .04, .22, .4, .03], [DEMAIN + 4, .57, .15, .046, .36, .26, .028], [FIN, .56, .12, .046, .34, .25, .028]]
let ASX, ASY, ASR
const rayonEcran = (x, y, d, o) => { const h = Math.tan(cam.fov * rad / 2); o.set(((x * W - vCam[6] * W) * 2 / H) * h, -((y * H - vCam[7] * H) * 2 / H) * h, -1).normalize().multiplyScalar(d).applyQuaternion(cam.quaternion).add(cam.position); return o }
const surEcran = (p, o) => { v1.copy(p).project(cam); o.x = (v1.x + 1) / 2; o.y = (1 - v1.y) / 2; return o }
const ORANGE_Q = new Q4(), eA = { x: 0, y: 0 }, feuC = new T.Color('#ff7a1e'), LOIN = 42000
let PRISE_SOIR = null
function astre(t) {
  const main = LI[nomL.paume].BL, ciel = P.ciel(t), feu = P.feu(t), m = orange.material
  orange.visible = t < AUBE + .3 ? INTRO.balle > CHUTE.de : t < NUIT + 1.5 ? t < MATIN + 3 || t > SOIR - 1 : t > DEMAIN; halo.visible = false
  if (!orange.visible) return
  if (t >= DEMAIN) { rayonEcran(ASX(t), ASY(t), LOIN, orange.position); orange.scale.setScalar(ASR(t) * 2 * Math.tan(cam.fov * rad / 2) * LOIN / 33) }
  else if (ciel <= 0) {
    orange.scale.setScalar(1)
    if (t < 1) chute(INTRO.balle, orange)
    else {
      PRISE_SOIR ||= (() => { const g = new Q4().setFromRotationMatrix(mainA(CUEILLE.t)).invert(); return g.multiply(ORANGE_Q.setFromEuler(new T.Euler(.5, .2, .4))) })()
      orange.position.copy(LOCG).applyMatrix4(main); orange.quaternion.setFromRotationMatrix(main).multiply(PRISE_SOIR)
      const of = P.offre(t); if (of > 0) { rayonEcran(.62, 1.5, 420, v2); orange.position.lerp(v2, of * of) }
    }
  } else {
    const soir = t > SOIR; if (soir) pa.copy(LOCG).applyMatrix4(main); else pa.set(BALLE.x, BALLE.y, 33 + 420 * sm(.2, 1.2, t))
    surEcran(pa, eA); const da = pa.distanceTo(cam.position), h = 2 * Math.tan(cam.fov * rad / 2), u = soir ? sm(0, 1, ciel) : ciel, r0 = 33 / da / h, w = soir ? sm(.02, .5, ciel) : u, d = Math.exp(lerp(Math.log(da), Math.log(LOIN), soir ? sm(0, .3, ciel) : sm(.12, .8, u)))
    rayonEcran(lerp(eA.x, ASX(t), u), lerp(eA.y, ASY(t), u), d, orange.position); orange.scale.setScalar(Math.exp(lerp(Math.log(r0), Math.log(ASR(t)), w)) * h * d / 33); if (!soir) orange.quaternion.copy(POSEE).premultiply(q1.setFromAxisAngle(axeB.set(0, 0, 1), t * 1.2))
  }
  const f = t >= DEMAIN ? 1 : feu; m.emissive.copy(feuC); m.emissiveIntensity = f * 1.15; orange.castShadow = f < .5
  if (f > 0) { halo.visible = true; halo.position.copy(orange.position); halo.scale.setScalar(orange.scale.x * 33 * lerp(9, 13, sm(SOIR, SOIR + 3, t) * (t < NUIT ? 1 : 0))); halo.material.uniforms.o.value = .55 * f }
}
function nuitee(t) {
  const l = P.lune(t); lune.visible = haloL.visible = l > 0; if (!l) return
  const h = 2 * Math.tan(cam.fov * rad / 2), r = (portrait ? .03 : .042) * h * LOIN; rayonEcran(portrait ? .6 : .74, lerp(.5, portrait ? .1 : .16, adouci(Math.min(1, l))), LOIN, lune.position); lune.scale.setScalar(r); haloL.position.copy(lune.position); haloL.scale.setScalar(r * 9); lune.material.opacity = l; haloL.material.uniforms.o.value = .5 * l
}

let survol = null, lastGa = -1, ondePhase = 0, pT = -1, pIB = -1, pIL0 = -1, pIL2 = -1
function figure(t, force) {
  const ga = P.gare(t), lt = P.lettres(t), on = P.onde(t), x = P.x(t), y = P.y(t), cap = P.cap(t)
  if (ga > 0) ensureGare()
  const poseSale = force || t !== pT || (t < 1 && INTRO.balle !== pIB) || (lt > 0 && (INTRO.lettres[0] !== pIL0 || INTRO.lettres[2] !== pIL2))
  if (poseSale) {
    pT = t; pIB = INTRO.balle; pIL0 = INTRO.lettres[0]; pIL2 = INTRO.lettres[2]
    for (let i = 0; i < JOINTS.length; i++) qCur[JOINTS[i]] = P[JOINTS[i]](t)
    const [a, c] = ROULE(t), av = a / 48 / rad, cote = c / 48 / rad, tour = cap * 324 / 48
    for (let i = 0; i < 4; i++) qCur[ROUES_K[i]] = roues[i] * av + roues[i] * GL[i] * cote - tour
    pose(qCur); base.compose(p1.set(x, y, 0), basq.setFromAxisAngle(axeZ, cap * rad), UN); etat.x = x; etat.y = y; etat.cap = cap
    for (let i = 0; i < LI.length; i++) LI[i].BL.copy(base).multiply(LI[i].W)
    for (let i = 0; i < C.length; i++) { const b = C[i]; m1.copy(LI[b.l].BL).multiply(b.loc); b.lot.setMatrixAt(b.id, m1); b.M4.copy(m1) }
    lettres.visible = lt > 0
    if (lettres.visible) for (let i = 0; i < 3; i++) { const m = LET[i], debout = adouci(clamp(lt * 1.5 - (2 - i) * .25, 0, 1)), u = INTRO.lettres[i] * debout, b = i === CHUTE.lettre && INTRO.balle > 0 ? 24 * Math.exp(-5.5 * INTRO.balle) * Math.sin(INTRO.balle * 21) : 0; m.visible = u > 0; m.position.z = m.userData.z - b + (1 - u) * (portrait && i < 2 ? 1500 : -1.12 * (m.userData.z + 2 * RG.R)) }
    objets(t)
  }
  if (gareOK && ga !== lastGa) { lastGa = ga; gare.visible = ga > 0; const tr = ga < .999; if (ga > 0) for (const m of GARE_CORPS) { m.material.opacity = ga; m.material.transparent = tr } }
  if (gareOK && gare.visible) {
    const ch = P.charge(t), aT = Math.PI * .75 - 2 * Math.PI * ch; gare.piste.material.opacity = .2 * ga; gare.tete.visible = ch > 0; gare.tete.material.opacity = ga; for (const m of gare.jauge) { m.visible = ch > 0; m.material.opacity = ga * m.userData.o; m.geometry.setDrawRange(0, 6 * Math.round(180 * ch)) } gare.tete.position.set(RJ * Math.cos(aT), RJ * Math.sin(aT), 12)
    gare.bobine.visible = on > 0; if (on > 0) { gare.bobine.material.opacity = on; gare.bobine.material.emissiveIntensity = 1.4 * on } ondes(on)
  }
  if (BATTERIE) { const ch = P.charge(t), act = on > .004 && ch > .004; BATTERIE.u.uOn.value = on; BATTERIE.u.uCh.value = ch; BATTERIE.u.uBat.value = .5 + .5 * Math.sin(ondePhase * 2 * Math.PI); for (const m of BATTERIE.l) { m.visible = act; if (act) { m.matrix.copy(BATTERIE.b.M4); m.matrixWorldNeedsUpdate = true } } }
  return poseSale
}
function ondes(on) { for (let i = 0; i < 4; i++) { const m = ONDES[i]; m.visible = on > 0; if (on > 0) { const u = (((t - NUIT) * .5 + ondePhase + i / 4) % 1 + 1) % 1; m.scale.setScalar(90 + (RJ - 110) * u); m.material.opacity = on * .8 * (1 - u) ** 1.5 * Math.min(1, u * 8) } } }

// the opening, driven by the clock: Nano starts closed and centered, then the camera steps back, the letters rise and the orange falls. 1 means done
const INTRO = { s: 0, joue: false, camera: 1, lettres: [1, 1, 1], texte: 1, ombre: 1, balle: 99, presse: false }
function ouverture(s) { const v = (a, d) => clamp((s - a) / d, 0, 1), sort = u => 1 - (1 - u) ** 4; INTRO.s = s; INTRO.ombre = adouci(v(.05, .95)); INTRO.camera = adouci(v(.45, 2.05)); INTRO.lettres[0] = sort(v(1.22, 1.55)); INTRO.lettres[1] = sort(v(1.06, 1.55)); INTRO.lettres[2] = sort(v(.9, 1.55)); INTRO.texte = adouci(v(2.15, .9)); INTRO.balle = Math.min(s - 2.5, CHUTE.fin); INTRO.joue = s < 2.6 + CHUTE.fin; if (!INTRO.joue) INTRO.presse = false }

/* ---------- camera and light ---------- */
let W = 1, H = 1, Hv = 1, portrait = false, orbite = { a: 0, e: 0, va: 0, ve: 0 }
let RAIL = [], lumSig = ''
const vCam = new Float64Array(9), cCam = [0, 0, 0]
// upright, the picture stops where the chapter's text begins
function cadreTexte(k) {
  const z = [...k.p], i = TXT.findIndex((s, n) => n && k.t > ETAPES[n - 1] + 2 && k.t <= ETAPES[n] + .01); if (k.t < 1) z[3] = Math.min(z[3], $('.accueil').children[1].offsetTop / Hv - .02); else if (i > 0) z[3] = Math.min(z[3], TXT[i].el.children[0].offsetTop / Hv - .02)
  return z
}
function rail() {
  const lieu = { point: POINT }
  const K = CAM.map(k => { k = { ...k, ...(lieu[k.c] || {}), ...(portrait && k.m || {}) }; const z = portrait ? cadreTexte(k) : k.a; return [...k.c, k.az, k.el, Math.log(Math.max(k.w / (z[2] - z[0]) / W, k.h / (z[3] - z[1]) / Hv)), (z[0] + z[2]) / 2, (z[1] + z[3]) / 2 * Hv / H, k.f || 20] })
  RAIL = K[0].map((_, n) => courbe(CAM.map(k => k.t), K.map(k => k[n])))
  const o = portrait ? 3 : 0; ASX = piste(...ASTRE.map(k => [k[0], k[1 + o]])); ASY = piste(...ASTRE.map(k => [k[0], k[2 + o] * Hv / H])); ASR = piste(...ASTRE.map(k => [k[0], k[3 + o]]))
}
// the colours of the day: [t, sun, sky (indirect light)]
const C3 = c => new T.Color(c), JOURNEE = [[0, '#ffffff', '#ffffff'], [2, '#fff2e0', '#fbf8ff'], [5, '#ffe2bd', '#f9f8ff'], [JEUX, '#ffe2bd', '#f9f8ff'], [JEUX + 2.6, '#fff0dc', '#fafbff'], [VITRE + 2, '#fff0dc', '#fafbff'], [SOIR, '#fff0dc', '#fafbff'], [SOIR + 2.6, '#ffa452', '#ffe0cc'], [SOIR + 5, '#ff8238', '#e8c2cc'], [SOIR + 7, '#ff8238', '#8f9be0'], [NUIT + 2, '#9fb8ff', '#7f95e6'], [NUIT + 5.6, '#9fb8ff', '#6d8af0'], [DEMAIN, '#9fb8ff', '#6d8af0'], [DEMAIN + .6, '#ffb979', '#a9b2f0'], [DEMAIN + 3.4, '#ffe2bd', '#f9f8ff']].map(([a, b, c]) => [a, C3(b), C3(c)]), cS = new T.Color(), cC = new T.Color(), LAMPE = C3('#ffb76a'), dirS = new V3()
function couleurs(t) { let i = 0; while (i < JOURNEE.length - 2 && JOURNEE[i + 1][0] <= t) i++; const a = JOURNEE[i], b = JOURNEE[i + 1], u = sm(a[0], b[0], t); cS.copy(a[1]).lerp(b[1], u); cC.copy(a[2]).lerp(b[2], u) }
function cadre(t) {
  for (let i = 0; i < 9; i++) vCam[i] = RAIL[i](t)
  if (window.NANO && NANO.vueFixe) { const v = NANO.vueFixe; vCam.set([...v.c, v.az, v.el, Math.log(v.h / H), .5, .5, 28]) }      // for source/maison/gestes.mjs
  if (INTRO.camera < 1) {
    const ic = INTRO.camera
    vCam[0] = lerp(0, vCam[0], ic); vCam[1] = lerp(0, vCam[1], ic); vCam[2] = lerp(RG.cz, vCam[2], ic)
    vCam[3] = lerp(-90, vCam[3], ic); vCam[4] = lerp(0, vCam[4], ic); vCam[5] = lerp(Math.log(2 * RG.R / ANNEAU.d), vCam[5], ic)
    vCam[6] = lerp(ANNEAU.x / W, vCam[6], ic); vCam[7] = lerp(ANNEAU.y / H, vCam[7], ic); vCam[8] = lerp(2 * Math.atan(RG.R / ANNEAU.d * H / 4125) / rad, vCam[8], ic)
  }
  const cx = cCam[0] = vCam[0], cy = cCam[1] = vCam[1], cz = cCam[2] = vCam[2]
  const az = vCam[3] + orbite.a, el = clamp(vCam[4] + orbite.e, .5, 60), dist = Math.exp(vCam[5]) * H / 2 / Math.tan(vCam[8] * rad / 2), A = az * rad, E = el * rad
  cam.fov = vCam[8]; cam.aspect = W / H; cam.setViewOffset(W, H, W / 2 - vCam[6] * W, H / 2 - vCam[7] * H, W, H); cam.near = Math.max(60, dist - 6500); cam.far = 60000
  cam.position.set(cx + Math.cos(A) * Math.cos(E) * dist, cy + Math.sin(A) * Math.cos(E) * dist, cz + Math.sin(E) * dist); cam.up.set(0, 0, 1)
  cam.lookAt(cx, cy, cz); cam.updateMatrixWorld(); cam.updateProjectionMatrix()
  // the light
  couleurs(t); const g = sm(.6, 3, t), a = P.saz(t) * rad, e = P.sel(t) * rad, F = P.soleil(t), J = P.jour(t), L = P.lampe(t); dirS.set(Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e))
  const lx = lerp(MOT.c[0], -150, g), ly = lerp(0, 260, g), lz = lerp(500, 1050, g), sig = [lx, ly, a, e, g, uM.uBat.value].map(v => v.toFixed(3)).join(), lumSale = sig !== lumSig
  if (lumSale) {
    lumSig = sig; const D = lerp(4915, 6400, g), R = lerp(1700, 3750, g), sc = cle.shadow.camera; cle.target.position.set(lx, ly, lz); cle.position.copy(dirS).multiplyScalar(D).add(cle.target.position); cle.target.updateMatrixWorld()
    if (sc.right !== R) { sc.left = -R; sc.right = R; sc.top = R * .86; sc.bottom = -R * .86; sc.near = 200; sc.far = lerp(8200, 11500, g); sc.updateProjectionMatrix() }
    cle.shadow.radius = (petit ? 7 : 15) * lerp(1, .42, g); cle.shadow.normalBias = lerp(1.6, 5, g); cle.shadow.bias = lerp(-.0004, -.0007, g)
  }
  uM.uSoleil.value.copy(dirS); uM.uBat.value = maisonOK ? P.bati(t) : 0; maison.visible = maisonOK && uM.uBat.value > 0; uM.uEss.value = ESSUIE(t); uM.uSale.value = t < VITRE + 1 ? 0 : t > SOIR ? 1 : sm(VITRE + 1, VITRE + 1.8, t); if (t > SOIR) uM.uEss.value = 4
  uM.uVert.value = P.onde(t) * (.25 + .75 * P.charge(t)) * .55
  if (maison.visible) { const c = sm(1.6, 4.2, t), ab = abris; ab[0].scale.set(1, Math.max(.001, c), 1); ab[1].scale.set(1, Math.max(.001, c), 1); for (let i = 2; i < ab.length; i++) ab[i].scale.set(1, 1, Math.max(.001, c)); uM.uPose.value = sm(3.4, 4.8, t); uM.uPlat.value.copy(cC).multiplyScalar(J * .86); vitre.visible = uM.uSale.value > 0 && P.ess(t) < 4; const k = F / Math.PI, s = [P.s0(t), P.s1(t), P.s2(t), P.s3(t)], T3 = (c, f) => [c.r * f, c.g * f, c.b * f]; melange([T3(cC, J), ...s.map(w => T3(cS, w * k * 1.15)), T3(LAMPE, L * 3.4)]) }
  cle.color.copy(cS); cle.intensity = F; const N = P.lune(t); contre.color.copy(LAMPE).lerp(N > 0 ? BLEUTE : C3b, 1 - L); contre.position.set(lerp(lx + 2600, -2760, L), lerp(ly + 2600, 1590, L), 1700); contre.target.position.set(lerp(lx, etat.x, L), lerp(ly, etat.y, L), 700); contre.target.updateMatrixWorld(); contre.intensity = lerp(lerp(lerp(.55, .22, g) * J / .8, 1.3, N), 1.8, L)
  ciel.groundColor.set('#cfd5de').lerp(CHENE, g * .6); ciel.color.copy(cC); const JN = lerp(J, Math.max(J, .46), g); ciel.intensity = .72 * lerp(1, JN, g); scene.environmentIntensity = .56 * lerp(1, JN * 1.05, g); sombre.set('#0a1430').lerp(OMBRE, g)
  return lumSale
}
const C3b = C3('#ffffff'), BLEUTE = C3('#b4c6ff'), CHENE = C3('#d8b487'), OMBRE = C3('#2a1a10')

/* ---------- text, sky, the hour (dirty-checked DOM writes) ---------- */
const SEC = $$('main > section'), FICHE = SEC[SEC.length - 1], TXT = $$('.txt').map(el => { const s = el.closest('section'); return { el, i: +s.dataset.i, a: +(el.dataset.a ?? 1.3), z: +(el.dataset.z ?? +s.dataset.d) } }), racineS = document.documentElement, traceFill = $('#trace .prog'), traceB = $('#trace .bille'), traceR = $('#trace .roule'), heure = $('#heure'), message = $('#message')
// the sky behind the house, one layer per moment: [class, seconds of its keys]. The same layers, cut out on the left, let the text breathe over the room (#voile)
const CIELS = [['c-aube', [[.4, 0], [3, 1], [JEUX + .1, 1], [JEUX + 2.6, 0]]], ['c-jour', [[JEUX + .1, 0], [JEUX + 2.4, 1], [SOIR + .1, 1], [SOIR + 3.4, 0]]], ['c-soir', [[SOIR + .1, 0], [SOIR + 2.2, 1], [SOIR + 5.4, 1], [SOIR + 8.4, 0]]], ['c-brune', [[SOIR + 4.6, 0], [SOIR + 7, 1], [NUIT + 2.6, 1], [NUIT + 6, 0]]], ['c-nuit', [[NUIT + 1.4, 0], [NUIT + 4.6, 1], [DEMAIN + .2, 1], [DEMAIN + 2.6, 0]]], ['c-demain', [[DEMAIN + .1, 0], [DEMAIN + 2.4, 1]]]].map(([c, k]) => ({ p: piste(...k), l: $$('.' + c), o: -1 }))
const voile = $('#voile'), VOILE = piste([.8, 0], [2.6, 1], [FIN, 1])
let estNuit = false, estFin = false, lastTrace = '', lastH = '', lastV = -1, lastM = -1, montreH = false
const projOut = { x: 0, y: 0 }, proj = v => { v1.copy(v).project(cam); projOut.x = (v1.x + 1) / 2 * W; projOut.y = (1 - v1.y) / 2 * H; return projOut }
function habille(t) {
  for (const s of TXT) {
    const x = s.el, i = s.i, o = (i ? 1 : INTRO.texte) * (i || s.a > 0 ? sm(s.a, s.a + .7, t - i) : 1) * (1 - sm(s.z + .05, s.z + .6, t - i))
    if (o <= .005) { if (s.vis) { s.vis = false; s.o = 0; x.style.opacity = '0'; x.style.visibility = 'hidden' } continue }
    if (!s.vis) { s.vis = true; x.style.visibility = 'visible' }
    const or = Math.round(o * 1000) / 1000; if (or !== s.o) { s.o = or; x.style.opacity = or; if (i || s.a > 0) x.style.transform = `translate3d(0,${((1 - or) * (t - i < s.z ? 26 : -26)).toFixed(1)}px,0)` }
  }
  for (const c of CIELS) { const o = Math.round(c.p(t) * 1000) / 1000; if (o !== c.o) { c.o = o; for (const e of c.l) { e.style.opacity = o; e.style.visibility = o ? 'visible' : 'hidden' } } }
  const v = Math.round(VOILE(t) * 1000) / 1000; if (v !== lastV) { lastV = v; voile.style.opacity = v; voile.style.visibility = v ? 'visible' : 'hidden' }
  const m = Math.round(sm(SOIR + .9, SOIR + 1.3, t) * (1 - sm(SOIR + 5.2, SOIR + 5.7, t)) * 1000) / 1000; if (m !== lastM) { lastM = m; message.style.visibility = m ? 'visible' : 'hidden'; message.style.opacity = m; message.style.transform = `scale(${(.86 + .14 * m).toFixed(3)})` }
  const nuit = t > SOIR + 5.6 && t < DEMAIN + 1.5; if (nuit !== estNuit) { estNuit = nuit; racineS.classList.toggle('nuit', nuit) }
  // the orange goes round the small Nano like the sun around the day
  const prog = clamp(rang(t) + traceElan, 0, 1).toFixed(4)
  if (prog !== lastTrace) { lastTrace = prog; const a = prog * 2 * Math.PI; traceFill.style.strokeDasharray = `${prog} 2`; traceB.setAttribute('transform', `translate(${(32 + 21 * Math.sin(a)).toFixed(2)} ${(31.5 + 21 * Math.cos(a)).toFixed(2)})`); traceR.setAttribute('transform', `rotate(${(-prog * 1300).toFixed(1)})`) }
  const h = ((P.heure(t) * 12 + .01 | 0) * 5 + 1440) % 1440, s = `${String(h / 60 | 0).padStart(2, '0')}:${String(h % 60).padStart(2, '0')}`; if (s !== lastH) { lastH = s; heure.textContent = s }
  const mh = t > 2; if (mh !== montreH) { montreH = mh; heure.classList.toggle('la', mh) }
}

/* ---------- loop: on-demand rAF (0% CPU when idle), section-triggered autonomous animations, free .fiche scroll ---------- */
const rang = x => { const n = ETAPES.length - 2; for (let i = 1; i <= n; i++) if (x <= ETAPES[i]) return (i - 1 + (x - ETAPES[i - 1]) / (ETAPES[i] - ETAPES[i - 1])) / n; return 1 }
let traceElan = 0
const aise = w => { const a = .08, u = Math.min(1, (w < a ? w * w / 2 / a : w - a / 2) / (1 - a / 2)); return .55 * u * u * (6 - 8 * u + 3 * u * u) + .45 * (1 - (1 - u) ** 3) }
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
const rampe = u => { const a = .02, r = .05, k = 1 / (1 - (a + r) / 2); return u < a ? k * u * u / 2 / a : u > 1 - r ? 1 - k * (1 - u) ** 2 / 2 / r : k * (u - a / 2) }      // off at once, a soft stop

function etapeProche(y) {
  const s13 = FICHE; if (s13 && y >= s13._y - 20) return ETAPES.length - 1
  const tc = tPourY(y); let best = 0, md = 1e9
  for (let i = 0; i < ETAPES.length - 1; i++) { const d = Math.abs(tc - ETAPES[i]); if (d < md) { md = d; best = i } }
  return best
}
let vise = 0, t = 0, tAv = 0, sale = true, avant = 0, lent = .012, nLents = 0, nRapides = 0, rafId = 0, pret = false, lastPulse = 0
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
  if (!maisonOK && idx > 0) { attendue = idx; return }      // the house is still on its way: it starts by itself as soon as it is there
  idx = clamp(idx, 0, ETAPES.length - 1); navIdx = idx; cranCharge = 0; contreCharge = 0; dernAct = 0
  if (INTRO.joue) { INTRO.presse = true; if (attente.isConnected) attente.remove() }
  const but = yPourT(ETAPES[idx]), yCur = lenis.animatedScroll
  if (Math.abs(but - yCur) < 2) { enCours = false; navIdx = -1; return }
  const tBut = ETAPES[idx] ?? FIN + .55, tCur = tPourY(yCur)
  joueDir = but > yCur ? 1 : -1; enCours = !doux
  const saut = Math.abs(tBut - tCur), dur = doux ? 0 : ETAPES[idx] === null || tCur > FIN ? 1.15 : saut < .4 ? .5 : saut > 11.2 ? clamp(saut / 4, 1.6, 6) : joueDir > 0 ? saut : clamp(saut * .36, .8, 3.4)      // forward, a chapter plays in real time
  navFin = performance.now() + dur * 1000 + 80
  lenis.scrollTo(but, { duration: dur, easing: saut > 2 && saut <= 11.2 && joueDir > 0 ? rampe : aise, immediate: doux, force: true, onComplete() { enCours = false; navIdx = -1; finJeuA = performance.now(); dernAct = 0; reveil() } })
  reveil()
}
// one chapter on or back, from the arrow of the page or of the keyboard
function avance(sens) {
  const y = lenis.animatedScroll
  if (navIdx >= 0) { vaEtape(navIdx + sens); return }
  if (sens < 0 && y > yPourT(FIN) + 40) { vaEtape(ETAPES.length - 2); return }
  const cur = tPourY(y)
  if (sens > 0) {
    const idx = ETAPES.findIndex(v => v === null || v > cur + .3)
    vaEtape(idx < 0 ? ETAPES.length - 1 : idx)
  } else {
    let idx = 0; for (let i = ETAPES.length - 2; i >= 0; i--) if (ETAPES[i] < cur - .3) { idx = i; break }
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
  rendu.setPixelRatio(finesse); rendu.setSize(W, H, false); SEC.forEach(s => { s._i = +s.dataset.i; s._d = +(s.dataset.d ?? 1); s._y = s.offsetTop; s._h = s.offsetHeight }); compose(portrait); prepareChute(MOT.c[2] + 60 + (portrait ? .43 : .46) * H * Math.max(POINT.w / (portrait ? .89 : .88) / W, MOT.h / (portrait ? .7 : .76) / Hv)); rail()
  const a = $('#attente .anneau')?.getBoundingClientRect()
  if (a && a.width) ANNEAU = { x: a.x + a.width / 2, y: a.y + a.height / 2, d: a.width * 2 * RG.R / 640 }
  else { const d = Math.min(H * .44, W * .58); ANNEAU = { x: W / 2, y: H / 2 - d * .12, d: d * 2 * RG.R / 640 } }
  SEC.forEach(s => { s._i = +s.dataset.i; s._d = +(s.dataset.d ?? 1); s._y = s.offsetTop; s._h = s.offsetHeight })
  lenis.resize(); lis(); pT = -1; lumSig = ''; contact.sale(); sale = true; reveil()
}
function image(muet, force) {
  const poseSale = figure(t, force), lumSale = cadre(t); astre(t); nuitee(t)
  if (petit) { const mm = Math.exp(vCam[5]) / finesse, n = mm > (niveau ? 1 : 1.15) ? 1 : 0; if (n !== niveau) niveler(niveau = n) }      // under one pixel of difference
  const dedans = sm(1.6, 3, t); zS = maison.visible ? 8.5 : 0
  contact.voir(lettres.visible ? (t < .1 ? MOT.c[0] : lerp(cCam[0], etat.x, sm(.1, 1.5, t))) : etat.x, lettres.visible ? cCam[1] * .3 * (1 - dedans) + etat.y * dedans : etat.y, lerp(.62, .7, dedans) * INTRO.ombre, lerp(.2, 0, dedans) * INTRO.ombre, sombre, poseSale, true, force)
  if (poseSale || lumSale || force) rendu.shadowMap.needsUpdate = true
  rendu.render(scene, cam); if (!muet) habille(t)
}
function imagePulse(on) {      // lightweight rest-state redraw: skips pose, camera, shadows and DOM
  if (gareOK && gare.visible) ondes(on); if (BATTERIE) BATTERIE.u.uBat.value = .5 + .5 * Math.sin(ondePhase * 2 * Math.PI)
  rendu.render(scene, cam)
}
function boucle(ici) {
  const brut = Math.max(0, (ici - avant) / 1000), dt = Math.min(.05, brut); avant = ici
  lenis.raf(ici)
  if (INTRO.joue) { ouverture(INTRO.s + (INTRO.presse || vise > .1 ? dt * 4 : dt)); if (vise > .5 && attente.isConnected) attente.remove(); sale = true }
  if (t !== vise) { tAv = t; t = vise; sale = true } else tAv = t
  if (enCours !== estJoue) { estJoue = enCours; racineS.classList.toggle('joue', enCours); if (enCours) racineS.classList.add('revu') }
  const o = orbite, f = Math.exp(-4.4 * dt), vit = dt > 0 ? Math.abs(t - tAv) / dt : 0; bouge = vit > .05 || Math.abs(lenis.velocity) > .5
  if (!o.tient) { if (bouge && Math.abs(o.a) + Math.abs(o.e) > .02) { o.a *= f; o.e *= f; o.va = 0; sale = true } else if (Math.abs(o.va) > .02) { o.a += o.va * dt * 60; o.va *= f; sale = true } }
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
            cible = ETAPES.findIndex(v => v !== null && v > t + .1)
            if (cible < 0) cible = ETAPES.length - 2
          } else {
            if (y > yPourT(FIN) + 40) cible = ETAPES.length - 2      // out of .fiche: the word first
            else for (let i = ETAPES.length - 2; i >= 0; i--) if (ETAPES[i] < t - .1) { cible = i; break }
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
  let pulse = false
  if (onVal > .01) { ondePhase = (ondePhase + dt * .55) % 1; pulse = true }

  let renduFait = false
  if (sale && !ficheCouvre) {
    sale = false; image(); renduFait = true; lastPulse = ici
  } else if (pulse && !ficheCouvre) {
    if (ici - lastPulse >= 15) { lastPulse = ici; imagePulse(onVal); renduFait = true }
  } else {
    sale = false
  }
  if (renduFait && brut > .003 && brut < .08) {
    lent += (brut - lent) * .06
    if (lent > .024 && finesse > 1.25) { if (++nLents > 24) { finesse = Math.max(1.25, finesse - .25); nLents = nRapides = 0; lent = .014; rendu.setPixelRatio(finesse); rendu.setSize(W, H, false); sale = true } }
    else if (lent < .014 && finesse < maxFinesse) { if (++nRapides > 90) { finesse = Math.min(maxFinesse, finesse + .25); nRapides = nLents = 0; rendu.setPixelRatio(finesse); rendu.setSize(W, H, false); sale = true } }
    else { nLents = 0; nRapides = 0 }
  }
  const actif = sale || INTRO.joue || enCours || lenis.isAnimating || Math.abs(lenis.velocity) > .01 || o.tient || Math.abs(o.a) + Math.abs(o.e) + Math.abs(o.va) > .02 || dernAct > 0 || Math.abs(traceElan) > .0004 || pulse
  rafId = 0
  if (actif && !document.hidden) rafId = requestAnimationFrame(boucle)
}

/* ---------- hand: turn around a little ---------- */
let px = 0, py = 0
addEventListener('pointerdown', e => { cranCharge = 0; dernAct = 0; if (e.target.closest('a,button,.fiche')) return; orbite.tient = true; orbite.va = 0; px = e.clientX; py = e.clientY; racineS.classList.add('tient'); reveil() })
addEventListener('pointermove', e => { if (!orbite.tient) return; const dx = e.clientX - px, dy = e.clientY - py, lim = t < 1 ? 60 : 22, k = .2 * (dx * orbite.a < 0 ? 1 - Math.min(1, Math.abs(orbite.a) / lim) ** 2 : 1); px = e.clientX; py = e.clientY; orbite.a = clamp(orbite.a - dx * k, -lim, lim); if (e.pointerType === 'mouse') orbite.e = clamp(orbite.e + dy * .1, -8, 18); sale = true; reveil() })
for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { if (orbite.tient) { orbite.tient = false; racineS.classList.remove('tient'); reveil() } })
let lastY = 0
lenis.on('scroll', () => { const y = lenis.animatedScroll; lis(); if (Math.abs(y - lastY) > 1) { if (!enCours) { sensScroll = Math.sign(y - lastY); dernAct = performance.now() } lastY = y } reveil() })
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
  lenis.resize()
})

/* ---------- behind the scenes: the house arrives, then what comes next is drawn once ahead, while the page rests ---------- */
// each new thing is rehearsed: drawn once and covered by the right picture in the same frame, so its first real appearance costs nothing
const repete = x => () => { const ici = t; t = x; image(true, true); t = ici; image(true, true); sale = true; return true }
const PREPARE = [() => maisonOK, repete(AUBE + 5), repete(MATIN + 3), () => { ensureGare(); return true }, repete(VITRE + 5), repete(SOIR + 3), repete(SOIR + 8), () => gareOK, repete(NUIT + 7)]
function prechauffe() {
  let n = 0
  const suite = () => {
    if (n >= PREPARE.length) return
    if (document.hidden || INTRO.joue || bouge || enCours || ficheCouvre || orbite.tient || touchActif || !PREPARE[n]()) { setTimeout(suite, document.hidden ? 500 : 60); return }
    n++; setTimeout(suite, 40)
  }
  setTimeout(suite, 200)
}

/* ---------- opening: the loader's picture gives way to the same Nano in 3D as the orange flies off, then the camera steps back ---------- */
const attends = s => new Promise(r => setTimeout(r, s * 1000)), attente = $('#attente')
history.scrollRestoration = 'manual'; scrollTo(0, 0); taille(true); await rendu.compileAsync(scene, cam); chargement.va(.96); ouverture(99); image(true, true)      // the letters and the orange, once, behind the loader
t = vise = tAv = 0; ouverture(doux ? 99 : 0); image(false, true); lenis.stop(); chargement.va(1); await chargement.fini
function entre() { pret = true; racineS.classList.add('pret'); lenis.start(); ouverture(doux ? 99 : 0); sale = true; reveil() }
entre(); setTimeout(() => attente.remove(), 1200)
const pMaison = batir().then(() => { reveil(); if (attendue > 0) { const i = attendue; attendue = -1; vaEtape(i) } }, e => console.error(e)); prechauffe()
$('#suite').addEventListener('click', () => { if (!lenis.isStopped) avance(1) })
for (const a of $$('[data-va]')) a.addEventListener('click', e => { e.preventDefault(); vaEtape(+a.dataset.va) })
$('#revoir').addEventListener('click', async e => { e.preventDefault(); enCours = false; navIdx = -1; cranCharge = 0; contreCharge = 0; dernAct = 0; racineS.classList.add('repart'); await attends(.45); racineS.classList.remove('pret', 'revu'); lenis.scrollTo(0, { immediate: true, force: true }); t = vise = tAv = 0; ficheCouvre = false; await attends(.1); racineS.classList.remove('repart'); entre() })
window.NANO = { orange, get t() { return t }, ETAPES, vaEtape, INTRO, pMaison, ouverture(s) { ouverture(s); INTRO.joue = false; image(false, true) }, va(x) { enCours = false; navIdx = -1; cranCharge = 0; contreCharge = 0; dernAct = 0; vise = t = tAv = x; image(false, false); reveil() }, C, LI, nomL, P, CAM, cam, orbite, D, bras, grip, debout, TENUS, uM, regarde(a) { Object.assign(orbite, a); image(false, false); reveil() } }
