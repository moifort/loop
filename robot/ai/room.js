const $=id=>document.getElementById(id);
const fmt=(x,n=1)=>x.toLocaleString('fr-FR',{minimumFractionDigits:n,maximumFractionDigits:n});
const cm=x=>fmt(100*x)+' cm';
const rad=Math.PI/180, cases=driveData.cases, robot=$('robot'), seek=$('seek');
const presets={
  demo:{start:[-1.6,-1.25,0],goal:[1.35,1.35,Math.PI/2],floor:0},
  side:{start:[0,-1.6,0],goal:[0,1.6,0],floor:0},
  turn:{start:[0,0,0],goal:[0,0,Math.PI/2],floor:0}
};
const speeds=[...document.querySelectorAll('.speed span')];
const point=([x,y])=>[2500+x*1000,2500-y*1000];
const transform=pose=>'translate('+point(pose)+') rotate('+(-pose[2]/rad)+')';
let mode='after',editing='goal',tilted=true,ready=false,task,run,playing=false,request,last,selected;
const scaleY=()=>tilted?Math.sin(58*rad):1;
const offsetY=()=>2750+(tilted?250:0)-2500*scaleY();
function view(){
  const projection='translate(250 '+offsetY()+') scale(1 '+scaleY()+')';
  for(const id of ['plane','overlay'])$(id).setAttribute('transform',projection);
  $('detail').textContent=tilted?'Vue de dessus':'Vue 3D';
}
function show(ms){
  seek.value=ms;
  const frames=run.frames,t=Number(seek.value)/1000;
  const i=Math.min(frames.length-1,Math.floor(t/(driveData.dt*driveData.steps)));
  const f=frames[i],g=frames[i+1]||f;
  const ratio=g===f?0:Math.min(1,Math.max(0,(t-f.time)/(g.time-f.time)));
  const mix=(a,b)=>a+ratio*(b-a);
  const x=mix(f.x,g.x),y=mix(f.y,g.y),a=mix(f.a,g.a);
  const pose=transform([x,y,a]);
  for(const id of ['heading','backup'])$(id).setAttribute('transform',pose);
  $('path').setAttribute('points',run.points.slice(0,i+1).join(' ')+' '+point([x,y]));
  if(ready)robot.contentWindow.postMessage({type:'nano-drive',pose:[...driveData.folded,-1000*x,1000*y,a/rad],
    spin:f.spin.map((v,j)=>mix(v,g.spin[j])),tilted},'*');
  $('time').textContent=fmt(t)+' / '+fmt(run.time)+' s';
  const d=mix(f.error,g.error);
  $('distance').textContent=d>=1?fmt(d,2)+' m':cm(d);
  $('yaw').textContent=fmt(mix(f.yaw,g.yaw)/rad)+'°';
  speeds.forEach((element,j)=>{
    const value=mix(f.rpm[j],g.rpm[j]),length=value/45*50;
    element.querySelector('b').textContent=fmt(Math.abs(value)<.05?0:value);
    const bar=element.querySelector('em');
    bar.style.left=(50+Math.min(0,length))+'%';bar.style.width=Math.abs(length)+'%';
  });
}
function pause(){
  cancelAnimationFrame(request);playing=false;
  $('play').textContent=seek.value===seek.max?'Rejouer':'Lire';
}
function tick(now){
  show(+seek.value+Math.max(0,now-last)*Number($('rate').value));
  last=now;
  if(seek.value===seek.max)pause();
  else request=requestAnimationFrame(tick);
}
$('play').onclick=()=>{
  if(playing)return pause();
  if(seek.value===seek.max)show(0);
  playing=true;last=performance.now();
  $('play').textContent='Pause';request=requestAnimationFrame(tick);
};
seek.oninput=()=>{pause();show(+seek.value)};
$('detail').onclick=()=>{tilted=!tilted;view();show(+seek.value)};
function locate(key){
  editing=key;
  for(const id of ['start','goal'])$(id).setAttribute('aria-pressed',String(id===key));
  $('angleLabel').textContent=key==='goal'?'Cap cible':'Cap départ';
  $('angle').value=Math.round(task[key][2]/rad);
  $('degrees').textContent=$('angle').value+'°';
}
function calculate(custom=false,ms=0){
  if(custom)$('pick').value='custom';
  run=simulateDrive(task,mode);
  run.points=run.frames.map(f=>point([f.x,f.y]).join(','));
  $('origin').setAttribute('transform',transform(task.start));
  $('target').setAttribute('transform',transform(task.goal));
  $('ideal').setAttribute('d','M'+point(task.start)+'L'+point(task.goal));
  $('floor').selectedIndex=task.floor;
  $('gap').textContent=run.gap<=0?'Contact':cm(run.gap);
  $('elapsed').textContent=fmt(run.time,2)+' s';
  $('error').textContent=cm(run.error)+' · '+fmt(run.yaw/rad)+'°';
  $('slip').textContent=fmt(run.slip*100)+' cm/s';
  $('peak').textContent=fmt(run.torque,3)+' N·m';
  const site=p=>fmt(p[0],2)+' / '+fmt(p[1],2);
  $('coords').textContent='Départ '+site(task.start)+' m   →   Cible '+site(task.goal)+' m';
  $('verdict').textContent=run.ok?'Résultat final · Réussi':'Résultat final · Échoué';
  $('reason').textContent=run.ok?'Arrêt à '+cm(run.error)+' de la cible, avec un écart de '+fmt(run.yaw/rad)+'°.':
    {wall:'Arrêt au contact du mur.',time:'Délai de 65 s atteint.',speed:'Limite de vitesse dépassée.'}[run.reason];
  seek.max=Math.round(run.time*1000);
  locate(editing);show(ms);pause();
}
function select(key){
  if(key==='custom')return;
  selected=key;
  $('pick').value=key;
  const {start,goal,floor}=presets[key]||cases[Number(key)];
  task={start:[...start],goal:[...goal],floor};
  calculate();
}
function move(x,y){
  // Bound the centre by the circumscribed radius even during a pivot.
  const limit=v=>Math.max(-2.14,Math.min(2.14,Math.round(v*100)/100));
  task[editing]=[limit(x),limit(y),task[editing][2]];
  calculate(true);
}
$('room').onclick=e=>{
  const box=$('room').getBoundingClientRect();
  const x=(e.clientX-box.left)*5500/box.width-250;
  const y=((e.clientY-box.top)*5500/box.height-offsetY())/scaleY();
  if(x>=0&&x<=5000&&y>=0&&y<=5000)move((x-2500)/1000,(2500-y)/1000);
};
$('room').onkeydown=e=>{
  const delta={ArrowDown:[0,-.05],ArrowUp:[0,.05],ArrowLeft:[-.05,0],ArrowRight:[.05,0]}[e.key];
  if(delta){e.preventDefault();move(task[editing][0]+delta[0],task[editing][1]+delta[1])}
};
for(const id of ['start','goal'])$(id).onclick=()=>locate(id);
$('angle').oninput=()=>{task[editing][2]=Number($('angle').value)*rad;calculate(true)};
$('floor').onchange=()=>{task.floor=$('floor').selectedIndex;calculate(true)};
cases.forEach((v,i)=>$('pick').add(new Option('Essai '+(i+1)+' / '+cases.length,String(i))));
const choices=Array.from($('pick').options,o=>o.value);
$('pick').add(new Option('Trajet personnalisé','custom'));
$('pick').lastChild.disabled=true;
$('pick').onchange=()=>select($('pick').value);
$('prev').onclick=()=>select(choices[(choices.indexOf(selected)+choices.length-1)%choices.length]);
$('next').onclick=()=>select(choices[(choices.indexOf(selected)+1)%choices.length]);
$('reset').onclick=()=>select(selected);
for(const id of ['before','after'])$(id).onclick=()=>{
  mode=id;
  for(const key of ['before','after'])$(key).setAttribute('aria-pressed',String(mode===key));
  calculate(false,seek.value===seek.max?driveData.timeout*1000:+seek.value);
};
const floorName=n=>$('floor').options[n].text;
for(let i=0;i<4;i++){
  const group=i===3?cases:cases.filter(v=>v.floor===i);
  const count=key=>group.filter(v=>v[key].ok).length+' / '+group.length;
  const row=$('metrics').insertRow();
  for(const text of [i===3?'Total':floorName(i),count('before'),count('after'),cm(Math.max(...group.map(v=>v.after.error)))])row.insertCell().textContent=text;
}
function download(name,rows){
  const csv=rows.map(row=>row.map(v=>String(v).replace('.',',')).join(';')).join('\r\n');
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}));
  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
$('csv').onclick=()=>{
  const rows=[['Trajet','Adhérence','Réseau','Départ X m','Y m','Cap rad','Cible X m','Y m','Cap rad','Réussite','Durée s','Écart m','Cap rad','Mur m','Pic tr/min','Couple N·m','Glissement m/s']];
  cases.forEach((v,i)=>['before','after'].forEach(key=>{
    const r=v[key];
    rows.push([i+1,floorName(v.floor),key==='before'?'Avant':'Après',...v.start,...v.goal,r.ok?'Oui':'Non',r.time,r.error,r.yaw,r.gap,r.rpm,r.torque,r.slip]);
  }));
  download('nano-ai-02.csv',rows);
};
$('save').onclick=()=>download('nano-trajet.csv',[
  ['Temps s','X m','Y m','Cap rad','AG tr/min','AD tr/min','RG tr/min','RD tr/min','Distance m','Écart rad'],
  ...run.frames.map(v=>[v.time,v.x,v.y,v.a,...v.rpm,v.error,v.yaw])
]);
window.addEventListener('message',e=>{
  if(e.source!==robot.contentWindow||e.data!=='nano-drive-ready')return;
  ready=true;$('fallback').hidden=true;$('backup').style.display='none';show(+seek.value);
});
robot.onload=()=>{$('fallback').hidden=ready};
view();select('demo');robot.src='nano-s.html#ai-drive';
