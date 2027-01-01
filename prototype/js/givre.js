// The frosted shell. A frosted wall spreads what is behind it: a part that touches it stays readable, a part far behind is only a stain. Two things are laid one over the other:
// what each point of the shell receives from the inside, worked out once at the start from all around and kept on the shell itself, and the picture of the inside, blurred by its distance to the wall.
import * as T from '../vendor/three.js'
export const NG = 32, GD = [] // the directions the inside is looked at from
for (let i = 0; i < NG; i++) { const z = 1 - 2 * (i + .5) / NG, r = Math.sqrt(1 - z * z), t = i * 2.39996 + .3, d = new T.Vector3(r * Math.cos(t), r * Math.sin(t), z), x = new T.Vector3().crossVectors(Math.abs(d.z) > .98 ? new T.Vector3(1, 0, 0) : new T.Vector3(0, 0, 1), d).normalize(); GD.push({ d, x, y: new T.Vector3().crossVectors(d, x) }) }

export function affine(g, L) { // the same skin in smaller triangles, no side over L: each corner keeps the colour it receives
  const P = Array.from(g.attributes.position.array), q = g.attributes.normal, N = []; for (let i = 0; i < q.count; i++) N.push(q.getX(i), q.getY(i), q.getZ(i)); let I = g.index.array; const L2 = L * L
  const long = (a, b) => (P[a * 3] - P[b * 3]) ** 2 + (P[a * 3 + 1] - P[b * 3 + 1]) ** 2 + (P[a * 3 + 2] - P[b * 3 + 2]) ** 2 > L2
  for (let tour = 0; tour < 8; tour++) {
    const M = new Map(), J = []; let fait = false
    const mi = (a, b) => { if (!long(a, b)) return -1; fait = true; const k = a < b ? a * 4194304 + b : b * 4194304 + a; let m = M.get(k); if (m === undefined) { m = P.length / 3; M.set(k, m); let x = N[a * 3] + N[b * 3], y = N[a * 3 + 1] + N[b * 3 + 1], z = N[a * 3 + 2] + N[b * 3 + 2]; const l = Math.hypot(x, y, z) || 1; N.push(x / l, y / l, z / l); P.push((P[a * 3] + P[b * 3]) / 2, (P[a * 3 + 1] + P[b * 3 + 1]) / 2, (P[a * 3 + 2] + P[b * 3 + 2]) / 2) } return m }
    for (let i = 0; i < I.length; i += 3) { let a = I[i], b = I[i + 1], c = I[i + 2], x = mi(a, b), y = mi(b, c), z = mi(c, a); const n = (x >= 0) + (y >= 0) + (z >= 0)
      if (!n) { J.push(a, b, c); continue } if (n === 3) { J.push(a, x, z, x, b, y, z, y, c, x, y, z); continue }
      while (n === 1 ? x < 0 : z >= 0) { const t = a; a = b; b = c; c = t; const s = x; x = y; y = z; z = s } // turned until the cut sides come first
      if (n === 1) J.push(a, x, c, x, b, c); else J.push(x, b, y, a, x, y, a, y, c) }
    I = J; if (!fait) break
  }
  const r = new T.BufferGeometry(); r.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); r.setAttribute('normal', new T.BufferAttribute(new Int16Array(N.map(v => Math.round(v * 32767))), 3, true)); r.setIndex(new T.BufferAttribute(new Uint32Array(I), 1)); r.computeBoundingSphere(); r.computeBoundingBox(); return r
}

export class Givre {
  constructor(R, peaux, leger) { // peaux: the meshes of the shell
    this.R = R; this.i = 0; this.T = leger ? 512 : 1024; let n = 0
    for (const o of peaux) { const avant = o.geometry; o.geometry = affine(avant, leger ? 26 : 16); o.raycast = function (r, h) { const g = this.geometry; this.geometry = avant; T.Mesh.prototype.raycast.call(this, r, h); this.geometry = g } // the finger feels the light one
      const c = o.geometry.attributes.position.count; o.geometry.setAttribute('aPoint', new T.BufferAttribute(Float32Array.from({ length: c }, (_, i) => n + i), 1)); n += c }
    const w = this.w = 512, h = this.h = Math.ceil(n / w), P = new Float32Array(w * h * 4), N = new Float32Array(w * h * 4), p = new T.Vector3(), q = new T.Vector3(); let k = 0
    for (const o of peaux) { const M = o.material.userData.M1.value, a = o.geometry.attributes; for (let i = 0; i < a.position.count; i++, k += 4) { p.fromBufferAttribute(a.position, i).applyMatrix4(M).toArray(P, k); q.fromBufferAttribute(a.normal, i).transformDirection(M).toArray(N, k) } }
    const tx = d => { const t = new T.DataTexture(d, w, h, T.RGBAFormat, T.FloatType); t.needsUpdate = true; return t }; this.points = n
    this.vue = new T.WebGLRenderTarget(this.T, this.T, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter }); this.somme = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthBuffer: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); R.setRenderTarget(this.somme); const c = R.getClearColor(new T.Color()), al = R.getClearAlpha(); R.setClearColor(0, 0); R.clear(); R.setClearColor(c, al)
    this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 2); this.cam.matrixAutoUpdate = this.cam.matrixWorldAutoUpdate = false
    this.m = new T.ShaderMaterial({ depthTest: false, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, uniforms: { P: { value: tx(P) }, N: { value: tx(N) }, V: { value: this.vue.texture }, D: { value: null }, X: { value: null }, Y: { value: null }, c: { value: null }, r: { value: 1 }, px: { value: 1 } },
      vertexShader: 'void main() { gl_Position = vec4( position.xy, 0., 1. ); }', fragmentShader: `uniform sampler2D P, N, V; uniform vec3 D, X, Y, c; uniform float r, px;
      void main() { ivec2 i = ivec2( gl_FragCoord.xy ); vec3 p = ( texelFetch( P, i, 0 ).xyz - c ) / r; float k = dot( texelFetch( N, i, 0 ).xyz, D ); if ( k <= 0. ) discard;
        vec2 u = .5 + .5 * vec2( dot( X, p ), dot( Y, p ) ); float z = 1. - dot( D, p ), e = ( textureLod( V, u, 1. ).a * 2. - z ) * r, w = k * k * smoothstep( -7., -2., e ); // what stands in front of the shell does not count
        gl_FragColor = vec4( textureLod( V, u, log2( clamp( e, 5., 400. ) * .7 / px ) ).rgb * w, w ); }` })
  }
  get fini() { return this.i >= NG }
  passe(S, scene, { c, r, M }, objets, U) { // one more direction: a picture of the inside, robot unfolded, then every point of the shell takes its share
    const { d, x, y } = GD[this.i * 13 % NG], k = this.cam, u = this.m.uniforms; this.i++; k.left = k.bottom = -r; k.right = k.top = r; k.near = 0; k.far = 2 * r; k.updateProjectionMatrix(); k.matrix.makeBasis(x, y, d).setPosition(c.x + d.x * r, c.y + d.y * r, c.z + d.z * r); k.matrixWorld.copy(k.matrix); k.matrixWorldInverse.copy(k.matrix).invert()
    const po = U.uPose.value, pr = U.uProf.value.clone(), re = U.uRepos.value; U.uPose.value = 1; U.uRepos.value = 0; U.uProf.value.set(0, 2 * r); scene.matrixWorldAutoUpdate = false; for (const q of objets) { const m = M(q); q.o.traverse(o => o.matrixWorld.copy(m)) }
    this.R.setRenderTarget(this.vue); this.R.render(scene, k); scene.matrixWorldAutoUpdate = true; scene.updateMatrixWorld(true); U.uPose.value = po; U.uProf.value.copy(pr); U.uRepos.value = re
    u.D.value = d; u.X.value = x; u.Y.value = y; u.c.value = c; u.r.value = r; u.px.value = 2 * r / this.T; const a = this.R.autoClear; this.R.autoClear = false; S.passe(this.m, this.somme); this.R.autoClear = a
  }
}
