// The studio. The light of the robot is worked out once, from sixteen directions, and kept: turning around it costs nothing more. At rest: hundreds of pictures of the same
// view, each lit from one other direction of the same studio, with its own shadows, and averaged. Both follow the same light, so the picture does not change when it stops.
import * as T from '../vendor/three.js'
import { Givre } from './givre.js'
const { ShaderChunk: C } = T
export const FOND = new T.Color('#eeeff1')
const U = { uRepos: { value: 0 }, uSpec: { value: 1 }, uPose: { value: 0 }, uOmbre0: { value: null }, uOmbre1: { value: null }, uC0: { value: new T.Vector4(0, 0, 0, 1) }, uC1: { value: new T.Vector4(0, 0, 0, 1) }, uFlou: { value: null }, uTaille: { value: new T.Vector2(1, 1) } }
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
// ---- the sixteen directions: six in the main soft box, ten all around. The first two figures of each are its place in the sheet of shadows
const NC = 6, NL = 16, COTE = 4, DIR = { d: [], x: [], y: [] }
for (let i = 0; i < NL; i++) {
  const d = new T.Vector3(); let p
  if (i < NC) { const r = CLE.r * Math.sqrt((i + .5) / NC), t = i * 2.39996, u = new T.Vector3(-Math.sin(CLE.a), Math.cos(CLE.a), 0), v = new T.Vector3().crossVectors(axeCle, u); d.copy(axeCle).multiplyScalar(Math.cos(r)).addScaledVector(u, Math.sin(r) * Math.cos(t)).addScaledVector(v, Math.sin(r) * Math.sin(t)); p = LCLE * 2 * Math.PI * (1 - Math.cos(CLE.r)) / NC }
  else { const k = i - NC, n = NL - NC, z = 1 - 2 * (k + .5) / n, r = Math.sqrt(1 - z * z), t = k * 2.39996 + .6; d.set(r * Math.cos(t), r * Math.sin(t), z); p = 4 * Math.PI / n * (z < 0 ? .5 + .16 * z : .9 + .34 * z) }
  const x = new T.Vector3().crossVectors(Math.abs(d.z) > .98 ? new T.Vector3(1, 0, 0) : new T.Vector3(0, 0, 1), d).normalize(); DIR.d.push(new T.Vector4(d.x, d.y, d.z, p)); DIR.x.push(x); DIR.y.push(new T.Vector3().crossVectors(d, x))
}
// ---- the materials: three's own, with the kept light, the light by samples, and the layers of a print
const OMBRE = C.lights_fragment_begin.replace(/directLight\.color \*= \( directLight\.visible && receiveShadow \) \? (getShadow\( directionalShadowMap[^;]*?\)) : 1\.0;/, '{ float o = 1.; if ( uRepos > .5 && receiveShadow ) o = $1; gO *= o; directLight.color *= o; }')
const CARTES = C.lights_fragment_maps.replace('irradiance += getIBLIrradiance( geometryNormal );', 'if ( uRepos < .5 ) irradiance += getIBLIrradiance( geometryNormal ) * uGain.x * pow( gV.x, uGain.y );').replace('radiance += iblRadiance;', 'radiance += iblRadiance * mix( .22, 1., uRepos > .5 ? gO : gV.y ) * ( uRepos > .5 ? uSpec : 1. );')
if (OMBRE === C.lights_fragment_begin || CARTES === C.lights_fragment_maps) console.warn('three changed: the studio light is off')
// the print of the photo: Khronos' neutral curve, which keeps the colours of the objects and the white of the studio
const NEUTRE = 'vec3 neutre( vec3 c ) { float s = .76, d = .15, x = min( c.r, min( c.g, c.b ) ), o = x < .08 ? x - 6.25 * x * x : .04; c -= o; float p = max( c.r, max( c.g, c.b ) ); if ( p < s ) return c; float e = 1. - s, n = 1. - e * e / ( p + e - s ); c *= n / p; float g = 1. - 1. / ( d * ( p - n ) + 1. ); return mix( c, vec3( n ), g ); }\n'
U.uProf = { value: new T.Vector2(0, 1e4) }; U.uCuit = { value: null }; U.uPx = { value: 1 }; U.uGivre = { value: new T.Vector4(.08, .27, .25, 600) } // the shell: its milk, the share of what it has received, how fast the blur opens with the distance, the haze (mm)
U.uDirect = { value: 0 }; U.uPale = { value: new T.Vector2(.7, .4) }; U.uGain = { value: new T.Vector2(1.14, .6) } // set so that the picture in motion is as bright as the photo
const LOIN = `uniform vec2 uGain, uPale, uProf; uniform float uDirect, uRepos, uSpec, uAlpha, uPose; uniform vec4 uC0, uC1; uniform highp sampler2DShadow uOmbre0, uOmbre1; varying vec3 vRest, vP0, vN0, vP1, vN1;
vec2 voit( highp sampler2DShadow s, vec4 c, vec3 p, vec3 n ) { // x: the share of the light that gets there, y: the same for the reflections
  n = normalize( n ); p = ( p - c.xyz ) / c.w; float a = 0., b = 1e-4, e = 0., k, z, v; vec2 m, j; vec3 q;
${DIR.d.map((d, i) => { // written out one by one: a loop over a table is twice as slow on the graphics chip
    const g = (v, n = 3) => `vec${n}( ${v.toArray().slice(0, n).map(x => x.toFixed(6)).join(', ')} )`, j = i % 2 ? 'vec2( -.5, .8 )' : 'vec2( .8, .5 )', t = `vec2( ${i % COTE}., ${i / COTE | 0}. )`
    return `  k = dot( n, ${g(d)} ); if ( k > 0. ) { q = p + n * uBiais.x * ( 1.4 - k ); z = .5 - .5 * dot( ${g(d)}, q ) - uBiais.y; m = .5 + .5 * vec2( dot( ${g(DIR.x[i])}, q ), dot( ${g(DIR.y[i])}, q ) ); j = uBiais.zw * ${j};
    v = .5 * ( textureLod( s, vec3( ( clamp( m + j, .002, .998 ) + ${t} ) * ${1 / COTE}, z ), 0. ) + textureLod( s, vec3( ( clamp( m - j, .002, .998 ) + ${t} ) * ${1 / COTE}, z ), 0. ) ); k *= ${d.w.toFixed(5)}; a += k * v; b += k; ${i < NC ? '' : 'e += v; '}}\n` }).join('')}  return vec2( a / b, e / ${NL - NC}. ); }
`
U.uBiais = { value: new T.Vector4() }
const VOIT = 'float gO = 1.; vec2 gV = vec2( 1. ); if ( uRepos < .5 && uAlpha < .2 ) gV = uPale; else if ( uRepos < .5 ) { if ( uPose < 1. ) gV = voit( uOmbre0, uC0, vP0, vN0 ); if ( uPose > 0. ) { vec2 w = voit( uOmbre1, uC1, vP1, vN1 ); gV = uPose < 1. ? mix( gV, w, uPose ) : w; } }\n'
// the thinner the angle, the longer the way through the wall: a clear part gets denser on its edges
const VERRE = bord => bord ? 'diffuseColor.a = uAlpha < 1. ? 1. - pow( 1. - uAlpha, 1. / max( .12, abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ) ) ) : 1.;' : 'diffuseColor.a = uAlpha;'
function habille(m, { alpha = 1, couches = 0, bord = 0, peau = 0, lot = false } = {}) {
  const uA = { value: alpha }, M0 = { value: new T.Matrix4() }, M1 = { value: new T.Matrix4() }; Object.assign(m.userData, { alpha: uA, M0, M1 }); m.blending = T.NoBlending
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, { uAlpha: uA, uM0: M0, uM1: M1 })
    s.vertexShader = 'varying vec3 vRest, vP0, vN0, vP1, vN1; uniform mat4 uM0, uM1;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest = position; vP0 = ( uM0 * vec4( position, 1. ) ).xyz; vP1 = ( uM1 * vec4( position, 1. ) ).xyz; vN0 = mat3( uM0 ) * normal; vN1 = mat3( uM1 ) * normal;')
    let f = 'uniform vec4 uBiais;\n' + LOIN + s.fragmentShader
    f = f.replace('#include <lights_fragment_begin>', VOIT + OMBRE).replace('#include <lights_fragment_maps>', CARTES)
    f = f.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= 0.;')      // the soft box is already in the reflections
    f = f.replace('#include <opaque_fragment>', VERRE(bord) + '\ngl_FragColor = vec4( outgoingLight, diffuseColor.a ); if ( uAlpha > .99 ) gl_FragColor.a = clamp( ( vViewPosition.z - uProf.x ) / uProf.y, 0., 1. );')
    if (couches) f = f.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { float k = vRest.z / ${couches.toFixed(3)}, w = fwidth( k ); vec3 z = normalize( ( viewMatrix * vec4( 0., 0., 1., 0. ) ).xyz ); float c = dot( normal, z ); normal = normalize( normal + z * sin( 6.28318 * k ) * .16 * ( 1. - c * c ) * smoothstep( .75, .2, w ) ); }`)
    if (peau) { // the shell: three's own frosted plastic, but looking at a picture of the inside made once per image, no bigger than its blur needs, see-through parts included
      for (const k in peau) s.uniforms[k] = { value: peau[k] }
      s.uniforms.transmissionSamplerMap = U.uFlou; s.uniforms.transmissionSamplerSize = U.uTaille
      s.vertexShader = 'attribute float aPoint; uniform sampler2D uCuit; varying vec4 vCuit;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n{ int i = int( aPoint ); vec4 c = texelFetch( uCuit, ivec2( i % 512, i / 512 ), 0 ); vCuit = vec4( c.rgb / max( c.a, 1e-3 ), smoothstep( 0., .5, c.a ) ); }')
      f = 'varying vec4 vCuit; uniform vec4 uGivre; uniform float uPx;\n' + f.replace('#include <transmission_fragment>', `{
        vec4 q = projectionMatrix * vec4( - vViewPosition, 1. ); vec2 u = q.xy / q.w * .5 + .5; float z = vViewPosition.z, mm = uPx / z, c = max( .16, abs( dot( normal, normalize( vViewPosition ) ) ) );
        float e = max( 0., textureBicubic( transmissionSamplerMap, u, max( 0., log2( 9. * mm ) ) ).a * uProf.y + uProf.x - z ); // how far behind the wall
        vec3 milieu = textureBicubic( transmissionSamplerMap, u, clamp( log2( ( e + 5. ) * uGivre.z * mm ), 0., 9. ) ).rgb, lait = totalDiffuse;
        float t = pow( 1. - uGivre.x, 1. / sqrt( c ) ) * exp( - e / uGivre.w ); // the longer the way through, the more milk
        milieu = mix( milieu, vCuit.rgb, uGivre.y * vCuit.a );
        totalDiffuse = mix( mix( lait, milieu, t ), exp( mix( log( max( lait, .004 ) ), log( max( milieu, .004 ) ), t ) ), .7 ) * ( uRepos > .5 ? 1. : .97 ); }`) } // mixed mostly like inks, not like lamps: the orange stays orange
    if (lot) { s.vertexShader = 'attribute vec2 aFini; varying vec2 vFini;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvFini = aFini;'); f = 'varying vec2 vFini;\n' + f.replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vFini.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vFini.y;') }
    // while it moves, the picture is printed on the spot: half the memory to move, and clean edges around the highlights
    f = f.replace('void main() {', NEUTRE + 'void main() {').replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );', 'gl_FragColor = vec4( uRepos < .5 && uDirect > .5 ? neutre( max( outgoingLight, 0. ) * 1.04 ) : outgoingLight, diffuseColor.a );')
    s.fragmentShader = f
  }
  if (peau) m.defines = { ...m.defines, USE_TRANSMISSION: '' }
  m.customProgramCacheKey = () => `h${couches}${bord}${!!peau}${lot}`; return m
}
const SPECIAL = ['clearcoat', 'sheen', 'iridescence', 'specularIntensity', 'transmission', 'ior']
export const physique = ({ transmission, thickness, attenuationColor, attenuationDistance, ...o }, h = {}) => habille(new (transmission || SPECIAL.some(k => k in o) ? T.MeshPhysicalMaterial : T.MeshStandardMaterial)({ envMapIntensity: 1, ...o }), transmission ? { ...h, peau: { transmission, thickness, attenuationColor, attenuationDistance } } : h)
// a see-through part: its depth first, then its nearest face only, laid over what is behind. No grain, and the same picture moving or still
const CREUX = new T.ShaderMaterial({ colorWrite: false, uniforms: { uProf: U.uProf }, vertexShader: 'varying float z; void main() { vec4 p = modelViewMatrix * vec4( position, 1. ); z = - p.z; gl_Position = projectionMatrix * p; }', fragmentShader: 'uniform vec2 uProf; varying float z; void main() { gl_FragColor = vec4( 0., 0., 0., clamp( ( z - uProf.x ) / uProf.y, 0., 1. ) ); }', blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.ZeroFactor, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 }), PROFIL = new T.MeshBasicMaterial({ colorWrite: false, side: T.DoubleSide }), OMBRES = new T.MeshDepthMaterial({ side: T.DoubleSide })
export function voile(o, a) { // how much of a mesh is there
  const m = o.material; a *= m.userData.base ?? 1; m.userData.alpha.value = a; const v = a < .995; m.blending = v ? T.CustomBlending : T.NoBlending; m.blendSrc = T.SrcAlphaFactor; m.blendDst = T.OneMinusSrcAlphaFactor; m.blendSrcAlpha = T.ZeroFactor; m.blendDstAlpha = T.OneFactor; o.renderOrder = v ? 3 - a : m.defines?.USE_TRANSMISSION != null ? -1 : 0 // the shell first: what it hides is not drawn twice
  if (v && !o.userData.creux) { const c = o.userData.creux = new T.Mesh(o.geometry, CREUX); c.raycast = () => { }; c.userData.double = true; c.matrixAutoUpdate = false; o.add(c) } if (v) o.userData.creux.renderOrder = o.renderOrder - .002; if (o.userData.creux) o.userData.creux.visible = v
}

const PAPIER = (() => { const c = FOND.clone().multiplyScalar(1.04); c.r -= .04; c.g -= .04; c.b -= .04; const p = Math.max(c.r, c.g, c.b); if (p > .76) { const e = .24, n = 1 - e * e / (p + e - .76), g = 1 - 1 / (.15 * (p - n) + 1); for (const k of 'rgb') c[k] = c[k] * n / p * (1 - g) + n * g } return c })()
const PLEIN = 'varying vec2 u; void main() { u = uv; gl_Position = vec4( position.xy, 0., 1. ); }'
export class Studio {
  constructor(cv, { leger = false } = {}) {
    const R = this.R = new T.WebGLRenderer({ canvas: cv, antialias: false, powerPreference: 'high-performance' }); R.toneMapping = T.NoToneMapping; R.outputColorSpace = T.LinearSRGBColorSpace; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.info.autoReset = true
    this.leger = leger; this.total = leger ? 120 : 256; this.S = new T.Scene(); this.S.background = FOND; this.cam = new T.PerspectiveCamera(24, 1, 40, 12000); this.cam.up.set(0, 0, 1)
    this.S.environment = studio(R); this.peaux = []; this.ombreurs = []; this.aFaire = []; this.S.environmentRotation.set(Math.PI / 2, 0, 0)
    const l = this.lampe = new T.DirectionalLight('#ffffff', 1); l.castShadow = true; l.shadow.autoUpdate = false; l.shadow.mapSize.set(leger ? 1024 : 2048, leger ? 1024 : 2048); l.shadow.radius = 1.4; this.S.add(l, l.target)
    // the two sheets of shadows, robot folded and robot unfolded: sixteen views of it each, from the sixteen directions
    const g = this.grain = leger ? 512 : 1024, feuille = () => { const d = new T.DepthTexture(g * COTE, g * COTE, T.UnsignedShortType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; return new T.WebGLRenderTarget(g * COTE, g * COTE, { format: T.RedFormat, depthTexture: d, generateMipmaps: false }) }
    this.feuilles = [feuille(), feuille()]; U.uOmbre0.value = this.feuilles[0].depthTexture; U.uOmbre1.value = this.feuilles[1].depthTexture; for (const f of this.feuilles) { R.setRenderTarget(f); R.clear() } this.plat = new T.OrthographicCamera(-1, 1, 1, -1, 0, 2)
    const F = R.extensions.has('EXT_color_buffer_float') ? T.FloatType : T.HalfFloatType, rt = (type, samples = 0, depthBuffer = false) => new T.WebGLRenderTarget(4, 4, { type, samples, depthBuffer, minFilter: T.LinearFilter, magFilter: T.LinearFilter })
    R.extensions.has('OES_texture_float_linear'); this.vif = new T.WebGLRenderTarget(4, 4, { type: T.UnsignedByteType, samples: 4, colorSpace: T.SRGBColorSpace, minFilter: T.LinearFilter, magFilter: T.LinearFilter }); this.une = rt(T.HalfFloatType, 0, true); const int = o => new T.WebGLRenderTarget(4, 4, { generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, ...o }); this.dedans = [int({ type: T.UnsignedByteType, colorSpace: T.SRGBColorSpace, samples: 4 }), int({ type: T.HalfFloatType })]; // moving: clean edges, or they crawl behind the shell. At rest: the full range of light, the edges come from the samples
    this.part = 1; this.A = rt(F); this.B = rt(F)
    for (const t of [this.A, this.B]) t.texture.minFilter = t.texture.magFilter = T.NearestFilter
    this.oc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new T.Mesh(new T.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.sq = new T.Scene(); this.sq.add(this.q)
    this.moy = new T.ShaderMaterial({ vertexShader: PLEIN, fragmentShader: 'uniform sampler2D a, b; uniform float n; varying vec2 u; void main() { vec4 x = texture2D( b, u ); x = clamp( x, vec4( -8. ), vec4( 24. ) ); gl_FragColor = n < .5 ? x : mix( texture2D( a, u ), x, 1. / ( n + 1. ) ); }', uniforms: { a: { value: null }, b: { value: null }, n: { value: 0 } }, depthTest: false, depthWrite: false, blending: T.NoBlending })
    this.tir = new T.ShaderMaterial({ vertexShader: PLEIN, fragmentShader: `uniform sampler2D a, b; uniform float k; varying vec2 u; ${NEUTRE}
      void main() { vec3 c = k > 0. ? neutre( max( texture2D( b, u ).rgb, 0. ) * 1.04 ) : vec3( 0. ); if ( k < 1. ) c = mix( texture2D( a, u ).rgb, c, k ); c = mix( c * 12.92, 1.055 * pow( max( c, 1e-5 ), vec3( 1. / 2.4 ) ) - .055, step( .0031308, c ) ); gl_FragColor = vec4( c + ( fract( 52.98 * fract( dot( gl_FragCoord.xy, vec2( .0671, .00584 ) ) ) ) - .5 ) / 255., 1. ); }`, uniforms: { a: { value: null }, b: { value: null }, k: { value: 0 } }, depthTest: false, depthWrite: false, blending: T.NoBlending })
    this.n = 0; this.centre = new T.Vector3(); this.rayon = 900; this.reste = 0
  }
  taille(w, h, dpr) { this.w = Math.max(2, Math.round(w * dpr)); this.h = Math.max(2, Math.round(h * dpr)); this.R.setPixelRatio(1); this.R.setSize(this.w, this.h, false); for (const t of [this.une, this.A, this.B]) t.setSize(this.w, this.h); this.finesse(this.part); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.n = 0 }
  finesse(p) { this.part = p; const w = Math.round(this.w * p), h = Math.round(this.h * p); this.vif.setSize(w, h); const flou = 1.77 + Math.log2(this.h / 1800), k = this.k = Math.min(2, Math.max(1, 2 ** (flou - .18))); for (const t of this.dedans) t.setSize(Math.round(this.w / k), Math.round(this.h / k)); U.uTaille.value.setScalar(2 ** (Math.max(0, flou - Math.log2(k)) / .1536)) } // the shell blurs the same share of the picture on every screen
  passe(m, cible) { this.q.material = m; this.R.setRenderTarget(cible); this.R.render(this.sq, this.oc) }
  eclaire(d, i, flou = 2.5) { // one distant light, its shadow map cut to what the picture shows
    const l = this.lampe, r = this.rayon, c = l.shadow.camera; l.target.position.copy(this.centre); l.position.copy(this.centre).addScaledVector(d, 3000); l.intensity = i; l.shadow.radius = flou; l.target.updateMatrixWorld()
    const sous = this.peaux.some(o => o.visible), v = r + sous * .5; if (this.rv !== v) { c.left = c.bottom = -r; c.right = c.top = r; c.near = 400; c.far = 5600; c.updateProjectionMatrix(); this.rv = v; l.shadow.normalBias = sous ? 1.6 : Math.min(1.6, .12 + 3 * r / l.shadow.mapSize.x); l.shadow.bias = -.00006 } // under the shell, which touches the structure, the same reach whatever the zoom
    c.up.set(Math.abs(d.z) > .98 ? 1 : 0, 0, Math.abs(d.z) > .98 ? 0 : 1)
  }
  pose(t) { U.uPose.value = t }
  // ---- the kept light. prepare(): what is shown has changed, the sheets are to do again. avance(n): n views of them
  prepare(places, pose, urgent) { this.places = places; this.aFaire = []; const o = urgent ? [pose > .5 ? 1 : 0] : [0, 1]; if (pose > .5) o.reverse(); for (const p of o) for (let i = 0; i < NL; i++) this.aFaire.push([p, i]) }
  givre() { this.cuisson = new Givre(this.R, this.peaux, this.leger); U.uCuit.value = this.cuisson.somme.texture }
  avance(n) {
    if (!this.aFaire.length) { const g = this.cuisson, P = this.peaux.filter(o => o.visible); if (!g || g.fini || !P.length || !this.places) return false; for (const o of P) o.visible = false; CREUX.colorWrite = true; while (n-- > 0 && !g.fini) g.passe(this, this.S, this.places[1], this.tous(), U); CREUX.colorWrite = false; for (const o of P) o.visible = true; return true } const R = this.R, L = this.ombreurs, g = this.grain, avant = L.map(x => x.o.visible), fond = this.S.background, creux = []; this.S.background = null; this.S.overrideMaterial = PROFIL; this.S.matrixWorldAutoUpdate = false; this.S.traverse(o => { if (o.userData.double) { creux.push([o, o.visible]); o.visible = false } })
    while (n-- && this.aFaire.length) { const [p, i] = this.aFaire.shift(), { c, r, M } = this.places[p], f = this.feuilles[p], d = DIR.d[i], k = this.plat, u = (i * .61803 + .31) % 1; (p ? U.uC1 : U.uC0).value.set(c.x, c.y, c.z, r)
      for (const x of L) if (x.o.visible = x.la && x.part > u) { const m = M(x); for (const k of x.mailles) k.matrixWorld.copy(m) }
      k.left = k.bottom = -r; k.right = k.top = r; k.near = 0; k.far = 2 * r; k.updateProjectionMatrix(); k.matrixAutoUpdate = false; k.matrix.makeBasis(DIR.x[i], DIR.y[i], new T.Vector3(d.x, d.y, d.z)).setPosition(c.x + d.x * r, c.y + d.y * r, c.z + d.z * r); k.matrixWorld.copy(k.matrix); k.matrixWorldInverse.copy(k.matrix).invert(); k.matrixWorldAutoUpdate = false
      const X = i % COTE * g, Y = (i / COTE | 0) * g; f.viewport.set(X, Y, g, g); f.scissor.set(X, Y, g, g); f.scissorTest = true; R.setRenderTarget(f); R.clear(); R.render(this.S, k) }
    L.forEach((x, i) => { x.o.visible = avant[i] }); for (const [o, v] of creux) o.visible = v; this.S.background = fond; this.S.overrideMaterial = null; this.S.matrixWorldAutoUpdate = true; this.S.updateMatrixWorld(true); return true
  }
  decale(k) { this.cam.setViewOffset(this.w, this.h, this.ecart[0] * k, this.ecart[1] * k, this.w, this.h) } // each sample looks a fraction of a dot aside, a dot of the picture it draws
  scene(cible) { // the inside of the shell first, small, for the shell to look through. Then everything
    const P = this.peaux.filter(o => o.visible), d = this.cam.position.distanceTo(this.centre); U.uProf.value.set(d - 480, 960); U.uPx.value = Math.round(this.h / this.k) / 2 / Math.tan(this.cam.fov * Math.PI / 360); if (P.length) { const t = this.dedans[U.uRepos.value]; U.uFlou.value = t.texture; for (const o of P) o.visible = false; const q = U.uRepos.value; if (q) this.decale(this.k); this.R.setRenderTarget(t); CREUX.colorWrite = true; this.R.render(this.S, this.cam); CREUX.colorWrite = false; if (q) this.decale(1); for (const o of P) o.visible = true } U.uDirect.value = 1; const f = this.S.background; if (!U.uRepos.value) this.S.background = PAPIER; this.R.setRenderTarget(cible); this.R.render(this.S, this.cam); this.S.background = f; U.uDirect.value = 0
  }
  bouge() { // a picture while something moves
    U.uRepos.value = 0; this.lampe.intensity = 0; U.uBiais.value.set(3.4 / this.grain, 2 / this.grain, 1.6 / this.grain, 1.6 / this.grain); this.cam.clearViewOffset(); this.scene(this.vif); this.montre(0); this.n = 0
  }
  montre(k) { const u = this.tir.uniforms; u.a.value = this.vif.texture; u.b.value = this.A.texture; u.k.value = k; this.passe(this.tir, null) }
  repose() { // one more sample; false when the picture is finished
    if (this.n >= this.total) return false
    const n = this.n, f = (x, s) => { const y = x * s; return y - Math.floor(y) }, a = f(n + 1, .7548776662), b = f(n + 1, .5698402910), cle = n % 2 === 0, d = new T.Vector3(); let I
    if (cle) { const r = CLE.r * Math.sqrt(a), t = 2 * Math.PI * b, u = new T.Vector3(-Math.sin(CLE.a), Math.cos(CLE.a), 0), v = new T.Vector3().crossVectors(axeCle, u); d.copy(axeCle).multiplyScalar(Math.cos(r)).addScaledVector(u, Math.sin(r) * Math.cos(t)).addScaledVector(v, Math.sin(r) * Math.sin(t)); I = 2 * LCLE * 2 * Math.PI * (1 - Math.cos(CLE.r)) }
    else { const z = 2 * a - 1, r = Math.sqrt(1 - z * z), t = 2 * Math.PI * b; d.set(r * Math.cos(t), r * Math.sin(t), z); I = 2 * 4 * Math.PI * lum(d.x, d.y, d.z) }
    U.uRepos.value = 1; U.uSpec.value = cle ? 0 : 2; const part = f(n + 1, .41421356); for (const x of this.ombreurs) { const o = x.la && x.part > part; for (const k of x.mailles) k.castShadow = o }
    this.ecart = [f(n + 1, .819172513) - .5, f(n + 1, .671043607) - .5]; this.decale(1); this.eclaire(d, I, cle ? 2.5 : 9); this.lampe.shadow.needsUpdate = true; this.scene(this.une); this.cam.clearViewOffset()
    const u = this.moy.uniforms; u.a.value = this.A.texture; u.b.value = this.une.texture; u.n.value = n; this.passe(this.moy, this.B);[this.A, this.B] = [this.B, this.A]; this.n++
    const k = Math.min(1, Math.max(0, (this.n - 6) / 34)); this.montre(k * k * (3 - 2 * k)); return true
  }
}
export { OMBRES, U }
