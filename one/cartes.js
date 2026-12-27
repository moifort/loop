// The cards. Under the mouse, each plays its own scene, live: the robot of the film, put in a room of source/cartes.
// Everything is a pure function of u: 0 is the still picture (source/cartes/images.mjs draws it from here), 1 the end. The mouse starts the scene, which plays once. Before 0, down to -1, is what came before the picture; the cards of the gallery start from there (de).
// Robot frame, in mm: One stands at 0, x forward, y away from the visitor, z up.
const rad = Math.PI / 180, TAU = 2 * Math.PI, S = (u, k = 1) => Math.sin(TAU * k * u), O = (u, k = 1) => (1 - Math.cos(TAU * k * u)) / 2      // O: there and back, 0 at both ends
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u) }, adouci = u => u * u * u * (u * (u * 6 - 15) + 10), mel = (a, b, u) => a + (b - a) * u, fr = x => x - Math.floor(x)
const par = (a, b, c) => u => b + (c - a) / 2 * u + ((a + c) / 2 - b) * u * u      // from a to c, through b on the picture. b keeps to the middle half, or it would turn back
const P = [700, 760], G = [1424, 760], F = [2136, 1140], OR = '#ff5a14'      // P, G: a small card, a wide one. F: a card of the gallery, with its words on the left
const autour = (r, a, z) => [-261 + r * Math.cos(a * rad), r * Math.sin(a * rad), z]      // on an arc around the axis of J2, a in degrees

/* geste: main, where the hand is, f, how far it points down (degrees), j7, how open the fingers are. outil: what it holds, along the hand or along dir, its flat side towards face, rolled by a.
   vue: what the camera looks at, from where, and the height of the picture in mm. plus: what else is there, and how it moves. va: how far One has rolled, tours: how many turns its wheels make on the spot, each way. film: taken from the film, t0 seconds in, dt more at the end. plie: One stays folded. s: how long the scene takes, in seconds, 3 if it is not said. de: where it starts. vue.dx: how far to the right of the middle, in widths of the picture */
export const CARTES = {
  jouets: { s: 3, decor: 'jouets', outil: '@0', plie: true, geste: range, vue: { c: [115, -150, 292], az: -80, el: 24, h: 1190, dx: 0.07 }, t: F },
  chaussures: { de: -1, film: { salle: 1, objet: 1, t0: 11.3, dt: .8 }, vue: { c: [420, 200, 760], az: -80, el: 7, h: 1900, dx: 0.1 }, t: F },
  toilettes: { de: -1, decor: 'wc', outil: 'brosse', geste: u => ({ main: [560 - 44 * O(u), 6 + 32 * S(u), 655 + 10 * O(u, .5)], f: 62, j7: 20 }), vue: { c: [290, 0, 690], az: -70, el: 14, h: 1560, dx: 0.13 }, t: F },
  vitres: { de: -1, decor: 'vitre', outil: 'raclette', face: [0, 1, 0], geste: u => ({ main: [330, 398, LAME(u)], f: -22, j7: 20 }), plus: essuie, vue: { c: [190, 200, 1330], az: -98, el: 4, h: 1500, dx: 0.13 }, t: F },
  miroirs: { de: -1, decor: 'miroir', outil: 'chiffon', dir: [0, 1, 0], geste: u => ({ main: [420 + 108 * Math.cos(3.7296 - 4 * u), 485, 1560 + 108 * Math.sin(3.7296 - 4 * u)], f: 0, j7: 10 }), vue: { c: [190, 200, 1240], az: -104, el: 6, h: 1640, dx: 0.13 }, t: F, miroir: { y: 519, x: 420, z: 1560, r: 429 } },
  tables: { de: -1, decor: 'table', outil: 'chiffon', dir: [0, 0, -1], geste: u => ({ main: autour(955.3 - 14 * (BALAI(u) / 11) ** 2, -5.41 + BALAI(u), 766), f: 60, j7: 10 }), plus: miettes, vue: { c: [450, 0, 790], az: -76, el: 17, h: 1660, dx: 0.13 }, t: F },
  evier: { de: -1, decor: 'evier', outil: 'eponge', geste: u => ({ main: [690 + 40 * S(u), -30 + 70 * O(u), 890 + 5 * S(u, .5)], f: 55, j7: 46 }), vue: { c: [500, 0, 1050], az: -64, el: 24, h: 1120, dx: 0.19 }, t: F },
  lave_vaisselle: { de: -1, decor: 'lave_vaisselle', outil: 'assiette', dir: [0, 0, -1], a: 90, geste: u => { const w = TIERS(u), h = adouci(clamp(w * 1.5)); return { main: [545 + 150 * w, -230 + 200 * adouci(w), 700 + 420 * h], f: 78 - 40 * h, j7: 3 } }, vue: { c: [640, -60, 650], az: -66, el: 17, h: 1700, dx: 0.13 }, t: F },
  linge: { de: -1, decor: 'machines', outil: 'serviette', a: 90, geste: u => { const w = TIERS(u), k = -.1 * Math.sqrt(w * (1 - w)) * w ** .6; return { main: [718 + 70 * w, -192 - 48 * w, 885 + 330 * w], f: 70 - 30 * w, j7: 8, dir: [Math.sin(k), 0, -Math.cos(k)] } }, vue: { c: [780, 0, 660], az: -80, el: 12, h: 1860, dx: 0.14 }, t: F },
  machines: { de: -1, decor: 'lancer', geste: u => ({ main: [613 - 90 * sm(.25, u < 0 ? 1 : .9, Math.abs(u)), 28, 779 + 16 * sm(.25, 1, Math.abs(u))], f: 0, j7: 0 }), plus: bouton, vue: { c: [440, 0, 690], az: -128, el: 14, h: 1640, dx: 0.12 }, t: F },
  placards: { de: -1, decor: 'placard', geste: u => { const a = PORTE(u) - 2.97, e = ECART(u); return { main: [430 + 367 * Math.cos(a * rad) + e * Math.sin(PORTE(u) * rad), 260 + 367 * Math.sin(a * rad) - e * Math.cos(PORTE(u) * rad), 1240], f: 0, j7: 0 } }, plus: ({ parts }) => u => { parts[100][0].rotation.z = (PORTE(u) + 50) * rad }, vue: { c: [470, 100, 960], az: -74, el: 7, h: 1960, dx: 0.13 }, t: F },
  plumeau: { de: -1, decor: 'etagere', outil: 'plumeau', geste: u => { const w = TIERS(u); return { main: [480 + 110 * w, -20 + 34 * S(w), 1592 + 7 * S(w, 2)], f: -4 + 5 * S(w, 2), j7: 18 } }, vue: { c: [520, 0, 1300], az: -78, el: 6, h: 1500, dx: 0.13 }, t: F },
  garde: { de: -1, decor: 'garde', va: par(-300, 0, 330), geste: u => ({ main: autour(781 - 60 * O(u, .5), 34 * S(u, .5), 1420 - 90 * O(u, .5)), f: -12, j7: 26 }), plus: alerte, vue: { c: [-520, 0, 975], az: -72, el: 12, h: 2180, dx: 0.02 }, t: F },
  dimensions: { fixe: { vue: { c: [1050, 0, 900], az: -90, el: 3, h: 2180 } }, q: deplie, outil: '@0', taille: u => 1 - sm(.12, .3, O(u, .5)), vue: { c: [-700, 0, 900], az: -90, el: 3, h: 2180 }, t: G },
  autonomie: { plie: true, charge: true, vue: { c: [58, 0, 330], az: -72, el: 19, h: 1600 }, t: P },
  bras: { outil: '@4', debout: 35, geste: u => ({ main: [700 - 120 * u * u, 0, 1190 + 170 * u], f: 8 - 14 * u, j7: 67 }), vue: { c: [430, 0, 1190], az: -76, el: 8, h: 960 }, t: P },
  roues: { plie: true, tours: 1, vue: { c: [252, -150, 58], az: -58, el: 12, h: 300 }, t: P },
  moteurs: { tours: 1, geste: u => ({ main: [605 + 125 * u, 150 * u, HAUT(u)], f: 24 - 16 * u, j7: 30 + 30 * O(u) }), filtre: /^(moteur_|servo_|mecanisme_)/, teinte: () => true, vue: { c: [120, 0, 690], az: -76, el: 8, h: 1600 }, t: P },
  vision: { geste: u => ({ main: autour(901, 15 * S(u, .25), 1230), f: 16, j7: 30 }), plus: voit, vue: { c: [640, 300, 760], az: -66, el: 15, h: 2050 }, t: G },
  ia: { geste: u => ({ main: [640 + 105 * u, 130 * u, HAUT(u)], f: 18 - 14 * u, j7: 30 }), filtre: /^(calculateur|cable|faisceau_|carte|hub_usb|camera_)/, teinte: b => b.f === 'calculateur' || b.mat === 3, onde: true, lueur: 'calculateur', vue: { c: [60, 0, 660], az: -74, el: 9, h: 1560 }, t: G },
  reparer: { pieces: true, vue: { c: [20, 0, 0], az: -90, el: 60, h: 1500 }, t: G },
}
const TIERS = par(0, .32, 1), HAUT = par(1050, 1330, 1240), LAME = par(1690, 1540, 1290), BALAI = par(11, 5, -11), JAUGE = par(0, .72, 1), IMPULSION = par(-.25, .4, 1.25)      // a third of the way on the picture, the height of a hand that shows itself, the height of the blade, the angle of the cloth, how full the battery, how far the impulse has come
// the cupboard door, in degrees: open, then pushed shut. ECART: how far the hand keeps from it, so that the finger always touches it and no more
const PORTE = u => -50 + 38 * TIERS(u), L_ECART = [[-50, 4.1], [-45.4, 2.4], [-40.5, .7], [-34.7, -1.1], [-28.5, -2.7], [-22.6, .1], [-17.5, 2.7], [-13.8, 4.6], [-12, 5.5]]
const ECART = u => { const a = PORTE(u), i = Math.max(1, L_ECART.findIndex(k => k[0] >= a)), [p, q] = [L_ECART[i - 1], L_ECART[i]]; return mel(p[1], q[1], clamp((a - p[0]) / (q[0] - p[0]))) }

// a toy, taken from the floor and put at the bottom of the basket. One does not move, only its arm: down, the fingers close, up and round, down into the basket, the fingers open, up again. u goes from 0 to 1 here, the time itself
const JOUET = [40, -570, 34], PANIER = [470, -470, 46], CAP = p => Math.atan2(p[1], p[0] + 261) / rad, LOIN = p => Math.hypot(p[0] + 261, p[1])
function range(u) {
  const e = (a, b) => adouci(clamp((u - a) / (b - a))), v = e(.3, .62), cap = mel(CAP(JOUET), CAP(PANIER), v), z = 150 - 116 * e(0, .15) + 206 * e(.21, .42) + (PANIER[2] - 240) * e(.54, .77) + 200 * e(.84, 1)
  return { sol: true, main: autour(mel(LOIN(JOUET), LOIN(PANIER), v), cap, z), j7: 84 - 21 * e(.14, .21) + 21 * e(.77, .85), objet: u < .21 ? JOUET : u > .77 ? PANIER : null, tour: cap - CAP(JOUET) }
}

/* ---------- what moves around One ---------- */
// the pane, wiped from the blade up
function essuie({ T, g, outil }) {
  const y = 535, x0 = 251, x1 = 859, z1 = 2119, a = new T.Color('#e6eff8'), b = new T.Color('#fdfeff'), c = new T.Color()
  const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(new Float32Array(24), 3)); G.setAttribute('color', new T.BufferAttribute(new Float32Array(24), 3)); G.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]); const m = new T.Mesh(G, new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, toneMapped: false })); m.position.y = y - .5; m.frustumCulled = false; g.add(m)
  return u => { const M = outil(u), [l, h] = [-156, 156].map(k => new T.Vector3(150, 0, k).applyMatrix4(M)).sort((p, q) => p.z - q.z), P = m.geometry.attributes.position, C = m.geometry.attributes.color; [[x0, h.z], [x1, h.z], [x1, z1], [x0, z1], [h.x, h.z], [l.x, l.z], [x1, l.z], [x1, h.z]].forEach(([x, z], i) => { P.setXYZ(i, x, 0, z); c.copy(b).lerp(a, (z - 1300) / 820).toArray(C.array, i * 3) }); P.needsUpdate = C.needsUpdate = true }
}
function miettes({ parts }) { return u => { for (let k = 0; k < 8; k++) { const a = -11.59 + 3 * k, e = 1 - sm(-a - 6.6, -a - 5.4, -BALAI(u)); for (const m of parts[100 * (k + 1)]) { m.visible = e > .01; m.scale.setScalar(Math.max(e, .01)) } } } }      // each goes as the edge of the cloth, 6 degrees ahead, comes on it
const cercle = (T, g, e, op, couleur = OR) => { const m = new T.Mesh(new T.RingGeometry(1 - e, 1, 160), new T.MeshBasicMaterial({ color: couleur, transparent: true, opacity: op, depthWrite: false, side: T.DoubleSide, toneMapped: false })); m.layers.set(1); m.renderOrder = 4; g.add(m); return m }
function bouton({ T, g }) {      // the button answers when it is pressed
  const l = [0, 1].map(i => { const m = cercle(T, g, i ? .3 : .07, 0); m.rotation.y = Math.PI / 2; m.position.set(633, 0, 775); return m })
  return u => { const p = clamp((u + .2) / 1.15); l.forEach((m, i) => { m.visible = p > 0 && p < 1; m.scale.setScalar(34 + 92 * p); m.material.opacity = (i ? .16 : .95) * (1 - p) ** 1.4 }) }
}
const ondes = (T, g, n, [r0, r1], place, vite = 1) => { const l = Array.from({ length: n }, (_, i) => [cercle(T, g, .016, 0), cercle(T, g, .045, 0)].map(m => (place(m), [m, i]))).flat(); return u => l.forEach(([m, i], k) => { const p = fr(i / n + u * vite); m.scale.setScalar(r0 + (r1 - r0) * p); m.material.opacity = (k % 2 ? .2 : .95) * (1 - p) ** 1.3 * Math.min(1, p * 9) }) }
// on its rounds: what the LiDAR sweeps on the floor, and the sound that comes from the smoke detector
function alerte({ T, g }) {
  const s = new T.Group(), sol = ondes(T, s, 4, [240, 1750], m => m.position.set(-262, 0, 4), 1.5), arcs = Array.from({ length: 5 }, () => { const m = new T.Mesh(new T.RingGeometry(.972, 1, 60, 1, Math.PI * 1.07, Math.PI * .5), new T.MeshBasicMaterial({ color: OR, transparent: true, depthWrite: false, side: T.DoubleSide, toneMapped: false })); m.layers.set(1); m.renderOrder = 4; m.position.set(930, -60, 1825); m.rotation.x = Math.PI / 2; g.add(m); return m }); g.add(s)
  return (u, h, x) => { s.position.x = x; sol(u); arcs.forEach((m, i) => { const p = fr((i + .35) / 5 + u * 2.5); m.scale.setScalar(95 + 370 * p); m.material.opacity = .95 * (1 - p) ** 1.1 * Math.min(1, p * 9) }) }
}
// what One sees: the living room of the film, as nothing but points, orange when near. A wave goes through them, from the LiDAR outwards
function voit({ T, g, PRES }) {
  const P = [], K = [], Z = [], v = [0, 1, 2].map(() => new T.Vector3()), n = new T.Vector3(), e = new T.Vector3(), o0 = new T.Vector3(40, 0, 1180), or = new T.Color(OR), cl = new T.Color('#ffb48f'), gr = new T.Color('#aeb6c0'), c = new T.Color(); let h = 7; const al = () => (h = (h * 16807) % 2147483647) / 2147483647
  for (const m of PRES[3].l) { const G = m.geometry, p = G.attributes.position, ix = G.index, { start, count } = G.drawRange; for (let i = start; i < start + count; i += 3) { for (let k = 0; k < 3; k++) v[k].fromBufferAttribute(p, ix.getX(i + k)).add(m.position); n.copy(v[1]).sub(v[0]).cross(e.copy(v[2]).sub(v[0])); const A = n.length() / 2; if (A < .01) continue
    let q = A / 1500; q = Math.floor(q) + (al() < q % 1 ? 1 : 0); for (let k = 0; k < q; k++) { let a = al(), b = al(); if (a + b > 1) { a = 1 - a; b = 1 - b } e.copy(v[0]).addScaledVector(v[1], a).addScaledVector(v[2], b).addScaledVector(v[0], -a - b); e.x += 420; e.y += 60; const d = e.distanceTo(o0), u = clamp((d - 700) / 1500), pres = Math.abs(e.z - 118) < 9; P.push(e.x, e.y, e.z); (pres ? c.copy(or) : u < .5 ? c.copy(or).lerp(cl, u * 2) : c.copy(cl).lerp(gr, u * 2 - 1)); K.push(c.r, c.g, c.b); Z.push(pres ? 1.7 : 1) } } }
  const G = new T.BufferGeometry(), un = { front: { value: 0 }, px: { value: 1 } }; G.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); G.setAttribute('color', new T.BufferAttribute(new Float32Array(K), 3)); G.setAttribute('t', new T.BufferAttribute(new Float32Array(Z), 1))
  const m = new T.Points(G, new T.ShaderMaterial({ uniforms: un, vertexColors: true, toneMapped: false, vertexShader: 'uniform float front, px; attribute float t; varying vec3 k; void main() { float o = exp(-pow((distance(position.xy, vec2(-262., 0.)) - front) / 130., 2.)); k = mix(color, vec3(1., .102, .007), .96 * o); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_PointSize = px * t * (1. + .55 * o); }', fragmentShader: 'varying vec3 k; void main() { if (length(gl_PointCoord - .5) > .5) discard; gl_FragColor = linearToOutputTexel(vec4(k, 1.)); }' })); m.layers.set(1); m.frustumCulled = false; g.add(m)
  const sol = ondes(T, g, 3, [240, 1150], m => m.position.set(-262, 0, 4), 1.5), front = par(300, 1500, 3600)
  return (u, h) => { sol(u); un.px.value = 7 * h / 760; un.front.value = front(u) }
}
// folded in its ring, tall on the picture, then folded again: the film's own way of folding
function deplie(u, { repli, droit }) { const w = O(u, .5), r = repli(), a = clamp(w / .4), b = clamp((w - .4) / .6), q = {}; if (a < 1) { const e = adouci(a); for (const j in droit) q[j] = mel(droit[j], r.q(0)[j], e); return q } return r.q(b) }

/* ---------- drawn with the film's own renderer, in a corner of its picture, then copied onto the card ---------- */
export default function cartes(K) {
  const { T, toile, rendu, scene, monde, C, LI, LOTS, nomL, pose, place, bras, contact, PRES, CHOSES, D, PLI, REPOS, REL, POSEE } = K, V3 = T.Vector3, M4 = T.Matrix4
  const cam = new T.PerspectiveCamera(24, 1, 100, 60000); cam.up.set(0, 0, 1); cam.layers.enable(1)
  const J = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7'], LOCG = new V3(-166.7, 0, 18.9), TMP = LI.map(() => new M4()), metal = LOTS[2].material, coul = new T.Color(), v1 = new V3(), v2 = new V3(), m1 = new M4(), m2 = new M4(), un = new V3(1, 1, 1)
  const trou = new T.Mesh(new T.RingGeometry(0, 1, 128), new T.MeshBasicMaterial({ color: 0, opacity: 0, transparent: true, blending: T.NoBlending, side: T.DoubleSide })); trou.rotation.x = Math.PI / 2; trou.visible = false; trou.layers.set(1); trou.renderOrder = 9; monde.add(trou)      // the mirror: a hole in the picture, with the room seen from behind it underneath
  const lus = {}, lit = n => lus[n] ??= K.lire(`cartes/${n}.bin`).then(p => p[n])
  const repli = () => repli.r ??= K.repli(14.4), droit = angles({ main: [520, 0, 1800], f: -8, j7: 63 }), chemin = { droit, repli: () => ({ q: b => { const r = repli(); return Object.fromEntries(J.map((j, i) => [j, r.f[i](r.L * b)])) } }) }

  function angles({ main, f, j7 }) {      // until the fingers are where they are wanted
    const but = new V3(...main), pt = new V3(); let q
    for (let i = 0; i < 7; i++) { const x = but.x + 261, r = Math.hypot(x, but.y); q = { j1: 0, j2: -Math.atan2(but.y, x) / rad, j6: -90, j7, ...bras({ r, z: but.z, f, haut: true, j6: -90 }) }; pose(q, TMP); but.add(v1.set(...main)).sub(pt.copy(LOCG).applyMatrix4(TMP[nomL.paume])) }
    return q
  }
  const auSol = ({ main: [x, y, z], j7 }) => { const r = Math.sqrt((x + 261) ** 2 + y * y - 18.9 ** 2); return { j1: 180, j2: (Math.atan2(y, x + 261) - Math.atan2(18.9, r)) / rad, ...bras({ r, z, f: 75, haut: false, j6: 90 }), j6: 90, j7 } }      // One folded, the hand down to the floor on the visitor's side, as in the film
  const etat = (c, u) => { const g = c.geste?.(u); return { g, q: g ? (g.sol ? auSol(g) : angles(g)) : c.q ? c.q(u, chemin) : c.plie ? PLI : REPOS } }
  function tenu(c, g, main, M) {      // where the thing in the hand is, from the palm
    const pt = v1.copy(LOCG).applyMatrix4(main), e = main.elements
    if (c.outil[0] === '@') { const k = c.taille ? c.taille(g) : 1; if (g.objet) pt.set(...g.objet); M.makeRotationZ(((c.debout || 0) + (g.tour || 0)) * rad); if (g.sol) M.multiply(m2.makeRotationFromQuaternion(POSEE)); return M.scale(new V3(k, k, k)).setPosition(pt) }
    const d = g.dir || c.dir, X = d ? new V3(...d) : new V3(-e[0], -e[1], -e[2]).normalize(), Y = new V3(0, 0, 1).cross(X); if (Y.length() < .3) Y.set(0, 1, 0).addScaledVector(X, -X.y); Y.normalize(); const Z = X.clone().cross(Y)
    if (c.face) { Z.crossVectors(X, new V3(...c.face)).normalize(); Y.crossVectors(Z, X) }
    return M.makeBasis(X, Y, Z).multiply(m2.makeRotationX((c.a || 0) * rad)).setPosition(pt)
  }

  /* ---------- a card: its room, its tool, what moves ---------- */
  async function monte(nom) {
    const c = CARTES[nom]; if (c.pret) return c
    const [salle, outil] = await Promise.all([c.decor && lit(c.decor), c.outil && c.outil[0] !== '@' && lit(c.outil)]); if (c.charge) await K.installe
    if (c.pret) return c
    const g = c.g = new T.Group(), parts = {}, piece = (l, dans) => { for (const { G, piv, d } of l) { const m = new T.Mesh(G, d === 9000 ? new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, toneMapped: false }) : K.matD); m.position.set(...piv); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; dans.add(m); (parts[d] ??= []).push(m) } }
    g.visible = false; monde.add(g); if (salle) piece(salle, g)
    if (c.outil) { const o = c.o = new T.Group(); o.matrixAutoUpdate = false; g.add(o); if (outil) piece(outil, o); else { const k = CHOSES[+c.outil[1]], m = new T.Mesh(k.geometry, k.material); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; o.add(m) } }
    c.bouge = c.plus?.({ T, g, parts, PRES, outil: u => { const e = etat(c, u); return tenu(c, e.g, pose(e.q, TMP)[nomL.paume], new M4()) } })
    if (c.filtre) {      // the pieces that matter, alone: a list of what to draw for each material
      c.teints = C.filter(b => c.filtre.test(b.f) && c.teinte(b)); for (const L of LOTS) L.niv[nom] = [L.niv[0][0], new Int32Array(L.niv[0][1])]
      for (const b of C) if (!c.filtre.test(b.f)) b.lot.niv[nom][1][b.id] = 0
      if (c.onde) { const R = { chassis: .06, s2_1: .25, s3_1: .46, bras: .66, avant_bras: .82, poignet: .93, paume: 1 }, N = { j1: .15, j2: .35, j3: .56, j4: .74, j5: .88, j6: .97 }; for (const b of c.teints) b.loin = b.f === 'calculateur' ? 0 : R[LI[b.l].n] ?? N[LI[b.l].n.split('_')[1]]; c.fil = c.teints.filter((b, i, l) => b.loin === 0 || b.f.startsWith('cables_') && l.findIndex(x => x.loin === b.loin && x.f.startsWith('cables_')) === i).sort((a, b) => a.loin - b.loin) }
    }
    if (c.pieces) c.vol = envol()
    c.pret = true; return c
  }
  function envol() {      // every piece flat on the floor, as on the technical page of Nano (aplat, in nano.js), and in its place on the folded robot
    const PL = D.plat[0], F = D.faisceau, m4 = () => new M4(), SF = m4().makeTranslation(PL.s[0], PL.s[1], F.hi[1] + 3).multiply(m4().makeRotationZ(PL.s[2] ? Math.PI / 2 : 0)).multiply(m4().makeRotationX(-Math.PI / 2)).multiply(m4().makeTranslation(-(F.lo[0] + F.hi[0]) / 2, 0, -(F.lo[2] + F.hi[2]) / 2))
    const A = pose(REPOS, LI.map(m4)), B = pose(PLI, LI.map(m4)), sort = M => { const p = new V3(), q = new T.Quaternion(), s = new V3(); M.decompose(p, q, s); return { p, q, s } }
    const l = C.map((b, i) => { const p = PL.p[i], a = b.fil ? SF.clone().multiply(A[b.l]).multiply(b.loc) : m4().makeTranslation(p[0], p[1], b.e[2] / 2 + .5).multiply(m4().makeRotationZ(p[2] ? Math.PI / 2 : 0)).multiply(m4().copy(b.R).transpose()).multiply(m4().makeTranslation(-b.c.x, -b.c.y, -b.c.z)), z = B[b.l].clone().multiply(b.loc), h = b.c.clone().applyMatrix4(z).z; return { b, a: sort(a), z: sort(z), h } })
    const H = Math.max(...l.map(x => x.h)); l.forEach((x, i) => { x.d = .5 * clamp(x.h / H) * .8 + .1 * ((i * .618) % 1) }); return l      // from the base up
  }
  function assemble(c, u) {      // whole, in pieces on the picture, then whole again
    const v = clamp(1.12 * Math.abs(u)), q = new T.Quaternion(), p = new V3()
    for (const { b, a, z, d } of c.vol) { const e = adouci(clamp((v - d) / .5)); p.lerpVectors(a.p, z.p, e); p.z += 260 * Math.sin(Math.PI * e) * (1 - .5 * e); q.slerpQuaternions(a.q, z.q, e); m1.compose(p, q, un); b.lot.setMatrixAt(b.id, m1); b.M4.copy(m1) }
    const e = adouci(v); return { metal: mel(.2, .92, e), vue: { c: [20, 0, mel(0, 330, e)], az: mel(-90, -78, e), el: mel(60, 24, e), h: mel(1500, 1240, e) } }
  }

  /* ---------- one picture of a card ---------- */
  let l = 0, h = 0, cadre = null      // cadre: the whole picture, in px, and where the part to draw is in it
  function vise(v, envers) {
    const d = v.h / 2 / Math.tan(12 * rad), A = v.az * rad, E = v.el * rad
    const [L, H, x, y] = cadre, o = x - (v.dx || 0) * L; cam.near = Math.max(60, d - 4500); cam.far = d + 9000; cam.position.set(v.c[0] + Math.cos(A) * Math.cos(E) * d, v.c[1] + Math.sin(A) * Math.cos(E) * d, v.c[2] + Math.sin(E) * d); cam.lookAt(...v.c); cam.updateMatrixWorld(); cam.setViewOffset(L, H, envers ? L - l - o : o, y, l, h)
  }
  const colle = (x, L, H) => x.drawImage(toile, 0, toile.height - h, l, h, 0, 0, L, H), feuille = (L, H) => Object.assign(document.createElement('canvas'), { width: L, height: H })
  function dessine(c, u, x, L, H, fin = 1, part = [L, H, 0, 0]) {
    const k = Math.min(fin, toile.width / L, toile.height / H), pr = rendu.getPixelRatio(), x0 = c.film ? K.P.x(c.film.t0) : 0; l = Math.round(L * k); h = Math.round(H * k); cadre = part.map(a => a * k); let vue = c.vue, la = 0
    K.cache(); c.g.visible = true; K.eclaire(x0, 1)
    const tire = (v, envers) => { vise(v, envers); rendu.render(scene, cam) }, tout = () => { contact.voir(x0 + 260, 0, .62, .2, K.sombre, true, true, true); rendu.setViewport(0, 0, l / pr, h / pr); rendu.setScissor(0, 0, l / pr, h / pr); rendu.setScissorTest(true); rendu.shadowMap.needsUpdate = true }
    x.clearRect(0, 0, L, H); x.imageSmoothingQuality = 'high'
    if (c.fixe) {      // the one that does not move, drawn once
      if (c.fixe.im?.width !== L || c.fixe.im.height !== H) { c.o.visible = false; place(PLI, 0); tout(); tire(c.fixe.vue); c.fixe.im = feuille(L, H); colle(c.fixe.im.getContext('2d'), L, H); c.o.visible = true }
      x.drawImage(c.fixe.im, 0, 0)
    }
    if (c.pieces) { const e = assemble(c, u); metal.metalness = e.metal; vue = e.vue }
    else if (c.film) {
      const t = c.film.t0 + c.film.dt * u, q = {}, R = PRES[c.film.salle].g, o = CHOSES[c.film.objet], x = K.P.x(t); for (const j of J) q[j] = K.P[j](t); K.roule(q, x); place(q, x)
      R.visible = o.visible = true; R.position.z = 0; vue = { ...vue, c: [vue.c[0] + x0, vue.c[1], vue.c[2]] }
      o.matrix.copy(LI[nomL.paume].BL).multiply(REL[c.film.objet]); o.matrixWorldNeedsUpdate = true
    } else {
      const e = etat(c, u), q = { ...e.q }, a = la = c.va ? c.va(u) : 0; K.roule(q, a + (c.tours || 0) * TAU * 48 * u, 0); place(q, a)
      if (c.o) { tenu(c, c.taille ? u : e.g, LI[nomL.paume].BL, c.o.matrix); c.o.visible = !c.taille || c.taille(u) > .01; c.o.matrixWorldNeedsUpdate = true }
      if (c.charge) K.chargeur(0, true, 1, JAUGE(u), 1, fr(1.25 * u + .1))
    }
    const front = IMPULSION(u)      // onde: an impulse goes from the computer, 0, to the hand, 1
    c.bouge?.(u, cadre[1], la)
    if (c.filtre) for (const b of c.teints) { const f = c.onde ? Math.exp(-(((b.loin - front) / .1) ** 2)) : 0; b.lot.setColorAt(b.id, coul.set(OR).multiplyScalar((b.mat === 3 ? 1.5 : 2.4) * (1 + f))) }
    tout()
    if (c.miroir) {
      const m = c.miroir; vise(vue); x.beginPath(); for (let i = 0; i < 180; i++) { v1.set(m.x + m.r * Math.cos(i * Math.PI / 90), m.y, m.z + m.r * Math.sin(i * Math.PI / 90)).project(cam); x.lineTo((v1.x + 1) / 2 * L, (1 - v1.y) / 2 * H) } x.closePath()
      tire({ ...vue, c: [vue.c[0], 2 * m.y - vue.c[1], vue.c[2]], az: -vue.az }, true); x.save(); x.clip(); const g = x.createLinearGradient(0, 0, L, H); g.addColorStop(0, '#eef1f4'); g.addColorStop(1, '#dde2e7'); x.fillStyle = g; x.fillRect(0, 0, L, H); x.globalAlpha = .92; x.translate(L, 0); x.scale(-1, 1); colle(x, L, H); x.restore()
      trou.position.set(m.x, m.y, m.z); trou.scale.setScalar(m.r); trou.visible = true
    }
    tire(vue)
    if (c.filtre) {      // the whole robot, pale, then only the pieces that matter
      x.globalAlpha = .2; colle(x, L, H); x.globalAlpha = 1
      const halo = (p, r, f) => { p.project(cam); const X = (p.x + 1) / 2 * L, Y = (1 - p.y) / 2 * H, g = x.createRadialGradient(X, Y, 0, X, Y, H * r); g.addColorStop(0, `rgba(255,90,20,${.45 * f})`); g.addColorStop(.4, `rgba(255,90,20,${.15 * f})`); g.addColorStop(1, 'rgba(255,90,20,0)'); x.fillStyle = g; x.fillRect(0, 0, L, H) }
      if (c.lueur) { const b = c.teints.find(b => b.f === c.lueur); halo(v1.copy(b.c).applyMatrix4(b.M4), .2, .8 + .35 * Math.cos(TAU * u)) }
      if (c.onde && front > 0 && front < 1) { const k = c.fil, i = Math.max(1, k.findIndex(b => b.loin >= front)), a = k[i - 1], b = k[i]; halo(v1.copy(a.c).applyMatrix4(a.M4).lerp(v2.copy(b.c).applyMatrix4(b.M4), (front - a.loin) / (b.loin - a.loin || 1)), .13, 1.5 * Math.min(1, 6 * front, 6 * (1 - front))) }
      contact.cache(); for (const B of LOTS) K.dessine3(B, c.nom); tire(vue); colle(x, L, H); for (const B of LOTS) K.dessine3(B, 0); for (const b of c.teints) b.lot.setColorAt(b.id, coul.set(b.c0))
    } else colle(x, L, H)
    c.g.visible = trou.visible = false; metal.metalness = .92; rendu.setScissorTest(false); rendu.setViewport(0, 0, toile.width / pr, toile.height / pr)
  }
  for (const n in CARTES) CARTES[n].nom = n

  /* ---------- a card plays its scene once and stays at its end: under the mouse (lie, survol), or when the gallery says so (lance). ferme: its picture comes back ---------- */
  let actif = null, arret = false
  const api = { get joue() { return !!actif && !actif.calme && !arret }, CARTES, monte, dessine, feuille, angles, etat, tenu, pose, TMP }
  function mesure(c) {      // the card shows its picture as object-fit: cover does, and only that part is drawn
    const W = c.i.clientWidth, H = c.i.clientHeight, e = Math.max(W / c.t[0], H / c.t[1]), d = Math.min(2, devicePixelRatio, 2400 / W), [px, py] = getComputedStyle(c.photo).objectPosition.split(' ').map(a => parseFloat(a) / 100)
    c.L = Math.round(W * d); c.H = Math.round(H * d); c.part = [c.t[0] * e * d, c.t[1] * e * d, px * (c.t[0] * e - W) * d, py * (c.t[1] * e - H) * d]; if (c.im.width !== c.L || c.im.height !== c.H) { c.im.width = c.L; c.im.height = c.H }
  }
  function finit(c) { for (const e of [c.im, c.photo]) e.style.transition = 'opacity .35s'; c.i.classList.remove('vit'); c.montre = false; if (actif === c) actif = null; setTimeout(() => { if (!c.montre && actif !== c) c.im.width = c.im.height = 0 }, 500) }      // and its memory
  api.lance = async (nom, voulu = () => true) => {
    const c = await monte(nom); if (!voulu()) return
    if (!c.im) { c.im = document.createElement('canvas'); c.x = c.im.getContext('2d'); c.photo.after(c.im) }
    c.temps = 0; c.calme = arret = false; mesure(c); actif = c; K.reveil()
  }
  api.pause = a => { if (arret !== a) { arret = a; K.reveil() } }
  api.ferme = nom => { const c = CARTES[nom]; if (c.montre || actif === c) finit(c) }
  api.lie = (li, nom, survol) => {
    const c = CARTES[nom]; c.photo = li.querySelector('img'); c.i = c.photo.parentNode; let dedans = false; if (!survol) return
    li.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch') { dedans = true; if (actif) finit(actif); api.lance(nom, () => dedans) } })
    li.addEventListener('pointerleave', () => { dedans = false; api.ferme(nom) })
  }
  api.taille = () => { for (const n in CARTES) if (CARTES[n].montre) { const c = CARTES[n]; mesure(c); dessine(c, c.u, c.x, c.L, c.H, 1, c.part) } K.reveil() }
  api.avance = dt => {
    const c = actif, de = c.de || 0; c.u = de + (1 - de) * (c.geste === range ? c.temps : sm(0, 1, c.temps)); dessine(c, c.u, c.x, c.L, c.H, 1, c.part); if (c.temps >= 1) c.calme = true
    c.temps = Math.min(1, c.temps + dt / (c.s || 3))
    if (!c.montre) { c.montre = true; for (const e of [c.im, c.photo]) e.style.transition = ''; c.i.classList.add('vit') }
  }
  return api
}
