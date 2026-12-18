const $=id=>document.getElementById(id);
const {duration,offset,raised,front}=visionData;
const count=raised.length;
const fmt=(x,n=2)=>x.toLocaleString('fr-FR',{minimumFractionDigits:n,maximumFractionDigits:n});
const mm=x=>fmt(x)+' mm';
const reasons={
  missing:'Trop peu de points visibles avec une profondeur valide.',
  shape:'Le disque est partiellement masqué ou sa forme est incertaine.',
  outside:'La position mesurée sort de la zone apprise par le bras.'
};
const flags={limit:'butée dépassée',speed:'survitesse',torque:'couple saturé',balance:'marge statique insuffisante',contact:'contact'};
const names={front:'Bras devant',raised:'Bras relevé'};
const robot=$('robot'),seek=$('seek');
let index=0,mode='raised',ready=false,playing=false,detail=false,start,request;
const current=()=>visionData[mode][index];
seek.max=duration*1000;

function show(ms){
  seek.value=ms;
  const {motion,goal,start:home}=current();
  let frame=home;
  if(motion){
    const t=+seek.value/seek.max*(motion.trace.length-1);
    const i=Math.floor(t),a=motion.trace[i],b=motion.trace[i+1]||a;
    frame=a.map((v,j)=>v+(b[j]-v)*(t-i));
  }
  $('distance').textContent=mm(Math.hypot(...goal.map((v,j)=>v-frame[9+j])));
  $('time').textContent=motion?fmt(seek.value/1000)+' / '+fmt(duration)+' s':'Aucun geste';
  if(ready){
    const marker=[goal[0],goal[1],goal[2]-offset];
    robot.contentWindow.postMessage({type:'nano-reach',frame,goal,detail,marker},'*');
  }
}
function pause(){
  cancelAnimationFrame(request);
  playing=false;
  $('play').textContent=seek.value===seek.max?'Rejouer':'Lire';
}
function tick(now){
  show(Math.min(now-start,+seek.max));
  if(seek.value===seek.max)pause();
  else request=requestAnimationFrame(tick);
}
$('play').onclick=()=>{
  if(playing)return pause();
  if(seek.value===seek.max)show(0);
  playing=true;start=performance.now()-seek.value;
  $('play').textContent='Pause';request=requestAnimationFrame(tick);
};
seek.oninput=()=>{show(+seek.value);pause()};
$('detail').onclick=()=>{
  detail=!detail;
  $('detail').textContent=detail?'Voir Nano entier':'Voir le bras';
  show(+seek.value);
};
function select(n){
  index=(n+count)%count;
  $('pick').value=index;
  for(const key in names)$(key).setAttribute('aria-pressed',String(mode===key));
  const run=current(),m=run.motion;
  for(const key of ['rgb','depth'])$(key).src='data:image/png;base64,'+run[key];
  $('xyz').textContent=m?'Cible estimée · '+run.estimate.map((v,j)=>'XYZ'[j]+' '+fmt(v,0)).join(' · ')+' mm':'Aucune consigne envoyée au bras';
  $('vision').textContent=m?mm(run.perception):'—';
  $('error').textContent=m?mm(m.error):'—';
  $('verdict').textContent=!m?'Départ refusé':m.ok?'Résultat final · Réussi':'Résultat final · Échoué';
  $('reason').textContent=!m?reasons[run.reason]:m.flags.length?m.flags.map(k=>flags[k]).join(' · '):
    m.ok?'Cible tenue sans contact ni dépassement.':'La pince sort de la tolérance de 5 mm.';
  seek.disabled=$('play').disabled=!m;
  show(0);pause();
}
raised.forEach((r,i)=>$('pick').add(new Option('Cible '+(i+1)+' / '+count,i)));
$('pick').onchange=()=>select(+$('pick').value);
$('prev').onclick=()=>select(index-1);
$('next').onclick=()=>select(index+1);
$('rejected').onclick=()=>{
  for(let i=1;i<=count;i++)if(visionData[mode][(index+i)%count].reason)return select(index+i);
};
for(const button of document.querySelectorAll('[data-photo]')){
  button.onclick=()=>{
    const src=$(button.dataset.photo);
    $('zoom').src=src.src;
    $('caption').textContent=src.alt;
    $('photo').showModal();
  };
}
$('close').onclick=()=>$('photo').close();
$('testTitle').textContent=count+' cibles · Deux postures';
function median(values){
  const a=values.sort((a,b)=>a-b),k=Math.floor(a.length/2);
  return a.length?mm((a[k]+a[Math.floor((a.length-1)/2)])/2):'—';
}
for(const key in names){
  $(key).onclick=()=>{mode=key;select(index)};
  const runs=visionData[key].filter(r=>r.motion);
  const row=$('metrics').insertRow();
  for(const value of [names[key],count-runs.length,runs.filter(r=>r.motion.ok).length+' / '+count,
      median(runs.map(r=>r.perception)),median(runs.map(r=>r.motion.error))])row.insertCell().textContent=value;
}
$('csv').onclick=()=>{
  const data=[['Cible','Posture','X mm','Y mm','Z mm','X estimé mm','Y estimé mm','Z estimé mm','Vision mm','Maintien mm','Résultat','Motif']];
  for(const key in names){
    visionData[key].forEach((r,i)=>{
      const m=r.motion;
      data.push([i+1,names[key],...r.goal,...(r.estimate||['','','']),r.perception??'',m?.error??'',
        !m?'Refus':m.ok?'Réussite':'Échec',m?m.flags.map(f=>flags[f]).join(' / '):reasons[r.reason]]);
    });
  }
  const csv=data.map(row=>row.map(v=>typeof v==='number'?String(v).replace('.',','):v).join(';')).join('\r\n');
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}));
  a.download='nano-ai-01b.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
window.addEventListener('message',e=>{
  if(e.source!==robot.contentWindow||e.data!=='nano-reach-ready')return;
  ready=true;$('fallback').hidden=true;show(+seek.value);
});
robot.onload=()=>{
  if(!ready)$('fallback').textContent='Vue 3D indisponible. Vérifie que WebGL 2 est activé et que le fichier nano-s.html est présent.';
};
select(0);
robot.src='nano-s.html#ai-render';
