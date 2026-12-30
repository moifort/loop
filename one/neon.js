// The second opening of the home page, asked for with ?v2 (heylino.ai/?v2): a product is unveiled, by night. n is its clock, in seconds.
// Black. Three close shots: a thread of light flickers in the frosted body of One, then runs along it, its arm, its base. Black, « Voici ». « One » strikes as a neon sign, the robot is its O. Arches of light
// strike one after the other up to the visitor, One unfolds under them and raises its hand; they all close on it. Everything goes out. Then the light bursts out of its hand and draws a whole house around it, and the page stays there.
// Drawn on the film's own canvas, with a pipeline of its own: the picture in light values, its reflection on the floor, a glow, then the screen
const PLANS = [2.75, 4.1, 5.35], VOICI = [5.55, 6.5], ALLUME = 6.65, ENSEIGNE = 10.3, NEF = [10.7, 12.9], DEPLIE = [11.5, 15.1], SOLEIL = [15.15, 16.75], ECLAT = 17.75, MAISON = [18.5, 20.9], MOTS = 20.6, FIN_N = 25.5
const NP = 18, NA = 12, ORANGE = [1, .15, .022], BLANC = [1, .74, .52], OR = [1, .36, .1]

/* ---------- a tube that strikes: it blinks, [on, off, how bright] in seconds from its start, then it stays ---------- */
const vif = Infinity, BASE = [[0, .05, .35], [.3, .4, .6], [.78, vif, 1]], ARC = [[0, .07, .5], [.42, vif, 1]], NET = [[0, .05, .5], [.2, vif, 1]], FATIGUE = [[0, .06, .4], [.35, .47, .7], [.8, 1.28, .9], [1.38, vif, 1]]      // FATIGUE: the last letter, which takes its time
const frappe = (n, de, l) => { const x = n - de; if (x < 0) return 0; let v = 0; for (const [a, b, k] of l) if (x >= a) v = x < b ? k * (.8 + .2 * Math.exp(-(x - a) * 9)) : k * Math.exp(-(x - b) * 34); const z = l.at(-1)[0]; return x < z ? v : v * (1 + .5 * Math.exp(-(x - z) * 5)) }

/* ---------- the thread of light in One, from the back of its base to its wrist, in its rest pose: straight lines and arcs, [link, ...]. s: how far along, in mm ---------- */
const rad = Math.PI / 180, FIL = [], arc = (l, cz, a0, a1, cx = 0, R = 261) => FIL.push({ l, cx, cz, R, a0: a0 * rad, a1: a1 * rad, L: R * Math.abs(a1 - a0) * rad }), droit = (l, x0, z0, x1, z1) => FIL.push({ l, p: [x0, z0, x1, z1], L: Math.hypot(x1 - x0, z1 - z0) })
droit('chassis', -232, 84, 31, 84); arc('chassis', 174, -90, -30, 31, 90); droit('chassis', 109, 129, 226, 331.5); arc('chassis', 462, -30, 91); arc('s2_1', 984, -89, -181); arc('s3_1', 984, 181, 89); droit('bras', 0, 1245, 190, 915.9); droit('avant_bras', 190, 915.9, 360, 1210.4)
{ let s = 0; for (const f of FIL) { f.s = s; s += f.L } }
const LONG = FIL.at(-1).s + FIL.at(-1).L, SOCLE = FIL[2].s, BRAS = FIL[6].s
const auFil = s => { const f = FIL.findLast(f => s >= f.s) || FIL[0], u = Math.min(1, Math.max(0, (s - f.s) / f.L)); if (f.p) return [f.l, f.p[0] + (f.p[2] - f.p[0]) * u, f.p[1] + (f.p[3] - f.p[1]) * u]; const a = f.a0 + (f.a1 - f.a0) * u; return [f.l, f.cx + f.R * Math.cos(a), f.cz + f.R * Math.sin(a)] }

/* ---------- the light around, worked out at each point: the nearest point of each arch, a few points along the threads, what One holds in its hand ---------- */
const LUM = `
uniform vec4 uPt[${NP}]; uniform vec3 uPc[${NP}]; uniform vec4 uAr[${NA}]; uniform vec3 uAc[${NA}]; uniform vec4 uSol; uniform vec3 uSc;
void source(vec3 Q, vec3 c, float doux, vec3 P, vec3 N, vec3 V, float n, inout vec3 D, inout vec3 S) { vec3 L = (Q - P) / 1000.; float d2 = dot(L, L); L /= sqrt(d2) + 1e-4; vec3 e = c / (d2 + doux); float l = dot(N, L); D += e * clamp(l * .85 + .15, 0., 1.); S += e * pow(max(dot(N, normalize(L + V)), 0.), n) * step(0., l); }
void eclaire(vec3 P, vec3 N, vec3 V, float n, inout vec3 D, inout vec3 S) {
  for (int i = 0; i < ${NP}; i++) if (uPt[i].w > 0.) source(uPt[i].xyz, uPc[i] * uPt[i].w, .012, P, N, V, n, D, S);
  for (int i = 0; i < ${NA}; i++) if (uAc[i].x > 0.) { vec4 a = uAr[i]; vec2 q = P.xz - a.xz; q = q.y < 0. ? vec2(q.x < 0. ? -a.w : a.w, max(q.y, -a.z)) : normalize(q + vec2(0., 1e-3)) * a.w; source(vec3(a.x + q.x, a.y, a.z + q.y), uAc[i], .5, P, N, V, n, D, S); }
  if (uSol.w > 0.) source(uSol.xyz, uSc * uSol.w, .02, P, N, V, n, D, S);
}`

export async function lire() {      // what the night is made of: the frosted skin (source/neon/peau.py) and the points of the house (source/neon/maison.mjs)
  const lit = async u => { const r = await fetch(u); if (!r.ok) throw Error(u); return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() }
  const [peau, maison] = await Promise.all([lit('peau.bin'), lit('maison.bin')]), n = new Uint32Array(peau, 0, 1)[0]; let o = 4 + n
  return { maison: new Int16Array(maison), peau: JSON.parse(new TextDecoder().decode(new Uint8Array(peau, 4, n))).map(p => { const v = new Int16Array(peau, o, p.nv * 4), k = new Int8Array(peau, o += p.nv * 8, p.nv * 4), i = new Uint16Array(peau, o += p.nv * 4, p.ni); o += p.ni * 2; o += -o & 3; return { ...p, v, k, i } }) }
}

export default function ({ T, rendu, toile, cam, monde, LOTS, LI, C, nomL, W0, place, vise, niveler, niveau, peau, maison, lettres: LET, RG, EP, LN, BAS, plie, chemin, haut, fin: FINI, rail, prise, X, petit, orbite, voici }) {
  const { clamp, lerp } = T.MathUtils, V3 = T.Vector3, M4 = T.Matrix4, sm = (a, b, t) => T.MathUtils.smoothstep(t, a, b), adouci = u => { u = clamp(u, 0, 1); return u * u * u * (u * (u * 6 - 15) + 10) }, entre = ([a, b], n) => clamp((n - a) / (b - a), 0, 1)
  const nuit = new T.Scene(), vec = (n, k) => Array.from({ length: n }, () => new k()), L = { uPt: { value: vec(NP, T.Vector4) }, uPc: { value: vec(NP, V3) }, uAr: { value: vec(NA, T.Vector4) }, uAc: { value: vec(NA, V3) }, uSol: { value: new T.Vector4() }, uSc: { value: new V3(...OR) } }

  /* ---------- what is left of the real robot under its skin: the hand, the lidar and the red button. Seen in the floor its faces turn the other way (miroir) ---------- */
  const visible = b => { const l = LI[b.l].n; return b.f === 'lidar' || b.f === 'arret_urgence' || /^(poignet|paume|doigt)$/.test(l) && !/^(cables|visserie|capot)/.test(b.f) }, CACHES = C.filter(b => !visible(b)), rien = new M4().makeScale(0, 0, 0)
  const robe = miroir => LOTS.map(l => { const m = new T.MeshStandardMaterial({ side: miroir ? T.BackSide : T.FrontSide }), metal = l.material.metalness > .5; m.onBeforeCompile = s => {
    Object.assign(s.uniforms, L); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 lum; varying float vLum;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLum = lum.y;')
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vLum;' + LUM).replace('#include <opaque_fragment>', `
      vec3 N = normalize(normal) * mat3(viewMatrix) * ${miroir ? '-1.' : '1.'}, P = -vViewPosition * mat3(viewMatrix) + cameraPosition, V = normalize(cameraPosition - P), D = vec3(0.), S = vec3(0.); eclaire(P, N, V, ${metal ? '26.' : '48.'}, D, S);
      float bord = pow(1. - clamp(dot(N, V), 0., 1.), 3.); outgoingLight = (diffuseColor.rgb * D * ${metal ? '.22' : '.3'} + S * ${metal ? '.55' : '.3'} + D * bord * .3) * mix(.25, 1., vLum);
      #include <opaque_fragment>`)
  }; m.customProgramCacheKey = () => 'nuit' + miroir + metal; return m })
  const JOUR = LOTS.map(l => l.material), NUIT = robe(false), REFLET = robe(true), habille = M => LOTS.forEach((l, i) => l.material = M[i])

  /* ---------- frosted glass with a thread of light in it. The thread is not drawn: at each pixel the look goes on into the body down to the plane of the thread, and how far it passes from it gives the light, blurred by the frost.
     uA, uB: the lines and arcs of the thread. uDe, uA1: where it is lit, from and to, in mm along it. uPulse: a brighter drop that runs on it. uSens: -1 in the floor, where the faces turn the other way. uBord: the white light of a studio, that only draws the edges of the glass ---------- */
  const NF = 5, commun = { ...L, uDe: { value: 0 }, uA1: { value: 1e5 }, uPulse: { value: new T.Vector2(-1e4, 0) }, uSens: { value: 1 }, uBord: { value: 0 } }
  const traits = l => { const A = vec(NF, T.Vector4), B = vec(NF, T.Vector4); l.forEach((f, i) => { if (f.p) { A[i].set(...f.p); B[i].set(0, f.s, f.L, 1) } else { A[i].set(f.cx, f.cz, (f.a0 + f.a1) / 2, Math.abs(f.a1 - f.a0) / 2); B[i].set(f.R, f.s, f.L, Math.sign(f.a1 - f.a0)) } }); return { uA: { value: A }, uB: { value: B }, uN: { value: l.length } } }
  const givre = (l, o = {}) => new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...commun, ...traits(l), uI: { value: 0 }, uC: { value: new V3(...ORANGE) }, uY: { value: 0 }, uFlou: { value: 1 }, uCorps: { value: .16 }, uDedans: { value: 1 }, uPlein: { value: 0 }, ...o },
    vertexShader: 'varying vec3 vL, vP, vN; varying vec3 vO; void main() { vL = position; vec4 p = modelMatrix * vec4(position, 1.); vP = p.xyz; vN = mat3(modelMatrix) * normal; vO = (cameraPosition - modelMatrix[3].xyz) * mat3(modelMatrix); gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: LUM + `
    uniform vec4 uA[${NF}], uB[${NF}]; uniform int uN; uniform float uSens, uBord, uDe, uA1, uI, uY, uFlou, uCorps, uDedans, uPlein; uniform vec2 uPulse; uniform vec3 uC; varying vec3 vL, vP, vN, vO;
    float hach(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
    float bruit(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(hach(i), hach(i + vec3(1, 0, 0)), f.x), mix(hach(i + vec3(0, 1, 0)), hach(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hach(i + vec3(0, 0, 1)), hach(i + vec3(1, 0, 1)), f.x), mix(hach(i + vec3(0, 1, 1)), hach(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
    vec2 fil(vec2 q) { vec2 r = vec2(1e4, 0.); for (int i = 0; i < ${NF}; i++) { if (i >= uN) break; vec4 a = uA[i], b = uB[i]; vec2 p; float u;
        if (b.x > 0.) { float w = mod(atan(q.y - a.y, q.x - a.x) - a.z + 3.14159265, 6.2831853) - 3.14159265; w = clamp(w, -a.w, a.w); p = a.xy + b.x * vec2(cos(a.z + w), sin(a.z + w)); u = .5 + .5 * b.w * w / a.w; }
        else { vec2 d = a.zw - a.xy; u = clamp(dot(q - a.xy, d) / dot(d, d), 0., 1.); p = a.xy + d * u; }
        float d = distance(q, p); if (d < r.x) r = vec2(d, b.y + u * b.z); } return r; }
    float allume(float s) { return smoothstep(uDe - 45., uDe + 5., s) * (1. - smoothstep(uA1 - 5., uA1 + 45., s)); }
    void main() { if (gl_FrontFacing == uSens < 0.) discard; vec3 V = normalize(cameraPosition - vP), N = normalize(vN); vec3 r = normalize(vL - vO); float pres = 1. - smoothstep(.5, 2.2, length(fwidth(vL))), grain = pres * (bruit(vL * 1.7) - .5);
      N = normalize(N + pres * .11 * (vec3(bruit(vL * .9), bruit(vL * .9 + 31.), bruit(vL * .9 + 67.)) - .5));
      float t = clamp((uY - vL.y) / (abs(r.y) < 1e-3 ? 1e-3 : r.y), 0., 170.); vec3 Q = vL + r * t; vec2 f = fil(Q.xz); float d = length(vec2(f.x, Q.y - uY)) / uFlou, nv = clamp(dot(N, V), 0., 1.);
      vec2 g = fil(vL.xz); float a = allume(f.y), goutte = uPulse.y * exp(-pow((f.y - uPulse.x) / 70., 2.)), k = uI * a + goutte, kb = uI * allume(g.y) + uPulse.y * exp(-pow((g.y - uPulse.x) / 130., 2.));
      vec3 o = vec3(0.); o += k * (vec3(1., .72, .47) * 2.7 * exp(-d * d / 42.) + uC * 3.1 * exp(-d * d / 210.) + uC * .62 * exp(-d * d / 1000.)) * (1. + .3 * grain);
      o += kb * uC * (.07 + .2 * pow(1. - nv, 2.2)) * exp(-g.x / 95.) * (1. + .5 * grain); o *= uDedans; o += uPlein * uI * uC * 2.2;
      vec3 D = vec3(0.), S = vec3(0.); eclaire(vP, N, V, 22., D, S); o += uCorps * D * (.55 + .6 * pow(1. - nv, 3.)) + S * .22; float haut = .35 + .65 * clamp(N.z * .8 + .35, 0., 1.); o += uBord * vec3(.86, .93, 1.) * haut * (.9 * pow(1. - nv, 2.6) + .1 + (1. - uDedans) * .3 * clamp(N.z * .5 + .6, 0., 1.)) * uCorps * 4. * (1. + .5 * grain);
      gl_FragColor = vec4(o, 1.); }` })
  const G = p => { const g = new T.BufferGeometry(), x = new Float32Array(p.nv * 3); for (let i = 0; i < p.nv; i++) for (let k = 0; k < 3; k++) x[i * 3 + k] = p.v[i * 4 + k] / 20; g.setAttribute('position', new T.BufferAttribute(x, 3)); g.setAttribute('normal', new T.BufferAttribute(p.k, 4, true)); g.setIndex(new T.BufferAttribute(p.i, 1)); return g }
  const GENRE = { peau: {}, base: { uFlou: { value: 1.7 } }, fente: { uPlein: { value: .3 }, uDedans: { value: 0 } }, joint: { uDedans: { value: 0 }, uCorps: { value: .34 } }, roue: { uDedans: { value: 0 }, uCorps: { value: .11 } }, dessous: { uDedans: { value: 0 }, uCorps: { value: .03 } } }
  const PEAU = peau.map(p => { const m = new T.Mesh(G(p), givre(FIL.filter(f => f.l === p.l || p.l === 'poignet' && f.l === 'avant_bras'), { ...GENRE[p.m], uY: { value: /bras/.test(p.l) ? -6 : 0 } })); m.matrixAutoUpdate = m.frustumCulled = false; m.userData = { k: nomL[p.l], n: p.l, inv: W0[nomL[p.l]].clone().invert() }; nuit.add(m); return m })
  // the n and the e are of the same glass, their thread is white
  const LETTRES = LET.map((m, i) => { const e = EP / 2, H = 2 * RG.R, Ro = LN / 2, R = (RG.R + RG.r) / 2, l = i ? [{ cx: RG.R, cz: RG.R, R, a0: 3 * rad, a1: 312 * rad, s: 0, L: 1 }, { p: [RG.R - R + 6, RG.R, RG.R + R - 6, RG.R], s: 0, L: 1 }] : [{ p: [e, e, e, H - e], s: 0, L: 1 }, { cx: Ro, cz: H - Ro, R: Ro - e, a0: 0, a1: 160 * rad, s: 0, L: 1 }, { p: [LN - e, H - Ro, LN - e, e], s: 0, L: 1 }]
    const o = new T.Mesh(m.geometry, givre(l, { uC: { value: new V3(1, .6, .36) }, uDe: { value: -1e4 }, uPulse: { value: new T.Vector2(-1e4, 0) } })); o.position.set(X + m.position.x, 0, BAS); o.frustumCulled = false; nuit.add(o); return o })
  // what lights the floor and the rest of One: points along the threads
  const POINTS = Array.from({ length: 14 }, (_, i) => { const s = (i + .5) / 14 * LONG, [l, x, z] = auFil(s); return { s, k: nomL[l], p: new V3(x, 0, z).applyMatrix4(W0[nomL[l]].clone().invert()), n: l } })
  LET.forEach((m, i) => { for (const [x, z] of i ? [[300, 300]] : [[48, 300], [490, 300]]) POINTS.push({ lettre: i, p: new V3(X + m.position.x + x, 0, BAS + z) }) })

  /* ---------- the arches: half a circle, the floor makes the other half. On an upright screen they stand on legs, narrower and taller. The far ones strike first ---------- */
  const verre = c => new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { uI: { value: 0 }, uC: { value: new V3(...c) } }, vertexShader: 'varying vec3 vN, vP; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); vP = p.xyz; vN = normalMatrix * normal; gl_Position = projectionMatrix * p; }',
    fragmentShader: 'uniform float uI; uniform vec3 uC; varying vec3 vN, vP; void main() { float f = abs(dot(normalize(vN), normalize(vP))); gl_FragColor = vec4(uI * (uC * (1.6 + 3.4 * f * f) + vec3(1., .72, .5) * .5 * pow(f, 5.)), 1.); }' })
  let ARCHES = [], debout = null
  const voute = d => { if (d === debout) return; debout = d; for (const a of ARCHES) { nuit.remove(a.m); a.m.geometry.dispose() }
    const R = d ? 1120 : 2320, h = d ? 1500 : 0, l = []; if (h) for (let i = 0; i < 8; i++) l.push([R, 0, h * i / 8]); for (let i = 0; i <= 64; i++) l.push([R * Math.cos(i / 64 * Math.PI), 0, h + R * Math.sin(i / 64 * Math.PI)]); if (h) for (let i = 7; i >= 0; i--) l.push([-R, 0, h * i / 8])
    const g = new T.TubeGeometry(new T.CatmullRomCurve3(l.map(p => new V3(...p))), 120, 11, 8, false)
    ARCHES = Array.from({ length: NA }, (_, i) => { const y = 1350 * (8 - i) + 700, m = new T.Mesh(g, verre(BLANC)); m.frustumCulled = false; m.material.uniforms.uC.value.lerp(new V3(...ORANGE), sm(-1500, 9000, y)); nuit.add(m); return { m, y, R, h, de: NEF[0] + (NEF[1] - NEF[0]) * Math.pow(i / (NA - 1), .72), va: SOLEIL[0] + (SOLEIL[1] - SOLEIL[0] - .62) * (1 - i / (NA - 1)) } }) }
  const astre = new T.Mesh(new T.SphereGeometry(1, 40, 24), new T.ShaderMaterial({ uniforms: { uI: { value: 0 } }, vertexShader: 'varying vec3 vN, vP; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); vP = p.xyz; vN = normalMatrix * normal; gl_Position = projectionMatrix * p; }', fragmentShader: 'uniform float uI; varying vec3 vN, vP; void main() { float f = abs(dot(normalize(vN), normalize(vP))); gl_FragColor = vec4(uI * mix(vec3(1., .16, .02), vec3(1., .44, .13), f), 1.); }' })); astre.frustumCulled = false; nuit.add(astre)

  /* ---------- the house: its frame is neon too, one tube after the other from the floor to the ridge; what stands in its rooms is made of points, which come out of the hand of One ---------- */
  const HX = 4300, Y0 = -760, Y1 = 2750, E1 = 2620, SO = 4250, FA = 6750
  const corde = (() => {      // each tube: from, to, when it starts (0 to 1 over MAISON), white (1) or orange (0), its radius
    const l = [], t = (a, b, de, c = 1, r = 9) => l.push([a, b, de, c, r]), toit = x => SO + (FA - SO) * (1 - Math.abs(x) / HX)
    for (const y of [Y0, Y1]) { const d = y > 0 ? .08 : 0, c = y > 0 ? .25 : 1, r = y > 0 ? 7 : 12; for (const s of [-1, 1]) { t([0, y, 6], [s * HX, y, 6], d, c, r); t([s * HX, y, 6], [s * HX, y, SO], d + .3, c, r); t([s * HX, y, SO], [0, y, FA], d + .62, c, r); t([s * HX, y, E1], [0, y, E1], d + .42, c, r * .8) } }
    for (const s of [-1, 1]) { t([s * HX, Y0, 6], [s * HX, Y1, 6], .22, .4, 7); t([s * HX, Y0, SO], [s * HX, Y1, SO], .55, .4, 7); t([s * HX, Y0, E1], [s * HX, Y1, E1], .5, .3, 6) } t([0, Y0, FA], [0, Y1, FA], .84, .6, 9)
    for (const x of [1500, -1250]) { t([x, Y1, 6], [x, Y1, E1], .4, .1, 6); t([x, Y0, E1], [x, Y1, E1], .5, .1, 5) } for (const x of [900, -1400]) t([x, Y1, E1], [x, Y1, toit(x)], .6, .1, 6)
    const fen = (x, z, w, h, de) => { const y = Y1 - 4, p = [[x, y, z], [x + w, y, z], [x + w, y, z + h], [x, y, z + h]]; p.forEach((a, i) => t(a, p[(i + 1) % 4], de, .55, 5)); t([x + w / 2, y, z], [x + w / 2, y, z + h], de + .03, .55, 4) }; fen(-3300, 1150, 1150, 1050, .62); fen(-560, 1150, 900, 1050, .66); fen(-330, 4650, 660, 800, .8); fen(2350, 3500, 900, 800, .74)
    t([1900, Y0 + 900, toit(1900)], [1900, Y0 + 900, toit(1900) + 1050], .8, .8, 8); t([2450, Y0 + 900, toit(2450)], [2450, Y0 + 900, toit(1900) + 1050], .8, .8, 8); t([1900, Y0 + 900, toit(1900) + 1050], [2450, Y0 + 900, toit(1900) + 1050], .9, .8, 8)      // the chimney
    const N = 6, V = [], K = [], U = [], I = [], a = new V3(), b = new V3(), d = new V3(), u = new V3(), w = new V3(), n = new V3()
    for (const [A, B, de, c, r] of l) { a.set(...A); b.set(...B); d.subVectors(b, a).normalize(); u.set(0, 0, 1); if (Math.abs(d.z) > .9) u.set(0, 1, 0); w.crossVectors(d, u).normalize(); u.crossVectors(w, d); const o = V.length / 3; for (const [e, q] of [[a, 0], [b, 1]]) for (let i = 0; i < N; i++) { const x = i / N * 2 * Math.PI; n.copy(u).multiplyScalar(Math.cos(x)).addScaledVector(w, Math.sin(x)); V.push(e.x + n.x * r, e.y + n.y * r, e.z + n.z * r); K.push(n.x, n.y, n.z); U.push(q, de, c) } for (let i = 0; i < N; i++) { const j = (i + 1) % N; I.push(o + i, o + j, o + N + i, o + j, o + N + j, o + N + i) } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(V), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(K), 3)); g.setAttribute('aU', new T.BufferAttribute(new Float32Array(U), 3)); g.setIndex(new T.BufferAttribute(new Uint16Array(I), 1))
    const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { uT: { value: 0 }, uI: { value: 1 } }, vertexShader: 'attribute vec3 aU; varying vec3 vN, vP, vU; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); vP = p.xyz; vN = normalMatrix * normal; vU = aU; gl_Position = projectionMatrix * p; }',
      fragmentShader: `uniform float uT, uI; varying vec3 vN, vP, vU; void main() { float t = (uT - vU.y) / .2, bout = 1. - smoothstep(-.02, .0, vU.x - t); if (bout <= 0.) discard; float x = (uT - vU.y - .2) * 9., cl = x < 0. ? .75 : x < .5 ? .25 : 1. + .8 * exp(-(x - .5) * 1.6), f = abs(dot(normalize(vN), normalize(vP)));
        float tete = 5. * exp(-pow((vU.x - t) * 14., 2.)) * step(vU.x, t) * step(t, 1.2); vec3 c = mix(vec3(${ORANGE}), vec3(${BLANC}), vU.z); gl_FragColor = vec4(uI * (c * (1. + 2.4 * f * f) * cl * mix(.34, .95, vU.z) + vec3(1., .5, .2) * tete), 1.); }` })); m.position.x = X; m.frustumCulled = false; nuit.add(m); return m
  })()
  const poudre = (() => { const N = maison.length / 4, p = new Float32Array(N * 3), h = new Float32Array(N * 4); let g = 7; const al = () => (g = g * 16807 % 2147483647) / 2147483647; for (let i = 0; i < N; i++) { for (let k = 0; k < 3; k++) p[i * 3 + k] = maison[i * 4 + k] + (k ? 0 : X); const z = al() * 2 - 1, a = al() * 6.2832, r = Math.sqrt(Math.max(0, 1 - z * z)); h.set([r * Math.cos(a), r * Math.sin(a), z, al()], i * 4) }
    const g0 = new T.BufferGeometry(); g0.setAttribute('position', new T.BufferAttribute(p, 3)); g0.setAttribute('aH', new T.BufferAttribute(h, 4))
    const m = new T.Points(g0, new T.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { uT: { value: 0 }, uS: { value: new V3() }, uH: { value: 900 }, uK: { value: 1 } }, vertexShader: `attribute vec4 aH; uniform float uT, uH, uK; uniform vec3 uS; varying vec3 vC;
      void main() { float a = fract(aH.w * 7.31), b = fract(aH.w * 23.7), t = uT; vec3 q = position - uS; float loin = length(q) / 5200.;
        float e = 1. - exp(-t * (1.6 + 1.6 * a)); vec3 p = aH.xyz * (300. + 4300. * b * sqrt(a)) * e; float w = (1.9 * t + 1.2 * b) * exp(-t * .35) * (1. - .4 * b); p.xy = mat2(cos(w), sin(w), -sin(w), cos(w)) * p.xy; p.z += 260. * sin(t * 1.7 + aH.w * 40.) * e; p += uS; p.z = abs(p.z - 20.) + 20.;
        float de = .85 + .95 * loin + .55 * a, u = clamp((t - de) / 1.25, 0., 1.); u = u * u * u * (u * (u * 6. - 15.) + 10.); p = mix(p, position, u);
        vec4 v = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * v; float vol = 1. - u, chaud = exp(-t * 1.5); vec3 c = mix(vec3(${ORANGE}) * 1.4, vec3(1., .52, .24), b * .75); c = mix(c, vec3(1., .7, .42), chaud);
        float eclat = 1. + 1.6 * exp(-pow((t - de - 1.25) / .16, 2.)); vC = c * (1. + .15 * vol + 1.1 * chaud) * (.5 + a) * eclat * uK * step(0., t); gl_PointSize = clamp((8. + 9. * vol * b * b + 3. * chaud) * uH / -v.z * 1.75, 1.3, 12.); }`,
      fragmentShader: 'varying vec3 vC; void main() { float d = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(vC * pow(max(0., 1. - d), 1.5), 0.); }' })); m.frustumCulled = false; nuit.add(m); return m })()

  // dust in the air: it is only seen where there is light
  const pous = (() => { const N = petit ? 260 : 520, p = new Float32Array(N * 3); let g = 7; const h = () => (g = g * 16807 % 2147483647) / 2147483647; for (let i = 0; i < N; i++) { p[i * 3] = X + (h() - .5) * 5200; p[i * 3 + 1] = (h() - .45) * 5200; p[i * 3 + 2] = h() * 3000 }
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(p, 3)); const m = new T.Points(G, new T.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { ...L, uT: { value: 0 }, uH: { value: 1000 } },
      vertexShader: LUM + 'uniform float uT, uH; varying vec3 vC; void main() { vec3 p = position; float k = fract(position.x * .137 + position.y * .071); p += 60. * vec3(sin(uT * .31 + k * 40.), cos(uT * .27 + k * 70.), sin(uT * .23 + k * 90.)); vec3 D = vec3(0.), S = vec3(0.); vec4 v = viewMatrix * vec4(p, 1.); eclaire(p, normalize(cameraPosition - p), normalize(cameraPosition - p), 1., D, S); vC = min(D * .06, vec3(1.4)) * (.4 + k); gl_Position = projectionMatrix * v; gl_PointSize = clamp((2. + 3. * k) * uH / -v.z * 1.6, 1., 9.); }',
      fragmentShader: 'varying vec3 vC; void main() { float d = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(vC * pow(max(0., 1. - d), 2.), 0.); }' })); m.frustumCulled = false; nuit.add(m); return m })()

  /* ---------- the floor: black and waxed. What stands on it is seen in it, less and less sharp, and the light spreads on it a little. uMot: under words the reflection dies away. uOnde: the wave of the burst, how far and how strong ---------- */
  const sol = new T.Mesh(new T.PlaneGeometry(90000, 90000), new T.ShaderMaterial({ uniforms: { ...L, uR: { value: null }, uT: { value: new T.Vector2() }, uX: { value: X }, uMot: { value: 1 }, uOnde: { value: new T.Vector2() } }, vertexShader: 'varying vec3 vM; void main() { vec4 p = modelMatrix * vec4(position, 1.); vM = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: LUM + `uniform sampler2D uR; uniform vec2 uT, uOnde; uniform float uX, uMot; varying vec3 vM;
    void main() { vec2 u = gl_FragCoord.xy / uT; vec3 V = normalize(cameraPosition - vM), r = vec3(0.); float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), p = 0.;
      for (int i = 0; i < 7; i++) { float k = (float(i) - 3. + a - .5) / 3.5, w = 1. - abs(k) * .55; r += w * textureLod(uR, u + vec2(0., k * .017), 1. + 1.6 * abs(k)).rgb; p += w; }
      float f = mix(.16, .62, pow(1. - clamp(V.z, 0., 1.), 4.)) * mix(1., .05 + .95 * smoothstep(-2000., -300., vM.y), uMot); vec3 D = vec3(0.), S = vec3(0.); eclaire(vM, vec3(0., 0., 1.), V, 24., D, S);
      vec2 c = vM.xy - vec2(uX, 0.), q = max(abs(c) - vec2(270., 90.), 0.); float sous = 1. - .85 * exp(-dot(q, q) / 9000.), l = length(c), o = uOnde.y * (exp(-pow((l - uOnde.x) / 90., 2.)) + .3 * exp(-max(0., uOnde.x - l) / 700.) * step(l, uOnde.x));
      gl_FragColor = vec4((r / p * f + (D * .016 + S * .01) * sous) * exp(-l * l / 2.2e8) + vec3(1., .3, .07) * o, 1.); }` })); sol.frustumCulled = false; nuit.add(sol)

  /* ---------- the glow and the screen ---------- */
  const oc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), feuille = new T.Mesh(new T.PlaneGeometry(2, 2)), os = new T.Scene(); feuille.frustumCulled = false; os.add(feuille)
  const passe = (f, u, plus) => new T.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, blending: plus ? T.AdditiveBlending : T.NoBlending, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'varying vec2 u; ' + f })
  const baisse = passe('uniform sampler2D m; uniform vec2 d; uniform float k; void main() { vec3 c = vec3(0.); for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++) c += min(texture2D(m, u + d * (vec2(x, y) * 2. - 1.)).rgb, vec3(k)); gl_FragColor = vec4(c / 4., 1.); }', { m: { value: null }, d: { value: new T.Vector2() }, k: { value: 1e3 } })
  const monte = passe('uniform sampler2D m; uniform vec2 d; uniform float k; void main() { vec3 c = texture2D(m, u).rgb * 4.; for (int i = 0; i < 4; i++) { float a = float(i) * 1.5708; vec2 e = vec2(cos(a), sin(a)); c += 2. * texture2D(m, u + d * e).rgb + texture2D(m, u + d * vec2(e.x - e.y, e.x + e.y)).rgb; } gl_FragColor = vec4(c / 16. * k, 1.); }', { m: { value: null }, d: { value: new T.Vector2() }, k: { value: 1 } }, true)
  const ecran = passe(`uniform sampler2D m, b, g; uniform vec2 uS; uniform float uRay, uEclat, uN, uL, uVie;
    void main() { vec3 c = texture2D(m, u).rgb + texture2D(b, u).rgb * .12; float loin = length((u - uS) * vec2(uL, 1.));      // loin: from what One holds, in heights of the screen
      if (uRay > 0.) { vec2 d = (uS - u) / 28.; vec3 r = vec3(0.); float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), w = 1.; vec2 p = u + d * a; for (int i = 0; i < 28; i++) { r += min(texture2D(g, p).rgb, vec3(3.)) * w; w *= .965; p += d; } c += r / 28. * uRay * vec3(1., .44, .2) * exp(-loin * 2.4); }
      c += uEclat * (vec3(1., .2, .03) * 2.4 * exp(-loin * 1.7) + vec3(1., .5, .18) * 6. * exp(-loin * 6.) * uEclat);
      vec2 q = (u - .5) * vec2(min(uL, 1.4), 1.); c *= (1. - .55 * smoothstep(.35, 1.05, length(q))) * uVie;
      c = 1. - exp(-c); c = mix(c * 12.92, 1.055 * pow(max(c, vec3(1e-5)), vec3(1. / 2.4)) - .055, step(.0031308, c));
      float h = fract(sin(dot(gl_FragCoord.xy + uN, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor = vec4(c + (h - .5) / 170., 1.); }`, { m: { value: null }, b: { value: null }, g: { value: null }, uS: { value: new T.Vector2() }, uRay: { value: 0 }, uEclat: { value: 0 }, uN: { value: 0 }, uL: { value: 1 }, uVie: { value: 1 } })
  let A = null, B = null, S = [], wh = ''
  function toiles() {      // the sizes follow the canvas, 2.6 million pixels at most (1.3 on a phone): there are four samples in each
    const w0 = toile.width, h0 = toile.height, c = w0 + 'x' + h0; if (c === wh) return; libere(); wh = c
    const k = Math.min(1, Math.sqrt((petit ? 1.3e6 : 2.6e6) / (w0 * h0))), w = Math.max(8, Math.round(w0 * k)), h = Math.max(8, Math.round(h0 * k)), o = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter }
    A = new T.WebGLRenderTarget(w, h, { ...o, samples: 4 }); B = new T.WebGLRenderTarget(w >> 1, h >> 1, { ...o, generateMipmaps: true, minFilter: 1008 }); for (let i = 1; i <= 7; i++) S.push(new T.WebGLRenderTarget(Math.max(2, w >> i), Math.max(2, h >> i), { ...o, depthBuffer: false }))
  }
  const libere = () => { for (const r of [A, B, ...S]) r?.dispose(); A = B = null; S = []; wh = '' }, tire = (m, r) => { feuille.material = m; rendu.setRenderTarget(r); rendu.render(os, oc) }

  /* ---------- where it is seen from: the numbers of vise (one.js). The close shots, cut one after the other; then the word, the arches, the house, in one move ---------- */
  const oeil = new Float64Array(9), miroir = new T.PerspectiveCamera(), p = new V3(), m1 = new M4(); miroir.matrixAutoUpdate = miroir.matrixWorldAutoUpdate = false; miroir.layers.enable(1); const renverse = new M4().makeScale(1, 1, -1)
  const lieu = s => { const [l, x, z] = auFil(s); return p.set(x, 0, z).applyMatrix4(m1.copy(LI[nomL[l]].BL).multiply(PEAU.find(m => m.userData.n === l).userData.inv)) }
  const course = n => n < 1 ? 620 : lerp(620, BRAS - 80, adouci((n - 1) / 1.9) * .55 + .45 * clamp((n - 1) / 1.75, 0, 1))      // the head of the light in the first shot
  function cadre(n) {
    const { W, H, mot } = rail(), d = W / H < .9; voute(d); const vue = (c, az, el, w, h, x, y, f) => [...c, az, el, Math.log(Math.max(w / W, h / H)), x, y, f]; let v
    if (n < PLANS[0]) { lieu(lerp(760, course(n) - 60, sm(.8, 1.7, n))); const u = n / PLANS[0]; v = vue([p.x - X, 0, p.z], lerp(-118, -72, u), lerp(16, 7, u), d ? 250 : 470, 290, .5, .5, 32) }
    else if (n < PLANS[1]) { const u = (n - PLANS[0]) / (PLANS[1] - PLANS[0]); v = vue([lerp(-150, 60, u), -10, lerp(520, 470, u)], lerp(-52, -68, u), lerp(20, 12, u), d ? 330 : 700, 420, .5, .5, 34) }
    else if (n < PLANS[2]) { const u = (n - PLANS[1]) / (PLANS[2] - PLANS[1]); v = vue([lerp(170, -120, u), 0, 128], lerp(-64, -78, u), 4.5, d ? 400 : 760, 380, .5, .52, 38) }
    else {
      const recul = [...mot]; recul[5] += .1 * (1 - adouci((n - PLANS[2]) / 5.5))
      const nef = vue([0, 0, d ? 1330 : 1130], -90, 1.6, d ? 2150 : 4300, d ? 3300 : 2900, .5, .5, d ? 50 : 54), main = vue([0, 0, d ? 1330 : 1190], -84, 1.2, d ? 1900 : 3300, d ? 3000 : 2720, .5, .5, 40), large = Math.min(1, 1500 / W), toit = d ? vue([0, 900, 3650], -86, 7, 9500, 9000, .5, .33, 34) : vue([0, 900, 3700], -81, 7.5, 9300 / (.62 * large), 8300 / .74, .5 + .1 * large, .46, 34)
      const e2 = adouci((n - ENSEIGNE + .1) / 3.3), e3 = adouci((n - 13.2) / 4.2), e4 = adouci((n - ECLAT + .15) / 3.6) * .94 + .06 * adouci((n - ECLAT) / (FIN_N - ECLAT)); v = recul.map((x, i) => lerp(lerp(lerp(x, nef[i], e2), main[i], e3), toit[i], e4)); v[3] += 9 * sm(ECLAT, ECLAT + 2, n) * (1 - adouci((n - ECLAT - 1) / (FIN_N - ECLAT - 1)))
      const coup = n > ECLAT ? Math.exp(-(n - ECLAT) * 5) : 0; v[6] += .006 * coup * Math.sin(n * 71); v[7] += .008 * coup * Math.sin(n * 89)      // the burst shakes the picture a little
    }
    for (let i = 0; i < 9; i++) oeil[i] = v[i]; vise(cam, oeil, X, orbite.a, orbite.e); cam.near = 45; cam.far = 60000; cam.updateProjectionMatrix()
  }

  /* ---------- One: folded, then the way of the film from the ring to the sink, then its hand up to the sky; at home it goes back to the sink ---------- */
  const q = {}, JOINTS = Object.keys(plie)
  function geste(n) {
    const u = adouci(entre(DEPLIE, n)), leve = adouci((n - lerp(...DEPLIE, .5)) / 2.1), r = n < DEPLIE[0] ? null : chemin(), v = Math.min(1, u * 1.04), bas = adouci((n - ECLAT - 1.6) / 3.4)
    JOINTS.forEach((j, i) => { q[j] = r ? lerp(r.f[i](r.L * (1 - v)), haut[j], leve) : plie[j]; if (bas) q[j] = lerp(q[j], FINI[j], bas) }); return q
  }

  let n = 0, joue = false, fige = false
  const soleil = new V3()
  function allume(n) {
    const ronfle = 1 + .035 * Math.sin(n * 61) + .025 * Math.sin(n * 147), gros = n < PLANS[2]; let dit, de = -100, a1 = 1e5, goutte = 0, tete = 0
    if (gros) {      // the close shots: where the thread is lit, and the drop that runs ahead
      if (n < PLANS[0]) { const c = course(n), f = n < 1 ? frappe(n, .3, [[0, .05, .5], [.22, .34, .8], [.5, vif, 1]]) : 1; dit = f; de = n < 1 ? 700 : 500; a1 = n < 1 ? 1130 : Math.max(1130, c); tete = c; goutte = n < 1 ? 0 : 1.3 * sm(1, 1.3, n) }
      else if (n < PLANS[1]) { dit = 1; de = 500; tete = lerp(BRAS - 260, LONG + 200, adouci((n - PLANS[0] - .05) / 1.1)); a1 = tete; goutte = 1.5 }
      else { dit = 1; tete = lerp(SOCLE + 420, -200, adouci((n - PLANS[1] - .05) / 1)); de = tete; goutte = 1.7 }
      dit = [dit, dit, dit, dit].map(v => v * ronfle * .8)
    } else {
      const creux = 1 - .85 * sm(ENSEIGNE - .05, ENSEIGNE + .03, n) * (1 - sm(ENSEIGNE + .22, ENSEIGNE + .34, n)), sursaut = 1 + .9 * Math.exp(-Math.max(0, n - ENSEIGNE - .3) * 1.7) * +(n > ENSEIGNE + .22), donne = (1 - sm(SOLEIL[0] + .6, SOLEIL[1] + .25, n)) + .95 * sm(ECLAT, ECLAT + .1, n)      // One gives its light as well, down to nothing, and gets it back with the burst
      dit = [frappe(n, ALLUME, BASE), frappe(n, ALLUME + .5, ARC), frappe(n, ALLUME + 1, NET), frappe(n, ALLUME + 1.12, NET)].map(v => v * ronfle * creux * sursaut * donne * .85)
    }
    commun.uBord.value = gros ? .2 * dit[0] : .12 * dit[1]; commun.uDe.value = de; commun.uA1.value = a1; commun.uPulse.value.set(tete, goutte)
    const rang = { chassis: 0, s2_1: 1, s3_1: 1, bras: 2, avant_bras: 3, poignet: 3 }
    for (const m of PEAU) { m.material.uniforms.uI.value = dit[rang[m.userData.n]]; m.matrix.copy(LI[m.userData.k].BL).multiply(m.userData.inv); m.matrixWorldNeedsUpdate = true }
    const mot = [frappe(n, ALLUME + .95, ARC), frappe(n, ALLUME + 1.2, FATIGUE)].map((v, i) => gros ? 0 : v * ronfle * (n < ENSEIGNE + .11 * i ? 1 : Math.exp(-(n - ENSEIGNE - .11 * i) * 26)) * .85); LETTRES.forEach((l, i) => { l.material.uniforms.uI.value = mot[i]; l.visible = !gros && n < ENSEIGNE + .6 })
    POINTS.forEach((o, i) => { const a = L.uPt.value[i], c = L.uPc.value[i]; if (o.lettre !== undefined) { a.set(o.p.x, o.p.y, o.p.z, mot[o.lettre] * .3); c.set(...BLANC) } else { p.copy(o.p).applyMatrix4(LI[o.k].BL); a.set(p.x, p.y, p.z, dit[rang[o.n]] * .085 * +(o.s > de && o.s < a1)); c.set(...ORANGE) } })
    // the hand is where the arches all go; then a spark is left, and it bursts
    soleil.copy(prise()); soleil.z += 60; const ne = sm(SOLEIL[0] + .3, SOLEIL[1] + .1, n), eteint = sm(SOLEIL[1] + .05, SOLEIL[1] + .45, n), t = n - ECLAT, apres = t > 0, force = apres ? Math.exp(-t * 5) * 3 : ne * lerp(1, .16 + .1 * Math.sin((n - SOLEIL[1]) * 14) ** 2, eteint) * (1 + 1.6 * Math.exp(-(((n - SOLEIL[1] - .02) / .12) ** 2)))
    astre.visible = force > .01; astre.position.copy(soleil); astre.scale.setScalar(apres ? 52 + 900 * (1 - Math.exp(-t * 9)) : 52 * ne ** .6 * lerp(1, .42, eteint)); astre.material.uniforms.uI.value = apres ? 6 * Math.exp(-t * 14) : 5 * force; if (apres) astre.visible = t < .3
    const foyer = .55 * sm(MAISON[0], MAISON[1], n); L.uSol.value.set(soleil.x, soleil.y, apres ? lerp(soleil.z, 2400, sm(0, 2, t)) : soleil.z, 2.6 * force + foyer)      // foyer: the light of the house on One
    ARCHES.forEach((a, i) => {
      const v = frappe(n, a.de, i % 3 === 1 ? ARC : NET) * (1 + .02 * Math.sin(n * 70 + i * 2)), c = clamp((n - a.va) / .62, 0, 1), k = 1 - c * c * (3 - 2 * c) * .985, f = v * (c < 1 ? 1 + 1.4 * c * c : 0) * .42, onde = 1 + .7 * Math.exp(-(((n - 14.2 - (NA - i) * .05) / .16) ** 2))      // onde: a wave runs along them as One stands up
      a.m.visible = c < 1 && n > a.de; a.m.material.uniforms.uI.value = f * onde; a.m.scale.setScalar(k); a.m.position.set(lerp(soleil.x, X, k), lerp(soleil.y, a.y, k), lerp(soleil.z, 0, k)); L.uAr.value[i].set(a.m.position.x, a.m.position.y, a.m.position.z + a.h * k, a.R * k); L.uAc.value[i].copy(a.m.material.uniforms.uC.value).multiplyScalar(f * onde * .3)
    })
    // the house
    corde.visible = n > MAISON[0]; corde.material.uniforms.uT.value = (n - MAISON[0]) / (MAISON[1] - MAISON[0]) * 1.25; corde.material.uniforms.uI.value = .72 * ronfle; poudre.visible = apres; const u = poudre.material.uniforms; if (!apres || !eclos.x) eclos.copy(soleil); u.uS.value.copy(eclos); u.uT.value = t
    const s = sol.material.uniforms; s.uMot.value = 1 - sm(ENSEIGNE, NEF[0] + 1, n) + .8 * sm(MAISON[1] - .6, MAISON[1] + 1, n); s.uOnde.value.set(5200 * (1 - Math.exp(-Math.max(0, t) * 1.5)), apres ? 1.5 * Math.exp(-t * 1.9) : 0)
    const e = ecran.uniforms; e.uRay.value = apres ? 1.6 * Math.exp(-t * 2) : 1.5 * ne * lerp(1, .5, eteint); e.uEclat.value = apres ? Math.exp(-t * 4.2) : 0; e.uVie.value = 1 - sm(PLANS[2] - .12, PLANS[2], n) * (1 - sm(ALLUME - .2, ALLUME, n)); voici.style.opacity = sm(VOICI[0], VOICI[0] + .35, n) * (1 - sm(VOICI[1] - .25, VOICI[1], n))
  }
  const eclos = new V3()      // where it burst: the hand goes on, the points do not follow it

  function dessine(n) {      // the night borrows the robot from the film's scene and gives it back at once: the cards of the page draw with it as well
    toiles(); if (n < ECLAT) eclos.set(0, 0, 0); else if (!eclos.x) { place(geste(ECLAT - .01), X); eclos.copy(prise()); eclos.z += 60 }
    place(geste(n), X); for (const b of CACHES) b.lot.setMatrixAt(b.id, rien); for (const l of LOTS) nuit.add(l); cadre(n); allume(n)
    const w = A.width, h = A.height; pous.material.uniforms.uT.value = n; pous.material.uniforms.uH.value = poudre.material.uniforms.uH.value = h; ecran.uniforms.uL.value = w / h
    // what the floor shows: the same scene from under it, in the same place of the screen
    miroir.projectionMatrix.copy(cam.projectionMatrix); miroir.projectionMatrixInverse.copy(cam.projectionMatrixInverse); miroir.matrixWorld.multiplyMatrices(renverse, cam.matrixWorld); miroir.matrixWorldInverse.copy(miroir.matrixWorld).invert()
    const tm = rendu.toneMapping; rendu.toneMapping = T.NoToneMapping; rendu.setClearColor(0, 0); niveler(1)
    sol.visible = pous.visible = false; habille(REFLET); commun.uSens.value = -1; poudre.material.uniforms.uK.value = .8; rendu.setRenderTarget(B); rendu.render(nuit, miroir); habille(NUIT); commun.uSens.value = 1; niveler(0); sol.visible = pous.visible = true; poudre.material.uniforms.uK.value = 1
    sol.material.uniforms.uR.value = B.texture; sol.material.uniforms.uT.value.set(w, h); rendu.setRenderTarget(A); rendu.render(nuit, cam)
    let s = A; for (const [i, g] of S.entries()) { baisse.uniforms.m.value = s.texture; baisse.uniforms.d.value.set(.5 / s.width * (i ? 2 : 1), .5 / s.height * (i ? 2 : 1)); baisse.uniforms.k.value = i ? 1e3 : 14; tire(baisse, g); s = g }
    rendu.autoClear = false; for (let i = S.length - 1; i > 0; i--) { monte.uniforms.m.value = S[i].texture; monte.uniforms.d.value.set(1 / S[i].width, 1 / S[i].height); monte.uniforms.k.value = .92; tire(monte, S[i - 1]) } rendu.autoClear = true
    p.copy(n > ECLAT ? eclos : soleil).project(cam); const e = ecran.uniforms; e.uS.value.set((p.x + 1) / 2, (p.y + 1) / 2); e.m.value = A.texture; e.b.value = S[0].texture; e.g.value = S[2].texture; e.uN.value = (n * 60 | 0) % 97; tire(ecran, null)
    rendu.toneMapping = tm; habille(JOUR); for (const l of LOTS) monde.add(l); niveler(niveau())
  }

  return {
    get joue() { return joue }, get n() { return n }, get menu() { return n > MOTS },
    lance() { n = 0; joue = true; fige = false }, montre(x) { n = x; joue = fige = true }, image() { dessine(n) }, libere,
    avance(dt, passe) { if (fige) return; n = passe ? FIN_N : Math.min(FIN_N, n + dt); if (n >= FIN_N) joue = false },
    // the words of the film, by its own clock (data-de in index.html): the line under the sign, then the last ones
    mots() { return n < 8.3 ? 0 : n < ENSEIGNE - .3 ? Math.min(6.25, 3.6 + n - 8.3) : n < MOTS ? Math.min(6.65, 6.3 + n - ENSEIGNE + .3) : 17.7 + (n - MOTS) * .7 },
  }
}
