'use strict';
const $=id=>document.getElementById(id);
const {rows,limit}=a06Data;
const titles={espresso:'Tasse',mug:'Mug centré',high:'Mug · approche haute',wet:'Anse glissante',full:'Mug chargé',tight:'Anse étroite',clear:'Flacon clair',rim:'Flacon contrasté',label:'Bande colorée',slippery:'Flacon glissant',small:'Petit verre',wide:'Verre large',sock:'Chaussette',cloth:'Lavette',shirt:'T-shirt',towel:'Serviette',damp:'Tissu glissant',flat:'Linge à plat'};
const modes=['Direct','Progressif','Doux'];
const fmt=(x,n=2)=>x==null?'—':x.toLocaleString('fr-FR',{maximumFractionDigits:n});
const title=r=>titles[r.key]+' · '+(r.index>=24&&r.index<30?'contraste '+r.contrast:r.mass+' g');
const ok=r=>r.status==='held'&&!r.bad.length;
const verdict=r=>r.status==='held'&&r.bad.length?'Limite '+r.bad.map(x=>'J'+x).join(' / '):
  ({held:'Trajet réussi',collision:'Collision',blocked:'Accès refusé',lost:'Levée incomplète',doubt:'Départ refusé',stop:'Arrêt',fall:'Écart de suivi',drag:'Garde insuffisante',tilt:'Objet incliné'})[r.status];
const sets=Array.from({length:36},(_,index)=>rows.filter(r=>!r.grid&&r.index===index));
const defaultRows=sets.map(s=>s.at(-1));
const grid=rows.filter(r=>r.grid);
let mode=2;
function reason(r){
  if(r.alert==='lag')return 'V01 relève un retard de 4 mm ou plus sur deux images consécutives.';
  if(r.hit)return 'Le doigt mobile touche le récipient '+Math.abs(r.hit[2])+' ms avant la fin de l’approche.';
  if(r.status==='blocked')return 'Dimensions incompatibles avec la stratégie de prise. Aucun mouvement simulé.';
  if(r.bad.length&&r.status==='held')return 'Les 100 mm sont parcourus, mais le bras dépasse ses limites.';
  if(ok(r))return 'L’objet reste tenu sur 100 mm et les moteurs restent dans leurs limites simulées.';
  return ({drift:'Le repère de V02 se décale pendant la levée.',no_load:'V03 ne confirme pas le serrage.',low:'V01 mesure une levée insuffisante.',blind:'V01 perd la cible.',unknown:'V02 ne suit plus le même repère.'})[r.decision]||'Les critères de transport ne sont pas tous remplis.';
}
function curve(frames){
  const max=Math.ceil(Math.max(2,...frames.flatMap(f=>[f.force,f.normal]))/2)*2;
  const x=t=>42+550*t/2.6,y=f=>141-98*f/max;
  const path=k=>frames.map(f=>x(f.t)+','+y(f[k])).join(' ');
  $('curve').innerHTML='<g font-size="13" fill="#595959"><rect x="42" y="12" width="'+(x(1)-42)+'" height="129" fill="#f3f5f5"/>'+
    [0,max/2,max].map(v=>'<path d="M42 '+y(v)+'H592" stroke="#dedede"/><text x="34" y="'+(y(v)+4)+'" text-anchor="end">'+fmt(v)+'</text>').join('')+
    [[0,'0 s'],[1,'1 s'],[2,'2 s'],[2.6,'2,6 s']].map(([t,label])=>'<text x="'+x(t)+'" y="162" text-anchor="middle">'+label+'</text>').join('')+
    '<text x="54" y="32">Levée</text><text x="270" y="32">'+(frames.length>11?'Transport':'Départ refusé')+'</text></g>'+
    '<g fill="none" stroke-width="2.7" stroke-linejoin="round"><polyline points="'+path('normal')+'" stroke="#171717"/><polyline points="'+path('force')+'" stroke="#007263" stroke-dasharray="7 4"/></g>';
}
function show(){
  const set=sets[+$('case').value],r=set[mode]||set[0],fs=r.frames,f=fs[0];
  $('modes').hidden=set.length===1;
  [...$('modes').children].forEach((b,i)=>b.setAttribute('aria-pressed',r.mode===i));
  $('verdict').textContent=verdict(r);
  $('verdict').className=ok(r)?'':'warn';
  $('reason').textContent=reason(r);
  $('plot').hidden=!f;
  $('photos').innerHTML=fs.filter(a=>a.image).map((a,i)=>'<figure><img alt="Vue simulée de V02" src="data:image/png;base64,'+a.image+'"><figcaption>'+['Serrage','Levée','Fin du trajet'][i]+'</figcaption></figure>').join('');
  const items=[];
  if(f){
    const visible=fs.filter(a=>a.pixel).length,blurred=fs.filter(a=>a.view[5]).length;
    const share=k=>f.view[0]?Math.round(100*f.view[k]/f.view[0])+' %':'—';
    $('focus').textContent='Au serrage, la moitié des pixels de l’objet se trouvent à moins de '+fmt(f.view[1])+' mm de profondeur. '+share(2)+' sont à 20 mm ou plus, '+share(3)+' à 30 mm ou plus et '+share(4)+' à 50 mm ou plus.';
    items.push(['Contact au serrage',fmt(f.normal)+' N'],['Estimation V03',fmt(f.force)+' N'],['Repère V02',visible+' / '+fs.length],['Avec flou simulé',blurred+' / '+fs.length],['Levée à 1 s',fmt(fs[10].height)+' mm'],['Transport',fs.length>11?fmt(fs.at(-1).movement)+' mm':'Non lancé'],['Serrage J7 · pic',fmt(r.j7,3)+' N·m']);
    curve(fs);
  }else $('focus').textContent='Essai interrompu avant le serrage. Aucune image de prise.';
  if(r.peak)items.push(['Pic J5',fmt(r.peak[4],3)+' N·m'],['Limite J5',fmt(limit[4],3)+' N·m']);
  $('readings').innerHTML=items.map(([a,b])=>'<div><dt>'+a+'</dt><dd>'+b+'</dd></div>').join('');
}
function drawMatrix(){
  const subset=grid.filter(r=>r.mode===$('control').selectedIndex&&r.mass===parseInt($('mass').value));
  $('grid').tBodies[0].innerHTML=[2,0,-2].map(z=>'<tr><th>'+z+'</th>'+[-2,0,2].map(x=>{
    const r=subset.find(a=>a.dx===x&&a.dz===z);
    return '<td class="'+(ok(r)?'good':'warn')+'">'+verdict(r)+'<small>'+fmt(r.peak[4],3)+'</small></td>';
  }).join('')+'</tr>').join('');
}
defaultRows.forEach((r,i)=>$('case').add(new Option(title(r),i)));
$('case').value='1';
$('case').onchange=show;
[...$('modes').children].forEach((b,i)=>b.onclick=()=>{mode=i;show()});
$('mass').onchange=$('control').onchange=drawMatrix;
$('counts').innerHTML=modes.map((label,i)=>'<tr><td>'+label+'</td>'+[400,525,650,0].map(m=>{
  const a=grid.filter(r=>r.mode===i&&(!m||r.mass===m)),count=a.filter(ok).length;
  return '<td>'+count+' / '+a.length+'<span class="strip"><i style="width:'+100*count/a.length+'%"></i></span></td>';
}).join('')+'</tr>').join('');
$('summary').textContent=defaultRows.filter(ok).length+' transports réussis sur 36 scénarios. Serrage doux sur les grandes anses, direct ailleurs. Plusieurs essais reprennent le même objet avec une masse ou un contraste différent.';
$('trials').tBodies[0].innerHTML=defaultRows.map((r,i)=>'<tr><td><button data-index="'+i+'">'+title(r)+'</button></td><td>'+verdict(r)+'</td><td>'+fmt(r.peak?.[4],3)+'</td><td>'+(r.frames.length?r.frames.slice(0,11).filter(a=>a.pixel).length+' / 11':'—')+'</td></tr>').join('');
$('trials').onclick=e=>{
  const b=e.target.closest('button');
  if(!b)return;
  $('case').value=b.dataset.index;mode=2;show();$('bench').scrollIntoView();
};
drawMatrix();show();
