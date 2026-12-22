// The A06 gripper alone, drawn as the plan of plan-3d.js: same shaders, line widths and colours.
// Shells from touch-data.js, motors and V02 from plan-3d-data.js. Frame of J5: X along the hand,
// Y away from the viewer, Z up, in mm.
(()=>{
const fig=document.querySelector('#grip-plan');
if(!fig||typeof PLAN3D==='undefined'||typeof TOUCH_PARTS==='undefined'||!globalThis.PLAN_INK)return;
const view=fig.querySelector('.viewport'),canvas=fig.querySelector('canvas'),svg=fig.querySelector('svg.art');
const gl=canvas.getContext('webgl2',{alpha:true,antialias:false,depth:false,preserveDrawingBuffer:true});
if(!gl){fig.textContent='La vue 3D demande un navigateur avec WebGL 2.';return}
const VIEWS={side:[0,0],top:[0,89.9],face:[90,0],iso:[38,22]},MAX=10,DEPTH=2600,RAD=Math.PI/180;
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),ramp=(v,a,b)=>{const t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t)};
const add=(a,b,k=1)=>a.map((v,i)=>v+k*b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];

// ---------------------------------------------------------------- geometry
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
const SOLID=2,MOTOR=5,SENSOR=6,positions=[],indices=[],runs=[];
let count=0,part=0;
function mesh(v64,f64,scale,kind,layer,moving=0){
  const v=new Int16Array(bytes(v64)),f=new Uint16Array(bytes(f64)),n=v.length/3,out=new Float32Array(n*4),id=++part*8+kind+256*moving;
  for(let i=0;i<n;i++)out.set([v[3*i]/scale,v[3*i+1]/scale,v[3*i+2]/scale,id],4*i);
  runs.push({layer,n:f.length,inner:kind!==SOLID});
  positions.push(out);indices.push(Uint32Array.from(f,i=>i+count));count+=n;
}
for(const [name,moving]of[['wrist',0],['palm',0],['tip',0],['jaw',1]])mesh(...TOUCH_PARTS.meshes[name],TOUCH_PARTS.scale,SOLID,'frame',moving);
for(const [name,kind,layer]of[['M6',MOTOR,'motors'],['M7',MOTOR,'motors'],['VX2',SENSOR,'sensors']]){
  const m=PLAN3D.meshes.find(m=>m.name===name);mesh(m.v,m.f,PLAN3D.scale,kind,layer);
}
const join=(list,Type)=>{const out=new Type(list.reduce((n,a)=>n+a.length,0));let i=0;for(const a of list){out.set(a,i);i+=a.length}return out};

const programs=PLAN_INK.map(sources=>{
  const p=gl.createProgram();
  sources.forEach((src,i)=>{
    const s=gl.createShader(i?gl.FRAGMENT_SHADER:gl.VERTEX_SHADER);gl.shaderSource(s,src);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(p,s);
  });
  gl.linkProgram(p);
  const cache={};
  return{use(){gl.useProgram(p)},u:n=>cache[n]??=gl.getUniformLocation(p,n)};
});
const [solidPass,edgePass,xrayPass,inkPass]=programs;
const vao=gl.createVertexArray(),empty=gl.createVertexArray();
gl.bindVertexArray(vao);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,join(positions,Float32Array),gl.STATIC_DRAW);
gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,0,0);
gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,join(indices,Uint32Array),gl.STATIC_DRAW);

// ---------------------------------------------------------------- camera
let W=0,H=0,dpr=1,ss=2,yaw=VIEWS.iso[0],pitch=VIEWS.iso[1],zoom=1,panX=0,panY=0,queued=0,move=0,turning=0;
let opening=28,goal=28,R,U,E,k,ox,oy;
const hidden=new Set(['motors']),[hx,,hz]=TOUCH_PARTS.hinge;
const swing=([x,y,z])=>{const a=opening*RAD,c=Math.cos(a),s=Math.sin(a);return[hx+c*(x-hx)-s*(z-hz),y,hz+s*(x-hx)+c*(z-hz)]};
const tex=Array.from({length:7},()=>gl.createTexture()),fb=Array.from({length:5},()=>gl.createFramebuffer());
function resize(){
  W=view.clientWidth;H=view.clientHeight;if(!W||!H)return;
  dpr=Math.min(devicePixelRatio||1,3);
  canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);
  ss=canvas.width*canvas.height>3.6e6||canvas.width>gl.getParameter(gl.MAX_TEXTURE_SIZE)/2?1:2;
  const w=canvas.width*ss,h=canvas.height*ss;
  tex.forEach((t,i)=>{
    gl.bindTexture(gl.TEXTURE_2D,t);
    if(i===1||i===3)gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,w,h,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
    else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    for(const[p,v]of[[gl.TEXTURE_MIN_FILTER,gl.NEAREST],[gl.TEXTURE_MAG_FILTER,gl.NEAREST],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,p,v);
  });
  for(const[f,colour,depth]of[[0,0,1],[1,2,3],[2,4],[3,5],[4,6]]){
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb[f]);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex[colour],0);
    if(depth)gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,tex[depth],0);
  }
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  request();
}
function camera(){
  const y=yaw*RAD,p=pitch*RAD,c=[66,0,10];
  E=[Math.cos(p)*Math.sin(y),-Math.cos(p)*Math.cos(y),Math.sin(p)];
  R=[Math.cos(y),Math.sin(y),0];
  U=[-Math.sin(p)*Math.sin(y),Math.sin(p)*Math.cos(y),Math.cos(p)];
  k=Math.min((W-(W<700?90:60))/195,(H-40)/135)*zoom;
  ox=W/2+panX-dot(c,R)*k;oy=H/2+panY+dot(c,U)*k;
}
const P=p=>[ox+dot(p,R)*k,oy-dot(p,U)*k];
function request(){if(!queued)queued=requestAnimationFrame(()=>{queued=0;draw()})}
const bind=(p,name,unit,t)=>{gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(p.u(name),unit)};
function draw(){
  if(!W||!H)return;
  camera();
  gl.viewport(0,0,canvas.width*ss,canvas.height*ss);gl.clearColor(0,0,0,0);
  gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);
  solidPass.use();
  gl.uniformMatrix3fv(solidPass.u('cam'),false,[R[0],U[0],E[0],R[1],U[1],E[1],R[2],U[2],E[2]]);
  const still=p=>p,poses=[still,swing,still,still,still,still,still];
  gl.uniformMatrix4fv(solidPass.u('pose'),false,poses.flatMap(f=>{const o=f([0,0,0]);return[...[[1,0,0],[0,1,0],[0,0,1]].flatMap(e=>[...add(f(e),o,-1),0]),...o,1]}));
  gl.uniform4f(solidPass.u('fit'),2*k/W,2*k/H,2*ox/W-1,1-2*oy/H);
  for(const f of[0,1]){
    gl.bindVertexArray(vao);gl.bindFramebuffer(gl.FRAMEBUFFER,fb[f]);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.uniform1f(solidPass.u('lift'),f?45:0);
    let start=0;
    for(const r of runs){if(r.inner===!!f&&!hidden.has(r.layer))gl.drawElements(gl.TRIANGLES,r.n,gl.UNSIGNED_INT,start*4);start+=r.n}
  }
  gl.disable(gl.DEPTH_TEST);gl.bindVertexArray(empty);
  edgePass.use();gl.uniform1f(edgePass.u('mm'),1/(k*dpr*ss));
  for(const i of[0,1]){
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb[2+i]);
    bind(edgePass,'nm',0,tex[2*i]);bind(edgePass,'dp',1,tex[2*i+1]);gl.drawArrays(gl.TRIANGLES,0,3);
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb[4]);xrayPass.use();
  ['e','dp','me','md'].forEach((n,i)=>bind(xrayPass,n,i,tex[[4,1,5,3][i]]));
  gl.drawArrays(gl.TRIANGLES,0,3);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,canvas.width,canvas.height);
  inkPass.use();bind(inkPass,'e',0,tex[6]);
  gl.uniform1f(inkPass.u('ss'),ss);gl.uniform1f(inkPass.u('thin'),.4*dpr*ss);gl.uniform1f(inkPass.u('thick'),.68*dpr*ss);
  gl.drawArrays(gl.TRIANGLES,0,3);
  annotate();
  for(const b of fig.querySelectorAll('[data-view]')){const[y,p]=VIEWS[b.dataset.view];b.setAttribute('aria-pressed',Math.abs(((yaw-y+540)%360)-180)<.5&&Math.abs(pitch-p)<.5)}
  for(const b of fig.querySelectorAll('[data-opening]'))b.setAttribute('aria-pressed',goal===+b.dataset.opening);
  for(const b of fig.querySelectorAll('[data-layer]'))b.setAttribute('aria-pressed',!hidden.has(b.dataset.layer));
  fig.classList.toggle('moved',zoom!==1||!!panX||!!panY);
  fig.querySelector('[data-step="1"]').disabled=zoom>=MAX;
  fig.querySelector('[data-step="-1"]').disabled=zoom<=.6;
}

// ---------------------------------------------------------------- dimensions and marks, drafted as in plan-3d.js
const n1=v=>v.toFixed(1);
let art;
const stroke=(a,b,color='#666',w=1,dash='',o=1)=>{art+=`<path d="M${n1(a[0])} ${n1(a[1])}L${n1(b[0])} ${n1(b[1])}" stroke="${color}" stroke-width="${w}"${dash&&` stroke-dasharray="${dash}"`}${o<1?` opacity="${o.toFixed(2)}"`:''}/>`};
const word=(p,s,anchor='middle',rot=0,color='#111',o=1)=>{art+=`<text transform="translate(${n1(p[0])} ${n1(p[1])}) rotate(${n1(rot)})" fill="${color}" stroke="none" font-weight="570" text-anchor="${anchor}"${o<1?` opacity="${o.toFixed(2)}"`:''}>${s}</text>`};
function dim(A,B,off,value,o=1){
  if(o<.03)return;
  const a=P(A),b=P(B),a2=P(add(A,off)),b2=P(add(B,off)),L=Math.hypot(b2[0]-a2[0],b2[1]-a2[1]);
  if(L<22)return;
  const u=[(b2[0]-a2[0])/L,(b2[1]-a2[1])/L];
  for(const[p,q]of[[a,a2],[b,b2]]){
    const l=Math.hypot(q[0]-p[0],q[1]-p[1]);
    if(l>12){const n=[(q[0]-p[0])/l,(q[1]-p[1])/l];stroke(add(p,n,4),add(q,n,6),'#999',.9,'',o)}
    stroke([q[0]-5*(u[0]-u[1]),q[1]-5*(u[1]+u[0])],[q[0]+5*(u[0]-u[1]),q[1]+5*(u[1]+u[0])],'#666',1.8,'',o);
  }
  stroke(a2,b2,'#666',1,'',o);
  let ang=Math.atan2(u[1],u[0])*180/Math.PI;
  if(ang>90.1)ang-=180;else if(ang<-89.9)ang+=180;
  const r=ang*RAD;
  word([(a2[0]+b2[0])/2+Math.sin(r)*6,(a2[1]+b2[1])/2-Math.cos(r)*6],value,'middle',ang,'#111',o);
}
// Name, layer, anchor for each side of the hand, direction of the leader on screen, then from above.
const MARKS=[
  ['J5','joints',s=>[0,s*26,0],[-.7,1],[-.4,-1]],
  ['J6','joints',s=>[36,s*30,0],[-.35,-1],[-.5,-1]],
  ['J7','joints',s=>swing([hx,s*22.4,hz]),[-.25,-1],[.1,-1]],
  ['V02','sensors',s=>add(PLAN3D.lens,[.5,s*5,0]),[1,-.2],[-.35,-1],'#075ca8',130],
  ['Doigt mobile','frame',s=>swing([127,s*7,10]),[.9,-.5],[.6,-1]],
  ['Doigt fixe','frame',s=>[118,s*9,-8],[.35,1],null],
  ['Embout','frame',s=>[142.6,s*2,-8.2],[1,.35],[1,.2]],
];
function annotate(){
  art='';
  const side=ramp(Math.abs(E[1]),.985,.998),face=ramp(Math.abs(E[0]),.985,.998),plan=ramp(E[2],.985,.998);
  if(!hidden.has('dims')){
    const axis=(a,b,o)=>{if(o>.03)stroke(P(a),P(b),'#777',.8,'14 4 2 4',o)};
    const flat=Math.max(side,plan);
    axis([-24,0,0],[156,0,0],flat);
    axis([0,0,-24],[0,0,24],side);axis([hx,0,hz-16],[hx,0,hz+16],side);
    axis([0,-32,0],[0,32,0],plan);
    dim([0,0,0],[143,0,0],[0,0,-52],'143',side);
    dim([0,0,0],[123,0,0],[0,0,-38],'123',side);
    dim([0,0,0],[hx,0,0],[0,0,46],'93,5',side);
    dim([76,0,-24.2],[76,0,31.7],[-100,0,0],'56',side);
    dim([68,-26.6,0],[68,26.6,0],[-94,0,0],'53',plan);
    dim([hx,0,0],[123,0,0],[0,-42,0],'29,5',plan);
    dim([0,0,0],[hx,0,0],[0,-42,0],'93,5',plan);
    dim([68,-26.6,-24],[68,26.6,-24],[0,0,-16],'53',face);
    // Gap between the working faces, at the centre of the grip.
    const top=swing([123,0,3.4]);
    if(opening>12)dim([123,0,-3.4],top,[36,0,0],Math.hypot(top[0]-123,top[2]+3.4).toFixed(0),side);
  }
  if(!hidden.has('marks')){
    const above=E[2]>.75,sy=E[1]<=0?-1:1,mirror=R[0]<-.05?-1:1;
    const marks=MARKS.filter(m=>!hidden.has(m[1])&&!(above&&!m[4])&&!(Math.abs(E[0])>.9&&/J[56]/.test(m[0]))).map(([name,,at,dir,up,color='#151515',far])=>{
      let[dx,dy]=above?up:dir;dx*=mirror;
      const s=above&&dy<0?1:sy,p=P(at(s)),l=Math.hypot(dx,dy),len=above&&far&&W>700?far:Math.min(62,34+W*.03);
      return{name,color,p,x:p[0]+dx/l*len,y:p[1]+dy/l*len,right:dx>=0,w:name.length*9+8};
    });
    for(let pass=0;pass<30;pass++)for(let i=0;i<marks.length;i++)for(let j=0;j<i;j++){
      const a=marks[i],b=marks[j],l=m=>m.right?m.x:m.x-m.w,over=22-Math.abs(a.y-b.y);
      if(over>0&&l(a)<l(b)+b.w&&l(b)<l(a)+a.w){const s=a.y>=b.y?1:-1;a.y+=s*over/2;b.y-=s*over/2}
    }
    for(const m of marks){
      m.x=m.right?Math.min(m.x,W-m.w):Math.max(m.x,m.w);
      art+=`<circle cx="${n1(m.p[0])}" cy="${n1(m.p[1])}" r="2.6" fill="${m.color}" stroke="none"/>`;
      stroke(m.p,[m.x,m.y],m.color);
      word([m.x+(m.right?4:-4),m.y+5],m.name,m.right?'start':'end',0,m.color);
    }
  }
  svg.innerHTML=art;
}

// ---------------------------------------------------------------- gestures
const still=()=>{cancelAnimationFrame(move);move=0};
const span=ms=>matchMedia('(prefers-reduced-motion:reduce)').matches?1:ms;
function turn(dx,dy){yaw=(yaw-dx*.4+540)%360-180;pitch=clamp(pitch+dy*.4,-89.9,89.9);request()}
function pan(dx,dy){panX=clamp(panX+dx,-W*zoom,W*zoom);panY=clamp(panY+dy,-H*zoom,H*zoom);request()}
function zoomAt(x,y,next){
  next=clamp(next,.6,MAX);if(Math.abs(next-1)<.02)next=1;
  const f=next/zoom,cx=x-W/2,cy=y-H/2;
  panX=cx-(cx-panX)*f;panY=cy-(cy-panY)*f;zoom=next;
  if(zoom===1&&Math.hypot(panX,panY)<12)panX=panY=0;
  request();
}
function go(y,p){
  still();
  const from=[yaw,pitch,zoom,panX,panY],to=[yaw+((y-yaw+540)%360+360)%360-180,p,1,0,0],t0=performance.now(),time=span(520);
  const tick=now=>{
    const t=ramp(now-t0,0,time);
    [yaw,pitch,zoom,panX,panY]=from.map((v,i)=>v+t*(to[i]-v));
    if(t<1)move=requestAnimationFrame(tick);else{move=0;yaw=(yaw+540)%360-180}
    request();
  };
  move=requestAnimationFrame(tick);
}
function open(angle){
  cancelAnimationFrame(turning);goal=angle;
  const from=opening,t0=performance.now(),time=span(450);
  const tick=now=>{
    const t=ramp(now-t0,0,time);opening=from+(goal-from)*t;request();
    if(t<1)turning=requestAnimationFrame(tick);
  };
  turning=requestAnimationFrame(tick);
}
fig.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;
  const d=b.dataset;
  if(d.layer){if(!hidden.delete(d.layer))hidden.add(d.layer);request()}
  else if(d.opening)open(+d.opening);
  else if(d.view)go(...VIEWS[d.view]);
  else if(d.step==='0')go(...VIEWS.iso);
  else if(d.step){still();zoomAt(W/2,H/2,zoom*(+d.step>0?1.5:1/1.5))}
});
const point=e=>{const r=view.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]};
const held=new Map();
view.addEventListener('pointerdown',e=>{still();held.set(e.pointerId,point(e));view.setPointerCapture(e.pointerId)});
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
view.addEventListener('wheel',e=>{
  if(!e.ctrlKey&&!e.metaKey)return;
  e.preventDefault();still();zoomAt(...point(e),zoom*Math.exp(-clamp(e.deltaY,-40,40)*.01));
},{passive:false});
view.addEventListener('dblclick',e=>{e.preventDefault();zoomAt(...point(e),zoom*2)});
view.addEventListener('keydown',e=>{
  const a={ArrowLeft:[-20,0],ArrowRight:[20,0],ArrowUp:[0,-20],ArrowDown:[0,20]}[e.key];
  if(a)turn(...a);else if(e.key==='+'||e.key==='=')zoomAt(W/2,H/2,zoom*1.3);else if(e.key==='-')zoomAt(W/2,H/2,zoom/1.3);else return;
  e.preventDefault();still();
});
canvas.addEventListener('webglcontextlost',()=>{fig.textContent='La vue 3D s’est arrêtée. Recharger la page.'});
new ResizeObserver(resize).observe(view);
})();
