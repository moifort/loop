// The network: the wiring chapter of Nano's technical page (nano/nano.js), played again in a card of the grid. A line of light goes up One and turns its shells to glass; the orders leave the computer
// and run along the real cables, up to the hand, which closes a little each time one gets there; what the sensors feel comes back.
// On a light card: the glass is drawn by its dark edges, a cable at rest is pale, and the light is a strong orange.
// Everything is a pure function of u, like the other scenes of cartes.js.
const rad = Math.PI / 180, TAU = 2 * Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u) }, mel = (a, b, u) => a + (b - a) * u, fr = x => x - Math.floor(x)
export const DUREE = 9
const HAUT = 1420, PAS = 1050      // the top of One, in mm, and how far apart two orders are along the cable
const ligne = u => mel(-60, HAUT, sm(.03, .24, u)), vie = u => sm(.13, .3, u), phase = u => .62 * DUREE * u + .06      // the height under which One is glass, how much light runs in the cables, and how far it has run, in orders
export const camera = u => { const e = sm(0, 1, u); return { c: [mel(130, 150, e), 0, mel(640, 655, e)], az: mel(-46, -80, e), el: mel(13, 8, e), h: mel(1660, 1540, e), dx: -.3 } }

/* ---------- how far each point of the cables is from the computer, along the cables ---------- */
let pret = null
export const prepare = ({ T, C, LI, pose, nomL }) => pret ??= (async () => {
  const M = pose({ j1: 0, j2: 0, j3: 60, j4: -120, j5: 0, j6: 0, j7: 26 }, LI.map(() => new T.Matrix4())), pas = 14, cles = new Map(), cel = [], fils = C.filter(b => b.mat === 3), lot = fils[0].lot, pos = lot.geometry.attributes.position, loin = new Float32Array(pos.count), vus = new Set(), v = new T.Vector3(), N = new T.Matrix4(), I = [], K = []
  let quart = performance.now(); const souffle = async () => { if (performance.now() - quart > 6) { await new Promise(r => setTimeout(r)); quart = performance.now() } }
  for (const b of fils) {      // the points of the cables, gathered in cells of 14 mm
    const g = lot.getGeometryIdAt(b.id), { vertexStart: a, vertexCount: n } = lot.getGeometryRangeAt(g); if (vus.has(g)) continue; vus.add(g); N.multiplyMatrices(M[b.l], b.loc)
    for (let i = a; i < a + n; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(N); const X = Math.round(v.x / pas) + 200, Y = Math.round(v.y / pas) + 200, Z = Math.round(v.z / pas) + 20, k = X * 1e6 + Y * 1e3 + Z
      let c = cles.get(k); if (!c) { c = { X, Y, Z, p: new T.Vector3(), n: 0, d: 1e9, fait: false }; cles.set(k, c); cel.push(c) } c.p.add(v); c.n++; I.push(i); K.push(c)
    }
    await souffle()
  }
  for (const c of cel) c.p.divideScalar(c.n)
  const de = f => { const b = C.find(b => b.f === f); return b.c.clone().applyMatrix4(b.loc).applyMatrix4(M[b.l]) }, pres = p => cel.reduce((a, c) => c.p.distanceTo(p) < a.p.distanceTo(p) ? c : a), file = [], faits = []      // file: the nearest cell comes out first
  const pousse = c => { let i = file.push(c) - 1; while (i) { const p = (i - 1) >> 1; if (file[p].d <= c.d) break; file[i] = file[p]; i = p } file[i] = c }
  const tire = () => { const h = file[0], c = file.pop(); if (file.length) { let i = 0; for (;;) { let j = 2 * i + 1; if (j >= file.length) break; if (j + 1 < file.length && file[j + 1].d < file[j].d) j++; if (file[j].d >= c.d) break; file[i] = file[j]; i = j } file[i] = c } return h }
  const p0 = pres(de('calculateur')); p0.d = 0; pousse(p0)
  for (let reste = cel; ;) {
    while (file.length) {
      const c = tire(); if (c.fait) continue; c.fait = true; faits.push(c)
      for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let e = -1; e < 2; e++) { const w = cles.get((c.X + a) * 1e6 + (c.Y + b) * 1e3 + c.Z + e); if (w && !w.fait) { const d = c.d + c.p.distanceTo(w.p); if (d < w.d) { w.d = d; pousse(w) } } }
    }
    reste = reste.filter(c => !c.fait); if (!reste.length) break
    let m = 1e9, A, B; for (let i = 0; i < reste.length; i += 2) for (let j = 0; j < faits.length; j += 3) { const d = reste[i].p.distanceToSquared(faits[j].p); if (d < m) { m = d; A = reste[i]; B = faits[j] } }      // a gap, at a plug: the light jumps over it
    A.d = B.d + Math.sqrt(m); pousse(A); await souffle()
  }
  for (let i = 0; i < I.length; i++) loin[I[i]] = K[i].d
  lot.geometry.setAttribute('loin', new T.BufferAttribute(loin, 1))
  return { main: pres(de('camera_prise')).d }
})().then(n => pret = n)

// the arm, held out, moves on slowly; the fingers close a little each time an order gets to them
const battement = u => { const a = fr(phase(u) - (pret?.main || 0) / PAS); return vie(u) * Math.exp(-a * 5) * sm(0, .06, a) }
export const geste = u => { const e = sm(.1, 1, u); return { main: [mel(700, 745, e), mel(-150, 30, e), mel(905, 1010, e)], f: mel(16, 4, e), j7: 58 - 40 * battement(u) } }

/* ---------- what is drawn: One in glass, its cables, the light in them ---------- */
const ONDES = `vec2 ondes(float s) { float a = fract(uPh - s / ${PAS}.) * ${PAS}., b = fract(uPh * .5 + .3 + s / 1700.) * 1700.; return vec2(exp(-a / 150.) + exp((a - ${PAS}.) / 40.), .7 * (exp(-b / 80.) + exp((b - 1700.) / 40.))); }\n`      // x: the orders, y: what comes back, each a front and its tail
export function reseau({ T, g, C, LOTS, rendu, scene, monde, cam }) {
  const u = { uV: { value: -60 }, uPh: { value: 0 }, uNe: { value: 0 }, uBat: { value: 0 } }, Z = 'vZ = (modelMatrix * batchingMatrix * vec4(transformed, 1.)).z;'
  const change = (m, cle, f) => { const avant = m.onBeforeCompile; m.onBeforeCompile = s => { avant?.(s); Object.assign(s.uniforms, u); f(s) }; m.customProgramCacheKey = () => cle; return m }, debut = (s, sommet, point) => { s.vertexShader = s.vertexShader.replace('void main() {', sommet + '\nvoid main() {'); s.fragmentShader = s.fragmentShader.replace('void main() {', point + '\nvoid main() {') }, met = (s, ou, quoi, fin = '') => { s.vertexShader = s.vertexShader.replace(`#include <${ou}>`, `${fin}#include <${ou}>\n${quoi}`) }, sort = (s, quoi) => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', quoi + '\n#include <opaque_fragment>') }
  // the shells: solid over the line, which shines, and glass under it
  const pleins = [0, 1, 2].map(i => { const m = LOTS[i].material.clone(); m.onBeforeCompile = LOTS[i].material.onBeforeCompile; return change(m, 'coupe' + i, s => { debut(s, 'varying float vZ;', 'varying float vZ; uniform float uV;'); met(s, 'project_vertex', Z); s.fragmentShader = s.fragmentShader.replace('void main() {', 'void main() {\nif (vZ < uV) discard;'); sort(s, 'outgoingLight += vec3(1., .36, .1) * exp((uV - vZ) / 9.) * 2. * step(-50., uV);') }) })
  const verre = change(new T.MeshBasicMaterial({ color: '#5b6270', transparent: true, depthWrite: false, toneMapped: false }), 'verre', s => { debut(s, 'varying float vZ; varying vec3 vN, vP;', 'varying float vZ; varying vec3 vN, vP; uniform float uV;'); met(s, 'project_vertex', Z + ' vN = normalMatrix * mat3(batchingMatrix) * normal; vP = -mvPosition.xyz;'); sort(s, 'if (vZ > uV) discard; float bord = 1. - abs(dot(normalize(vN), normalize(vP))); outgoingLight = vec3(.3, .33, .4); diffuseColor.a = .014 + .56 * pow(bord, 2.3);') })
  // the cables: orange, dark at rest, lit by what runs in them. Then the same again, thicker, for the glow around the light
  const cable = (cle, o, gros, couleur) => change(new T.MeshBasicMaterial({ toneMapped: false, ...o }), cle, s => { debut(s, 'attribute float loin; uniform float uV, uPh, uNe; varying float vZ, vS; varying vec3 vN, vP;\n' + ONDES, 'uniform float uV, uPh, uNe; varying float vZ, vS; varying vec3 vN, vP;\n' + ONDES); met(s, 'begin_vertex', `vS = loin; vec2 no = ondes(loin); transformed += normal * (${gros});`); met(s, 'project_vertex', Z + ' vN = normalMatrix * mat3(batchingMatrix) * normal; vP = -mvPosition.xyz;'); sort(s, 'float face = max(dot(normalize(vN), normalize(vP)), 0.), vif = smoothstep(uV + 2., uV - 60., vZ) * uNe; vec2 no = clamp(ondes(vS), 0., 1.);\n' + couleur) })
  const fils = cable('fils', {}, '1.1 + uNe * 1.8 * max(no.x, no.y)', 'outgoingLight = mix(diffuseColor.rgb * (.3 + .7 * face), vec3(.8, .69, .64) * (.72 + .28 * face), .9 * vif); outgoingLight = mix(outgoingLight, vec3(.12, .13, .16), .8 * no.y * vif); outgoingLight = mix(outgoingLight, mix(vec3(1., .16, .01), vec3(1., .42, .08), no.x * no.x * no.x), min(1., 1.6 * no.x) * vif);')
  const halo = cable('halo', { transparent: true, depthWrite: false }, '2. + 19. * no.x', 'outgoingLight = vec3(1., .3, .05); diffuseColor.a = vif * .42 * face * face * no.x;')
  // the computer stays solid in the glass, and beats as each order leaves it
  const b = C.find(b => b.f === 'calculateur'), S = b.lot.geometry, { indexStart, indexCount } = b.lot.getGeometryRangeAt(b.lot.getGeometryIdAt(b.id)), G = new T.BufferGeometry(), un = { ...u, uC: { value: b.c } }; for (const k of ['position', 'normal', 'lum']) G.setAttribute(k, S.attributes[k]); G.setIndex(S.index); G.setDrawRange(indexStart, indexCount)
  const corps = new T.Mesh(G, new T.ShaderMaterial({ uniforms: un,
    vertexShader: 'uniform vec3 uC; uniform float uBat; attribute vec2 lum; varying vec3 vO; varying float vZ, vL; void main() { vL = lum.x; vO = normal; vec3 p = uC + (position - uC) * (1.04 + .06 * uBat); vZ = (modelMatrix * vec4(p, 1.)).z; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }',
    fragmentShader: 'uniform float uBat, uNe, uV; varying vec3 vO; varying float vZ, vL; void main() { if (vZ > uV) discard; vec3 o = abs(normalize(vO)); float f = (o.y > .7 ? .8 : o.z > .7 ? 1. : .42) * mix(.3, 1., vL * vL); gl_FragColor = vec4(mix(vec3(.03, .07, .05), mix(vec3(.8, .16, .02), vec3(1., .36, .07), uBat), uNe) * f, 1.);\n#include <colorspace_fragment>\n}' }))
  const lueur = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ uniforms: un, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: 'uniform vec3 uC; uniform float uBat; varying vec2 vU; void main() { vU = position.xy * 2.; vec4 m = modelViewMatrix * vec4(uC, 1.); m.xy += position.xy * (420. + 90. * uBat); gl_Position = projectionMatrix * m; }',
    fragmentShader: 'uniform float uBat, uNe; varying vec2 vU; void main() { float r = max(0., 1. - length(vU)); gl_FragColor = vec4(1., .3, .05, r * r * (.12 + .3 * uBat) * uNe); }' }))
  for (const m of [corps, lueur]) { m.matrixAutoUpdate = false; m.frustumCulled = false; g.add(m) } lueur.layers.set(1); lueur.renderOrder = 4
  const seuls = (l, f) => { const etats = [scene, monde].map(p => p.children.map(o => o.visible)); for (const o of scene.children) o.visible = o === monde; for (const o of monde.children) o.visible = l.includes(o); f();[scene, monde].forEach((p, k) => p.children.forEach((o, i) => o.visible = etats[k][i])) }
  return {
    matieres: () => [[...pleins, fils], [verre, verre, verre, halo]],      // by lot, for cartes.js to compile them ahead
    regle(x) { u.uV.value = ligne(x); u.uNe.value = vie(x); u.uPh.value = phase(x); u.uBat.value = (.5 + .5 * Math.cos((phase(x) - .03) * TAU)) ** 1.6; for (const m of [corps, lueur]) { m.matrix.copy(b.M4); m.matrixWorldNeedsUpdate = true } },
    ombre: x => 1 - .8 * sm(.03, .24, x),
    // three passes: what is solid, then the shells in glass over it, then the glow
    tire(x) {
      const avant = LOTS.map(l => l.material), v = u.uV.value; pleins.forEach((m, i) => LOTS[i].material = m); LOTS[3].material = fils
      if (v >= HAUT) for (const i of [0, 1, 2]) LOTS[i].visible = false
      rendu.render(scene, cam); for (const i of [0, 1, 2]) LOTS[i].visible = true
      rendu.autoClear = false
      if (v > -50) seuls(LOTS.slice(0, 3), () => { for (const i of [0, 1, 2]) LOTS[i].material = verre; rendu.render(scene, cam) })
      if (u.uNe.value > 0) seuls([LOTS[3]], () => { LOTS[3].material = halo; rendu.render(scene, cam) })
      rendu.autoClear = true; LOTS.forEach((l, i) => l.material = avant[i])
    }
  }
}
