// « Il s'entraîne seul »: one robot at work, then the camera goes back, and there are thousands of them, each at its own gesture; then the rooms grow around them.
// The scroll leads the camera, time leads the gestures. The robot in the middle is the film's own, until it is small; the others are lighter copies of it, all drawn at once: simulation.bin (source/simulation/foule.mjs) says where each part is, all along each gesture.
// World frame, in mm: the first robot stands at 0, x to its front, y away from the visitor, z up.
const rad = Math.PI / 180, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mel = (a, b, u) => a + (b - a) * u, adouci = u => u * u * u * (u * (u * 6 - 15) + 10)
const PAS = [2100, 3900]      // from one robot to the next, alone, then each in its room
const HAUT_ROBOT = 1300, HEROS = 230      // px on the screen: above which height the film's own robot is drawn
const AVANCE = .12, ARRET = AVANCE / (3.2 + AVANCE)      // the camera sets off this many screens before the section fills the screen, which happens at ARRET (the section is 4.2 screens high in one.css)

export default async function ({ petit, niveau3, T, toile, rendu, scene, monde, C, place, contact, sombre, eclaire, cache, piste, CHOSES, reveil, amorce, souffle, autour, lire, doux }, boite) {
  const FINS = petit ? [420, 110] : [300, 85]      // px on the screen: above which height the heavier copies are drawn. Pixels are small on a phone
  const brut = await lire('simulation.bin'), n0 = new DataView(brut.buffer, brut.byteOffset).getUint32(0, true), D = JSON.parse(new TextDecoder().decode(brut.subarray(4, 4 + n0))); let q = 4 + n0
  const lit = (Type, n) => { const a = new Type(brut.buffer.slice(brut.byteOffset + q, brut.byteOffset + (q += n * Type.BYTES_PER_ELEMENT))); return a }, { F, TEX, pieces: PIECES } = D, G = PIECES.length, M4 = T.Matrix4, V3 = T.Vector3

  /* ---------- what is in the file ---------- */
  // three.js draws copies when it sees these marks: its own classes for that are not in vendor/three.js
  const copies = (g, n = 0) => Object.assign(g, { isInstancedBufferGeometry: true, instanceCount: n }), parCopie = (a, n) => Object.assign(new T.BufferAttribute(a, n), { isInstancedBufferAttribute: true, meshPerAttribute: 1 })
  const FLOTTANT = 1015, PROCHE = 1003, donnees = (data, width, height, o) => Object.assign(new T.CanvasTexture({ data, width, height }), { isDataTexture: true, generateMipmaps: false, flipY: false, unpackAlignment: 1, ...o })
  const lots = {}; for (const [n, { nv, ni, e, plat }] of Object.entries(D.lots)) {
    const P = lit(Int16Array, nv * 4), A = lit(Uint8Array, nv * 8), I = lit(Uint16Array, ni + ni % 2); if (!ni) continue
    const N = new Int8Array(nv * 4), K = new Uint8Array(nv * 4), Q = new Uint8Array(nv * 4), g = new T.BufferGeometry(); for (let i = 0; i < nv; i++) { if (!(i & 1023)) await souffle(0, 5); for (let k = 0; k < 4; k++) { N[i * 4 + k] = A[i * 8 + k]; K[i * 4 + k] = A[i * 8 + 4 + k] } Q[i * 4] = P[i * 4 + 3]; Q[i * 4 + 1] = N[i * 4 + 3] }
    g.setAttribute('position', new T.BufferAttribute(P, 4)); g.setAttribute('normal', new T.BufferAttribute(N, 4, true)); g.setAttribute('teinte', new T.BufferAttribute(K, 4, true)); g.setAttribute('sorte', new T.BufferAttribute(Q, 4)); g.setIndex(new T.BufferAttribute(I.subarray(0, ni), 1)); lots[n] = { g, e, plat }
  }
  const t16 = lit(Int16Array, G * F * 120), tab = new Float32Array(t16.length); for (let i = 0; i < tab.length; i++) { if (!(i & 8191)) await souffle(0, 5); tab[i] = t16[i] / (i % 4 === 3 ? 8 : 16384) }
  const uni = { uTab: { value: donnees(tab, 30, G * F, { type: FLOTTANT, minFilter: PROCHE, magFilter: PROCHE }) }, uTemps: { value: 0 }, uVoile: { value: new T.Vector2(1e6, 2e6) }, uLisse: { value: 1 } }
  const o8 = lit(Uint8Array, TEX * TEX * G), rgba = new Uint8Array(o8.length * 4); for (let i = 0; i < o8.length; i++) { if (!(i & 8191)) await souffle(0, 5); rgba[i * 4] = o8[i] } const OMBRES = donnees(rgba, TEX, TEX * G, { minFilter: T.LinearFilter, magFilter: T.LinearFilter })

  /* ---------- drawing many at once ---------- */
  // aOu: where the copy is, how far its room has grown, how far the robot has come up through the floor, as the things of the film do. aGe: its gesture, where it starts in it, how long there and back takes. A gesture is played, then played backwards, with a short rest at both ends
  const COMMUN = `attribute vec4 aOu; attribute vec3 aGe; uniform sampler2D uTab; uniform float uTemps;
    float moment() { float t = fract(uTemps / aGe.z + aGe.y) * 2.; t = t < 1. ? clamp(t / .92, 0., 1.) : 1. - clamp((t - 1.) / .92, 0., 1.); return t * ${(F - 1).toFixed(1)}; }
    void membre(int l, out vec4 a, out vec4 b, out vec4 c) { float f = moment(), k = min(floor(f), ${(F - 2).toFixed(1)}); f -= k; int y = int(aGe.x) * ${F} + int(k), x = l * 3;
      a = mix(texelFetch(uTab, ivec2(x, y), 0), texelFetch(uTab, ivec2(x, y + 1), 0), f); b = mix(texelFetch(uTab, ivec2(x + 1, y), 0), texelFetch(uTab, ivec2(x + 1, y + 1), 0), f); c = mix(texelFetch(uTab, ivec2(x + 2, y), 0), texelFetch(uTab, ivec2(x + 2, y + 1), 0), f); }`
  const VOILE = 'uniform vec2 uVoile; varying float vLoin;', voile = 'smoothstep(uVoile.x, uVoile.y, vLoin)'
  const matiere = (e, plat, coupe) => {      // coupe: cut at the floor, for what comes up through it. The rooms do without: a phone draws what nothing cuts faster, it knows beforehand what is hidden. plat: each triangle is flat, its normal is found while it is drawn
    const m = new T.MeshStandardMaterial({ roughness: .46, side: T.DoubleSide, flatShading: !!plat }); if (coupe) m.defines.COUPE = ''; m.onBeforeCompile = s => {
      Object.assign(s.uniforms, uni, { uE: { value: e } })
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${COMMUN}\nattribute vec4 teinte; attribute vec4 sorte; uniform float uE; varying vec4 vTeinte; varying float vMetal, vLoin, vZ, vClair;`).replace('#include <beginnormal_vertex>', `
        vec4 lx, ly, lz; float lien = floor(sorte.x + .5); if (lien > 9.5) { lx = vec4(1., 0., 0., 0.); ly = vec4(0., 1., 0., 0.); lz = vec4(0., 0., aOu.z, 0.); } else { membre(int(lien), lx, ly, lz); if (lien > 8.5) lz *= aOu.z; }
        vec3 objectNormal = vec3(dot(lx.xyz, normal), dot(ly.xyz, normal), dot(lz.xyz, normal)); vTeinte = teinte; vMetal = sorte.y / 127.; vClair = lien > 8.5 ? 1.16 : 1.;`)
        .replace('#include <begin_vertex>', 'vec4 lp = vec4(position * uE, 1.); vec3 transformed = vec3(dot(lx, lp), dot(ly, lp), dot(lz, lp)) + vec3(aOu.xy, (aOu.w - 1.) * 1900.); vZ = transformed.z;').replace('#include <project_vertex>', '#include <project_vertex>\nvLoin = -mvPosition.z;')
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vTeinte; varying float vMetal, vZ, vClair; ${VOILE}`).replace('#include <color_fragment>', '#ifdef COUPE\nif (vZ < -8.) discard;\n#endif\ndiffuseColor.rgb = pow(vTeinte.rgb, vec3(2.2)) * vClair;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vMetal * .9;')
        .replace('#include <aomap_fragment>', 'float lu = vTeinte.a; reflectedLight.indirectDiffuse *= lu; reflectedLight.indirectSpecular *= lu * lu; reflectedLight.directDiffuse *= mix(.55, 1., lu); reflectedLight.directSpecular *= lu;')
        .replace('#include <dithering_fragment>', `#include <dithering_fragment>\ngl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(1.), ${voile});`)
    }; return m
  }
  const MAX = 7000, foule = new T.Group(); foule.visible = false; scene.add(foule)
  const ajoute = (g, m, max, ordre = 0) => { const o = new T.Mesh(g, m); g.setAttribute('aOu', parCopie(new Float32Array(max * 4), 4)); g.setAttribute('aGe', parCopie(new Float32Array(max * 3), 3)); for (const k of ['aOu', 'aGe']) g.attributes[k].usage = 35048; copies(g); autour(g); o.frustumCulled = false; o.renderOrder = ordre; o.layers.set(1); o.n = 0; foule.add(o); return o }
  for (const n in lots) lots[n].o = ajoute(lots[n].g, matiere(lots[n].e, lots[n].plat, !n.startsWith('salle')), n.startsWith('robot') ? MAX : 700)
  const plan = () => { const g = new T.PlaneGeometry(1, 1); g.deleteAttribute('normal'); return g }, plat = (ordre, vertexShader, fragmentShader, plus = {}) => ajoute(plan(), new T.ShaderMaterial({ uniforms: { ...uni, ...plus }, transparent: true, depthWrite: false, toneMapped: false, vertexShader, fragmentShader }), MAX, ordre)
  // the floor under each one: a thin square, the ground of its simulation; the floor of its room, with the shadow of the furniture; its own shadow
  const carres = plat(1, `attribute vec4 aOu; attribute vec3 aGe; uniform float uCote; varying vec2 vP; varying float vA; ${VOILE} void main() { vP = position.xy * uCote; vA = (1. - aOu.z) * aOu.w; vec4 p = modelViewMatrix * vec4(aGe.xy + vP, 0., 1.); vLoin = -p.z; gl_Position = projectionMatrix * p; }`,
    `uniform float uCote, uTrait; varying vec2 vP; varying float vA; ${VOILE} void main() { vec2 d = uCote * .5 - abs(vP); float m = min(d.x, d.y), l = max(uTrait, fwidth(m) * .8), a = 1. - smoothstep(l * .5, l * .5 + fwidth(m), m); gl_FragColor = vec4(vec3(.78, .8, .835), a * vA * .62 * (1. - ${voile})); }`, { uCote: { value: 2000 }, uTrait: { value: 9 } })
  const SOLS = { uSol: { value: PIECES.map(p => new T.Vector4(...p.sol)) } }
  const sols = plat(2, `attribute vec4 aOu; attribute vec3 aGe; uniform vec4 uSol[${G}]; varying vec2 vUv; varying float vA, vG; ${VOILE} void main() { vec4 s = uSol[int(aGe.x)]; vUv = uv; vA = aOu.z; vG = aGe.x; vec4 p = modelViewMatrix * vec4(aOu.xy + mix(s.xz, s.yw, uv), 0., 1.); vLoin = -p.z; gl_Position = projectionMatrix * p; }`,
    `uniform sampler2D uOmbres; varying vec2 vUv; varying float vA, vG; ${VOILE} void main() { vec2 u = vec2(vUv.x, (vG + clamp(vUv.y, .006, .994)) / ${G.toFixed(1)}); float o = texture2D(uOmbres, u).r; gl_FragColor = vec4(mix(vec3(.93, .936, .946), vec3(.42, .45, .52), o * .72), smoothstep(0., .5, vA) * (1. - ${voile})); }`, { ...SOLS, uOmbres: { value: OMBRES } })
  const ombres = plat(3, `${COMMUN} varying vec2 vP; varying float vA; ${VOILE} void main() { vec4 a, b, c; membre(0, a, b, c); vA = smoothstep(.62, 1., aOu.w); vP = position.xy * vec2(1300., 940.); vec4 m = vec4(vP + vec2(-10., 0.), 0., 1.), p = modelViewMatrix * vec4(aOu.xy + vec2(dot(a, m), dot(b, m)), 1., 1.); vLoin = -p.z; gl_Position = projectionMatrix * p; }`,
    `varying vec2 vP; varying float vA; ${VOILE} float b(float r, float f) { vec2 d = abs(vP) - vec2(300., 120.) + r; return 1. - smoothstep(-f, f, length(max(d, 0.)) + min(max(d.x, d.y), 0.) - r); } void main() { gl_FragColor = vec4(.05, .08, .17, vA * (.42 * b(40., 60.) + .16 * b(120., 330.)) * (1. - ${voile})); }`)
  for (const o of [carres, sols, ombres]) { o.material.side = T.DoubleSide; o.material.forceSinglePass = true }

  /* ---------- the way of the camera, from 0 to 1 ---------- */
  const ln = Math.log, RAIL = {      // h: the height of the picture in mm, c: what it looks at, dx: how far to the right of the middle
    h: piste([0, ln(1480)], [ARRET, ln(1500)], [.11, ln(1950)], [.28, ln(12000)], [.4, ln(42000)], [.59, ln(45000)], [.84, ln(31000)], [1, ln(14500)]), az: piste([0, -80], [.12, -79], [.55, -60], [1, -50]), el: piste([0, 13], [ARRET, 13.4], [.29, 25], [.55, 31], [.86, 38], [1, 36]),
    x: piste([0, 90], [.1, 90], [.4, 0], [1, 0]), z: piste([0, 400], [.1, 400], [.5, 0], [1, 0]), dx: piste([0, .1], [.1, .1], [.3, 0], [1, 0]), dy: piste([0, .04], [.4, .04], [.62, .05], [.86, .12], [1, .13]),
    pas: piste([.55, 0], [.82, 1]), pieces: piste([.61, 0], [.9, 1]), leve: piste([.12, 0], [.19, 5], [.27, 12], [.39, 60]) }      // leve: how far around the first one the others have come up
  const cam = new T.PerspectiveCamera(24, 1, 100, 1e6), v = new V3(), coin = new V3(), toit = new M4(), m1 = new M4(); cam.up.set(0, 0, 1); cam.layers.enable(1)
  const hasard = (i, j, k) => { const x = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return x - Math.floor(x) }
  const cellules = new Map(), cellule = (i, j) => { const k = i * 4096 + j; let c = cellules.get(k); if (!c) { const g = i || j ? (((i * 3 + j * 4 + Math.floor(hasard(i, j, 1) * 3)) % G) + G) % G : 0; cellules.set(k, c = { g, o: i || j ? hasard(i, j, 2) : 0, s: (2 * PIECES[g].s + 1) * (i || j ? .9 + .25 * hasard(i, j, 3) : 1), r: hasard(i, j, 4) }) } return c }
  const allure = t => { t = (t - Math.floor(t)) * 2; return t < 1 ? clamp(t / .92) : 1 - clamp((t - 1) / .92) }      // the same as moment(), for the robot in the middle

  // ahead of the first picture, so that the page does not stop: the programs, then each thing drawn once, one per picture, on one pixel
  await rendu.compileAsync(foule, cam, scene).catch(() => {}); foule.updateMatrixWorld(true)
  for (const o of foule.children) await amorce(() => { const m = monde.visible; monde.visible = false; foule.visible = true; for (const a of foule.children) a.visible = a === o; o.geometry.instanceCount = 1; rendu.setScissor(0, 0, 1, 1); rendu.setScissorTest(true); rendu.render(scene, cam); rendu.setScissorTest(false); foule.visible = false; monde.visible = m })
  const ecran = boite.querySelector('canvas'), x2 = ecran.getContext('2d'), dits = [...boite.querySelectorAll('.dit')]
  const nb = dits.map(e => [...e.querySelectorAll('b')]), lang = document.documentElement.lang === 'en' ? 'en-US' : 'fr-FR', chiffres = new Intl.NumberFormat(lang), ecrit = { format: n => chiffres.format(n).replace(/\u202f/g, '\u00a0') }; if (doux) nb[2][0].textContent = ecrit.format(1e5)
  let carte = -1, tete = .26, sous = [.26, .26], temps = 0, duree = [0, 0, 0], p = -1, but = 0, L = 0, H = 0, W = 0, Hc = 0, vus = 0, tour = 0, frais = true, vu = 0, faite = '', dens = 2, lent = .014, nLents = 0, plein = 0
  function mesure() { W = ecran.clientWidth; Hc = ecran.clientHeight; const fin = e => e.offsetTop + e.offsetHeight; tete = (fin(dits[0]) + 22) / Hc; sous = [1, 2].map(i => (fin(dits[i]) + 22) / Hc); boite.style.setProperty('--ch', fin(dits[2]) + 26 + 'px'); boite.style.setProperty('--cx', dits[2].offsetLeft + 'px'); const d = Math.min(dens, devicePixelRatio, toile.width / W, toile.height / Hc); L = Math.round(W * d); H = Math.round(Hc * d); if (ecran.width !== L || ecran.height !== H) { ecran.width = L; ecran.height = H } }
  const met = (o, x, y, g, z, a, b, c) => { const n = o.n * 3, m = o.n++ * 4, A = o.geometry.attributes.aOu.array, B = o.geometry.attributes.aGe.array; A[m] = x; A[m + 1] = y; A[m + 2] = g; A[m + 3] = z; B[n] = a; B[n + 1] = b; B[n + 2] = c }

  function dessine(p, x = x2, l = L, h = H) {
    const asp = l / h, debout = clamp((1 - asp) / .5), hv = Math.exp(RAIL.h(p)) * mel(1, mel(1.75, 1.35, clamp(p / .5)), debout), az = (RAIL.az(p) - 4 * debout * (1 - clamp(p / .3))) * rad, el = RAIL.el(p) * rad, d = hv / 2 / Math.tan(12 * rad), k = RAIL.pas(p), pas = mel(...PAS, k), cr = RAIL.pieces(p), pr = rendu.getPixelRatio(), moi = PIECES[0]
    const centre = r => [mel(r.mil[0], (r.sol[0] + r.sol[1]) / 2, k), mel(r.mil[1], (r.sol[2] + r.sol[3]) / 2, k)], centres = PIECES.map(centre)
    cam.aspect = asp; cam.near = Math.max(100, d * .3); cam.far = d * 4; const cx = RAIL.x(p) - centres[0][0] * 1, cz = RAIL.z(p)
    cam.position.set(cx + Math.cos(az) * Math.cos(el) * d, Math.sin(az) * Math.cos(el) * d - 60 * (1 - clamp(p / .4)), cz + Math.sin(el) * d); cam.lookAt(cx, -60 * (1 - clamp(p / .4)), cz); const dy = mel((tete + .88) / 2 - .5, RAIL.dy(p) + .04 * debout, adouci(clamp((p - ARRET) / .28)))      // at first One is halfway between the words and where the white over the bottom begins
    cam.setViewOffset(l, h, -RAIL.dx(p) * (1 - debout) * l, -dy * h, l, h); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); toit.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)
    const r = Math.min(1, d / 40000); const loin = a => d * Math.sin(el) / Math.sin(el - a * rad) * Math.cos(a * rad); uni.uVoile.value.set(loin(2), loin(mel(9, Math.min(10.5, Math.atan((.5 + dy - mel(...sous, clamp((p - .54) / .12))) * 2 * Math.tan(12 * rad)) / rad), r)))      // white from under the words up
    // the cells in sight: those between the four corners of the picture, on the floor
    const I = [1e9, -1e9, 1e9, -1e9]; for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { coin.set(a, b, .5).applyMatrix4(cam.projectionMatrixInverse).applyMatrix4(cam.matrixWorld).sub(cam.position).normalize(); const t = Math.min(d * 1.7, coin.z < -.01 ? -cam.position.z / coin.z : 1e9), X = (cam.position.x + coin.x * t) / pas, Y = (cam.position.y + coin.y * t) / pas; I[0] = Math.min(I[0], X); I[1] = Math.max(I[1], X); I[2] = Math.min(I[2], Y); I[3] = Math.max(I[3], Y) }
    const heros = HAUT_ROBOT / hv * h > HEROS, px = h / 2 / Math.tan(12 * rad) * HAUT_ROBOT, marge = pas * .75, e = toit.elements
    const cle = [p, l, h, dy, ...sous].join(), memes = x === x2 && cle === faite; faite = x === x2 ? cle : ''      // the page is still: the same cells as in the picture before, only time goes on
    if (!memes) { for (const o of foule.children) o.n = 0; vus = 0 }
    if (!memes) for (let j = Math.floor(I[2]) - 1; j <= I[3] + 1; j++) for (let i = Math.floor(I[0]) - 1; i <= I[1] + 1; i++) {
      const X = i * pas, Y = j * pas, w = e[3] * X + e[7] * Y + e[15], a = (e[0] * X + e[4] * Y + e[12]) / w, b = (e[1] * X + e[5] * Y + e[13]) / w, m = marge * px / HAUT_ROBOT / w * 2; if (w < 100 || Math.abs(a) > 1 + m / l || b > 1 + m / h || b < -1 - (m + 2 * px / w) / h || w > uni.uVoile.value.y) continue
      const c = cellule(i, j), g = cr && adouci(clamp((cr * 1.5 - .42 * Math.min(1, Math.hypot(i, j) / 11) - .08 * c.r) / 1)), [ox, oy] = centres[c.g], n = PIECES[c.g].n, x = X - ox, y = Y - oy, soi = heros && !i && !j; if (vus >= MAX) break
      const z = !i && j === -1 ? adouci(clamp(.52 + (p - ARRET) / .14)) : i || j ? adouci(clamp((RAIL.leve(p) - .72 * Math.hypot(i, j) + .5 * (1 - c.r)) / 1.3)) : 1; if (z <= 0) continue
      vus++; if (g < 1) met(carres, x, y, g, z, X, Y, 0)
      const fin = px / w > FINS[0] ? 0 : px / w > (p > .85 ? 85 : FINS[1]) ? 1 : 2, objet = lots[(fin < 2 ? 'objet_' : 'loin_') + n]
      if (!soi) { met(ombres, x, y, g, z, c.g, c.o, c.s); met(lots['robot' + fin].o, x, y, g, z, c.g, c.o, c.s); if (objet) met(objet.o, x, y, g, z, c.g, c.o, c.s) }
      if (g > .002) { met(sols, x, y, g, 1, c.g, 0, 1); met(lots['salle_' + n].o, x, y, g, 1, c.g, c.o, c.s) }
    }
    carres.material.uniforms.uCote.value = pas - 90; uni.uTemps.value = temps
    if (!memes) for (const o of foule.children) { o.visible = o.n > 0; o.geometry.instanceCount = o.n; for (const k of ['aOu', 'aGe']) { const A = o.geometry.attributes[k]; A.clearUpdateRanges(); A.addUpdateRange(0, o.n * A.itemSize); A.needsUpdate = true } }
    // the robot in the middle
    cache(); monde.visible = heros; eclaire(-centres[0][0], 1)
    if (heros) {
      const f = allure(temps / cellule(0, 0).s) * (F - 1), a = Math.min(F - 2, Math.floor(f)), w = f - a, A = moi.q[a], B = moi.q[a + 1], Q = {}; ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'].forEach((j, i) => { Q[j] = mel(A[i], B[i], w) })
      place(Q, -centres[0][0], -centres[0][1], 0); const o = CHOSES[0], t = (k, i) => mel(tab[(k * 10 + 8) * 12 + i], tab[((k + 1) * 10 + 8) * 12 + i], w); o.visible = true; o.matrix.set(...Array.from({ length: 12 }, (_, i) => t(a, i)), 0, 0, 0, 1); o.matrix.elements[12] -= centres[0][0]; o.matrix.elements[13] -= centres[0][1]; o.matrixWorldNeedsUpdate = true
      // the shadows cost three drawings of the robot: one on the floor and its own at each picture, or on a phone a single one of the three, in turn
      const trois = petit && api.joue && !doux && !frais, neuves = contact.voir(-centres[0][0], -centres[0][1], .62, .2, sombre, !trois || !(tour = (tour + 1) % 3), true, !api.joue || doux || frais, 'foule'); rendu.shadowMap.needsUpdate = !trois || neuves || tour === 2; frais = false
    } else { contact.cache(); frais = true }
    const avant = petit && heros && hv > h ? niveau3(1) : -1      // under one pixel of difference, as in the film
    foule.visible = true; rendu.setViewport(0, 0, l / pr, h / pr); rendu.setScissor(0, 0, l / pr, h / pr); rendu.setScissorTest(true); rendu.render(scene, cam); if (avant >= 0) niveau3(avant); foule.visible = false; monde.visible = true; CHOSES[0].visible = false
    x.clearRect(0, 0, l, h); x.drawImage(toile, 0, toile.height - h, l, h, 0, 0, l, h); rendu.setScissorTest(false); rendu.setViewport(0, 0, toile.width / pr, toile.height / pr)
  }

  /* ---------- in the page ---------- */
  const ou = () => { const r = boite.getBoundingClientRect(), e = Hc || innerHeight, a = AVANCE * e; return clamp((a - r.top) / Math.max(1, r.height - e + a)) }
  function parle() { dits.forEach((e, i) => { const [a, b] = [[-1, .16], [.26, .585], [.68, 2]][i], o = clamp((p - a) / .06) * clamp((b - p) / .06); if (e.o !== o) { e.o = o; e.style.opacity = o; e.style.visibility = o ? 'visible' : 'hidden'; e.style.transform = `translate3d(0,${((p < (a + b) / 2 ? 1 : -1) * (1 - o) * 26).toFixed(1)}px,0)` } }) }
  // the training of One as a whole: the gestures, in millions, and the years go up together from the moment the crowd is there, and stop at their figures. Then the rooms, which slow down before 100 000
  const MONTE = 2.8, monte = t => 1 - (1 - clamp(t / MONTE)) ** 3, COMPTE = [[], [t => 250 * monte(t), t => 80 * monte(t)], [t => 99999 * (1 - Math.exp(-t / 7))]]
  function compteur(dt) { if (!doux) COMPTE.forEach((l, i) => { if (!l.length) return; duree[i] = dits[i].o ? duree[i] + dt : 0; l.forEach((f, k) => { const n = ecrit.format(Math.round(f(duree[i]))), e = nb[i][k]; if (e.textContent !== n) e.textContent = n }) }) }
  const montre = () => { const r = boite.getBoundingClientRect(); if (api && r.top < innerHeight && r.bottom > 0) { api.joue = true; reveil() } }      // without motion: one picture each time the page moves
  const loin = () => { const c = document.documentElement.classList; c.toggle('loin', api.joue && p > .25 && p < .65); c.toggle('large', api.joue && p > .1 && p < .8); c.toggle('foule', api.joue && !doux) }      // the menu goes away while the crowd is at its widest, the badge as soon as the camera goes back, until the picture becomes a card
  function borde() { const c = adouci(clamp((p - .8) / .17)); if (c !== carte) { ecran.parentElement.style.setProperty('--c', (carte = c).toFixed(4)); ecran.parentElement.classList.toggle('carte', c > 5e-5) } }      // at the end the picture is a card like those of the next section
  let neuf = true, large = 0, api = null; const relit = () => { neuf = false; large = toile.width; mesure() }; new ResizeObserver(() => { relit(); if (doux) montre(); reveil() }).observe(ecran); document.fonts?.ready.then(() => { neuf = true })      // the sizes are read again only when they change, and before the crowd is in sight
  ecrit.format(1); { const y = document.createElement('canvas').getContext('2d'); for (const q of [.45, 1]) await amorce(() => dessine(q, y, 16, 9)) }      // the first number and the first crowds take longer: ahead too
  // a machine that cannot keep up gets fewer pixels, step by step, and with them lighter copies. If the fewest change nothing, the rhythm is the browser's own: they come back. The same as ajuste in one.js, which rests while the film is out of sight
  function allege() {
    const t = performance.now(), dt = (t - vu) / 1000; vu = t; if (dt < .003 || dt > .2) return
    lent += (dt - lent) * .08; if (plein < 0 || lent < .021) { nLents = 0; return } if (++nLents < 14) return
    if (dens > 1.25) { plein ||= lent; dens = Math.max(1.25, dens - .375) } else if (lent > .93 * plein) { plein = -1; dens = 2 } else return
    nLents = 0; lent = .014; neuf = true
  }
  api = { joue: false, get dens() { return dens },  dessine, get vus() { return vus }, set temps(t) { temps = t }, lots, cam,
    avance(dt) { allege(); but = ou(); p = p < 0 || doux ? but : p + (but - p) * (1 - Math.exp((petit ? -18 : -9) * dt)); if (Math.abs(p - but) < 1e-4) p = but; if (!doux) temps += dt; if (neuf || toile.width !== large) relit(); parle(); compteur(dt); borde(); loin(); dessine(p); boite.classList.add('vit'); if (doux) api.joue = false } }
  new IntersectionObserver(l => { api.joue = l.at(-1).isIntersecting; if (api.joue) reveil(); else { loin(); p = -1; frais = true } }).observe(boite); if (doux) addEventListener('scroll', montre, { passive: true })      // p = -1: whoever jumps back here finds it where the page is, it does not play all the way back
  return api
}
