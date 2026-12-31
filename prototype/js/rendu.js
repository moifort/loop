// The studio. While something moves: one plain picture, soft light and one shadow. At rest: hundreds of pictures of the same view, each lit from one other direction of the
// same studio, with its own shadows, and averaged. That gives what a photo has and a plain picture has not: soft shadows, dark corners, clean edges, see-through plastic.
import * as T from '../vendor/three.js'
const { ShaderChunk: C } = T
export const FOND = new T.Color('#eeeff1')
const U = { uRepos: { value: 0 }, uSpec: { value: 1 }, uGraine: { value: 0 }, uPoids: { value: 0 }, uFond: { value: FOND } }
// ---- the studio, as a function of the direction (z up). Used for the reflections and for the light itself, so that both agree
const CLE = { a: -2.25, h: .92, r: .34 }, dirDe = (a, h) => new T.Vector3(Math.cos(a) * Math.cos(h), Math.sin(a) * Math.cos(h), Math.sin(h)), axeCle = dirDe(CLE.a, CLE.h)
const lum = (x, y, z) => { // radiance, the main soft box left out
  let l = z < 0 ? .5 + .16 * z : .5 + .34 * z
  const a = Math.atan2(y, x), h = Math.asin(z), boite = (a0, h0, da, dh, i) => { let d = Math.abs(a - a0); d = Math.min(d, 2 * Math.PI - d); const f = Math.min(1, Math.max(0, (da - d) / .07)) * Math.min(1, Math.max(0, (dh - Math.abs(h - h0)) / .05)); l += i * f }
  boite(.15, .62, .3, .42, 2.1); boite(1.75, .5, .5, .2, 1.7); boite(-.95, .35, .09, .3, 2.6)      // a tall panel on the right, one behind, a thin strip in front
  return l
}
const LCLE = 7.6, dansCle = (x, y, z) => Math.min(1, Math.max(0, (CLE.r - Math.acos(Math.min(1, x * axeCle.x + y * axeCle.y + z * axeCle.z))) / .05))
function studio(R) {
  const w = 512, h = 256, d = new Float32Array(w * h * 4); let i = 0
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { // three looks for y up in these pictures: Z of ours is its Y (rotated below)
    const v = (y + .5) / h * Math.PI - Math.PI / 2, u = (x + .5) / w * 2 * Math.PI - Math.PI, X = Math.cos(v) * Math.cos(u), Y = Math.sin(v), Z = Math.cos(v) * Math.sin(u), l = lum(X, -Z, Y) + LCLE * dansCle(X, -Z, Y); d[i++] = l; d[i++] = l; d[i++] = l * 1.01; d[i++] = 1 }
  const t = new T.DataTexture(d, w, h, T.RGBAFormat, T.FloatType); t.mapping = T.EquirectangularReflectionMapping; t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true
  const p = new T.PMREMGenerator(R), e = p.fromEquirectangular(t).texture; t.dispose(); p.dispose(); return e
}
// ---- the materials: three's own, with light by samples, see-through by samples, and the layers of a print
const OMBRE = C.lights_fragment_begin.replace(/directLight\.color \*= \( directLight\.visible && receiveShadow \) \? (getShadow\( directionalShadowMap[^;]*?\)) : 1\.0;/, '{ float o = ( directLight.visible && receiveShadow ) ? $1 : 1.0; gO *= o; directLight.color *= o; }')
const CARTES = C.lights_fragment_maps.replace('irradiance += getIBLIrradiance( geometryNormal );', 'irradiance += getIBLIrradiance( geometryNormal ) * mix( .8, 0., uRepos );').replace('radiance += iblRadiance;', 'radiance += iblRadiance * mix( 1., uSpec * mix( .22, 1., gO ), uRepos );')
if (OMBRE === C.lights_fragment_begin || CARTES === C.lights_fragment_maps) console.warn('three changed: the studio light is off')
const BRUIT = 'uniform float uRepos, uSpec, uGraine, uPoids, uAlpha; varying vec3 vRest;\nuint melange( uvec3 v ) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; return v.x + v.y; }\nfloat tire( vec2 p, float g ) { return fract( float( melange( uvec3( uvec2( p ), 7u ) ) >> 8u ) / 16777216. * step( g, .5 ) + g * .41421356 ); }\n'
// the thinner the angle, the longer the way through the wall: a clear part gets denser on its edges
// while it moves: one draw per pixel. In the photo: one draw per sample, the same for the whole picture, so a see-through part is there or not as a whole and nothing grains
const FILET = bord => bord ? 'float cosV = max( .12, abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ) ); if ( uAlpha < 1. && tire( gl_FragCoord.xy, uGraine ) > 1. - pow( 1. - uAlpha, 1. / cosV ) ) discard;' : 'if ( uAlpha < 1. && tire( gl_FragCoord.xy, uGraine ) > uAlpha ) discard;'
function habille(m, { alpha = 1, couches = 0, sol = false, bord = 0, peau = 0 } = {}) {
  const uA = { value: alpha }; m.userData.alpha = uA
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, { uAlpha: uA })
    s.vertexShader = 'varying vec3 vRest;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest = position;')
    let f = BRUIT + s.fragmentShader
    f = f.replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n' + FILET(bord)).replace('#include <lights_fragment_begin>', 'float gO = 1.;\n' + OMBRE).replace('#include <lights_fragment_maps>', CARTES)
    f = f.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= 0.;')      // the soft box is already in the reflections
    if (couches) f = f.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { float k = vRest.z / ${couches.toFixed(3)}, w = fwidth( k ); vec3 z = normalize( ( viewMatrix * vec4( 0., 0., 1., 0. ) ).xyz ); float c = dot( normal, z ); normal = normalize( normal + z * sin( 6.28318 * k ) * .16 * ( 1. - c * c ) * smoothstep( .75, .2, w ) ); }`)
    if (peau) f = f.replace('#include <transmission_fragment>', `#include <transmission_fragment>\n{ float c = abs( dot( normal, normalize( vViewPosition ) ) ); totalDiffuse *= mix( vec3( 1. ), vec3( .5, .53, .56 ), pow( 1. - c, 2.2 ) ) ; }`)
    if (sol) f = 'uniform vec3 uFond;\n' + f.replace('#include <opaque_fragment>', 'outgoingLight = uFond * ( 1. - ( 1. - gO ) * mix( .34, uPoids, uRepos ) );\n#include <opaque_fragment>')
    s.fragmentShader = f
  }
  m.customProgramCacheKey = () => `h${couches}${sol}${bord}${peau}`; return m
}
export const physique = (o, h) => habille(new T.MeshPhysicalMaterial({ envMapIntensity: 1, ...o }), h)
const profondeurs = {} // what casts a shadow: a see-through part only stops its share of the light
export const profondeur = a => profondeurs[a] ??= (() => { const m = new T.MeshDepthMaterial({ side: T.DoubleSide }); if (a < 1) m.onBeforeCompile = s => { s.uniforms.uGraine = U.uGraine; s.fragmentShader = 'uniform float uGraine;\nuint melange( uvec3 v ) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; return v.x + v.y; }\nfloat tire( vec2 p, float g ) { return fract( float( melange( uvec3( uvec2( p ), 7u ) ) >> 8u ) / 16777216. * step( g, .5 ) + g * .41421356 ); }\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\nif ( tire( gl_FragCoord.xy, uGraine ) > ${a.toFixed(3)} ) discard;`) }; m.customProgramCacheKey = () => 'p' + a; return m })()

const PLEIN = 'varying vec2 u; void main() { u = uv; gl_Position = vec4( position.xy, 0., 1. ); }'
export class Studio {
  constructor(cv, { leger = false } = {}) {
    const R = this.R = new T.WebGLRenderer({ canvas: cv, antialias: false, powerPreference: 'high-performance' }); R.toneMapping = T.NoToneMapping; R.outputColorSpace = T.LinearSRGBColorSpace; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.info.autoReset = true
    this.leger = leger; this.total = leger ? 120 : 256; this.S = new T.Scene(); this.S.background = FOND; this.cam = new T.PerspectiveCamera(24, 1, 40, 12000); this.cam.up.set(0, 0, 1)
    this.S.environment = studio(R); this.S.environmentRotation.set(Math.PI / 2, 0, 0)
    const l = this.lampe = new T.DirectionalLight('#ffffff', 1); l.castShadow = true; l.shadow.mapSize.set(leger ? 1024 : 2048, leger ? 1024 : 2048); l.shadow.radius = 1.4; this.S.add(l, l.target)
    const sol = new T.Mesh(new T.CircleGeometry(5200, 48), physique({ color: '#ffffff', roughness: 1 }, { sol: true })); sol.receiveShadow = true; sol.position.z = -.4; this.S.add(sol)
    const F = R.extensions.has('EXT_color_buffer_float') ? T.FloatType : T.HalfFloatType, rt = (type, samples = 0, depthBuffer = false) => new T.WebGLRenderTarget(4, 4, { type, samples, depthBuffer, minFilter: T.LinearFilter, magFilter: T.LinearFilter })
    R.extensions.has('OES_texture_float_linear'); this.vif = rt(T.HalfFloatType, 4, true); this.une = rt(T.HalfFloatType, 0, true); this.A = rt(F); this.B = rt(F)
    for (const t of [this.A, this.B]) t.texture.minFilter = t.texture.magFilter = T.NearestFilter
    this.oc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new T.Mesh(new T.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.sq = new T.Scene(); this.sq.add(this.q)
    this.moy = new T.ShaderMaterial({ vertexShader: PLEIN, fragmentShader: 'uniform sampler2D a, b; uniform float n; varying vec2 u; void main() { vec4 x = texture2D( b, u ); x = clamp( x, vec4( -8. ), vec4( 24. ) ); gl_FragColor = n < .5 ? x : mix( texture2D( a, u ), x, 1. / ( n + 1. ) ); }', uniforms: { a: { value: null }, b: { value: null }, n: { value: 0 } }, depthTest: false, depthWrite: false, blending: T.NoBlending })
    // the print of the photo: Khronos' neutral curve, which keeps the colours of the objects and the white of the studio, then a little contrast
    this.tir = new T.ShaderMaterial({ vertexShader: PLEIN, fragmentShader: `uniform sampler2D a, b; uniform float k; varying vec2 u;
      vec3 neutre( vec3 c ) { float s = .76, d = .15, x = min( c.r, min( c.g, c.b ) ), o = x < .08 ? x - 6.25 * x * x : .04; c -= o; float p = max( c.r, max( c.g, c.b ) ); if ( p < s ) return c; float e = 1. - s, n = 1. - e * e / ( p + e - s ); c *= n / p; float g = 1. - 1. / ( d * ( p - n ) + 1. ); return mix( c, vec3( n ), g ); }
      void main() { vec3 c = max( mix( texture2D( a, u ).rgb, texture2D( b, u ).rgb, k ), 0. ); c = neutre( c * 1.04 ); c = mix( c * 12.92, 1.055 * pow( max( c, 1e-5 ), vec3( 1. / 2.4 ) ) - .055, step( .0031308, c ) ); gl_FragColor = vec4( c + ( fract( 52.98 * fract( dot( gl_FragCoord.xy, vec2( .0671, .00584 ) ) ) ) - .5 ) / 255., 1. ); }`, uniforms: { a: { value: null }, b: { value: null }, k: { value: 0 } }, depthTest: false, depthWrite: false, blending: T.NoBlending })
    this.n = 0; this.centre = new T.Vector3(); this.rayon = 900; this.reste = 0
  }
  taille(w, h, dpr) { this.w = Math.max(2, Math.round(w * dpr)); this.h = Math.max(2, Math.round(h * dpr)); this.R.setPixelRatio(1); this.R.setSize(this.w, this.h, false); for (const t of [this.vif, this.une, this.A, this.B]) t.setSize(this.w, this.h); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.n = 0 }
  passe(m, cible) { this.q.material = m; this.R.setRenderTarget(cible); this.R.render(this.sq, this.oc) }
  eclaire(d, i, flou = 2.5) { // one distant light, its shadow map cut to what the picture shows
    const l = this.lampe, r = this.rayon, c = l.shadow.camera; l.target.position.copy(this.centre); l.position.copy(this.centre).addScaledVector(d, 3000); l.intensity = i; l.shadow.radius = flou; l.target.updateMatrixWorld()
    if (this.rv !== r) { c.left = c.bottom = -r; c.right = c.top = r; c.near = 400; c.far = 5600; c.updateProjectionMatrix(); this.rv = r; l.shadow.normalBias = Math.min(1.6, .12 + 3 * r / l.shadow.mapSize.x); l.shadow.bias = -.00006 }
    c.up.set(Math.abs(d.z) > .98 ? 1 : 0, 0, Math.abs(d.z) > .98 ? 0 : 1)
  }
  bouge() { // a picture while something moves
    U.uRepos.value = 0; U.uGraine.value = 0; this.cam.clearViewOffset(); this.eclaire(axeCle, 1.05); this.R.setRenderTarget(this.vif); this.R.render(this.S, this.cam); this.montre(0); this.n = 0
  }
  montre(k) { const u = this.tir.uniforms; u.a.value = this.vif.texture; u.b.value = this.A.texture; u.k.value = k; this.passe(this.tir, null) }
  repose() { // one more sample; false when the picture is finished
    if (this.n >= this.total) return false
    const n = this.n, f = (x, s) => { const y = x * s; return y - Math.floor(y) }, a = f(n + 1, .7548776662), b = f(n + 1, .5698402910), cle = n % 2 === 0, d = new T.Vector3(); let I
    if (cle) { const r = CLE.r * Math.sqrt(a), t = 2 * Math.PI * b, u = new T.Vector3(-Math.sin(CLE.a), Math.cos(CLE.a), 0), v = new T.Vector3().crossVectors(axeCle, u); d.copy(axeCle).multiplyScalar(Math.cos(r)).addScaledVector(u, Math.sin(r) * Math.cos(t)).addScaledVector(v, Math.sin(r) * Math.sin(t)); I = 2 * LCLE * 2 * Math.PI * (1 - Math.cos(CLE.r)) }
    else { const z = 2 * a - 1, r = Math.sqrt(1 - z * z), t = 2 * Math.PI * b; d.set(r * Math.cos(t), r * Math.sin(t), z); I = 2 * 4 * Math.PI * lum(d.x, d.y, d.z) }
    U.uRepos.value = 1; U.uSpec.value = cle ? 0 : 2; U.uGraine.value = 1 + n; U.uPoids.value = d.z > 0 ? 1.06 * I * d.z / E0 : 0
    this.cam.setViewOffset(this.w, this.h, f(n + 1, .819172513) - .5, f(n + 1, .671043607) - .5, this.w, this.h); this.eclaire(d, I, cle ? 2.5 : 9); this.R.setRenderTarget(this.une); this.R.render(this.S, this.cam); this.cam.clearViewOffset()
    const u = this.moy.uniforms; u.a.value = this.A.texture; u.b.value = this.une.texture; u.n.value = n; this.passe(this.moy, this.B);[this.A, this.B] = [this.B, this.A]; this.n++
    const k = Math.min(1, Math.max(0, (this.n - 6) / 34)); this.montre(k * k * (3 - 2 * k)); return true
  }
}
const E0 = (() => { let s = 0; const N = 4000; for (let i = 0; i < N; i++) { const z = (i + .5) / N, r = Math.sqrt(1 - z * z), t = i * 2.399963; s += lum(r * Math.cos(t), r * Math.sin(t), z) * z } return 2 * Math.PI * s / N + LCLE * 2 * Math.PI * (1 - Math.cos(CLE.r)) * axeCle.z })()
