// Orbit view of Nano S unfolded, arm raised, in the line style of the sheets around it.
// Solids are drawn white into an offscreen buffer (normal, part, depth). Lines come from the jumps
// in that buffer, as trace() does in gen_views.py. Dimensions and marks are an SVG laid over it.
// Drawing axes, in mm: X to the right of the front view, Y away from the viewer, Z up.
(()=>{
const fig=document.querySelector('#plan-3d'),view=fig.querySelector('.viewport'),canvas=fig.querySelector('canvas'),svg=fig.querySelector('svg.art');
const gl=canvas.getContext('webgl2',{alpha:true,antialias:false,depth:false});
if(!gl||typeof PLAN3D==='undefined')return;
fig.hidden=false;

const D=PLAN3D,ZMAX=1288,BX=325,BY=135,TARGET=[0,0,D.peak[2]/2-20],DEPTH=2600,MAX=14;
const VIEWS={face:[0,0],side:[90,0],iso:[38,22],top:[0,89.9]};
const J=Object.fromEntries(Object.entries(D.joints).map(([k,[x,z]])=>[k,[x,0,z]]));
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),ramp=(v,a,b)=>{const t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t)};
const add=(a,b,k=1)=>a.map((v,i)=>v+k*b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];

// ---------------------------------------------------------------- geometry
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
const LATTICE=1,SOLID=2,TRAY=3,WHEEL=4;
const positions=[],indices=[];
let count=0;
// Class in the low three bits, part number above: two touching parts are parted by a line.
let part=0;
function mesh(m,kind,place){
  const v=new Int16Array(bytes(m.v)),f=new Uint16Array(bytes(m.f)),n=v.length/3,out=new Float32Array(n*4),id=(++part%31)*8+kind;
  for(let i=0;i<n;i++){
    let p=[v[3*i]/D.scale,v[3*i+1]/D.scale,v[3*i+2]/D.scale];
    if(place)p=place(p);
    out.set(p,4*i);out[4*i+3]=id;
  }
  positions.push(out);indices.push(Uint32Array.from(f,i=>i+count));count+=n;
}
for(const m of D.meshes)mesh(m,m.name==='tray'?TRAY:m.name[0]==='S'?LATTICE:SOLID);
// Same placement as chassis() in gen_chassis.py: opposite hands put the rollers in an X.
for(const sx of[-1,1])for(const sy of[-1,1]){
  const h=sx*sy;
  mesh(D.wheel,WHEEL,([x,y,z])=>[h*y+sx*250-h*15.30044,z+sy*102-3.19654,x+97.45409]);
}
const join=(list,Type)=>{const out=new Type(list.reduce((n,a)=>n+a.length,0));let i=0;for(const a of list){out.set(a,i);i+=a.length}return out};

// Removable cover: rounded sweep of the B1 outline, as in render() of gen_views.py.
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
// Dashed covers of the two arm links, from arm_detail() in gen_views.py.
const covers=[['J03','J04',26,340,.074,24,33],['J04','J05',40,281,-.0153,22,29]].map(([a,b,x0,x1,slope,h,depth])=>{
  const o=J[a],d=add(J[b],o,-1),l=Math.hypot(...d),ax=d.map(v=>v/l),nx=[ax[2],0,-ax[0]],r=h-3,pts=[];
  for(let i=0;i<48;i++){
    const t=i*Math.PI/24,u=(Math.cos(t)>=0?x1-r:x0+r)+r*Math.cos(t),v=r*Math.sin(t)+u*slope;
    for(const y of[-depth,depth])pts.push(add(add(add(o,ax,u),nx,v),[0,y,0]));
  }
  return pts;
});

// ---------------------------------------------------------------- programs
const HEAD='#version 300 es\nprecision highp float;precision highp int;\n';
function program(vs,fs){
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
const solidPass=program(`layout(location=0) in vec4 a;uniform mat3 cam;uniform vec4 fit;out vec3 q;flat out float id;
void main(){q=cam*a.xyz;id=a.w;gl_Position=vec4(q.xy*fit.xy+fit.zw,-q.z/${DEPTH}.,1);}`,
`in vec3 q;flat in float id;out vec4 o;
void main(){vec3 n=normalize(cross(dFdx(q),dFdy(q)));o=vec4(n*.5+.5,id/255.);}`);
// One texel wide lines on the nearer side of each jump. r: inner line, g: silhouette of the robot.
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
  float step=kind==${LATTICE}?5.:kind==${SOLID}?2.2:kind==${TRAY}?1.1:2.;
  float crease=kind==${LATTICE}?-2.:kind==${SOLID}?.62:kind==${TRAY}?.72:.1;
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
  o=vec4(thin,thick,0,1);
}`);
// Widen both lines to a constant width in screen pixels, with smooth borders. Alpha 0 leaves the page.
const inkPass=program(FULL,`uniform sampler2D e;uniform float ss,thin,thick;out vec4 o;
void main(){
  vec2 c=gl_FragCoord.xy*ss;ivec2 hi=textureSize(e,0)-1;
  int R=int(ceil(thick+.5));float ink=0.,cover=0.,total=0.;
  for(int y=-R;y<=R;y++)for(int x=-R;x<=R;x++){
    ivec2 t=ivec2(floor(c))+ivec2(x,y);
    float d=distance(vec2(t)+.5,c);
    vec4 v=texelFetch(e,clamp(t,ivec2(0),hi),0);
    ink=max(ink,max(v.r*smoothstep(thin+.6,thin-.6,d),v.g*smoothstep(thick+.6,thick-.6,d)));
    if(d<ss*.75){cover+=v.a;total+=1.;}
  }
  float a=max(ink,cover/max(total,1.));
  o=vec4(vec3(a*mix(1.,.08,ink)),a);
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
const dashVao=gl.createVertexArray(),dashBuffer=gl.createBuffer();
gl.bindVertexArray(dashVao);gl.bindBuffer(gl.ARRAY_BUFFER,dashBuffer);
gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,20,0);
gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,1,gl.FLOAT,false,20,16);
const empty=gl.createVertexArray();

let W=0,H=0,dpr=1,ss=2;
const tex=[0,1,2].map(()=>gl.createTexture()),fb=[gl.createFramebuffer(),gl.createFramebuffer()];
function resize(){
  W=view.clientWidth;H=view.clientHeight;if(!W||!H)return;
  dpr=Math.min(devicePixelRatio||1,3);
  canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);
  // Two samples per pixel in each direction, one on very large screens.
  ss=canvas.width*canvas.height>3.6e6||canvas.width>gl.getParameter(gl.MAX_TEXTURE_SIZE)/2?1:2;
  const w=canvas.width*ss,h=canvas.height*ss;
  tex.forEach((t,i)=>{
    gl.bindTexture(gl.TEXTURE_2D,t);
    if(i===1)gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,w,h,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
    else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.NEAREST],[gl.TEXTURE_MAG_FILTER,gl.NEAREST],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
  });
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb[0]);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex[0],0);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,tex[1],0);
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb[1]);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex[2],0);
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  request();
}

// ---------------------------------------------------------------- camera
let yaw=VIEWS.iso[0],pitch=VIEWS.iso[1],zoom=1,panX=0,panY=0,queued=0,move=0;
let R,U,E,k,ox,oy;
const fit=()=>Math.min((W-180)/760,H/(D.peak[2]+400));
function camera(){
  const y=yaw*Math.PI/180,p=pitch*Math.PI/180;
  E=[Math.cos(p)*Math.sin(y),-Math.cos(p)*Math.cos(y),Math.sin(p)];
  R=[Math.cos(y),Math.sin(y),0];
  U=[-Math.sin(p)*Math.sin(y),Math.sin(p)*Math.cos(y),Math.cos(p)];
  k=fit()*zoom;ox=W/2+(W<700?42:0)+panX-dot(TARGET,R)*k;oy=H/2+panY+dot(TARGET,U)*k;
}
const P=p=>[ox+dot(p,R)*k,oy-dot(p,U)*k];
function request(){if(!queued)queued=requestAnimationFrame(()=>{queued=0;draw()})}

const bind=(p,name,unit,t)=>{gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(p.u(name),unit)};
function draw(){
  if(!W||!H)return;
  camera();
  const w=canvas.width*ss,h=canvas.height*ss,texel=1/(k*dpr*ss);
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb[0]);gl.viewport(0,0,w,h);
  gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);
  solidPass.use();
  gl.uniformMatrix3fv(solidPass.u('cam'),false,[R[0],U[0],E[0],R[1],U[1],E[1],R[2],U[2],E[2]]);
  gl.uniform4f(solidPass.u('fit'),2*k/W,2*k/H,2*ox/W-1,1-2*oy/H);
  gl.bindVertexArray(vao);gl.drawElements(gl.TRIANGLES,index.length,gl.UNSIGNED_INT,0);
  gl.disable(gl.DEPTH_TEST);

  gl.bindFramebuffer(gl.FRAMEBUFFER,fb[1]);gl.bindVertexArray(empty);
  edgePass.use();bind(edgePass,'nm',0,tex[0]);bind(edgePass,'dp',1,tex[1]);gl.uniform1f(edgePass.u('mm'),texel);
  gl.drawArrays(gl.TRIANGLES,0,3);

  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,canvas.width,canvas.height);
  inkPass.use();bind(inkPass,'e',0,tex[2]);
  gl.uniform1f(inkPass.u('ss'),ss);
  gl.uniform1f(inkPass.u('thin'),.4*dpr*ss);gl.uniform1f(inkPass.u('thick'),.68*dpr*ss);
  gl.drawArrays(gl.TRIANGLES,0,3);

  dashes();
  annotate();
  for(const b of fig.querySelectorAll('[data-view]')){const[y,p]=VIEWS[b.dataset.view];b.setAttribute('aria-pressed',Math.abs(((yaw-y+540)%360)-180)<.5&&Math.abs(pitch-p)<.5)}
  fig.classList.toggle('moved',zoom!==1||!!panX||!!panY);
  fig.querySelector('[data-step="1"]').disabled=zoom>=MAX;
  fig.querySelector('[data-step="-1"]').disabled=zoom<=.6;
}

function hull(points){
  const p=points.map(q=>[...P(q),q]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
  const half=list=>{const out=[];for(const c of list){while(out.length>1){const[a,b]=out.slice(-2);if((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])>0)break;out.pop()}out.push(c)}return out.slice(0,-1)};
  const ring=[...half(p),...half(p.reverse())].map(q=>q[2]);
  return[...ring,ring[0]];
}
function dashes(){
  const lines=[envelope(),...covers.map(hull)],out=[],half=.42;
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
const word=(p,s,anchor='middle',rot=0,id='',o=1)=>{art+=`<text transform="translate(${n1(p[0])} ${n1(p[1])}) rotate(${n1(rot)})" fill="#111" stroke="none" font-weight="570" text-anchor="${anchor}"${id&&` data-id="${id}"`}${o<1?` opacity="${o.toFixed(2)}"`:''}>${s}</text>`};
// Same drafting as View.dim() in gen_views.py: extension lines, slanted ticks, value along the line.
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
// The arm stands on end when seen from above: its marks take their own directions there.
const ABOVE={J03:[-.7,1],J01:[.1,1],J06:[.8,1],ARM:[-.6,-1],J04:[.1,-1],J05:[.8,-1]};
// Mark, anchor on the near (0) or far (1) face, direction of its leader in the front view.
const hub=(id,dx=0,dz=0)=>[-1,1].map(s=>add(J[id],[dx,s*D.hubs[id],dz]));
const mid=J.J03.map((v,i)=>(v+J.J04[i])/2);
const MARKS=[
  ['J3','J03',hub('J03',-16,13),[-1,.45]],['J2','J02',hub('J02'),[.9,.4]],['J1','J01',hub('J01'),[.8,.6]],
  ['J4','J04',[-1,1].map(s=>add(J.J04,[-14,s*33,-14])),[-1,.25]],['J5','J05',[-1,1].map(s=>add(J.J05,[-14,s*31,-14])),[-1,.25]],
  ['J6 / J7','J06',[-1,1].map(s=>[D.grip[0],s*14,D.grip[1]]),[-1,.25]],
  ['S1','S01',D.marks.S01,[.8,-.6]],['S2','S02',D.marks.S02,[-.8,-.7]],['S3','S03',D.marks.S03,[-.8,.7]],
  ['A','ARM',[-1,1].map(s=>add(mid,[0,s*20,0])),[-1,.25]],
  ['B1','B01',[-1,1].map(s=>[-85,s*70,89]),[-1,.5]],['R1','R01',[-1,1].map(s=>[261,s*121,69]),[.6,.8]],
];
function annotate(){
  art='';
  const face=Math.abs(E[1]),side=Math.abs(E[0]),flat=ramp(face,.985,.998),edge=ramp(side,.985,.998),plan=ramp(E[2],.75,.95);
  const sy=E[1]<=0?-1:1,sx=E[0]>=0&&plan<.5?1:-1;
  // Ground, axes and centre marks belong to the straight views.
  for(const[o,x0,x1,d]of[[flat,-455,455,0],[edge,-195,195,1]]){
    if(o<.03)continue;
    const g=x=>P(d?[0,x,0]:[x,0,0]);
    stroke(g(x0),g(x1),'#151515',1.6,'',o);stroke(P([0,0,-20]),P([0,0,ZMAX+30]),'#777',.8,'14 4 2 4',o);
  }
  // Servos J3 to J5: the arm sheet's drawings, laid in the plane of each joint.
  const show=ramp(face,.22,.5);
  if(show>.03)for(const id of['J03','J04','J05']){
    const c=J[id],[x,y]=P(add(c,[0,sy*D.hubs[id],0]));
    let t='translate(-125 -152)';
    if(id!=='J03'){const q=J[id==='J04'?'J03':'J04'];t=`rotate(${Math.atan2(q[2]-c[2],c[0]-q[0])*180/Math.PI})`}
    art+=`<g opacity="${show.toFixed(2)}" transform="matrix(${[R[0]*k,-U[0]*k,0,U[2]*k,x,y].map(v=>v.toFixed(4)).join(' ')})"><g transform="${t}">${D.servos[id].replaceAll('stroke-width=".32"','stroke-width="1.25"')}</g></g>`;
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
  const reach=[...[-BX,BX].flatMap(x=>[-BY,BY].map(y=>[x,y,0])),[-309,0,984],J.J05,[D.peak[0],0,D.peak[2]]],xs=reach.map(p=>dot(p,R));
  const up=ramp(U[2],.35,.6),col=(d)=>R.map(v=>v*d),lo=Math.min(...xs),hi=Math.max(...xs);
  const L=col(lo),Q=col(hi);
  const total=Math.round(D.peak[2]).toString().replace(/(?=...$)/,' '),out=Math.max(170,82/k);
  dim(L,add(L,[0,0,ZMAX]),col(-out),'1 288',up);
  dim(L,add(L,[0,0,D.peak[2]]),col(-out-34/k),total,up);
  if(up>.03)for(const p of[D.top,D.peak])stroke(P(add(L,add(col(-out/2),[0,0,p[2]]))),P(p),'#999',.9,'',up);
  dim(Q,add(Q,[0,0,723]),col(Math.max(60,84/k)),'723',flat);
  dim(Q,add(Q,[0,0,1245]),col(Math.max(60,84/k)+36/k),'1 245',flat);
  dim([0,-56,ZMAX],[0,56,ZMAX],[0,0,75],'112',edge);
  const links=ramp(face,.5,.75);
  // Square to the arm, on the side away from its marks.
  const beside=(a,b,d)=>{const v=add(b,a,-1),l=Math.hypot(...v);return[v[2]/l*d,0,-v[0]/l*d]};
  dim(J.J03,J.J04,beside(J.J03,J.J04,Math.max(110,44/k)),'380',links);
  dim(J.J04,J.J05,beside(J.J04,J.J05,Math.max(110,44/k)),'340',links);

  // Leaders keep their length on screen. Labels closer than a line of text push each other apart.
  // End-on, they leave from the edge on the right of the screen. From above, from both long sides.
  const turned=ramp(side,.7,.95)*(1-plan);
  const marks=MARKS.map(([name,id,at,front])=>{
    const[dx,dz]=plan>.5&&ABOVE[id]||front;
    const s=plan>.5?Math.sign(dz):Math.abs(E[1])>.35?sy:Math.sign(R[1]);
    const a=at[s<0?0:1],p=P(id==='R01'&&E[0]<-.35&&plan<.5?[-a[0],a[1],a[2]]:a),dir=[dx,s*(turned+plan*1.4),dz*(1-.8*turned)],v=[dot(dir,R),-dot(dir,U)],l=Math.hypot(...v)||1;
    const n=v.map(x=>x/l),len=Math.min(62,34+W*.03);
    return{name,id,p,x:p[0]+n[0]*len,y:p[1]+n[1]*len,right:n[0]>=0,w:name.length*9+8};
  });
  for(let pass=0;pass<30;pass++)for(let i=0;i<marks.length;i++)for(let j=0;j<i;j++){
    const a=marks[i],b=marks[j],l=m=>m.right?m.x:m.x-m.w,over=22-Math.abs(a.y-b.y);
    if(over>0&&l(a)<l(b)+b.w&&l(b)<l(a)+a.w){const s=(a.y===b.y?i>j:a.y>b.y)?1:-1;a.y+=s*over/2;b.y-=s*over/2}
  }
  for(const m of marks){
    art+=`<circle cx="${n1(m.p[0])}" cy="${n1(m.p[1])}" r="2.6" fill="#111" stroke="none"/>`;
    stroke(m.p,[m.x,m.y],'#151515',1);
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
fig.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;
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
// A plain wheel scrolls the page, as on the other plans. A trackpad pinch arrives as ctrl+wheel.
view.addEventListener('wheel',e=>{
  if(!e.ctrlKey&&!e.metaKey)return;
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
canvas.addEventListener('webglcontextlost',()=>{fig.hidden=true});
new ResizeObserver(resize).observe(view);
})();
