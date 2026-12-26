// Nano, one continuous shot driven by the scroll. The robot is the real CAD (nano.bin, nano.json, built by source/).
// Robot frame, in mm: x forward, y left, z up. Time t is the section number plus how far it has scrolled.
import * as T from './vendor/three.js'

const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)]
const { clamp, lerp, smoothstep } = T.MathUtils, V3 = T.Vector3, M4 = T.Matrix4, Q4 = T.Quaternion, rad = Math.PI / 180
const doux = matchMedia('(prefers-reduced-motion: reduce)').matches, petit = matchMedia('(pointer: coarse)').matches
const sm = (a, b, t) => smoothstep(t, a, b)

/* ---------- the story: tracks of [time, value]. One smooth curve goes through the keys (monotone cubic): it only rests where two keys are equal ---------- */
const courbe = (T, V) => {
  const n = T.length, h = [], d = [], p = Array(n).fill(0); for (let i = 0; i < n - 1; i++) { h[i] = T[i + 1] - T[i]; d[i] = (V[i + 1] - V[i]) / h[i] }
  for (let i = 1; i < n - 1; i++) if (d[i - 1] * d[i] > 0) { const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]; p[i] = (a + b) / (a / d[i - 1] + b / d[i]) }
  return t => { if (t <= T[0]) return V[0]; if (t >= T[n - 1]) return V[n - 1]; let i = 0; while (T[i + 1] < t) i++; const u = (t - T[i]) / h[i], w = 1 - u; return V[i] * (1 + 2 * u) * w * w + p[i] * h[i] * u * w * w + V[i + 1] * u * u * (3 - 2 * u) - p[i + 1] * h[i] * u * u * w }
}
const piste = (...k) => courbe(k.map(a => a[0]), k.map(a => a[1]))
const PLI = { j1: 180, j2: 0, j3: 111.7, j4: -130, j5: -100, j6: -90, j7: 0 }
const P = {
  // joints, in degrees. Poses solved on the CAD: the floor and 1.80 m are really reached
  j1: piste([3.08, 180], [3.62, 0], [9.9, 0], [10.28, 180]),
  j2: piste([2.02, 0], [2.34, -90], [3.2, -90], [3.46, 0], [9.96, 0], [10.14, -90], [10.26, -90], [10.5, 0]),
  j3: piste([2.14, 111.7], [2.42, 80], [2.66, 56.7], [2.8, 56.7], [3.0, 84], [3.2, 104], [3.44, 90], [3.74, -48], [3.96, -48], [4.34, 24], [4.98, 24], [5.38, 73.2], [9.86, 73.2], [10.06, 102], [10.24, 80], [10.42, 111.7]),
  j4: piste([2.14, -130], [2.42, -118], [2.66, -125.1], [2.8, -125.1], [3.0, -122], [3.2, -132], [3.44, -125], [3.74, -31.5], [3.96, -31.5], [4.34, -46], [4.98, -46], [5.38, -105.9], [9.86, -105.9], [10.06, -124], [10.24, -118], [10.42, -130]),
  j5: piste([2.14, -100], [2.42, -52], [2.66, -21.6], [2.8, -21.6], [3.0, -30], [3.2, 0], [3.44, 35], [3.74, 89.5], [3.96, 89.5], [4.34, 0], [4.98, 0], [5.38, 42.7], [9.86, 42.7], [10.06, 10], [10.24, -52], [10.42, -100]),
  j6: piste([2.14, -90], [2.42, 0], [3.3, 0], [3.7, 90], [3.95, 90], [4.12, 0], [10.24, 0], [10.42, -90]),
  j7: piste([2.3, 0], [2.5, 48], [2.68, 48], [2.76, 33], [3.88, 33], [3.93, 52], [4.1, 26], [10.24, 26], [10.42, 0]),
  // base on the floor
  x: piste([0, 0], [.12, 60], [1.3, 1900]), y: piste([1.16, 0], [1.6, -420], [2.0, 0], [9.98, 0], [10.26, -430], [10.4, -430], [10.7, 0]), cap: piste([1.2, 0], [1.64, 24], [2.0, 0]),
  suit: piste([0, 0], [.95, 1]),                                                             // 1: the camera follows the robot
  lettres: piste([1.3, 1], [1.31, 0], [12.36, 0], [12.88, 1]),                                // they leave the frame, and at the end they come up out of the floor
  bleu: piste([4.0, 0], [4.5, 1], [12.5, 1], [12.86, 0]), encre: piste([4.2, 0], [4.24, 1], [12.66, 1], [12.7, 0]),
  e: piste([4.1, 0], [4.86, 1], [4.98, 1], [5.4, 0]), soc: piste([6.84, 0], [7.4, 1], [7.74, 1], [8.26, 0]),      // soc: the base alone opens, the S is lifted whole
  change: piste([5.3, 0], [5.56, 1], [5.8, 1], [6.02, 0]),                                     // the parts that come off by hand
  sangle: piste([6.08, 0], [6.24, 1], [6.86, 1], [7.0, 0]), bat: piste([6.16, 0], [6.5, 1], [6.78, 1], [7.3, 0]),
  verre: piste([9.04, -60], [9.52, 1420], [9.78, 1420], [10.04, -60], [10.66, -60], [10.78, 119], [10.88, 119], [10.98, -60]), vue: piste([8.2, 0], [8.5, 1], [8.76, 1], [8.98, 0]),      // verre: height of the line under which the robot is glass
  foyer: t => { const i = Math.floor(t); return i < 5 || i > 8 ? [0, 0] : [i, Math.min(sm(.1, .34, t - i), 1 - sm(.84, .99, t - i))] },
  gare: piste([10.06, 0], [10.24, 1], [10.96, 1], [11.06, 0]), onde: piste([10.68, 0], [10.78, 1], [10.9, 1], [10.98, 0]),      // the charging station, and the current
  k: piste([10.96, 0], [11.5, 1], [12, 1], [12.66, 0]),
  socle: piste([3.54, 0], [3.82, 1], [4.0, 1], [4.2, 0]),                                       // the stand, as high as the hand can put something down
}
const FIN = 13

/* ---------- the camera: what to look at, from where, how much must fit, and in which part of the screen ---------- */
// t, target, azimuth, elevation, width and height to fit, then screen area [x0 y0 x1 y1] in landscape and in portrait
const L0 = [0, 0, 1, 1], LD = [.42, .07, .97, .95], PH = [.04, .04, .96, .62]
const CAM = [
  { t: 0, c: 'mot', az: -90, el: 3, a: [.06, .08, .94, .86], p: [.08, .1, .92, .82] },
  { t: .06, c: 'mot', az: -90, el: 3, a: [.06, .08, .94, .86], p: [.08, .1, .92, .82] },
  { t: 1.2, c: [0, 0, 380], az: -52, el: 13, w: 900, h: 980, a: LD, p: PH },
  { t: 1.75, c: [0, 0, 330], az: -38, el: 20, w: 940, h: 900, a: LD, p: PH },
  { t: 2.02, c: [-28, -95, 358], az: -33, el: 17, w: 1055, h: 910, a: LD, p: PH, m: { c: [-150, -330, 420], w: 1560 } },      // on a phone, step back to show the ball coming in
  { t: 2.3, c: [-60, -200, 390], az: -28, el: 14, w: 1180, h: 920, a: LD, p: PH },
  { t: 2.8, c: [-110, -270, 350], az: -22, el: 12, w: 1200, h: 860, a: LD, p: PH },
  { t: 3.4, c: [0, -60, 760], az: -50, el: 8, w: 1500, h: 1820, a: LD, p: PH },
  { t: 3.72, c: [130, 0, 970], az: -60, el: 5, w: 1500, h: 2140, a: LD, p: PH },
  { t: 4.02, c: [130, 0, 970], az: -68, el: 5, w: 1500, h: 2140, a: LD, p: PH },
  { t: 4.6, c: [470, 0, 985], az: -67, el: 11, w: 2350, h: 2330, a: [.31, .02, .98, .98], p: [.02, .05, .98, .68], f: 30, m: { c: [440, 0, 800], w: 1950 } },
  { t: 4.98, c: [470, 0, 985], az: -62, el: 11, w: 2350, h: 2330, a: [.31, .02, .98, .98], p: [.02, .05, .98, .68], f: 30, m: { c: [440, 0, 800], w: 1950 } },
  { t: 5.48, c: [110, 0, 690], az: -56, el: 9, w: 1380, h: 1540, a: LD, p: PH, f: 24 },
  { t: 5.8, c: [110, 0, 690], az: -38, el: 9, w: 1380, h: 1540, a: LD, p: PH, f: 24 },
  { t: 6.42, c: [-30, 215, 165], az: 80, el: 20, w: 470, h: 430, a: [.6, .08, .99, .94], p: PH, f: 24 },
  { t: 6.76, c: [-60, 330, 140], az: 72, el: 16, w: 350, h: 300, a: [.6, .08, .99, .94], p: PH, f: 24, m: { w: 400 } },
  { t: 7.4, c: [0, 0, 200], az: -52, el: 17, w: 1340, h: 860, a: LD, p: PH, f: 24 },
  { t: 7.72, c: [0, 0, 200], az: -44, el: 16, w: 1340, h: 860, a: LD, p: PH, f: 24 },
  { t: 8.34, c: [330, 0, 660], az: -72, el: 7, w: 1750, h: 1480, a: [.34, .05, .98, .95], p: PH, f: 22 },
  { t: 8.8, c: [260, 0, 660], az: -16, el: 5, w: 1500, h: 1480, a: [.42, .05, .98, .95], p: PH, f: 22 },
  { t: 9.3, c: [130, 0, 655], az: -34, el: 6, w: 1150, h: 1420, a: LD, p: PH, f: 22 },
  { t: 9.8, c: [130, 0, 655], az: -58, el: 8, w: 1150, h: 1420, a: LD, p: PH, f: 22 },
  { t: 10.3, c: [-200, -60, 330], az: -118, el: 24, w: 1350, h: 1050, a: [.4, .06, .98, .95], p: PH, f: 24 },
  { t: 10.62, c: [-170, 20, 300], az: -112, el: 22, w: 1200, h: 960, a: [.4, .06, .98, .95], p: PH, f: 24 },
  { t: 10.86, c: [-120, 20, 270], az: -104, el: 20, w: 1080, h: 920, a: [.4, .06, .98, .95], p: PH, f: 24 },
  { t: 11.44, c: 'plat', az: -90, el: 89.5, a: [.03, .15, .97, .97], p: [.04, .17, .96, .97] },
  { t: 11.98, c: 'plat', az: -90, el: 89.5, a: [.03, .15, .97, .97], p: [.04, .17, .96, .97] },
  { t: 12.6, c: [-760, 0, 380], az: -80, el: 14, w: 3000, h: 1900, a: L0, p: [.02, .06, .98, .9], m: { c: [-320, 0, 720], w: 1750, h: 2400 } },
  { t: 12.95, c: 'mot', az: -90, el: 3, a: [.06, .08, .94, .86], p: [.08, .1, .92, .82] },
  { t: 14, c: 'mot', az: -90, el: 3, a: [.06, .08, .94, .86], p: [.08, .1, .92, .82] },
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
// the parts anyone can change: [body name, unit name or 0, how far it comes off, in the exploded frame (or in its own link's when the 4th value is set)]
const ECHANGE = [
  [/^(lidar|embase_lidar|vis_lidar)$/, 0, [0, 0, 150]], [/^(roue|essieu_roue|palier_roue)$/, /avant_droite/, [0, -170, 0]], [/^arret_urgence$/, 0, [0, 0, 110]],
  [/^(tiroir_gemini|camera_scene)$/, 0, [110, 0, -110]], [/^(tiroir_camera|camera_prise)$/, 0, [50, 0, -110]], [/^gant_/, 0, [-90, 0, 0], 1],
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

/* ---------- renderer and light ---------- */
const toile = $('#nano'), rendu = new T.WebGLRenderer({ canvas: toile, antialias: true, alpha: true, powerPreference: 'high-performance' })
rendu.shadowMap.enabled = true; rendu.shadowMap.type = T.BasicShadowMap; rendu.toneMapping = T.NeutralToneMapping; rendu.setClearColor(0, 0); rendu.localClippingEnabled = true
// soft shadow: 14 taps on a disc turned per pixel, wider as the caster gets further
T.ShaderChunk.shadowmap_pars_fragment = T.ShaderChunk.shadowmap_pars_fragment.replace(/float depth = textureLod\( shadowMap, shadowCoord\.xy, 0\.0 \)\.r;[\s\S]*?#endif/, `
  float a0 = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2831853, bl = 0., nb = 0.;
  for (int i = 0; i < 8; i++) { float r = sqrt((float(i) + .5) / 8.), th = float(i) * 2.3999632 + a0; float d = textureLod(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r * shadowRadius * 1.4 / shadowMapSize, 0.).r; if (d < shadowCoord.z) { bl += d; nb += 1.; } }
  if (nb > 0.) { float pen = clamp((shadowCoord.z - bl / nb) * 26., .06, 1.) * shadowRadius; shadow = 0.;
    for (int i = 0; i < 18; i++) { float r = sqrt((float(i) + .5) / 18.), th = float(i) * 2.3999632 + a0; shadow += step(shadowCoord.z, textureLod(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r * pen / shadowMapSize, 0.).r); } shadow /= 18.; }`)
const scene = new T.Scene(), cam = new T.PerspectiveCamera(20, 1, 100, 60000), monde = new T.Group(); cam.up.set(0, 0, 1); scene.add(monde)
const cle = new T.DirectionalLight('#fff', 2.3), contre = new T.DirectionalLight('#fff', .9), ciel = new T.HemisphereLight('#fff', '#dfe3ea', .55); scene.add(cle, cle.target, contre, contre.target, ciel); ciel.position.set(0, 0, 1)
cle.castShadow = true; cle.shadow.mapSize.set(petit ? 2048 : 4096, petit ? 2048 : 4096); cle.shadow.radius = petit ? 16 : 34; cle.shadow.bias = -.0004; cle.shadow.normalBias = 1.6; Object.assign(cle.shadow.camera, { left: -1700, right: 1700, top: 1700, bottom: -1700, near: 200, far: 8200 })
{ // studio: big soft boxes around a grey room
  const s = new T.Scene(), box = (w, h, x, y, z, i) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(i, i, i), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m) }
  s.add(new T.Mesh(new T.SphereGeometry(50, 24, 12), new T.MeshBasicMaterial({ color: new T.Color(.42, .43, .45), side: T.BackSide })))
  box(16, 16, 0, 0, 20, 5); box(6, 22, -20, -8, 6, 5.5); box(3, 20, 20, -6, 5, 7); box(20, 4, 0, 22, 8, 3); box(30, 30, 0, 0, -20, .5)
  const p = new T.PMREMGenerator(rendu); scene.environment = p.fromScene(s, .035).texture; p.dispose()
}
const uni = { uE: { value: 0 }, uB: { value: 0 }, uV: { value: -60 } }
const mat = (o, ao = 1) => { const m = new T.MeshStandardMaterial(o); m.onBeforeCompile = s => { Object.assign(s.uniforms, uni); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 lum; varying vec2 vLum;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLum = lum;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vLum; uniform float uE, uB;').replace('#include <aomap_fragment>', `
  float lu = mix(vLum.y, vLum.x, uE); lu = mix(1., lu, ${ao.toFixed(2)}); reflectedLight.indirectDiffuse *= lu * mix(vec3(1.), vec3(.86, .93, 1.12), uB * (1. - lu)); reflectedLight.indirectSpecular *= lu * lu; reflectedLight.directDiffuse *= mix(.55, 1., lu); reflectedLight.directSpecular *= lu;`) }; return m }
// the glass state: under the height uV the shells are not drawn, only their outline is, in a second pass. The wires light up
const ZV = ['#include <project_vertex>', '#include <project_vertex>\nvZ = (modelMatrix * batchingMatrix * vec4(transformed, 1.)).z;']
const coupee = m => { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vZ;\nvoid main() {').replace(...ZV); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float vZ;\nvoid main() {\nif (vZ < uV) discard;').replace('uniform float uE,', 'uniform float uV, uE,').replace('#include <opaque_fragment>', 'if (uV > -50.) outgoingLight += vec3(1., .42, .16) * exp(-(vZ - uV) / 7.) * 1.6;\n#include <opaque_fragment>') }; return m }
const vive = m => { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vZ; uniform float uV;\nvoid main() {').replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed += objectNormal * 1.3 * step((batchingMatrix * vec4(position, 1.)).z, uV);').replace(...ZV); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float vZ;\nvoid main() {').replace('uniform float uE,', 'uniform float uV, uE,').replace('#include <opaque_fragment>', 'float vif = smoothstep(uV + 2., uV - 60., vZ); outgoingLight = mix(outgoingLight, diffuseColor.rgb * (.75 + .5 * max(dot(normal, normalize(vViewPosition)), 0.)), vif * .8);\n#include <opaque_fragment>') }; return m }
const MATS = [coupee(mat({ roughness: .46 })), coupee(mat({ roughness: .38 })), coupee(mat({ roughness: .42, metalness: .92 })), vive(mat({ roughness: .5 }, .7))]
const VERRE = new T.MeshBasicMaterial({ color: '#eaf0ff', transparent: true, depthWrite: false }); VERRE.onBeforeCompile = s => { s.uniforms.uV = uni.uV; s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vZ; varying vec3 vN, vP;\nvoid main() {').replace('#include <project_vertex>', ZV[1] + '\nvN = normalMatrix * mat3(batchingMatrix) * normal; vP = -mvPosition.xyz;'); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float vZ; varying vec3 vN, vP; uniform float uV;\nvoid main() {\nif (vZ > uV) discard;').replace('#include <opaque_fragment>', 'float bord = 1. - abs(dot(normalize(vN), normalize(vP))); diffuseColor.a = .022 + .34 * pow(bord, 2.6);\n#include <opaque_fragment>') }

/* ---------- floor: the key light's shadow, plus a soft contact shadow seen from below ---------- */
const sol = new T.Mesh(new T.PlaneGeometry(30000, 30000), new T.ShadowMaterial({ opacity: .16 })); sol.receiveShadow = true; scene.add(sol)
const sombre = new T.Color(), contact = (() => {
  const N = petit ? 256 : 512, R = 3400, o = { type: T.HalfFloatType }, a = new T.WebGLRenderTarget(N, N, o), b = new T.WebGLRenderTarget(N, N, o), c = new T.OrthographicCamera(-R / 2, R / 2, R / 2, -R / 2, 0, 700)
  const prof = new T.MeshDepthMaterial({ side: T.DoubleSide }); prof.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace(/gl_FragColor = vec4\( vec3\( 1\.0 - fragCoordZ \), opacity \);/, 'gl_FragColor = vec4(vec3(0.), pow(1. - fragCoordZ, 5.));') }; prof.depthTest = prof.depthWrite = false; prof.transparent = true
  const flou = new T.ShaderMaterial({ uniforms: { m: { value: null }, d: { value: new T.Vector2() } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 u;uniform sampler2D m;uniform vec2 d;void main(){float s=0.,w=0.;for(int i=-8;i<=8;i++){float g=exp(-float(i*i)/28.);s+=texture2D(m,u+d*float(i)).a*g;w+=g;}gl_FragColor=vec4(0.,0.,0.,s/w);}', depthTest: false, depthWrite: false, blending: T.NoBlending })
  // the same view, with every point slid along the light: the cast shadow. Higher points give less, and the blur does the rest
  const ombre = new T.MeshDepthMaterial({ side: T.DoubleSide, transparent: true, depthTest: false, depthWrite: false, blending: T.CustomBlending, blendEquation: T.MaxEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor }); ombre.onBeforeCompile = s => { s.uniforms.pente = { value: new T.Vector2(-1500 / 3900, 2600 / 3900) }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec2 pente; varying float haut;').replace('#include <project_vertex>', '#include <project_vertex>\nhaut = -mvPosition.z; gl_Position = projectionMatrix * vec4(mvPosition.xy + pente * haut, mvPosition.z, 1.);'); s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying float haut;\nvoid main() {').replace(/gl_FragColor = vec4\( vec3\( 1\.0 - fragCoordZ \), opacity \);/, 'gl_FragColor = vec4(0., 0., 0., haut < 0. ? 0. : mix(1., .42, clamp(haut / 1300., 0., 1.)));') }
  const RO = 4600, a2 = new T.WebGLRenderTarget(N, N, o), b2 = new T.WebGLRenderTarget(N, N, o), c2 = new T.OrthographicCamera(-RO / 2, RO / 2, RO / 2, -RO / 2, 0, 1700)
  const plein = new T.Mesh(new T.PlaneGeometry(2, 2), flou), sc = new T.Scene(), cc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); plein.frustumCulled = false; sc.add(plein)
  const nappe = new T.Mesh(new T.PlaneGeometry(R, R), new T.MeshBasicMaterial({ map: a.texture, transparent: true, depthWrite: false, opacity: .5 })); nappe.renderOrder = 1; scene.add(nappe)
  const douce = new T.Mesh(new T.PlaneGeometry(RO, RO), new T.MeshBasicMaterial({ map: a2.texture, transparent: true, depthWrite: false })); scene.add(douce); for (const m of [nappe, douce]) { m.scale.x = -1; m.material.side = T.DoubleSide }
  const tire = (mat, ca, A, B, x, y, pas) => {
    ca.position.set(x, y, 0); ca.up.set(0, 1, 0); ca.lookAt(x, y, 100); ca.updateMatrixWorld(); scene.overrideMaterial = mat; rendu.setRenderTarget(A); rendu.clear(); rendu.render(scene, ca); scene.overrideMaterial = null
    for (const r of pas) for (const [de, vers, dx, dy] of [[A, B, 1, 0], [B, A, 0, 1]]) { flou.uniforms.m.value = de.texture; flou.uniforms.d.value.set(dx * r / N, dy * r / N); rendu.setRenderTarget(vers); rendu.render(sc, cc) }
  }
  return { voir(x, y, force, portee, teinte) {
    nappe.position.set(x, y, 1); nappe.material.opacity = force; douce.position.set(x, y + 260, .5); douce.material.opacity = portee; douce.material.color.copy(teinte); const v = sol.visible, sh = rendu.shadowMap.autoUpdate, ka = N / 512; sol.visible = nappe.visible = douce.visible = rendu.shadowMap.autoUpdate = false
    if (force > .004) tire(prof, c, a, b, x, y, [1.4 * ka, 1.5 * ka]); if (portee > .004) tire(ombre, c2, a2, b2, x, y + 260, [1 * ka, 2.1 * ka, 3.6 * ka])
    rendu.setRenderTarget(null); rendu.shadowMap.autoUpdate = sh; sol.visible = v; nappe.visible = force > .004; douce.visible = portee > .004
  } }
})()

/* ---------- the word: n, a, n drawn with the ring's own radii; the robot is the o ---------- */
const RG = { cz: 462, R: 309, r: 213 }, EP = RG.R - RG.r, ESP = 104, LN = 540
const lettres = new T.Group(); monde.add(lettres)
const matL = new T.MeshStandardMaterial({ color: '#f3f2ef', roughness: .5, clippingPlanes: [new T.Plane(new V3(0, 0, 1), 0)], clipShadows: true })      // cut at the floor: a letter can come up through it
const extr = s => { const g = new T.ExtrudeGeometry(s, { depth: 88, bevelEnabled: true, bevelThickness: 12, bevelSize: 10, bevelOffset: -10, bevelSegments: 5, curveSegments: 72 }); g.translate(0, 0, -44); g.rotateX(Math.PI / 2); return g }
function dessine() {
  const H = 2 * RG.R, n = new T.Shape(), Ro = LN / 2, Ri = Ro - EP, h = H - Ro
  n.moveTo(0, 0); n.lineTo(EP, 0); n.lineTo(EP, h); n.absarc(Ro, h, Ri, Math.PI, 0, true); n.lineTo(LN - EP, 0); n.lineTo(LN, 0); n.lineTo(LN, h); n.absarc(Ro, h, Ro, 0, Math.PI - Math.acos((Ro - EP) / Ro), false); n.lineTo(EP, H); n.lineTo(0, H); n.lineTo(0, 0)
  const a = new T.Shape(), R = RG.R, an = Math.acos((R - EP) / R); a.moveTo(2 * R, 0); a.lineTo(2 * R, 2 * R); a.lineTo(2 * R - EP, 2 * R); a.absarc(R, R, R, an, 2 * Math.PI - an, false); a.lineTo(2 * R - EP, 0); a.lineTo(2 * R, 0); const trou = new T.Path(); trou.absarc(R, R, RG.r, 0, Math.PI * 2, true); a.holes.push(trou)
  const gn = extr(n), ga = extr(a); return ['n', 'a', 'n'].map(k => { const m = new T.Mesh(k === 'n' ? gn : ga, matL); m.castShadow = m.receiveShadow = true; m.userData.l = k === 'n' ? LN : 2 * RG.R; lettres.add(m); return m })
}
const LET = dessine(); let MOT = { c: [0, 0, 0], w: 1, h: 1 }
function compose(portrait) {
  const bas = RG.cz - RG.R, w = LET.map(m => m.userData.l), go = -RG.R
  if (portrait) { const x3 = go - ESP - w[2], pas = 2 * RG.R + 190, x1 = x3; LET[2].position.set(x3, 0, bas); LET[0].position.set(x1, 0, bas + pas); LET[1].position.set(x1 + w[0] + ESP, 0, bas + pas); MOT = { c: [(x3 + RG.R) / 2, 0, (bas + pas + 2 * RG.R) / 2], w: RG.R - x3, h: bas + pas + 2 * RG.R } }
  else { let x = go; for (const i of [2, 1, 0]) { x -= ESP + w[i]; LET[i].position.set(x, 0, bas) } MOT = { c: [(x + RG.R) / 2, 0, 400], w: RG.R - x, h: 800 } }
  for (const m of LET) m.userData.z = m.position.z
}

/* ---------- props: an orange and a stand one metre high, that comes up out of the floor ---------- */
const ecorce = (() => {      // peel, stem and navel, so that one can see it roll
  const c = (l, h) => Object.assign(document.createElement('canvas'), { width: l, height: h }), a = c(1024, 512), b = c(1024, 512), x = a.getContext('2d'), y = b.getContext('2d'); let g = 7; const al = () => (g = g * 16807 % 2147483647) / 2147483647
  x.fillStyle = '#ff6a13'; x.fillRect(0, 0, 1024, 512); y.fillStyle = '#808080'; y.fillRect(0, 0, 1024, 512)
  for (let i = 0; i < 2600; i++) { const v = Math.acos(1 - 2 * al()) / Math.PI * 512, e = 1 / Math.max(.12, Math.sin(v / 512 * Math.PI)), u = al() * 1024, r = 2.2 + al() * 2.4; x.fillStyle = al() < .5 ? '#f25d0826' : '#ff842e30'; x.beginPath(); x.ellipse(u, v, r * 2.4 * e, r * 2.4, 0, 0, 7); x.fill(); y.fillStyle = '#5c5c5c'; y.beginPath(); y.ellipse(u, v, r * e, r, 0, 0, 7); y.fill() }
  x.fillStyle = '#d9540a'; x.fillRect(0, 26, 1024, 10); x.fillStyle = '#4c7a34'; for (let u = 0; u < 1024; u++) x.fillRect(u, 0, 1, 17 + 8 * Math.sin(u / 1024 * Math.PI * 10)); x.fillStyle = '#8c5a2b'; x.fillRect(0, 0, 1024, 9); x.fillStyle = '#c94f0a'; x.fillRect(0, 498, 1024, 14)
  const map = new T.CanvasTexture(a), bump = new T.CanvasTexture(b); map.colorSpace = T.SRGBColorSpace; map.anisotropy = bump.anisotropy = 8; return { map, bumpMap: bump, bumpScale: .6, roughness: .5 }
})()
const orange = new T.Mesh(new T.SphereGeometry(33, 56, 36).rotateX(Math.PI / 2), new T.MeshStandardMaterial(ecorce)); orange.castShadow = orange.receiveShadow = true; monde.add(orange)
const colonne = new T.Mesh(new T.BoxGeometry(150, 150, 1800).translate(0, 0, -900), new T.MeshStandardMaterial({ color: '#f3f2ef', roughness: .5, clippingPlanes: [new T.Plane(new V3(0, 0, 1), 0)], clipShadows: true })); colonne.castShadow = colonne.receiveShadow = true; monde.add(colonne)

// it comes in like a real one: it drops from above the frame between two texts, bounces, then rolls and slows down. Real time, unrolled by the scroll
const ELAN = (() => {
  const pas = 1 / 240, l = []; let z = 1300, vz = 0, d = 0, v = 1, sol = false; for (let n = 0; n < 900 && v > 0; n++) { l.push([d, z]); d += v * pas; if (sol) v -= .62 * pas; else { vz -= 9810 * pas; z += vz * pas; if (z < 33) { z = 33; vz *= -.56; v *= .93; if (vz < 260) { sol = true; vz = 0 } } } }
  return u => { const x = clamp(u, 0, 1) * (l.length - 1), i = Math.min(Math.floor(x), l.length - 2), f = x - i; return [1 - lerp(l[i][0], l[i + 1][0], f) / d, lerp(l[i][1], l[i + 1][1], f)] }
})()
const ARRIVEE = { de: 1.86, a: 2.4, loin: 880, x: -.18, y: -.984, posee: new Q4().setFromEuler(new T.Euler(.75, .35, 0)) }

/* ---------- what the three sensors see ---------- */
const degrade = (g, f) => { const p = g.attributes.position, c = new Float32Array(p.count * 4).fill(1); for (let i = 0; i < p.count; i++) c[i * 4 + 3] = f(p.getX(i), p.getY(i), p.getZ(i)); g.setAttribute('color', new T.BufferAttribute(c, 4)); return g }
const verre = () => new T.MeshBasicMaterial({ color: '#fff', vertexColors: true, transparent: true, side: T.DoubleSide, depthWrite: false }), pose3 = (g) => { const m = new T.Mesh(g, verre()); m.renderOrder = 3; monde.add(m); return m }
const champ = (l, a, b) => { const g = new T.CylinderGeometry(1, 0, l, 4, 12, true).rotateY(Math.PI / 4).translate(0, l / 2, 0); g.scale(Math.tan(a / 2 * rad) * l * Math.SQRT2, 1, Math.tan(b / 2 * rad) * l * Math.SQRT2); return pose3(degrade(g, (x, y) => .55 * (1 - y / l) ** 1.3)) }
const VUES = [champ(820, 58, 86), champ(420, 52, 52), pose3(degrade(new T.CylinderGeometry(0, 1000, .01, 96, 14, true).rotateX(Math.PI / 2), (x, y) => .5 * Math.max(0, 1 - Math.hypot(x, y) / 1000) ** 1.2))]
for (const m of VUES) m.layers.set(1); cam.layers.enable(1)      // light only: kept out of the floor-shadow passes

/* ---------- loading: bytes drive the ring that stands in for the o ---------- */
let bouchee = performance.now(); const souffle = async force => { if (force || performance.now() - bouchee > 9) { await new Promise(r => setTimeout(r)); bouchee = performance.now() } }      // work in small bites, so that the loader keeps moving
async function lire(u, suivi) { const r = await fetch(u); if (!r.ok) throw Error(u); const n = [], l = r.body.getReader(); let c = 0; for (;;) { const { done, value } = await l.read(); if (done) break; n.push(value); c += value.length; suivi?.(c) } return new Blob(n) }
const D = await (await fetch('nano.json')).json(); await T.MeshoptDecoder.ready
const brut = await lire('nano.bin', c => chargement.va(.06 + .64 * Math.min(1, c / D.octets)))
const buf = new Uint8Array(await new Response(brut.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
const vb = new Uint8Array(D.nv * 12), ib = new Uint8Array(D.ni * 4); T.MeshoptDecoder.decodeVertexBuffer(vb, D.nv, 12, buf.subarray(0, D.ev)); T.MeshoptDecoder.decodeIndexBuffer(ib, D.ni, 4, buf.subarray(D.ev, D.ev + D.ei))

/* ---------- links: the robot folds with its real joints ---------- */
const m43 = a => { const m = new M4(), e = m.elements; for (let c = 0; c < 4; c++) for (let r = 0; r < 3; r++) e[c * 4 + r] = a[c * 3 + r]; e[15] = 1; return m }
const LI = D.liens.map(l => ({ ...l, A: l.A && m43(l.A), B: l.B && m43(l.B), W: new M4() })), rz = new M4()
const nomL = Object.fromEntries(LI.map((l, i) => [l.n, i]))
function pose(q, out) { LI.forEach((l, i) => { const W = out ? out[i] : l.W; if (l.p < 0) { W.identity(); return } rz.makeRotationZ((q[l.j] || 0) * l.r * rad); W.copy(out ? out[l.p] : LI[l.p].W).multiply(l.A).multiply(rz).multiply(l.B) }); return out }
const REPOS = { j1: 0, j2: 0, j3: 60, j4: -120, j5: 0, j6: 0, j7: 26 }, neuves = () => LI.map(() => new M4()), W0 = pose(REPOS, neuves()), WE = pose({ ...REPOS, j3: 24, j4: -46 }, neuves())      // at rest, and stretched for the exploded view

/* ---------- bodies: one batch per material, one matrix per body ---------- */
const C = D.corps.map(b => { const g = D.geo[b.g], loc = m43(b.M), mir = loc.determinant() < 0; if (mir) loc.multiply(new M4().makeScale(1, -1, 1)); const c = new V3(...g.c); if (mir) c.y *= -1; return { ...b, mat: b.c === '#ff5a1f' ? 3 : b.mat, geo: g, mir, loc, c, R: m43([...[0, 1, 2].map(k => [0, 3, 6].map(r => g.R[r + k] * (mir && r === 3 ? -1 : 1) * (mir && k === 1 ? -1 : 1))).flat(), 0, 0, 0]), e: g.e, off: new V3(), fil: b.f.startsWith('cables_') } })
{ // geometry
  const uv = new Uint16Array(vb.buffer), i8 = new Int8Array(vb.buffer), u32 = new Uint32Array(ib.buffer); let a = 0, i = 0; for (const g of D.geo) { g.v0 = a; g.i0 = i; a += g.nv; i += g.ni }
  const cles = new Map(), MB = MATS.map(() => ({ nv: 0, ni: 0, n: 0, l: [] }))
  for (const b of C) { const k = b.g + (b.mir ? 'm' : '') + '/' + b.mat, B = MB[b.mat]; B.n++; if (!cles.has(k)) { cles.set(k, null); B.nv += b.geo.nv; B.ni += b.geo.ni; B.l.push([k, b]) } }
  let faits = 0; for (const [m, B] of MB.entries()) {
    const L = B.lot = new T.BatchedMesh(B.n, B.nv, B.ni, MATS[m]); L.castShadow = L.receiveShadow = true; L.frustumCulled = false; L.sortObjects = false; L.perObjectFrustumCulled = false; monde.add(L)
    for (const [k, b] of B.l) {
      await souffle(); chargement.va(.72 + .14 * faits++ / cles.size)
      const g = b.geo, s = b.mir ? -1 : 1, p = new Float32Array(g.nv * 3), n = new Int8Array(g.nv * 4), l = new Uint8Array(g.nv * 2), ix = u32.slice(g.i0, g.i0 + g.ni)
      for (let i = 0; i < g.nv; i++) { const o = g.v0 + i; for (let c = 0; c < 3; c++) { const q = c === 1 ? s : 1; p[i * 3 + c] = q * (g.o[c] + uv[o * 6 + c] / 65535 * g.s); n[i * 4 + c] = q * i8[o * 12 + 8 + c] } l[i * 2] = vb[o * 12 + 6]; l[i * 2 + 1] = vb[o * 12 + 7] }
      if (b.mir) for (let i = 0; i < ix.length; i += 3) { const x = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = x }
      const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(p, 3)); G.setAttribute('normal', new T.BufferAttribute(n, 4, true)); G.setAttribute('lum', new T.BufferAttribute(l, 2, true)); G.setIndex(new T.BufferAttribute(ix, 1)); cles.set(k, L.addGeometry(G))
    }
  }
  const col = new T.Color(); for (const b of C) { b.lot = MB[b.mat].lot; b.id = b.lot.addInstance(cles.get(b.g + (b.mir ? 'm' : '') + '/' + b.mat)); b.lot.setColorAt(b.id, col.set(b.c0 = D.corps[C.indexOf(b)].c)) }
}

// the height shown on screen is read on the shells: for each one, its outermost points in 160 directions
const CRETE = C.filter(b => /^s[23]_\d$/.test(b.f)); for (const b of CRETE) {
  const uv = new Uint16Array(vb.buffer), g = b.geo, s = new Set(), v = [], sy = b.mir ? -1 : 1; for (let i = 0; i < g.nv; i++) { const o = (g.v0 + i) * 6; v.push([g.o[0] + uv[o] / 65535 * g.s, sy * (g.o[1] + uv[o + 1] / 65535 * g.s), g.o[2] + uv[o + 2] / 65535 * g.s]) }
  for (let k = 0; k < 160; k++) { const z = 1 - (k + .5) / 80, r = Math.sqrt(1 - z * z), a = k * 2.3999632, x = Math.cos(a) * r, y = Math.sin(a) * r; let m = -1e9, n = 0; for (let i = 0; i < v.length; i++) { const d = v[i][0] * x + v[i][1] * y + v[i][2] * z; if (d > m) { m = d; n = i } } s.add(n) } b.crete = [...s].map(i => v[i])
}

/* ---------- the charging station (source/station.py): it stays where Nano parks, 1900 mm from the start ---------- */
const gare = new T.Group(), ONDES = []; gare.position.x = 1900; gare.visible = false; monde.add(gare)
{
  const o = await (await fetch('station.bin')).arrayBuffer(), n = new Uint32Array(o, 0, 1)[0], z = 4 + n
  for (const p of JSON.parse(new TextDecoder().decode(new Uint8Array(o, 4, n)))) {
    const v = new Uint16Array(o, z + p.v, p.nv * 4), k = new Int8Array(o, z + p.k, p.nv * 4), xyz = new Float32Array(p.nv * 3); for (let i = 0; i < p.nv; i++) for (let c = 0; c < 3; c++) xyz[i * 3 + c] = p.o[c] + v[i * 4 + c] / 65535 * p.s
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(xyz, 3)); G.setAttribute('normal', new T.BufferAttribute(k, 4, true)); G.setIndex(new T.BufferAttribute(new Uint16Array(o, z + p.i, p.ni), 1))
    const bob = p.n === 'bobine_emettrice', m = new T.Mesh(G, new T.MeshStandardMaterial({ color: p.c, roughness: .55, transparent: true, emissive: bob ? '#ff5a1f' : '#000' })); m.castShadow = m.receiveShadow = !bob; if (bob) { m.position.z = 3.2; m.scale.z = .5; gare.bobine = m } gare.add(m)      // the windings are lifted flush with the top: they only show while they charge
  }
  const cordon = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([[-440, 190, 20], [-440, 215, 14], [-430, 250, 4], [-330, 420, 4], [200, 760, 4], [1300, 1500, 4], [3600, 3300, 4]].map(p => new V3(...p))), 90, 3.4, 10), new T.MeshStandardMaterial({ color: '#17181b', roughness: .5, transparent: true })); cordon.castShadow = true; gare.add(cordon)
  for (let i = 0; i < 4; i++) { const m = new T.Mesh(new T.RingGeometry(.93, 1, 96), new T.MeshBasicMaterial({ color: '#ff8a55', transparent: true, depthWrite: false, side: T.DoubleSide })); m.position.set(-60, 0, 12); m.renderOrder = 4; m.layers.set(1); gare.add(m); ONDES.push(m) }
}
// the battery's face and its pull strap: they follow the battery
const habit = new T.Group(); habit.matrixAutoUpdate = false; monde.add(habit)
{
  const c = document.createElement('canvas'); c.width = 808; c.height = 520; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.font = '600 150px Figtree, sans-serif'; x.letterSpacing = '-7px'; x.fillText('nano', 66, 200); x.font = '500 74px Figtree, sans-serif'; x.letterSpacing = '-1px'; x.fillText('12 V  30 Ah', 70, 420)
  const tx = new T.CanvasTexture(c); tx.colorSpace = T.SRGBColorSpace; tx.anisotropy = 8; const b = C.find(b => b.f === 'batterie'), face = new T.Mesh(new T.PlaneGeometry(101, 65), new T.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false }))
  face.matrixAutoUpdate = false; face.matrix.makeBasis(new V3(-1, 0, 0), new V3(0, 0, 1), new V3(0, 1, 0)).setPosition(b.c.x, b.c.y + 75.8, b.c.z)
  const tire = new T.Mesh(new T.CylinderGeometry(15, 15, 24, 40, 1, true, 0, Math.PI).rotateZ(Math.PI / 2), new T.MeshStandardMaterial({ color: '#ff5a1f', roughness: .7, side: T.DoubleSide, transparent: true })); tire.position.set(b.c.x - 20, b.c.y + 75.4, b.c.z + 9); tire.rotation.x = 0; tire.castShadow = true
  habit.add(face, tire); habit.b = b
}

/* ---------- where each body goes when the robot opens ---------- */
const centre = (b, W = WE) => b.c.clone().applyMatrix4(b.loc).applyMatrix4(W[b.l])
{
  const parF = {}; for (const b of C) (parF[b.f] ||= []).push(b); const tete = n => ({ J1: 'moteur_j1', J2: 'moteur_j2', J3: 'moteur_j3', J4: 'servo_st3200', J5: 'servo_j5', J6: 'servo_main' })[n] || n
  const Z = {}; let o = new V3(0, 0, 300), av = null; CHAINE.forEach((n, i) => { const c = centre(parF[tete(n)][0]); if (av) o = o.clone().add(c.clone().sub(av).normalize().multiplyScalar(ECART[i] * .74)); Z[n] = o; av = c })
  const inv = LI.map((_, i) => new Q4().setFromRotationMatrix(WE[i]).invert()); let g = { moteur_j1: 0, moteur_j2: 0, moteur_j3: 0 }
  for (const b of C) {
    const c = centre(b); b.C = c; let v = new V3()
    if (b.fil || /^bornes_j/.test(b.f)) v.copy(Z.J2)
    else if (b.f === 'servo_main') v.copy(Z[b.u === 'moteur_j6' ? 'J6' : 'paume']).add(new V3(0, 120, 0))
    else { const s = SUIT.find(r => r[0].test(b.f)); if (s) v.copy(Z[typeof s[1] === 'string' ? s[1] : s[1](b.f)]).add(new V3(...s[2])); else { b.bas = true; const r = BASE.find(r => r[0].test(b.f)) || [0, [0, 0, 115]]; v.set(...r[1]); if (r[2]) v.y += Math.sign(c.y) * r[2]; if (/^lest/.test(b.f)) v.z = (c.z - 40.5) * 6; if (Math.abs(c.x) > 203) v.x += Math.sign(c.x) * MODULE } }
    if (/^vis/.test(b.f) && !/socle|platine|lidar|hub|tiroir$/.test(b.f)) { const a = new V3(b.R.elements[0], b.R.elements[1], b.R.elements[2]).transformDirection(b.loc).transformDirection(WE[b.l]); if (Math.abs(a.y) > .7) v.y += Math.sign(c.y || -1) * 60; if (/^vis_s/.test(b.f)) v.y = Math.sign(c.y) * 150 }
    b.roule = /^roue_/.test(LI[b.l].n); b.monde = v.clone(); b.off = b.roule ? v : v.applyQuaternion(inv[b.l]); b.q = b.off.clone()
    if (b.f === 'roue') { b.rayon = new V3(b.c.x, 0, b.c.z - 48); if (b.rayon.length() > 12) b.rayon.setLength(34); else b.rayon = null }      // the rollers open like a flower
    const ch = ECHANGE.find(r => r[0].test(b.f) && (!r[1] || r[1].test(b.u + LI[b.l].n))); if (ch) { b.ech = new V3(...ch[2]); if (!ch[3] && !b.roule) b.ech.applyQuaternion(inv[b.l]) }
  }
  const zm = Math.max(...C.map(b => b.C.z)); for (const b of C) { b.dE = b.fil ? .1 : 1 - b.C.z / zm; b.dR = b.C.z / zm; b.h = (Math.sin(b.g * 91.7 + b.C.x) * 43758.5) % 1; b.h -= Math.floor(b.h); b.coque = /^s\d_\d$/.test(b.f) }
}

/* ---------- where each body lies when everything is flat ---------- */
let feuille = -1, PL
function aplat(i) {
  if (feuille === i) return; feuille = i; PL = D.plat[i]; const F = D.faisceau, m = new M4(), K = new M4(), cx = (F.lo[0] + F.hi[0]) / 2, cz = (F.lo[2] + F.hi[2]) / 2, t = PL.s[2]
  const SF = new M4().makeTranslation(PL.s[0], PL.s[1], F.hi[1] + 3).multiply(new M4().makeRotationZ(t ? Math.PI / 2 : 0)).multiply(new M4().makeRotationX(-Math.PI / 2)).multiply(new M4().makeTranslation(-cx, 0, -cz))
  C.forEach((b, n) => {
    b.kp ||= new V3(); b.kq ||= new Q4(); const p = PL.p[n], s = new V3()
    if (b.fil) { K.copy(SF).multiply(W0[b.l]).multiply(b.loc).decompose(b.kp, b.kq, s); b.dK = .5 + PL.s[0] / PL.w; return }
    const r = new M4().makeRotationZ(p[2] ? Math.PI / 2 : 0).multiply(new M4().copy(b.R).transpose()); K.makeTranslation(p[0], p[1], b.e[2] / 2 + .5).multiply(r).multiply(m.makeTranslation(-b.c.x, -b.c.y, -b.c.z)); K.decompose(b.kp, b.kq, s); b.px = p[0]; b.py = p[1]; b.pt = p[2]; b.dK = clamp(.5 + p[0] / PL.w, 0, 1)
  })
}

/* ---------- the subject of each chapter keeps its colours, the rest goes blue ---------- */
const SUJET = { 5: b => !!b.ech, 6: b => /^(batterie|sangles)$/.test(b.f), 7: b => (LI[b.l].p < 0 || /^tour/.test(LI[b.l].j)) && !b.fil && !/_j1$|^s1_|^vis_s1/.test(b.f), 8: b => /^(camera_|lidar$)/.test(b.f) }, BLEU = new T.Color('#2f69ff'), coul = new T.Color()
for (const b of C) b.suj = Object.fromEntries(Object.entries(SUJET).map(([k, f]) => [k, f(b)]))
let teinte = ''
function teinter(t) { const [i, g] = P.foyer(t), k = i + ':' + g.toFixed(3); if (k === teinte) return; teinte = k; for (const b of C) b.lot.setColorAt(b.id, coul.set(b.c0).lerp(BLEU, i && !b.suj[i] ? g * .9 : 0)) }

/* ---------- one frame ---------- */
const m1 = new M4(), m2 = new M4(), p1 = new V3(), q1 = new Q4(), s1 = new V3(1, 1, 1), v1 = new V3(), base = new M4(), basq = new Q4(), axeZ = new V3(0, 0, 1), roues = [1, 1, -1, -1], GL = [-1, 1, 1, -1]
const LOCG = new V3(-166.7, 0, 5.4), etat = {}; let survol = null, hauteur = 0
const J1c = new V3()
const LEVE = 330, sortBatterie = u => { v1.y += 330 * u; v1.z += 5 * sm(0, .1, u) + 70 * sm(.55, 1, u) }      // over the lip of its cradle, then straight out
function figure(t) {
  const q = {}; for (const k of ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7']) q[k] = P[k](t)
  const x = P.x(t), y = P.y(t), cap = P.cap(t), av = x / 48 / rad, cote = y / 48 / rad, tour = cap * 324 / 48
  ;['avant_gauche', 'arriere_gauche', 'avant_droite', 'arriere_droite'].forEach((n, i) => { q['tour_' + n] = roues[i] * av + roues[i] * GL[i] * cote + -tour })
  pose(q); base.compose(p1.set(x, y, 0), basq.setFromAxisAngle(axeZ, cap * rad), s1); Object.assign(etat, { x, y, cap })
  const e = P.e(t), k = P.k(t), so = P.soc(t), ch = P.change(t), sa = P.sangle(t), ba = P.bat(t), sortie = t > 11.7, ouvre = .55 * (1 - INTRO.pieces); uni.uE.value = Math.max(e, k, so); uni.uB.value = P.bleu(t); uni.uV.value = P.verre(t)
  teinter(t); if (e === 0 && k === 0) { hauteur = 0; for (const b of CRETE) { m1.copy(base).multiply(LI[b.l].W).multiply(b.loc); const [, , a, , , , c, , , , d, , , , f] = m1.elements; for (const [x, y, z] of b.crete) hauteur = Math.max(hauteur, a * x + c * y + d * z + f) } }
  for (const b of C) {
    const L = LI[b.l].W, de = b.dE * .45, part = b.bas ? Math.max(e, so) : e, ee = part <= 0 ? 0 : part >= 1 ? 1 : sm(de, de + .55, part); v1.copy(b.off).multiplyScalar(ee); if (b.ech && ch) v1.addScaledVector(b.ech, ch); if (ba && b.f === 'batterie') sortBatterie(ba); if (sa && b.f === 'sangles') v1.z += 95 * sa; if (ouvre && !b.coque) v1.addScaledVector(b.off, ouvre * (.5 + b.h * .5))
    if (b.roule) v1.applyQuaternion(q1.setFromRotationMatrix(L).invert())      // a wheel leaves along its axle, whatever its spin
    if (b.rayon && ee) v1.addScaledVector(b.rayon, ee)
    m1.copy(base); if (so && !b.bas) m1.multiply(m2.makeTranslation(0, 0, LEVE * so)); m1.multiply(L).multiply(m2.makeTranslation(v1.x, v1.y, v1.z)).multiply(b.loc)
    if (k > 0) {
      const d = (sortie ? b.dR : b.dK) * .5 + b.h * .08, kk = k >= 1 ? 1 : sm(sortie ? .42 - d * .7 : d, sortie ? 1 - d * .7 : d + .42, k); m1.decompose(p1, q1, v1); p1.lerp(v1.set(b.kp.x + x, b.kp.y + y, b.kp.z), kk); p1.z += Math.sin(kk * Math.PI) * (sortie ? 120 : 60) * (.4 + b.h); q1.slerp(b.kq, kk)
      if (survol === b) p1.z += 60 * survolE; m1.compose(p1, q1, s1)
    }
    b.lot.setMatrixAt(b.id, m1); b.M4 = (b.M4 || new M4()).copy(m1)
  }
  const ga = P.gare(t), on = P.onde(t), hb = sm(6.02, 6.18, t) * (1 - sm(7.8, 8.05, t)); gare.visible = ga > 0; for (const m of gare.children) m.material.opacity = ga; gare.bobine.material.opacity = on; gare.bobine.material.emissiveIntensity = 1.4 * on; gare.bobine.visible = on > 0
  ONDES.forEach((m, i) => { const u = (((t - 10.6) * 5 + i / 4) % 1 + 1) % 1; m.visible = on > 0; m.scale.setScalar(70 + 460 * u); m.material.opacity = on * .75 * (1 - u) ** 1.5 * Math.min(1, u * 8) })
  habit.visible = hb > 0; if (hb) { habit.matrix.copy(habit.b.M4); for (const m of habit.children) m.material.opacity = hb }
  // the orange: on the floor, in the hand, then on the stand
  const main = m1.copy(base).multiply(LI[nomL.paume].W), pris = t > 2.75 && t < 3.9, st = P.socle(t); orange.visible = t > ARRIVEE.de && t < 4.2; orange.scale.setScalar(1 - sm(4.06, 4.18, t) * .999)
  if (t <= 2.75) { const [r, z] = ELAN((t - ARRIVEE.de) / (ARRIVEE.a - ARRIVEE.de)), d = r * (portrait ? 400 : ARRIVEE.loin); orange.position.set(1900 - 261 + ARRIVEE.x * d, -600 + ARRIVEE.y * d, z); orange.quaternion.setFromAxisAngle(p1.set(-ARRIVEE.y, ARRIVEE.x, 0), d / 33).multiply(ARRIVEE.posee) }
  else { if (pris) orange.position.copy(LOCG).applyMatrix4(main); else orange.position.set(1900 + POSE.x, 0, POSE.z * st + 33 * orange.scale.z); orange.quaternion.setFromRotationMatrix(pris ? main : mainA(3.9)).multiply(tenue()) }
  colonne.visible = st > .002; colonne.position.set(1900 + POSE.x, 0, POSE.z * st)
  const vu = P.vue(t); VUES.forEach(m => m.visible = vu > 0)
  if (vu > 0) { const O = (f, d, m) => { const b = C.find(b => b.f === f); m.position.copy(b.c).applyMatrix4(b.M4); v1.copy(d); if (f === 'camera_prise') v1.transformDirection(b.M4); m.quaternion.setFromUnitVectors(p1.set(0, 1, 0), v1.normalize()); m.scale.setScalar(vu); m.material.opacity = vu }; O('camera_scene', new V3(1, 0, -1), VUES[0]); O('camera_prise', new V3(-1, 0, 0), VUES[1]); const l = C.find(b => b.f === 'lidar'); VUES[2].position.copy(l.c).applyMatrix4(l.M4); VUES[2].scale.set(vu, vu, 1); VUES[2].material.opacity = vu }
  const lt = P.lettres(t); lettres.visible = lt > 0; lettres.position.x = t > 5 ? etat.x : 0
  LET.forEach((m, i) => { const u = t < 5 ? INTRO.lettres[i] : adouci(clamp(lt * 1.5 - (2 - i) * .25, 0, 1)); m.visible = u > 0; m.position.z = m.userData.z + (1 - u) * (portrait && i < 2 ? 1500 : -1.12 * (m.userData.z + 2 * RG.R)) })      // on a phone the top row comes from above: the robot stands under it
}
// once in the hand, it turns with the hand
const mainA = t => { const o = {}; for (const k of ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7']) o[k] = P[k](t); return pose(o, MAINS)[nomL.paume] }, MAINS = neuves(), prise = new Q4(); let pretes = false
const tenue = () => { if (!pretes) { pretes = true; prise.setFromRotationMatrix(mainA(2.75)).invert().multiply(ARRIVEE.posee) } return prise }
const POSE = { x: 480, z: 1800 }, adouci = u => u * u * u * (u * (u * 6 - 15) + 10)
// the opening, driven by the clock: the parts close in, the camera steps back, the letters come up. 1 means done
const INTRO = { s: 0, joue: false, camera: 1, pieces: 1, lettres: [1, 1, 1], texte: 1, ombre: 1 }
function ouverture(s) { const v = (a, d) => clamp((s - a) / d, 0, 1), sort = u => 1 - (1 - u) ** 4; INTRO.s = s; INTRO.pieces = sort(v(0, 1.5)); INTRO.ombre = adouci(v(.1, 1.2)); INTRO.camera = adouci(v(.35, 2.3)); INTRO.lettres = [0, 1, 2].map(i => sort(v(1.0 + (2 - i) * .16, 1.7))); INTRO.texte = adouci(v(2.3, 1)); INTRO.joue = s < 3.6 }

/* ---------- camera ---------- */
let W = 1, H = 1, portrait = false, orbite = { a: 0, e: 0, va: 0, ve: 0, ta: 0, te: 0 }
// what a key becomes on this screen: target, angles, log of mm per pixel, where the target sits on screen, field of view
let RAIL = []
function rail() {
  const j = C.find(b => b.f === 'moteur_j1'), lieu = { mot: MOT, plat: { c: [0, 0, 0], w: PL.w + 40, h: PL.h + 40 }, j1: { c: v1.copy(j.monde).add(j.C).add(p1.set(5, -430, 60)).toArray() } }
  const K = CAM.map(k => { k = { ...k, ...(lieu[k.c] || {}), ...(portrait && k.m || {}) }; const z = portrait ? k.p : k.a; return [...k.c, k.az, k.el, Math.log(Math.max(k.w / (z[2] - z[0]) / W, k.h / (z[3] - z[1]) / H)), (z[0] + z[2]) / 2, (z[1] + z[3]) / 2, k.f || 20] })
  RAIL = K[0].map((_, n) => courbe(CAM.map(k => k.t), K.map(k => k[n])))
}
function cadre(t) {
  let v = RAIL.map(f => f(t)); if (INTRO.camera < 1) { const d = [0, 0, RG.cz, -90, 0, Math.log(2 * RG.R / ANNEAU.d), ANNEAU.x / W, ANNEAU.y / H, 20]; v = v.map((x, i) => lerp(d[i], x, INTRO.camera)) }
  const f = P.suit(t), c = [v[0] + etat.x * f, v[1] + etat.y * f, v[2]], az = v[3] + orbite.a, el = clamp(v[4] + orbite.e, -2, 89.5), dist = Math.exp(v[5]) * H / 2 / Math.tan(v[8] * rad / 2), A = az * rad, E = el * rad
  cam.fov = v[8]; cam.aspect = W / H; cam.setViewOffset(W, H, W / 2 - v[6] * W, H / 2 - v[7] * H, W, H); cam.near = Math.max(50, dist - 5000); cam.far = dist + 9000
  cam.position.set(c[0] + Math.cos(A) * Math.cos(E) * dist, c[1] + Math.sin(A) * Math.cos(E) * dist, c[2] + Math.sin(E) * dist); cam.up.set(0, 0, 1); if (el > 80) cam.up.set(-Math.cos(A), -Math.sin(A), 0).lerp(axeZ, clamp((89 - el) / 9, 0, 1) * .5).normalize(); cam.lookAt(...c); cam.updateMatrixWorld(); cam.updateProjectionMatrix()
  const lx = t > 11 && t < 12.4 ? etat.x : c[0]; const bl = P.bleu(t)
  cle.target.position.set(lx, c[1] * .5, 500); cle.position.set(lx - 1500, -2600, 3900); contre.target.position.copy(cle.target.position); contre.position.set(lx + 2600, 2600, 1500); cle.target.updateMatrixWorld(); contre.target.updateMatrixWorld()
ciel.groundColor.set('#cfd5de').lerp(bleuC, bl); ciel.color.set('#ffffff').lerp(bleuP, bl * .4); ciel.intensity = lerp(.72, .75, bl); scene.environmentIntensity = lerp(.56, .5, bl); cle.intensity = lerp(1.75, 1.65, bl); contre.intensity = lerp(.55, .9, bl); cle.shadow.radius = (petit ? 14 : 30) * (t > 11 && t < 12.5 ? .4 : 1); sombre.set('#0a1430').lerp(bleuN, bl); sol.material.opacity = lerp(.13, .3, bl) * P.k(t); sol.visible = P.k(t) > 0; sol.material.color.copy(sombre)
  return { c, dist }
}
const bleuC = new T.Color('#1f5bff'), bleuP = new T.Color('#cfdcff'), bleuN = new T.Color('#001a66')

/* ---------- text, labels, blue disc ---------- */
const SEC = $$('main > section'), fond = $('#bleu'), racineS = document.documentElement, haut = $('#haut b'), trace = $('#trace')
const ETI = $$('.eti').map(el => ({ el, s: +el.closest('section').dataset.i, b: () => C.filter(b => new RegExp(el.dataset.p).test(b.f + '@' + b.u))[+el.dataset.n || 0], dx: +el.dataset.x, dy: +el.dataset.y, px: +(el.dataset.px ?? el.dataset.x / 2), py: +(el.dataset.py ?? el.dataset.y / 2), ligne: $('#fils').appendChild(document.createElementNS('http://www.w3.org/2000/svg', 'path')) }))
const proj = (v, o = {}) => { v1.copy(v).project(cam); o.x = (v1.x + 1) / 2 * W; o.y = (1 - v1.y) / 2 * H; return o }
function habille(t) {
  SEC.forEach((s, i) => { const x = s._t; if (!x) return; const a = +(s.dataset.a ?? .12), z = +(s.dataset.z ?? .86), o = (i ? 1 : INTRO.texte) * Math.min(sm(a, a + .14, t - i), 1 - sm(z, z + .12, t - i)); x.style.opacity = o; x.style.visibility = o > .01 ? 'visible' : 'hidden'; if (i) x.style.transform = `translate3d(0,${((a + z + .12) / 2 - (t - i)) * (x.classList.contains('large') ? 0 : 130)}px,0)` })
  const b = P.bleu(t); if (b <= 0) fond.style.visibility = 'hidden'; else { fond.style.visibility = 'visible'; const c = proj(p1.set(etat.x, etat.y, t > 8 ? RG.cz : 723)), R = Math.hypot(Math.max(c.x, W - c.x), Math.max(c.y, H - c.y)) + 20; fond.style.clipPath = b >= 1 ? 'none' : `circle(${b * R}px at ${c.x}px ${c.y}px)` }
  racineS.classList.toggle('nuit', P.encre(t) > .5); racineS.classList.toggle('fin', vise >= FIN); racineS.style.setProperty('--t', t / FIN * INTRO.texte); if (haut) haut.textContent = Math.round(Math.min(POSE.z, Math.max(0, t < 3.82 ? orange.position.z - 33 : POSE.z)) / 10)
  for (const l of ETI) { const u = t - l.s, o = Math.min(sm(.3, .42, u), 1 - sm(.78, .88, u)) * (Math.abs(orbite.a) > 50 ? 0 : 1); l.el.style.opacity = l.ligne.style.opacity = o; if (o <= 0) { l.el.style.visibility = 'hidden'; continue } l.el.style.visibility = 'visible'
    const b = l.corps ||= l.b(); if (!b) continue; const c = proj(p1.copy(b.c).applyMatrix4(b.M4)), w = l.el.offsetWidth, k = portrait ? clamp(W / 420, 1, 2) : Math.min(1, W / 1500), dx = (portrait ? l.px : l.dx) * k, dy = (portrait ? l.py : l.dy) * k, X = clamp(dx < 0 ? c.x + dx - w : dx > 0 ? c.x + dx : c.x - w / 2, 12, W - w - 12), Y = clamp(c.y + dy - 11, 44, H - 60), g = clamp(c.x, X, X + w), cote = g === X || g === X + w; l.el.style.transform = `translate(${X}px,${Y}px)`; l.ligne.setAttribute('d', `M${c.x} ${c.y}L${g} ${cote ? Y + 11 : dy < 0 ? Y + 23 : Y - 1}`) }
}

/* ---------- loop: the scroll sets a target, a spring takes the film there. Draws only when something moves ---------- */
let vise = 0, t = 0, vt = 0, sale = true, survolE = 0, avant = 0, lent = .012, finesse = Math.min(devicePixelRatio, 2), bouge = false
const lenis = new T.Lenis({ autoRaf: false, lerp: .095, smoothWheel: !doux }), RAIDE = petit ? 11 : 13
function lis() { const y = lenis.animatedScroll; let i = 0; for (; i < SEC.length - 1; i++) if (y + 1 < SEC[i + 1]._y) break; const s = SEC[i]; vise = Math.min(i + clamp((y - s._y) / s._h, 0, 1), FIN + .5); racineS.classList.toggle('fin', vise >= FIN) }
function taille() {
  W = innerWidth; H = toile.clientHeight || innerHeight; portrait = W / H < .9; rendu.setPixelRatio(finesse); rendu.setSize(W, H, false); compose(portrait); aplat(portrait ? 1 : 0); rail(); $('#fils').setAttribute('viewBox', `0 0 ${W} ${H}`)
  const a = $('#attente .bas').getBoundingClientRect(); ANNEAU = { x: a.x + a.width / 2, y: a.y + a.height / 2, d: a.width * 2 * RG.R / 640 }
  SEC.forEach((s, i) => { s._t = $('.txt', s); s._y = s.offsetTop; s._h = s.offsetHeight }); lenis.resize(); lis(); sale = true
}
let ANNEAU
function image(muet) {
  figure(t); const { c } = cadre(t), kk = P.k(t), ee = Math.max(P.e(t), P.soc(t)), bl = P.bleu(t), sol = (1 - ee * (1 - kk)) * INTRO.ombre * (1 - .75 * clamp((P.verre(t) + 60) / 1480, 0, 1))
  contact.voir(lettres.visible ? c[0] : etat.x, c[1] * .3, lerp(.62, .5, bl) * sol, lerp(.2, .42, bl) * sol * (1 - kk), sombre); rendu.render(scene, cam); if (uni.uV.value > -50) enVerre(); if (!muet) habille(t)
}
function enVerre() {      // second pass, over the first: the shells only, as glass
  const v = scene.children.map(o => o.visible), w = monde.children.map(o => o.visible), sh = rendu.shadowMap.autoUpdate; scene.children.forEach(o => o.visible = o === monde); monde.children.forEach(o => o.visible = !!o.isBatchedMesh && o.material !== MATS[3])
  scene.overrideMaterial = VERRE; rendu.autoClear = rendu.shadowMap.autoUpdate = false; rendu.render(scene, cam); scene.overrideMaterial = null; rendu.autoClear = true; rendu.shadowMap.autoUpdate = sh; scene.children.forEach((o, i) => o.visible = v[i]); monde.children.forEach((o, i) => o.visible = w[i])
}
function boucle(ici) {
  requestAnimationFrame(boucle); const brut = (ici - avant) / 1000, dt = Math.min(.05, brut); avant = ici; lenis.raf(ici)
  if (INTRO.joue) { ouverture(INTRO.s + dt); sale = true }
  if (doux) { if (t !== vise) { t = vise; sale = true } } else if (Math.abs(vise - t) > 1e-5 || Math.abs(vt) > 1e-4) { const y = t - vise, j = (vt + RAIDE * y) * dt, e = Math.exp(-RAIDE * dt); t = vise + (y + j) * e; vt = (vt - RAIDE * j) * e; sale = true }
  const o = orbite, f = Math.exp(-4.4 * dt); bouge = Math.abs(vt) > .02
  if (!o.tient) { if (bouge && Math.abs(o.a) + Math.abs(o.e) > .02) { o.a *= f; o.e *= f; o.va = 0; sale = true } else if (Math.abs(o.va) > .02) { o.a += o.va * dt * 60; o.va *= f; sale = true } }
  const sv = survol ? 1 : 0; if (Math.abs(sv - survolE) > .01) { survolE += (sv - survolE) * (1 - Math.exp(-13 * dt)); sale = true }
  if (!sale) return; sale = false; image()
  if (brut < .1) { lent += (brut - lent) * .04; if (lent > .0215 && finesse > 1.25) { finesse -= .25; lent = .014; rendu.setPixelRatio(finesse); rendu.setSize(W, H, false); sale = true } }      // too slow for this screen: a little less sharp, but fluid
}
/* ---------- hand: turn the robot, or point at a part once it is flat ---------- */
const bulle = $('#bulle'), rayon = new V3()
function piece(ev) {
  if (P.k(t) < 1 || feuille < 0) return null; rayon.set(ev.clientX / W * 2 - 1, 1 - ev.clientY / H * 2, .5).unproject(cam).sub(cam.position).normalize(); const d = -cam.position.z / rayon.z, x = cam.position.x + rayon.x * d - etat.x, y = cam.position.y + rayon.y * d - etat.y; let m = null, s = 1e9
  for (const b of C) { if (b.fil) continue; const a = (b.pt ? b.e[1] : b.e[0]) / 2 + 5, c = (b.pt ? b.e[0] : b.e[1]) / 2 + 5; if (Math.abs(x - b.px) < a && Math.abs(y - b.py) < c && a * c < s) { m = b; s = a * c } }
  if (!m && Math.abs(x - PL.s[0]) < 340 && Math.abs(y - PL.s[1]) < 560) m = 'fil'; return m
}
const NOM = { fil: { titre: 'Le faisceau, du socle à la main', matiere: 'Cuivre et silicone', achat: true } }
function montre(b, ev) {
  if (survol !== b && b !== 'fil') { survol = b; survolE = 0; sale = true } if (b === 'fil') survol = null; if (!b) { bulle.hidden = true; return } const f = b === 'fil' ? NOM.fil : D.pieces[b.f]; bulle.hidden = false; $('b', bulle).textContent = f.titre.replace(/^Câbles : /, 'Faisceau : ').replace(/ · pièce/, ', pièce'); $('span', bulle).textContent = [MATIERE[f.matiere] || f.matiere, f.masse && (f.masse >= 1000 ? (f.masse / 1000).toFixed(1).replace('.', ',') + ' kg' : f.masse < 1 ? 'moins d’un gramme' : Math.round(f.masse) + ' g'), f.achat ? 'du commerce' : f.matiere === 'PETG' || f.matiere === 'TPU 95A' ? 'imprimé en 3D' : 'fabriqué sur plan'].filter(Boolean).join(' · ')
  const w = bulle.offsetWidth; bulle.style.transform = `translate(${clamp(ev.clientX + 18, 10, W - w - 10)}px,${clamp(ev.clientY - 66, 10, H - 80)}px)`
}
const MATIERE = { '304 stainless': 'Inox', '1018 steel': 'Acier', 'DD11 steel': 'Acier', Steel: 'Acier', 'TPU 95A': 'TPU souple', FR4: 'Carte électronique', Copper: 'Cuivre', Aluminium: 'Aluminium', '6082-T6': 'Aluminium', '5754-H111': 'Aluminium', 'Aluminium 6082-T6': 'Aluminium', '6061-T6': 'Aluminium', 'Li-ion': 'Lithium-ion', PC: 'Polycarbonate', PA: 'Polyamide', PA66: 'Polyamide', Ceramic: 'Céramique', Nylon: 'Nylon', Epoxy: 'Époxy' }
let px = 0, py = 0
addEventListener('pointerdown', e => { if (e.target.closest('a,button,.fiche')) return; if (P.k(t) >= 1) { montre(piece(e), e); return } orbite.tient = true; orbite.va = 0; px = e.clientX; py = e.clientY; racineS.classList.add('tient') })
addEventListener('pointermove', e => { if (orbite.tient) { const dx = e.clientX - px, dy = e.clientY - py; px = e.clientX; py = e.clientY; orbite.a -= dx * .28; orbite.va = -dx * .28; if (e.pointerType === 'mouse') orbite.e = clamp(orbite.e + dy * .2, -25, 60); sale = true } else if (e.pointerType === 'mouse') { if (P.k(t) >= 1) montre(piece(e), e); else if (survol || !bulle.hidden) { survol = null; bulle.hidden = true; sale = true } } })
for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { orbite.tient = false; racineS.classList.remove('tient') })
lenis.on('scroll', () => { lis(); if (survol || !bulle.hidden) { survol = null; bulle.hidden = true } }); addEventListener('resize', taille); document.fonts?.ready.then(taille)

/* ---------- opening: the loader folds into the ring, the ring becomes the robot, the camera steps back ---------- */
const attends = s => new Promise(r => setTimeout(r, s * 1000)), attente = $('#attente')
history.scrollRestoration = 'manual'; scrollTo(0, 0); taille(); await rendu.compileAsync(scene, cam); chargement.va(.9); await souffle(true)
for (const x of [8.5, 9.4, 10.75, 11.7, 3]) { t = x; image(true); await souffle(true) }
t = vise = 0; ouverture(doux ? 99 : 0); image(); lenis.stop(); chargement.va(1); await chargement.fini
if (!doux) { attente.classList.add('plie'); await attends(1.12) }
function entre() { racineS.classList.add('pret'); lenis.start(); ouverture(doux ? 99 : 0); sale = true }
entre(); requestAnimationFrame(x => { avant = x; boucle(x) }); setTimeout(() => attente.remove(), 1600)
$('#revoir').addEventListener('click', async e => { e.preventDefault(); racineS.classList.add('repart'); await attends(.45); racineS.classList.remove('pret'); lenis.scrollTo(0, { immediate: true, force: true }); t = vise = vt = 0; await attends(.1); racineS.classList.remove('repart'); entre() })
window.NANO = { orange, get t() { return t }, INTRO, ouverture(s) { ouverture(s); INTRO.joue = false; image() }, va(x) { vise = t = x; vt = 0; image(); return hauteur }, C, P, CAM, cam, orbite, D, regarde(a) { Object.assign(orbite, a); image() },
  boite(re, x) { t = vise = x; image(); const o = [1e9, 1e9, -1e9, -1e9], p = {}; for (const b of C) if (new RegExp(re).test(b.f)) for (let i = 0; i < 8; i++) { const e = [i & 1 ? .5 : -.5, i & 2 ? .5 : -.5, i & 4 ? .5 : -.5]; p1.copy(b.c); for (let k = 0; k < 3; k++) p1.addScaledVector(v1.fromArray(b.R.elements, k * 4), e[k] * b.e[k]); proj(p1.applyMatrix4(b.M4), p); o[0] = Math.min(o[0], p.x / W); o[1] = Math.min(o[1], p.y / H); o[2] = Math.max(o[2], p.x / W); o[3] = Math.max(o[3], p.y / H) } return o.map(v => +v.toFixed(3)) } }
