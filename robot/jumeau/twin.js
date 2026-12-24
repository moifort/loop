// Digital twin of a scanned room. Draws the objects MuJoCo computed with and Nano as in its plan, replays the run,
// and drives Nano to a point of the floor on the map of the positions it fits in.
// Metres, Z up. TWIN comes from room-scan/Scripts/twin_web.py.
(() => {
const $ = s => document.querySelector(s), canvas = $('#view');
const gl = canvas.getContext('webgl2', { antialias: true });
if (!gl) { $('#fallback').hidden = false; canvas.hidden = true; return; }

const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
const position = new Int16Array(bytes(TWIN.position)), normal = new Int8Array(bytes(TWIN.normal));
const colour = new Uint8Array(bytes(TWIN.colour)), index = new Uint32Array(bytes(TWIN.index));
const fr = (v, d = 0) => v.toLocaleString('fr-FR', { minimumFractionDigits: d, maximumFractionDigits: d });

// ---------------------------------------------------------------- matrices, column by column
const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = a => { const n = Math.hypot(...a); return a.map(v => v / n); };
const times = (a, b) => { const r = new Float32Array(16); for (let c = 0; c < 4; c++) for (let l = 0; l < 4; l++) for (let k = 0; k < 4; k++) r[c * 4 + l] += a[k * 4 + l] * b[c * 4 + k]; return r; };
const lookAt = (eye, at, up) => { const z = unit(sub(eye, at)), x = unit(cross(up, z)), y = cross(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, eye), -dot(y, eye), -dot(z, eye), 1]); };
const perspective = (fov, ratio, n, f) => { const t = 1 / Math.tan(fov / 2); return new Float32Array([t / ratio, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]); };
const place = p => { const [x, y, z, w, i, j, k] = p; return new Float32Array([
  1 - 2 * (j * j + k * k), 2 * (i * j + w * k), 2 * (i * k - w * j), 0, 2 * (i * j - w * k), 1 - 2 * (i * i + k * k), 2 * (j * k + w * i), 0,
  2 * (i * k + w * j), 2 * (j * k - w * i), 1 - 2 * (i * i + j * j), 0, x, y, z, 1]); };

// ---------------------------------------------------------------- programs
function program(vertex, fragment) {
  const p = gl.createProgram();
  for (const [type, text] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
    const s = gl.createShader(type); gl.shaderSource(s, '#version 300 es\nprecision highp float;\n' + text); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(p, s);
  }
  gl.linkProgram(p);
  return { p, at: new Proxy({}, { get: (t, n) => t[n] ??= gl.getUniformLocation(p, n) }) };
}
const paint = program(`layout(location=0) in vec3 a;layout(location=1) in vec3 b;layout(location=2) in vec3 c;
uniform mat4 body,camera,lamp;out vec3 at,n,k;out vec4 s;
void main(){vec4 w=body*vec4(a/5000.,1);at=w.xyz;n=mat3(body)*b;k=c;s=lamp*vec4(w.xyz+normalize(n)*.012,1);gl_Position=camera*w;}`,
`in vec3 at,n,k;in vec4 s;uniform highp sampler2DShadow shade;uniform vec3 eye,light;uniform float glow,ground;out vec4 o;
float h(float x){return fract(sin(x*91.7)*4375.5);}
void main(){vec3 m=normalize(n),c=k;
 if(ground>.5){float r=floor(at.y/.15),x=at.x+h(r)*1.7,b=floor(x/1.5),e=min(fract(at.y/.15),1.-fract(at.y/.15))*.15,f=min(fract(x/1.5),1.-fract(x/1.5))*1.5;
  c=vec3(.75,.59,.42)*(.92+.14*h(r*7.+b*3.));c*=1.-.022*sin(at.y*210.+sin(x*3.+r)*2.5);c*=mix(.8,1.,smoothstep(0.,.0035,min(e,f)));}
 vec3 q=s.xyz/s.w*.5+.5;float lit=0.;
 if(s.w>0.&&all(greaterThan(q,vec3(0)))&&all(lessThan(q,vec3(1)))){for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)lit+=texture(shade,vec3(q.xy+vec2(i,j)*1.3/2048.,q.z-.0006));lit/=9.;}else lit=1.;
 vec3 l=normalize(light-at);float d=max(dot(m,l),0.)*lit;
 float sky=.5+.5*m.z,side=.5+.5*dot(m,normalize(vec3(-.8,-.35,.2)));
 vec3 v=c*(.50+.13*sky+.10*side+.34*d*vec3(1.04,1.,.94));
 v=mix(v,vec3(.12,.45,.85),glow*.45);o=vec4(v,1);}`);
const dark = program(`layout(location=0) in vec3 a;uniform mat4 body,camera;void main(){gl_Position=camera*body*vec4(a/5000.,1);}`, `void main(){}`);

const pick = program(`layout(location=0) in vec3 a;uniform mat4 body,camera;void main(){gl_Position=camera*body*vec4(a/5000.,1);}`,
`uniform float id;out vec4 o;void main(){o=vec4(id/255.,0,0,1);}`);
const line = program(`layout(location=0) in vec3 a;uniform mat4 camera;uniform float dot;void main(){gl_Position=camera*vec4(a,1);gl_PointSize=dot;}`, `uniform vec3 tint;out vec4 o;void main(){o=vec4(tint,1);}`);

const depth = program(`layout(location=0) in vec3 a;uniform mat4 body,camera;out float d;void main(){gl_Position=camera*body*vec4(a/5000.,1);d=gl_Position.w;}`,
`in float d;uniform float id;out vec4 o;void main(){float v=floor(clamp(d/6.,0.,1.)*65535.+.5);o=vec4(floor(v/256.)/255.,mod(v,256.)/255.,id<255.?1.:0.,1);}`);
const dots = program(`layout(location=0) in vec3 a;layout(location=1) in vec3 b;uniform mat4 camera;uniform float size;out vec3 c;void main(){gl_Position=camera*vec4(a,1);gl_PointSize=max(2.,size/gl_Position.w);c=b;}`, `in vec3 c;out vec4 o;void main(){o=vec4(c,1);}`);

const buffer = (target, data) => { const b = gl.createBuffer(); gl.bindBuffer(target, b); gl.bufferData(target, data, gl.STATIC_DRAW); };
function mesh(p, n, c, i) {
  const type = p instanceof Float32Array ? gl.FLOAT : gl.SHORT;
  const v = gl.createVertexArray(); gl.bindVertexArray(v);
  buffer(gl.ARRAY_BUFFER, p); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, type, false, 0, 0);
  buffer(gl.ARRAY_BUFFER, n); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.BYTE, true, 0, 0);
  buffer(gl.ARRAY_BUFFER, c); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 3, gl.UNSIGNED_BYTE, true, 0, 0);
  if (i) buffer(gl.ELEMENT_ARRAY_BUFFER, i);
  gl.bindVertexArray(null); return v;
}
const solids = mesh(position, normal, colour, index), things = TWIN.parts.filter(p => !p.robot);
const ids = Object.fromEntries(TWIN.parts.filter(p => p.robot).map(p => [p.name, p.body])), nano = NANO.build();
const skin = mesh(nano.position, nano.normal, nano.colour);
const beam = gl.createVertexArray(), beamPoints = gl.createBuffer();
gl.bindVertexArray(beam); gl.bindBuffer(gl.ARRAY_BUFFER, beamPoints); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null);
// Floor of the room and of the doorway.
const F = [-1.02, -2.7, 2.43, 2.3].map(v => v * 5000);
const floor = mesh(new Int16Array([F[0], F[1], 0, F[2], F[1], 0, F[2], F[3], 0, F[0], F[3], 0]), new Int8Array([0, 0, 127, 0, 0, 127, 0, 0, 127, 0, 0, 127]), new Uint8Array(12), new Uint32Array([0, 1, 2, 0, 2, 3]));
const ring = (() => { const p = [], n = [], i = []; for (let k = 0; k < 40; k++) { const a = k * Math.PI / 20; for (const r of [.10, .13]) { p.push(r * Math.cos(a) * 5000, r * Math.sin(a) * 5000, 20); n.push(0, 0, 127); } const q = 2 * k, w = (q + 2) % 80; i.push(q, q + 1, w + 1, q, w + 1, w); } return { v: mesh(new Int16Array(p), new Int8Array(n), new Uint8Array(n.length).fill(30), new Uint32Array(i)), n: i.length }; })();

const SHADE = 2048, shade = gl.createTexture(), frame = gl.createFramebuffer();
gl.bindTexture(gl.TEXTURE_2D, shade); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SHADE, SHADE);
for (const [k, v] of [[gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
gl.bindFramebuffer(gl.FRAMEBUFFER, frame); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shade, 0);
gl.bindFramebuffer(gl.FRAMEBUFFER, null);
const LIGHT = [.75, .35, 2.38];
const lamp = times(perspective(2.55, 1, .25, 6), lookAt(LIGHT, [LIGHT[0], LIGHT[1], 0], [0, 1, 0]));

// ---------------------------------------------------------------- poses
// Two films of the same room: the first visit, then the test of the motors.
const legs = TWIN.results.legs, films = {
  setup: { track: new Int16Array(bytes(SCAN.track)), moving: SCAN.moving, fps: SCAN.fps, last: SCAN.frames - 1 },
  motors: { track: new Int16Array(bytes(TWIN.track)), moving: TWIN.moving, fps: TWIN.fps, last: TWIN.frames - 1 } };
let mode = 'setup', { track, moving, fps, last } = films.setup;
const robots = new Set(TWIN.parts.filter(p => p.robot).map(p => p.body));
const pose = TWIN.still.map(p => p.slice()), matrix = pose.map(place);
let time = 0, playing = false, stop = last, target = null, path = null, live = null, travelled = 0, view = 'room', selected = null, dirty = true;
function setPose(t) {
  const a = Math.floor(t), b = Math.min(last, a + 1), k = t - a, m = moving.length;
  moving.forEach((body, i) => {
    const p = (a * m + i) * 7, q = (b * m + i) * 7, v = [];
    for (let j = 0; j < 7; j++) v.push((track[p + j] * (1 - k) + track[q + j] * k) / (j < 3 ? 5000 : 30000));
    const n = Math.hypot(v[3], v[4], v[5], v[6]); for (let j = 3; j < 7; j++) v[j] /= n;
    pose[body] = v; matrix[body] = place(v);
  });
}
function replay(t) { time = Math.max(0, Math.min(last, t)); setPose(time); path = target = live = null; dirty = true; }
const where = () => pose[TWIN.nano].slice(0, 2);
function moveTo(x, y) {
  const [a, b] = where();
  for (const body of robots) { pose[body][0] += x - a; pose[body][1] += y - b; matrix[body] = place(pose[body]); }
  dirty = true;
}

// ---------------------------------------------------------------- where Nano fits
// First visit: the map Nano saved. Motors: the map computed from the room itself.
const maps = { motors: TWIN.free, setup: { rows: SCAN.grid.stand, shape: SCAN.grid.shape, cell: SCAN.grid.cell, lo: SCAN.grid.lo.map(v => v + SCAN.grid.cell / 2) } };
let map = maps.setup; const open = (i, j) => map.rows[i]?.[j] === '1';
const cellOf = ([x, y]) => [Math.round((x - map.lo[0]) / map.cell), Math.round((y - map.lo[1]) / map.cell)];
const pointOf = ([i, j]) => [i * map.cell + map.lo[0], j * map.cell + map.lo[1]];
function nearest(c, reach) {
  let best = null, d = reach;
  for (let i = 0; i < map.shape[0]; i++) for (let j = 0; j < map.shape[1]; j++) if (open(i, j)) { const e = Math.hypot(i - c[0], j - c[1]) * map.cell; if (e <= d) { d = e; best = [i, j]; } }
  return best;
}
function route(from, to) {
  const W = map.shape[1], start = nearest(cellOf(from), .5), goal = nearest(cellOf(to), .12);
  if (!start || !goal) return null;
  const cost = new Map([[start[0] * W + start[1], 0]]), back = new Map(), todo = [[0, start]], done = new Set();
  while (todo.length) {
    let k = 0; for (let i = 1; i < todo.length; i++) if (todo[i][0] < todo[k][0]) k = i;
    const [, c] = todo.splice(k, 1)[0], id = c[0] * W + c[1];
    if (done.has(id)) continue; done.add(id);
    if (c[0] === goal[0] && c[1] === goal[1]) {
      const p = [c]; let i = id; while (back.has(i)) { i = back.get(i); p.push([Math.floor(i / W), i % W]); }
      return [from, ...p.reverse().map(pointOf)];
    }
    for (let x = -1; x < 2; x++) for (let y = -1; y < 2; y++) {
      if (!x && !y || !open(c[0] + x, c[1] + y) || !open(c[0] + x, c[1]) || !open(c[0], c[1] + y)) continue;
      const n = [c[0] + x, c[1] + y], i = n[0] * W + n[1];
      let tight = 0; for (const [u, v] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) tight += !open(n[0] + u, n[1] + v);
      const g = cost.get(id) + Math.hypot(x, y) * (1 + .5 * tight);
      if (g < (cost.get(i) ?? Infinity)) { cost.set(i, g); back.set(i, id); todo.push([g + Math.hypot(n[0] - goal[0], n[1] - goal[1]), n]); }
    }
  }
  return null;
}
function send(p) {
  playing = false; button();
  if (mode === 'setup' && time < SCAN.stages.at(-1).frame && !live) { $('#state').textContent = 'Nano n’a pas encore sa carte. Attendre la fin de la mise en service.'; return false; }
  if (mode === 'motors') mapRun(Infinity);
  const way = route(where(), p);
  if (!way) { $('#state').textContent = mode === 'setup' ? 'Sur sa carte, Nano ne tient pas ici avec 4 cm de marge.' : 'Nano ne tient pas ici avec 2 cm de marge. Choisir un autre endroit.'; return false; }
  const length = [0]; for (let i = 1; i < way.length; i++) length.push(length[i - 1] + Math.hypot(way[i][0] - way[i - 1][0], way[i][1] - way[i - 1][1]));
  path = { way, length, total: length.at(-1) }; travelled = 0; target = way.at(-1); live ??= new FUSION.Cloud(whole, time); if (mode === 'motors') figures(null);
  document.querySelectorAll('#legs button').forEach(b => b.setAttribute('aria-pressed', false));
  $('#state').textContent = `Nano part à ${fr(path.total, 2)} m, à 15 cm/s.`; dirty = true; return true;
}

// ---------------------------------------------------------------- camera
const HOME = { at: [.5, .1, .5], turn: -50, tilt: 42, far: 6 }, orbit = { ...HOME, at: [...HOME.at] };
const TOP = { at: [.70, .25, 0], turn: -90, tilt: 89.5, far: 5.6 };
let eye, sight, up, fov, frameBox = [0, 0, 1, 1];
// Where a camera of Nano is now, and where it looks.
function aim(k) {
  const m = matrix[ids[k.body]], turned = v => [0, 1, 2].map(i => m[i] * v[0] + m[4 + i] * v[1] + m[8 + i] * v[2]);
  const at = turned(k.eye).map((v, i) => v + m[12 + i]), look = unit(turned(k.look));
  return { at, look, up: turned([0, 0, 1]) };
}
// Sets the point of view and returns its matrix.
function camera(name, ratio) {
  const k = NANO.cameras[name];
  if (k) {
    const a = aim(k); eye = a.at; up = a.up; sight = eye.map((v, i) => v + a.look[i]); fov = k.fov[1] * Math.PI / 180;
    return times(perspective(fov, k.ratio, k.near, 30), lookAt(eye, sight, up));
  }
  up = [0, 0, 1]; fov = .85;
  const a = orbit.turn * Math.PI / 180, b = orbit.tilt * Math.PI / 180, far = orbit.far * Math.max(1, 1.15 / ratio);
  sight = orbit.at; eye = [sight[0] + far * Math.cos(b) * Math.cos(a), sight[1] + far * Math.cos(b) * Math.sin(a), sight[2] + far * Math.sin(b)];
  return times(perspective(fov, ratio, .03, 30), lookAt(eye, sight, up));
}
// A wall facing away from the viewer is left out, as in a doll's house. What hangs on it goes too.
const ROOM = [.7, .3];
function hidden(part, name) {
  if (NANO.cameras[name]) return false;
  if (part.wall) {
    const [a, b] = part.wall, c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], thin = b[0] - a[0] < b[1] - a[1] ? 0 : 1;
    const inside = Math.sign(ROOM[thin] - c[thin]);
    return (eye[thin] - (inside > 0 ? b[thin] : a[thin])) * inside < 0 && b[2] > .3;
  }
  return ['fenetre', 'rideau'].includes(part.name) && eye[0] < -1 || part.name === 'porte' && eye[0] < -.7;
}

// ---------------------------------------------------------------- drawing
function shapes(at, room, own) {
  gl.bindVertexArray(solids);
  for (const p of things) if (!room || !hidden(p, room)) {
    if (at.glow) gl.uniform1f(at.glow, selected === p.body ? 1 : 0);
    if (at.id) gl.uniform1f(at.id, p.body);
    gl.uniformMatrix4fv(at.body, false, matrix[p.body]); gl.drawElements(gl.TRIANGLES, p.count, gl.UNSIGNED_INT, p.first * 4);
  }
  if (at.glow) gl.uniform1f(at.glow, 0);
  if (at.id) gl.uniform1f(at.id, 255);
  gl.bindVertexArray(skin);
  for (const p of nano.parts) if (!own || !p.camera) { gl.uniformMatrix4fv(at.body, false, matrix[ids[p.name]]); gl.drawArrays(gl.TRIANGLES, p.first, p.count); }
}
const COLOURS = { v01: [.03, .36, .66], v02: [.04, .48, .46] }, LENGTH = { v01: 1.1, v02: .35 };
const echoes = gl.createVertexArray(), echoPoints = gl.createBuffer();
gl.bindVertexArray(echoes); gl.bindBuffer(gl.ARRAY_BUFFER, echoPoints); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null);
// What the LiDAR meets: every object, then Nano's own frame once for all.
const solidsOf = things.map((p, key) => ({ key, body: p.body, count: p.count, vertex: i => { const k = 3 * index[p.first + i]; return [position[k] / 5000, position[k + 1] / 5000, position[k + 2] / 5000]; } }));
LIDAR.mask(nano.parts.filter(p => p.name === 'base' && p.label !== 'V05').flatMap(p => LIDAR.slice(p.count, i => { const k = 3 * (p.first + i); return [nano.position[k] / 5000, nano.position[k + 1] / 5000, nano.position[k + 2] / 5000]; }, null, LIDAR.HEIGHT)));
let turnOfV05;
const scanNow = () => LIDAR.scan(matrix[TWIN.nano], solidsOf.map(b => ({ ...b, matrix: matrix[b.body] })));
// ---------------------------------------------------------------- fusion of V05 and V01
const small = gl.createFramebuffer(), pixels = new Uint8Array(FUSION.W * FUSION.H * 4);
gl.bindFramebuffer(gl.FRAMEBUFFER, small);
for (const [slot, format] of [[gl.COLOR_ATTACHMENT0, gl.RGBA8], [gl.DEPTH_ATTACHMENT, gl.DEPTH_COMPONENT24]]) { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorage(gl.RENDERBUFFER, format, FUSION.W, FUSION.H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, slot, gl.RENDERBUFFER, r); }
gl.bindFramebuffer(gl.FRAMEBUFFER, null);
const cloudPoints = gl.createBuffer(), cloudShape = gl.createVertexArray();
gl.bindVertexArray(cloudShape); gl.bindBuffer(gl.ARRAY_BUFFER, cloudPoints);
for (const k of [0, 1]) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, 3, gl.FLOAT, false, 24, 12 * k); }
gl.bindVertexArray(null);
// One depth image of V01 at the present pose. Nano knows its own shape and leaves it out.
function depthPoints(seed) {
  const a = aim(NANO.cameras.v01), right = unit(cross(a.look, a.up)), top = cross(right, a.look), v = FUSION.FOV[1] * Math.PI / 180;
  gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.bindFramebuffer(gl.FRAMEBUFFER, small); gl.viewport(0, 0, FUSION.W, FUSION.H); wipe([0, 0, 0]);
  gl.useProgram(depth.p); gl.uniformMatrix4fv(depth.at.camera, false, times(perspective(v, Math.tan(FUSION.FOV[0] * Math.PI / 360) / Math.tan(v / 2), NANO.cameras.v01.near, 12), lookAt(a.at, a.at.map((p, i) => p + a.look[i]), a.up)));
  shapes(depth.at, 'v01', true); gl.readPixels(0, 0, FUSION.W, FUSION.H, gl.RGBA, gl.UNSIGNED_BYTE, pixels); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  return FUSION.unproject(pixels, a, right, top, seed);
}
function observe(cloud, when, seed, withDepth) {
  cloud.add('C', scanNow().echoes.map(e => [e.x, e.y, LIDAR.HEIGHT]), when);
  if (withDepth) cloud.add('V', depthPoints(seed), when);
}
// The map of the whole run, built a little at a time after the page has opened.
const whole = new FUSION.Cloud(); let mapped = 0;
function mapRun(budget) {
  if (mode !== 'motors' || mapped > last) return;
  const until = performance.now() + budget;
  while (mapped <= last && performance.now() < until) { setPose(mapped); observe(whole, mapped, mapped, mapped % 6 === 0); mapped++; }
  setPose(time); if (mapped > last) dirty = true;
}
const recorded = (() => { const data = new Float32Array(PLAN.points.length * 6); PLAN.points.forEach((p, i) => data.set([p.x, p.y, p.z, ...(p.sensor === 'C' ? [.11, .22, .41] : FUSION.tint(p.z))], 6 * i)); return { points: () => ({ data, list: PLAN.points }) }; })();
function known() {
  if (mode === 'setup') { const n = PLAN.upTo(time); return { cloud: recorded, n, list: PLAN.points.slice(0, n) }; }
  const cloud = live ?? whole, n = live ? cloud.points().list.length : cloud.upTo(time);
  return { cloud, n, list: cloud.points().list.slice(0, n) };
}
let sent;
function mapPicture(x, y, w, h) {
  const { cloud, n } = known(), look = camera('fusion', w / h), { data } = cloud.points();
  gl.viewport(x, y, w, h);
  gl.useProgram(paint.p); const u = paint.at; gl.uniformMatrix4fv(u.camera, false, look); gl.uniformMatrix4fv(u.lamp, false, lamp); gl.uniform3fv(u.light, LIGHT); gl.uniform1i(u.shade, 0); gl.uniform1f(u.ground, 0); gl.uniform1f(u.glow, 0);
  gl.bindVertexArray(skin); for (const p of nano.parts) { gl.uniformMatrix4fv(u.body, false, matrix[ids[p.name]]); gl.drawArrays(gl.TRIANGLES, p.first, p.count); }
  // Lines on the floor every 50 cm.
  const grid = []; for (let k = -6; k <= 5; k++) grid.push(k / 2, -3, 0, k / 2, 2.5, 0); for (let k = -6; k <= 5; k++) grid.push(-3, k / 2, 0, 2.5, k / 2, 0);
  gl.useProgram(line.p); gl.uniformMatrix4fv(line.at.camera, false, look); gl.uniform3fv(line.at.tint, [.84, .87, .89]); gl.bindVertexArray(beam); gl.bindBuffer(gl.ARRAY_BUFFER, beamPoints); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(grid), gl.DYNAMIC_DRAW); gl.drawArrays(gl.LINES, 0, grid.length / 3);
  gl.useProgram(dots.p); gl.uniformMatrix4fv(dots.at.camera, false, look); gl.uniform1f(dots.at.size, .036 * h / 2 / Math.tan(fov / 2)); gl.bindVertexArray(cloudShape);
  if (sent !== data) { gl.bindBuffer(gl.ARRAY_BUFFER, cloudPoints); gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW); sent = data; }
  gl.drawArrays(gl.POINTS, 0, n);
}
function beams(look) {
  gl.useProgram(line.p); gl.uniform1f(line.at.dot, 3 * Math.min(devicePixelRatio, 2)); gl.uniformMatrix4fv(line.at.camera, false, look); gl.bindVertexArray(beam); gl.bindBuffer(gl.ARRAY_BUFFER, beamPoints);
  for (const [name, k] of Object.entries(NANO.cameras)) {
    const a = aim(k), r = unit(cross(a.look, a.up)), t = cross(r, a.look), L = LENGTH[name], h = Math.tan(k.fov[1] * Math.PI / 360), w = h * k.ratio;
    const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) => a.at.map((v, i) => v + L * (a.look[i] + x * w * r[i] + y * h * t[i])));
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(c.flatMap((p, i) => [...a.at, ...p, ...p, ...c[(i + 1) % 4]])), gl.DYNAMIC_DRAW);
    gl.uniform3fv(line.at.tint, COLOURS[name]); gl.drawArrays(gl.LINES, 0, 16);
  }
  gl.bindVertexArray(echoes); gl.bindBuffer(gl.ARRAY_BUFFER, echoPoints);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(turnOfV05.echoes.flatMap(e => [e.x, e.y, LIDAR.HEIGHT])), gl.DYNAMIC_DRAW);
  gl.uniform3fv(line.at.tint, [.73, .22, .08]); gl.disable(gl.DEPTH_TEST); gl.drawArrays(gl.POINTS, 0, turnOfV05.echoes.length); gl.enable(gl.DEPTH_TEST);
}
// One picture of the scene, in a rectangle of the canvas.
function picture(name, x, y, w, h) {
  const look = camera(name, w / h), own = !!NANO.cameras[name];
  gl.viewport(x, y, w, h); gl.useProgram(paint.p); const u = paint.at;
  gl.uniformMatrix4fv(u.camera, false, look); gl.uniformMatrix4fv(u.lamp, false, lamp); gl.uniform3fv(u.light, LIGHT);
  gl.uniform1i(u.shade, 0); gl.uniform1f(u.ground, 0); shapes(u, name, own);
  gl.uniform1f(u.ground, 1); gl.uniformMatrix4fv(u.body, false, place([0, 0, 0, 1, 0, 0, 0])); gl.bindVertexArray(floor); gl.drawElements(gl.TRIANGLES, 6, gl.UNSIGNED_INT, 0);
  if (own) return;
  if (target) { gl.uniform1f(u.ground, 0); gl.uniform1f(u.glow, 1); gl.uniformMatrix4fv(u.body, false, place([...target, .003, 1, 0, 0, 0])); gl.bindVertexArray(ring.v); gl.drawElements(gl.TRIANGLES, ring.n, gl.UNSIGNED_INT, 0); }
  beams(look);
}
const wipe = c => { gl.clearColor(...c, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); };
const radar = $('#radar'), feeds = [...document.querySelectorAll('[data-feed]')].map(c => ({ name: c.dataset.feed, c, to: c.getContext('2d') }));
function draw() {
  const box = canvas.getBoundingClientRect(), scale = Math.min(devicePixelRatio, 2), w = Math.round(box.width * scale), h = Math.round(box.height * scale);
  if (!w || !h) return;
  if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
  gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE);
  gl.bindFramebuffer(gl.FRAMEBUFFER, frame); gl.viewport(0, 0, SHADE, SHADE); gl.clear(gl.DEPTH_BUFFER_BIT);
  gl.useProgram(dark.p); gl.uniformMatrix4fv(dark.at.camera, false, lamp); shapes(dark.at);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  turnOfV05 = scanNow();
  // What each camera sees, copied to its own small picture.
  for (const f of feeds) {
    if (!f.c.clientWidth) continue;
    const a = Math.min(w, Math.round(f.c.clientWidth * scale)), b = Math.round(a / (NANO.cameras[f.name]?.ratio ?? 16 / 9));
    if (!a) continue;
    if (f.c.width !== a || f.c.height !== b) { f.c.width = a; f.c.height = b; }
    if (f.name === 'plan') { PLAN.draw(f.to, a, b, time, where(), false); continue; }
    if (f.name === 'v05') { LIDAR.plot(f.to, a, b, turnOfV05, false); continue; }
    if (f.name === 'fusion') { wipe([1, 1, 1]); mapPicture(0, 0, a, b); f.to.drawImage(canvas, 0, h - b, a, b, 0, 0, a, b); continue; }
    wipe([.86, .85, .83]); picture(f.name, 0, 0, a, b); f.to.drawImage(canvas, 0, h - b, a, b, 0, 0, a, b);
  }
  $('#legend').hidden = view !== 'fusion';
  radar.hidden = view !== 'v05' && view !== 'plan';
  if (!radar.hidden) { if (radar.width !== w || radar.height !== h) { radar.width = w; radar.height = h; } if (view === 'plan') PLAN.draw(radar.getContext('2d'), w, h, time, where(), true); else LIDAR.plot(radar.getContext('2d'), w, h, turnOfV05, true); return; }
  const k = NANO.cameras[view], a = k ? Math.min(w, Math.round(h * k.ratio)) : w, b = k ? Math.round(a / k.ratio) : h;
  frameBox = [(w - a) / 2 / w, (h - b) / 2 / h, a / w, b / h];
  if (view === 'fusion') {
    wipe([1, 1, 1]); mapPicture(0, 0, w, h); const { list } = known(), c = list.reduce((n, p) => n + (p.sensor === 'C'), 0);
    $('#counts').textContent = mode === 'setup' || mapped > last ? `${fr(c)} points du C1 · ${fr(list.length - c)} points de V01` : 'Calcul de la carte…'; return;
  }
  wipe(k ? [.09, .09, .09] : [.925, .918, .902]);
  if (k) { gl.enable(gl.SCISSOR_TEST); gl.scissor((w - a) >> 1, (h - b) >> 1, a, b); wipe([.86, .85, .83]); gl.disable(gl.SCISSOR_TEST); }
  picture(view, (w - a) >> 1, (h - b) >> 1, a, b);
}
// The object seen at a point of the view, or null for the floor, the walls and Nano.
function objectAt(x, y) {
  const box = canvas.getBoundingClientRect(), w = canvas.width, h = canvas.height, rgba = new Uint8Array(4);
  const [l, , a, b] = frameBox, W = Math.round(a * w), H = Math.round(b * h);
  wipe([0, 0, 0]); gl.viewport(Math.floor(l * w), (h - H) >> 1, W, H);
  gl.useProgram(pick.p); gl.uniformMatrix4fv(pick.at.camera, false, camera(view, W / H)); shapes(pick.at, view, !!NANO.cameras[view]);
  gl.readPixels(Math.round((x - box.left) / box.width * w), Math.round((1 - (y - box.top) / box.height) * h), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, rgba);
  draw(); return TWIN.objects.find(o => o.body === rgba[0]) ?? null;
}
function floorAt(x, y) {
  const box = canvas.getBoundingClientRect(), z = unit(sub(sight, eye)), r = unit(cross(z, up)), t = cross(r, z), k = Math.tan(fov / 2);
  const [l, o, a, b] = frameBox, W = a * box.width, H = b * box.height, px = x - box.left - l * box.width, py = y - box.top - o * box.height;
  if (px < 0 || py < 0 || px > W || py > H) return null;
  const u = (px / W * 2 - 1) * k * W / H, v = (1 - py / H * 2) * k;
  const d = z.map((c, i) => c + r[i] * u + t[i] * v);
  return d[2] < -.01 ? [eye[0] - d[0] * eye[2] / d[2], eye[1] - d[1] * eye[2] / d[2]] : null;
}

// ---------------------------------------------------------------- panel
const TEXT = {
  trajet: ['Entrer', 'Nano passe la porte et rejoint la commode sans rien toucher.'],
  approche: ['Se placer', 'Nano recule jusqu’à la hauteur du cube bleu.'],
  poussee: ['Pousser', 'Le socle pousse le cube, qui pousse les marches et l’arche.'],
  recul: ['S’écarter', 'Nano quitte le cube et revient au centre.'] };
const begin = i => i ? legs[i - 1].frames : 0, end = i => Math.min(last, legs[i].frames - 1);
const legAt = t => { const i = legs.findIndex((l, k) => t <= end(k)); return i < 0 ? legs.length - 1 : i; };
const rows = (box, list) => box.replaceChildren(...list.map(([a, b]) => { const d = document.createElement('div'), t = document.createElement('dt'), v = document.createElement('dd'); t.textContent = a; v.textContent = b; d.append(t, v); return d; }));
const labels = Object.fromEntries(TWIN.objects.map(o => [o.name, o.label]));
let shown;
// Steps of the first visit, then what the saved map is worth.
const steps = SCAN.stages.map((s, i) => { const b = document.createElement('button'), t = document.createElement('span'), x = document.createElement('span'); t.textContent = `${Math.floor(s.seconds / 60)}:${String(Math.floor(s.seconds % 60)).padStart(2, '0')}`; x.textContent = s.text; b.append(t, x); b.onclick = () => { replay(s.frame); stop = last; playing = i < SCAN.stages.length - 1; button(); }; const li = document.createElement('li'); li.append(b); $('#steps').append(li); return b; });
function visit() {
  const i = SCAN.stages.findLastIndex(s => s.frame <= time), n = known().list, r = SCAN.results, end = i === SCAN.stages.length - 1;
  if (shown !== `s${i}`) { shown = `s${i}`; steps.forEach((b, k) => { b.setAttribute('aria-current', k === i ? 'step' : 'false'); b.className = k < i ? 'past' : ''; }); const box = $('#steps'), b = steps[i]; box.scrollTop = b.offsetTop - box.offsetTop - box.clientHeight / 2; if (end) $('#state').textContent = 'Carte enregistrée. Toucher le sol pour y envoyer Nano.'; else $('#state').textContent = ''; $('#download').hidden = !end; }
  rows($('#figures'), end ? [['Durée', `${Math.floor(r.seconds / 60)} min ${Math.round(r.seconds % 60)} s`], ['Trajet', `${fr(r.metres, 1)} m, ${r.stops} arrêts`], ['Contact avec un objet', Object.keys(r.contacts).length ? 'Oui' : 'Aucun'], ['Sol accessible vu', `${fr(r.floor, 1)} m²`], ['Erreur de position', `${fr(r.position.median)} mm, ${fr(r.position.max)} max`], ['Meubles couverts', `${fr(r.furniture)} %`]]
    : [['Points de contour', fr(n.reduce((s, p) => s + (p.sensor === 'C'), 0))], ['Points de hauteur', fr(n.reduce((s, p) => s + (p.sensor === 'V'), 0))], ['Erreur de position', `${fr(PLAN.error[Math.min(PLAN.error.length - 1, Math.round(time))] / 100)} mm`]]);
}
{
  const r = SCAN.results, body = $('#proof tbody');
  for (const [a, b] of [['Places jugées libres à tort', `${fr(r.stand.wrong)} sur ${fr(r.stand.found)}`], ['Places possibles retrouvées', `${fr(100 * r.stand.both / r.stand.true)} %`], ['Écart médian du contour, C1', `${fr(r.c1.median)} mm`], ['Écart médian des hauteurs, V01', `${fr(r.v01.median)} mm`], ['Position retrouvée après un redémarrage au hasard', `${r.locate.good} sur ${r.locate.tests}`]]) { const t = document.createElement('tr'), h = document.createElement('th'), d = document.createElement('td'); h.scope = 'row'; h.textContent = a; d.textContent = b; t.append(h, d); body.append(t); }
}
function setMode(next) {
  mode = next; ({ track, moving, fps, last } = films[mode]); map = maps[mode]; stop = last; playing = false; button();
  TWIN.still.forEach((p, b) => { pose[b] = p.slice(); matrix[b] = place(p); }); shown = null;
  document.querySelectorAll('[data-mode]').forEach(b => b.setAttribute('aria-pressed', b.dataset.mode === mode));
  document.querySelectorAll('[data-only]').forEach(e => { e.hidden = e.dataset.only !== mode; });
  if (view === 'plan' && mode === 'motors' || view === 'v02' && mode === 'setup') { view = 'room'; document.querySelectorAll('.switches [data-view]').forEach(o => o.setAttribute('aria-pressed', o.dataset.view === view)); }
  $('#cursor').max = last; $('#state').textContent = ''; replay(0);
}
document.querySelectorAll('[data-mode]').forEach(b => b.onclick = () => { setMode(b.dataset.mode); history.replaceState(null, '', mode === 'motors' ? '#moteurs' : location.pathname + location.search); });
function figures(i) {
  if (shown === i && i !== null) return; shown = i;
  if (i === null) return rows($('#figures'), []);
  const l = legs[i], c = Object.entries(l.contacts);
  $('#state').textContent = TEXT[l.name][1];
  document.querySelectorAll('#legs button').forEach((b, k) => b.setAttribute('aria-pressed', k === i));
  rows($('#figures'), [['Durée', `${fr(l.seconds, 1)} s`], ['Contacts', c.length ? c.map(([n, f]) => `${labels[n]} · ${fr(f)} N max`).join(', ') : 'Aucun'],
    ['Écart au trajet', `${fr(l.error, 1)} mm max`], ['Couple des roues', `${fr(l.wheels * 100)} % du nominal`], ['Couple du bras', `${fr(l.arm * 100)} % du nominal`]]);
}
legs.forEach((l, i) => { const b = document.createElement('button'); b.textContent = TEXT[l.name][0]; b.onclick = () => { replay(begin(i)); stop = end(i); playing = true; button(); }; $('#legs').append(b); });
function button() { $('#play').textContent = playing ? 'Pause' : 'Lire'; }
$('#play').onclick = () => { if (!playing) { if (path || target || time >= last) replay(time >= last ? 0 : time); stop = last; } playing = !playing; button(); };
$('#cursor').oninput = e => { playing = false; button(); replay(+e.target.value); };
for (const o of [...TWIN.objects].sort((a, b) => a.label.localeCompare(b.label, 'fr', { numeric: true }))) $('#object').add(new Option(o.label, o.body));
const choose = o => {
  $('#object').value = o?.body ?? ''; selected = o?.body ?? null; dirty = true;
  rows($('#about'), o ? [['Dimensions', o.size.map(v => fr(v * 100, v < .1 ? 1 : 0)).join(' × ') + ' cm'], ['Masse estimée', o.mass ? (o.mass < 1 ? `${fr(o.mass * 1000)} g` : `${fr(o.mass, 1)} kg`) : 'Sans objet'], ['Dans la simulation', o.mass ? 'Mobile' : 'Fixe']] : []);
};
$('#object').onchange = e => choose(TWIN.objects.find(o => o.body === +e.target.value));
document.querySelectorAll('[data-view]').forEach(b => b.onclick = () => {
  view = b.dataset.view; if (view === 'room' || view === 'top') { const v = view === 'top' ? TOP : HOME; Object.assign(orbit, v, { at: [...v.at] }); }
  document.querySelectorAll('.switches [data-view]').forEach(o => o.setAttribute('aria-pressed', o.dataset.view === view)); dirty = true;
});

// ---------------------------------------------------------------- pointer
const fingers = new Map(); let moved = 0, spread = 0;
const zoom = k => { orbit.far = Math.max(1.4, Math.min(9, orbit.far * k)); dirty = true; };
const turn = (x, y) => { if (NANO.cameras[view] || view === 'v05' || view === 'plan') return; orbit.turn -= x; orbit.tilt = Math.max(8, Math.min(89.5, orbit.tilt + y)); dirty = true; };
canvas.onpointerdown = e => { canvas.setPointerCapture(e.pointerId); if (!fingers.size) moved = 0; fingers.set(e.pointerId, [e.clientX, e.clientY]); spread = 0; };
canvas.onpointermove = e => {
  const p = fingers.get(e.pointerId); if (!p) return;
  const x = e.clientX - p[0], y = e.clientY - p[1]; fingers.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.hypot(x, y);
  if (fingers.size === 2) { const [a, b] = [...fingers.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (spread) zoom(spread / d); spread = d; moved = 99; } else turn(x * .35, y * .3);
};
canvas.onpointerup = e => { const one = fingers.size === 1; fingers.delete(e.pointerId); spread = 0; if (one && moved < 6 && view !== 'v05' && view !== 'plan') { const o = view !== 'fusion' && objectAt(e.clientX, e.clientY), p = !o && floorAt(e.clientX, e.clientY); if (o) choose(o); else if (p) send(p); } };
canvas.onpointercancel = e => { fingers.delete(e.pointerId); };
canvas.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(e.deltaY * .0012)); }, { passive: false });
canvas.onkeydown = e => { const k = { ArrowLeft: [-6, 0], ArrowRight: [6, 0], ArrowUp: [0, 5], ArrowDown: [0, -5] }[e.key]; if (k) { e.preventDefault(); turn(...k); } if (e.key === '+') zoom(.9); if (e.key === '-') zoom(1.1); };
new ResizeObserver(() => { dirty = true; }).observe(canvas);

let before = performance.now(), looked = 0, turns = 0;
function tick(now) {
  const dt = Math.min(.1, (now - before) / 1000); before = now;
  if (playing) { const t = time + dt * fps * (mode === 'setup' ? pace : 1); replay(Math.min(t, stop)); if (t >= stop) { playing = false; button(); } }
  else if (path) {
    travelled = Math.min(path.total, travelled + .15 * dt);
    let i = 1; while (i < path.way.length - 1 && path.length[i] < travelled) i++;
    const a = path.way[i - 1], b = path.way[i], s = path.length[i] - path.length[i - 1], k = s ? (travelled - path.length[i - 1]) / s : 1;
    moveTo(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k);
    if (mode === 'motors' && now - looked > 100) { looked = now; turns++; observe(live, time + turns / 1e6, turns, turns % 5 === 0); }
    if (travelled >= path.total) { path = null; $('#state').textContent = 'Nano est arrivé.'; }
  }
  if (!path) mapRun(8);
  if (dirty) {
    dirty = false; draw(); $('#cursor').value = time;
    $('#time').textContent = `${fr(time / fps, 1)} / ${fr(last / fps, 1)} s`;
    if (mode === 'setup') { if (!target) visit(); } else if (!target) figures(legAt(time));
  }
  requestAnimationFrame(tick);
}
const menu = $('.site-nav'), here = $('.site-nav .cur'); menu.scrollLeft = here.offsetLeft - menu.offsetLeft - 90;
let pace = 1; $('#pace').onclick = () => { pace = pace === 1 ? 4 : 1; $('#pace').textContent = `× ${pace}`; $('#pace').setAttribute('aria-pressed', pace > 1); };
setMode(location.hash === '#moteurs' ? 'motors' : 'setup'); requestAnimationFrame(tick);
// Share of a camera's picture taken by Nano itself.
function masked(name) {
  const w = 400, h = Math.round(w / NANO.cameras[name].ratio), rgba = new Uint8Array(w * h * 4);
  wipe([0, 0, 0]); gl.viewport(0, 0, w, h); gl.useProgram(pick.p); gl.uniformMatrix4fv(pick.at.camera, false, camera(name, 1)); shapes(pick.at, name, true);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, rgba); dirty = true;
  let n = 0; for (let i = 0; i < rgba.length; i += 4) n += rgba[i] === 255; return n / w / h;
}
window.twin = { setMode, put: (name, p) => { pose[ids[name]] = p; matrix[ids[name]] = place(p); dirty = true; }, masked, known: () => { mapRun(Infinity); return known().list; }, scan: scanNow, orbit, redraw: () => { dirty = true; }, aim: n => aim(NANO.cameras[n]), pose: n => pose[TWIN.parts.find(p => p.name === n).body], send, where, replay, get arrived() { return !path; } };
})();
