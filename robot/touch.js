// Orthographic detail sheet for A06. Draw contours from the depth and normal
// buffers, like the assembly sheet, with light shading to distinguish the rubber.
(()=>{
const root=document.querySelector('#touch-detail');
if(!root||typeof TOUCH_PARTS==='undefined')return;
const $=s=>root.querySelector(s), canvas=$('.tip-stage canvas'),stage=$('.tip-stage');
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
const parts={};
for(const [name,[v,f]] of Object.entries(TOUCH_PARTS.meshes)){
  const vertices=Float32Array.from(new Int16Array(bytes(v)),x=>x/TOUCH_PARTS.scale);
  parts[name]={vertices,faces:new Uint16Array(bytes(f)),points:new Float32Array(vertices.length)};
}
const views=[
  {name:'Pince',pieces:'wrist palm jaw axis center glass lens pupil tip',angle:[34,13],opening:28,
   text:'L’embout noir se remplace sans colle. Ouvrir la vue « Coupe » pour voir comment il tient sur le doigt fixe.',
   labels:[['Pivot J7',[93.5,-22.46,15.5],.29,0],['Doigt mobile',[130,-3,9],.78,0,'jaw'],['Poignet',[42,-25,0],.12,1],['Doigt fixe',[122,-7,-9],.57,1],['Embout',[143,0,-8.2],.87,1]]},
  {name:'Monté',pieces:'finger tip',angle:[42,23],slide:true,
   text:'Le silicone graphite prolonge la courbe du doigt. Le col de 8,5 mm se termine par une face plane de 8 mm, à 4 mm devant le tenon.',
   labels:[['Zone de prise',[125,-3,-3.4],.24,0],['Face Ø 8 mm',[143,0,-8.2],.85,1,true],['Col Ø 8,5 mm',[141,-4,-7],.46,1,true]]},
  {name:'Éclaté',pieces:'finger tip',angle:[29,21],slide:true,gap:12,
   text:'Aligner le logement rectangulaire avec la languette du doigt. Pousser jusqu’à ce que le bord du silicone rejoigne le doigt, sans jour.',
   labels:[['Doigt fixe',[122,-4,-3.5],.18,0],['Tenon rainuré',[136.6,-2.5,-7.05],.48,1,'tenon'],['Silicone conducteur',[140,-2,-4.2],.8,0,true]]},
  {name:'Logement',pieces:'tip',angle:[-55,19],
   text:'Deux reliefs souples sont moulés dans le logement. La forme rectangulaire du tenon empêche l’embout de tourner.',
   labels:[['Entrée du tenon',[135,0,-8.2],.22,1],['Bord arrondi',[142.8,0,-3.96],.78,0]]},
  {name:'Coupe',pieces:'cutFinger cutTip',angle:[18,19],slide:true,
   text:'Les deux bourrelets en silicone épousent les rainures du tenon. Déplacer le curseur pour voir comment ils se dégagent. La déformation est schématique.',
   labels:[['Rainure',[136.6,0,-9.35],.45,1],['Bourrelet · 0,35 mm',[136.6,0,-7.05],.76,0,true]]},
  {name:'Bouton',pieces:'finger pressed panel button',angle:[-23,13],
   text:'Le panneau est coupé en deux pour montrer l’appui. Après 1,5 mm de course et 0,5 mm d’écrasement supposé, le doigt rigide reste à 2 mm du panneau.',
   labels:[['Doigt fixe',[123,-1,-3.4],.19,0],['Silicone',[140,-4,-8.2],.57,1],['Bouton enfoncé',[146,0,-9],.84,1],['Panneau',[143,1,1],.78,0]]}
];
const clamp=(v,min,max)=>Math.min(max,Math.max(min,v));
const rubber=name=>['tip','cutTip','pressed'].includes(name);
// Average illumination across the small facets of the rubber taper only.
// Keep the socket, front face and cut plane sharp.
function taperFace(raw,a,b,c){
  return (raw[a]!==raw[b]||raw[a]!==raw[c])&&
    (raw[a+1]!==raw[b+1]||raw[a+1]!==raw[c+1])&&
    (raw[a+2]!==raw[b+2]||raw[a+2]!==raw[c+2]);
}
function taperLight(p,f,raw){
  const light=new Float32Array(p.length),weight=new Uint16Array(p.length);
  for(let i=0;i<f.length;i+=3){
    const a=3*f[i],b=3*f[i+1],c=3*f[i+2];
    if(!taperFace(raw,a,b,c))continue;
    const ax=p[b]-p[a],ay=p[b+1]-p[a+1],az=p[b+2]-p[a+2];
    const bx=p[c]-p[a],by=p[c+1]-p[a+1],bz=p[c+2]-p[a+2];
    const nx=az*by-ay*bz,ny=ax*bz-az*bx,nz=ay*bx-ax*by;
    const value=(.5*nz-.3*nx-.76*ny)/(Math.hypot(nx,ny,nz)||1);
    light[a]+=value;light[b]+=value;light[c]+=value;
    weight[a]++;weight[b]++;weight[c]++;
  }
  for(let i=0;i<p.length;i+=3)light[i]/=weight[i]||1;
  return light;
}
const pad=6;
let active=0,angle,gap,opening,zoom,pan,marks,dirty=false,drag=false,cache={};
function projection([yaw,pitch]){
  const y=yaw*Math.PI/180,p=pitch*Math.PI/180,c=Math.cos(y),s=Math.sin(y),u=Math.sin(p),v=Math.cos(p);
  return [c,s,0,s*u,-c*u,-v,s*v,-c*v,u];
}

// White core, graphite silicone and a diagonal hatch at the cutting plane.
function raster(w,h,objects,scale,thumb){
  const n=w*h;
  const buf=thumb?{}:cache;
  if(buf.size!==n){
    buf.size=n;
    buf.z=new Float32Array(n);buf.id=new Uint8Array(n);
    buf.norm=new Float32Array(n*3);buf.tone=new Uint8ClampedArray(n);
  }
  const {z,id,norm,tone}=buf;
  z.fill(-1e10);id.fill(0);
  objects.forEach((name,part)=>{
    const {points:p,faces:f,vertices:raw}=parts[name];
    const black=rubber(name),section=name.startsWith('cut')||name==='panel'||name==='button';
    const smooth=black?taperLight(p,f,raw):null;
    for(let i=0;i<f.length;i+=3){
      const a=3*f[i],b=3*f[i+1],c=3*f[i+2];
      const x0=p[a],y0=p[a+1],z0=p[a+2],x1=p[b],y1=p[b+1],x2=p[c],y2=p[c+1];
      const ux=x1-x0,uy=y1-y0,uz=p[b+2]-z0,vx=x2-x0,vy=y2-y0,vz=p[c+2]-z0;
      const det=ux*vy-uy*vx;
      if(det>=-1e-6)continue;
      const xmin=Math.max(0,Math.ceil(Math.min(x0,x1,x2))),xmax=Math.min(w-1,Math.floor(Math.max(x0,x1,x2)));
      const ymin=Math.max(0,Math.ceil(Math.min(y0,y1,y2))),ymax=Math.min(h-1,Math.floor(Math.max(y0,y1,y2)));
      if(xmin>xmax||ymin>ymax)continue;
      const dx=(uy*vz-uz*vy)/det,dy=(uz*vx-ux*vz)/det,nz=1/Math.sqrt(1+dx*dx+dy*dy),nx=dx*nz,ny=dy*nz;
      const cut=section&&raw[a+1]===0&&raw[b+1]===0&&raw[c+1]===0;
      const light=clamp(.5*nz-.3*nx-.76*ny,0,1);
      const faceX=name==='pressed'?142.5:143;
      const end=black&&raw[a]===faceX&&raw[b]===faceX&&raw[c]===faceX;
      const rim=black&&!end&&!cut&&Math.min(raw[a],raw[b],raw[c])>=faceX-.25;
      const blend=black&&taperFace(raw,a,b,c);
      const shade=cut?(black?105:254):end?42:rim?64+104*light:black?50+67*light:name==='center'?65:name==='glass'?92:name==='pupil'?30:name==='button'?160+52*light:219+36*light;
      for(let y=ymin;y<=ymax;y++){
        const d=y-y0;
        for(let x=xmin,j=y*w+x;x<=xmax;x++,j++){
          const e=x-x0,nu=e*vy-d*vx,nv=ux*d-uy*e;
          if(nu>1e-5||nv>1e-5||nu+nv<det-1e-5)continue;
          const depth=z0-dx*e-dy*d;
          if(depth<z[j])continue;
          z[j]=depth;id[j]=part+1;
          tone[j]=blend&&!rim?48+67*clamp(smooth[a]+((smooth[b]-smooth[a])*nu+(smooth[c]-smooth[a])*nv)/det,0,1):
            cut&&!thumb&&(x+y)%(7*scale)<scale?(black?210:160):shade;
          norm[j*3]=nx;norm[j*3+1]=ny;norm[j*3+2]=nz;
        }
      }
    }
  });
  const image=new ImageData(w,h),pixels=image.data;
  // Suppress tessellation edges. A depth jump or a crease remains a fine line.
  const radius=thumb?1:scale,crease=objects.map(name=>rubber(name)?.55:.875);
  for(let y=0;y<h;y++)for(let x=0,j=y*w;x<w;x++,j++){
    if(!id[j])continue;
    let color=tone[j];
    for(let k=0;k<4;k++){
      const q=j+(k===0?-radius:k===1?radius:k===2?-w*radius:w*radius);
      if(q<0||q>=n||(k===0&&x<radius)||(k===1&&x+radius>=w)||!id[q]){color=18;break}
      if(id[q]!==id[j]){if(k%2===0)color=24;continue}
      const m=j*3,t=q*3;
      if((k%2===0&&norm[m]*norm[t]+norm[m+1]*norm[t+1]+norm[m+2]*norm[t+2]<crease[id[j]-1])||
         z[j]-z[q]>radius*(3+1/Math.max(.09,norm[m+2]))){color=30;break}
    }
    const offset=j*4;
    pixels[offset]=pixels[offset+1]=pixels[offset+2]=color;pixels[offset+3]=255;
  }
  return image;
}
// Axial clearance illustrated on the two internal ribs only. The profile is
// the rigid tongue from nano_arm.py. This is not a silicone stress model.
function liftRib(x,y,z,gap){
  const profile=TOUCH_PARTS.profile,axis=TOUCH_PARTS.axisZ;
  const h=Math.abs(z-axis);
  if(gap<=0||x<135.69||x>137.51||Math.abs(y)>3.01||h<1.14||h>1.51)return z;
  for(let i=1;i<profile.length;i++){
    const [b,hb]=profile[i];
    if(x+gap>b)continue;
    const [a,ha]=profile[i-1];
    const clearance=ha+(hb-ha)*(x+gap-a)/(b-a);
    return axis+Math.sign(z-axis)*Math.max(h,clearance);
  }
  return z;
}
function draw(target,spec,rotation,offset,mag,move,labels,thumb=false){
  const width=target.clientWidth,height=target.clientHeight;
  if(!width||!height)return;
  const size=drag&&!thumb?1:2;
  const w=Math.round(width*size),h=Math.round(height*size);
  const a=(thumb?spec.opening||0:opening)*Math.PI/180,cs=Math.cos(a),sn=Math.sin(a);
  const [hx,,hz]=TOUCH_PARTS.hinge;
  const swing=(x,y,z)=>[hx+cs*(x-hx)-sn*(z-hz),y,hz+sn*(x-hx)+cs*(z-hz)];
  if(target.width!==w||target.height!==h){target.width=w;target.height=h}
  const ctx=target.getContext('2d'),rot=projection(rotation),objects=spec.pieces.split(' ');
  let l=Infinity,r=-Infinity,t=Infinity,b=-Infinity;
  for(const name of objects){
    const {vertices:v,points:p}=parts[name],shift=rubber(name)?offset:0;
    for(let j=0;j<v.length;j+=3){
      let x=v[j]+shift,y=v[j+1],z=v[j+2];
      if(name==='jaw')[x,y,z]=swing(x,y,z);
      if(shift>0&&shift<4)z=liftRib(v[j],y,z,shift);
      const u=x*rot[0]+y*rot[1],a=x*rot[3]+y*rot[4]+z*rot[5];
      p[j]=u;p[j+1]=a;p[j+2]=x*rot[6]+y*rot[7]+z*rot[8];
      l=Math.min(l,u);r=Math.max(r,u);t=Math.min(t,a);b=Math.max(b,a);
    }
  }
  const mobile=width<570;
  const k=mag*Math.min(w*(thumb?.88:mobile?.92:.82)/(r-l),h*(thumb?.85:.66)/(b-t));
  const ox=w/2-(l+r)*k/2+move[0]*size,oy=h/2-(t+b)*k/2+move[1]*size;
  for(const name of objects){
    const p=parts[name].points;
    for(let j=0;j<p.length;j+=3){
      p[j]=ox+k*p[j];p[j+1]=oy+k*p[j+1];p[j+2]*=k;
    }
  }
  ctx.putImageData(raster(w,h,objects,size,thumb),0,0);
  if(thumb)return;
  ctx.setTransform(size,0,0,size,0,0);
  const project=([x,y,z],cap=false)=>{
    if(cap){z=liftRib(x,y,z,offset);x+=offset}
    return [(ox+k*(x*rot[0]+y*rot[1]))/size,(oy+k*(x*rot[3]+y*rot[4]+z*rot[5]))/size];
  };
  if(offset>4){
    ctx.save();ctx.globalCompositeOperation='destination-over';ctx.strokeStyle='#777';
    ctx.setLineDash([5,4]);ctx.beginPath();
    for(const y of [-3,3])for(const z of [-6.7,-9.7]){
      ctx.moveTo(...project([139,y,z]));ctx.lineTo(...project([135,y,z],true));
    }
    ctx.stroke();ctx.restore();
  }
  if(!labels)return;
  ctx.font=(mobile?'11':'14')+'px ui-monospace,Menlo,monospace';ctx.textAlign='center';
  ctx.textBaseline='middle';ctx.lineWidth=1;ctx.strokeStyle=ctx.fillStyle='#141414';
  for(const [text,anchor,s,below,cap] of spec.labels){
    if(cap==='tenon'&&offset<4)continue;
    const [x,y]=cap==='jaw'?project(swing(...anchor)):project(anchor,cap===true),half=ctx.measureText(text).width/2+pad;
    const ax=clamp(width*s,half,width-half),ay=below?height-22:24;
    const elbow=ay+(below?-14:14);
    ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(ax,elbow);ctx.stroke();
    ctx.beginPath();ctx.arc(x,y,3,0,2*Math.PI);ctx.fill();
    ctx.save();ctx.strokeStyle='white';ctx.lineWidth=1;ctx.stroke();ctx.restore();
    ctx.fillText(text,ax,ay);
  }
}

const slider=$('input'),controls=$('.tip-views'),buttons=views.map((view,i)=>{
  const button=document.createElement('button');
  button.type='button';
  button.innerHTML='<canvas aria-hidden="true"></canvas>'+view.name;
  button.onclick=()=>select(i);
  controls.append(button);
  return button;
});
function render(){
  if(dirty)return;
  dirty=true;
  requestAnimationFrame(()=>{
    dirty=false;
    const view=views[active];
    draw(canvas,view,angle,gap,zoom,pan,marks);
    $('#tip-keys').textContent=zoom>1?'Glisser pour déplacer':'Glisser pour tourner';
    $('.tip-reset').disabled=marks&&gap===(view.gap||0)&&opening===(view.opening||0);
    $('[data-mag="1"]').disabled=zoom>=4;
    $('[data-mag="-1"]').disabled=zoom<=.6;
  });
}
function select(index){
  active=index;
  const view=views[index];
  angle=view.angle.slice();gap=view.gap||0;opening=view.opening||0;marks=true;zoom=1;pan=[0,0];
  buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  $('.tip-fit').hidden=!(view.slide||view.opening);
  $('.tip-min').textContent=view.opening?'Fermée':'Assemblé';
  $('.tip-max').textContent=view.opening?'Ouverte':'Séparé';
  slider.setAttribute('aria-label',view.opening?'Ouverture de la pince':'Écart entre le doigt et l’embout');
  slider.max=view.opening?60:12;
  slider.step=view.opening?1:.1;
  slider.value=view.opening?opening:gap;
  slider.setAttribute('aria-valuetext',view.opening?opening+'°':gap+' mm');
  describe(view.text);
  render();
}
function describe(text){
  canvas.setAttribute('aria-label',views[active].name+' · '+text);
  $('.tip-description').textContent=text;
}
function magnify(sign){
  zoom=clamp(zoom*1.25**sign,.6,4);
  marks=false;render();
}
for(const button of root.querySelectorAll('[data-mag]'))button.onclick=()=>magnify(+button.dataset.mag);
$('.tip-reset').onclick=()=>select(active);
slider.oninput=()=>{
  const view=views[active];
  if(view.opening)opening=Number(slider.value);
  else gap=Number(slider.value);
  slider.setAttribute('aria-valuetext',view.opening?opening+'°':gap+' mm');
  if(view.slide){
    describe(gap===0&&active===2?views[1].text:
      gap>0&&active===1?views[2].text:view.text);
  }
  render();
};
let pointer;
canvas.onpointerdown=e=>{
  if(pointer||e.button!==0)return;
  canvas.setPointerCapture(e.pointerId);
  pointer={id:e.pointerId,x:e.clientX,y:e.clientY};
};
canvas.onpointermove=e=>{
  if(pointer?.id!==e.pointerId)return;
  const dx=e.clientX-pointer.x,dy=e.clientY-pointer.y;
  if(!dx&&!dy)return;
  pointer.x=e.clientX;pointer.y=e.clientY;
  if(e.shiftKey||zoom>1){
    pan[0]=clamp(pan[0]+dx,-canvas.clientWidth*.48,canvas.clientWidth*.48);
    pan[1]=clamp(pan[1]+dy,-canvas.clientHeight*.48,canvas.clientHeight*.48);
  }
  else {angle[0]-=dx*.5;angle[1]=clamp(angle[1]+dy*.5,-89,89)}
  drag=true;marks=false;render();
};
canvas.onlostpointercapture=()=>{pointer=null;drag=false;render()};
canvas.ondblclick=()=>select(active);
canvas.onkeydown=e=>{
  const step={ArrowLeft:[10,0],ArrowRight:[-10,0],ArrowUp:[0,-10],ArrowDown:[0,10]}[e.key];
  if(step){angle[0]+=step[0];angle[1]=clamp(angle[1]+step[1],-89,89);marks=false;render()}
  else if(e.key==='Home')select(active);
  else if(['+','-','='].includes(e.key))magnify(e.key==='-'?-1:1);
  else return;
  e.preventDefault();
};
select(1);
new ResizeObserver(()=>{
  buttons.forEach((button,i)=>{
    const view=views[i];
    draw(button.firstChild,view,view.angle,view.gap||0,1,[0,0],false,true);
  });
  render();
}).observe(stage);
})();
