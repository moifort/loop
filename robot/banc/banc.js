const $=s=>document.querySelector(s);
const fr=(v,d=1)=>(Math.round(v*10**d)/10**d+0).toLocaleString('fr-FR',{minimumFractionDigits:d,maximumFractionDigits:d});
// key, label, unit, min, max, step, name used by banc.py
const sliders=[['ballast','Lest','kg',0,16,.1,'lest'],['load','Charge dans la pince','kg',0,1.5,.05,'charge'],
  ['track','Écart entre les roues, largeur','mm',160,320,2,'voie'],['wheelbase','Écart entre les roues, longueur','mm',400,600,5,'empattement'],
  ['upperLength','Bras','mm',300,480,5,'bras'],['foreLength','Avant-bras','mm',260,440,5,'avant_bras'],
  ['s3','Section 3, en haut du S','kg',.3,1.2,.001,'s3'],['battery','Batterie','kg',1,5,.1,'batterie'],
  ['cap0','Couple du moteur J1','N·m',10,30,.1,'couple_j1'],['cap4','Couple du moteur J5','N·m',.5,3,.01,'couple_j5']];
const presets=[['Nano actuel',{}],['Lest −2 kg',{ballast:8.8}],['Roues écartées de 4 cm',{track:244}],
  ['Roues écartées, lest 6 kg',{track:244,ballast:6}],['Bras +3 cm',{upperLength:410}],['Charge 1 kg',{load:1}]];
let data,base,ref,now,pending,job=0;

const step=k=>sliders.find(s=>s[0]===k);
const digits=k=>{const s=step(k)[5];return s>=1?0:s>=.1?1:s>=.01?2:3};
const show=(k,v)=>fr(v,digits(k))+' '+step(k)[2];
// A slider rounds its value: keep the exact current one until it is moved.
const touched=new Set();
function current(){
  const p={...base};
  for(const k of touched)p[k]=+$('#s-'+k).value;
  return Bench.resize(p,data);
}
function payload(v){return v===null?'aucune':v>=5?'5 kg ou plus':fr(v,2)+' kg'}
function verdict(r){return r.problems.length?r.problems.join(', '):'Tient ses réserves'}
function render(){
  pending=0;
  now=Bench.evaluate(data,current());
  const v=$('#verdict'),text=verdict(now);
  v.textContent=text[0].toUpperCase()+text.slice(1);
  v.classList.toggle('warn',now.problems.length>0);
  $('#why').textContent=`Geste le plus instable : ${now.worst}.`;
  const rows=[
    ['Masse à vide','',r=>fr(r.empty)+' kg',()=>true],
    ['Marge à l’arrêt','20 mm minimum',r=>fr(r.still)+' mm',r=>r.still>=20],
    ['Marge au freinage','10 mm minimum',r=>fr(r.brake)+' mm',r=>r.brake>=10],
    ['Lest minimum','pour garder ces deux marges',r=>r.lest===null?'plus de 40 kg':fr(r.lest)+' kg',()=>true],
    ...['J1 · Bascule','J2 · Rotation','J3 · Épaule','J4 · Coude','J5 · Poignet'].map((n,i)=>
      [n,'part du couple utilisée',r=>Math.round(r.use[i]*100)+' %',r=>r.use[i]<=1]),
    ['Charge maximale, bras tendu devant','',r=>payload(r.front),()=>true],
    ['Charge maximale, bras tendu de côté','',r=>payload(r.side),()=>true]];
  $('#compare tbody').innerHTML=rows.map(([a,b,f,ok])=>`<tr><td>${a}${b?`<small>${b}</small>`:''}</td><td>${f(ref)}</td><td class="${ok(now)?'':'warn'}">${f(now)}</td></tr>`).join('');
  $('#bars').innerHTML=[...now.scenarios].sort((a,b)=>a.brake-b.brake).slice(0,8).map(s=>
    `<div class="bar${s.brake<10?' warn':''}"><span>${s.label}</span><i><b style="width:${Math.max(0,Math.min(100,s.brake))}%"></b></i><span>${fr(s.brake)} mm</span></div>`).join('');
  for(const [k] of sliders){
    const el=$('#s-'+k),label=el.parentElement,changed=touched.has(k)&&+el.value!==base[k];
    label.classList.toggle('changed',changed);
    label.querySelector('output').textContent=show(k,touched.has(k)?+el.value:base[k])+(changed?` (actuel ${show(k,base[k])})`:'');
  }
  const hash=[...touched].map(k=>step(k)[6]+'='+$('#s-'+k).value).join('&');
  history.replaceState(null,'',hash?'#'+hash:location.pathname+location.search);
}
function later(){job++;$('#doubt').textContent='';if(!pending)pending=requestAnimationFrame(render)}
function set(values){
  touched.clear();
  for(const [k] of sliders)$('#s-'+k).value=base[k];
  for(const [k,v] of Object.entries(values)){$('#s-'+k).value=v;touched.add(k)}
  later();
}
// 100 robots with estimated masses and motor torques off by up to 20 %.
async function doubt(){
  const id=++job,out=$('#doubt'),count=100,tally={};
  let good=0,i=0;
  for(const r of Bench.draws(data,current(),count,.2)){
    if(id!==job)return;
    i++;
    if(!r.problems.length)good++;
    r.problems.forEach(p=>tally[p]=(tally[p]||0)+1);
    if(i%4===0){out.textContent=`Essai ${i} sur ${count}…`;await new Promise(done=>setTimeout(done))}
  }
  if(id!==job)return;
  const why=Object.entries(tally).sort((a,b)=>b[1]-a[1]).map(([p,n])=>`${p} ${n} fois`).join(', ');
  out.textContent=`${good} robots sur ${count} tiennent leurs réserves si chaque masse et chaque couple moteur peut se tromper de 20 %.${why?' Échecs : '+why+'.':''}`;
}
function checks(){
  const {families,rows}=benchChecks,done=rows.filter(r=>r.state),ok=done.filter(r=>r.state==='ok');
  $('#checksum').textContent=`${ok.length} contrôles sur ${rows.length} passent.`+
    (done.length<rows.length?` ${rows.length-done.length} pas encore lancés.`:'')+(done.length?` Dernier passage le ${done.map(r=>r.date).sort().at(-1).split('-').reverse().join('/')}.`:'');
  const state={ok:'Passe',echec:'Échec','trop long':'Trop long'};
  $('#catalog').innerHTML=Object.entries(families).map(([f,name])=>{
    const list=rows.filter(r=>r.family===f);
    const body=`<table><thead><tr><th>Question</th><th>État</th><th>Durée</th></tr></thead><tbody>${list.map(r=>
      `<tr title="${r.command}"><td>${r.question}</td><td class="${r.state==='ok'?'':'warn'}">${state[r.state]||'À lancer'}</td><td>${r.seconds==null?'':r.seconds<60?r.seconds+' s':Math.round(r.seconds/60)+' min'}</td></tr>`).join('')}</tbody></table>`;
    return `<h3>${name}</h3>${body}`;
  }).join('');
}
(async()=>{
  checks();
  const bytes=Uint8Array.from(atob(benchPoses),c=>c.charCodeAt(0));
  data=JSON.parse(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
  base=Bench.settings(data);
  ref=Bench.evaluate(data,base);
  $('#sliders').innerHTML=sliders.map(([k,label,,min,max,st])=>
    `<label><span>${label}</span><output></output><input type="range" id="s-${k}" min="${min}" max="${max}" step="${st}" aria-label="${label}"></label>`).join('');
  for(const [k] of sliders)$('#s-'+k).oninput=()=>{touched.add(k);later()};
  $('.presets').innerHTML=presets.map(([n],i)=>`<button data-i="${i}">${n}</button>`).join('');
  $('.presets').onclick=e=>{const b=e.target.closest('button');if(b)set(presets[b.dataset.i][1])};
  $('#random').onclick=doubt;
  $('#copy').onclick=async()=>{
    const text=[...touched].map(k=>step(k)[6]+'='+$('#s-'+k).value).join(', ')||'Nano actuel';
    try{await navigator.clipboard.writeText(text);$('#copied').textContent='Copié : '+text}
    catch{$('#copied').textContent=text}
  };
  const start={};
  for(const part of location.hash.slice(1).split('&')){
    const [name,v]=part.split('='),s=sliders.find(s=>s[6]===name);
    if(s&&v&&Number.isFinite(+v))start[s[0]]=Math.min(s[4],Math.max(s[3],+v));
  }
  set(start);
})();
