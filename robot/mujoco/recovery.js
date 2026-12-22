'use strict';
const $=id=>document.getElementById(id);
const fmt=n=>n.toLocaleString('fr-FR',{maximumFractionDigits:1});
const mm=n=>fmt(n)+' mm';
const phases={first:'Première levée',initialTravel:'Translation',stop:'Arrêt',return:'Retour à la table',lower:'Descente',settle:'Contrôle de l’appui',open:'Ouverture de la pince',rest:'Objet reposé',align:'Repositionnement',close:'Nouveau serrage',check:'Contrôle de la pince',lift:'Seconde levée',verify:'Validation par les trois capteurs',carry:'Second transport'};
const names={espresso:'Tasse',mug:'Mug centré',high:'Mug · prise haute',wet:'Anse glissante',full:'Mug chargé',tight:'Anse étroite',clear:'Flacon clair',rim:'Flacon contrasté',label:'Bande colorée',slippery:'Flacon glissant',small:'Petit verre',wide:'Verre large',sock:'Chaussette',cloth:'Lavette',shirt:'T-shirt',towel:'Serviette',damp:'Tissu glissant',flat:'Linge à plat'};
const outcomes={held:'Réussi',blocked:'Accès refusé',lost:'Levée insuffisante',stop:'Arrêt en trajet',doubt:'Signal incertain',unsafe:'Reprise bloquée',blind:'Déposé sans reprise',declined:'Seconde levée refusée',rescued:'Transport récupéré',empty:'Serrage refusé',unstable:'Appui instable',again:'Nouvel arrêt',failed:'Transport incomplet'};
const sensors={scene:'V01',wrist:'V02',force:'V03'};
const groups=['Objets','Variantes','Pannes temporaires','Pannes persistantes','Décalages'];
const rows=recoveryData.map((r,i)=>{
  const series=i<18?0:i<36?1:i<42?2:i<45?3:4;
  const mass=r.params[r.group==='handle'?5:2];
  let label=names[r.key];
  if(r.fault)label+=` · ${sensors[r.fault[0]]} à ${fmt(r.fault[1])} s`;
  else if(r.offset)label+=' · '+(r.offset>0?'+':'')+mm(r.offset);
  else if(series===1 && r.group==='glass')label+=' · contraste '+r.params[4];
  else label+=` · ${mass} g`;
  return {...r,label,series,i};
});
const select=$('scenario'),seek=$('seek'),play=$('play'),category=$('category');
const active=rows.filter(r=>r.frames.length);
select.innerHTML=groups.map((label,j)=>`<optgroup label="${label}">${active.filter(r=>r.series===j).map(r=>`<option value="${r.i}">${r.label}</option>`).join('')}</optgroup>`).join('');
category.innerHTML=['Toute la série',...groups].map((name,i)=>`<option value="${i-1}">${name}</option>`).join('');
let run,box,timer;

function report(){
  const data=rows.filter(r=>category.value==='-1'||r.series===Number(category.value));
  const count=state=>data.filter(r=>r.result===state).length;
  $('caption').textContent=`${data.length} scénarios · ${count('held')+count('rescued')} transports réussis`;
  $('summary').textContent=`Dès le premier essai · ${count('held')}   /   Après reprise · ${count('rescued')}   /   Gabarits exclus · ${count('blocked')}`;
  $('cases').innerHTML=data.map(r=>`<tr${r===run?' aria-current="true"':''}><td>${r.frames.length?`<button data-index="${r.i}">${r.label}${r.persistent?' · persistante':''}</button>`:r.label}</td><td>${outcomes[r.first]}</td><td class="${['held','rescued'].includes(r.result)?'':'warn'}">${outcomes[r.result]}</td></tr>`).join('');
}
function pause(){
  clearInterval(timer);timer=null;play.textContent='Lire';
}
function draw(i){
  const f=run.frames[i],last=run.frames.at(-1),[x,y,w,h]=box;
  seek.value=i;
  $('phase').textContent=phases[f.phase];
  $('time').textContent=`${fmt(f.t)} / ${fmt(last.t)} s`;
  const cloth=run.group==='cloth',floor=cloth?4:run.params[run.group==='handle'?4:1]/2;
  const polys=f.outlines.map((points,j)=>`<polygon points="${points.map(([a,b])=>a+','+(-b)).join(' ')}" fill="${j<2?'#202528':'#78c9ba'}" stroke="${j<2?'#111':'#007263'}" stroke-width=".8"/>`);
  $('view').innerHTML=`<path fill="#dddfe2" d="M${cloth?14:x} ${floor} H${x+w} V${y+h} H${cloth?14:x}Z"/>`+polys.slice(2).join('')+polys[0]+polys[1];
  const metrics=[['Levée',mm(f.height)],['Serrage',f.force===null?'Indisponible':fmt(f.force)+' N'],['Table',f.table?'Contact':'Sans contact']];
  if(f.missing)metrics.push(['Coupure',sensors[f.missing]]);
  if(f.supported!=null)metrics.push(['Appui',f.supported?'Stable':'Non confirmé']);
  $('readouts').innerHTML=metrics.map(([k,v])=>`<span>${k} <b>${v}</b></span>`).join('');
  for(const b of $('steps').children)b.setAttribute('aria-pressed',String(+b.dataset.i===i));
}
function choose(index){
  pause();run=rows[index];select.value=index;
  if(+category.value!==-1)category.value=run.series;
  report();
  const fs=run.frames,last=fs.at(-1),ok=run.result==='rescued';
  $('config').textContent=groups[run.series]+' · '+outcomes[run.first].toLowerCase();
  $('verdict').textContent=outcomes[run.result];
  $('verdict').classList.toggle('warn',!ok);
  const reason={
    rescued:run.fault?'Le signal revient après la dépose. Le second serrage tient sur 100 mm.':'La pince se recentre sur l’anse et change de hauteur. La tasse reste tenue pendant la translation.',
    declined:'La seconde levée reste insuffisante. La pince repose le mug et s’ouvre une dernière fois.',
    unsafe:run.group==='cloth'?'Le tissu touche la table mais reste trop plié. La pince ne reçoit aucune commande d’ouverture.':'Le récipient bascule. La pince ne peut pas confirmer une dépose stable.',
    blind:run.persistent?'Le signal reste absent après la dépose. La pince reste ouverte.':'V01 ne mesure pas de profondeur sur ce verre. La pince repose l’objet sans réessayer.',
    empty:'Après recentrage, le serrage ne passe pas le contrôle. La tasse reste sur la table.'
  };
  $('reason').textContent=reason[run.result]||outcomes[run.result];
  const values=[['Ouvertures après appui',run.releases.length],['Seconde levée',run.retry!=null?mm(fs[run.retry+10].height):'Aucune'],['Second transport',ok?mm(last.movement-fs[run.retry].movement):'Aucun'],['Durée simulée',fmt(last.t)+' s']];
  $('metrics').innerHTML=values.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
  const pts=fs.flatMap(f=>f.outlines.flat()),xs=pts.map(p=>p[0]),ys=pts.map(p=>-p[1]);
  const x=Math.min(...xs),y=Math.min(...ys),w=Math.max(...xs)-x,h=Math.max(...ys)-y;
  const width=Math.max(w+24,(h+25)*1.75),height=width/1.75;
  box=[x+(w-width)/2,y+(h-height)/2,width,height];
  $('view').setAttribute('viewBox',box.join(' '));
  const marks=[['Arrêt',run.cut-1],['Appui',fs.findIndex(f=>f.phase==='settle')<0?-1:fs.findLastIndex((f,i)=>f.phase==='settle'&&i<=(run.releases[0]??fs.length))],['Recentrage',fs.findLastIndex(f=>f.phase==='align')],['Levée',run.retry==null?-1:run.retry+10],['Fin',fs.length-1]];
  $('steps').innerHTML=marks.filter(([,id],j)=>id>=0&&marks.findIndex(m=>m[1]===id)===j).map(([label,id])=>`<button data-i="${id}">${label}</button>`).join('');
  seek.max=fs.length-1;draw(run.cut-1);
}
category.onchange=report;
select.onchange=()=>choose(+select.value);
seek.oninput=()=>{pause();draw(+seek.value)};
$('steps').onclick=e=>{if(e.target.dataset.i!=null){pause();draw(+e.target.dataset.i)}};
$('cases').onclick=e=>{
  if(e.target.dataset.index==null)return;
  choose(+e.target.dataset.index);
  document.querySelector('.intro').scrollIntoView();
};
play.onclick=()=>{
  if(timer)return pause();
  if(seek.value===seek.max)draw(0);
  play.textContent='Pause';
  timer=setInterval(()=>{
    draw(+seek.value+1);
    if(seek.value===seek.max)pause();
  },100);
};
$('csv').onclick=()=>{
  const keys=['t','phase','x','y','height','movement','force','contact','held','table','supported','rise','lag','missing'];
  const header='temps_s;phase;x_pince_mm;y_pince_mm;levee_mm;translation_mm;force_N;contact_V03;deux_patins;table;appui_stable;levee_V01_mm;ecart_V01_mm;signal_absent';
  const lines=run.frames.map(f=>keys.map(k=>k==='phase'?phases[f[k]]:k==='missing'?sensors[f[k]]:f[k]).join(';'));
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([[header,...lines].join('\n')],{type:'text/csv'}));
  a.download='nano-reprise-'+run.i+'.csv';a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
choose(rows.find(r=>r.offset===10).i);
