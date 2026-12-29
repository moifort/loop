// The engine of the presentation: what one.js does to load and draw the robot, kept apart from the film, and with two robots instead of one.
// The first half of every batch is the one who does things (C, place), the second half the one who presents (C2, placeP). They share the same geometry, so the second one only costs its matrices.
// Robot frame, in mm: x forward, y left, z up. The files are those of the home page, one folder up.
import * as T from '../vendor/three.js'

/* ---------- everything the page needs, asked for at once ---------- */
const ICI = '../'
let octets = 2700000
export async function lireGzip(u, suivi) {
  const r = await fetch(ICI + u); if (!r.ok) throw Error(u)
  const tot = +r.headers.get('content-length') || 0; let c = 0
  const ts = new TransformStream({ transform(ch, ctrl) { c += ch.byteLength; suivi?.(c, tot); ctrl.enqueue(ch) } })
  return new Uint8Array(await new Response(r.body.pipeThrough(ts).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
}
const pJson = fetch(ICI + 'robot.json').then(r => { if (!r.ok) throw Error('robot.json'); return r.json() }).then(d => { octets = d.octets || octets; return d })
const pBin = lireGzip('robot.bin', (c, tot) => chargement.va(.06 + .62 * Math.min(1, c / (tot || octets))))
const pFilm = lireGzip('film.bin'), pMeshopt = T.MeshoptDecoder.ready

export const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)]
export const { clamp, lerp, smoothstep } = T.MathUtils, V3 = T.Vector3, M4 = T.Matrix4, Q4 = T.Quaternion, rad = Math.PI / 180
export const doux = matchMedia('(prefers-reduced-motion: reduce)').matches, petit = matchMedia('(pointer: coarse)').matches
export const sm = (a, b, t) => smoothstep(t, a, b), adouci = u => u * u * u * (u * (u * 6 - 15) + 10)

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
export const piste = (...k) => courbe(k.map(a => a[0]), k.map(a => a[1]))

/* ---------- the arm: from where the hand must be to the angles of the joints ---------- */
// r: distance of the grip from J2's axis, z: its height, f: how far the hand points down (degrees), haut: S unfolded or folded, coude: the elbow on the other side. Checked against the CAD's own links (NANO.verifie)
const L1 = 380, L2 = 340, L3 = 166.7, EPAULE = 261, DECAL = 18.9
export function bras({ r, z, f, haut = true, j6 = 0, coude = false }) {
  const sg = haut ? -1 : 1, a3 = (haut ? f : -f) * rad, d = Math.abs(j6) < 45 ? DECAL : 0
  const X = r - EPAULE - L3 * Math.cos(a3) + d * Math.sin(a3) * (haut ? 1 : 1), Y = sg * (z - (haut ? 1245 : 201)) - L3 * Math.sin(a3) - d * Math.cos(a3)
  const c = clamp((X * X + Y * Y - L1 * L1 - L2 * L2) / (2 * L1 * L2), -1, 1), a4 = (coude ? 1 : -1) * Math.acos(c), a1 = Math.atan2(Y, X) - Math.atan2(L2 * Math.sin(a4), L1 + L2 * Math.cos(a4))
  return { j3: a1 / rad, j4: a4 / rad, j5: (a3 - a1 - a4) / rad }
}

export const PLI = { j1: 180, j2: 0, j3: 111.7, j4: -130, j5: -100, j6: -90, j7: 0 }, JOINTS = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'], FORMES = ['balle', 'chaussure', 'serviette', 'telecommande', 'tasse']

let bouchee = performance.now()
const _mc = new MessageChannel(), _mq = []
_mc.port1.onmessage = () => { const f = _mq.shift(); if (f) f() }
export const souffle = (force, ms = 12) => (force || performance.now() - bouchee > ms) ? new Promise(r => { _mq.push(() => { bouchee = performance.now(); r() }); _mc.port2.postMessage(0) }) : undefined

/* ---------- renderer and light ---------- */
export const toile = $('#toile'), rendu = new T.WebGLRenderer({ canvas: toile, antialias: true, alpha: true, powerPreference: 'high-performance' })
rendu.debug.checkShaderErrors = false
rendu.shadowMap.enabled = true; rendu.shadowMap.autoUpdate = false; rendu.shadowMap.type = T.BasicShadowMap; rendu.toneMapping = T.NeutralToneMapping; rendu.setClearColor(0, 0); rendu.localClippingEnabled = true
// soft shadow: 6 blocker + 12 Vogel-disk taps turned per pixel, wider as the caster gets further
T.ShaderChunk.shadowmap_pars_fragment = T.ShaderChunk.shadowmap_pars_fragment.replace(/float depth = textureLod\( shadowMap, shadowCoord\.xy, 0\.0 \)\.r;[\s\S]*?#endif/, `
  float a0 = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2831853, bl = 0., nb = 0.;
  for (int i = 0; i < 6; i++) { float r = sqrt((float(i) + .5) / 6.), th = float(i) * 2.3999632 + a0; float d = textureLod(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r * shadowRadius * 1.4 / shadowMapSize, 0.).r; if (d < shadowCoord.z) { bl += d; nb += 1.; } }
  if (nb > 0.) { float pen = clamp((shadowCoord.z - bl / nb) * 26., .06, 1.) * shadowRadius; shadow = 0.;
    for (int i = 0; i < 12; i++) { float r = sqrt((float(i) + .5) / 12.), th = float(i) * 2.3999632 + a0; shadow += step(shadowCoord.z, textureLod(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r * pen / shadowMapSize, 0.).r); } shadow /= 12.; }`)
export const scene = new T.Scene(), cam = new T.PerspectiveCamera(24, 1, 100, 60000), monde = new T.Group(); cam.up.set(0, 0, 1); scene.add(monde)
const cle = new T.DirectionalLight('#fff', 2.3), contre = new T.DirectionalLight('#fff', .9), ciel = new T.HemisphereLight('#fff', '#dfe3ea', .55); scene.add(cle, cle.target, contre, contre.target, ciel); ciel.position.set(0, 0, 1); for (const l of [cle, contre, ciel]) l.layers.enable(5)      // the same lights in every pass, or three.js sets every material up again
cle.castShadow = true; cle.shadow.mapSize.set(petit ? 1024 : 2048, petit ? 1024 : 2048); cle.shadow.radius = petit ? 7 : 15; cle.shadow.bias = -.0004; cle.shadow.normalBias = 1.6; Object.assign(cle.shadow.camera, { left: -1700, right: 1700, top: 1700, bottom: -1700, near: 200, far: 8200 })
{ // studio: big soft boxes around a grey room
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
export const sombre = new T.Color()
const LOT = 5; export const LOTS = []; let niveau = 0      // which index list is drawn: 0 all (the presenter, further away, from the lighter list), 1 from afar, 2 shadows
const NIV_OMBRE = 2; export const dessine3 = (L, n) => { L._multiDrawStarts = L.niv[n][0]; L._multiDrawCounts = L.niv[n][1] }; export const niveler = n => { niveau = n; for (const L of LOTS) dessine3(L, n) }
export const niveau3 = n => { const a = niveau; niveler(n); return a }
export const contact = (() => {
  const N1 = petit ? 256 : 448, N2 = petit ? 160 : 224, R = 4600, RO = 6000, o = { type: T.HalfFloatType }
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
  let J = JEUX[0], tour = false, etendue = 1
  const passe = (mat, ca) => { scene.overrideMaterial = mat; rendu.render(scene, ca) }
  const tire = (mat, ca, A, B, N, x, y, pas) => {
    ca.position.set(x, y, 0); ca.up.set(0, 1, 0); ca.lookAt(x, y, 100); ca.updateMatrixWorld()
    rendu.setRenderTarget(A); const vus = LOTS.map(L => L.visible); for (const L of LOTS) L.visible = false; passe(mat, ca); LOTS.forEach((L, i) => L.visible = vus[i]); rendu.autoClear = false; ca.layers.set(LOT); passe(lot.get(mat), ca); ca.layers.set(0); rendu.autoClear = true; scene.overrideMaterial = null
    for (const r of pas) {
      flou.uniforms.m.value = A.texture; flou.uniforms.d.value.set(r / N, 0); rendu.setRenderTarget(B); rendu.render(sc, cc)
      flou.uniforms.m.value = B.texture; flou.uniforms.d.value.set(0, r / N); rendu.setRenderTarget(A); rendu.render(sc, cc)
    }
  }
  const api = {
    reste: false,      // one of the two shadows still has to be drawn
    // how wide the shadows reach, 1: around one robot. Two of them, and the word, need more
    etendue(k) { if (Math.abs(k - etendue) < 1e-3) return; etendue = k; for (const [o, r] of [[c, R], [c2, RO]]) { o.left = o.bottom = -r / 2 * k; o.right = o.top = r / 2 * k; o.updateProjectionMatrix() } nappe.scale.set(-k, k, 1); douce.scale.set(-k, k, 1); for (const j of JEUX) j.ok1 = j.ok2 = false },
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
      if (!tout && maj1 && maj2) { if (tour = !tour) maj1 = false; else maj2 = false; api.reste = true }      // while things move the two floor shadows are drawn in turn, one picture out of two each: they cost as much as the robot
      if (maj1 || maj2) {
        const sh = rendu.shadowMap.autoUpdate, w3 = LOTS[3] && LOTS[3].visible
        nappe.visible = douce.visible = rendu.shadowMap.autoUpdate = false
        if (ferme && LOTS[3]) LOTS[3].visible = false
        for (const L of LOTS) dessine3(L, 2)
        if (maj1) { nappe.position.set(J.x1 = x, J.y1 = y, 1); tire(prof, c, J.a, b, N1, x, y, pas1); J.ok1 = true }
        if (maj2) { douce.position.set(J.x2 = x, J.y2 = y + 260, .5); tire(ombre, c2, J.a2, b2, N2, x, y + 260, pas2); J.ok2 = true }
        rendu.setRenderTarget(null); rendu.shadowMap.autoUpdate = sh; niveler(niveau)
        if (LOTS[3]) LOTS[3].visible = w3
      }
      nappe.visible = f1; douce.visible = f2; return tout      // true: these shadows start again from nothing
    }
  }
  return api
})()
cam.layers.enable(1)      // light only: kept out of the floor-shadow passes

/* ---------- await parallel downloads & decode ---------- */
export const [D, buf] = await Promise.all([pJson, pBin, pMeshopt])
const qM = D.q || { p: 65535, a: 255, n: 127, i: 4 }, qP = qM.p || 65535, qA = qM.a || 255, qN = qM.n || 127, iBytes = qM.i || 4
let vb = new Uint8Array(D.nv * 12), ib = new Uint8Array(D.ni * iBytes), nib = []
T.MeshoptDecoder.decodeVertexBuffer(vb, D.nv, 12, buf.subarray(0, D.ev)); await souffle()
T.MeshoptDecoder.decodeIndexBuffer(ib, D.ni, iBytes, buf.subarray(D.ev, D.ev + D.ei)); await souffle()
{ let o = D.ev + D.ei; for (const v of D.niv) { const x = new Uint16Array(v.ni); T.MeshoptDecoder.decodeIndexBuffer(new Uint8Array(x.buffer), v.ni, 2, buf.subarray(o, o += v.ei)); nib.push(x) } await souffle() }      // the same bodies with fewer triangles (source/niveaux.mjs): seen from afar, and for the shadows

/* ---------- links: the robot moves with its real joints ---------- */
const m43 = a => { const m = new M4(), e = m.elements; for (let c = 0; c < 4; c++) for (let r = 0; r < 3; r++) e[c * 4 + r] = a[c * 3 + r]; e[15] = 1; return m }
export const LI = D.liens.map(l => ({ ...l, A: l.A && m43(l.A), B: l.B && m43(l.B), W: new M4(), BL: new M4(), IQ: new Q4() })), rz = new M4()
export const nomL = Object.fromEntries(LI.map((l, i) => [l.n, i]))
export function pose(q, out) { for (let i = 0; i < LI.length; i++) { const l = LI[i], W = out ? out[i] : l.W; if (l.p < 0) { W.identity(); continue } rz.makeRotationZ((q[l.j] || 0) * l.r * rad); W.copy(out ? out[l.p] : LI[l.p].W).multiply(l.A).multiply(rz).multiply(l.B) } return out }
export const REPOS = { j1: 0, j2: 0, j3: 60, j4: -120, j5: 0, j6: 0, j7: 26 }, neuves = () => LI.map(() => new M4()), W0 = pose(REPOS, neuves()), WE = pose({ ...REPOS, j3: 24, j4: -46 }, neuves())

/* ---------- bodies: one batch per material, one matrix per body ---------- */
export const C = D.corps.map(b => { const g = D.geo[b.g], loc = m43(b.M), mir = loc.determinant() < 0; if (mir) loc.multiply(new M4().makeScale(1, -1, 1)); const c = new V3(...g.c); if (mir) c.y *= -1; return { ...b, c0: b.c, mat: b.c === '#ff5a1f' ? 3 : b.mat, geo: g, mir, loc, c, R: m43([...[0, 1, 2].map(k => [0, 3, 6].map(r => g.R[r + k] * (mir && r === 3 ? -1 : 1) * (mir && k === 1 ? -1 : 1))).flat(), 0, 0, 0]), e: g.e, off: new V3(), fil: b.f.startsWith('cables_'), M4: new M4() } })
let C2
{ // geometry (pre-populated bounds skip Three.js per-vertex scans; unrolled dequantization)
  const uv = new Uint16Array(vb.buffer), i8 = new Int8Array(vb.buffer), idxAll = iBytes === 2 ? new Uint16Array(ib.buffer) : new Uint32Array(ib.buffer)
  let a = 0, i = 0, l1 = 0, l2 = 0; for (const g of D.geo) { g.v0 = a; g.i0 = i; g.l0 = [l1, l2]; a += g.nv; i += g.ni; l1 += g.li[0]; l2 += g.li[1] }
  const cles = new Map(), MB = MATS_PLEIN.map(() => ({ nv: 0, ni: 0, n: 0, l: [] }))
  for (const b of C) { const k = b.g + (b.mir ? 'm' : '') + '/' + b.mat, B = MB[b.mat]; B.n++; if (!cles.has(k)) { cles.set(k, null); B.nv += b.geo.nv; B.ni += b.geo.ni + b.geo.li[0] + b.geo.li[1]; B.l.push([k, b]) } }
  const _pg = new T.PlaneGeometry(1, 1); _pg.computeBoundingBox(); _pg.computeBoundingSphere()
  const Box3 = _pg.boundingBox.constructor, Sphere = _pg.boundingSphere.constructor; _pg.dispose()
  const aoMul = 255 / qA, nMul = 127 / qN, grandSphere = new Sphere(new V3(), 1e5), tmpBox = new Box3(), tmpSph = new Sphere()
  let faits = 0; for (const [m, B] of MB.entries()) {
    const L = B.lot = new T.BatchedMesh(B.n * 2, B.nv, B.ni, MATS_PLEIN[m]); L.castShadow = L.receiveShadow = true; L.frustumCulled = false; L.sortObjects = false; L.perObjectFrustumCulled = false; L.boundingSphere = grandSphere; monde.add(L); LOTS[m] = L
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
  C2 = C.map(b => { const id = b.lot.addInstance(b.lot.getGeometryIdAt(b.id)); b.lot.setColorAt(id, col.set(b.c0)); return { l: b.l, lot: b.lot, loc: b.loc, id, geo: b.geo } })      // the presenter
  vb = ib = null; nib.length = 0
  for (const L of LOTS) {      // what multiDraw draws, for each of the three lists
    L._updateDrawParameters(cam, L.geometry, L.material); const n = L._instanceInfo.length
    L.moitie = n / 2; L.niv = [[L._multiDrawStarts, L._multiDrawCounts], [new Int32Array(n), new Int32Array(n)], [new Int32Array(n), new Int32Array(n)]]
  }
  for (const b of [...C, ...C2]) { const { indexStart: i0 } = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id)), o = b.lot._multiDrawBytesPerElement, [, n1, n2] = b.lot.niv, g = b.geo; n1[0][b.id] = (i0 + g.ni) * o; n1[1][b.id] = g.li[0]; n2[0][b.id] = (i0 + g.ni + g.li[0]) * o; n2[1][b.id] = g.li[1] }
  for (const b of C2) for (const k of [0, 1]) b.lot.niv[0][k][b.id] = b.lot.niv[1][k][b.id]
  const vuLampe = new T.MeshDepthMaterial(); for (const L of LOTS) { L.layers.enable(LOT); L.customDepthMaterial = vuLampe; L.onBeforeShadow = () => dessine3(L, NIV_OMBRE); L.onAfterShadow = () => dessine3(L, niveau) }
}
export const presente = la => { for (const L of LOTS) L._multiDrawCount = la ? 2 * L.moitie : L.moitie }      // with the presenter, or without it

/* ---------- the things and the sets (source/film) ---------- */
// where a thing stands among the others when they are sorted: said here, or three.js goes through all its points at the first picture
const Boule = (() => { const g = new T.PlaneGeometry(1, 1); g.computeBoundingSphere(); return g.boundingSphere.constructor })(), autour = (G, x = 0, y = 0, z = 0) => { G.boundingSphere = new Boule(new V3(x, y, z), 1e5); return G }
export async function lirePieces(brut) {      // {name: [{ G: geometry, piv: its place, d: its mark }]}
  let q = 4 + new DataView(brut.buffer, brut.byteOffset).getUint32(0, true); const res = {}, lit = (Type, n) => { const a = new Type(brut.buffer, brut.byteOffset + q, n); q += a.byteLength; return a }, lin = new Float32Array(256).map((_, i) => new T.Color().setRGB(i / 255, 0, 0, T.SRGBColorSpace).r)
  for (const h of JSON.parse(new TextDecoder().decode(brut.subarray(4, q)))) {
    const p = lit(Int16Array, h.nv * 4), n = lit(Int8Array, h.nv * 4), c = lit(Uint8Array, h.nv * 4), ix = lit(Uint16Array, h.ni); q += -q & 3
    const xyz = new Float32Array(h.nv * 3), col = new Float32Array(h.nv * 3), lum = new Uint8Array(h.nv * 2), a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; for (let i = 0; i < h.nv; i++) { if (!(i & 1023)) await souffle(0, 5); for (let k = 0; k < 3; k++) { const v = p[i * 4 + k]; if (v < a[k]) a[k] = v; if (v > b[k]) b[k] = v; xyz[i * 3 + k] = p[i * 4 + k] * h.e; col[i * 3 + k] = lin[c[i * 4 + k]] } lum[i * 2] = 255; lum[i * 2 + 1] = c[i * 4 + 3] }
    const A = { position: new T.BufferAttribute(xyz, 3), normal: new T.BufferAttribute(n, 4, true), color: new T.BufferAttribute(col, 3), lum: new T.BufferAttribute(lum, 2, true) }, I = new T.BufferAttribute(ix, 1)
    res[h.n] = h.p.map(([x, y, z, d, i0, nb]) => { const G = new T.BufferGeometry(); for (const k in A) G.setAttribute(k, A[k]); G.setIndex(I); G.setDrawRange(i0, nb); autour(G, ...a.map((v, k) => (v + b[k]) / 2 * h.e)); return { G, piv: [x, y, z], d } }); await souffle()
  }
  return res
}
const FILM = await lirePieces(await pFilm)
export { autour }
export const matD = mat({ vertexColors: true, roughness: .5, side: T.DoubleSide, clippingPlanes: [new T.Plane(new V3(0, 0, 1), 1)], clipShadows: true })
export const CHOSES = FORMES.map(nom => { const o = new T.Mesh(FILM[nom][0].G, mat({ vertexColors: true, roughness: nom === 'serviette' ? .95 : .42, side: T.DoubleSide, clippingPlanes: matD.clippingPlanes, clipShadows: true })); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; monde.add(o); return o })

/* ---------- one robot, then the other ---------- */
const m1 = new M4(), p1 = new V3(), q1 = new Q4(), v1 = new V3(), base = new M4(), roues = [1, 1, -1, -1], ROUES_K = ['tour_avant_gauche', 'tour_arriere_gauche', 'tour_avant_droite', 'tour_arriere_droite']
export const LOCG = new V3(-166.7, 0, 18.9)
export const roule = (q, x, de = 0, y = 0) => { for (let i = 0; i < 4; i++) q[ROUES_K[i]] = roues[i] * (x - de + (i % 3 ? y : -y)) / 48 / rad }      // the wheels, turned by the way made. y: the way made to the left, two of them turn the other way
export function place(q, x, y = 0, cap = 0) {      // every body of the robot, for these angles, One being at x, y and looking towards cap (degrees)
  pose(q); base.makeRotationZ(cap * rad).setPosition(x, y, 0)
  for (let i = 0; i < LI.length; i++) LI[i].BL.copy(base).multiply(LI[i].W)
  for (let i = 0; i < C.length; i++) { const b = C[i]; m1.copy(LI[b.l].BL).multiply(b.loc); b.lot.setMatrixAt(b.id, m1); b.M4.copy(m1) }
}
const LP = LI.map(() => new M4()), baseP = new M4()
export function placeP(q, x, y = 0, cap = 0) { pose(q, LP); baseP.makeRotationZ(cap * rad).setPosition(x, y, 0); for (const b of C2) { m1.copy(baseP).multiply(LP[b.l]).multiply(b.loc); b.lot.setMatrixAt(b.id, m1) } }

/* ---------- the charger, made from its CAD (nano/source/station.py): its plate, its wire and its box. One rolls over the plate; the ring on the floor fills up, the battery too ---------- */
const VERT = '#1fcf74', RJ = 640, borne = new T.Group(), ONDES = [], JAUGE = []; borne.visible = false; monde.add(borne)
let PILE = null
export async function installe() {
  const o = await (await fetch(ICI + 'station.bin')).arrayBuffer(), n = new Uint32Array(o, 0, 1)[0], z = 4 + n, sm3 = c => new T.MeshStandardMaterial({ color: c, roughness: .55, clippingPlanes: matD.clippingPlanes }), pose = m => { m.castShadow = m.receiveShadow = true; borne.add(m); return m }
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
export function chargeur(x, la, on, ch, n, ph, plein = 1) {      // on: the current passes, ch: how full the ring is, n: how far the plate has come up, plein: how strong the ring
  borne.visible = PILE && la; if (!PILE) return
  PILE.m.visible = on > 0; if (!borne.visible) return
  borne.position.set(x, 0, -60 * (1 - n)); borne.piste.material.opacity = .8 * n; borne.piste.position.z = 65 - 60 * n
  for (const m of JAUGE) { m.visible = ch > 0; m.material.opacity = m.userData.o * plein; m.geometry.setDrawRange(0, 6 * Math.round(180 * ch)) }
  ONDES.forEach((m, i) => { if (m.visible = on > 0) { const u = (ph + i / 4) % 1; m.scale.setScalar(90 + 500 * u); m.material.opacity = on * .75 * (1 - u) ** 1.5 * Math.min(1, u * 8) } })
  const u = PILE.u; u.uOn.value = on; u.uCh.value = ch; u.uBat.value = .5 + .5 * Math.sin(ph * 2 * Math.PI); PILE.m.matrix.copy(PILE.b.M4); PILE.m.matrixWorldNeedsUpdate = true
}
export const eteint = () => { borne.visible = false; if (PILE) PILE.m.visible = false }

/* ---------- the light goes along with whoever is looked at, by whole steps of the shadow's grid: it does not shimmer. large: how wide it reaches, 1 around one robot ---------- */
let lum = ''
export function eclaire(x, g = 1, large = 1) {
  const pas = 3800 * large / cle.shadow.mapSize.x * 8, lx = Math.round((x + 330 * g) / pas) * pas, k = lx + '/' + large.toFixed(2); if (k === lum) return; lum = k
  const a = -120 * rad, e = 48.6 * rad; cle.target.position.set(lx, 200 * g, 500); cle.position.set(Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e)).multiplyScalar(4915).add(cle.target.position); cle.target.updateMatrixWorld(); contre.target.position.set(lx, 0, 700); contre.position.set(lx + 2600, 2600, 1700); contre.target.updateMatrixWorld()
  Object.assign(cle.shadow.camera, { left: -1900 * large, right: 1900 * large, top: 1800 * large, bottom: -1800 * large }); cle.shadow.camera.updateProjectionMatrix()
}
cle.intensity = 1.75; contre.intensity = .67; ciel.intensity = .72; ciel.groundColor.set('#cfd5de'); scene.environmentIntensity = .56; sombre.set('#0a1430')
Object.assign(cle.shadow.camera, { left: -1900, right: 1900, top: 1800, bottom: -1800, near: 200, far: 8800 }); cle.shadow.camera.updateProjectionMatrix()
export { T }
