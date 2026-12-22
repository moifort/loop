// Orbit view of Nano S, folded, unfolded or arm raised, in the line style of the other sheets.
// Solids are drawn white into an offscreen buffer (normal, part, depth). Lines come from the jumps
// in that buffer, as trace() does in gen_views.py. Dimensions and marks are an SVG laid over it.
// Drawing axes, in mm: X to the right of the front view, Y away from the viewer, Z up.
(()=>{
const fig=document.querySelector('#plan-3d'),view=fig.querySelector('.viewport'),canvas=fig.querySelector('canvas'),svg=fig.querySelector('svg.art');
const gl=canvas.getContext('webgl2',{alpha:true,antialias:false,depth:false,preserveDrawingBuffer:true});
if(!gl||typeof PLAN3D==='undefined'){fig.textContent='La vue 3D demande un navigateur avec WebGL 2.';return}

const D=PLAN3D,BX=325,BY=135,DEPTH=2600,MAX=14;
const VIEWS={face:[0,0],side:[90,0],iso:[38,22],top:[0,89.9]};
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),ramp=(v,a,b)=>{const t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t)};
const add=(a,b,k=1)=>a.map((v,i)=>v+k*b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];

// ---------------------------------------------------------------- poses
// One course runs through the three poses, in the order of cyclePose() in nano-s.html:
// 0 folded, 1 the S is up, 2 the arm is out, 3 the arm is raised.
const STOPS={folded:0,rest:2,raised:3},A=Object.fromEntries(Object.entries(D.poses).map(([n,p])=>[n,p.angles]));
const mix=(a,b,t)=>a.map((v,i)=>v+t*(b[i]-v)),rotate=(x,y,deg)=>{const a=deg*Math.PI/180,c=Math.cos(a),s=Math.sin(a);return[x*c-y*s,x*s+y*c]};
let course=STOPS.rest,frames,joints,J,tilted,bend;
function setPose(q){
  course=q;
  const lift=ramp(q,0,1),reach=ramp(q,1,2),up=ramp(q,2,3),late=ramp(reach,.15,1);
  let[,a,b,,,]=mix(mix(A.folded,A.rest,reach),A.raised,up);
  const [,,,,roll,jaw]=mix(A.folded,A.rest,late),tool=b+mix([A.folded[3]-A.folded[2]],[0],late)[0];
  // Simulator axes, X to the left of the front view, until the last step of each frame.
  const spin=(v,deg)=>{const[x,z]=rotate(v[0],v[2],deg);return[x,v[1],z]};
  const shoulder=[0,0,1245],elbow=add(shoulder,spin([380,0,0],a)),wrist=add(elbow,spin([340,0,0],b));
  const fold=([x,y,z])=>{const[v,w]=rotate(y,z-723,180*(1-lift));return[x,v,w+723]};
  const hold=(at,deg)=>v=>{const[x,y,z]=add(at,spin(v,deg));return fold([-x,y,z])};
  const hand=hold(wrist,tool),wristRoll=([x,y,z])=>{const[v,w]=rotate(y,z,roll);return hand([x,v,w])};
  // Moving jaw about its own hinge, Rodrigues' formula.
  const hinge=D.hinge,n=[0,-1,0],t=jaw*Math.PI/180,c=Math.cos(t),s=Math.sin(t);
  const grip=p=>{const v=add(p,hinge,-1),x=[n[1]*v[2]-n[2]*v[1],n[2]*v[0]-n[0]*v[2],n[0]*v[1]-n[1]*v[0]],d=dot(n,v)*(1-c);return wristRoll(add(hinge,v.map((e,i)=>e*c+x[i]*s+n[i]*d)))};
  frames=[v=>v,fold,hold(shoulder,a),hold(elbow,b),hand,wristRoll,grip];
  tilted=fold;
  // Turns of the joints a cable goes round: J1, J3 in the front view, J6.
  bend={fold:180*(1-lift),arm:180-a,roll};
  const flip=([x,y,z])=>[-x,y,z];
  // Joint centres before and after the fold of the S.
  joints={J02:[-261,0,984],J03:flip(shoulder),J04:flip(elbow),J05:flip(wrist)};
  J={J01:[0,0,723],...Object.fromEntries(Object.entries(joints).map(([k,p])=>[k,fold(p)]))};
}
const near=n=>1-clamp(Math.abs(course-STOPS[n])*8,0,1);
// Value of a setting along the course, from its value in each pose.
const along=(folded,rest,raised,from=.3,to=1.7)=>mix(mix(folded,rest,ramp(course,from,to)),raised,ramp(course,2,3));

// ---------------------------------------------------------------- geometry
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
const LATTICE=1,SOLID=2,TRAY=3,WHEEL=4,MOTOR=5,SENSOR=6,CABLE=7;
const positions=[],indices=[];
let count=0;
// Class in the low three bits, part number above, frame of the pose above 256: two touching parts are parted by a line.
let part=0;
// Layers that can be hidden, besides the marks and the dimensions. The wheels belong to none.
const layerOf=n=>n==='wheel'?'':n==='tray-boards'||n==='power'?'boards':n==='motor'||n[0]==='M'?'motors':n[0]==='V'?'sensors':'frame';
const hidden=new Set(),runs=[];
function mesh(m,kind,place){
  const v=new Int16Array(bytes(m.v)),f=new Uint16Array(bytes(m.f)),n=v.length/3,out=new Float32Array(n*4),id=(++part%31)*8+kind+256*(m.frame||0);
  for(let i=0;i<n;i++){
    let p=[v[3*i]/D.scale,v[3*i+1]/D.scale,v[3*i+2]/D.scale];
    if(place)p=place(p);
    out.set(p,4*i);out[4*i+3]=id;
  }
  runs.push({layer:layerOf(m.name),n:f.length,inner:inside(m)});
  positions.push(out);indices.push(Uint32Array.from(f,i=>i+count));count+=n;
}
// M: motors, K: mounts, VX: cameras and index sensors, all inside a shell. V: sensors in the open.
const inside=m=>/^(M|K|VX)/.test(m.name),kindOf=m=>({M:MOTOR,K:MOTOR,V:SENSOR,S:LATTICE,t:TRAY,p:TRAY})[m.name[0]]||SOLID;
for(const m of D.meshes)if(!inside(m))mesh(m,kindOf(m));
// One corner of the running gear, mirrored to the others as in socle/running_gear.py: the rollers form an X.
for(const sx of[-1,1])for(const sy of[-1,1])for(const m of D.corner)mesh(m,m.name==='wheel'?WHEEL:TRAY,([x,y,z])=>[sx*(x+250),sy*y,z]);
// What sits inside comes last, for a pass of its own.
for(const m of D.meshes)if(inside(m))mesh(m,kindOf(m));
const join=(list,Type)=>{const out=new Type(list.reduce((n,a)=>n+a.length,0));let i=0;for(const a of list){out.set(a,i);i+=a.length}return out};

// Cables: a smooth line through the points of each run and the loops of the joints, then a tube.
const LOOPS=[[[0,0,723],[0,1,0],[0,0,1],[1,0,0]],[[-261,0,984],[0,1,0],[-1,0,0],[0,0,-1]]];
const RAD=Math.PI/180;
const bends={
  // Round the reducer of J1 or J2: a wide bend into a fixed leg, a U-turn that rolls by half the angle, a leg back to the hub.
  loop(n,i){
    const L=D.loop,[o,e1,e2,e3]=LOOPS[n],turn=n?0:bend.fold,R=L.r[i],f=L.fixed[i],m=L.moving[i],r=(f-m)/2,w=L.bend,from=L.phi[i],top=from+L.span+turn/2,to=from+turn,out=[];
    // An angle, a distance along the ring in mm, then the depth.
    const at=(deg,s,a)=>{const q=deg*RAD+s/R;out.push((n?frames[1]:v=>v)(add(add(add(o,e1,R*Math.cos(q)),e2,R*Math.sin(q)),e3,a)))};
    const leg=(a,b,z)=>{const c=Math.max(1,Math.round(Math.abs(b-a)/9));for(let j=1;j<c;j++)at(a+(b-a)*j/c,0,z)};
    const corner=(deg,z,out)=>{for(let j=0;j<5;j++){const q=(out?4-j:j)*Math.PI/8;at(deg,w*(1-Math.cos(q)),z+(out?-1:1)*w*(1-Math.sin(q)))}};
    corner(from,f);
    leg(from+w/R/RAD,top,f);
    for(let j=0;j<9;j++)at(top,r*Math.sin(j*Math.PI/8),(f+m)/2+r*Math.cos(j*Math.PI/8));
    leg(top,to+w/R/RAD,m);
    corner(to,m,true);
    return out;
  },
  // J3: a free loop between the arm and the cheek of S3, from the table of nano_harness.py, a little aside for each cable.
  slack(aside,y){
    const T=D.slack,q=clamp((bend.arm-T.from)/T.step,0,T.lines.length-1.001),i=Math.floor(q),p=T.lines[i].map((v,j)=>mix(v,T.lines[i+1][j],q-i));
    return p.map((v,j)=>{const a=p[Math.max(j-1,0)],b=p[Math.min(j+1,p.length-1)],x=b[0]-a[0],z=b[1]-a[1],l=Math.hypot(x,z);return frames[1]([v[0]-aside*z/l,y,1245+v[1]+aside*x/l])});
  },
  // Round the collar of J6.
  roll(from,r){
    const out=[];
    for(let j=0;j<=6;j++){const q=(from+bend.roll*j/6)*RAD;out.push(frames[4]([48+3.6*j,r*Math.cos(q),r*Math.sin(q)]))}
    return out;
  },
};
const axisOf=cable=>cable.path.flatMap(([a,...rest])=>typeof a==='string'?bends[a](...rest):rest[0].map(frames[a]));
// Centripetal Catmull-Rom, then points every 6 mm.
function smooth(p){
  p=p.filter((v,i)=>!i||Math.hypot(...add(v,p[i-1],-1))>1.5);
  const out=[p[0]],end=(a,b)=>add(a,add(a,b,-1));
  for(let i=0;i<p.length-1;i++){
    const b=p[i],c=p[i+1],a=p[i-1]||end(b,c),d=p[i+2]||end(c,b),gap=(u,v)=>Math.sqrt(Math.hypot(...add(u,v,-1)));
    const t1=gap(a,b),t2=t1+gap(b,c),t3=t2+gap(c,d),n=Math.max(1,Math.ceil((t2-t1)**2/6)),lerp=(u,v,s,e,t)=>u.map((x,j)=>(x*(e-t)+v[j]*(t-s))/(e-s));
    for(let j=1;j<=n;j++){
      const t=t1+(t2-t1)*j/n,A=lerp(a,b,0,t1,t),B=lerp(b,c,t1,t2,t),C=lerp(c,d,t2,t3,t);
      out.push(lerp(lerp(A,B,0,t2,t),lerp(B,C,t1,t3,t),t1,t2,t));
    }
  }
  return out;
}
const SIDES=8,unit=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function tubes(){
  const v=[],lists=[[],[]];
  // Kept for the clearance checks, with the frames of the pose.
  D.lines=D.cables.map(c=>smooth(axisOf(c)));
  D.frames=frames.map(f=>[[0,0,0],[1,0,0],[0,1,0],[0,0,1]].map(f));
  D.cables.forEach((c,n)=>{
    const line=D.lines[n],id=(n%31+1)*8%248+CABLE;let side;
    line.forEach((p,i)=>{
      const t=unit(add(line[Math.min(i+1,line.length-1)],line[Math.max(i-1,0)],-1));
      side=unit(side?add(side,t,-dot(side,t)):cross(t,Math.abs(t[2])<.8?[0,0,1]:[1,0,0]));
      const up=cross(t,side),at=v.length/4;
      for(let j=0;j<SIDES;j++){const q=2*Math.PI*j/SIDES;v.push(...add(add(p,side,c.r*Math.cos(q)),up,c.r*Math.sin(q)),id)}
      if(i)for(let j=0;j<SIDES;j++){const k=(j+1)%SIDES;lists[c.in].push(at+j,at+k,at+j-SIDES,at+k,at+k-SIDES,at+j-SIDES)}
    });
  });
  return{v:new Float32Array(v),index:new Uint32Array(lists.flat()),split:lists[0].length};
}

// Removable cover: rounded sweep of the B1 outline, with its rounded ends.
const shell=(()=>{
  const N=20,rows=[];
  for(let i=0;i<N;i++){
    const a=Math.PI*(i/(N-1)-.5),c=(283+42*Math.cos(a))/325,y=93*Math.sign(a)+42*Math.sin(a);
    rows.push(D.shell.map(([x,z])=>[x*c,y,z]));
  }
  return rows;
})();
// Its outline from the current view: the farthest edge met in each direction from the centre.
function envelope(){
  const N=900,far=Array(N).fill(null),c=[0,0,80],cx=dot(c,R),cy=dot(c,U);
  const seg=(a,b)=>{
    const ax=dot(a,R)-cx,ay=dot(a,U)-cy,bx=dot(b,R)-cx,by=dot(b,U)-cy;
    let t0=Math.atan2(ay,ax),dt=Math.atan2(by,bx)-t0;
    if(dt>Math.PI)dt-=2*Math.PI;else if(dt<-Math.PI)dt+=2*Math.PI;
    if(dt<0){t0+=dt;dt=-dt}
    const step=2*Math.PI/N;
    for(let i=Math.ceil(t0/step);i*step<=t0+dt;i++){
      const x=Math.cos(i*step),y=Math.sin(i*step),det=x*(by-ay)-y*(bx-ax);if(Math.abs(det)<1e-9)continue;
      const d=(ax*by-ay*bx)/det,t=clamp((y*ax-x*ay)/det,0,1),j=((i%N)+N)%N,p=a.map((v,n)=>v+t*(b[n]-v)),z=dot(p,E);
      if(!far[j]||d>far[j].d+.01||(d>far[j].d-.01&&z>far[j].z))far[j]={d,z,p};
    }
  };
  shell.forEach((row,i)=>row.forEach((p,j)=>{if(j)seg(row[j-1],p);if(i)seg(shell[i-1][j],p)}));
  const line=far.filter(Boolean).map(f=>f.p);
  return[...line,line[0]];
}
// ---------------------------------------------------------------- programs
const HEAD='#version 300 es\nprecision highp float;precision highp int;\n';
// Kept for grip-plan.js, which draws the gripper alone with the same lines and colours.
const INK=globalThis.PLAN_INK=[];
function program(vs,fs){
  INK.push([HEAD+vs,HEAD+fs]);
  const p=gl.createProgram();
  for(const[type,src]of[[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
    const s=gl.createShader(type);gl.shaderSource(s,HEAD+src);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(p,s);
  }
  gl.linkProgram(p);
  const cache={};
  return{use(){gl.useProgram(p)},u:n=>cache[n]??=gl.getUniformLocation(p,n)};
}
const FULL='void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.;gl_Position=vec4(p,0,1);}';
const solidPass=program(`layout(location=0) in vec4 a;uniform mat3 cam;uniform mat4 pose[7];uniform vec4 fit;uniform float lift;out vec3 q;flat out float id;
void main(){int w=int(a.w+.5);q=cam*(pose[w>>8]*vec4(a.xyz,1)).xyz;id=float(w&255);gl_Position=vec4(q.xy*fit.xy+fit.zw,-(q.z+((w&7)==${SENSOR}?lift:0.))/${DEPTH}.,1);}`,
`in vec3 q;flat in float id;out vec4 o;
void main(){vec3 n=normalize(cross(dFdx(q),dFdy(q)));o=vec4(n*.5+.5,id/255.);}`);
// One texel wide lines on the nearer side of each jump. r: inner line, g: silhouette of the robot, b: sensor, in blue, or cable, in rust.
const edgePass=program(FULL,`uniform sampler2D nm,dp;uniform float mm;out vec4 o;
void main(){
  ivec2 c=ivec2(gl_FragCoord.xy),hi=textureSize(nm,0)-1;
  vec4 a=texelFetch(nm,c,0);float z=texelFetch(dp,c,0).r*${2*DEPTH}.;
  int id=int(a.a*255.+.5),kind=id&7;
  float thin=0.,thick=0.;
  if(id==0){o=vec4(0);return;}
  vec3 n=a.xyz*2.-1.;
  // Slope of the surface itself, so that a plane seen at a grazing angle stays blank.
  vec2 slope=clamp(n.xy/max(n.z,.12),-8.,8.)*mm;
  float step=kind>=${MOTOR}?max(.4,mm*.8):kind==${LATTICE}?5.:kind==${SOLID}?2.2:kind==${TRAY}?1.1:2.;
  float crease=kind>=${MOTOR}?.5:kind==${LATTICE}?-2.:kind==${SOLID}?.62:kind==${TRAY}?.72:.1;
  for(int i=0;i<4;i++){
    ivec2 d=i==0?ivec2(1,0):i==1?ivec2(-1,0):i==2?ivec2(0,1):ivec2(0,-1);
    ivec2 q=clamp(c+d,ivec2(0),hi);
    vec4 b=texelFetch(nm,q,0);int jd=int(b.a*255.+.5),other=jd&7;
    float w=texelFetch(dp,q,0).r*${2*DEPTH}.;
    float jump=w-z-dot(slope,vec2(d));
    bool body=kind<${TRAY};
    if(jd==0||(body&&other>=${TRAY}&&w>z)){if(body)thick=1.;else thin=1.;continue;}
    if(jump>step+abs(dot(slope,vec2(d)))*.6)thin=1.;
    else if(jd!=id&&w>=z-.01&&(i==0||i==2||w>z+.01))thin=1.;
    else if(i%2==0&&jd==id&&abs(w-z)<step*2.&&dot(n,b.xyz*2.-1.)<crease)thin=1.;
  }
  // Fine work, as the lighter strokes of the base on the sheets.
  if(kind==${WHEEL})thin*=.62;
  if(kind>=${MOTOR})thin*=mix(1.,.7,smoothstep(.2,.6,mm));
  if(kind==${CABLE})thin=max(thin,.5);
  o=vec4(thin,thick,kind==${SENSOR}?1.:kind==${CABLE}?.4:0.,1);
}`);
// Motors and cameras show through the shell that holds them, whose own lines turn grey there.
// A part standing well clear in front still hides them.
const xrayPass=program(FULL,`uniform sampler2D e,dp,me,md;out vec4 o;
void main(){
  ivec2 c=ivec2(gl_FragCoord.xy);
  vec4 shell=texelFetch(e,c,0),motor=texelFetch(me,c,0);
  float ahead=(texelFetch(md,c,0).r-texelFetch(dp,c,0).r)*${2*DEPTH}.;
  float veil=ahead>.3?.28*max(shell.r,shell.g):0.;
  o=motor.a==0.||ahead>115.?shell:vec4(max(motor.r,veil),0,motor.r>veil?motor.b:0.,1);
}`);
// Widen both lines to a constant width in screen pixels, with smooth borders. Alpha 0 leaves the page.
const inkPass=program(FULL,`uniform sampler2D e;uniform float ss,thin,thick;out vec4 o;
void main(){
  vec2 c=gl_FragCoord.xy*ss;ivec2 hi=textureSize(e,0)-1;
  int R=int(ceil(thick+.5));float ink=0.,blue=0.,rust=0.,cover=0.,total=0.;
  for(int y=-R;y<=R;y++)for(int x=-R;x<=R;x++){
    ivec2 t=ivec2(floor(c))+ivec2(x,y);
    float d=distance(vec2(t)+.5,c);
    vec4 v=texelFetch(e,clamp(t,ivec2(0),hi),0);
    float line=max(v.r*smoothstep(thin+.6,thin-.6,d),v.g*smoothstep(thick+.6,thick-.6,d));
    ink=max(ink,line);if(v.b>.7)blue=max(blue,line);else if(v.b>.2)rust=max(rust,line);
    if(d<ss*.75){cover+=v.a;total+=1.;}
  }
  float a=max(ink,cover/max(total,1.));
  o=vec4(a*mix(vec3(1),blue>=ink?vec3(.03,.36,.66):rust>=ink?vec3(.72,.29,.06):vec3(.08),ink),a);
}`);
// Dashed ribbons, hidden behind the solids.
const dashPass=program(`layout(location=0) in vec4 a;layout(location=1) in float s;out float at;out float z;
void main(){at=s;z=a.z;gl_Position=vec4(a.xy,0,1);}`,
`in float at,z;uniform sampler2D dp;uniform float ss;uniform vec2 dash;out vec4 o;
void main(){
  if(mod(at,dash.x+dash.y)>dash.x)discard;
  float d=(texelFetch(dp,ivec2(gl_FragCoord.xy*ss),0).r*2.-1.)*${DEPTH}.;
  if(-d>z+2.)discard;
  o=vec4(vec3(.44),1);
}`);

const vao=gl.createVertexArray();gl.bindVertexArray(vao);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,join(positions,Float32Array),gl.STATIC_DRAW);
gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,0,0);
const index=join(indices,Uint32Array);
gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,index,gl.STATIC_DRAW);
const cableVao=gl.createVertexArray(),cableBuffer=gl.createBuffer(),cableIndex=gl.createBuffer();
let laid=null,cable;
gl.bindVertexArray(cableVao);gl.bindBuffer(gl.ARRAY_BUFFER,cableBuffer);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,cableIndex);
gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,0,0);
// The cables follow the joints: laid again when the pose has changed.
function lay(){
  if(laid===course)return;
  laid=course;cable=tubes();
  gl.bindVertexArray(cableVao);gl.bindBuffer(gl.ARRAY_BUFFER,cableBuffer);
  gl.bufferData(gl.ARRAY_BUFFER,cable.v,gl.DYNAMIC_DRAW);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,cable.index,gl.DYNAMIC_DRAW);
}
const dashVao=gl.createVertexArray(),dashBuffer=gl.createBuffer();
gl.bindVertexArray(dashVao);gl.bindBuffer(gl.ARRAY_BUFFER,dashBuffer);
gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,20,0);
gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,1,gl.FLOAT,false,20,16);
const empty=gl.createVertexArray();

let W=0,H=0,dpr=1,ss=2;
// Colour and depth of the shells, then of what they hold, the lines of both, and their sum.
const tex=Array.from({length:7},()=>gl.createTexture()),fb=Array.from({length:5},()=>gl.createFramebuffer());
function resize(){
  W=view.clientWidth;H=view.clientHeight;if(!W||!H)return;
  dpr=Math.min(devicePixelRatio||1,3);
  canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);
  // Two samples per pixel in each direction, one on very large screens.
  ss=canvas.width*canvas.height>3.6e6||canvas.width>gl.getParameter(gl.MAX_TEXTURE_SIZE)/2?1:2;
  const w=canvas.width*ss,h=canvas.height*ss;
  tex.forEach((t,i)=>{
    gl.bindTexture(gl.TEXTURE_2D,t);
    if(i===1||i===3)gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,w,h,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
    else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.NEAREST],[gl.TEXTURE_MAG_FILTER,gl.NEAREST],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
  });
  for(const[f,colour,depth]of[[0,0,1],[1,2,3],[2,4],[3,5],[4,6]]){
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb[f]);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex[colour],0);
    if(depth)gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,tex[depth],0);
  }
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  request();
}

// ---------------------------------------------------------------- camera
let yaw=VIEWS.iso[0],pitch=VIEWS.iso[1],zoom=1,panX=0,panY=0,queued=0,move=0,goal=course,shift=0;
let R,U,E,k,ox,oy;
// Centre of the view, scale and sideways shift that frame each pose. Wide enough before the S swings up.
const framing=()=>{const narrow=W<700?42:0;return along([0,0,385,Math.min((W-180)/760,H/1230),narrow],[60,0,655,Math.min((W-180)/960,H/1690),narrow/5],[0,0,1040,Math.min((W-180)/760,H/2519),narrow],0,.5)};
function camera(){
  const y=yaw*Math.PI/180,p=pitch*Math.PI/180;
  E=[Math.cos(p)*Math.sin(y),-Math.cos(p)*Math.cos(y),Math.sin(p)];
  R=[Math.cos(y),Math.sin(y),0];
  U=[-Math.sin(p)*Math.sin(y),Math.sin(p)*Math.cos(y),Math.cos(p)];
  const f=framing();k=f[3]*zoom;
  ox=W/2+f[4]+panX-dot(f.slice(0,3),R)*k;oy=H/2+panY+dot(f.slice(0,3),U)*k;
}
const P=p=>[ox+dot(p,R)*k,oy-dot(p,U)*k];
function request(){if(!queued)queued=requestAnimationFrame(()=>{queued=0;draw()})}

const bind=(p,name,unit,t)=>{gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(p.u(name),unit)};
function draw(){
  if(!W||!H)return;
  camera();
  if(!hidden.has('cables'))lay();
  const w=canvas.width*ss,h=canvas.height*ss,texel=1/(k*dpr*ss);
  gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);
  gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);
  solidPass.use();
  gl.uniformMatrix3fv(solidPass.u('cam'),false,[R[0],U[0],E[0],R[1],U[1],E[1],R[2],U[2],E[2]]);
  gl.uniformMatrix4fv(solidPass.u('pose'),false,frames.flatMap(f=>{const o=f([0,0,0]);return[...[[1,0,0],[0,1,0],[0,0,1]].flatMap(e=>[...add(f(e),o,-1),0]),...o,1]}));
  gl.uniform4f(solidPass.u('fit'),2*k/W,2*k/H,2*ox/W-1,1-2*oy/H);
  for(const f of[0,1]){
    gl.bindVertexArray(vao);
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb[f]);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    // The cameras are drawn over the motors next to them.
    gl.uniform1f(solidPass.u('lift'),f?45:0);
    let start=0;
    for(const r of runs){if(r.inner===!!f&&!hidden.has(r.layer))gl.drawElements(gl.TRIANGLES,r.n,gl.UNSIGNED_INT,start*4);start+=r.n}
    if(!hidden.has('cables')){gl.bindVertexArray(cableVao);gl.drawElements(gl.TRIANGLES,f?cable.index.length-cable.split:cable.split,gl.UNSIGNED_INT,f?cable.split*4:0)}
  }
  gl.disable(gl.DEPTH_TEST);

  gl.bindVertexArray(empty);
  edgePass.use();gl.uniform1f(edgePass.u('mm'),texel);
  for(const i of[0,1]){
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb[2+i]);
    bind(edgePass,'nm',0,tex[2*i]);bind(edgePass,'dp',1,tex[2*i+1]);gl.drawArrays(gl.TRIANGLES,0,3);
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb[4]);xrayPass.use();
  ['e','dp','me','md'].forEach((n,i)=>bind(xrayPass,n,i,tex[[4,1,5,3][i]]));
  gl.drawArrays(gl.TRIANGLES,0,3);

  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,canvas.width,canvas.height);
  inkPass.use();bind(inkPass,'e',0,tex[6]);
  gl.uniform1f(inkPass.u('ss'),ss);
  gl.uniform1f(inkPass.u('thin'),.4*dpr*ss);gl.uniform1f(inkPass.u('thick'),.68*dpr*ss);
  gl.drawArrays(gl.TRIANGLES,0,3);

  dashes();
  annotate();
  for(const b of fig.querySelectorAll('[data-view]')){const[y,p]=VIEWS[b.dataset.view];b.setAttribute('aria-pressed',Math.abs(((yaw-y+540)%360)-180)<.5&&Math.abs(pitch-p)<.5)}
  for(const b of fig.querySelectorAll('[data-pose]'))b.setAttribute('aria-pressed',goal===STOPS[b.dataset.pose]);
  fig.classList.toggle('moved',zoom!==1||!!panX||!!panY);
  fig.querySelector('[data-step="1"]').disabled=zoom>=MAX;
  fig.querySelector('[data-step="-1"]').disabled=zoom<=.6;
}

function dashes(){
  const lines=hidden.has('frame')?[]:[envelope()],out=[],half=.42;
  for(const line of lines){
    let s=0;
    for(let i=1;i<line.length;i++){
      const a=P(line[i-1]),b=P(line[i]),l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(l<1e-3)continue;
      const nx=-(b[1]-a[1])/l*half,ny=(b[0]-a[0])/l*half,za=dot(line[i-1],E),zb=dot(line[i],E);
      const v=(p,d,z,t)=>[(p[0]+d*nx)/W*2-1,1-(p[1]+d*ny)/H*2,z,0,t];
      const q=[v(a,-1,za,s),v(a,1,za,s),v(b,-1,zb,s+l),v(b,1,zb,s+l)];
      out.push(...q[0],...q[1],...q[2],...q[1],...q[3],...q[2]);s+=l;
    }
  }
  if(!out.length)return;
  gl.bindVertexArray(dashVao);gl.bindBuffer(gl.ARRAY_BUFFER,dashBuffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(out),gl.DYNAMIC_DRAW);
  dashPass.use();bind(dashPass,'dp',0,tex[1]);gl.uniform1f(dashPass.u('ss'),ss);gl.uniform2f(dashPass.u('dash'),4,3);
  gl.drawArrays(gl.TRIANGLES,0,out.length/5);
}

// ---------------------------------------------------------------- dimensions and marks
const n1=v=>v.toFixed(1);
let art;
const stroke=(a,b,color='#666',w=1,dash='',o=1)=>{art+=`<path d="M${n1(a[0])} ${n1(a[1])}L${n1(b[0])} ${n1(b[1])}" stroke="${color}" stroke-width="${w}"${dash&&` stroke-dasharray="${dash}"`}${o<1?` opacity="${o.toFixed(2)}"`:''}/>`};
const word=(p,s,anchor='middle',rot=0,id='',o=1)=>{art+=`<text transform="translate(${n1(p[0])} ${n1(p[1])}) rotate(${n1(rot)})" fill="${id[0]==='V'?'#075ca8':'#111'}" stroke="none" font-weight="570" text-anchor="${anchor}"${id&&` data-id="${id}"`}${o<1?` opacity="${o.toFixed(2)}"`:''}>${s}</text>`};
// Same drafting as the drawings of gen_blueprints.py: extension lines, slanted ticks, value along the line.
function dim(A,B,off,value,o=1){
  if(o<.03)return;
  const a=P(A),b=P(B),a2=P(add(A,off)),b2=P(add(B,off)),L=Math.hypot(b2[0]-a2[0],b2[1]-a2[1]);
  if(L<26)return;
  const u=[(b2[0]-a2[0])/L,(b2[1]-a2[1])/L];
  for(const[p,q]of[[a,a2],[b,b2]]){
    const l=Math.hypot(q[0]-p[0],q[1]-p[1]);
    if(l>12){const n=[(q[0]-p[0])/l,(q[1]-p[1])/l];stroke(add(p,n,4),add(q,n,6),'#999',.9,'',o)}
    stroke([q[0]-5*(u[0]-u[1]),q[1]-5*(u[1]+u[0])],[q[0]+5*(u[0]-u[1]),q[1]+5*(u[1]+u[0])],'#666',1.8,'',o);
  }
  stroke(a2,b2,'#666',1,'',o);
  let ang=Math.atan2(u[1],u[0])*180/Math.PI;
  if(ang>90.1)ang-=180;else if(ang<-89.9)ang+=180;
  const r=ang*Math.PI/180;
  word([(a2[0]+b2[0])/2+Math.sin(r)*6,(a2[1]+b2[1])/2-Math.cos(r)*6],value,'middle',ang,'',o);
}
// Marks: name, part, the two faces their leader may start from, then per pose (folded, rest, raised)
// the offset of the anchor and the direction of the leader, both in the front view.
const sides=f=>()=>[-1,1].map(f),hub=id=>sides(s=>tilted(add(joints[id],[0,s*D.hubs[id],0]))),rib=id=>()=>D.marks[id].map(tilted);
const MARKS=[
  ['J3','J03',hub('J03'),0,[[1,-.1],[.5,1],[-1,.45]]],
  ['J2','J02',hub('J02'),0,[[-.5,.85],[.9,.4],[.9,.4]]],
  ['J1','J01',sides(s=>[0,s*D.hubs.J01,723]),0,[[.85,.5],[.8,.6],[.8,.6]]],
  ['J4','J04',sides(s=>tilted(add(joints.J04,[0,s*33,0]))),0,[[-.15,1],[.2,-1],[-1,.25]]],
  ['J5','J05',hub('J05'),0,[[.7,.7],[-1,.1],[-1,.25]]],
  ['J6 / J7','J06',sides(s=>add(frames[4]([116,0,0]),[0,s*14,0])),[[0,0],[14,0],[0,0]],[[-.8,-.35],[1,-.1],[-1,.25]]],
  ['S1','S01',()=>D.marks.S01,0,[[.8,-.6],[.8,-.6],[.8,-.6]]],
  ['S2','S02',rib('S02'),0,[[-.8,.6],[-.8,-.7],[-.8,-.7]]],
  ['S3','S03',rib('S03'),0,[[-.9,-.4],[-1,-.2],[-1,-.2]]],
  ['A','ARM',sides(s=>tilted(add(mix(joints.J03,joints.J04,.5),[0,s*20,0]))),0,[[.5,.7],[.9,.45],[-1,.25]]],
  ['V01','V01',sides(s=>frames[1]([-160,s*45,1144])),0,[[-1,-.5],[-.6,1],[-.6,1]]],
  ['V02','V02',sides(s=>frames[5](add(D.lens,[0,s*7,0]))),0,[[-1,-.7],[-1,.5],[1,.1]]],
  ['V05','V05',sides(s=>[-260,s*25,156]),0,[[-1,.3],[-.6,1],[-.6,1]]],
  ['V06','V06',sides(()=>[326,0,70]),0,[[1,.5],[1,.5],[1,.5]]],
  ['V07','V07',sides(s=>[150,39+s*8,123]),0,[[1,.7],[1,.55],[1,.55]]],
  ['P6','P06',sides(s=>[258,s*18,180]),0,[[.7,.9],[.7,.9],[.7,.9]]],
  ['V11','V11',sides(s=>[-311,s*121,70]),0,[[-1,-.15],[-1,-.15],[-1,-.15]]],
  ['B1','B01',sides(s=>[-110,s*106,62]),0,[[.3,1],[.3,1],[.3,1]]],
  ['R1','R01',sides(s=>[261*(E[0]<-.35&&E[2]<.85?-1:1),s*121,69]),0,[[.6,.8],[.6,.8],[.6,.8]]],
];
// Raised, the arm stands on end when seen from above: its marks take their own directions there.
const ABOVE={J03:[-.7,1],J01:[.1,1],J06:[.8,1],ARM:[-.6,-1],J04:[.1,-1],J05:[.8,-1]};
const spaced=v=>Math.round(v).toString().replace(/(?=...$)/,' ').trim();
function annotate(){
  art='';
  const face=Math.abs(E[1]),side=Math.abs(E[0]),flat=ramp(face,.985,.998),edge=ramp(side,.985,.998),plan=ramp(E[2],.75,.95);
  const sy=E[1]<=0?-1:1,sx=E[0]>=0&&plan<.5?1:-1;
  const rest=near('rest'),raised=near('raised'),folded=near('folded'),open=rest+raised;
  // Heights come with a settled pose. S top, hand top.
  const pose=D.poses[folded?'folded':raised?'raised':'rest'],ZMAX=pose.top[2],still=open+folded;
  // Ground, axes and centre marks belong to the straight views.
  for(const[o,x0,x1,d]of[[flat,-455,455+60*rest,0],[edge,-195,195,1]]){
    if(o<.03)continue;
    const g=x=>P(d?[0,x,0]:[x,0,0]);
    stroke(g(x0),g(x1),'#151515',1.6,'',o);stroke(P([0,0,-20]),P([0,0,ZMAX+30]),'#777',.8,'14 4 2 4',o);
  }
  for(const c of Object.values(J)){
    if(flat<.03)break;
    const[x,y]=P(c);stroke([x-17,y],[x+17,y],'#777',.8,'10 3 2 3',flat);stroke([x,y-17],[x,y+17],'#777',.8,'10 3 2 3',flat);
  }

  dim([-BX,sy*BY,0],[BX,sy*BY,0],[0,sy*100,-70*(1-plan)],'650',ramp(face,.12,.3)*1||plan);
  dim([sx*BX,-BY,0],[sx*BX,BY,0],[sx*100,0,-70*(1-plan)],'270',ramp(side,.12,.3)||plan);
  dim([-250,sy*102,48],[250,sy*102,48],[0,0,-198],'500',flat);
  dim([sx*250,-102,48],[sx*250,102,48],[0,0,-198],'204',edge);
  // Heights stand clear of the drawing, on the left and right of the screen.
  const reach=[...[-BX,BX].flatMap(x=>[-BY,BY].map(y=>[x,y,0])),tilted([-309,0,984]),J.J05,frames[4]([100,0,-34]),frames[4]([100,0,34])],xs=reach.map(p=>dot(p,R));
  const up=ramp(U[2],.35,.6),col=(d)=>R.map(v=>v*d),lo=Math.min(...xs),hi=Math.max(...xs);
  const L=col(lo),Q=col(hi);
  const out=Math.max(150,82/k);
  dim(L,add(L,[0,0,ZMAX]),col(-out),spaced(ZMAX),up*still);
  dim(L,add(L,[0,0,pose.peak[2]]),col(-out-34/k),spaced(pose.peak[2]),up*open);
  for(const[p,o]of[[pose.top,up*still],[pose.peak,up*open]])if(o>.03)stroke(P(add(L,add(col(-out/2),[0,0,p[2]]))),P(p),'#999',.9,'',o);
  dim(Q,add(Q,[0,0,723]),col(Math.max(60,84/k)),'723',flat);
  dim(Q,add(Q,[0,0,1245]),col(Math.max(60,84/k)+36/k),'1 245',flat*open);
  dim([-BX,0,pose.peak[2]],[pose.reach[0],0,pose.peak[2]],[0,0,Math.max(70,40/k)],spaced(BX+pose.reach[0]),flat*rest);
  if(flat*folded>.03){
    // Outer diameter of the closed ring.
    const c=218.5,a=P([-c,0,462-c]),b=P([c,0,462+c]),o=flat*folded,[x,y]=P([c*.45,0,462+c*.45]);
    stroke(a,b,'#151515',1,'',o);for(const p of[a,b])stroke([p[0]-6,p[1]],[p[0]+6,p[1]],'#666',1.8,'',o);
    word([x-5,y-5],'Ø 618','middle',E[1]<0?-45:45,'',o);
  }
  dim([0,-56,ZMAX],[0,56,ZMAX],[0,0,75],'112',edge*still);
  // Depth of the J1 and J2 motors behind the plane of their joint, once zoomed in.
  const close=flat*ramp(zoom,1.7,2.3)*(open||folded);
  dim([0,0,723],[84.9,0,723],[0,0,62],'85',close);
  dim(tilted([-261,0,984]),tilted([-261,0,900.1]),[-66,0,0],'84',close);
  const links=ramp(face,.5,.75)*open,over=1;
  // Square to the arm, on the side away from its marks.
  const beside=(a,b,d)=>{const v=add(b,a,-1),l=Math.hypot(...v);return[v[2]/l*d,0,-v[0]/l*d]};
  dim(J.J03,J.J04,beside(J.J03,J.J04,over*Math.max(110,44/k)),'380',links);
  dim(J.J04,J.J05,beside(J.J04,J.J05,over*Math.max(110,44/k)),'340',links);

  // Everything drawn so far measures the robot: axes, ground and dimensions go together.
  if(hidden.has('dims'))art='';

  // Leaders keep their length on screen. Labels closer than a line of text push each other apart.
  // End-on, they leave from the edge on the right of the screen. From above, from both long sides.
  const turned=ramp(side,.7,.95)*(1-plan);
  const marks=MARKS.filter(([,id])=>!hidden.has('marks')&&!hidden.has(id[0]==='V'?'sensors':id[0]==='J'?'motors':id[0]==='P'?'boards':/^(S|ARM|B)/.test(id)?'frame':'')).map(([name,id,faces,offset,fronts])=>{
    const[dx,dz]=plan>.5&&course>2.5&&ABOVE[id]||along(...fronts),shift=offset?along(...offset):[0,0];
    const s=plan>.5?Math.sign(dz):Math.abs(E[1])>.35?sy:Math.sign(R[1]),[a,b]=faces();
    const p=P(add(a[1]*s>b[1]*s?a:b,[shift[0],0,shift[1]])),dir=[dx,s*(turned+plan*1.4),dz*(1-.8*turned)],v=[dot(dir,R),-dot(dir,U)],l=Math.hypot(...v)||1;
    const n=v.map(x=>x/l),len=Math.min(62,34+W*.03);
    return{name,id,p,x:p[0]+n[0]*len,y:p[1]+n[1]*len,right:n[0]>=0,w:name.length*9+8};
  });
  for(let pass=0;pass<30;pass++)for(let i=0;i<marks.length;i++)for(let j=0;j<i;j++){
    const a=marks[i],b=marks[j],l=m=>m.right?m.x:m.x-m.w,over=22-Math.abs(a.y-b.y);
    if(over>0&&l(a)<l(b)+b.w&&l(b)<l(a)+a.w){const s=(a.y===b.y?i>j:a.y>b.y)?1:-1;a.y+=s*over/2;b.y-=s*over/2}
  }
  for(const m of marks){
    art+=`<circle cx="${n1(m.p[0])}" cy="${n1(m.p[1])}" r="2.6" fill="${m.id[0]==='V'?'#075ca8':'#111'}" stroke="none"/>`;
    stroke(m.p,[m.x,m.y],m.id[0]==='V'?'#075ca8':'#151515',1);
    word([m.x+(m.right?4:-4),m.y+5],m.name,m.right?'start':'end',0,m.id);
  }
  svg.innerHTML=art;
}

// ---------------------------------------------------------------- gestures
const still=()=>{cancelAnimationFrame(move);move=0};
function turn(dx,dy){yaw=(yaw-dx*.4+540)%360-180;pitch=clamp(pitch+dy*.4,-30,89.9);request()}
function pan(dx,dy){panX=clamp(panX+dx,-W*zoom,W*zoom);panY=clamp(panY+dy,-H*zoom,H*zoom);request()}
function zoomAt(x,y,next){
  next=clamp(next,.6,MAX);if(Math.abs(next-1)<.02)next=1;
  const f=next/zoom,cx=x-W/2,cy=y-H/2;
  panX=cx-(cx-panX)*f;panY=cy-(cy-panY)*f;zoom=next;
  if(zoom===1&&Math.hypot(panX,panY)<12)panX=panY=0;
  request();
}
// Glide to a view by the shortest way round.
function go(y,p,reset){
  still();
  const from=[yaw,pitch,zoom,panX,panY],to=[yaw+((y-yaw+540)%360+360)%360-180,p,...(reset?[1,0,0]:[zoom,panX,panY])],t0=performance.now();
  const span=matchMedia('(prefers-reduced-motion:reduce)').matches?1:520;
  const tick=now=>{
    const t=ramp(now-t0,0,span);
    [yaw,pitch,zoom,panX,panY]=from.map((v,i)=>v+t*(to[i]-v));
    if(t<1)move=requestAnimationFrame(tick);else{move=0;yaw=(yaw+540)%360-180}
    request();
  };
  move=requestAnimationFrame(tick);
}
// Run the course to a pose and bring the whole robot back into view.
function take(name){
  cancelAnimationFrame(shift);goal=STOPS[name];
  const from=course,span=matchMedia('(prefers-reduced-motion:reduce)').matches?1:Math.abs(goal-from)*750,t0=performance.now();
  const tick=now=>{
    const t=span?clamp((now-t0)/span,0,1):1;
    setPose(from+(goal-from)*t);request();
    shift=t<1?requestAnimationFrame(tick):0;
  };
  shift=requestAnimationFrame(tick);
  go(yaw,pitch,true);
}
const full=()=>fig.classList.contains('full');
let top0=0;
function spread(on){
  if(on)top0=scrollY;
  fig.classList.toggle('full',on);
  const b=fig.querySelector('[data-full]');b.title=on?'Quitter le plein écran':'Plein écran';b.setAttribute('aria-label',b.title);
  still();zoom=1;panX=panY=0;
  // The plan leaves the flow while it is spread: bring the page back where it was.
  if(!on)scrollTo({top:top0,behavior:'instant'});
}
addEventListener('keydown',e=>{if(e.key==='Escape'&&full()&&!document.querySelector('dialog[open]'))spread(false)});
const boxes=[...fig.querySelectorAll('[data-layer]')],LAYERS=boxes.map(b=>b.dataset.layer);
function layers(){
  for(const b of boxes)b.setAttribute('aria-pressed',!hidden.has(b.dataset.layer));
  fig.querySelector('[data-all]').setAttribute('aria-pressed',!hidden.size||(hidden.size<LAYERS.length?'mixed':false));
  request();
}
fig.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;
  if('full'in b.dataset){spread(!full());return}
  const n=b.dataset.layer,only=b.dataset.only;
  if(n){if(!hidden.delete(n))hidden.add(n);layers();return}
  if(only||'all'in b.dataset){
    const show=only?[only]:hidden.size?LAYERS:[];
    hidden.clear();for(const l of LAYERS)if(!show.includes(l))hidden.add(l);
    layers();return;
  }
  if(b.dataset.pose){take(b.dataset.pose);return}
  if(b.dataset.view)go(...VIEWS[b.dataset.view],true);
  else if(b.dataset.step==='0')go(...VIEWS.iso,true);
  else{still();zoomAt(W/2,H/2,zoom*(+b.dataset.step>0?1.5:1/1.5))}
});
const point=e=>{const r=view.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]};
// Mouse: drag turns, Shift or the right button moves the drawing. One finger turns, two move and zoom.
const held=new Map();
view.addEventListener('pointerdown',e=>{
  if(e.target.closest('text[data-id]'))return;
  still();held.set(e.pointerId,point(e));view.setPointerCapture(e.pointerId);
});
view.addEventListener('pointermove',e=>{
  const was=held.get(e.pointerId);if(!was)return;
  const now=point(e),dx=now[0]-was[0],dy=now[1]-was[1];
  if(held.size===1){if(e.shiftKey||e.buttons&6)pan(dx,dy);else turn(dx,dy)}
  else{
    const other=[...held].find(([id])=>id!==e.pointerId)[1],d=p=>Math.hypot(p[0]-other[0],p[1]-other[1]);
    pan(dx/2,dy/2);if(d(was)>8)zoomAt((now[0]+other[0])/2,(now[1]+other[1])/2,zoom*d(now)/d(was));
  }
  held.set(e.pointerId,now);
});
for(const t of['pointerup','pointercancel'])view.addEventListener(t,e=>held.delete(e.pointerId));
view.addEventListener('contextmenu',e=>e.preventDefault());
// A plain wheel scrolls the page, as on the other plans, and zooms once the plan fills it. A trackpad pinch arrives as ctrl+wheel.
view.addEventListener('wheel',e=>{
  if(!e.ctrlKey&&!e.metaKey&&!full())return;
  e.preventDefault();still();zoomAt(...point(e),zoom*Math.exp(-clamp(e.deltaY,-40,40)*.01));
},{passive:false});
let z0=0;
view.addEventListener('gesturestart',e=>{if(held.size)return;e.preventDefault();z0=zoom});
view.addEventListener('gesturechange',e=>{if(!z0||held.size)return;e.preventDefault();zoomAt(...point(e),z0*e.scale)});
view.addEventListener('gestureend',()=>{z0=0});
view.addEventListener('dblclick',e=>{e.preventDefault();if(!e.target.closest('text[data-id]'))zoomAt(...point(e),zoom*2)});
view.addEventListener('keydown',e=>{
  const a={ArrowLeft:[-20,0],ArrowRight:[20,0],ArrowUp:[0,-20],ArrowDown:[0,20]}[e.key];
  if(a)turn(...a);else if(e.key==='+'||e.key==='=')zoomAt(W/2,H/2,zoom*1.3);else if(e.key==='-')zoomAt(W/2,H/2,zoom/1.3);else return;
  e.preventDefault();still();
});
setPose(course);
canvas.addEventListener('webglcontextlost',()=>{fig.textContent='La vue 3D s’est arrêtée. Recharger la page.'});
new ResizeObserver(resize).observe(view);
})();
