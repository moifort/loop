// the pictures of the cards: the page's own robot, put in the rooms of cartes.bin (decors.py), with nothing behind.
//   node images.mjs cartes.bin[,more.bin] ../../images [name,name]        needs puppeteer-core, Chrome and the page served on port 8766
// main: where the hand is (mm, x ahead of One, y away from the visitor), f: how far it points down (degrees). bas: One is folded. outil: what it holds,
// dir: where the flat side of the thing looks, a: its roll, d: how far out of the hand. vue: see vueFixe in one.js, h: the height of the picture in mm
import p from 'puppeteer-core'; import fs from 'fs'
setTimeout(() => { console.log('timeout'); process.exit(1) }, 100000)
const P = [700, 760], G = [1424, 760]      // a small card, a wide one
// the pane already wiped, from the blade to the right-hand edge, and the band above it
const ESSUYE = `const y = 535, x1 = 859, z1 = 2119, h = [-156, 156].map(k => new T.Vector3(150, 0, k).applyMatrix4(o.matrix)).sort((a, b) => a.z - b.z), F = [[h[0].x, h[0].z], [x1, h[0].z], [x1, z1], [251, z1], [251, h[1].z], [h[1].x, h[1].z]], s = new T.Shape(); F.forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p))
  const G = new T.ExtrudeGeometry(s, { depth: .1, bevelEnabled: false }), P = G.attributes.position, C = new Float32Array(P.count * 3), a = new T.Color('#e6eff8'), b = new T.Color('#fdfeff'), c = new T.Color(); for (let i = 0; i < P.count; i++) { c.copy(b).lerp(a, (P.getY(i) - 1300) / 820).toArray(C, i * 3) } G.setAttribute('color', new T.BufferAttribute(C, 3)); G.rotateX(Math.PI / 2); G.translate(0, y - .5, 0)
  extra.add(new T.Mesh(G, new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, toneMapped: false })))`
// the night round: what the LiDAR sweeps on the floor, and the sound that comes from the smoke detector
const ALERTE = `const plat = (g, op, z) => { const m = new T.Mesh(g, new T.MeshBasicMaterial({ color: '#ff5a14', transparent: true, opacity: op, depthWrite: false, side: T.DoubleSide, toneMapped: false })); m.layers.set(1); m.renderOrder = 4; extra.add(m); return m }
  for (const [r, l, op] of [[430, 5, .95], [430, 22, .22], [760, 4, .6], [760, 18, .13], [1130, 3.5, .34], [1130, 16, .07], [1560, 3, .17]]) plat(new T.RingGeometry(r - l, r + l, 200), op).position.set(-262, 0, 4)
  for (const [r, op] of [[120, .95], [190, .7], [265, .45], [345, .26], [430, .13]]) { const m = plat(new T.RingGeometry(r - 4.5, r + 4.5, 80, 1, Math.PI * 1.07, Math.PI * .5), op); m.position.set(930, -60, 1825); m.rotation.x = Math.PI / 2 }`
// what One sees: the living room of the film, as nothing but points, orange when near. It stands where the camera of the top looks
const POINTS = `const l = N.PRES[3].l, P = [], K = [], S = [], v = [0, 1, 2].map(() => new T.Vector3()), n = new T.Vector3(), e = new T.Vector3(), o0 = new T.Vector3(40, 0, 1180), or = new T.Color('#ff5a14'), cl = new T.Color('#ffb48f'), gr = new T.Color('#aeb6c0'), c = new T.Color(); let g = 7; const al = () => (g = (g * 16807) % 2147483647) / 2147483647
  for (const m of l) { const G = m.geometry, p = G.attributes.position, ix = G.index, { start, count } = G.drawRange; for (let i = start; i < start + count; i += 3) { for (let k = 0; k < 3; k++) v[k].fromBufferAttribute(p, ix.getX(i + k)).add(m.position); n.copy(v[1]).sub(v[0]).cross(e.copy(v[2]).sub(v[0])); const A = n.length() / 2; if (A < .01) continue
    let q = A / 1500; q = Math.floor(q) + (al() < q % 1 ? 1 : 0); for (let k = 0; k < q; k++) { let a = al(), b = al(); if (a + b > 1) { a = 1 - a; b = 1 - b } e.copy(v[0]).addScaledVector(v[1], a).addScaledVector(v[2], b).addScaledVector(v[0], -a - b); e.x += 420; e.y += 60; const d = e.distanceTo(o0), u = Math.min(1, Math.max(0, (d - 700) / 1500)), near = Math.abs(e.z - 118) < 9; P.push(e.x, e.y, e.z); (near ? c.copy(or) : u < .5 ? c.copy(or).lerp(cl, u * 2) : c.copy(cl).lerp(gr, u * 2 - 1)); K.push(c.r, c.g, c.b); S.push(near ? 1.7 : 1) } } }
  const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); G.setAttribute('color', new T.BufferAttribute(new Float32Array(K), 3)); G.setAttribute('t', new T.BufferAttribute(new Float32Array(S), 1))
  const m = new T.Points(G, new T.ShaderMaterial({ vertexColors: true, toneMapped: false, vertexShader: 'attribute float t; varying vec3 k; void main() { k = color; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_PointSize = 4.2 * t; }', fragmentShader: 'varying vec3 k; void main() { if (length(gl_PointCoord - .5) > .5) discard; gl_FragColor = linearToOutputTexel(vec4(k, 1.)); }' })); m.layers.set(1); m.frustumCulled = false; extra.add(m)
  for (const [r, op] of [[420, .9], [640, .45], [900, .2]]) { const m = new T.Mesh(new T.RingGeometry(r - 3.5, r + 3.5, 200), new T.MeshBasicMaterial({ color: '#ff5a14', transparent: true, opacity: op, depthWrite: false, toneMapped: false })); m.layers.set(1); m.renderOrder = 4; m.position.set(-262, 0, 4); extra.add(m) }`
const PLI = { j1: 180, j2: 0, j3: 111.7, j4: -130, j5: -100, j6: -90, j7: 0 }
export const CARTES = {
  toilettes: { decor: 'wc', main: [585, -10, 655], f: 62, j7: 20, outil: 'brosse', vue: { c: [290, 0, 690], az: -70, el: 14, h: 1560 }, t: P },
  vitres: { decor: 'vitre', main: [330, 398, 1690], f: -22, j7: 20, outil: 'raclette', face: [0, 1, 0], plus: ESSUYE, vue: { c: [190, 200, 1330], az: -98, el: 4, h: 1500 }, t: P },
  miroirs: { decor: 'miroir', main: [330, 485, 1500], f: 0, j7: 10, outil: 'chiffon', dir: [0, 1, 0], vue: { c: [190, 200, 1240], az: -104, el: 6, h: 1640 }, t: P, miroir: { y: 519, x: 420, z: 1560, r: 429 } },
  tables: { decor: 'table', main: [690, -90, 766], f: 60, j7: 10, outil: 'chiffon', dir: [0, 0, -1], vue: { c: [450, 0, 790], az: -76, el: 17, h: 1660 }, t: P },
  evier: { decor: 'evier', main: [690, -30, 890], f: 55, j7: 46, outil: 'eponge', vue: { c: [500, 0, 1050], az: -64, el: 24, h: 1080 }, t: P },
  lave_vaisselle: { decor: 'lave_vaisselle', main: [545, -230, 700], f: 78, j7: 3, outil: 'assiette', dir: [0, 0, -1], a: 90, vue: { c: [640, -60, 650], az: -66, el: 17, h: 1560 }, t: G },
  linge: { decor: 'machines', main: [650, -190, 800], f: 70, j7: 8, outil: 'serviette', dir: [0, 0, -1], a: 90, vue: { c: [780, 0, 660], az: -80, el: 12, h: 1560 }, t: G },
  machines: { decor: 'lancer', main: [613, 28, 779], f: 0, j7: 0, vue: { c: [440, 0, 740], az: -128, el: 14, h: 1420 }, t: P },
  placards: { decor: 'placard', main: [651, -33, 1240], f: 0, j7: 0, vue: { c: [470, 100, 960], az: -74, el: 7, h: 1960 }, t: P },
  plumeau: { decor: 'etagere', main: [480, -20, 1592], f: -4, j7: 18, outil: 'plumeau', vue: { c: [520, 0, 1300], az: -78, el: 6, h: 1500 }, t: P },
  dimensions: [{ q: PLI, vue: { c: [1050, 0, 900], az: -90, el: 3, h: 2180 }, t: G, mires: [[-325, 0, 0], [325, 0, 0], [0, 0, 0], [0, 0, 771]] }, { main: [520, 0, 1800], f: -8, j7: 63, outil: '@0', vue: { c: [-700, 0, 900], az: -90, el: 3, h: 2180 }, t: G, mires: [[0, 0, 0], [0, 0, 1288], [520, 0, 1800]] }],
  autonomie: { q: PLI, charge: true, vue: { c: [818, 0, 330], az: -72, el: 19, h: 1600 }, t: P },
  bras: { main: [700, 0, 1190], f: 8, j7: 67, outil: '@4', debout: 35, vue: { c: [430, 0, 1190], az: -76, el: 8, h: 960 }, t: P },
  roues: { q: PLI, vue: { c: [252, -150, 58], az: -58, el: 12, h: 300 }, t: P },
  moteurs: { main: [600, 0, 1330], f: 20, j7: 30, filtre: '^(moteur_|servo_|mecanisme_)', teinte: true, vue: { c: [120, 0, 690], az: -76, el: 8, h: 1600 }, t: P },
  vision: { main: [640, 0, 1230], f: 16, j7: 30, plus: POINTS, vue: { c: [640, 300, 760], az: -66, el: 15, h: 2050 }, t: G },
  ia: { main: [640, 0, 1330], f: 12, j7: 30, filtre: '^(calculateur|cable|faisceau_|carte|hub_usb|camera_)', vue: { c: [60, 0, 660], az: -74, el: 9, h: 1560 }, t: G, lueur: 'calculateur' },
  reparer: { plat: true, vue: { c: [20, 0, 0], az: -90, el: 60, h: 1500 }, t: G },
  garde: { decor: 'garde', main: [520, 0, 1420], f: -12, j7: 26, plus: ALERTE, vue: { c: [-520, 0, 975], az: -72, el: 12, h: 2180 }, t: [2160, 840] },
}
if (import.meta.filename === process.argv[1]) {
  const [, , bins, dst, seul] = process.argv, noms = seul ? seul.split(',') : Object.keys(CARTES)
  const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage(); g.on('pageerror', e => console.log('!', e.message)); g.on('console', m => m.type() !== 'warn' && console.log('>', m.text().slice(0, 600)))
  await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE&&ONE.borne.children.length>8', { timeout: 25000 })
  await g.evaluate(studio, bins.split(',').map(f => fs.readFileSync(f).toString('base64')))
  for (const n of noms) {
    const c = CARTES[n], [l, h] = (c[0] || c).t; await g.setViewport({ width: l / 2, height: h / 2, deviceScaleFactor: 4 }); await new Promise(r => setTimeout(r, 250))
    const { u, note } = await g.evaluate(c => STUDIO(c), c), o = Buffer.from(u.split(',')[1], 'base64'); fs.writeFileSync(`${dst}/${n}.webp`, o); console.log(n, o.length >> 10, 'KB', note)
  }
  await b.close(); process.exit(0)
}
async function studio(b64) {
  const T = await import(new URL('vendor/three.js', location.href)), N = ONE, monde = N.lettres.parent, matD = N.PRES[0].l[0].material, lin = new Float32Array(256).map((_, i) => new T.Color().setRGB(i / 255, 0, 0, T.SRGBColorSpace).r), PIECES = {}
  for (const s of b64) {
    const a = Uint8Array.from(atob(s), c => c.charCodeAt(0)), o = await new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); let q = 4 + new DataView(o).getUint32(0, true); const lit = (C, n) => { const x = new C(o, q, n); q += x.byteLength; return x }
    for (const h of JSON.parse(new TextDecoder().decode(new Uint8Array(o, 4, q - 4)))) {
      const v = lit(Int16Array, h.nv * 4), n = lit(Int8Array, h.nv * 4), c = lit(Uint8Array, h.nv * 4), ix = lit(Uint16Array, h.ni); q += -q & 3
      const xyz = new Float32Array(h.nv * 3), col = new Float32Array(h.nv * 3), lum = new Uint8Array(h.nv * 2); for (let i = 0; i < h.nv; i++) { for (let k = 0; k < 3; k++) { xyz[i * 3 + k] = v[i * 4 + k] * h.e; col[i * 3 + k] = lin[c[i * 4 + k]] } lum[i * 2] = 255; lum[i * 2 + 1] = c[i * 4 + 3] }
      const A = { position: new T.BufferAttribute(xyz, 3), normal: new T.BufferAttribute(n, 4, true), color: new T.BufferAttribute(col, 3), lum: new T.BufferAttribute(lum, 2, true) }, I = new T.BufferAttribute(ix, 1), g = PIECES[h.n] = new T.Group(); g.visible = false; monde.add(g)
      for (const [x, y, z, d, i0, nb] of h.p) { const G = new T.BufferGeometry(); for (const k in A) G.setAttribute(k, A[k]); G.setIndex(I); G.setDrawRange(i0, nb); const m = new T.Mesh(G, d === 9000 ? new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, toneMapped: false }) : matD); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; g.add(m) }
    }
  }
  for (const x of N.PRES) x.g.removeFromParent(); for (const o of N.CHOSES) o.removeFromParent()
  const J = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'], L = new T.Vector3(-166.7, 0, 18.9), extra = new T.Group(); monde.add(extra); window.PIECES = PIECES; N.P.x = () => 0
  const trou = new T.Mesh(new T.RingGeometry(0, 1, 128), new T.MeshBasicMaterial({ color: 0, opacity: 0, transparent: true, blending: T.NoBlending, side: T.DoubleSide })); trou.rotation.x = Math.PI / 2; trou.visible = false; trou.layers.set(1); trou.renderOrder = 9; monde.add(trou)
  const pose = q => { for (const j of J) N.P[j] = () => q[j] }, paume = () => N.LI[N.nomL.paume].BL, tire = (W, H) => { const o = Object.assign(document.createElement('canvas'), { width: W, height: H }), x = o.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(document.querySelector('#nano'), 0, 0, W, H); return o }
  const D = await (await fetch('robot.json')).json(), LOC = N.C.map(b => b.loc.clone()), LOT0 = N.C.map(b => b.c0), coul = new T.Color(), metal = N.C.find(b => b.mat === 2).lot.material; let tour = 0
  const image = c => { const t = N.FIN - .001 * (tour++ % 900); if (c.charge) { N.va(t); N.vaS(1) } else { if (N.s) N.vaS(0); N.va(t) } }      // never the same second twice: one.js remembers how it folds from there
  window.STUDIO = c => {
    if (!Array.isArray(c)) return une(c, true)
    const f = Object.assign(document.createElement('canvas'), { width: c[0].t[0], height: c[0].t[1] }), n = []; for (const k of c) { const r = une(k); f.getContext('2d').drawImage(r.im, 0, 0); n.push(r.note) }
    return { u: f.toDataURL('image/webp', .86), note: n.join(' | ') }
  }
  function une(c, seule) {
    const [W, H] = c.t, voulu = new T.Vector3(...(c.main || [0, 0, 0])), but = voulu.clone(); let q, o
    extra.clear(); for (const k in PIECES) PIECES[k].visible = k === c.decor; trou.visible = false; N.vueFixe = c.vue
    N.C.forEach((b, i) => { b.loc.copy(LOC[i]); b.lot.setColorAt(b.id, coul.set(LOT0[i])) })
    if (c.q || c.plat) { pose(q = c.q || { j1: 0, j2: 0, j3: 60, j4: -120, j5: 0, j6: 0, j7: 26 }); image(c) }
    else for (let i = 0; i < 8; i++) {      // until the fingers are where they are wanted
      const x = but.x + 261, r = Math.hypot(x, but.y); q = { j1: c.bas ? 180 : 0, j2: (c.bas ? 1 : -1) * Math.atan2(but.y, x) * 180 / Math.PI, j6: c.j6 ?? (c.bas ? 90 : -90), j7: c.j7, ...N.bras({ r, z: but.z, f: c.f, haut: !c.bas, j6: c.j6 ?? -90 }) }
      pose(q); image(c); but.add(voulu).sub(L.clone().applyMatrix4(paume()))
    }
    metal.metalness = c.plat ? .2 : .92
    if (c.plat) {      // every piece flat on the floor, as on the technical page of Nano (aplat, in nano.js)
      const PL = D.plat[0], F = D.faisceau, m4 = () => new T.Matrix4(), SF = m4().makeTranslation(PL.s[0], PL.s[1], F.hi[1] + 3).multiply(m4().makeRotationZ(PL.s[2] ? Math.PI / 2 : 0)).multiply(m4().makeRotationX(-Math.PI / 2)).multiply(m4().makeTranslation(-(F.lo[0] + F.hi[0]) / 2, 0, -(F.lo[2] + F.hi[2]) / 2))
      N.C.forEach((b, i) => { const p = PL.p[i], B = N.LI[b.l].BL, K = b.fil ? SF.clone().multiply(B).multiply(LOC[i]) : m4().makeTranslation(p[0], p[1], b.e[2] / 2 + .5).multiply(m4().makeRotationZ(p[2] ? Math.PI / 2 : 0)).multiply(m4().copy(b.R).transpose()).multiply(m4().makeTranslation(-b.c.x, -b.c.y, -b.c.z)); b.loc.copy(B.clone().invert().multiply(K)) })
    }
    const pt = L.clone().applyMatrix4(paume()), e = paume().elements, main = new T.Vector3(-e[0], -e[1], -e[2]).normalize()
    if (c.outil?.[0] === '@') { const k = N.CHOSES[+c.outil[1]]; o = new T.Mesh(k.geometry, k.material); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.position.copy(pt); o.rotation.z = (c.debout || 0) * Math.PI / 180; extra.add(o) } else
    if (c.outil) {
      const X = c.dir ? new T.Vector3(...c.dir) : main, Y = new T.Vector3(0, 0, 1).cross(X); if (Y.length() < .1) Y.set(0, 1, 0); Y.normalize(); const Z = X.clone().cross(Y); if (c.face) { Z.crossVectors(X, new T.Vector3(...c.face)).normalize(); Y.crossVectors(Z, X) } const M = new T.Matrix4().makeBasis(X, Y, Z).multiply(new T.Matrix4().makeRotationX((c.a || 0) * Math.PI / 180)).setPosition(pt.clone().addScaledVector(X, c.d || 0))
      o = PIECES[c.outil]; o.visible = true; o.matrixAutoUpdate = false; o.matrix.copy(M); o.matrixWorldNeedsUpdate = true
    }
    c.plus && new Function('T', 'extra', 'N', 'o', c.plus)(T, extra, N, o)
    let sous = null
    if (c.miroir) { const m = c.miroir; trou.position.set(m.x, m.y, m.z); trou.scale.setScalar(m.r); const v = c.vue; N.vueFixe = { ...v, c: [v.c[0], 2 * m.y - v.c[1], v.c[2]], az: -v.az }; image(c); sous = tire(W, H); N.vueFixe = v; trou.visible = true }
    image(c); let im = tire(W, H)
    if (c.filtre) {      // the whole robot, pale, then only the pieces that matter, brighter than they are: the shade baked into them is the one of the closed robot
      const re = new RegExp(c.filtre), f = Object.assign(document.createElement('canvas'), { width: W, height: H }), x = f.getContext('2d'), p = new T.Vector3(); x.globalAlpha = .2; x.drawImage(im, 0, 0); x.globalAlpha = 1
      N.C.forEach((b, i) => { if (!re.test(b.f)) b.loc.makeScale(0, 0, 0); else if (c.teinte || b.f === c.lueur || b.mat === 3) b.lot.setColorAt(b.id, coul.set('#ff5a14').multiplyScalar(b.mat === 3 ? 1.5 : 2.4)) }); image(c); const vif = tire(W, H)
      if (c.lueur) { const i = N.C.findIndex(b => b.f === c.lueur); p.copy(N.C[i].c).applyMatrix4(N.C[i].M4).project(N.cam); const X = (p.x + 1) / 2 * W, Y = (1 - p.y) / 2 * H, g = x.createRadialGradient(X, Y, 0, X, Y, H * .2); g.addColorStop(0, 'rgba(255,90,20,.5)'); g.addColorStop(.4, 'rgba(255,90,20,.16)'); g.addColorStop(1, 'rgba(255,90,20,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H) }
      x.drawImage(vif, 0, 0); im = f
    }
    if (sous) {      // the mirror: the same room seen from behind it, turned over, under the hole left by its disc
      const f = document.createElement('canvas'), x = f.getContext('2d'), m = c.miroir, v = new T.Vector3(); f.width = W; f.height = H; x.beginPath(); for (let i = 0; i < 180; i++) { v.set(m.x + m.r * Math.cos(i * Math.PI / 90), m.y, m.z + m.r * Math.sin(i * Math.PI / 90)).project(N.cam); x.lineTo((v.x + 1) / 2 * W, (1 - v.y) / 2 * H) } x.closePath(); x.save(); x.clip()
      const g = x.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#eef1f4'); g.addColorStop(1, '#dde2e7'); x.fillStyle = g; x.fillRect(0, 0, W, H); x.globalAlpha = .92; x.translate(W, 0); x.scale(-1, 1); x.drawImage(sous, 0, 0); x.restore(); x.drawImage(im, 0, 0); return { u: f.toDataURL('image/webp', .86), note: note() }
    }
    return seule ? { u: im.toDataURL('image/webp', .86), note: note() } : { im, note: note() }
    function note() { return JSON.stringify(Object.fromEntries(J.map(j => [j, Math.round(q[j])]))) + (c.main ? ' ' + pt.toArray().map(Math.round) + ' ecart ' + pt.distanceTo(voulu).toFixed(1) : '') + (c.mires || []).map(m => { const v = new T.Vector3(...m).project(N.cam); return ` ${m}=${Math.round((v.x + 1) / 2 * W)},${Math.round((1 - v.y) / 2 * H)}` }).join('') }
  }
}
