// The mecanum wheels, drawn again: the 3D of the seller is too rough, its crumpled faces flash as the robot turns. goBILDA 3213-3606-0002, Ø 96 x 38 mm, ten rollers at 45°,
// at the place and with the lean measured on the 3D of the prototype. Millimetres, robot frame, z up
import * as T from '../vendor/three.js'
const V = (x, y, z) => new T.Vector3(x, y, z), Y = V(0, 1, 0), R = 48, RC = 39.5, L = 24.6, N = 10, PLAT = 17
const debout = (g, p, d) => g.applyQuaternion(new T.Quaternion().setFromUnitVectors(Y, d.clone().normalize())).translate(p.x, p.y, p.z)
const colle = l => T.mergeGeometries(l.map(g => { for (const a of Object.keys(g.attributes)) if (a !== 'position' && a !== 'normal') g.deleteAttribute(a); if (!g.index) g.setIndex([...Array(g.attributes.position.count).keys()]); g.morphAttributes = {}; return g }))
function flasque() { // one side plate, its axis along z: a disc with its bore, four screw holes and five windows
  const s = new T.Shape(); s.absarc(0, 0, 33.5, 0, 2 * Math.PI); const trou = (x, y, r) => { const h = new T.Path(); h.absarc(x, y, r, 0, 2 * Math.PI, true); s.holes.push(h) }; trou(0, 0, 7)
  for (let i = 0; i < 4; i++) trou(11.3 * Math.cos(Math.PI / 4 + i * Math.PI / 2), 11.3 * Math.sin(Math.PI / 4 + i * Math.PI / 2), 2.1); for (let i = 0; i < 5; i++) trou(23 * Math.cos(i * 1.2566 + .3), 23 * Math.sin(i * 1.2566 + .3), 6)
  return new T.ExtrudeGeometry(s, { depth: 1.6, bevelEnabled: true, bevelThickness: .3, bevelSize: .3, bevelSegments: 2, curveSegments: 40 }).translate(0, 0, -1)
}
export function roue(cx, cy, cz, sens, phase) { // sens: which way the rollers lean
  const gomme = [], metal = [], C = V(cx, cy, cz), profil = [V(0, -L, 0), V(2.2, -L, 0)]; for (let i = 0; i <= 26; i++) { const t = -L + 2 * L * i / 26; profil.push(V(R - Math.hypot(RC, t * Math.SQRT1_2) - (i % 26 ? 0 : .7), t, 0)) } profil.push(V(2.2, L, 0), V(0, L, 0))
  for (let i = 0; i < N; i++) { const f = phase + i * 2 * Math.PI / N, er = V(Math.cos(f), 0, Math.sin(f)), et = V(-Math.sin(f), 0, Math.cos(f)), a = Y.clone().addScaledVector(et, sens).normalize(), c = C.clone().addScaledVector(er, RC)
    gomme.push(debout(new T.LatheGeometry(profil.map(p => new T.Vector2(p.x, p.y)), 30), c, a)); metal.push(debout(new T.CylinderGeometry(1.5, 1.5, 2 * L + 5, 14), c, a))
    for (const k of [-1, 1]) { const e = c.clone().addScaledVector(a, k * (L + 1.1)), bord = V(e.x - cx, 0, e.z - cz).normalize(); metal.push(debout(new T.CylinderGeometry(5.2, 5.2, 1.5, 26), e, a), debout(new T.CylinderGeometry(2.6, 2.6, 1.6, 6), e.clone().addScaledVector(a, k * 1.4), a))
      const bas = C.clone().addScaledVector(bord, 31).add(V(0, k * PLAT, 0)), d = e.clone().sub(bas), lg = d.length(), u = d.normalize(), w = V(0, 0, 0).crossVectors(u, Y).normalize(), M = new T.Matrix4().makeBasis(u, w, V(0, 0, 0).crossVectors(u, w)).setPosition(bas.addScaledVector(u, lg / 2)); metal.push(new T.RoundedBoxGeometry(lg + 2, 9, 1.6, 2, .5).applyMatrix4(M)) } }
  for (const k of [-1, 1]) metal.push(flasque().rotateX(k > 0 ? -Math.PI / 2 : Math.PI / 2).translate(cx, cy + k * PLAT, cz))
  for (let i = 0; i < 5; i++) { const f = i * 1.2566 + .93; metal.push(new T.CylinderGeometry(3, 3, 2 * PLAT, 20).translate(cx + 25.5 * Math.cos(f), cy, cz + 25.5 * Math.sin(f))) }
  return { galet: colle(gomme), inox: colle(metal) }
}
// name of the link: centre, lean of the rollers, angle of the first one
export const ROUES = { roue_avant_gauche: [250, 102, 48, -1, -.05], roue_avant_droite: [250, -102, 48, 1, -.05], roue_arriere_gauche: [-250, 102, 48, 1, Math.PI + .05], roue_arriere_droite: [-250, -102, 48, -1, Math.PI + .05] }
