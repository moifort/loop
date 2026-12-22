'use strict';
const $=id=>document.getElementById(id);
const fmt=n=>n.toLocaleString('fr-FR',{maximumFractionDigits:2});
const mm=n=>n==null?'—':fmt(n)+' mm';
const {rows,stress,median}=adaptiveData;
const names={espresso:'Tasse',mug:'Mug centré',high:'Mug · prise haute',wet:'Anse glissante',full:'Mug chargé',tight:'Anse étroite',clear:'Flacon clair',rim:'Flacon contrasté',label:'Bande colorée',slippery:'Flacon glissant',small:'Petit verre',wide:'Verre large',sock:'Chaussette',cloth:'Lavette',shirt:'T-shirt',towel:'Serviette',damp:'Tissu glissant',flat:'Linge à plat'};
const outcomes={held:'Transport réussi',blocked:'Accès refusé',lost:'Levée insuffisante',stop:'Arrêt en trajet',doubt:'Départ refusé',fall:'Hors tolérance',drag:'Garde insuffisante',tilt:'Trop incliné'};
const select=$('scenario'),seek=$('seek'),play=$('play'),category=$('category');
let run,box,timer;
rows.forEach((r,i)=>{
  r.i=i;
  const suffix=i>=18&&r.group==='glass'?'contraste '+r.params[4]:r.params[r.group==='handle'?5:2]+' g';
  r.label=names[r.key]+' · '+suffix;
  if(r.before.frames.length)select.add(new Option(r.label,i));
});
const result=r=>r.after||r.before;
function report(){
  const data=rows.filter(r=>category.value==='all'||category.value===r.group);
  const n=data.filter(r=>r.before.frames.length).length;
  const count=fn=>data.filter(r=>fn(r).status==='held').length;
  $('caption').textContent=`Transports réussis · ${count(r=>r.before)} → ${count(result)} sur ${n}`;
  $('summary').textContent=`${data.length} cas, dont ${data.length-n} hors gabarit. Les objets sans nouveau réglage conservent le geste de référence. Les deux prises initiales du mug de 400 g convergent vers le même geste.`;
  $('cases').innerHTML=data.map(r=>`<tr${run===r?' aria-current="true"':''}><td>${r.before.frames.length?`<button data-id="${r.i}">${r.label}</button>`:r.label}</td><td>${outcomes[r.before.status]}</td><td class="${result(r).status!=='held'?'warn':''}">${outcomes[result(r).status]}</td></tr>`).join('');
}
function pause(){
  clearInterval(timer);timer=null;play.textContent='Lire';
}
function paint(which,trial,i){
  const frames=trial.frames,f=frames[Math.min(i,frames.length-1)];
  const [x,y,w,h]=box,cloth=run.group==='cloth';
  const floor=cloth?4:run.params[run.group==='handle'?4:1]/2;
  const polys=f.outlines.map((points,j)=>`<polygon points="${points.map(([a,b])=>a+','+(-b)).join(' ')}" fill="${j<2?'#202528':'#78c9ba'}" stroke="${j<2?'#111':'#007263'}" stroke-width="0.85"/>`);
  $(which).setAttribute('viewBox',box.join(' '));
  $(which).innerHTML=`<path fill="#dddfe2" d="M${cloth?14:x} ${floor} H${x+w} V${y+h} H${cloth?14:x}Z"/>`+polys.slice(2).join('')+polys[0]+polys[1];
  $(which==='before'?'old':'new').textContent=i>=frames.length-1?outcomes[trial.status]+' · '+fmt(f.t)+' s':'Levée · '+mm(f.height);
  return f;
}
function draw(i){
  seek.value=i;
  const a=paint('before',run.before,i),b=paint('after',result(run),i);
  $('time').textContent=fmt(i/10)+' / '+fmt(seek.max/10)+' s';
  $('phase').textContent=i===+seek.max?'Fin des deux traces':i<6?'Levée de contrôle':i<10?'Stabilisation':i===10?'Décision à 1 s':i<20?'Transport':'Maintien final';
  $('readouts').innerHTML=`<span>Déplacement de référence <b>${mm(a.movement)}</b></span><span>Après adaptation <b>${mm(b.movement)}</b></span>`;
}
function choose(index){
  pause();run=rows[index];select.value=index;
  if(category.value!=='all')category.value=run.group;
  report();
  for(const button of $('links').children)button.setAttribute('aria-pressed',String(+button.dataset.id===index));
  const trial=result(run),pose=trial.pose,fs=trial.frames,first=run.before;
  const bridge=trial.mode==='bridge';
  $('config').textContent=bridge?'Poignet à −60° · Appui sous la traverse':trial.mode==='hem'?'Prise du bord · Recul de 9 mm':'Geste de référence conservé';
  $('verdict').textContent=outcomes[trial.status];
  $('verdict').classList.toggle('warn',trial.status!=='held');
  let reason='Le réglage de la pince reste identique pour ce gabarit.';
  if(bridge)reason=pose.ease?'V01 mesure une remontée excessive. J7 réduit son couple de fermeture pour stabiliser la tasse.':'Le patin fixe passe sous la traverse haute. La pince serre en biais pour limiter le basculement.';
  if(index===4)reason+=' La marge verticale restante est de '+mm(3-trial.error)+'.';
  if(index===1)reason+=` Sur cette pose, le suivi de la face avant réduit l’écart maximal mesuré par V01 de ${mm(median.lag)} à ${mm(trial.lag)}.`;
  if(trial.mode==='hem')reason='La pointe du doigt fixe reste à '+mm(pose.margin)+' du bord de la table.';
  if(index===15)reason+=' La levée finale passe de 210 à 220 mm pour dégager le bas de la serviette.';
  if(index===16)reason+=' Le repère de V02 dérive de plus de 4 pixels. La pince reste sur place après la levée de contrôle.';
  $('reason').textContent=reason;
  const metrics=[['Levée initiale à 1 s',mm(first.frames[10].height)],['Levée adaptée à 1 s',mm(fs[10].height)],['Effort V03 à 1 s',fmt(fs[10].force)+' N'],['Translation finale',mm(fs.at(-1).movement)]];
  if(trial.decision==='confirm')metrics.push(['Garde minimale finale',mm(trial.low)],['Écart vertical maximal',mm(trial.error)]);
  $('metrics').innerHTML=metrics.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
  const points=[...first.frames,...fs].flatMap(f=>f.outlines.flat()),xs=points.map(p=>p[0]),ys=points.map(p=>-p[1]);
  const x=Math.min(...xs),y=Math.min(...ys),w=Math.max(...xs)-x,h=Math.max(...ys)-y;
  const width=Math.max(w+20,(h+20)*1.12),height=width/1.12;
  box=[x+(w-width)/2,y+(h-height)/2,width,height];
  seek.max=Math.max(first.frames.length,fs.length)-1;
  draw(10);
}
category.onchange=report;
select.onchange=()=>choose(+select.value);
seek.oninput=()=>{pause();draw(+seek.value)};
for(const id of ['links','cases'])$(id).onclick=e=>{
  if(e.target.dataset.id==null)return;
  choose(+e.target.dataset.id);
  if(id==='cases')document.querySelector('.intro').scrollIntoView();
};
play.onclick=()=>{
  if(timer)return pause();
  draw(0);play.textContent='Pause';
  timer=setInterval(()=>{
    draw(+seek.value+1);
    if(seek.value===seek.max)pause();
  },140);
};
$('csv').onclick=()=>{
  const keys=['t','lift','height','travel','movement','force','held','table','clearance','angle','rise','lag'];
  const header='configuration;temps_s;consigne_mm;levee_mm;trajet_mm;translation_mm;force_N;deux_patins;table;point_bas_mm;angle_deg;levee_V01_mm;ecart_V01_mm';
  const lines=[run.before,result(run)].flatMap((t,i)=>t.frames.map(f=>[i?'Adaptée':'Référence',...keys.map(k=>f[k])].join(';')));
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([[header,...lines].join('\n')],{type:'text/csv'}));
  a.download='nano-prise-'+run.i+'.csv';a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
const fields={error:'Décalage X',angle:'Roulis',clearance:'Jeu sous la traverse',edge:'Position X',overhang:'Débord',mass:'Masse'};
$('stress').textContent=`${stress.filter(s=>s.status==='held').length} transports réussis sur ${stress.length} essais supplémentaires. Une condition varie à la fois, avec une autre graine de bruit pour les images. Les paramètres ont été choisis sur la série principale.`;
$('variants').innerHTML=stress.map(s=>`<tr><td>${names[s.key]}</td><td>${fields[s.field]} · ${fmt(s.value)}${s.field==='angle'?'°':s.field==='mass'?' g':' mm'}</td><td class="${s.status==='held'?'':'warn'}">${outcomes[s.status]}</td></tr>`).join('');
choose(1);
