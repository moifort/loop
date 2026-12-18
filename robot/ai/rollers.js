const $=id=>document.getElementById(id);
const {tests,period,profile,folded}=rollerData;
const wheelNames=['Avant G','Avant D','Arrière G','Arrière D'];
const names={straight:'Ligne droite',side:'Pas latéral',turn:'Pivot de 90°',diagonal:'Diagonale · sol glissant',brake:'Freinage',rug:'Tapis de 4 mm',low:'Seuil de 5 mm',high:'Seuil de 12 mm'};
const labels={ok:'Réussi',time:'Délai',speed:'Vitesse',wall:'Mur',tilt:'Bascule'};
const fmt=(x,n=1)=>x.toLocaleString('fr-FR',{minimumFractionDigits:n,maximumFractionDigits:n});
const robot=$('robot'),seek=$('seek'),pick=$('pick'),view=$('view');
const frameMs=period*1000;
const selectedSeries=t=>$('resolution').value==='fine'?t.fine:t;
let ready=false,mode='after',test,run,request,playing=false,previous,peak;
const wheels=wheelNames.map((name,i)=>{
  const row=$('measure').tBodies[0].insertRow();
  const b=document.createElement('button');
  b.textContent=name;
  b.onclick=()=>inspect(+view.value===i?-1:i);
  row.insertCell().append(b);
  row.insertCell();row.insertCell();
  row.insertCell().innerHTML='<span></span><i></i>';
  return row;
});
function show(ms){
  seek.value=ms;
  const t=+seek.value/frameMs,i=Math.floor(t),a=run.frames[i],b=run.frames[i+1]||a;
  const f=a.map((v,j)=>j>=60?v:v+(b[j]-v)*(t-i));
  const len=Math.hypot(...f.slice(3,7));
  for(let j=3;j<=6;j++)f[j]/=len;
  if(ready)robot.contentWindow.postMessage({type:'nano-rollers',frame:f,folded,profile,inspect:+view.value,step:Math.round(test.height*1000)},'*');
  $('time').textContent=fmt(+seek.value/1000,2)+' / '+fmt(run.seconds,2)+' s';
  for(const [j,row] of wheels.entries()){
    const speed=f[51+j],load=f[55+j];
    row.cells[1].textContent=fmt(Math.abs(speed)<.05?0:speed);
    row.cells[2].textContent=f[60+j]||'—';
    row.querySelector('span').textContent=fmt(load);
    row.querySelector('i').style.width=Math.min(92,load*.85)+'%';
  }
  $('tilt').textContent=fmt(2*Math.asin(Math.min(1,Math.hypot(f[4],f[5])))*180/Math.PI,2)+'°';
  $('slip').textContent=fmt(f[59])+' mm/s';
  if(test.name==='brake'){
    const stop=run.frames[Math.round(3/period)];
    $('gap').textContent=t<3/period?'À 3 s':fmt(Math.hypot(f[0]-stop[0],f[1]-stop[1]))+' mm';
  }else if(test.name==='turn'){
    const yaw=Math.atan2(2*(f[3]*f[6]+f[4]*f[5]),1-2*(f[5]**2+f[6]**2));
    $('gap').textContent=fmt(Math.abs(test.goal[2]-yaw)*180/Math.PI)+'°';
  }else $('gap').textContent=fmt(Math.hypot(test.goal[0]*1000-f[0],test.goal[1]*1000-f[1]))+' mm';
  const x=620*seek.value/seek.max;
  for(const attr of ['x1','x2'])$('trend').querySelector('line').setAttribute(attr,x);
}
function pause(){
  cancelAnimationFrame(request);playing=false;
  $('play').textContent=seek.value===seek.max?'Rejouer':'Lire';
}
function tick(now){
  show(+seek.value+Math.max(0,now-previous)*Number($('rate').value));
  previous=now;
  if(seek.value===seek.max)pause();
  else request=requestAnimationFrame(tick);
}
$('play').onclick=()=>{
  if(playing)return pause();
  if(seek.value===seek.max)show(0);
  previous=performance.now();playing=true;
  $('play').textContent='Pause';request=requestAnimationFrame(tick);
};
function jump(ms){show(ms);pause()}
seek.oninput=()=>jump(+seek.value);
$('trend').onclick=e=>{
  const box=$('trend').getBoundingClientRect();
  jump((e.clientX-box.left)*seek.max/box.width);
};
$('peak').onclick=()=>jump(peak*frameMs);
function inspect(index){
  view.value=index;
  wheels.forEach((row,i)=>row.querySelector('button').setAttribute('aria-pressed',String(i===index)));
  const selected=index<0?1:index;
  const values=run.frames.map(f=>f[55+selected]);
  const max=Math.max(...values);
  peak=values.indexOf(max);
  $('plotLabel').textContent=wheelNames[selected]+' · Appui maximal '+fmt(max)+' N';
  $('trend').querySelector('path').setAttribute('d',values.map((v,i)=>(i?'L':'M')+(620*i/(values.length-1))+' '+(57-54*v/Math.max(1,max))).join(''));
  show(+seek.value);
}
view.onchange=()=>inspect(+view.value);
function choose(i,keep=false){
  const end=keep&&seek.value===seek.max;
  const ms=keep?+seek.value:0;
  pick.selectedIndex=(i+tests.length)%tests.length;
  test=tests[pick.selectedIndex];run=selectedSeries(test)[mode];
  seek.max=(run.frames.length-1)*frameMs;
  $('distanceLabel').textContent=test.name==='brake'?'Depuis le freinage':test.name==='turn'?'Écart de cap':'Distance à la cible';
  $('rpm').textContent=fmt(run.rpm)+' tr/min';
  $('verdict').textContent=run.reason==='ok'?'Essai réussi':({time:'Arrêt hors cible',speed:'Vitesse dépassée',wall:'Contact avec un mur',tilt:'Inclinaison excessive'})[run.reason];
  $('reason').textContent=run.reason==='time'?'Après 17 s, il reste '+fmt(run.mm/10)+' cm à parcourir.':
    run.reason==='speed'?'La roue dépasse la référence de 45 tr/min.':
    test.name==='brake'?'Déplacement maximal de '+fmt(run.stop)+' mm après la consigne d’arrêt.':
    'Écart final de '+fmt(run.mm)+' mm et '+fmt(run.angle,2)+'°.';
  $('sensitivity').textContent=test[mode].reason===test.fine[mode].reason?'':
    'Résultat non confirmé. À 1 ms et 0,5 ms, les deux simulations donnent des verdicts différents.';
  for(const id of ['before','after'])$(id).setAttribute('aria-pressed',String(mode===id));
  [...$('tests').tBodies[0].rows].forEach((row,j)=>{
    row.classList.toggle('selected',j===pick.selectedIndex);
    row.querySelector('button').setAttribute('aria-current',String(j===pick.selectedIndex));
  });
  jump(end?+seek.max:ms);inspect(+view.value);
}
for(const id of ['before','after'])$(id).onclick=()=>{mode=id;choose(pick.selectedIndex,true)};
$('next').onclick=()=>choose(pick.selectedIndex+1);
$('prev').onclick=()=>choose(pick.selectedIndex-1);
pick.onchange=()=>choose(pick.selectedIndex);
tests.forEach(({name})=>pick.add(new Option(names[name],name)));
function summary(){
  $('reportTitle').textContent='Essais à '+$('resolution').selectedOptions[0].textContent;
  $('tests').tBodies[0].replaceChildren();
  tests.forEach(testCase=>{
  const {name}=testCase,i=tests.indexOf(testCase);
  const {before,after}=selectedSeries(testCase);
  const row=$('tests').tBodies[0].insertRow();
  const button=document.createElement('button');
  button.className='jump';button.textContent=names[name];button.onclick=()=>choose(i);
  row.insertCell().append(button);
  for(const r of [before,after]){
    const cell=row.insertCell();
    cell.textContent=labels[r.reason];
    if(r.reason!=='ok')cell.classList.add('failure');
  }
  for(const value of [fmt(after.seconds,2)+' s',fmt(after.tilt,2)+'°',fmt(name==='brake'?after.stop:after.mm)+' mm'])row.insertCell().textContent=value;
});
}
$('resolution').onchange=()=>{summary();choose(pick.selectedIndex,true)};
$('phases').textContent='À 1 ms, en variant la position initiale des galets, le contrôleur 02.1 réussit '+
 tests.filter(t=>t.variants).map(t=>{
   const attempts=[t.after,...t.variants];
   return attempts.filter(r=>r.reason==='ok').length+' essais sur '+attempts.length+' à '+(t.height*1000)+' mm';
 }).join(' et ')+'.';
$('csv').onclick=()=>{
  const columns=['Essai','Commande','Pas ms','Temps s','X mm','Y mm','Z mm','Quaternion W','QX','QY','QZ'];
  for(const name of wheelNames)columns.push(name+' rad',...Array.from({length:10},(_,i)=>name+' galet '+(i+1)+' rad'));
  columns.push(...wheelNames.map(n=>n+' tr/min'),...wheelNames.map(n=>n+' N'),'Glissement mm/s',...wheelNames.map(n=>n+' galet en appui'));
  const rows=[columns];
  for(const t of tests)for(const key of ['before','after'])for(const series of [t,t.fine]){
    series[key].frames.forEach((f,i)=>rows.push([names[t.name],key==='before'?'02':'02.1',series===t?1:.5,i*frameMs/1000,...f]));
  }
  const csv=rows.map(row=>row.map(v=>typeof v==='number'?String(v).replace('.',','):v).join(';')).join('\r\n');
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}));
  a.download='nano-02-1.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
window.addEventListener('message',e=>{
  if(e.source!==robot.contentWindow||e.data!=='nano-rollers-ready')return;
  ready=true;$('fallback').hidden=true;show(+seek.value);
});
robot.onload=()=>{if(!ready)$('fallback').textContent='La relecture 3D nécessite WebGL 2. Les données restent disponibles.'};
summary();
choose(tests.findIndex(t=>t.name==='low'));
robot.src='nano-s.html#ai-rollers';
