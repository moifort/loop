// The home page of One. It opens on a film: the word, then one single gesture, from a toy picked up off the floor to a mug set down in the sink.
// One never leaves the middle of the picture: four hard cuts change the room and the thing in its hand, not its gesture. Everything is drawn live, from the robot's real CAD.
// Robot frame, in mm: x forward, y left, z up. t is the film's clock, in seconds.
import * as T from './vendor/three.js'

/* ---------- everything the film needs, asked for at once ---------- */
let octets = 2700000
const TEASER = document.documentElement.classList.contains('teaser'), ROBOT = TEASER ? 'robot-nuit' : 'robot'      // /teaser/: the night alone (neon.js), without the rooms, the charger and the bodies under the skin
async function lireGzip(u, suivi) {
  const r = await fetch(u); if (!r.ok) throw Error(u)
  const tot = +r.headers.get('content-length') || 0; let c = 0
  const ts = new TransformStream({ transform(ch, ctrl) { c += ch.byteLength; suivi?.(c, tot); ctrl.enqueue(ch) } })
  return new Uint8Array(await new Response(r.body.pipeThrough(ts).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
}
const pJson = fetch(ROBOT + '.json').then(r => { if (!r.ok) throw Error(ROBOT + '.json'); return r.json() }).then(d => { octets = d.octets || octets; return d })
const pBin = lireGzip(ROBOT + '.bin', (c, tot) => chargement.va(.06 + .62 * Math.min(1, c / (tot || octets))))
const pFilm = TEASER ? null : lireGzip('film.bin'), pMeshopt = T.MeshoptDecoder.ready

let ouvre = null      // what « Voir plus » also starts, on a touch screen
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)], EN = !!window.__EN
$('.voir button').addEventListener('click', e => { $('#reste').classList.add('la'); e.currentTarget.setAttribute('aria-expanded', 'true'); $('.voir').hidden = true; ouvre?.() })      // the rest of the scenarios, once and for all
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
// r: distance of the grip from J2's axis, z: its height, f: how far the hand points down (degrees), haut: S unfolded or folded, coude: the elbow on the other side. Checked against the CAD's own links (NANO.verifie)
const L1 = 380, L2 = 340, L3 = 166.7, EPAULE = 261, DECAL = 18.9
function bras({ r, z, f, haut = true, j6 = 0, coude = false }) {
  const sg = haut ? -1 : 1, a3 = (haut ? f : -f) * rad, d = Math.abs(j6) < 45 ? DECAL : 0
  const X = r - EPAULE - L3 * Math.cos(a3) + d * Math.sin(a3) * (haut ? 1 : 1), Y = sg * (z - (haut ? 1245 : 201)) - L3 * Math.sin(a3) - d * Math.cos(a3)
  const c = clamp((X * X + Y * Y - L1 * L1 - L2 * L2) / (2 * L1 * L2), -1, 1), a4 = (coude ? 1 : -1) * Math.acos(c), a1 = Math.atan2(Y, X) - Math.atan2(L2 * Math.sin(a4), L1 + L2 * Math.cos(a4))
  return { j3: a1 / rad, j4: a4 / rad, j5: (a3 - a1 - a4) / rad }
}

/* ---------- the film, second by second ---------- */
const OUVRE = 2.1, SOL = 5.42; let CHOC = 4.6      // the clock starts at OUVRE: the word is written while the ball falls. The ball hits a letter at CHOC, set by prepareChute so that it reaches the floor at SOL on every screen, right when One sets off
const DEPART = 5.2, PRISE = 8.9, LEVE = [9.1, 16.2], COUPES = [6.5, 10.6, 11.75, 12.9, 14.05], POSE = 16.95, FIN = 19      // COUPES: from one room to the next at once, like from one video to another. Only the first one, the toys, comes in softly
const SCENES = ['jouets', 'entree', 'linge', 'salon', 'vaisselle'], FORMES = ['balle', 'chaussure', 'serviette', 'telecommande', 'tasse']
const X0 = -1528, BALLE = { x: X0 + 1770, y: -570 }      // One starts at X0. The ball is the full stop after the word
const PLI = { j1: 180, j2: 0, j3: 111.7, j4: -130, j5: -100, j6: -90, j7: 0 }, JOINTS = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'], CLES = Object.fromEntries(JOINTS.map(j => [j, []])), P = {}
const jalon = (t, q) => { for (const j in q) CLES[j].push([t, q[j]]) }
// One rolls at one even speed from the word to the sink: it does not stop for the ball, 60 mm further than 0 when the hand closes
const pente = u => u <= 0 ? 0 : u < 1 ? u ** 3 * (1 - u / 2) : u - .5, allant = t => .9 * pente((t - 5.3) / .9) - 1.5 * pente((t - 14.6) / 1.5), VIT = (60 - X0) / allant(PRISE + .1)      // pente: the way made since a speed began to grow from 0 to 1. VIT: mm/s
P.x = t => X0 + VIT * allant(t)
// the two ends of the gesture: the hand at a height above the floor, One folded, and above the basin, One unfolded
const AU_SOL = z => ({ j2: -50, j6: 90, ...bras({ r: 760, z, f: 75, haut: false, j6: 90 }) }), DESSUS = z => ({ j2: 0, j6: -90, ...bras({ r: 958, z, f: 55, j6: -90 }) })
// the ball is taken on the way: over it, the hand goes back along One as fast as One goes forward, so it stands still above the floor from 8.65 to 9.1
const SUIT = t => {
  const D = t < 9 ? -.35 * (.5 - (t - 8.3) / .35 + pente((t - 8.3) / .35)) : .4 * pente((t - 9.1) / .4), x = BALLE.x + (t < 9 && t > 8.65 ? 0 : VIT * D) - P.x(t) + 261, r = Math.sqrt(x * x + BALLE.y ** 2 - DECAL ** 2)      // J2's axis is 261 mm behind the middle of One
  return { ...bras({ r, z: 34 + 210 * (1 - adouci(clamp((t - 7.4) / 1.45, 0, 1))) + 60 * adouci(clamp((t - 9.05) / .5, 0, 1)), f: 75, haut: false, j6: 90 }), j2: (Math.atan2(BALLE.y, x) - Math.atan2(DECAL, r)) / rad, j6: 90 }
}
// from the ring to the ball by the shortest way: J2 leads the arm out of the ring on the ball's side, and the other joints go straight to where they take it. Checked on the CAD, contact by contact
jalon(0, PLI); for (let i = 0; i <= 32; i++) { const t = lerp(5.3, 8.5, i / 32), S = SUIT(t), q = {}; for (const j of ['j2', 'j3', 'j4', 'j5', 'j6']) q[j] = lerp(PLI[j], S[j], adouci(clamp((t - (j === 'j2' ? 5.3 : 5.95)) / (j === 'j2' ? 2.2 : 2.5), 0, 1))); jalon(t, q) }
for (let t = 8.54; t < LEVE[0] - .01; t += .04) jalon(t, SUIT(t))
{ // in between, one single rise: the S opens while the arm goes up, every joint at once. This path was searched for: the thing stays upright,
  // the hand never comes back down, the wrist stays under 100 degrees and One keeps 40 mm before it would tip over. Then straight down into the basin, begun before the rise is quite over
  const A = AU_SOL(34), B = DESSUS(1080), [t0, t1] = LEVE, d = t1 - t0, m = .9
  const V = { j2: [-16.6, 1.5, -3.2, -5.9], j3: [61.2, 75.6, 59.1, 45], j4: [-127.9, -122, -101.4, -84.2], j5: [2.8, 22.4, 71.6, 81.3], j6: [38.9, 13.5, -18, -46] }      // at 1/5, 2/5, 3/5 and 4/5 of the way
  const lisse = Y => u => { const i = Math.min(4, Math.floor(u * 5)), v = u * 5 - i, w = 1 - v, p = k => k ? k < 5 ? (Y[k + 1] - Y[k - 1]) / 2 : Y[5] - Y[4] : Y[1] - Y[0]; return Y[i] * (1 + 2 * v) * w * w + p(i) * v * w * w + Y[i + 1] * v * v * (3 - 2 * v) - p(i + 1) * v * v * w }
  const F = {}; for (const j in V) F[j] = lisse([A[j], ...V[j], B[j]])
  const allure = t => { const x = clamp(t - t0, 0, d), k = 1 / (d - m); return x < m ? k * x * x / m / 2 : x > d - m ? 1 - k * (d - x) ** 2 / m / 2 : k * (x - m / 2) }      // sets off gently, keeps an even pace, slows down gently
  for (let i = 0; i <= 96; i++) { const t = lerp(t0, POSE, i / 96), u = allure(t), D = DESSUS(1080 - 228 * adouci(clamp((t - 14.95) / (POSE - 14.95), 0, 1))), q = { j1: 180 * (1 - u) }, S = SUIT(t), w = 1 - adouci(clamp((t - t0) / 1.4, 0, 1)); for (const j in F) q[j] = F[j](u) + D[j] - B[j] + w * (S[j] - A[j]); jalon(t, q) }
  for (let i = 0; i <= 14; i++) jalon(lerp(POSE + .4, POSE + 1.6, i / 14), DESSUS(lerp(852, 1130, adouci(i / 14))))
}
for (const [s, v] of [[5.3, 0], [8.2, 84], [8.85, 84], [9.05, 63], [COUPES[3] - .002, 63], [COUPES[3], 19], [COUPES[4] - .002, 19], [COUPES[4], 67], [POSE + .05, 67], [POSE + .35, 88], [POSE + 1.6, 60]]) CLES.j7.push([s, v])
for (const j of JOINTS) { const l = CLES[j].sort((a, b) => a[0] - b[0]).filter((k, i, L) => !i || k[0] - L[i - 1][0] > 1e-4); P[j] = courbe(l.map(k => k[0]), l.map(k => k[1])) }

/* ---------- the camera: what to look at (x from One's own place), from where, how much must fit, and in which part of the screen (landscape, then upright; null: down to the button, or down to the words when they are under the picture) ---------- */
const MI = [.2, .1, .8, null], PH = [.02, .1, .98, null], MOT_A = [.1, .13, .9, .73], MOT_P = [.07, .14, .93, .74]
const CAM = [
  { t: 0, c: 'mot', az: -90, el: 3, a: MOT_A, p: MOT_P },
  { t: DEPART, c: 'mot', az: -90, el: 3, a: MOT_A, p: MOT_P },
  // from here to the end, one slow move around One, which stays in the middle: the cuts change everything but that
  { t: 7.7, c: [70, -60, 640], az: -86, el: 7, w: 1900, h: 1500, a: MI, p: PH, f: 24, m: { w: 1500, t: 8.6 } },      // upright, later: the ball lies far ahead of One and would leave the picture
  { t: COUPES[4], c: [70, -60, 680], az: -78, el: 10, w: 1900, h: 1500, a: MI, p: PH, f: 24, m: { w: 1500 } },
  { t: FIN, c: [70, -60, 700], az: -72, el: 17, w: 1900, h: 1500, a: MI, p: PH, f: 24, m: { c: [230, -60, 700], w: 1500, h: 1600 } },      // upright, a little to the side: the sink stays in
]

/* ---------- after the film. The first screen goes up with the page; as soon as it does, the film goes on by itself: the room goes down through the floor,
   One folds itself up again and rolls straight ahead, as in the whole film, onto its charger. Back at the top of the page, the same thing backwards ---------- */
let s = 0, sB = 0      // from 0, the film, to 1, One on its charger. sB: where the scroll wants it
// the scroll leads: One sets off after DEBUT of the film's height and rolls onto its charger (s = ARRIVE) when the page has gone up by Y_GARE, no sooner. Then it charges by itself.
// s follows the scroll with a light spring (RESSORT), and the whole way never takes less than VITE seconds
const DEBUT = .02, ARRIVE = .7, RESSORT = 16, VITE = 1.1; let Y_GARE = 500, elan = 0
const part = (a, b, x = s) => adouci(clamp((x - a) / (b - a), 0, 1))
let GARE = 640; const ici = t => P.x(t) + GARE * part(.03, .7)      // the charger, this far ahead of where One is when it leaves
const CAM_GARE = { c: [70, -40, 420], az: -76, el: 17, w: 1480, h: 1160, p: [.02, .2, .98, .68], f: 24 }      // upright only: the camera goes with One, which comes down in place of the words. In landscape it stays where the film left it
// folding, while it rolls. Once the S has opened: straight to the folded pose, the arm first, or it would come down through the base (source/README.md). Before that: the film's own path backwards, without going down to the floor again
let REPLI = null
function repli(t) {
  if (REPLI?.t === t) return REPLI
  const l = [t], q = u => JOINTS.map(j => P[j](u)), bas = t > 9.6 ? 7.8 : t; for (let u = 11.2; u > 9.5; u -= .4) if (u < t - .2) l.push(u); if (bas < t) l.push(7.8); for (let u = 7.7; u > 5.35; u -= .1) if (u < bas - .05) l.push(u)
  const K = l.map(q), U = [0]; for (let i = 1; i < K.length; i++) U[i] = U[i - 1] + Math.max(.5, ...K[i].map((v, n) => Math.abs(v - K[i - 1][n]) * (n === 6 ? .3 : 1)))
  return REPLI = { t, L: U.at(-1), f: K.length > 1 ? JOINTS.map((_, n) => courbe(U, K.map(k => k[n]))) : JOINTS.map((_, n) => () => K[0][n]) }
}

let bouchee = performance.now()
const _mc = new MessageChannel(), _mq = []
_mc.port1.onmessage = () => { const f = _mq.shift(); if (f) f() }
const souffle = (force, ms = 12) => (force || performance.now() - bouchee > ms) ? new Promise(r => { _mq.push(() => { bouchee = performance.now(); r() }); _mc.port2.postMessage(0) }) : undefined

/* ---------- renderer and light ---------- */
const toile = $('#nano'), rendu = new T.WebGLRenderer({ canvas: toile, antialias: !TEASER, alpha: true, powerPreference: 'high-performance' })
rendu.debug.checkShaderErrors = false
rendu.shadowMap.enabled = true; rendu.shadowMap.autoUpdate = false; rendu.shadowMap.type = T.BasicShadowMap; rendu.toneMapping = T.NeutralToneMapping; rendu.setClearColor(0, 0); rendu.localClippingEnabled = true
// soft shadow: 6 blocker + 12 Vogel-disk taps turned per pixel, wider as the caster gets further
T.ShaderChunk.shadowmap_pars_fragment = T.ShaderChunk.shadowmap_pars_fragment.replace(/float depth = textureLod\( shadowMap, shadowCoord\.xy, 0\.0 \)\.r;[\s\S]*?#endif/, `
  float a0 = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2831853, bl = 0., nb = 0.;
  for (int i = 0; i < 6; i++) { float r = sqrt((float(i) + .5) / 6.), th = float(i) * 2.3999632 + a0; float d = textureLod(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r * shadowRadius * 1.4 / shadowMapSize, 0.).r; if (d < shadowCoord.z) { bl += d; nb += 1.; } }
  if (nb > 0.) { float pen = clamp((shadowCoord.z - bl / nb) * 26., .06, 1.) * shadowRadius; shadow = 0.;
    for (int i = 0; i < 12; i++) { float r = sqrt((float(i) + .5) / 12.), th = float(i) * 2.3999632 + a0; shadow += step(shadowCoord.z, textureLod(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r * pen / shadowMapSize, 0.).r); } shadow /= 12.; }`)
const scene = new T.Scene(), cam = new T.PerspectiveCamera(20, 1, 100, 60000), monde = new T.Group(); cam.up.set(0, 0, 1); scene.add(monde)
const cle = new T.DirectionalLight('#fff', 2.3), contre = new T.DirectionalLight('#fff', .9), ciel = new T.HemisphereLight('#fff', '#dfe3ea', .55); scene.add(cle, cle.target, contre, contre.target, ciel); ciel.position.set(0, 0, 1); for (const l of [cle, contre, ciel]) l.layers.enable(5)      // the same lights in every pass, or three.js sets every material up again
cle.castShadow = true; cle.shadow.mapSize.set(petit ? 1024 : 2048, petit ? 1024 : 2048); cle.shadow.radius = petit ? 7 : 15; cle.shadow.bias = -.0004; cle.shadow.normalBias = 1.6; Object.assign(cle.shadow.camera, { left: -1700, right: 1700, top: 1700, bottom: -1700, near: 200, far: 8200 })
if (!TEASER) { // studio: big soft boxes around a grey room
  const s = new T.Scene(), pg = new T.PlaneGeometry(1, 1), ms = []
  s.background = new T.Color(.42, .43, .45)
  const box = (w, h, x, y, z, i) => { const mt = new T.MeshBasicMaterial({ color: new T.Color(i, i, i), side: T.DoubleSide }), m = new T.Mesh(pg, mt); ms.push(mt); m.scale.set(w, h, 1); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m) }
  box(16, 16, 0, 0, 20, 5); box(6, 22, -20, -8, 6, 5.5); box(3, 20, 20, -6, 5, 7); box(20, 4, 0, 22, 8, 3); box(30, 30, 0, 0, -20, .5)
  const p = new T.PMREMGenerator(rendu); scene.environment = p.fromScene(s, .035).texture; p.dispose(); pg.dispose(); for (const mt of ms) mt.dispose()
}

const mat = (o, ao = 1) => { const m = new T.MeshStandardMaterial(o); m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 lum; varying vec2 vLum;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLum = lum;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vLum;').replace('#include <aomap_fragment>', `
  float lu = mix(1., vLum.y, ${ao.toFixed(2)}); reflectedLight.indirectDiffuse *= lu; reflectedLight.indirectSpecular *= lu * lu; reflectedLight.directDiffuse *= mix(.55, 1., lu); reflectedLight.directSpecular *= lu;`) }; return m }
const MATS_PLEIN = [mat({ roughness: .46 }), mat({ roughness: .38 }), mat({ roughness: .42, metalness: .92 }), mat({ roughness: .5 }, .7)]
/* ---------- soft contact shadow on the floor, seen from below (cached when static) ---------- */
const sol = { visible: false }, sombre = new T.Color()
const LOT = 5; let LOTS = [], niveau = 0      // which index list is drawn: 0 all, 1 from afar (phones), 2 shadows
const NIV_OMBRE = 2, dessine3 = (L, n) => { L._multiDrawStarts = L.niv[n][0]; L._multiDrawCounts = L.niv[n][1] }, niveler = n => { for (const L of LOTS) dessine3(L, n) }
const contact = (() => {
  const N1 = petit ? 256 : 352, N2 = petit ? 160 : 224, R = 4600, RO = 6000, o = { type: T.HalfFloatType }
  const b = new T.WebGLRenderTarget(N1, N1, o), c = new T.OrthographicCamera(-R / 2, R / 2, R / 2, -R / 2, 0, 700)
  const b2 = new T.WebGLRenderTarget(N2, N2, o), c2 = new T.OrthographicCamera(-RO / 2, RO / 2, RO / 2, -RO / 2, 0, 1700)
  // the film has its shadows, the cards have theirs and so has the crowd: when a card plays beside the film at rest, those of the film are still good. m, map: how the light saw them
  const JEUX = [0, 1, 2].map(() => ({ a: new T.WebGLRenderTarget(N1, N1, o), a2: new T.WebGLRenderTarget(N2, N2, o), x1: 1e9, y1: 1e9, x2: 1e9, y2: 1e9, ok1: false, ok2: false, carte: null, m: new M4() }))
  const prof = new T.MeshDepthMaterial({ side: T.DoubleSide }); prof.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace(/gl_FragColor = vec4\( vec3\( 1\.0 - fragCoordZ \), opacity \);/, 'gl_FragColor = vec4(vec3(0.), pow(1. - fragCoordZ, 5.));') }; prof.depthTest = prof.depthWrite = false; prof.transparent = prof.forceSinglePass = true      // forceSinglePass: both faces at once. Without it three.js draws what is see-through and two-sided twice, and sets its material up again each time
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
  const ombre = new T.MeshDepthMaterial({ side: T.DoubleSide, forceSinglePass: true, transparent: true, depthTest: false, depthWrite: false, blending: T.CustomBlending, blendEquation: T.MaxEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor }); ombre.onBeforeCompile = s => { s.uniforms.pente = { value: new T.Vector2(-1500 / 3900, 2600 / 3900) }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec2 pente; varying float haut;').replace('#include <project_vertex>', '#include <project_vertex>\nhaut = -mvPosition.z; gl_Position = projectionMatrix * vec4(mvPosition.xy + pente * haut, mvPosition.z, 1.);'); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float haut;\nvoid main() {').replace(/gl_FragColor = vec4\( vec3\( 1\.0 - fragCoordZ \), opacity \);/, 'gl_FragColor = vec4(0., 0., 0., haut < 0. ? 0. : mix(1., .42, clamp(haut / 1300., 0., 1.)));') }
  const plein = new T.Mesh(new T.PlaneGeometry(2, 2), flou), sc = new T.Scene(), cc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); plein.frustumCulled = false; sc.add(plein)
  const nappe = new T.Mesh(new T.PlaneGeometry(R, R), new T.MeshBasicMaterial({ map: JEUX[0].a.texture, transparent: true, depthWrite: false, opacity: .5 })); nappe.renderOrder = 1; scene.add(nappe)
  const douce = new T.Mesh(new T.PlaneGeometry(RO, RO), new T.MeshBasicMaterial({ map: JEUX[0].a2.texture, transparent: true, depthWrite: false })); scene.add(douce); for (const m of [nappe, douce]) { m.scale.x = -1; m.material.side = T.DoubleSide; m.material.forceSinglePass = true }
  const pas1 = [1.1 * N1 / 512, 1.2 * N1 / 512], pas2 = [1.0 * N2 / 256, 1.9 * N2 / 256]
  // the robot is drawn as a batch and the rest is not: one material for both would be set up again, whole, each time three.js goes from one to the other. LOT: the layer where the robot is alone
  const jumeau = m => { const k = m.clone(); k.onBeforeCompile = m.onBeforeCompile; return k }, lot = new Map([[prof, jumeau(prof)], [ombre, jumeau(ombre)]])
  let J = JEUX[0], tour = false
  const passe = (mat, ca) => { scene.overrideMaterial = mat; rendu.render(scene, ca) }
  const tire = (mat, ca, A, B, N, x, y, pas) => {
    ca.position.set(x, y, 0); ca.up.set(0, 1, 0); ca.lookAt(x, y, 100); ca.updateMatrixWorld()
    rendu.setRenderTarget(A); const vus = LOTS.map(L => L.visible); for (const L of LOTS) L.visible = false; passe(mat, ca); LOTS.forEach((L, i) => L.visible = vus[i]); rendu.autoClear = false; ca.layers.set(LOT); passe(lot.get(mat), ca); ca.layers.set(0); rendu.autoClear = true; scene.overrideMaterial = null
    for (const r of pas) {
      flou.uniforms.m.value = A.texture; flou.uniforms.d.value.set(r / N, 0); rendu.setRenderTarget(B); rendu.render(sc, cc)
      flou.uniforms.m.value = B.texture; flou.uniforms.d.value.set(0, r / N); rendu.setRenderTarget(A); rendu.render(sc, cc)
    }
  }
  return {
    sale() { for (const j of JEUX) j.ok1 = j.ok2 = false },
    cache() { nappe.visible = douce.visible = false },
    voir(x, y, force, portee, teinte, poseSale, ferme, tout, qui = 'film') {      // tout: both shadows now. qui: who is drawn, the film, a card or the crowd: the shadows of another one are no use
      const j = JEUX[qui === 'film' ? 0 : qui === 'foule' ? 2 : 1], om = cle.shadow; if (j.carte !== qui) { j.carte = qui; tout = true }
      if (j !== J) { J.map = om.map; J.m.copy(om.matrix); J = j; om.map = J.map || null; om.matrix.copy(J.m); nappe.material.map = J.a.texture; douce.material.map = J.a2.texture; nappe.position.set(J.x1, J.y1, 1); douce.position.set(J.x2, J.y2, .5) }
      if (poseSale) J.ok1 = J.ok2 = false
      const f1 = force > .01, f2 = portee > .01
      nappe.material.opacity = force; douce.material.opacity = portee; douce.material.color.copy(teinte)
      let maj1 = f1 && (!J.ok1 || Math.abs(x - J.x1) > 1.5 || Math.abs(y - J.y1) > 1.5)
      let maj2 = f2 && (!J.ok2 || Math.abs(x - J.x2) > 1.5 || Math.abs(y + 260 - J.y2) > 1.5)
      if (!tout && maj1 && maj2) { if (tour = !tour) maj1 = false; else maj2 = false; sale = true }      // while things move the two floor shadows are drawn in turn, one picture out of two each: they cost as much as the robot
      if (maj1 || maj2) {
        const sh = rendu.shadowMap.autoUpdate, w3 = LOTS[3] && LOTS[3].visible
        nappe.visible = douce.visible = rendu.shadowMap.autoUpdate = false
        if (ferme && LOTS[3]) LOTS[3].visible = false
        niveler(2)
        if (maj1) { nappe.position.set(J.x1 = x, J.y1 = y, 1); tire(prof, c, J.a, b, N1, x, y, pas1); J.ok1 = true }
        if (maj2) { douce.position.set(J.x2 = x, J.y2 = y + 260, .5); tire(ombre, c2, J.a2, b2, N2, x, y + 260, pas2); J.ok2 = true }
        rendu.setRenderTarget(null); rendu.shadowMap.autoUpdate = sh; niveler(niveau)
        if (LOTS[3]) LOTS[3].visible = w3
      }
      nappe.visible = f1; douce.visible = f2; return tout      // true: these shadows start again from nothing
    }
  }
})()

/* ---------- the word: One, folded, is its o. The n and the e are drawn with the ring's own radii and stand level with it ---------- */
const RG = { cz: 462, R: 309, r: 213 }, EP = RG.R - RG.r, ESP = 104, LN = 540
const lettres = new T.Group(); lettres.position.x = X0; monde.add(lettres)
const matL = new T.MeshStandardMaterial({ color: '#f3f2ef', roughness: .5, clippingPlanes: [new T.Plane(new V3(0, 0, 1), 0)], clipShadows: true })      // cut at the floor: a letter comes up through it
const extr = s => { const g = new T.ExtrudeGeometry(s, { depth: 88, bevelEnabled: true, bevelThickness: 12, bevelSize: 10, bevelOffset: -10, bevelSegments: 3, curveSegments: 40 }); g.translate(0, 0, -44); g.rotateX(Math.PI / 2); return g }
const LET = (() => {
  const H = 2 * RG.R, n = new T.Shape(), Ro = LN / 2, Ri = Ro - EP, h = H - Ro
  n.moveTo(0, 0); n.lineTo(EP, 0); n.lineTo(EP, h); n.absarc(Ro, h, Ri, Math.PI, 0, true); n.lineTo(LN - EP, 0); n.lineTo(LN, 0); n.lineTo(LN, h); n.absarc(Ro, h, Ro, 0, Math.PI - Math.acos((Ro - EP) / Ro), false); n.lineTo(EP, H); n.lineTo(0, H); n.lineTo(0, 0)
  const e = new T.Shape(), R = RG.R, r = RG.r, b = 43, o = 40 * rad, a = Math.asin(b / r); e.absarc(R, R, R, -Math.asin(b / R), 2 * Math.PI - o, false); e.absarc(R, R, r, -o, -Math.PI + a, true); e.lineTo(R + Math.sqrt(R * R - b * b), R - b); const trou = new T.Path(); trou.absarc(R, R, r, a, Math.PI - a, false); trou.closePath(); e.holes.push(trou)
  return [[n, LN], [e, 2 * R]].map(([s, l]) => { const m = new T.Mesh(extr(s), matL); m.castShadow = m.receiveShadow = true; m.userData.l = l; lettres.add(m); return m })
})()
let MOT
const BAS = RG.cz - RG.R
{ let x = RG.R; for (const m of LET) { x += ESP; m.position.x = x; x += m.userData.l } const d = BALLE.x + 34 - X0, c = (x - RG.R) / 2; MOT = { c: [c, 0, 400], w: 2 * Math.max((x + RG.R) / 2, (d - c) * 1.03), h: 800 } }

// the opening's fall, in real time: from above the frame onto the shoulder of a letter, then over to the floor beside Nano, where it rolls to a stop. 0 is the hit on the letter
const POSEE = new Q4().setFromEuler(new T.Euler(.35, .3, 0)), CHUTE = { l: [], de: 0, fin: 1, z0: 0, vz: 0, dx: 1, dy: 0 }, G_CHUTE = 7000, axeB = new V3()
function prepareChute(haut) {
  const m = LET[1].position, R = RG.R, f = 14 * rad, pas = 1 / 240
  const x0 = X0 + m.x + R + (R + 34) * Math.sin(f), y0 = -52, z0 = BAS + R + (R + 34) * Math.cos(f), dx = BALLE.x - x0, dy = BALLE.y - y0, D = Math.hypot(dx, dy)
  const h = Math.max(780, haut - z0), V = Math.sqrt(2 * G_CHUTE * h)
  const distV = v => { let d = 0, z = z0, vz = V * .5, sol = false; for (let n = 0; n < 2400 && v > 0; n++) { d += v * pas; if (sol) v -= 640 * pas; else { vz -= G_CHUTE * pas; z += vz * pas; if (z < 34) { z = 34; vz *= -.5; v *= .86; if (vz < 240) sol = true } } } return d }
  const joue = v => { const l = []; let d = 0, z = z0, vz = V * .5, a = 0, sol = false; for (let n = 0; n < 2400 && v > 0; n++) { l.push([d, z, a]); d += v * pas; a += v * pas / 34 * (sol ? 1 : .45); if (sol) v -= 640 * pas; else { vz -= G_CHUTE * pas; z += vz * pas; if (z < 34) { z = 34; vz *= -.5; v *= .86; if (vz < 240) sol = true } } } return l }
  let a = 50, b = 6000; for (let i = 0; i < 26; i++) { const v = (a + b) / 2; if (distV(v) > D) b = v; else a = v }
  Object.assign(CHUTE, { l: joue(a), de: -Math.sqrt(2 * h / G_CHUTE), x0, y0, z0, dx: dx / D, dy: dy / D }); CHUTE.fin = (CHUTE.l.length - 1) * pas; CHOC = SOL - CHUTE.l.findIndex(p => p[1] === 34) * pas
}
function chute(s, o) {
  const l = CHUTE.l, n = l.length - 1, u = clamp(s * 240, 0, n), i = Math.min(Math.floor(u), n - 1), f = u - i, d = lerp(l[i][0], l[i + 1][0], f)
  if (s >= CHUTE.fin) o.position.set(BALLE.x, BALLE.y, 34)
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

/* ---------- links: the robot moves with its real joints ---------- */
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
  const vuLampe = new T.MeshDepthMaterial(); for (const L of LOTS) { L.layers.enable(LOT); L.customDepthMaterial = vuLampe; L.onBeforeShadow = () => dessine3(L, NIV_OMBRE); L.onAfterShadow = () => dessine3(L, niveau) }
}

/* ---------- the things and the sets (source/film) ---------- */
// where a thing stands among the others when they are sorted: said here, or three.js goes through all its points at the first picture
const Boule = (() => { const g = new T.PlaneGeometry(1, 1); g.computeBoundingSphere(); return g.boundingSphere.constructor })(), autour = (G, x = 0, y = 0, z = 0) => { G.boundingSphere = new Boule(new V3(x, y, z), 1e5); return G }
async function lirePieces(brut) {      // {name: [{ G: geometry, piv: its place, d: its mark }]}
  let q = 4 + new DataView(brut.buffer, brut.byteOffset).getUint32(0, true); const res = {}, lit = (Type, n) => { const a = new Type(brut.buffer, brut.byteOffset + q, n); q += a.byteLength; return a }, lin = new Float32Array(256).map((_, i) => new T.Color().setRGB(i / 255, 0, 0, T.SRGBColorSpace).r)
  for (const h of JSON.parse(new TextDecoder().decode(brut.subarray(4, q)))) {
    const p = lit(Int16Array, h.nv * 4), n = lit(Int8Array, h.nv * 4), c = lit(Uint8Array, h.nv * 4), ix = lit(Uint16Array, h.ni); q += -q & 3
    const xyz = new Float32Array(h.nv * 3), col = new Float32Array(h.nv * 3), lum = new Uint8Array(h.nv * 2), a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; for (let i = 0; i < h.nv; i++) { if (!(i & 1023)) await souffle(0, 5); for (let k = 0; k < 3; k++) { const v = p[i * 4 + k]; if (v < a[k]) a[k] = v; if (v > b[k]) b[k] = v; xyz[i * 3 + k] = p[i * 4 + k] * h.e; col[i * 3 + k] = lin[c[i * 4 + k]] } lum[i * 2] = 255; lum[i * 2 + 1] = c[i * 4 + 3] }
    const A = { position: new T.BufferAttribute(xyz, 3), normal: new T.BufferAttribute(n, 4, true), color: new T.BufferAttribute(col, 3), lum: new T.BufferAttribute(lum, 2, true) }, I = new T.BufferAttribute(ix, 1)
    res[h.n] = h.p.map(([x, y, z, d, i0, nb]) => { const G = new T.BufferGeometry(); for (const k in A) G.setAttribute(k, A[k]); G.setIndex(I); G.setDrawRange(i0, nb); autour(G, ...a.map((v, k) => (v + b[k]) / 2 * h.e)); return { G, piv: [x, y, z], d } }); await souffle()
  }
  return res
}
const FILM = TEASER ? Object.fromEntries([...SCENES, ...FORMES].map(n => [n, []])) : await lirePieces(await pFilm)
// the rooms, whole from their first picture to their last, but for the toys: they come up through the floor, as the letters went down, the nearest first. Their 0 is where One is halfway through the shot; in the kitchen, where it stops
const plan = t => { let i = -1; while (i < 4 && t >= COUPES[i + 1]) i++; return i }      // -1: the word, nothing around
const matD = mat({ vertexColors: true, roughness: .5, side: T.DoubleSide, clippingPlanes: [new T.Plane(new V3(0, 0, 1), 1)], clipShadows: true }), PRES = SCENES.map((nom, i) => {
  const g = new T.Group(); g.position.x = [0, P.x(11.2), P.x(12.3), P.x(13.5), P.x(FIN)][i]; monde.add(g)
  const l = FILM[nom].map(({ G, piv }) => { const m = new T.Mesh(G, matD); m.position.set(...piv); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; g.add(m); return m }); return { g, l }
})
const sommet = m => { const { start: a, count: n } = m.geometry.drawRange, p = m.geometry.attributes.position, ix = m.geometry.index; let h = 0; for (let i = a; i < a + n; i++) h = Math.max(h, p.getZ(ix.getX(i))); return m.position.z + h }
const PORTE = PRES[4].l[FILM.vaisselle.findIndex(p => p.d === 500)]      // the door under the sink, for veille.js
const SECRET = new T.Mesh(new T.BoxGeometry(306, 459, 688), new T.ShaderMaterial({ uniforms: { uOn: { value: 0 } }, side: T.BackSide, transparent: true, depthWrite: false, toneMapped: false,      // whatever is in there, it shines
  vertexShader: 'varying vec3 vP; varying float vZ; void main() { vP = position; vZ = (modelMatrix * vec4(position, 1.)).z; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform float uOn; varying vec3 vP; varying float vZ; void main() { if (vZ < 1.) discard; float d = length((vP - vec3(-14., 170., -300.)) / vec3(1., 1., 1.5)); float u = exp(-d * d / 60000.); gl_FragColor = vec4(mix(vec3(.96, .42, .12), vec3(1., .86, .5), u), uOn * (.62 + .33 * u)); }' })); SECRET.position.set(534, -171, 435); SECRET.visible = false; PRES[4].g.add(SECRET)
for (const p of PRES) p.h = 1.05 * Math.max(...p.l.map(sommet))
const COIN = [1e9, 1e9]; for (const m of PRES[4].l) { m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox; if (m.position.z + b.min.z < 40) { COIN[0] = Math.min(COIN[0], m.position.x + b.min.x); COIN[1] = Math.min(COIN[1], m.position.y + b.min.y) } }      // the kitchen's nearest corner on the floor, the lowest thing next to the button
const MONTENT = PRES[0].l.map(m => ({ m, x: m.position.x, z: m.position.z, haut: sommet(m) }))
for (const a of MONTENT) a.h = 1.06 * Math.max(...MONTENT.filter(b => Math.abs(a.x - b.x) < 180).map(b => b.haut))      // things on top of each other come up together
function montent(t) { for (const { m, x, z, h } of MONTENT) { const u = clamp((t - COUPES[0] - .35 * x / 1000) / 1.7, 0, 1); m.visible = u > 0; m.position.z = z - h * (1 - adouci(1 - (1 - u) ** 2)) } }
// the thing in the hand
const CHOSES = TEASER ? [] : FORMES.map(nom => { const o = new T.Mesh(FILM[nom][0].G, mat({ vertexColors: true, roughness: nom === 'serviette' ? .95 : .42, side: T.DoubleSide, clippingPlanes: matD.clippingPlanes, clipShadows: true })); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; monde.add(o); return o })

/* ---------- one frame ---------- */
const m1 = new M4(), p1 = new V3(), q1 = new Q4(), v1 = new V3(), base = new M4(), roues = [1, 1, -1, -1], ROUES_K = ['tour_avant_gauche', 'tour_arriere_gauche', 'tour_avant_droite', 'tour_arriere_droite']
const LOCG = new V3(-166.7, 0, 18.9), qCur = {}, MAINS = neuves()
const mainA = t => { const o = {}; for (const k of JOINTS) o[k] = P[k](t); return new M4().makeTranslation(P.x(t), 0, 0).multiply(pose(o, MAINS)[nomL.paume]) }, grip = t => LOCG.clone().applyMatrix4(mainA(t))
// how each thing sits in the hand: straight up in the room halfway through its shot, turned the way the hand points, plus an angle, and held so many mm from its middle
const REL = [[PRISE + .1, 0], [11.2, 0], [12.3, 0, 88], [13.5, 0], [POSE, 35]].map(([t, a, d = 0], i) => { const H = mainA(t), e = H.elements, M = i ? new M4().makeRotationZ(Math.atan2(-e[1], -e[0]) + a * rad) : new M4().makeRotationFromQuaternion(POSEE); return H.clone().invert().multiply(M.setPosition(i ? grip(t) : new V3(BALLE.x, BALLE.y, 34))).multiply(new M4().makeTranslation(d, 0, 0)) })
const POSEE_M = mainA(POSE).multiply(REL[4])
function objets(t) {
  const n = plan(t), main = LI[nomL.paume].BL, d = part(0, .17), libre = 1 - part(0, .1); PRES.forEach(({ g, h }, i) => { g.visible = i === n && d < 1; g.position.z = -h * d }); if (!n) montent(t)
  CHOSES.forEach((o, i) => {
    const seul = i === 0 && t < PRISE + .1 || i === 4 && t > POSE      // on the floor or in the sink: it goes down too. In the hand: it fades to nothing
    o.visible = i === Math.max(0, n) && t > CHOC + CHUTE.de && (seul ? d < 1 : libre > .01); if (!o.visible) return
    if (i === 0 && seul) { chute(t - CHOC, o); o.position.z -= 80 * d; o.updateMatrix() } else if (seul) { o.matrix.copy(POSEE_M); o.matrix.elements[14] -= PRES[4].h * d } else { o.matrix.copy(main).multiply(REL[i]); if (libre < 1) o.matrix.multiply(m1.makeScale(libre, libre, libre)) }
    o.matrixWorldNeedsUpdate = true
  })
}
const roule = (q, x, de = X0, y = 0) => { for (let i = 0; i < 4; i++) q[ROUES_K[i]] = roues[i] * (x - de + (i % 3 ? y : -y)) / 48 / rad }      // the wheels, turned by the way made. y: the way made to the left, two of them turn the other way
function place(q, x, y = 0, cap = 0) {      // every body of the robot, for these angles, One being at x, y and looking towards cap (degrees)
  pose(q); base.makeRotationZ(cap * rad).setPosition(x, y, 0)
  for (let i = 0; i < LI.length; i++) LI[i].BL.copy(base).multiply(LI[i].W)
  for (let i = 0; i < C.length; i++) { const b = C[i]; m1.copy(LI[b.l].BL).multiply(b.loc); b.lot.setMatrixAt(b.id, m1); b.M4.copy(m1) }
}
function figure(t) {
  const x = ici(t), droit = P.j1(t) < 130, r = s > 0 && !droit && repli(t), u = r && r.L * part(0, .62); JOINTS.forEach((j, n) => { qCur[j] = r ? r.f[n](u) : s > 0 ? lerp(P[j](t), PLI[j], part(0, n ? .42 : .66)) : P[j](t) })
  const v = t === FIN ? repos?.applique(qCur) : null, X = x + (v ? v.x : 0)
  roule(qCur, X, X0, v ? v.y : 0)
  place(qCur, X, v ? v.y : 0, v ? v.cap : 0); PORTE.rotation.z = v ? v.porte * rad : 0; SECRET.visible = PORTE.rotation.z > .01; SECRET.material.uniforms.uOn.value = sm(0, .7, PORTE.rotation.z)
  lettres.visible = t < DEPART + 1.6
  if (lettres.visible) for (let i = 0; i < 2; i++) { const m = LET[i], monte = 1 - (1 - clamp((t - OUVRE - 1.05 - .16 * i) / 1.55, 0, 1)) ** 4, sort = Math.max(adouci(clamp((t - DEPART + .1 - .14 * i) / .8, 0, 1)), part(.05 * i, .19 + .05 * i)), c = t - CHOC, b = i === 1 && c > 0 ? 22 * Math.exp(-5.5 * c) * Math.sin(c * 21) : 0; m.visible = monte > 0 && sort < 1; m.position.z = BAS - b - (1 - monte + sort) * 1.12 * (BAS + 2 * RG.R) }
  objets(t); gare(t); if (v?.balle) rejoue(v, x)
}
/* ---------- at the end of the film, while nobody scrolls (veille.js) ---------- */
let repos = null, minuteur = 0
const ATTENTE = [3500, 6000, 14000]      // before the first scene, between two, and once all have been seen (ms)
function rejoue({ balle: b, p }, x) {      // the ball of the opening, in the hand, in the air or in the cupboard, which goes down through the floor with the kitchen
  const o = CHOSES[0]; o.visible = p > .02; if (b === 1) o.matrix.copy(LI[nomL.paume].BL).multiply(REL[0]); else o.matrix.makeTranslation(x + b[0], b[1], b[2] + (b[3] ? PRES[4].g.position.z : 0)); if (p < 1) o.matrix.multiply(m1.makeScale(p, p, p)); o.matrixWorldNeedsUpdate = true
}
const chezLui = () => t === FIN && !joue && !intro && !s && !sB && !couvert && !doux      // the film is over, the page has not moved
function attend(ms) { clearTimeout(minuteur); minuteur = setTimeout(() => { minuteur = 0; if (!chezLui()) return; if (!repos || document.hidden || orbite.tient || vives?.joue || $('#precommande').open) return attend(ATTENTE[1]); repos.lance(); reveil() }, ms) }
if (!doux && !document.documentElement.classList.contains('v2')) import('./veille.js').then(m => { const R = Object.fromEntries(JOINTS.map(j => [j, P[j](FIN)])); repos = m.default({ R, piste, bras, plafond: (x, y) => { let z = 1300; while (z < 7000 && p1.set(P.x(FIN) + x, y, z).project(cam).y < 1) z += 20; return z }, prise: q => LOCG.clone().applyMatrix4(pose(q, MAINS)[nomL.paume]).toArray() }) }).catch(() => {})

/* ---------- the charger, made from its CAD (nano/source/station.py): its plate, its wire and its box. One rolls over the plate; the ring on the floor fills up, the battery too ---------- */
const VERT = '#1fcf74', RJ = 640, borne = new T.Group(), ONDES = [], JAUGE = []; borne.visible = false; monde.add(borne)
let phase = 0, PILE = null
async function installe() {
  const o = await (await fetch('station.bin')).arrayBuffer(), n = new Uint32Array(o, 0, 1)[0], z = 4 + n, sm3 = c => new T.MeshStandardMaterial({ color: c, roughness: .55, clippingPlanes: matD.clippingPlanes }), pose = m => { m.castShadow = m.receiveShadow = true; borne.add(m); return m }
  for (const p of JSON.parse(new TextDecoder().decode(new Uint8Array(o, 4, n)))) {
    if (p.n === 'cable_plaque' || p.n === 'bobine_emettrice') continue
    const v = new Uint16Array(o, z + p.v, p.nv * 4), xyz = new Float32Array(p.nv * 3); for (let i = 0; i < p.nv; i++) for (let c = 0; c < 3; c++) xyz[i * 3 + c] = p.o[c] + v[i * 4 + c] / 65535 * p.s
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(xyz, 3)); G.setAttribute('normal', new T.BufferAttribute(new Int8Array(o, z + p.k, p.nv * 4), 4, true)); G.setIndex(new T.BufferAttribute(new Uint16Array(o, z + p.i, p.ni), 1))
    const m = pose(new T.Mesh(G, sm3(p.c))); if (/^(boitier|pieds)/.test(p.n)) { m.rotation.z = Math.PI; m.position.set(28, 110, 0) }
  }
  pose(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([[8, 0, 5], [60, 0, 3.4], [330, 0, 3.4], [395, 0, 12]].map(p => new V3(...p))), 32, 3.2, 8), sm3('#c4c8ce'))).scale.z = .5
  const plat = (g, c, r) => { const m = new T.Mesh(g, new T.MeshBasicMaterial({ color: c, toneMapped: false, transparent: true, depthWrite: false, side: T.DoubleSide, forceSinglePass: true })); m.renderOrder = r; m.layers.set(1); borne.add(m); return m }, cercle = (l, c) => { const m = plat(new T.RingGeometry(RJ - l, RJ + l, 180, 1, Math.PI * .75, -2 * Math.PI), c, 5); m.position.z = 5; return m }
  borne.piste = cercle(7, '#cdd3db'); for (const [l, a] of [[9, 1], [20, .2], [38, .1]]) { const m = cercle(l, VERT); m.userData.o = a; JAUGE.push(m) }
  for (let i = 0; i < 4; i++) { const m = plat(new T.RingGeometry(.94, 1, 80), VERT, 4); m.position.set(-60, 0, 4); ONDES.push(m) }
  const b = C.find(b => b.f === 'batterie'), S = b.lot.geometry, { indexStart, indexCount } = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id)), G = new T.BufferGeometry(); for (const k of ['position', 'normal', 'lum']) G.setAttribute(k, S.attributes[k]); G.setIndex(S.index); G.setDrawRange(indexStart, indexCount)
  const u = { uOn: { value: 0 }, uCh: { value: 0 }, uBat: { value: 0 }, uZ0: { value: b.geo.o[2] }, uH: { value: b.geo.e[2] } }, m = new T.Mesh(G, new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2,
    vertexShader: 'uniform float uZ0, uH; attribute vec2 lum; varying vec3 vO; varying float vL, vH; void main() { vL = lum.y; vO = normal; vH = clamp((position.z - uZ0) / uH, 0., 1.); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform float uOn, uCh, uBat; varying vec3 vO; varying float vL, vH; void main() { float lim = uCh * 1.12, fill = 1. - smoothstep(lim - .12, lim, vH); vec3 o = abs(normalize(vO)); float f = (o.z > .7 ? 1. : o.y > .7 ? .86 : .7) * mix(.68, 1., vL); float a = uOn * fill * (.84 + .14 * uBat); if (a <= .004) discard; gl_FragColor = vec4(mix(vec3(.14, .84, .47), vec3(.42, 1., .68), .3 + .5 * uBat) * f, a); }' }))
  m.matrixAutoUpdate = m.frustumCulled = m.visible = false; m.layers.set(1); m.renderOrder = 3; monde.add(m); PILE = { b, u, m }
}
const gare = t => chargeur(P.x(t) + GARE, s > .12, part(.62, .7), part(.64, .96), part(.12, .32), phase)
function chargeur(x, la, on, ch, n, ph, plein = 1) {      // on: the current passes, ch: how full the ring is, n: how far the plate has come up, plein: how strong the ring
  borne.visible = PILE && la; if (!PILE) return
  PILE.m.visible = on > 0; if (!borne.visible) return
  borne.position.set(x, 0, -60 * (1 - n)); borne.piste.material.opacity = .8 * n; borne.piste.position.z = 65 - 60 * n
  for (const m of JAUGE) { m.visible = ch > 0; m.material.opacity = m.userData.o * plein; m.geometry.setDrawRange(0, 6 * Math.round(180 * ch)) }
  ONDES.forEach((m, i) => { if (m.visible = on > 0) { const u = (ph + i / 4) % 1; m.scale.setScalar(90 + 500 * u); m.material.opacity = on * .75 * (1 - u) ** 1.5 * Math.min(1, u * 8) } })
  const u = PILE.u; u.uOn.value = on; u.uCh.value = ch; u.uBat.value = .5 + .5 * Math.sin(ph * 2 * Math.PI); PILE.m.matrix.copy(PILE.b.M4); PILE.m.matrixWorldNeedsUpdate = true
}

/* ---------- camera and light ---------- */
let W = 1, H = 1, Hv = 1, portrait = false, RAIL = [], orbite = { a: 0, e: 0, va: 0 }, lumX = 1e9, lumG = 0, RG_CAM = []
const vCam = new Float64Array(9), vBalle = new V3()
const bout = (x, y, z = 0) => { const p = new V3(x, y, z).project(camS); return [(1 + p.x) / 2 * W, (1 - p.y) / 2 * H] }      // where a point of the floor is in the picture
const sousN = () => { const g = X0 + RG.R + ESP, [x, y] = bout(g, -44, BAS), l = bout(g + EP, -44, BAS)[0] - x; return [x, y + .24 * l, l] }      // the name of the company: right under the first leg of the « n », exactly as wide
let LINO = [0, 0, 1], colle = false
function rail() {
  racine.style.removeProperty('--bouton'); const achat = $('.film .achat'), bas = achat.offsetTop, sous = portrait ? $('.film .fin').offsetTop - 26 : bas - 47      // the picture is framed above this. On a wide screen it stays in the middle, as wide as the page under it, with air on both sides
  const vers = k => { const l = portrait ? 1 : Math.min(1, 1260 / W) * (k.c === 'mot' ? 1 : .9); k = { ...k, ...(k.c === 'mot' ? MOT : {}), ...(portrait && k.m || {}) }; const z = (portrait ? k.p : k.a).map((v, i) => v === null ? sous / Hv : i % 2 ? v : .5 + (v - .5) * l); return [...k.c, k.az, k.el, Math.log(Math.max(k.w / (z[2] - z[0]) / W, k.h / (z[3] - z[1]) / Hv)), (z[0] + z[2]) / 2, (z[1] + z[3]) / 2 * Hv / H, k.f || 20] }, K = CAM.map(vers)
  vise(camS, K.at(-1), 0, 0, 0); if (!portrait) racine.style.setProperty('--bouton', Math.round(Math.max(62, Hv - achat.offsetHeight - Math.min(bas, bout(...COIN)[1] + 26) - 75)) + 'px')      // under the picture, with room left for the arrow
  RG_CAM = vers(portrait ? CAM_GARE : CAM.at(-1)); vise(camS, K.at(-1), 0, 0, 0); racine.style.setProperty('--roues', Math.round(bout(-250, -125)[1]) + 'px')
  vise(camS, K[0], X0, 0, 0); LINO = sousN(); ['--n', '--lino', '--ln'].forEach((n, i) => racine.style.setProperty(n, LINO[i].toFixed(1) + 'px'))
  GARE = 900; if (portrait) RG_CAM[0] += GARE; vise(camS, RG_CAM, 0, 0, 0); RG_CAM[6] += .5 - bout(GARE, 0)[0] / W; vise(camS, RG_CAM, 0, 0, 0);      // One rolls straight ahead and the camera goes along: the charger ends in the middle of the page, over the button
  const jante = () => { let y = 0; for (let i = 0; i < 24; i++) y = Math.max(y, bout(GARE + RJ * Math.cos(i * Math.PI / 12), RJ * Math.sin(i * Math.PI / 12))[1]); return y }, trop = jante() + 26 - achat.offsetTop      // the lowest point of the ring of light
  if (!portrait && trop > 0) { RG_CAM[7] -= trop / H; vise(camS, RG_CAM, 0, 0, 0) }      // on a low screen it would touch the button
  Y_GARE = (portrait ? .7 : .74) * (bout(GARE, 0)[1] - 52); const fin = Math.max(achat.offsetTop + achat.offsetHeight, jante() - 24); racine.style.setProperty('--leve', Math.max(0, Math.round(Hv - fin)) + 'px')
  RAIL = K[0].map((_, n) => courbe(CAM.map(k => portrait && k.m?.t || k.t), K.map(k => k[n])))
}
const camS = cam.clone()
function vise(k, v, x, da, de) {      // points a camera at a place, a side and a height (v: see CAM), One being at x
  const cx = x + v[0], dist = Math.exp(v[5]) * H / 2 / Math.tan(v[8] * rad / 2), A = (v[3] + da) * rad, E = clamp(v[4] + de, .5, 60) * rad
  k.fov = v[8]; k.aspect = W / H; k.setViewOffset(W, H, W / 2 - v[6] * W, H / 2 - v[7] * H, W, H); k.near = Math.max(60, dist - 4500); k.far = dist + 9000
  k.position.set(cx + Math.cos(A) * Math.cos(E) * dist, v[1] + Math.sin(A) * Math.cos(E) * dist, v[2] + Math.sin(E) * dist); k.lookAt(cx, v[1], v[2]); k.updateMatrixWorld(); k.updateProjectionMatrix()
}
const depart = () => [0, 0, RG.cz, -90, 0, Math.log(2 * RG.R / ANNEAU.d), ANNEAU.x / W, ANNEAU.y / H, 2 * Math.atan(RG.R / ANNEAU.d * H / 4125) / rad]
function cadre(t) {
  const g0 = part(0, .8); for (let i = 0; i < 9; i++) vCam[i] = lerp(RAIL[i](t), RG_CAM[i], g0)
  const ic = adouci(clamp((t - OUVRE - .45) / 2.05, 0, 1))      // the first picture is the loader's: One alone, in the middle
  if (ic < 1) { const de = depart(); for (let i = 0; i < 9; i++) vCam[i] = lerp(de[i], vCam[i], ic) }
  const x = P.x(t), suit = ic < 1
  if (suit || colle) { vise(camS, vCam, X0, 0, 0); const [a, b, l] = suit ? sousN() : LINO; $('.marque svg').style.transform = suit ? `translate(${(a - LINO[0]).toFixed(1)}px,${(b - LINO[1]).toFixed(1)}px) scale(${(l / LINO[2]).toFixed(3)})` : ''; colle = suit }      // while the camera moves back, the name stays under its letter
  if (portrait && t > DEPART && t < PRISE) {      // a narrow screen: the ball lies ahead of One, out of the picture. The view goes just far enough to keep it in, until the arm is over it
    vise(camS, vCam, x, 0, 0); const d = (1 + vBalle.set(BALLE.x + 34, BALLE.y, 34).project(camS).x) / 2 - .94
    vCam[6] -= (d + Math.hypot(d, .03)) / 2 * sm(DEPART, DEPART + .8, t) * (1 - sm(8, PRISE, t)) * (1 - g0)
  }
  if (t === FIN && repos?.la) vCam[1] += .4 * repos.pas      // or its wheels would roll over the title, upright
  vise(cam, vCam, x, orbite.a, orbite.e)
  eclaire(x, sm(DEPART, DEPART + 2, t))
}
function eclaire(x, g) {      // the light goes along with One, by whole steps of the shadow's grid: it does not shimmer
  const pas = 3700 / cle.shadow.mapSize.x * 8, lx = Math.round((x + lerp(MOT.c[0], 330, g)) / pas) * pas; if (lx === lumX && g === lumG) return
  lumX = lx; lumG = g; const a = -120 * rad, e = 48.6 * rad; cle.target.position.set(lx, 200 * g, 500); cle.position.set(Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e)).multiplyScalar(4915).add(cle.target.position); cle.target.updateMatrixWorld(); contre.target.position.set(lx, 0, 700); contre.position.set(lx + 2600, 2600, 1700); contre.target.updateMatrixWorld()
}
cle.intensity = 1.75; contre.intensity = .67; ciel.intensity = .72; ciel.groundColor.set('#cfd5de'); scene.environmentIntensity = .56; sombre.set('#0a1430')
Object.assign(cle.shadow.camera, { left: -1900, right: 1900, top: 1800, bottom: -1800, near: 200, far: 8800 }); cle.shadow.camera.updateProjectionMatrix()

/* ---------- words ---------- */
// the name of a room (data-plan) comes and goes with it, at once. The other words fade, and so does the first name when it comes in
const TXT = $$('.film [data-de], .film [data-plan]').map(el => { const n = el.dataset.plan; return { el, sec: +n > 0, net: !!n && !el.dataset.a, d: n ? .9 : .5, reste: el.matches('.achat, .fin'), fin: el.matches('.fin'), a: +(n ? COUPES[n] + (+n ? 0 : .4) : el.dataset.de), b: +(el.dataset.a ?? COUPES[+n + 1] ?? 99), o: -1 } }), racine = document.documentElement, fond = $('.fond')
function habille(t) {
  for (const x of TXT) {
    const e = x.sec ? +(t >= x.a) : sm(x.a, x.a + x.d, t), v = (x.net ? +(t < x.b) : 1 - sm(x.b, x.b + .3, t)) * (x.reste && !(portrait && x.fin) ? 1 : 1 - sm(0, .16, s)), o = Math.round(e * v * 1000) / 1000; if (o === x.o) continue
    x.o = o; x.el.style.opacity = o; x.el.style.visibility = o ? 'visible' : 'hidden'; x.el.style.transform = `translate3d(0,${((1 - e) * 34 - (1 - v) * 22).toFixed(1)}px,0)`
  }
  fond.style.opacity = 1 - sm(0, .22, s); const m0 = intro ? 1 : sm(0, .14, s); if (m0 !== habille.m0) { const m = $('#maison').style; m.opacity = habille.m0 = m0; m.pointerEvents = m0 ? '' : 'none' }      // out of sight at the top of the page, where it lies over the arrow
  const m = t > OUVRE + 1.7 && !(intro && !intro.menu) || couvert; if (m !== habille.m) racine.classList.toggle('menu', habille.m = m); const f = t >= FIN - .9; if (f !== habille.f) racine.classList.toggle('fini', habille.f = f)
}

/* ---------- the last picture of the teaser: under it the words, then the countdown, which runs up from 0 to its value, then each digit that changes pushes the last one out ---------- */
const LANCEMENT = new Date('2027-06-29T00:00:00+02:00')      // the day it counts down to: 180 days from 30 December 2026
function compteur() {
  const U = ['days', 'hours', 'min', 'sec'], el = document.createElement('div'); el.className = 'compteur'; el.setAttribute('role', 'timer'); el.lang = 'en'; el.innerHTML = U.map(u => `<p><b></b><span>${u}</span></p>`).join(''); const mots = document.createElement('p'); mots.className = 'phrase'; mots.lang = 'en'; mots.textContent = 'Something new is coming home.'; const bloc = document.createElement('div'); bloc.className = 'annonce'; bloc.append(mots, el); $('.plateau').append(bloc)
  const cases = [...el.querySelectorAll('b')]; let la = false, debut = 0, suite = 0
  const reste = () => { const s = Math.max(0, Math.floor((LANCEMENT - Date.now()) / 1000)); return [s / 86400, s / 3600 % 24, s / 60 % 60, s % 60].map(Math.floor) }
  const ecris = (v, glisse) => v.forEach((x, i) => { const t = String(x).padStart(i ? 2 : reste()[0] > 99 ? 3 : 2, '0'), b = cases[i]; while (b.children.length < t.length) b.append(document.createElement('i')); while (b.children.length > t.length) b.lastChild.remove()
    ;[...t].forEach((c, j) => { const k = b.children[j], a = k.dataset.c; if (a === c) return; k.dataset.c = c; k.innerHTML = `<em>${c}</em>`; if (!glisse || doux) return
      const vieux = document.createElement('em'); vieux.textContent = a; k.append(vieux); const o = { duration: 520, easing: 'cubic-bezier(.3,1.25,.5,1)', fill: 'both' }; k.firstChild.animate([{ transform: 'translateY(-90%)', opacity: 0 }, { transform: 'none', opacity: 1 }], o); vieux.animate([{ transform: 'none', opacity: 1 }, { transform: 'translateY(90%)', opacity: 0 }], o).onfinish = () => vieux.remove() }) })
  const monte = () => { if (!la) return; const u = doux ? 1 : clamp((performance.now() - debut) / 1700, 0, 1), k = 1 - (1 - u) ** 4; ecris(reste().map(x => Math.round(x * k))); if (u < 1) requestAnimationFrame(monte); else bat() }
  const bat = () => { if (!la) return; ecris(reste(), true); suite = setTimeout(bat, 1000 - Date.now() % 1000 + 5) }
  ecris([0, 0, 0, 0])      // laid out from the start: nothing is left to prepare when it comes
  return oui => { if (oui === la) return; la = oui; bloc.classList.toggle('la', oui); clearTimeout(suite); if (oui) { debut = performance.now(); monte() } }
}

/* ---------- ?v2: another opening, by night (neon.js). The film is at its last second meanwhile; its words follow the clock of the night, and the page stays in the night. Without it nothing here changes ---------- */
const V2 = racine.classList.contains('v2'); let intro = null
async function installeNuit() {
  const m = await import('./neon.js'), peau = await m.lire();
  for (const x of TXT) { x.reste = false; if (x.el.matches('.achat')) x.a = 18.2 }
  $('.film .fin h2').innerHTML = EN ? 'Something new <br>is at your door.' : 'Du nouveau frappe <br>à votre porte.'
  intro = m.default({ T, rendu, toile, cam, monde, LOTS, LI, C, nomL, W0, pose, place, vise, niveler, niveau: () => niveau, peau, lettres: LET, RG, EP, LN, BAS, plie: PLI, haut: { j1: 0, j2: 0, ...bras({ r: 415, z: 2040, f: -80, j6: -90 }), j6: -90, j7: 62 }, X: P.x(FIN), petit, orbite, bras, roule, compte: TEASER ? compteur() : null,
    rail: () => ({ W, H, mot: RAIL.map(f => f(OUVRE)) }) })
}

/* ---------- loop: it draws only when something moves ---------- */
const film = $('.film'), scn = $('.plateau')
let t = 0, joue = false, sale = true, avant = 0, rafId = 0, pret = false, couvert = false, lent = .012, nLents = 0, plein = 0, vives = null, simu = null, amorces = [], tic = false, maxFinesse = Math.min(devicePixelRatio, 2), finesse = maxFinesse, ANNEAU, lastW = 0
function reveil() { if (!pret || rafId || document.hidden) return; avant = performance.now(); rafId = requestAnimationFrame(boucle) }
function taille(force) {
  // Hv: the height really in sight, where the words stand. On a phone the picture goes on behind the browser's bar, but nothing must be framed there
  const nw = innerWidth, nh = toile.clientHeight || innerHeight, hv = Math.min(nh, scn.clientHeight || nh); if (!force && petit && nw === lastW && Math.abs(nh - H) < 160 && Math.abs(hv - Hv) < 24) return
  lastW = nw; W = nw; H = nh; Hv = hv; portrait = W / H < .9; maxFinesse = Math.min(devicePixelRatio, 2, TEASER ? Math.sqrt((petit ? 1.3e6 : 2.6e6) / (W * H)) : 9); finesse = Math.min(finesse, maxFinesse); rendu.setPixelRatio(finesse); rendu.setSize(W, H, false)
  prepareChute(MOT.c[2] + 60 + (portrait ? .5 : .52) * H * Math.max(MOT.w / (portrait ? .86 : .8) / W, MOT.h / .7 / Hv)); rail()
  const a = $('#attente .anneau')?.getBoundingClientRect(); if (a && a.width) ANNEAU = { x: a.x + a.width / 2, y: a.y + a.height / 2, d: a.width * 2 * RG.R / 640 }; else { const d = Math.min(H * .4, W * .58); ANNEAU = { x: W / 2, y: H / 2 - d * .12, d: d * 2 * RG.R / 640 } }
  image.t = -1; contact.sale(); sale = true; reveil()
}
function image(tout) {
  if (intro) { intro.image(); image.t = -1; return habille(intro.mots()) }
  cadre(t); figure(t)
  if (petit) { const mm = Math.exp(vCam[5]) / finesse, n = mm > (niveau ? 1 : 1.15) ? 1 : 0; if (n !== niveau) niveler(niveau = n) }      // under one pixel of difference
  const n = plan(t); if (n !== image.n) { image.n = n; tout = true }      // no shadow of the room before is left after a cut
  const g = sm(DEPART, DEPART + 2, t), o = adouci(clamp((t - OUVRE - .05) / .95, 0, 1)); const bouge = tout || t !== image.t || s !== image.s; image.t = t; image.s = s
  contact.voir(ici(t) + lerp(MOT.c[0], 260, g), 260 * g, .62 * o, .2 * o, sombre, bouge, true, tout)      // nothing has moved: the shadows of the picture before are still good
  rendu.shadowMap.needsUpdate = bouge; rendu.render(scene, cam); habille(t)
}
// a machine that cannot keep up gets fewer pixels, step by step. If the fewest change nothing, the rhythm is the browser's own (a phone that saves its battery stays at 30 pictures a second): all the pixels come back
function ajuste(dt) {
  lent += (dt - lent) * .06; if (plein < 0 || lent < .024) { nLents = 0; return } if (++nLents < (intro ? 12 : 25)) return
  if (intro) { if (intro.part > .4) { plein ||= lent; intro.part = Math.max(.4, intro.part * .7) } else if (plein && lent > .93 * plein) { plein = -1; intro.part = 1 } else return; nLents = 0; lent = .014; return }
  if (finesse > 1.25) { plein ||= lent; finesse = Math.max(1.25, finesse - .25) } else if (plein && lent > .93 * plein) { plein = -1; finesse = maxFinesse } else return
  nLents = 0; lent = .014; rendu.setPixelRatio(finesse); rendu.setSize(W, H, false); contact.sale(); sale = true
}
function boucle(ici) {
  const brut = Math.max(0, (ici - avant) / 1000), dt = Math.min(.05, brut), o = orbite; avant = ici; rafId = 0
  if (s !== sB) {
    const d = s - sB, k = (elan + RESSORT * d) * dt, e = Math.exp(-RESSORT * dt), max = dt * (s >= ARRIVE && d < 0 ? .6 : 1 / VITE), pas = clamp((d + k) * e - d, -max, max); elan = Math.abs(pas) < max ? (elan - RESSORT * k) * e : pas / (dt || 1); s = doux || couvert ? sB : clamp(s + pas, 0, 1); sale = true
    if (Math.abs(s - sB) < .0005 && Math.abs(elan) < .02) s = sB
  } else elan = 0
  if (s > .84 && PILE && !doux && !couvert) { phase = (phase + dt * .55) % 1; sale = true }
  const court = joue && !couvert && (!s || t < CHOC + CHUTE.fin)      // the film waits while the page is scrolled, but not before the word is written and the ball at rest
  if (court) { t = Math.min(FIN, t + dt); if (t >= FIN) joue = false; sale = true }
  if (intro?.joue) { intro.avance(dt, couvert); sale = true }
  if (!o.tient && (Math.abs(o.a) + Math.abs(o.e) > .02 || Math.abs(o.va) > .02)) { const f = Math.exp(-3.2 * dt); o.a = o.a * f + o.va * dt * 60; o.e *= f; o.va *= f; sale = true }
  if (amorces.length && !((vives?.joue || simu?.joue || court) && (tic = !tic))) { amorces.shift()(); sale = true; if (couvert) rendu.clear() }      // what a section will need, given to the graphics card one piece per picture, before it is in sight. One picture out of two if something plays
  if (simu?.joue) { simu.avance(dt); sale = true; if (couvert) rendu.clear() }
  if (vives?.joue) { vives.avance(dt); sale = true; if (couvert) rendu.clear() }      // drawn on the film's own canvas: if the film is in sight, it is drawn again over it; if only its last strip is, the card is wiped off
  if (repos?.la) { repos.avance(dt, chezLui()); image.t = -1; sale = true }
  if (sale && couvert) { sale = false; habille(intro ? intro.mots() : t) }      // the film is out of sight, but the cards still have to appear after a jump down the page
  if (sale) {
    sale = false; image()
    if (brut > .003 && brut < .08) ajuste(brut)
  }
  if ((sale || amorces.length || vives?.joue || simu?.joue || court || intro?.joue || repos?.la || s !== sB || o.tient || Math.abs(o.a) + Math.abs(o.e) + Math.abs(o.va) > .02) && !document.hidden) rafId = requestAnimationFrame(boucle)
  if (chezLui()) { if (!minuteur && !repos?.la) attend(ATTENTE[repos?.tour ? 2 : repos?.vu ? 1 : 0]) } else if (minuteur) minuteur = clearTimeout(minuteur) || 0
}
const amorce = f => new Promise(r => { amorces.push(() => { f(); r() }); reveil() })
function va(x) { repos?.arrete(); t = Math.max(OUVRE, x); joue = !doux; if (intro) { t = FIN; joue = false; doux ? intro.finit() : intro.lance() } sale = true; if (doux) t = FIN; reveil() }

/* ---------- hand: turn around a little ---------- */
let px = 0, py = 0, touche = 0
film.addEventListener('pointerdown', e => { if (TEASER || e.target.closest('a,button')) return; orbite.tient = true; orbite.va = 0; px = e.clientX; py = e.clientY; touche = performance.now(); racine.classList.add('tient'); reveil() })
addEventListener('pointermove', e => { if (!orbite.tient) return; const dx = e.clientX - px, dy = e.clientY - py, lim = 40, k = .2 * (dx * orbite.a < 0 ? 1 - Math.min(1, Math.abs(orbite.a) / lim) ** 2 : 1); px = e.clientX; py = e.clientY; orbite.a = clamp(orbite.a - dx * k, -lim, lim); if (e.pointerType === 'mouse') orbite.e = clamp(orbite.e + dy * .1, -6, 18); if (Math.abs(dx) + Math.abs(dy) > 3) touche = 0; sale = true; reveil() })
for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { if (orbite.tient) { orbite.tient = false; racine.classList.remove('tient'); if (n === 'pointerup' && performance.now() - touche < 350 && chezLui() && repos && !repos.la) repos.lance(); reveil() } })      // a tap: the next scene, at once
const onglets = $$('.onglets a'), parties = onglets.map(a => a.hash && $(a.hash)), maison = $('#maison'); let retour = false      // on the way back up to watch the film again
function couvre() {
  const y = Math.max(0, scrollY), h = film.offsetHeight, c = y > h - 60, u = Math.max(0, (y - DEBUT * h) / (Y_GARE - DEBUT * h)), but = retour || !u || intro ? 0 : doux || u >= 1 ? 1 : ARRIVE * u; if (y < .02 * h) retour = false; if (but !== sB) { sB = but; sale = true }
  if (c !== couvert) { couvert = c; if (intro) { racine.classList.toggle('nuit', !c); if (c) intro.libere() } if (!c) sale = true; else if (!habille.m) racine.classList.toggle('menu', habille.m = true) }      // whoever scrolls before the word is there gets the menu too
  reveil(); racine.classList.toggle('bas', y > 8)
  const n = parties.reduce((n, e, i) => e && e.getBoundingClientRect().top < .45 * innerHeight ? i : n, 0); if (n === couvre.n) return
  couvre.n = n; onglets.forEach((a, i) => i === n ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')); const a = onglets[n], b = a.parentElement; b.scrollTo({ left: a.offsetLeft - (b.clientWidth - a.offsetWidth) / 2, behavior: doux ? 'instant' : 'smooth' })      // the line under the menu, which slides on a phone
}
// the arrow: One goes to its charger at its own pace, whatever the browser's smooth scroll does. Any gesture takes over
let glisse = 0
function descend(y1, ms) { const y0 = scrollY, t0 = performance.now(), n = ++glisse; if (doux) return scrollTo(0, y1); requestAnimationFrame(function k(x) { if (n !== glisse) return; const u = clamp((x - t0) / ms, 0, 1); scrollTo(0, lerp(y0, y1, u < .5 ? 2 * u * u : 1 - 2 * (1 - u) ** 2)); if (u < 1) requestAnimationFrame(k) }) }
for (const n of ['wheel', 'touchstart', 'keydown', 'pointerdown']) addEventListener(n, () => { glisse++; retour = false }, { passive: true })
addEventListener('scroll', couvre, { passive: true }); addEventListener('resize', () => { taille(false); couvre(); vives?.taille() }); document.addEventListener('visibilitychange', () => { racine.classList.toggle('cache', document.hidden); if (!document.hidden) reveil() })

/* ---------- opening: the loader's picture gives way to the same One in 3D. The whole film is drawn once ahead, behind it, so that nothing stutters ---------- */
const attente = $('#attente'); history.scrollRestoration = 'manual'; scrollTo(0, 0); taille(true); chargement.va(.86); if (!TEASER) await rendu.compileAsync(scene, cam); if (V2) await installeNuit().catch(e => { if (TEASER) throw e; racine.classList.remove('v2', 'nuit') })      // without it, the film
for (const [i, x] of (intro ? [FIN] : [3, 9, 11.2, 12.3, 13.5, 16]).entries()) { t = x; image(true); chargement.va(.88 + .02 * i); await souffle(true) }
if (intro) for (const n of TEASER ? [0, 4.5, 8, 12, 17, 21.2, 30.1, 0] : [0, 4.5, 8, 12, 17, 0]) { intro.montre(n); image(true); await souffle(true) }
if (intro) {      // how long its heaviest picture takes here, against the pace of the screen: a slow machine starts with fewer pixels rather than find out on the way
  let pas = 1e3, a = 0; for (let i = 0; i < 6; i++) { const b = await new Promise(requestAnimationFrame); if (a) pas = Math.min(pas, b - a); a = b }
  const gl = rendu.getContext(), px = new Uint8Array(4), lit = () => { gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return performance.now() }; let d = 1e3
  for (let i = 0; i < 5; i++) { intro.montre(12.4 + i * .02); const a = lit(); image(true); d = Math.min(d, lit() - a); await souffle(true) }
  intro.part = clamp(.65 * clamp(pas, 8, 17) / d, .4, 1); intro.montre(0); image(true); await souffle(true)
}
else { t = doux ? FIN : OUVRE; image(true) } chargement.va(1); await chargement.fini
pret = true; racine.classList.add('pret'); if (TEASER) try { sessionStorage.removeItem('essais') } catch {}
va(0); const charge = TEASER ? new Promise(() => {}) : installe(); charge.then(() => rendu.compileAsync(scene, cam)).then(() => { image.t = -1; sale = true; reveil() }).catch(() => {}); setTimeout(() => attente.remove(), 1200)
if (TEASER) document.addEventListener('click', () => intro && !intro.joue && va(0))      // nothing to click there: a touch once it is over plays it again
for (const a of $$('[data-va]')) a.addEventListener('click', e => { e.preventDefault(); retour = scrollY > 0; s = sB = 0; scrollTo({ top: 0, behavior: doux ? 'auto' : 'smooth' }); va(+a.dataset.va) })
for (const a of [$('#suite'), $('#plus')]) a.addEventListener('click', e => { e.preventDefault(); descend(maison.offsetTop - 80, 1900) })
for (const a of $$('a[href="#precommande"]')) a.addEventListener('click', e => { e.preventDefault(); $('#precommande').showModal() })
/* ---------- at home: the gallery (galerie.js) and the grid under it. The scenes of both are in cartes.js; without them the pictures stay ---------- */
const VIVES = 'li:has(img):not(.logos, .tel, .charge)', nom = li => /(\w+)\.webp/.exec($('img', li).getAttribute('src'))[1], survol = !doux && matchMedia('(hover: hover) and (pointer: fine)').matches, approche = (e, f, m = '60%') => new IntersectionObserver((l, o) => { if (l[0].isIntersecting) { o.disconnect(); f() } }, { rootMargin: m }).observe(e)
const cartes = () => cartes.p ??= import('./cartes.js').then(m => {
  vives = m.default({ T, toile, rendu, scene, monde, C, LI, LOTS, nomL, P, pose, place, roule, bras, contact, sombre, eclaire, chargeur, dessine3, reveil, PRES, CHOSES, piste, D, PLI, REPOS, REL, POSEE, matD, installe: charge, reste: () => finesse / maxFinesse, brut: lireGzip, souffle, autour, amorce, lire: u => lireGzip(u).then(lirePieces), cache() { lettres.visible = borne.visible = false; if (PILE) PILE.m.visible = false; for (const p of PRES) p.g.visible = false; for (const o of CHOSES) o.visible = false } })
  for (const li of $$('#maison ' + VIVES)) vives.lie(li, nom(li), survol && !!li.closest('.grille') && nom(li) !== 'reparer'); return vives
})
/* ---------- made in France: the badge keeps still, and waves its flag once when « Et bien plus encore » comes in, or under the mouse. A phone has no badge, and does not load it ---------- */
if (!doux && $('#france').offsetWidth) {
  const F = $('#france'), i = $('img', F); let film = null, lien = null, fin = 0
  const lit = () => film ??= fetch('images/avatar.webp').then(r => r.blob()).catch(() => film = null)
  const agite = async () => { const b = await lit(); if (!b || performance.now() < fin) return; fin = performance.now() + 6000; if (lien) URL.revokeObjectURL(lien); i.src = lien = URL.createObjectURL(b) }
  F.addEventListener('pointerenter', agite); F.addEventListener('click', agite); approche($('.suite'), lit, '40%'); approche($('.suite'), agite, '0px 0px -30%')
}
const tour = !doux && !survol && await import('./relais.js').then(m => m.default()).catch(() => null)      // a touch screen: the cards play one after the other, as the page goes by
approche($('.galerie'), () => import('./galerie.js').then(m => m.default($('.galerie'), { doux, cartes, nom, tour })).then(c => tour?.ajoute(c)).catch(() => {}))
if (tour) {
  let file = Promise.resolve()
  const tient = li => {      // what a card needs is made ready when it comes near, one card at a time
    const n = nom(li); if (n === 'reparer') return approche(li, () => cartes().then(v => v.suit(li, n, true)).then(c => tour.ajoute({ e: li, boucle: true, oublie() {}, ...c })).catch(() => {}), '120%')
    let veut = 0; const c = { e: li, joue() { const k = ++veut; cartes().then(v => k === veut && v.prend(n, () => k === veut)).catch(() => {}) }, arrete() { veut++; vives?.fige(n) }, oublie() { vives?.ferme(n) } }
    tour.ajoute(c); approche(li, () => cartes().then(v => { (v.fins ??= {})[n] = c; v.fini = n => v.fins[n]?.bout(); file = file.then(() => v.chauffe(n)).catch(() => {}) }).catch(() => {}), '120%')
  }
  for (const li of $$('.grille ' + VIVES)) if (!li.closest('.reste')) tient(li)
  ouvre = () => { for (const li of $$('.reste ' + VIVES)) tient(li) }
}
{ // the phones check One and follow it to the end of its task: under the mouse, or in their turn. A touch screen first shows one single picture (index.html)
  const li = $('.tel'), va = o => li.classList.toggle('joue', o); let id = 0
  if (survol) { li.addEventListener('pointerenter', () => va(true)); li.addEventListener('pointerleave', () => va(false)) }
  if (tour) {
    const c = { e: li, async joue() { const k = ++id; if (!li.matches('.direct')) { const i = $('img', li), p = new Image(); p.src = i.getAttribute('src'); await p.decode().catch(() => {}); li.classList.add('direct'); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); $('source', li)?.remove() } if (k !== id) return; va(true); setTimeout(() => k === id && c.bout(), 8600) }, arrete() { id++; va(false) }, oublie() {} }; tour.ajoute(c)
  }
}
if (survol) for (const l of $$('.grille')) approche(l, () => cartes().then(async v => { for (const li of l.querySelectorAll(VIVES)) { await new Promise(r => (window.requestIdleCallback || setTimeout)(r)); nom(li) === 'reparer' ? await v.suit(li, 'reparer') : await v.chauffe(nom(li)) } }).catch(() => {}))
{ const l = $('.eclair').closest('li'); new IntersectionObserver(o => l.classList.toggle('hors', !o.at(-1).isIntersecting)).observe(l) }      // the glow of the battery rests when it is out of sight
if (!doux) approche($('.charge'), () => import('./autonomie.js').then(m => m.default($('.charge'), tour)).then(c => tour?.ajoute(c)).catch(() => {}))      // the battery fills up and the hours count, again and again; without it the picture stays, full
/* ---------- the crowd (simulation.js) ---------- */
const simule = () => simule.p ??= import('./simulation.js').then(m => m.default({ petit, niveau3: n => { const a = niveau; niveler(niveau = n); return a }, T, toile, rendu, scene, monde, C, place, contact, sombre, eclaire, piste, CHOSES, reveil, amorce, souffle, autour, lire: lireGzip, doux, cache() { lettres.visible = borne.visible = false; if (PILE) PILE.m.visible = false; for (const p of PRES) p.g.visible = false; for (const o of CHOSES) o.visible = false } }, $('#simulation'))).then(v => { simu = v; reveil(); return v })
approche($('#simulation'), () => simule().catch(() => {}), '220%')      // well ahead: it is the heaviest
window.ONE = { nuit(x) { t = FIN; joue = false; intro.montre(x); sale = false; image(true); return intro }, get t() { return t }, FIN, get s() { return s }, vaS(x) { s = sB = x; sale = false; image(true) }, borne, lettres, q: qCur, va(x) { t = x; joue = false; sale = false; image(true) }, veille(nom, x) { t = FIN; joue = false; repos.montre(nom, x); image.t = -1; image(true); if (x === undefined) return repos }, get repos() { return repos }, joue: va, C, LI, nomL, P, cam, orbite, bras, grip, CHOSES, PRES, cartes, simule, rendu }
