'use strict';
const $=id=>document.getElementById(id);
const names={espresso:'Tasse',mug:'Mug centré',high:'Mug · prise haute',wet:'Anse glissante',full:'Mug chargé',tight:'Anse étroite',clear:'Flacon clair',rim:'Flacon contrasté',label:'Bande colorée',slippery:'Flacon glissant',small:'Petit verre',wide:'Verre large',sock:'Chaussette',cloth:'Lavette',shirt:'T-shirt',towel:'Serviette',damp:'Tissu glissant',flat:'Linge à plat'};
const {rows,limit,sections,pivot,labels}=motionData;
const fmt=(v,n=2)=>Number(v).toLocaleString('fr-FR',{maximumFractionDigits:n});
const outcomes={collision:'Contact précoce',lost:'Levée insuffisante',blocked:'Hors gabarit',doubt:'Départ refusé',held:'Transport réussi',stop:'Arrêt en trajet',fall:'Hors tolérance',drag:'Garde insuffisante',tilt:'Trop incliné'};
const select=$('scenario'),seek=$('seek'),play=$('play'),category=$('category');
const pass=r=>r.status==='held'&&!r.bad.length;
const title=r=>r.status==='held'&&!pass(r)?'Limite moteur':outcomes[r.status];
const label=labels.map(({group,key,p},i)=>{
  const suffix=i>=18&&group==='glass'?'contraste '+p[4]:p[group==='handle'?5:2]+' g';
  const name=names[key]+' · '+suffix;
  if(rows[i][0].trace)select.add(new Option(name,i));
  return name;
});
let index=4,variant=1,axis=4,run,timer;
function report(){
  const ids=labels.map((_,i)=>i).filter(i=>category.value==='all'||labels[i].group===category.value);
  const count=ids.filter(i=>rows[i][0].trace).length;
  $('summary').textContent=[0,1,2].map(n=>[0,2,3][n]+' mm · '+ids.filter(i=>pass(rows[i][n])).length+' sur '+count).join('     /     ');
  $('cases').innerHTML=ids.map(i=>'<tr '+(i===index?'aria-current="true"':'')+'><td>'+
    (rows[i][0].trace?'<button data-id="'+i+'">'+label[i]+'</button>':label[i])+'</td>'+
    rows[i].map(r=>'<td class="'+(pass(r)?'ok':'')+'">'+title(r)+(r.bad?.length?' · J'+r.bad.join(', J'):'')+'</td>').join('')+'</tr>').join('');
}
const polygon=(coords,fill,stroke)=>'<polygon points="'+coords.map(([x,z])=>x+','+(-z)).join(' ')+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width=".8"/>';
function finger(stations){
  const edge=sign=>stations.map(([x,,z,,radius])=>[x-145,z+sign*radius]);
  return edge(1).concat(edge(-1).reverse());
}
const digits=sections.map(finger);
function draw(j){
  seek.value=j;
  const f=run.trace[j],t=f[0],end=run.trace.at(-1)[0],isHit=run.hit&&t===end;
  const shapes=run.images[t-2000]||run.images[Math.round(t/100)*100-2000];
  const cloth=labels[index].group==='cloth';
  const parts=shapes.map((p,k)=>cloth&&k===shapes.length-1?polygon(p,'#dedede','#999'):polygon(p,'#c7e5df','#007263')).join('');
  const hinge=(pivot[0]-145)+' '+(-pivot[2]);
  $('hand').innerHTML=parts+polygon(digits[0],isHit?'#b65325':'#333','#111')+
    '<g transform="rotate('+(-f[7])+' '+hinge+')">'+polygon(digits[1],'#333','#111')+'</g>'+
    '<circle cx="'+(pivot[0]-145)+'" cy="'+(-pivot[2])+'" r="2" fill="white"/>';
  $('time').textContent=fmt(t/1000)+' / '+fmt(end/1000)+' s';
  $('phase').textContent=isHit?'Contact prématuré':t<1000?(cloth?'Position initiale':'Roulis J6'):t<2000?'Insertion':t<4000?'Serrage':t<4600?'Levée de contrôle':t<5000?'Stabilisation':t===5000?'Décision':t>=end?'Fin du geste':t<6000?'Transport':'Maintien';
  const value=Math.abs(f[8+axis]),max=Math.max(limit[axis],run.peak[axis])*1.15;
  $('value').textContent='J'+(axis+1)+' · '+fmt(value,3)+' N·m';
  const x=ms=>4+ms/end*478,y=nm=>96-nm/max*86;
  const line=run.trace.map(a=>[x(a[0]),y(Math.abs(a[8+axis]))].join(',')).join(' ');
  $('chart').innerHTML='<line x1="4" y1="96" x2="482" y2="96" stroke="#ccc"/>'+
    '<path d="M4 '+y(limit[axis])+'h478" stroke="#a44417" stroke-dasharray="4 4"/>'+
    '<text x="5" y="'+(y(limit[axis])-5)+'" font-size="12" fill="#a44417">Nominal · '+fmt(limit[axis],3)+' N·m</text>'+
    '<polyline points="'+line+'" fill="none" stroke="#007263" stroke-width="2"/>'+
    '<path d="M'+x(t)+' 9v87" stroke="#444"/><circle cx="'+x(t)+'" cy="'+y(value)+'" r="3.5" fill="#161616"/>';
}
function pause(){clearTimeout(timer);timer=null;play.textContent='Lire'}
function choose(i,n=variant,a=axis){
  pause();index=i;variant=n;axis=a;select.value=i;run=rows[i][n];
  if(category.value!=='all')category.value=labels[i].group;
  report();
  for(const b of $('links').children)b.setAttribute('aria-pressed',String(+b.dataset.id===i));
  [...$('offset').children].forEach((b,k)=>b.setAttribute('aria-pressed',String(k===n)));
  $('config').textContent=label[i]+' · '+[0,2,3][n]+' mm';
  $('verdict').textContent=title(run);
  $('verdict').classList.toggle('warn',!pass(run));
  let reason=run.hit?'La pointe du doigt fixe touche '+({bar:'l’anse',patch0:'le linge',vessel:'le récipient',table:'la table'}[run.hit[1]])+' avant la fermeture.':
    run.status==='lost'?'Le contrôle exige deux contacts et au moins 27 mm de levée.':
    run.alert==='lag'?'V01 mesure deux écarts successifs d’au moins 4 mm.':
    run.decision==='blind'?'V01 ne confirme pas la profondeur.':
    run.decision==='drift'?'Le repère de la caméra de poignet se déplace pendant la levée.':
    run.status==='held'?'L’objet termine les 100 mm de transport dans les tolérances.':'Les capteurs refusent le départ.';
  if(run.bad.length)reason+=' Dépassement sur J'+run.bad.join(', J')+'.';
  if(run.hold!=null && run.hold>limit[4])reason+=' À 5 s, J5 demande encore '+fmt(run.hold,3)+' N·m en maintien.';
  $('reason').textContent=reason;
  const metrics=[['Levée à 5 s',run.height],['Translation finale',run.move]];
  $('metrics').innerHTML=metrics.map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+(v==null?'—':fmt(v)+' mm')+'</dd></div>').join('');
  $('axes').innerHTML=limit.map((l,k)=>'<tr '+(axis===k?'aria-current="true"':'')+' class="'+(run.bad.includes(k+1)?'warn':'')+'"><td><button data-axis="'+k+'">J'+(k+1)+'</button></td><td>'+fmt(run.peak[k],3)+'</td><td>'+fmt(l,3)+'</td><td>'+fmt(100*run.peak[k]/l,1)+' %</td></tr>').join('');
  seek.max=run.trace.length-1;
  draw(run.hit?+seek.max:run.trace.reduce((best,f,k)=>Math.abs(f[8+a])>Math.abs(run.trace[best][8+a])?k:best,0));
}
for(const id of ['links','cases'])$(id).onclick=e=>{
  if(e.target.dataset.id==null)return;
  choose(+e.target.dataset.id);
  if(id==='cases')document.querySelector('.intro').scrollIntoView();
};
$('axes').onclick=e=>{if(e.target.dataset.axis!=null)choose(index,variant,+e.target.dataset.axis)};
[...$('offset').children].forEach((b,k)=>b.onclick=()=>choose(index,k));
select.onchange=()=>choose(+select.value);
category.onchange=report;
seek.oninput=()=>{pause();draw(+seek.value)};
play.onclick=()=>{
  if(timer)return pause();
  play.textContent='Pause';
  function tick(k){
    draw(k);
    if(k===+seek.max)return pause();
    timer=setTimeout(()=>tick(k+1),run.trace[k+1][0]-run.trace[k][0]);
  }
  tick(0);
};
$('csv').onclick=()=>{
  const header=['temps_ms',...['deg','Nm','tr_min'].flatMap(unit=>Array.from({length:unit==='deg'?7:6},(_,i)=>'J'+(i+1)+'_'+unit))];
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([[header,...run.trace].map(r=>r.join(';')).join('\n')],{type:'text/csv'}));
  link.download='nano-geste-'+index+'-'+[0,2,3][variant]+'mm.csv';link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),1000);
};
choose(index);
