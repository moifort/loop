// The second opening of the home page, asked for with ?v2 (heylino.ai/?v2): a product is unveiled, by night. n is its clock, in seconds.
// Black. « One » in the middle: the robot, its O, strikes piece after piece, blinking; then the two other letters. The view turns round the robot, which stays in its place: the letters go, and behind it a line of others comes on, one after the other.
// They all unfold and raise their hand, one after the other. The line goes out, from the far end to the front: the first one stays. Behind it a door opens on the light of a house, it waves, and the last words come. Drawn on the film's own canvas, with a pipeline of its own:
// the picture in light values, its reflection on the floor, a glow, then the screen
const ALLUME = .8, LETTRE = 3.2, TOURNE = [5, 8.6], LIGNE = 6.65, DEPLIE = [9, 11.8], LEVE = [10.5, 13], ETEINT = 13.7, SALUT = [16.5, 19.2], MOTS = 17.4, FIN_N = 20
// The teaser (/teaser/, ?teaser) is the same film without a word, with another end. One lowers its arm (BAISSE) before the door opens, and dances in its light (DANSE). The door is blown out in one breath of sparks (SOUFFLE); One folds back in two plain moves, the arm (RENTRE) then the S (REPLIE), the view comes round to the front (RETOUR) and « ne » strikes again (RELUIT).
// The words and the countdown, both under it, come with it (one.js). But the small lamp beside it, LINO, sputters and dies (RATE). One goes to its switch on the floor and presses (PRESSE): the lamp comes on, dies again. It slaps the lamp (TAPE), which stays on, and comes back as the O. It moves like a machine: one axis after the other, at an even speed, with clean stops
const TEASER = document.documentElement.classList.contains('teaser'), BAISSE = [14.2, 15.4], DANSE = [16.1, 20.9], SOUFFLE = 21, RENTRE = [21.5, 23.3], REPLIE = [22.7, 25.7], RETOUR = [21.5, 25.4], VU = [22, 23.6], RELUIT = 25.3, RATE = 26.8, PRESSE = 29.88, TAPE = 31.85, FIN_T = 35.4
// the logo of the investors' deck, as it is: never redrawn
const TRACE = 'M9.02 84H58.41V73.28H21.49V2.52H9.02ZM118.82 2.52H106.35V84H118.82ZM170.87 84H183.5V40.52C183.5 36.31 183.06 27.89 182.57 17.66C188.48 28.6 191.59 34.23 195.59 40.63L223.09 84H237.53V2.52H224.9V48.89C224.9 53.59 225.12 61.2 225.72 69.07C222.11 61.25 218.45 55.07 215.93 51.02L185.25 2.52H170.87ZM323.54 85.09C344.65 85.09 360.23 69.34 360.23 43.31C360.23 17.17 344.65 1.42 323.54 1.42C302.38 1.42 286.73 17.17 286.73 43.31C286.73 69.34 302.38 85.09 323.54 85.09ZM323.54 73.72C309.54 73.72 299.09 63 299.09 43.31C299.09 23.57 309.54 12.8 323.54 12.8C337.43 12.8 347.88 23.52 347.88 43.31C347.88 63 337.43 73.72 323.54 73.72Z'
const PORTE = TEASER ? [15.2, 17] : [14.9, 17.3], NP = TEASER ? 20 : 18, NR = innerWidth < 760 ? 6 : 9, PAS = 1000, ORANGE = [1, .15, .022], BLANC = [1, .74, .52]

/* ---------- a tube that strikes: it blinks, [on, off, how bright] in seconds from its start, then it stays ---------- */
const vif = Infinity, BASE = [[0, .05, .35], [.3, .4, .6], [.78, vif, 1]], ARC = [[0, .07, .5], [.42, vif, 1]], NET = [[0, .05, .5], [.2, vif, 1]], FATIGUE = [[0, .06, .4], [.35, .47, .7], [.8, 1.28, .9], [1.38, vif, 1]]      // FATIGUE: the last letter, which takes its time
const frappe = (n, de, l) => { const x = n - de; if (x < 0) return 0; let v = 0; for (const [a, b, k] of l) if (x >= a) v = x < b ? k * (.8 + .2 * Math.exp(-(x - a) * 9)) : k * Math.exp(-(x - b) * 34); const z = l.at(-1)[0]; return x < z ? v : v * (1 + .5 * Math.exp(-(x - z) * 5)) }

/* ---------- the neon in One, in its rest pose: pieces that do not touch, arcs in its S and a line in each half of its arm, [link, ...]. None in the base. They strike in this order ---------- */
const rad = Math.PI / 180, FIL = [], arc = (l, cz, a0, a1) => FIL.push({ l, cx: 0, cz, R: 261, a0: a0 * rad, a1: a1 * rad, L: 261 * Math.abs(a1 - a0) * rad }), droit = (l, x0, z0, x1, z1, u, v) => FIL.push({ l, p: [x0 + (x1 - x0) * u, z0 + (z1 - z0) * u, x0 + (x1 - x0) * v, z0 + (z1 - z0) * v], L: Math.hypot(x1 - x0, z1 - z0) * (v - u) })
arc('chassis', 462, -16, 38); arc('chassis', 462, 52, 80); arc('s2_1', 984, -100, -122); arc('s2_1', 984, -136, -171); arc('s3_1', 984, 171, 143); arc('s3_1', 984, 129, 107); droit('bras', 0, 1245, 190, 915.9, .2, .8); droit('avant_bras', 190, 915.9, 360, 1210.4, .2, .8); arc('chassis', 462, -30, -64)
const SUITE = FIL.slice(0, -1).reduce((n, f) => n + Math.max(1, Math.round(f.L / 130)), 0)      // the points of light that follow each other from the base to the wrist (POINTS)
const auFil = (f, u) => { if (f.p) return [f.p[0] + (f.p[2] - f.p[0]) * u, f.p[1] + (f.p[3] - f.p[1]) * u]; const a = f.a0 + (f.a1 - f.a0) * u; return [f.R * Math.cos(a), f.cz + f.R * Math.sin(a)] }

/* ---------- the light around, worked out at each point: a few points along the pieces, and the nearest point of the open door (uPorte: from, to, how high, how bright). The points are those of the first robot: the others (NR in all, PAS mm apart) are lit as if they were in its place, uLig times ---------- */
const YP = 1100, HP = 3110, LP = 718, DP = -1050, SP = -1000, PP = 2600      // the door: how far behind One, how high, half its width, how far to the side (it is seen from the right: One is in front of it), where its light comes from, how far it goes on the floor
const LUM = `
uniform vec4 uPt[${NP}]; uniform vec3 uPc[${NP}]; uniform float uLig[${NR}]; uniform vec4 uPorte;
void source(vec3 Q, vec3 c, float doux, vec3 P, vec3 N, vec3 V, float n, inout vec3 D, inout vec3 S) { vec3 L = (Q - P) / 1000.; float d2 = dot(L, L); L /= sqrt(d2) + 1e-4; vec3 e = c / (d2 + doux); float l = dot(N, L); D += e * clamp(l * .85 + .15, 0., 1.); S += e * pow(max(dot(N, normalize(L + V)), 0.), n) * step(0., l); }
void eclaire(vec3 P, vec3 N, vec3 V, float n, inout vec3 D, inout vec3 S) {
  float rg = clamp(floor(P.y / ${PAS}. + .5), 0., ${NR - 1}.), lr = uLig[int(rg)]; vec3 Pr = P - vec3(0., rg * ${PAS}., 0.);
  if (lr > 0.) for (int i = 0; i < ${NP}; i++) if (uPt[i].w > 0.) source(uPt[i].xyz, uPc[i] * uPt[i].w * lr, .012, Pr, N, V, n, D, S);
  if (uPorte.w > 0. && P.y < ${YP}.) source(vec3(clamp(P.x, uPorte.x, uPorte.y), ${YP}., clamp(P.z, 0., uPorte.z)), vec3(1., .66, .38) * uPorte.w * (uPorte.y - uPorte.x) / 2600., .3, P, N, V, n, D, S);
}`

export async function lire() {      // the frosted skin of One (source/neon/peau.py)
  const r = await fetch('peau.bin'); if (!r.ok) throw Error('peau.bin'); const peau = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), n = new Uint32Array(peau, 0, 1)[0]; let o = 4 + n
  return JSON.parse(new TextDecoder().decode(new Uint8Array(peau, 4, n))).map(p => { const v = new Int16Array(peau, o, p.nv * 4), k = new Int8Array(peau, o += p.nv * 8, p.nv * 4), i = new Uint16Array(peau, o += p.nv * 4, p.ni); o += p.ni * 2; o += -o & 3; return { ...p, v, k, i } })
}

export default function ({ T, rendu, toile, cam, monde, LOTS, LI, C, nomL, W0, pose, place, vise, niveler, niveau, peau, lettres: LET, RG, EP, LN, BAS, plie, haut, rail, X, petit, orbite, bras, roule, compte }) {
  const { clamp, lerp } = T.MathUtils, V3 = T.Vector3, M4 = T.Matrix4, sm = (a, b, t) => T.MathUtils.smoothstep(t, a, b), adouci = u => { u = clamp(u, 0, 1); return u * u * u * (u * (u * 6 - 15) + 10) }, entre = ([a, b], n) => clamp((n - a) / (b - a), 0, 1)
  const nuit = new T.Scene(), vec = (n, k) => Array.from({ length: n }, () => new k()), L = { uPt: { value: vec(NP, T.Vector4) }, uPc: { value: vec(NP, V3) }, uLig: { value: new Float32Array(NR) }, uPorte: { value: new T.Vector4() } }

  /* ---------- what is left of the real robot under its skin: the hand, the lidar and the red button. Seen in the floor its faces turn the other way (miroir) ---------- */
  const visible = b => { const l = LI[b.l].n; return b.f === 'lidar' || b.f === 'arret_urgence' || /^(poignet|paume|doigt)$/.test(l) && !/^(cables|visserie|capot)/.test(b.f) }, CACHES = C.filter(b => !visible(b)), MONTRES = LOTS.map(l => C.some(b => b.lot === l && visible(b))), NIV = LOTS.map(l => l.niv.map(([a, c]) => [a, c.slice()])), rien = new M4().makeScale(0, 0, 0)
  const robe = miroir => LOTS.map(l => { const m = new T.MeshStandardMaterial({ side: miroir ? T.BackSide : T.FrontSide }), metal = l.material.metalness > .5; m.onBeforeCompile = s => {
    Object.assign(s.uniforms, L); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 lum; varying float vLum;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLum = lum.y;')
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vLum;' + LUM).replace('#include <opaque_fragment>', `
      vec3 N = normalize(normal) * mat3(viewMatrix) * ${miroir ? '-1.' : '1.'}, P = -vViewPosition * mat3(viewMatrix) + cameraPosition, V = normalize(cameraPosition - P), D = vec3(0.), S = vec3(0.); eclaire(P, N, V, ${metal ? '26.' : '48.'}, D, S);
      float bord = pow(1. - clamp(dot(N, V), 0., 1.), 3.); outgoingLight = (diffuseColor.rgb * D * ${metal ? '.22' : '.3'} + S * ${metal ? '.55' : '.3'} + D * bord * .3) * mix(.25, 1., vLum);
      #include <opaque_fragment>`)
  }; m.customProgramCacheKey = () => 'nuit' + miroir + metal; return m })
  const JOUR = LOTS.map(l => l.material), NUIT = robe(false), REFLET = robe(true), habille = M => LOTS.forEach((l, i) => l.material = M[i])

  /* ---------- frosted glass with neon in it. The neon is not a shape: at each pixel the look goes on into the body down to the plane of the pieces, and how far it passes from each gives the light, blurred by the frost.
     uA, uB: the lines and arcs. aK: how lit each is, then the whole robot, for each robot of the line. In the floor the faces turn the other way (tourne): the ones that are not seen are left out by the graphics card, before any work on them. The white light of a studio only draws the edges of the glass ---------- */
  const NF = 3, commun = L, GIVRES = [], tourne = c => { for (const m of GIVRES) m.side = c }
  const traits = l => { const A = vec(NF, T.Vector4), B = new Float32Array(NF); l.forEach((f, i) => { if (f.p) A[i].set(...f.p); else { A[i].set(f.cx, f.cz, (f.a0 + f.a1) / 2, Math.abs(f.a1 - f.a0) / 2); B[i] = f.R } }); return { uA: { value: A }, uB: { value: B }, uN: { value: l.length } } }
  const givre = (l, o = {}) => GIVRES[GIVRES.length] = new T.ShaderMaterial({ side: T.FrontSide, uniforms: { ...commun, ...traits(l), uC: { value: new V3(...ORANGE) }, uY: { value: 0 }, uCorps: { value: .16 }, uDedans: { value: 1 }, uTeinte: { value: new V3(1, 1, 1) }, uVu: { value: 1 }, ...o },
    vertexShader: 'attribute mat4 aM; attribute vec4 aK; varying vec4 vK; varying vec3 vL, vP, vN, vO; void main() { mat4 m = modelMatrix * aM; vK = aK; vL = position; vec4 p = m * vec4(position, 1.); vP = p.xyz; vN = mat3(m) * normal; vO = (cameraPosition - m[3].xyz) * mat3(m); gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: LUM + `
    uniform vec4 uA[${NF}]; uniform float uB[${NF}]; uniform int uN; uniform float uY, uCorps, uDedans, uVu; uniform vec3 uC, uTeinte; varying vec4 vK; varying vec3 vL, vP, vN, vO;
    float hach(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
    float bruit(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(hach(i), hach(i + vec3(1, 0, 0)), f.x), mix(hach(i + vec3(0, 1, 0)), hach(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hach(i + vec3(0, 0, 1)), hach(i + vec3(1, 0, 1)), f.x), mix(hach(i + vec3(0, 1, 1)), hach(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
    float fil(int i, vec2 q) { vec4 a = uA[i]; vec2 p; if (uB[i] > 0.) { float w = mod(atan(q.y - a.y, q.x - a.x) - a.z + 3.14159265, 6.2831853) - 3.14159265; w = clamp(w, -a.w, a.w); p = a.xy + uB[i] * vec2(cos(a.z + w), sin(a.z + w)); }
      else { vec2 d = a.zw - a.xy; p = a.xy + d * clamp(dot(q - a.xy, d) / dot(d, d), 0., 1.); } return distance(q, p); }
    void main() { vec3 V = normalize(cameraPosition - vP), N = normalize(vN); vec3 r = normalize(vL - vO); float pres = 1. - smoothstep(.5, 2.2, length(fwidth(vL))), grain = 0.;
      if (pres > 0.) { grain = pres * (bruit(vL * 1.7) - .5); N = normalize(N + pres * .11 * (vec3(bruit(vL * .9), bruit(vL * .9 + 31.), bruit(vL * .9 + 67.)) - .5)); }
      float t = clamp((uY - vL.y) / (abs(r.y) < 1e-3 ? 1e-3 : r.y), 0., 170.); vec3 Q = vL + r * t, o = vec3(0.); float y = Q.y - uY, nv = clamp(dot(N, V), 0., 1.), bord = .07 + .2 * pow(1. - nv, 2.2);
      for (int i = 0; i < ${NF}; i++) { if (i >= uN) break; float d = fil(i, Q.xz), g = fil(i, vL.xz); d = d * d + y * y;
        o += vK[i] * ((vec3(1., .72, .47) * 2.7 * exp(-d / 42.) + uC * 3.1 * exp(-d / 210.) + uC * .62 * exp(-d / 1000.)) * (1. + .3 * grain) + uC * bord * exp(-g / 70.) * (1. + .5 * grain)); }
      o *= uDedans;
      vec3 D = vec3(0.), S = vec3(0.); eclaire(vP, N, V, 22., D, S); o += uTeinte * uCorps * D * (.55 + .6 * pow(1. - nv, 3.)) + S * .22; float haut = .35 + .65 * clamp(N.z * .8 + .35, 0., 1.); o += uTeinte * .12 * vK.w * vec3(.86, .93, 1.) * haut * (.9 * pow(1. - nv, 2.6) + .1 + (1. - uDedans) * .3 * clamp(N.z * .5 + .6, 0., 1.)) * uCorps * 4. * (1. + .5 * grain);
      gl_FragColor = vec4(o * uVu, 1.); }` })
  const G = p => { const g = new T.BufferGeometry(), x = new Float32Array(p.nv * 3); for (let i = 0; i < p.nv; i++) for (let k = 0; k < 3; k++) x[i * 3 + k] = p.v[i * 4 + k] / 20; g.setAttribute('position', new T.BufferAttribute(x, 3)); g.setAttribute('normal', new T.BufferAttribute(p.k, 4, true)); g.setIndex(new T.BufferAttribute(p.i, 1)); return g }
  const GENRE = { peau: {}, base: { uDedans: { value: 0 } }, fente: { uDedans: { value: 0 }, uCorps: { value: .02 } }, joint: { uDedans: { value: 0 }, uCorps: { value: .34 } }, roue: { uDedans: { value: 0 }, uCorps: { value: .11 } }, dessous: { uDedans: { value: 0 }, uCorps: { value: .03 } } }
  const parCopie = (g, nom, n, k) => { const a = Object.assign(new T.BufferAttribute(new Float32Array(n * k), k), { isInstancedBufferAttribute: true, meshPerAttribute: 1 }); g.setAttribute(nom, a); return a }
  const instances = (g, m, n) => { const o = new T.Mesh(Object.assign(g, { isInstancedBufferGeometry: true, instanceCount: n }), m), M = parCopie(g, 'aM', n, 16); o.k = parCopie(g, 'aK', n, 4); o.pose = (i, m) => { m.toArray(M.array, i * 16); M.needsUpdate = true }; o.frustumCulled = false; nuit.add(o); return o }
  const PEAU = peau.map(p => { const fil = FIL.flatMap((f, i) => f.l === p.l || p.l === 'poignet' && f.l === 'avant_bras' ? i : []), m = instances(G(p), givre(fil.map(i => FIL[i]), { ...GENRE[p.m], uY: { value: /bras/.test(p.l) ? -6 : 0 } }), NR); return Object.assign(m, { l: nomL[p.l], fil, inv: W0[nomL[p.l]].clone().invert() }) })
  // the hand, the lidar and the red button of the others in the line: those of the first one, copied from its real bodies
  for (const b of CACHES) for (const n of NIV[LOTS.indexOf(b.lot)]) n[1][b.id] = 0      // what is hidden is not even sent to the graphics card
  place(plie, X); const LOIN = new Map()
  for (const b of C) if (visible(b)) { const c = b.f === 'lidar' ? 'lidar' : b.f === 'arret_urgence' ? 'arret' : 'main', k = b.l + c, M = LI[b.l].BL.clone().invert().multiply(b.lot.getMatrixAt(b.id, new M4())), g = b.lot.geometry, z = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id)), o = LOIN.get(k) || LOIN.set(k, { l: b.l, c, p: [], n: [], i: [] }).get(k), d = o.p.length / 3, v = new V3(), sens = M.determinant() < 0
    for (let i = z.vertexStart; i < z.vertexStart + z.vertexCount; i++) { o.p.push(...v.fromBufferAttribute(g.attributes.position, i).applyMatrix4(M)); o.n.push(...v.fromBufferAttribute(g.attributes.normal, i).transformDirection(M)) }
    for (let i = z.indexStart; i < z.indexStart + z.indexCount; i += 3) { const [a, e, h] = [0, 1, 2].map(j => g.index.getX(i + j) - z.vertexStart + d); if (a !== e && e !== h) o.i.push(a, ...(sens ? [h, e] : [e, h])) } }
  const COPIES = [...LOIN.values()].map(o => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(o.p), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(o.n), 3)); g.setIndex(o.i); return Object.assign(instances(g, givre([], { uDedans: { value: 0 }, uCorps: { value: o.c === 'lidar' ? .05 : .2 }, uTeinte: { value: o.c === 'arret' ? new V3(1, .08, .04) : new V3(1, 1, 1) } }), NR), { l: o.l, fil: [], inv: new M4(), copie: true }) })
  // the n and the e are of the same glass, their neon is white and in two pieces
  const LETTRES = LET.map((m, i) => { const e = EP / 2, H = 2 * RG.R, Ro = LN / 2, R = (RG.R + RG.r) / 2, j = 40, l = i ? [{ cx: RG.R, cz: RG.R, R, a0: 14 * rad, a1: 312 * rad }, { p: [RG.R - R + j, RG.R, RG.R + R, RG.R] }] : [{ p: [e, e, e, H - e] }, { cx: Ro, cz: H - Ro, R: Ro - e, a0: 9 * rad, a1: 150 * rad }, { p: [LN - e, H - Ro - 35, LN - e, e] }]
    const o = instances(m.geometry.clone(), givre(l, { uC: { value: new V3(1, .6, .36) } }), 1); o.pose(0, new M4().makeTranslation(X + m.position.x, 0, BAS)); return o })
  // what lights the floor and the rest of One: points along the pieces
  const POINTS = FIL.flatMap((f, i) => { const N = Math.max(1, Math.round(f.L / 130)); return Array.from({ length: N }, (_, j) => { const [x, z] = auFil(f, (j + .5) / N); return { i, f: f.L / N / 186, k: nomL[f.l], p: new V3(x, 0, z).applyMatrix4(W0[nomL[f.l]].clone().invert()) } }) })
  LET.forEach((m, i) => { for (const [x, z] of i ? [[300, 300]] : [[48, 300], [490, 300]]) POINTS.push({ lettre: i, p: new V3(X + m.position.x + x, 0, BAS + z) }) })

  /* ---------- the door: its light only, there is nothing behind. It opens from its left side ---------- */
  const SEUIL = `float ha(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); } float br(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(ha(i), ha(i + vec2(1, 0)), f.x), mix(ha(i + vec2(0, 1)), ha(i + vec2(1, 1)), f.x), f.y); }
    float seuil(vec2 u) { vec2 m = u * vec2(${2 * LP}., ${HP}.) / 1000.; return clamp(.35 * length((u - .5) * vec2(1.4, 1.4)) + .65 * (br(m * 14.) * .4 + br(m * 60.) * .6), 0., 1.); }`      // when each place of the door goes, 0 to 1, within SOUFFLE_D seconds: all but at once
  const SOUFFLE_D = .14
  const porte = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { uI: { value: 0 }, uL: { value: 0 }, uD: { value: 0 } }, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `uniform float uI, uL, uD; varying vec2 u; ${SEUIL} void main() { float x = u.x * uL, bord = exp(-min(x, uL - x) / 16.) + exp(-(1. - u.y) * ${HP}. / 16.); float d = length((u - vec2(.5, .6)) * vec2(1.1, 1.)); vec3 c = mix(vec3(1., .56, .27) * .6, vec3(1., .26, .05) * .24, smoothstep(0., .75, d)) + vec3(1., .74, .5) * 2.2 * bord;
      if (uD > 0.) { float r = seuil(u) - uD * 1.04; if (r < 0.) discard; c = c * (1. - .6 * uD) + vec3(1., .5, .18) * 3. * exp(-r / .02); } gl_FragColor = vec4(uI * c, 1.); }` })); porte.rotation.x = Math.PI / 2; porte.frustumCulled = false; nuit.add(porte)

  // what the door becomes: sparks. Each one leaves its place when the door goes there (seuil), flies, slows down, falls and goes out
  const etincelles = TEASER && (() => { const N = petit ? 3000 : 6500, u = new Float32Array(N * 3), a = new Float32Array(N * 4); let g = 11; const h = () => (g = g * 16807 % 2147483647) / 2147483647; for (let i = 0; i < N; i++) { u[i * 3] = h(); u[i * 3 + 1] = h(); for (let j = 0; j < 4; j++) a[i * 4 + j] = h() }
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(u, 3)); G.setAttribute('aR', new T.BufferAttribute(a, 4)); const m = new T.Points(G, new T.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { uT: { value: 0 }, uH: { value: 1000 } },
      vertexShader: SEUIL + `attribute vec4 aR; uniform float uT, uH; varying vec3 vC; void main() { float age = uT - ${SOUFFLE}. - seuil(position.xy) * ${SOUFFLE_D}, vie = .7 + 2.3 * aR.w * aR.w; vC = vec3(0.); gl_Position = vec4(2., 2., 2., 1.); gl_PointSize = 1.; if (age < 0. || age > vie) return;
        vec3 v = vec3((position.x - .5) * 3500. + (aR.x + fract(aR.w * 7.3) + fract(aR.z * 5.7) - 1.5) * 6500., -500. - 9000. * aR.y * aR.y, (position.y - .4) * 4200. + (aR.z + fract(aR.x * 9.1) + fract(aR.y * 6.3) - 1.4) * 4800.), p = vec3(${X + DP - LP} + position.x * ${2 * LP}., ${YP}., position.y * ${HP}.) + v * (1. - exp(-3.6 * age)) / 3.6 + vec3(0., 0., -150. * age * age) + 70. * age * vec3(sin(age * 5. + aR.x * 40.), cos(age * 4. + aR.y * 40.), sin(age * 6. + aR.z * 40.));
        p.z = abs(p.z); float f = 1. - age / vie; vC = mix(vec3(1., .2, .03), vec3(1., .7, .4), f * f) * (1.6 + 11. * f * f) * (.65 + .35 * sin(age * 38. + aR.x * 90.)); vec4 q = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * q; float t = (8. + 13. * aR.y * aR.x) * (.4 + .6 * f) * uH / -q.z * 1.15; vC *= min(1., t * t / 2.6); gl_PointSize = clamp(t, 1.6, 12.); }`,
      fragmentShader: 'varying vec3 vC; void main() { float d = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(vC * pow(max(0., 1. - d), 1.4), 0.); }' })); m.frustumCulled = false; m.visible = false; nuit.add(m); return m })()

  /* ---------- the end of the teaser: the lamp LINO, its cable on the floor and its switch, at the right of the word. All of it from the axis of One, in mm ---------- */
  const DROITE = LET[1].position.x + 2 * RG.R, LA = { x: DROITE + 340, y: -480, l: 560, h: 206, e: 80, z: 14 }, VA = { x: 1240, y: -230 }, INTER = { x: VA.x + 321, y: VA.y - 488, z: 40 }      // LA: the middle of the lamp and its size. VA: where One goes to reach the switch, clear of the letters
  const lampe = TEASER && (() => {
    const verre = (g, o) => { const m = instances(g, givre([], { uDedans: { value: 0 }, ...o }), 1); m.pose(0, new M4()); m.visible = false; return m }, G = (p, n, i) => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(p), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(n), 3)); g.setIndex(i); return g }
    // a box with round edges: a cube whose points are pushed on a smaller box and out again by r
    const boite = (l, e, h, r, x, y, z) => { const g = new T.BoxGeometry(1, 1, 1, 14, 14, 14), p = g.attributes.position, N = g.attributes.normal, v = new V3(), c = new V3(), b = [l / 2 - r, e / 2 - r, h / 2 - r]; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const f = [v.x, v.y, v.z].map((a, j) => { const u = Math.abs(a) * 14, s = Math.sign(a); return u > 6.99 ? [s * b[j], s] : u > 5.9 ? [s * b[j], s * .5] : [a / (5 / 14) * b[j] * .98, 0] })
      c.set(f[0][0], f[1][0], f[2][0]); v.set(f[0][1], f[1][1], f[2][1]).normalize(); N.setXYZ(i, v.x, v.y, v.z); p.setXYZ(i, x + c.x + v.x * r, y + c.y + v.y * r, z + c.z + v.z * r) } return g }
    const fil = pts => { const c = new T.CatmullRomCurve3(pts.map(a => new V3(X + a[0], a[1], a[2]))), g = new T.TubeGeometry(c, 220, 7, 8); return G(g.attributes.position.array, g.attributes.normal.array, [...g.index.array]) }
    const { x, y: o, l, h, e, z } = LA, I = INTER, d = x - l / 2, corps = verre(boite(l, e, h, 16, X + x, o, z + h / 2), { uCorps: { value: .12 } }), pieds = [-1, 1].map(s => verre(boite(46, 60, 18, 6, X + x + s * (l / 2 - 90), o, 9), { uCorps: { value: .05 } }))
    const cable = verre(fil([[d + 60, o + 34, 60], [d + 40, o + 100, 14], [d - 45, o + 70, 7], [d - 55, o - 60, 7], [d - 5, o - 150, 7], [d + 15, o - 240, 7], [I.x + 120, I.y - 40, 7], [I.x + 50, I.y, 14]]), { uCorps: { value: .5 } }), suite = verre(fil([[I.x - 50, I.y, 14], [I.x - 130, I.y - 10, 7], [I.x - 180, I.y + 100, 7], [I.x - 50, I.y + 240, 7], [I.x + 45, -330, 7], [I.x + 75, -180, 7], [d + 40, 0, 7], [d + 260, 220, 7], [x + 300, 420, 7], [x + 900, 700, 7], [x + 2600, 1500, 7]]), { uCorps: { value: .5 } })
    const socle = verre(boite(124, 78, 28, 13, X + I.x, I.y, 14), { uCorps: { value: .5 } }), bouton = verre(boite(50, 42, 20, 9, 0, 0, 0), { uCorps: { value: .5 } })
    // the front: the logo, dark on a sheet of light
    const W = 1536, H = Math.round(W * (h - 24) / (l - 24)), c = Object.assign(document.createElement('canvas'), { width: W, height: H }), k = c.getContext('2d'), L0 = W * .76, f = L0 / 351.21; k.fillStyle = '#fff'; k.fillRect(0, 0, W, H); k.translate((W - L0) / 2, (H - 83.67 * f) / 2); k.scale(f, f); k.translate(-9.02, -1.42); k.fillStyle = '#000'; k.fill(new Path2D(TRACE))
    const tx = new T.CanvasTexture(c); tx.anisotropy = 8; const face = new T.Mesh(new T.PlaneGeometry(l - 24, h - 24), new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...L, m: { value: tx }, uI: { value: 0 }, uVu: { value: 0 } }, vertexShader: 'varying vec2 u; varying vec3 vP; void main() { u = uv; vec4 p = modelMatrix * vec4(position, 1.); vP = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
      fragmentShader: LUM + 'uniform sampler2D m; uniform float uI, uVu; varying vec2 u; varying vec3 vP; void main() { float a = texture2D(m, u).r; vec3 D = vec3(0.), S = vec3(0.); eclaire(vP, vec3(0., -1., 0.), normalize(cameraPosition - vP), 30., D, S); vec2 q = abs(u - .5) * 2.; float r = 1. - .3 * pow(q.x, 3.) - .25 * pow(q.y, 3.); gl_FragColor = vec4(mix(vec3(.012), D * .1 + vec3(.02, .018, .016) + vec3(1., .78, .54) * 1.35 * r * uI, a) * uVu, 1.); }' }))
    face.rotation.x = Math.PI / 2; face.position.set(X + x, o - e / 2 - .8, z + h / 2); face.updateMatrix(); face.matrixAutoUpdate = false; const pose0 = face.matrix.clone(), saut = new M4(); face.frustumCulled = false; face.visible = false; nuit.add(face)
    const voyant = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, uniforms: { uI: { value: 0 } }, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform float uI; varying vec2 u; void main() { float d = length(u - .5) * 2.; gl_FragColor = vec4(vec3(1., .2, .04) * uI * (smoothstep(.5, .3, d) * 3. + .25 * pow(max(0., 1. - d), 2.)), 0.); }' })); voyant.rotation.x = Math.PI / 2; voyant.scale.setScalar(16); voyant.position.set(X + I.x - 46, I.y - 40, 15); voyant.frustumCulled = false; voyant.visible = false; nuit.add(voyant)
    const verres = [corps, ...pieds, cable, suite, socle, bouton], tout = [...verres, face, voyant]
    return n => { const la = n > VU[0]; for (const o of tout) o.visible = la; if (!la) { for (const i of [18, 19]) L.uPt.value[i].w = 0; return }
      // on its own it blinks and dies; the press lights it for half a second; the slap, for good
      const v = sm(...VU, n), on = (frappe(n, RATE, [[0, .07, .5], [.3, .36, .3]]) + frappe(n, PRESSE, [[0, .05, .5], [.14, .56, .9], [.66, .7, .35]]) + frappe(n, TAPE, [[0, .05, .8], [.17, vif, 1]])) * (1 + .012 * Math.sin(n * 61)), enfonce = sm(PRESSE - .06, PRESSE, n) * (1 - sm(PRESSE + .1, PRESSE + .2, n))
      face.material.uniforms.uVu.value = v; for (const o of verres) { o.material.uniforms.uVu.value = v; o.k.setXYZW(0, 0, 0, 0, .5 * v); o.k.needsUpdate = true }
      const t = n - TAPE, a = t > 0 ? Math.exp(-6 * t) : 0; saut.makeTranslation(X + x + l / 2, 0, 34 * Math.abs(Math.sin(t * 15)) * a).multiply(m1.makeRotationY(-.085 * Math.sin(t * 21) * a)).multiply(m1.makeTranslation(-X - x - l / 2, 0, 0)); for (const o of [corps, ...pieds]) o.pose(0, saut); face.matrix.multiplyMatrices(saut, pose0); face.matrixWorldNeedsUpdate = true
      bouton.pose(0, m1.makeTranslation(X + I.x, I.y, 30 - 7 * enfonce)); face.material.uniforms.uI.value = on; voyant.material.uniforms.uI.value = v * (1 - Math.min(1, on * 3)); for (const i of [0, 1]) { L.uPt.value[18 + i].set(X + x + (i ? 160 : -160), o - e / 2 - 40, z + h / 2, on * .11); L.uPc.value[18 + i].set(...BLANC) } }
  })()

  // dust in the air: it is only seen where there is light
  const pous = (() => { const N = petit ? 260 : 520, p = new Float32Array(N * 3); let g = 7; const h = () => (g = g * 16807 % 2147483647) / 2147483647; for (let i = 0; i < N; i++) { p[i * 3] = X + (h() - .5) * 5200; p[i * 3 + 1] = (h() - .45) * 5200; p[i * 3 + 2] = h() * 3000 }
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(p, 3)); const m = new T.Points(G, new T.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { ...L, uT: { value: 0 }, uH: { value: 1000 } },
      vertexShader: LUM + 'uniform float uT, uH; varying vec3 vC; void main() { vec3 p = position; float k = fract(position.x * .137 + position.y * .071); p += 60. * vec3(sin(uT * .31 + k * 40.), cos(uT * .27 + k * 70.), sin(uT * .23 + k * 90.)); vec3 D = vec3(0.), S = vec3(0.); vec4 v = viewMatrix * vec4(p, 1.); eclaire(p, normalize(cameraPosition - p), normalize(cameraPosition - p), 1., D, S); vC = min(D * .06, vec3(1.4)) * (.4 + k); gl_Position = projectionMatrix * v; gl_PointSize = clamp((2. + 3. * k) * uH / -v.z * 1.6, 1., 9.); }',
      fragmentShader: 'varying vec3 vC; void main() { float d = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(vC * pow(max(0., 1. - d), 2.), 0.); }' })); m.frustumCulled = false; nuit.add(m); return m })()

  /* ---------- the floor: black and waxed. What stands on it is seen in it, less and less sharp, and the light spreads on it a little. uMot: in front of the word the reflection dies away. uBas: the last words stand on the floor, on a phone, it all goes down. ---------- */
  const sol = new T.Mesh(new T.PlaneGeometry(90000, 90000), new T.ShaderMaterial({ uniforms: { ...L, uR: { value: null }, uT: { value: new T.Vector2() }, uX: { value: X }, uRx: { value: new T.Vector2(X, 0) }, uMain: { value: new T.Vector2() }, uMot: { value: 1 }, uBas: { value: 0 } }, vertexShader: 'varying vec3 vM; void main() { vec4 p = modelMatrix * vec4(position, 1.); vM = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: LUM + `uniform sampler2D uR; uniform vec2 uT; uniform vec2 uRx, uMain; uniform float uX, uMot, uBas; varying vec3 vM;
    void main() { vec2 u = gl_FragCoord.xy / uT; vec3 V = normalize(cameraPosition - vM), r = vec3(0.); float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), p = 0.;
      for (int i = 0; i < 7; i++) { float k = (float(i) - 3. + a - .5) / 3.5, w = 1. - abs(k) * .55; r += w * textureLod(uR, u + vec2(0., k * .017), 1. + 1.6 * abs(k)).rgb; p += w; }
      float f = (1. - .72 * uBas) * mix(.16, .62, pow(1. - clamp(V.z, 0., 1.), 4.)) * mix(1., .05 + .95 * smoothstep(-2000., -300., -dot(vM.xy - vec2(uX, 0.), normalize(cameraPosition.xy - vec2(uX, 0.)))), uMot); vec3 D = vec3(0.), S = vec3(0.); eclaire(vM, vec3(0., 0., 1.), V, 24., D, S); float jour = 0.;
      if (uPorte.w > 0. && vM.y < ${YP}.) { vec3 lampe = vec3(uX + ${DP + SP}., ${YP + 2600}., 3300.); float t = (${YP}. - vM.y) / (lampe.y - vM.y), x = mix(vM.x, lampe.x, t), z = lampe.z * t, flou = 6. + 60. * t; jour = smoothstep(uPorte.x - flou, uPorte.x + flou, x) * (1. - smoothstep(uPorte.y - flou, uPorte.y + flou, x)) * (1. - smoothstep(uPorte.z - flou * 2., uPorte.z + flou * 2., z)) * exp((vM.y - ${YP}.) / ${PP}.);
        if (vM.y < 90.) { float k = -vM.y / (lampe.y - vM.y); vec2 q = vec2(mix(vM.x, lampe.x, k), lampe.z * k); float o = smoothstep(-20., 40., length(max(abs(q - vec2(uRx.x, 120.)) - vec2(310., 90.), 0.)) - 10. - 60. * k); ${TEASER ? `for (int i = 0; i < ${SUITE}; i++) { vec2 a = uPt[i].xz, d = (i == ${SUITE - 1} ? uMain : uPt[i + 1].xz) - a; o = min(o, smoothstep(38. - 30. * k, 72. + 70. * k, distance(q, a + d * clamp(dot(q - a, d) / dot(d, d), 0., 1.)))); }` : `for (int i = 0; i < ${NP}; i++) if (uPt[i].w > 0.) o = min(o, smoothstep(50. - 40. * k, 125. + 60. * k, distance(q, uPt[i].xz)));`} jour *= mix(.12, 1., o); } }
      vec2 c = vec2(vM.x - uRx.x, vM.y - uRx.y - clamp(floor(vM.y / ${PAS}. + .5), 0., ${NR - 1}.) * ${PAS}.), q = max(abs(c) - vec2(270., 90.), 0.); float sous = 1. - .85 * exp(-dot(q, q) / 9000.), l = length(vM.xy - vec2(uX, 0.));
      gl_FragColor = vec4((r / p * f + (D * .016 + S * .01) * sous + vec3(1., .56, .28) * jour * uPorte.w * .3 * (1. - .5 * uBas)) * exp(-l * l / 2.2e8), 1.); }` })); sol.frustumCulled = false; nuit.add(sol)

  /* ---------- the glow and the screen ---------- */
  const oc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), feuille = new T.Mesh(new T.PlaneGeometry(2, 2)), os = new T.Scene(); feuille.frustumCulled = false; os.add(feuille)
  const passe = (f, u, plus) => new T.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, blending: plus ? T.AdditiveBlending : T.NoBlending, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'varying vec2 u; ' + f })
  const baisse = passe('uniform sampler2D m; uniform vec2 d; uniform float k; void main() { vec3 c = vec3(0.); for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++) c += min(texture2D(m, u + d * (vec2(x, y) * 2. - 1.)).rgb, vec3(k)); gl_FragColor = vec4(c / 4., 1.); }', { m: { value: null }, d: { value: new T.Vector2() }, k: { value: 1e3 } })
  const monte = passe('uniform sampler2D m; uniform vec2 d; uniform float k; void main() { vec3 c = texture2D(m, u).rgb * 4.; for (int i = 0; i < 4; i++) { float a = float(i) * 1.5708; vec2 e = vec2(cos(a), sin(a)); c += 2. * texture2D(m, u + d * e).rgb + texture2D(m, u + d * vec2(e.x - e.y, e.x + e.y)).rgb; } gl_FragColor = vec4(c / 16. * k, 1.); }', { m: { value: null }, d: { value: new T.Vector2() }, k: { value: 1 } }, true)
  const ecran = passe(`uniform sampler2D m, b, g; uniform vec2 uS; uniform float uRay, uN, uL;
    void main() { vec3 c = texture2D(m, u).rgb + texture2D(b, u).rgb * .12; float loin = length((u - uS) * vec2(uL, 1.));      // loin: from the door, in heights of the screen
      if (uRay > 0.) { vec2 d = (uS - u) / 28.; vec3 r = vec3(0.); float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), w = 1.; vec2 p = u + d * a; for (int i = 0; i < 28; i++) { r += min(texture2D(g, p).rgb, vec3(3.)) * w; w *= .965; p += d; } c += r / 28. * uRay * vec3(1., .44, .2) * exp(-loin * 2.4); }
      vec2 q = (u - .5) * vec2(min(uL, 1.4), 1.); c *= (1. - .55 * smoothstep(.35, 1.05, length(q)));
      c = 1. - exp(-c); c = mix(c * 12.92, 1.055 * pow(max(c, vec3(1e-5)), vec3(1. / 2.4)) - .055, step(.0031308, c));
      float h = fract(sin(dot(gl_FragCoord.xy + uN, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor = vec4(c + (h - .5) / 170., 1.); }`, { m: { value: null }, b: { value: null }, g: { value: null }, uS: { value: new T.Vector2() }, uRay: { value: 0 }, uN: { value: 0 }, uL: { value: 1 } })
  let A = null, B = null, S = [], wh = '', qte = 1      // qte: how many of the pixels are drawn, less on a slow machine (ajuste in one.js). The glow and the reflection keep their size, so nothing changes in sight but the sharpness
  function toiles() {      // the sizes follow the canvas, 2.6 million pixels at most (1.3 on a phone): there are four samples in each, none in the reflection, which is blurred
    const w0 = toile.width, h0 = toile.height, c = w0 + 'x' + h0 + '/' + qte; if (c === wh) return; libere(); wh = c
    const k = Math.min(1, Math.sqrt((petit ? 1.3e6 : 2.6e6) / (w0 * h0))), kq = k * Math.sqrt(qte), w = Math.max(8, Math.round(w0 * k)), h = Math.max(8, Math.round(h0 * k)), o = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter }
    A = new T.WebGLRenderTarget(Math.max(8, Math.round(w0 * kq)), Math.max(8, Math.round(h0 * kq)), { ...o, samples: 4 }); B = new T.WebGLRenderTarget(w >> 1, h >> 1, { ...o, generateMipmaps: true, minFilter: 1008 }); for (let i = 1; i <= 7; i++) S.push(new T.WebGLRenderTarget(Math.max(2, w >> i), Math.max(2, h >> i), { ...o, depthBuffer: false }))
  }
  const libere = () => { for (const r of [A, B, ...S]) r?.dispose(); A = B = null; S = []; wh = '' }, tire = (m, r) => { feuille.material = m; rendu.setRenderTarget(r); rendu.render(os, oc) }

  /* ---------- where it is seen from: the numbers of vise (one.js). One stays where it is on the screen and the view turns round it, then it moves back to let it stand up. In the dark, once the line is out, it slides to leave the left to the last words ---------- */
  const oeil = new Float64Array(9), miroir = new T.PerspectiveCamera(), p = new V3(); miroir.matrixAutoUpdate = miroir.matrixWorldAutoUpdate = false; miroir.layers.enable(1); const renverse = new M4().makeScale(1, 1, -1)
  function cadre(n) {
    const { W, H, mot } = rail(), d = W / H < .9, k = Math.exp(mot[5]), e1 = adouci(entre(TOURNE, n)), e2 = adouci((n - DEPLIE[0] + .3) / 3.4), v = [0, 0, 0, -90, mot[4], mot[5] + .1 * (1 - adouci(n / 6.5)), mot[6] - mot[0] / k / W, mot[7] + mot[2] / k / H, mot[8]]      // the foot of One, where it is in the word
    v[3] += 44 * e1 + 5 * adouci((n - TOURNE[1] + 1.5) / (FIN_N - TOURNE[1] + 1.5)); v[4] = lerp(v[4], lerp(6, 3.5, e2), e1); v[8] = lerp(v[8], 48, e1)
    v[5] = lerp(v[5], Math.log(d ? Math.max(2900 / (.6 * H), k) : 2900 / (.8 * H)), e2); v[6] = lerp(lerp(v[6], d ? .3 : .27, e2), d ? TEASER ? .68 : .3 : .7, adouci((n - ETEINT - .6) / 3.3)); v[7] = lerp(v[7], d ? .64 : .87, e2)
    if (TEASER) { const e3 = adouci(entre(RETOUR, n)), m = (DROITE - RG.R) / 2, D = (LA.x + LA.l / 2 - m) * 1.07, F = [m, 0, BAS + RG.R - 60, -90, 6.5, Math.log(Math.max(2 * D / (W * (d ? .95 : .86)), 1000 / (H * .46))), .5, d ? .4 : .34, 26]      // from the front, the word in the middle of what the words leave above them and the lamp at its right
      for (let i = 0; i < 9; i++) v[i] = lerp(v[i], F[i], e3) }
    for (let i = 0; i < 9; i++) oeil[i] = v[i]; vise(cam, oeil, X, orbite.a, orbite.e); cam.near = 45; cam.far = 60000; cam.updateProjectionMatrix()
  }

  /* ---------- One: folded, then the S opens with the arm still in it (DEPLIE), and the arm goes up to the sky (LEVE): each joint straight to its angle, one single move ---------- */
  const q = {}, JOINTS = Object.keys(plie)
  // with the lamp: moves [from, to, the angles at the end], still in between. main: the hand at an angle, a distance and a height from J2, pointing down by f. J2 goes out of the ring first and comes back last. trap: an even speed between two short ramps, as a machine moves
  const trap = (a, b, n, r = .16) => { const u = clamp((n - a) / (b - a), 0, 1), v = 1 / (1 - r); return u < r ? v * u * u / r / 2 : u > 1 - r ? 1 - v * (1 - u) ** 2 / r / 2 : v * (u - r / 2) }
  const jeu = TEASER && (() => {
    const vers = (x, y, z, f) => { const a = x - VA.x + 261, b = y - VA.y, d = Math.hypot(a, b), e = Math.sqrt(d * d - 18.9 ** 2); return { j1: plie.j1, ...bras({ r: e, z, f, haut: false, j6: 90 }), j2: (Math.atan2(b, a) - Math.atan2(18.9, e)) / rad, j6: 90, j7: 0 } }
    const DESSUS = z => vers(INTER.x, INTER.y, z, 75), COIN = (z, f) => vers(LA.x - LA.l / 2 + 75, LA.y, z, f), H = INTER.z, tout = [0, 1]
    const K = [[27.6, 29.5, DESSUS(H + 90), [0, .6], [.18, 1]], [PRESSE - .2, PRESSE, DESSUS(H)], [PRESSE + .12, PRESSE + .32, DESSUS(H + 80)], [30.9, 31.5, COIN(560, 4)], [TAPE - .2, TAPE, COIN(LA.h + 64, 42)], [TAPE + .04, TAPE + .24, COIN(LA.h + 150, 30)], [32.5, 34.9, plie, [.36, 1], [0, .86]]]
    return { x: n => VA.x * (trap(27.75, 29.45, n) - trap(32.6, 34.3, n)), y: n => VA.y * (trap(27.3, 27.85, n) - trap(34.25, 34.8, n)),
      q(n) { let A = plie, i = 0; while (i < K.length - 1 && n >= K[i][1]) A = K[i++][2]; const [a, b, B, J2 = tout, J = tout] = K[i]; for (const j of JOINTS) { const [u, v] = j === 'j2' ? J2 : J; q[j] = lerp(A[j], B[j], trap(lerp(a, b, u), lerp(a, b, v), n, i === K.length - 1 ? .4 : .2)) } return q } }
  })()
  // the dance is the one of the home page (veille.js): one beat every .52 s, the S from side to side, the arm bent, the other way, the fingers clap
  const TEMPS = .52, vigueur = n => sm(DANSE[0], DANSE[0] + .6, n) * (1 - sm(DANSE[1] - .25, DANSE[1] + .05, n))
  function danse(n) {
    const e = vigueur(n), w = Math.PI * (n - DANSE[0]) / TEMPS, c = .5 - .5 * Math.cos(2 * w), tour = sm(DANSE[0] + 4 * TEMPS, DANSE[0] + 5 * TEMPS, n), recul = sm(SOUFFLE, SOUFFLE + .12, n) * Math.exp(-Math.max(0, n - SOUFFLE - .12) * 3.2)      // recul: the breath of the door pushes it
    return { j1: 15 * e * Math.sin(w) - 13 * recul, j2: 14 - 24 * e * Math.sin(w - .35), j3: 47 + 7 * e * c - 12 * recul, j4: -122 - 12 * e * c, j5: -4 + 24 * e * Math.sin(w - .6) + 22 * recul, j6: (50 * tour + 14) * e * Math.sin(w - .3), j7: 70 + e * (18 - 70 * Math.max(0, Math.cos(2 * w)) ** 6) }
  }
  const base = n => { if (!TEASER) return [0, 0, 0]; const e = vigueur(n), w = Math.PI * (n - DANSE[0]) / TEMPS; return [14 * e * Math.sin(2 * w) + jeu.x(n), jeu.y(n), 3.4 * e * Math.sin(w)] }      // where One is and where it looks
  function geste(n, un) {      // un: the first one, the only one with a part of its own in the teaser
    let en = null; if (TEASER && un && n > BAISSE[0]) { if (n > REPLIE[1]) return jeu.q(n); en = danse(n); const k = sm(...BAISSE, n); if (k < 1) for (const j of JOINTS) en[j] = lerp(haut[j], en[j], k)
      if (n > RENTRE[0]) { for (const j of JOINTS) q[j] = lerp(en[j], plie[j], sm(...(j === 'j1' ? REPLIE : RENTRE), n)); return q } n = 12.95 }      // each joint goes straight to its folded angle: the arm first, then the S closes with the arm still in it
    for (const j of JOINTS) q[j] = lerp(plie[j], (en || haut)[j], sm(...(j === 'j1' ? DEPLIE : LEVE), n)); if (!TEASER && n > SALUT[0]) q.j4 += 23 * sm(SALUT[0], SALUT[0] + .5, n) * (1 - sm(SALUT[1] - .8, SALUT[1], n)) * Math.sin((n - SALUT[0]) * 7.2); return q
  }

  const FIN = TEASER ? FIN_T : FIN_N; let n = 0, joue = false, fige = false
  const foyer = new V3(), LW = W0.map(() => new M4()), m1 = new M4(), m2 = new M4(), k = new Float32Array(FIL.length), TARD = .13      // TARD: each does what the one in front of it did a little before
  function allume(n) {
    const ronfle = 1 + .035 * Math.sin(n * 61) + .025 * Math.sin(n * 147), socle = LI[0].BL; let un = 1, nb = 1      // nb: how many of the line are lit, from the front. The others are not drawn
    for (let r = 0; r < NR; r++) {
      const de = r ? LIGNE + (r - 1) * .26 : ALLUME, fin = r ? ETEINT + (NR - 1 - r) * .13 : vif, reste = n < fin ? 1 : Math.exp(-(n - fin) * 15), la = n > de && reste > .003; let som = 0
      FIL.forEach((f, i) => { k[i] = frappe(n, de + i * (r ? .06 : .19), [BASE, ARC, FATIGUE, NET][i % 4]) * ronfle * reste * .85; som += k[i] / FIL.length }); if (r) L.uLig.value[r] = la ? Math.min(1.5, som / un) : 0; else { un = Math.max(som, .01); L.uLig.value[0] = 1; POINTS.forEach((o, i) => { if (o.i !== undefined) L.uPt.value[i].w = k[o.i] * .085 * o.f }) }
      if (r && la) { nb = r + 1; pose(geste(n - r * TARD), LW) } else if (r) continue
      const pied = m2.makeTranslation(0, r * PAS, 0).multiply(socle)
      for (const m of [...PEAU, ...COPIES]) { if (r ? la : !m.copie) { if (r) m1.copy(pied).multiply(LW[m.l]).multiply(m.inv); else m1.copy(LI[m.l].BL).multiply(m.inv); m.pose(r, m1); m.k.setXYZW(r, ...[0, 1, 2].map(i => m.fil[i] === undefined ? 0 : k[m.fil[i]]), som) } else m.pose(r, rien); m.k.needsUpdate = true }
    }
    for (const m of PEAU) m.geometry.instanceCount = nb; for (const m of COPIES) { m.geometry.instanceCount = nb; m.visible = nb > 1 }
    const mot = [frappe(n, LETTRE, ARC), frappe(n, LETTRE + .3, FATIGUE)].map((v, i) => v * ronfle * (n < TOURNE[0] + 2.05 - .25 * i ? 1 : Math.exp(-(n - TOURNE[0] - 2.05 + .25 * i) * 14)) * .85); const deux = TEASER && n > VU[0]; if (deux) for (const i of [0, 1]) mot[i] = frappe(n, RELUIT + .3 * i, i ? FATIGUE : ARC) * ronfle * .85; LETTRES.forEach((l, i) => { l.k.setXYZW(0, mot[i], mot[i], mot[i], deux ? .85 : k0(n) * (1 - sm(TOURNE[0] + 1.6, TOURNE[0] + 2.2, n))); l.k.needsUpdate = true; l.visible = n < TOURNE[0] + 2.3 || deux; l.material.uniforms.uVu.value = deux ? sm(...VU, n) : 1 })
    POINTS.forEach((o, i) => { const a = L.uPt.value[i], c = L.uPc.value[i]; if (o.lettre !== undefined) { a.set(o.p.x, o.p.y, o.p.z, mot[o.lettre] * .3); c.set(...BLANC) } else { p.copy(o.p).applyMatrix4(LI[o.k].BL); a.set(p.x, p.y, p.z, a.w); c.set(...ORANGE) } })
    const ouvre = adouci(entre(PORTE, n)), part = TEASER ? clamp((n - SOUFFLE) / SOUFFLE_D, 0, 1) : 0, reste = part ? Math.exp(-(n - SOUFFLE) * 7) : 1, x0 = X + DP - LP, x1 = x0 + 2 * LP * ouvre, feu = ouvre > 1e-4 && part < 1 ? sm(PORTE[0], PORTE[0] + .25, n) : 0; porte.visible = feu > 0; porte.material.uniforms.uD.value = part; porte.position.set((x0 + x1) / 2, YP, HP / 2 + 5); porte.scale.set(Math.max(1, x1 - x0), HP, 1); porte.material.uniforms.uI.value = feu; porte.material.uniforms.uL.value = x1 - x0; L.uPorte.value.set(x0, x1, HP, feu * reste); if (TEASER) { lampe(n); etincelles.visible = part > 0 && n < SOUFFLE + 3.2; etincelles.material.uniforms.uT.value = n }
    const { W, H } = rail(); sol.material.uniforms.uMot.value = 1 - sm(TOURNE[0], TOURNE[0] + 1.5, n) + (TEASER ? sm(...RETOUR, n) : 0); sol.material.uniforms.uRx.value.set(X + base(n)[0], base(n)[1]); if (TEASER) { p.set(60, 0, 0).applyMatrix4(LI[nomL.paume].BL); sol.material.uniforms.uMain.value.set(p.x, p.z) }; sol.material.uniforms.uBas.value = W / H < .9 && !TEASER ? sm(MOTS - 1, MOTS, n) : TEASER ? sm(RELUIT, RELUIT + 1.2, n) : 0; ecran.uniforms.uRay.value = .24 * feu * reste; foyer.set((x0 + x1) / 2, YP, HP * .62)
  }
  const k0 = n => .85 * sm(ALLUME, ALLUME + 2, n)      // the edges of the two letters while they are still off

  function dessine(n) {      // the night borrows the robot from the film's scene and gives it back at once: the cards of the page draw with it as well
    toiles(); const [bx, by, cap] = base(n), g = geste(n, true); if (TEASER) roule(g, X + bx, X, by); place(g, X + bx, by, cap); const jour = LOTS.map(l => l.niv); LOTS.forEach((l, i) => { l.niv = NIV[i]; l.visible = MONTRES[i]; nuit.add(l) }); cadre(n); allume(n); if (compte) compte(n > RELUIT + .3)
    const w = A.width, h = A.height; pous.material.uniforms.uT.value = n; pous.material.uniforms.uH.value = h; if (TEASER) etincelles.material.uniforms.uH.value = h; ecran.uniforms.uL.value = w / h
    // what the floor shows: the same scene from under it, in the same place of the screen
    miroir.projectionMatrix.copy(cam.projectionMatrix); miroir.projectionMatrixInverse.copy(cam.projectionMatrixInverse); miroir.matrixWorld.multiplyMatrices(renverse, cam.matrixWorld); miroir.matrixWorldInverse.copy(miroir.matrixWorld).invert()
    const tm = rendu.toneMapping; rendu.toneMapping = T.NoToneMapping; rendu.setClearColor(0, 0); niveler(1)
    sol.visible = pous.visible = false; habille(REFLET); tourne(T.BackSide); rendu.setRenderTarget(B); rendu.render(nuit, miroir); habille(NUIT); tourne(T.FrontSide); niveler(0); sol.visible = pous.visible = true
    sol.material.uniforms.uR.value = B.texture; sol.material.uniforms.uT.value.set(w, h); rendu.setRenderTarget(A); rendu.render(nuit, cam)
    let s = A; for (const [i, g] of S.entries()) { baisse.uniforms.m.value = s.texture; baisse.uniforms.d.value.set(.5 / s.width * (i ? 2 : 1), .5 / s.height * (i ? 2 : 1)); baisse.uniforms.k.value = i ? 1e3 : 14; tire(baisse, g); s = g }
    rendu.autoClear = false; for (let i = S.length - 1; i > 0; i--) { monte.uniforms.m.value = S[i].texture; monte.uniforms.d.value.set(1 / S[i].width, 1 / S[i].height); monte.uniforms.k.value = .92; tire(monte, S[i - 1]) } rendu.autoClear = true
    p.copy(foyer).project(cam); const e = ecran.uniforms; e.uS.value.set((p.x + 1) / 2, (p.y + 1) / 2); e.m.value = A.texture; e.b.value = S[0].texture; e.g.value = S[2].texture; e.uN.value = (n * 60 | 0) % 97; tire(ecran, null)
    rendu.toneMapping = tm; habille(JOUR); LOTS.forEach((l, i) => { l.niv = jour[i]; l.visible = true; monde.add(l) }); niveler(niveau())
  }

  return {
    get joue() { return joue }, get n() { return n }, get menu() { return n > MOTS }, get part() { return qte }, set part(x) { qte = x },
    lance() { n = 0; joue = true; fige = false }, montre(x) { n = x; joue = fige = true }, image() { dessine(n) }, libere,
    avance(dt, passe) { if (fige) return; n = passe ? FIN : Math.min(FIN, n + dt); if (n >= FIN) joue = false }, finit() { n = FIN; joue = fige = false },
    // the words of the film, by its own clock (data-de in index.html): only the last ones
    mots() { return n < MOTS ? 0 : 17.7 + (n - MOTS) * .7 },
  }
}
