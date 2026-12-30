// The second opening of the home page, asked for with ?v2 (heylino.ai/?v2). Everything is black. « One » lights up as a neon sign, the outline of the robot is its O. The sign goes out,
// arches of light strike one after the other up to the visitor, One unfolds under them and raises its hand; they all close on it and make a sun. It rises, and it is day: the kitchen, the words, the page as it always is.
// Drawn on the film's own canvas, with a pipeline of its own as long as it is night: the picture in light values, its reflection on the floor, a glow, then the screen. n is its clock, in seconds.
export const NOIR = [.35, 14.05], FIN_N = 17.7      // when the first tube strikes, when the night is over; when the page is the page
const ENSEIGNE = 5.35, NEF = [5.75, 8.1], DEPLIE = [6.7, 10.3], SOLEIL = [10.35, 11.95], LEVER = [12.75, 14.05]      // the sign goes out; the arches strike; One unfolds; the arches close on its hand; the sun goes up
const NP = 18, NA = 12, ORANGE = [1, .135, .018], BLANC = [1, .74, .52], OR = [1, .36, .1]

/* ---------- a tube that strikes: it blinks, [on, off, how bright] in seconds from its start, then it stays ---------- */
const frappe = (n, de, l) => { const x = n - de; if (x < 0) return 0; let v = 0; for (const [a, b, k] of l) if (x >= a) v = x < b ? k * (.8 + .2 * Math.exp(-(x - a) * 9)) : k * Math.exp(-(x - b) * 34); const z = l.at(-1)[0]; return x < z ? v : v * (1 + .5 * Math.exp(-(x - z) * 5)) }
const vif = Infinity, BASE = [[0, .05, .35], [.3, .4, .6], [.78, vif, 1]], ARC = [[0, .07, .5], [.42, vif, 1]], NET = [[0, .05, .5], [.2, vif, 1]], FATIGUE = [[0, .06, .4], [.35, .47, .7], [.8, 1.28, .9], [1.38, vif, 1]]      // FATIGUE: the last letter, which takes its time

/* ---------- the light of the tubes, worked out at each point: the nearest point of each arch, a few points along the outline of One, the sun ---------- */
const LUM = `
uniform vec4 uPt[${NP}]; uniform vec3 uPc[${NP}]; uniform vec4 uAr[${NA}]; uniform vec3 uAc[${NA}]; uniform vec4 uSol; uniform vec3 uSc;
void source(vec3 Q, vec3 c, float doux, vec3 P, vec3 N, vec3 V, float n, inout vec3 D, inout vec3 S) { vec3 L = (Q - P) / 1000.; float d2 = dot(L, L); L /= sqrt(d2) + 1e-4; vec3 e = c / (d2 + doux); float l = dot(N, L); D += e * clamp(l * .85 + .15, 0., 1.); S += e * pow(max(dot(N, normalize(L + V)), 0.), n) * step(0., l); }
void eclaire(vec3 P, vec3 N, vec3 V, float n, inout vec3 D, inout vec3 S) {
  for (int i = 0; i < ${NP}; i++) if (uPt[i].w > 0.) source(uPt[i].xyz, uPc[i] * uPt[i].w, .012, P, N, V, n, D, S);
  for (int i = 0; i < ${NA}; i++) if (uAc[i].x > 0.) { vec4 a = uAr[i]; vec2 q = P.xz - a.xz; q = q.y < 0. ? vec2(q.x < 0. ? -a.w : a.w, max(q.y, -a.z)) : normalize(q + vec2(0., 1e-3)) * a.w; source(vec3(a.x + q.x, a.y, a.z + q.y), uAc[i], .5, P, N, V, n, D, S); }
  if (uSol.w > 0.) source(uSol.xyz, uSc * uSol.w, .02, P, N, V, n, D, S);
}`

export default function ({ T, rendu, toile, cam, monde, LOTS, LI, nomL, place, vise, niveler, niveau, tubes, formes, xLettres, BAS, plie, chemin, haut, jour, rail, prise, X, petit, voile }) {
  const { clamp, lerp } = T.MathUtils, V3 = T.Vector3, sm = (a, b, t) => T.MathUtils.smoothstep(t, a, b), adouci = u => { u = clamp(u, 0, 1); return u * u * u * (u * (u * 6 - 15) + 10) }, entre = ([a, b], n) => clamp((n - a) / (b - a), 0, 1)
  const nuit = new T.Scene()
  const vec = (n, k) => Array.from({ length: n }, () => new k()), L = { uPt: { value: vec(NP, T.Vector4) }, uPc: { value: vec(NP, V3) }, uAr: { value: vec(NA, T.Vector4) }, uAc: { value: vec(NA, V3) }, uSol: { value: new T.Vector4() }, uSc: { value: new V3(...OR) } }

  /* ---------- One in the dark: its own colours, lit by the tubes only. Seen in the floor its faces turn the other way (miroir) ---------- */
  const robe = miroir => LOTS.map(l => { const m = new T.MeshStandardMaterial({ side: miroir ? T.BackSide : T.FrontSide }), metal = l.material.metalness > .5; m.onBeforeCompile = s => {
    Object.assign(s.uniforms, L); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 lum; varying float vLum;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLum = lum.y;')
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vLum;' + LUM).replace('#include <opaque_fragment>', `
      vec3 N = normalize(normal) * mat3(viewMatrix) * ${miroir ? '-1.' : '1.'}, P = -vViewPosition * mat3(viewMatrix) + cameraPosition, V = normalize(cameraPosition - P), D = vec3(0.), S = vec3(0.); eclaire(P, N, V, ${metal ? '26.' : '48.'}, D, S);
      float bord = pow(1. - clamp(dot(N, V), 0., 1.), 3.); outgoingLight = (diffuseColor.rgb * D * ${metal ? '.22' : '.3'} + S * ${metal ? '.55' : '.3'} + D * bord * .3) * mix(.25, 1., vLum);
      #include <opaque_fragment>`)
  }; m.customProgramCacheKey = () => 'nuit' + miroir + metal; return m })
  const JOUR = LOTS.map(l => l.material), NUIT = robe(false), REFLET = robe(true), habille = M => LOTS.forEach((l, i) => l.material = M[i])

  /* ---------- the tubes: glass, and the gas inside when uI is over 0. Brighter in the middle, as they are ---------- */
  const verre = c => new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { uI: { value: 0 }, uC: { value: new V3(...c) } }, vertexShader: 'varying vec3 vN, vP; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); vP = p.xyz; vN = normalMatrix * normal; gl_Position = projectionMatrix * p; }',
    fragmentShader: 'uniform float uI; uniform vec3 uC; varying vec3 vN, vP; void main() { float f = abs(dot(normalize(vN), normalize(vP))); gl_FragColor = vec4(uI * (uC * (1.6 + 3.4 * f * f) + vec3(1., .72, .5) * .5 * pow(f, 5.)) + vec3(.012, .0125, .014) * (.2 + 1.5 * pow(1. - f, 2.)), 1.); }' })
  const tuyau = (l, r, c, ferme = true) => { const m = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(l.map(p => new V3(...p)), ferme), Math.round(l.length * 1.6), r, petit ? 6 : 8, ferme), verre(c)); m.frustumCulled = false; m.userData.l = l; return m }
  // One: an outline per link, which goes with it (tubes: neon.json). What lights One and the floor around: a few points along each, a little in front
  const LIENS = tubes.map(({ n, l }) => { const m = tuyau(l[0], 5.5, ORANGE); m.matrixAutoUpdate = false; nuit.add(m); return { m, k: nomL[n], n } }), PAR = { chassis: 6, s2_1: 4, bras: 2, avant_bras: 2, poignet: 1 }, POINTS = []
  LIENS.forEach((l, i) => { const p = l.m.userData.l; for (let k = 0; k < PAR[l.n]; k++) POINTS.push({ i, p: new V3(...p[Math.floor((k + .5) / PAR[l.n] * p.length)]) }) })
  // the n and the e: their outline too, so that the word is one sign. They come from the letters of the film
  const LETTRES = formes.map((s, i) => { const g = new T.Group(), c = verre(BLANC), l = [s, ...s.holes].map(f => { const p = f.getSpacedPoints(Math.round(f.getLength() / 16)).slice(0, -1), q = p.map((_, k) => { let x = 0, y = 0; for (let d = -1; d <= 1; d++) { const a = p.at((k + d) % p.length); x += a.x; y += a.y } return [x / 3, -92, y / 3] }), m = tuyau(q, 5.5, BLANC); m.material = c; g.add(m); return q }); g.position.set(X + xLettres[i], 0, BAS); nuit.add(g); return { g, m: c, l: l[0] } })
  LETTRES.forEach((l, i) => { for (const k of [.2, .7].slice(0, i ? 1 : 2)) POINTS.push({ lettre: i, p: new V3(...l.l[Math.floor(k * l.l.length)]).add(l.g.position) }) })
  // the arches: half a circle, the floor makes the other half. On an upright screen they stand on legs, narrower and taller. The far ones strike first
  let ARCHES = [], debout = null
  const voute = d => { if (d === debout) return; debout = d; for (const a of ARCHES) { nuit.remove(a.m); a.m.geometry.dispose() }
    const R = d ? 1120 : 2320, h = d ? 1500 : 0, l = []; if (h) for (let i = 0; i < 8; i++) l.push([R, 0, h * i / 8]); for (let i = 0; i <= 64; i++) l.push([R * Math.cos(i / 64 * Math.PI), 0, h + R * Math.sin(i / 64 * Math.PI)]); if (h) for (let i = 7; i >= 0; i--) l.push([-R, 0, h * i / 8])
    ARCHES = Array.from({ length: NA }, (_, i) => { const y = 1350 * (8 - i) + 700, m = tuyau(l, 11, BLANC, false); m.material.uniforms.uC.value.lerp(new V3(...ORANGE), sm(-1500, 9000, y)); nuit.add(m); return { m, y, R, h, de: NEF[0] + (NEF[1] - NEF[0]) * Math.pow(i / (NA - 1), .72), va: SOLEIL[0] + (SOLEIL[1] - SOLEIL[0] - .62) * (1 - i / (NA - 1)) } }) }
  // the sun, and dust in the air: it is only seen where there is light
  const astre = new T.Mesh(new T.SphereGeometry(1, 40, 24), new T.ShaderMaterial({ uniforms: { uI: { value: 0 } }, vertexShader: 'varying vec3 vN, vP; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); vP = p.xyz; vN = normalMatrix * normal; gl_Position = projectionMatrix * p; }', fragmentShader: 'uniform float uI; varying vec3 vN, vP; void main() { float f = abs(dot(normalize(vN), normalize(vP))); gl_FragColor = vec4(uI * mix(vec3(1., .16, .02), vec3(1., .44, .13), f), 1.); }' })); astre.frustumCulled = false; nuit.add(astre)
  const pous = (() => { const N = petit ? 260 : 520, p = new Float32Array(N * 3); let g = 7; const h = () => (g = g * 16807 % 2147483647) / 2147483647; for (let i = 0; i < N; i++) { p[i * 3] = X + (h() - .5) * 5200; p[i * 3 + 1] = (h() - .45) * 5200; p[i * 3 + 2] = h() * 3000 }
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(p, 3)); const m = new T.Points(G, new T.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { ...L, uT: { value: 0 }, uH: { value: 1000 } },
      vertexShader: LUM + 'uniform float uT, uH; varying vec3 vC; void main() { vec3 p = position; float k = fract(position.x * .137 + position.y * .071); p += 60. * vec3(sin(uT * .31 + k * 40.), cos(uT * .27 + k * 70.), sin(uT * .23 + k * 90.)); vec3 D = vec3(0.), S = vec3(0.); vec4 v = viewMatrix * vec4(p, 1.); eclaire(p, normalize(cameraPosition - p), normalize(cameraPosition - p), 1., D, S); vC = min(D * .06, vec3(1.4)) * (.4 + k); gl_Position = projectionMatrix * v; gl_PointSize = clamp((2. + 3. * k) * uH / -v.z * 1.6, 1., 9.); }',
      fragmentShader: 'varying vec3 vC; void main() { float d = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(vC * pow(max(0., 1. - d), 2.), 0.); }' })); m.frustumCulled = false; nuit.add(m); return m })()

  /* ---------- the floor: black and waxed. What stands on it is seen in it, less and less sharp, and the light spreads on it a little. uMot: under the sign the reflection dies away, there are words on it ---------- */
  const sol = new T.Mesh(new T.PlaneGeometry(60000, 60000), new T.ShaderMaterial({ uniforms: { ...L, uR: { value: null }, uT: { value: new T.Vector2() }, uX: { value: X }, uMot: { value: 1 } }, vertexShader: 'varying vec3 vM; void main() { vec4 p = modelMatrix * vec4(position, 1.); vM = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: LUM + `uniform sampler2D uR; uniform vec2 uT; uniform float uX, uMot; varying vec3 vM;
    void main() { vec2 u = gl_FragCoord.xy / uT; vec3 V = normalize(cameraPosition - vM), r = vec3(0.); float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), p = 0.;
      for (int i = 0; i < 7; i++) { float k = (float(i) - 3. + a - .5) / 3.5, w = 1. - abs(k) * .55; r += w * textureLod(uR, u + vec2(0., k * .017), 1. + 1.6 * abs(k)).rgb; p += w; }
      float f = mix(.16, .62, pow(1. - clamp(V.z, 0., 1.), 4.)) * mix(1., .05 + .95 * smoothstep(-2000., -300., vM.y), uMot); vec3 D = vec3(0.), S = vec3(0.); eclaire(vM, vec3(0., 0., 1.), V, 24., D, S);
      vec2 q = max(abs(vM.xy - vec2(uX, 0.)) - vec2(270., 90.), 0.); float sous = 1. - .85 * exp(-dot(q, q) / 9000.);
      gl_FragColor = vec4((r / p * f + (D * .016 + S * .01) * sous) * exp(-dot(vM.xy - vec2(uX, 0.), vM.xy - vec2(uX, 0.)) / 2.2e8), .5 * exp(-length(vM.xy - vec2(uX, 0.)) / 5200.)); }` })); sol.frustumCulled = false; nuit.add(sol)

  /* ---------- the glow and the screen ---------- */
  const oc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), feuille = new T.Mesh(new T.PlaneGeometry(2, 2)), os = new T.Scene(); feuille.frustumCulled = false; os.add(feuille)
  const passe = (f, u, plus) => new T.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, blending: plus ? T.AdditiveBlending : T.NoBlending, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'varying vec2 u; ' + f })
  const baisse = passe('uniform sampler2D m; uniform vec2 d; uniform float k; void main() { vec3 c = vec3(0.); for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++) c += min(texture2D(m, u + d * (vec2(x, y) * 2. - 1.)).rgb, vec3(k)); gl_FragColor = vec4(c / 4., 1.); }', { m: { value: null }, d: { value: new T.Vector2() }, k: { value: 1e3 } })
  const monte = passe('uniform sampler2D m; uniform vec2 d; uniform float k; void main() { vec3 c = texture2D(m, u).rgb * 4.; for (int i = 0; i < 4; i++) { float a = float(i) * 1.5708; vec2 e = vec2(cos(a), sin(a)); c += 2. * texture2D(m, u + d * e).rgb + texture2D(m, u + d * vec2(e.x - e.y, e.x + e.y)).rgb; } gl_FragColor = vec4(c / 16. * k, 1.); }', { m: { value: null }, d: { value: new T.Vector2() }, k: { value: 1 } }, true)
  const ecran = passe(`uniform sampler2D m, b, g; uniform vec2 uS; uniform float uRay, uAube, uBlanc, uN, uL;
    void main() { vec4 t = texture2D(m, u); vec3 c = t.rgb + texture2D(b, u).rgb * .12; float devant = 1. - .93 * clamp(t.a, 0., 1.), loin = length((u - uS) * vec2(uL, 1.));      // devant: One stands in front of the light, dark. loin: from the sun, in heights of the screen
      if (uRay > 0.) { vec2 d = (uS - u) / 28.; vec3 r = vec3(0.); float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), w = 1.; vec2 p = u + d * a; for (int i = 0; i < 28; i++) { r += min(texture2D(g, p).rgb, vec3(3.)) * w; w *= .965; p += d; } c += r / 28. * uRay * vec3(1., .44, .2) * exp(-loin * 2.4) * mix(1., devant, .75); }
      if (uAube > 0.) c += devant * (vec3(1., .2, .03) * uAube * 2.2 * exp(-loin * 2.6 / (.35 + uAube)) + vec3(1., .5, .16) * uAube * uAube * 5. * exp(-loin * 2.2 / (.2 + uAube)) + vec3(1., .85, .65) * pow(uAube, 4.) * 14.);      // the day comes from it: red, then gold, then white
      vec2 q = (u - .5) * vec2(min(uL, 1.4), 1.); c *= 1. - .55 * (1. - uAube) * smoothstep(.35, 1.05, length(q));
      c = 1. - exp(-c); c = mix(c * 12.92, 1.055 * pow(max(c, vec3(1e-5)), vec3(1. / 2.4)) - .055, step(.0031308, c));
      float h = fract(sin(dot(gl_FragCoord.xy + uN, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor = vec4(mix(c + (h - .5) / 170., vec3(1.), uBlanc), 1.); }`, { m: { value: null }, b: { value: null }, g: { value: null }, uS: { value: new T.Vector2() }, uRay: { value: 0 }, uAube: { value: 0 }, uBlanc: { value: 0 }, uN: { value: 0 }, uL: { value: 1 } })
  let A = null, B = null, G = [], wh = ''
  function toiles() {      // the sizes follow the canvas, 2.6 million pixels at most (1.3 on a phone): there are four samples in each
    const w0 = toile.width, h0 = toile.height, c = w0 + 'x' + h0; if (c === wh) return; wh = c; libere()
    const k = Math.min(1, Math.sqrt((petit ? 1.3e6 : 2.6e6) / (w0 * h0))), w = Math.max(8, Math.round(w0 * k)), h = Math.max(8, Math.round(h0 * k)), o = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter }
    A = new T.WebGLRenderTarget(w, h, { ...o, samples: 4 }); B = new T.WebGLRenderTarget(w >> 1, h >> 1, { ...o, generateMipmaps: true, minFilter: 1008 }); for (let i = 1; i <= 7; i++) G.push(new T.WebGLRenderTarget(Math.max(2, w >> i), Math.max(2, h >> i), { ...o, depthBuffer: false }))
  }
  const libere = () => { for (const r of [A, B, ...G]) r?.dispose(); A = B = null; G = [] }, tire = (m, r) => { feuille.material = m; rendu.setRenderTarget(r); rendu.render(os, oc) }

  /* ---------- where it is seen from: the numbers of vise (one.js), One in the middle of the word, then of the arches ---------- */
  const oeil = new Float64Array(9), miroir = new T.PerspectiveCamera(); miroir.matrixAutoUpdate = miroir.matrixWorldAutoUpdate = false; miroir.layers.enable(1); const renverse = new T.Matrix4().makeScale(1, 1, -1)
  function cadre(n) {
    const { W, H, depart, mot, fin } = rail(), d = W / H < .9; voute(d); const vue = (c, az, el, w, h, x, y, f) => [...c, az, el, Math.log(Math.max(w / W, h / H)), x, y, f]
    // close to One as the arches strike, then far: a wide lens, low, the arches go by on both sides. Then slowly nearer, to its hand
    const nef = vue([0, 0, d ? 1330 : 1130], -90, 1.6, d ? 2150 : 4300, d ? 3300 : 2900, .5, d ? .5 : .5, d ? 50 : 54), main = vue([0, 0, d ? 1330 : 1190], -84, 1.2, d ? 1900 : 3300, d ? 3000 : 2720, .5, .5, 40)
    const e1 = adouci((n - 2.35) / 1.9), e2 = adouci((n - 5.3) / 3.3), e3 = adouci((n - 8.3) / 4.6), e4 = adouci((n - NOIR[1] + .5) / (FIN_N - NOIR[1] - .3)); for (let i = 0; i < 9; i++) oeil[i] = lerp(lerp(lerp(lerp(depart[i], mot[i], e1), nef[i], e2), main[i], e3), fin[i], e4)
    vise(cam, oeil, X, 0, 0); if (n < NOIR[1]) { cam.near = 90; cam.far = 45000; cam.updateProjectionMatrix() }      // the floor is seen from right under the camera to the horizon
  }

  /* ---------- One: folded, then the way of the film from the ring to the sink, then its hand up to the sky ---------- */
  const q = {}, JOINTS = Object.keys(plie)
  function geste(n, but) {      // but: the last pose of the film, when it is day
    const u = adouci(entre(DEPLIE, n)), leve = adouci((n - lerp(...DEPLIE, .5)) / 2.1), r = n < DEPLIE[0] ? null : chemin(), v = Math.min(1, u * 1.04), bas = adouci((n - NOIR[1] - .25) / 2.7)
    JOINTS.forEach((j, i) => { q[j] = r ? lerp(r.f[i](r.L * (1 - v)), haut[j], leve) : plie[j]; if (but && bas) q[j] = lerp(q[j], but[j], bas) }); return q
  }

  let n = 0, joue = false, fige = false, dehors = true, buzz = 0
  const soleil = new V3(), p = new V3()
  function allume(n) {
    const ronfle = 1 + .035 * Math.sin(n * 61) + .025 * Math.sin(n * 147), creux = 1 - .8 * sm(ENSEIGNE - .05, ENSEIGNE + .03, n) * (1 - sm(ENSEIGNE + .22, ENSEIGNE + .34, n)), sursaut = 1 + .9 * Math.exp(-Math.max(0, n - ENSEIGNE - .3) * 1.7) * +(n > ENSEIGNE + .22), donne = 1 - .88 * sm(SOLEIL[0] + .5, SOLEIL[1], n)      // One gives its light to the sun as well
    const dit = [frappe(n, NOIR[0], BASE), frappe(n, 1.35, ARC), frappe(n, 2, NET), frappe(n, 2.14, NET), frappe(n, 2.28, NET)].map(v => v * ronfle * creux * sursaut * donne * .8)
    LIENS.forEach((l, i) => { l.m.material.uniforms.uI.value = dit[i]; l.m.matrix.copy(LI[l.k].BL); l.m.matrixWorldNeedsUpdate = true })
    const mot = [frappe(n, 2.55, ARC), frappe(n, 2.75, FATIGUE)].map((v, i) => v * ronfle * (n < ENSEIGNE + .11 * i ? 1 : Math.exp(-(n - ENSEIGNE - .11 * i) * 26)) * .62); LETTRES.forEach((l, i) => { l.m.uniforms.uI.value = mot[i]; l.g.visible = n < ENSEIGNE + 1 })
    POINTS.forEach((o, i) => { const a = L.uPt.value[i], c = L.uPc.value[i]; if (o.lettre !== undefined) { p.copy(o.p); a.set(p.x, p.y - 60, p.z, mot[o.lettre] * .2); c.set(...BLANC) } else { p.copy(o.p).applyMatrix4(LI[LIENS[o.i].k].BL); a.set(p.x, p.y - 55, p.z, dit[o.i] * .075); c.set(...ORANGE) } })
    // the hand is where they all go
    soleil.copy(prise()); soleil.z += 70; const ne = sm(SOLEIL[0] + .3, SOLEIL[1] + .1, n), lv = entre(LEVER, n); soleil.z += 2100 * lv ** 2.4; const calme = 1 + .02 * Math.sin(n * 9), force = ne * calme * (1 + 1.6 * Math.exp(-(((n - SOLEIL[1] - .05) / .13) ** 2)) + 5 * lv ** 2)
    astre.visible = ne > 0; astre.position.copy(soleil); astre.scale.setScalar(52 * ne ** .6 * (1 + 1.6 * lv)); astre.material.uniforms.uI.value = 5 * force; L.uSol.value.set(soleil.x, soleil.y, soleil.z, 2.6 * force)
    sol.material.uniforms.uMot.value = 1 - sm(ENSEIGNE, NEF[0] + 1, n)
    ARCHES.forEach((a, i) => {
      const v = frappe(n, a.de, i % 3 === 1 ? ARC : NET) * (1 + .02 * Math.sin(n * 70 + i * 2)), c = clamp((n - a.va) / .62, 0, 1), k = 1 - c * c * (3 - 2 * c) * .985, f = v * (c < 1 ? 1 + 1.4 * c * c : 0) * .42, onde = 1 + .5 * Math.exp(-(((n - 9 - (NA - i) * .06) / .16) ** 2))      // onde: a wave runs along them as One stands up
      a.m.visible = c < 1 && n > a.de; a.m.material.uniforms.uI.value = f * onde; a.m.scale.setScalar(k); a.m.position.set(lerp(soleil.x, X, k), lerp(soleil.y, a.y, k), lerp(soleil.z, 0, k)); const g = a.m.material.uniforms.uC.value; L.uAr.value[i].set(a.m.position.x, a.m.position.y, a.m.position.z + a.h * k, a.R * k); L.uAc.value[i].copy(g).multiplyScalar(f * onde * .3)
    })
    ecran.uniforms.uRay.value = 1.5 * ne; ecran.uniforms.uAube.value = lv ** 1.3; ecran.uniforms.uBlanc.value = sm(.72, .98, lv)
  }

  /* ---------- the night takes the robot out of the film's scene, with its lights, and gives it back ---------- */
  function entrer() { if (!dehors) return; dehors = false; for (const l of LOTS) nuit.add(l); habille(NUIT) }
  function sortir() { if (dehors) return; dehors = true; for (const l of LOTS) monde.add(l); habille(JOUR); niveler(niveau()); libere(); wh = '' }
  function nuitee(n) {
    entrer(); toiles(); cadre(n); place(geste(n), X); allume(n)
    const w = A.width, h = A.height; pous.material.uniforms.uT.value = n; pous.material.uniforms.uH.value = h; ecran.uniforms.uL.value = w / h
    // what the floor shows: the same scene from under it, in the same place of the screen
    miroir.projectionMatrix.copy(cam.projectionMatrix); miroir.projectionMatrixInverse.copy(cam.projectionMatrixInverse); miroir.matrixWorld.multiplyMatrices(renverse, cam.matrixWorld); miroir.matrixWorldInverse.copy(miroir.matrixWorld).invert()
    const tm = rendu.toneMapping, sh = rendu.shadowMap.enabled; rendu.toneMapping = T.NoToneMapping; rendu.setClearColor(0, 0); niveler(1)
    sol.visible = pous.visible = false; habille(REFLET); rendu.setRenderTarget(B); rendu.render(nuit, miroir); habille(NUIT); niveler(niveau()); sol.visible = pous.visible = true
    sol.material.uniforms.uR.value = B.texture; sol.material.uniforms.uT.value.set(w, h); rendu.setRenderTarget(A); rendu.render(nuit, cam)
    let s = A; for (const [i, g] of G.entries()) { baisse.uniforms.m.value = s.texture; baisse.uniforms.d.value.set(.5 / s.width * (i ? 2 : 1), .5 / s.height * (i ? 2 : 1)); baisse.uniforms.k.value = i ? 1e3 : 14; tire(baisse, g); s = g }
    rendu.autoClear = false; for (let i = G.length - 1; i > 0; i--) { monte.uniforms.m.value = G[i].texture; monte.uniforms.d.value.set(1 / G[i].width, 1 / G[i].height); monte.uniforms.k.value = .92; tire(monte, G[i - 1]) } rendu.autoClear = true
    p.copy(soleil).project(cam); const e = ecran.uniforms; e.uS.value.set((p.x + 1) / 2, (p.y + 1) / 2); e.m.value = A.texture; e.b.value = G[0].texture; e.g.value = G[2].texture; e.uN.value = (n * 60 | 0) % 97; tire(ecran, null)
    rendu.toneMapping = tm; rendu.setClearColor(0, 0)
  }

  return {
    get joue() { return joue }, get n() { return n }, get nuit() { return joue && n < NOIR[1] },
    lance() { n = 0; joue = true; fige = false }, montre(x) { n = x; joue = fige = true },
    // whoever scrolls wants the page: it is day at once
    avance(dt, presse, passe) { if (fige) return; if (passe) n = FIN_N; else { n += dt; if (presse && n < NOIR[1]) n = NOIR[1] } if (n >= FIN_N) { n = FIN_N; joue = false } },
    // the words of the film, by its own clock (data-de in index.html): the line under the sign, then the last ones
    mots() { return n < 3.4 ? 0 : n < 5.1 ? Math.min(6.25, 3.6 + n - 3.4) : n < NOIR[1] ? Math.min(6.65, 6.3 + n - 5.1) : 17.7 + Math.max(0, n - NOIR[1] - 1.7) * .9 },
    image() { voile.style.opacity = 0; nuitee(n) },
    // the day: One where the film ends. The kitchen comes up around it while its arm comes down
    matin(qF, x) { sortir(); cadre(n); voile.style.opacity = 1 - sm(NOIR[1], NOIR[1] + 1, n); place(geste(n, qF), x); jour(1 - adouci((n - NOIR[1] - .1) / 2.1)) },
    fini() { sortir(); voile.style.opacity = 0 },
  }
}
