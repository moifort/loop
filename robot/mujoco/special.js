'use strict';
const byId=id=>document.getElementById(id);
const {runs,sweep}=specialData;
const num=(n,d=1)=>n.toLocaleString('fr-FR',{maximumFractionDigits:d});
const mm=n=>num(n)+' mm';
const families={
  handle:['anses','Anses','Masse du mug','Seule la petite tasse passe le test. Le patin fixe est déjà dans l’anse. La prise haute du mug de 400 g trompe le seuil initial de 4 pixels.',
    'À 4 pixels, les six prises hautes sont autorisées à tort. À 2 pixels, celle de 175 g passe encore avec une levée de 25,2 mm. Le seuil ne suffit donc pas pour autoriser une prise autonome.'],
  glass:['verre','Verre transparent','Contraste sur 255','Le même flacon de 300 g est soulevé avec ou sans bande colorée. Sans contraste suffisant, V02 ne peut pas confirmer sa présence.',
    'Le flacon de 54 mm reste identique. Seule l’atténuation de l’image change. À 32 niveaux, le repère dérive. À 36 et 45, le transport aboutit. Ces valeurs dépendent du rendu synthétique.'],
  cloth:['linge','Linge','Masse de la bande','Trois bandes quittent entièrement la table. La serviette lourde et le tissu glissant restent pincés mais glissent de plus de 5 mm.',
    'À longueur et adhérence constantes, le modèle du t-shirt reste dans la tolérance jusqu’à 300 g parmi les masses testées. À 350 g, son bord glisse de plus de 5 mm.']
};
const labels={
 espresso:'Tasse à café',mug:'Mug · centre',high:'Mug · prise haute',wet:'Anse glissante',full:'Mug chargé',tight:'Anse étroite',
 clear:'Flacon clair',rim:'Flacon contrasté',label:'Bande colorée',slippery:'Flacon glissant',small:'Petit verre',wide:'Verre large',
 sock:'Chaussette',cloth:'Lavette',shirt:'T-shirt plié',towel:'Serviette lourde',damp:'Tissu glissant',flat:'Linge à plat'
};
const statusText={held:'Transport réussi',lost:'Levée insuffisante',blocked:'Accès refusé',doubt:'Vue incertaine',fall:'Glissement',drag:'Appui résiduel',tilt:'Trop incliné'};
const decisionText={confirm:'Départ',unknown:'Vue incertaine',drift:'Dérive',no_load:'Effort absent'};
const blocked={
 tight:'Avec 9 mm de profondeur libre, le patin de 8 mm n’a pas les 2 mm de marge prévus.',
 wide:'Le diamètre de 72 mm dépasse l’ouverture utile de 62,9 mm.',
 flat:'Aucun bord ne dépasse. Le patin inférieur rencontrerait la table.'
};
const buttons=document.querySelectorAll('[data-group]');
const select=byId('scenario'), seek=byId('seek'),play=byId('play');
let run, timer, bounds;
function describe({group,params:p}) {
  if(group==='handle')return `${p[5]} g · Ø ${p[3]} mm · Anse ${p[0]} × ${p[1]} mm · Prise ${p[6]?'à +15 mm':'centrée'} · μ ${num(p[7],2)}`;
  if(group==='glass')return `${p[2]} g · Ø ${p[0]} mm · Contraste ${p[4]}/255 · ${p[5]?'Bande de 22 mm':'Sans bande'} · μ ${num(p[3],2)}`;
  return `${p[2]} g · Bande de ${p[0]} mm · Débord de ${p[4]} mm · μ ${num(p[5],2)}`;
}
function explain(r) {
  if(!r.frames.length)return blocked[r.id];
  if(r.baseline!==r.decision)return 'À 4 pixels, la pince serait partie. À 2 pixels, la dérive du repère interrompt le geste.';
  if(r.status==='held')return 'Les deux patins gardent le contact sur 100 mm. Le point bas reste dégagé en fin de geste.';
  if(r.status==='fall')return `À l’arrivée, le bord a glissé de ${mm(100-r.frames.at(-1).movement)}. La tolérance est de 5 mm.`;
  if(r.status==='doubt')return 'La pince soulève le flacon. La caméra perd le repère et le déplacement est annulé.';
  if(r.id==='slippery')return 'Le flacon bascule et perd le contact avec les patins, malgré la bande colorée.';
  return 'La levée du centre reste sous les 27 mm requis. La dérive de l’image bloque le déplacement.';
}
function draw(i) {
  const {frames,group}=run,f=frames[i],cloth=group==='cloth';
  seek.value=i;
  byId('time').textContent=num(f.t)+' / '+num(frames.at(-1).t)+' s';
  byId('shot').src='data:image/png;base64,'+f.png;
  const [x,y,w,h]=bounds, floor=cloth?-4:-run.params[group==='handle'?4:1]/2;
  const view=byId('view');
  view.setAttribute('viewBox',bounds.join(' '));
  const polys=f.outlines.map((pts,j)=>`<polygon points="${pts.map(([a,b])=>a+','+(-b)).join(' ')}" fill="${j<2?'#202528':'#78c9ba'}" stroke="${j<2?'#111':'#007263'}" stroke-width="0.85"/>`);
  view.innerHTML=`<path fill="#e1e3e5" d="M${cloth?14:x} ${-floor} H${x+w} V${y+h} H${cloth?14:x}Z"/>`+polys.slice(2).join('')+polys[0]+polys[1];
  byId('phase').textContent=i<6?'Levée de contrôle':i<10?'Stabilisation':i===10?'Décision · '+decisionText[run.decision]:i<20?'Transport':'Maintien final';
  byId('readouts').innerHTML=`<span>V03 <b>${num(f.force)} N</b></span><span>V02 <b>${({none:'Aucun repère',edges:'Contour',color:'Couleur',rim:'Contraste'})[f.method]}</b></span><span>Translation <b>${mm(f.movement)}</b></span>`;
  const keys=['lift','height','clearance'], values=frames.flatMap(row=>keys.map(k=>row[k]));
  const low=Math.min(0,...values),high=Math.max(30,...values);
  const px=k=>72+510*k/(frames.length-1),py=v=>19+102*(high-v)/(high-low);
  const paths=keys.map((key,j)=>`<polyline fill="none" stroke="${['#171717','#007263','#a44417'][j]}" stroke-width="2.8" stroke-dasharray="${['none','9 5','3 5'][j]}" points="${frames.map((row,k)=>px(k)+','+py(row[key])).join(' ')}"/>`);
  byId('chart').setAttribute('viewBox','0 0 600 154');
  byId('chart').innerHTML=`<g font-size="17" fill="#595959"><text x="0" y="24">${Math.round(high)} mm</text><text x="0" y="126">${Math.round(low)} mm</text><text x="72" y="149">0 s</text><text x="582" y="149" text-anchor="end">${num(frames.at(-1).t)} s</text></g><path d="M72 19H582 M72 121H582 M${px(10)} 12V127" stroke="#dedede"/>${paths.join('')}<path stroke="#171717" d="M${px(i)} 9V130"/><circle cx="${px(i)}" cy="${py(f.height)}" r="5" fill="#007263"/>`;
}
function stop(){
  clearInterval(timer);timer=null;play.textContent='Lire';
}
function choose(id){
  stop();
  run=runs.find(r=>r.id===id);
  const {frames,group,status}=run,last=frames.at(-1),cloth=group==='cloth';
  select.value=id;
  byId('config').textContent=describe(run);
  byId('verdict').textContent=statusText[status];
  byId('verdict').classList.toggle('warn',status!=='held');
  byId('reason').textContent=explain(run);
  byId('denied').hidden=!!last;
  byId('denied').textContent=last?'':'Gabarit incompatible · Aucun mouvement simulé';
  byId('trial').hidden=byId('csv').hidden=!last;
  for(const button of document.querySelectorAll('#cases button')){
    const tr=button.closest('tr');
    if(button.dataset.id===id)tr.setAttribute('aria-current','true');
    else tr.removeAttribute('aria-current');
  }
  byId('metrics').innerHTML='';
  if(!last)return;
  byId('target').textContent=cloth?'Bord pincé':'Centre du récipient';
  const results=[['Levée à 1 s',mm(frames[10].height)],['Décision',decisionText[run.decision]],['Translation finale',mm(last.movement)],['Point bas final',mm(last.clearance)],[cloth?'Flexion maximale':'Inclinaison maximale',num(run.peak)+'°']];
  byId('metrics').innerHTML=results.map(([label,value])=>`<div><dt>${label}</dt><dd>${value}</dd></div>`).join('');
  const points=frames.flatMap(f=>f.outlines.flat()),xs=points.map(p=>p[0]),ys=points.map(p=>-p[1]);
  const x=Math.min(...xs),y=Math.min(...ys),width=Math.max(...xs)-x,height=Math.max(...ys)-y;
  const w=Math.max(width+20,(height+24)*16/9),h=w*9/16;
  bounds=[x+(width-w)/2,y+(height-h)/2,w,h];
  seek.max=frames.length-1;
  draw(10);
}
function row(title,r,height){
  return `<tr><td>${title}</td><td>${height===undefined?'—':mm(height)}</td><td>${decisionText[r.decision]||'—'}</td><td class="${r.status==='held'?'':'warn'}">${statusText[r.status]}</td></tr>`;
}
function show(){
  const group=Object.keys(families).find(g=>families[g][0]===location.hash.slice(1))||'handle';
  const [,name,unit,info,limits]=families[group],items=runs.filter(r=>r.group===group);
  for(const b of buttons)b.setAttribute('aria-pressed',String(b.dataset.group===group));
  select.innerHTML=items.map(r=>`<option value="${r.id}">${labels[r.id]}</option>`).join('');
  byId('caption').textContent=`${name} · ${items.filter(r=>r.status==='held').length} sur ${items.filter(r=>r.frames.length).length} transports réussis`;
  byId('summary').textContent=info;
  byId('cases').innerHTML=items.map(r=>row(`<button data-id="${r.id}">${labels[r.id]}</button>`,r,r.frames[10]?.height)).join('');
  byId('sweep').open=false;
  byId('limits').textContent=limits;
  byId('variable').textContent=unit;
  byId('extra').innerHTML=sweep.filter(r=>r.group===group).map(r=>row(r.value+(group==='glass'?'':' g'),r,r.height)).join('');
  choose(items[0].id);
}
for(const button of buttons)button.onclick=()=>{location.hash=families[button.dataset.group][0]};
window.addEventListener('hashchange',show);
select.onchange=()=>choose(select.value);
byId('cases').onclick=e=>{
  if(!e.target.dataset.id)return;
  choose(e.target.dataset.id);
  document.querySelector('.intro').scrollIntoView();
};
seek.oninput=()=>{stop();draw(+seek.value)};
byId('chart').onclick=e=>{
  const box=byId('chart').getBoundingClientRect();
  stop();draw(Math.round(Math.min(1,Math.max(0,((e.clientX-box.left)*600/box.width-72)/510))*seek.max));
};
play.onclick=()=>{
  if(timer)return stop();
  draw(0);play.textContent='Pause';
  timer=setInterval(()=>{
    draw(+seek.value+1);
    if(seek.value===seek.max)stop();
  },160);
};
byId('csv').onclick=()=>{
  const keys=['t','lift','height','clearance','travel','movement','angle','force','contact','held','table','method'];
  const rows=run.frames.map(f=>[...keys.map(k=>f[k]),...(f.pixel||['',''])].join(';'));
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([['temps_s;consigne_mm;levee_mm;point_bas_mm;trajet_mm;translation_mm;angle_deg;force_N;contact_V03;deux_patins;table;repere;x_px;y_px',...rows].join('\n')],{type:'text/csv'}));
  link.download='nano-'+run.id+'.csv';link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),1000);
};
show();
