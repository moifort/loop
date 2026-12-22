'use strict';
const $=id=>document.getElementById(id);
const names={espresso:'Tasse',mug:'Mug centré',high:'Mug · prise haute',wet:'Anse glissante',full:'Mug chargé',tight:'Anse étroite',clear:'Flacon clair',rim:'Flacon contrasté',label:'Bande colorée',slippery:'Flacon glissant',small:'Petit verre',wide:'Verre large',sock:'Chaussette',cloth:'Lavette',shirt:'T-shirt',towel:'Serviette',damp:'Tissu glissant',flat:'Linge à plat'};
const {profiles,records,cross,labels,limit,pivot}=profileData;
const profileNames=['Initial','Plat','Court plat','Court pincé','Court incliné'];
const descriptions=['Contour initial des doigts. Centre de prise à 145 mm de J5.','Faces parallèles, écart central de 6,8 mm. Prise à 145 mm.','Même appui plat à 123 mm de J5.','Appui à 123 mm, écart central de 3,6 mm. Le doigt mobile descend de 2,4 mm sur 20 mm.','Appui à 123 mm, écart central de 6,8 mm. Le doigt mobile descend de 1,6 mm sur 20 mm.'];
const fmt=(n,d=2)=>n==null?'—':n.toLocaleString('fr-FR',{maximumFractionDigits:d});
const namesByID=labels.map(({group,key,p},i)=>names[key]+' · '+(i>=18&&group==='glass'?'contraste '+p[4]:p[group==='handle'?5:2]+' g'));
const pass=r=>r.status==='held'&&!r.bad.length;
const outcomes={collision:'Choc',lost:'Levée',doubt:'Refus',held:'Validé',stop:'Arrêt',fall:'Écart',drag:'Garde',tilt:'Angle'};
const result=r=>r.status==='held'&&r.bad.length?'J'+r.bad.join(', J'):outcomes[r.status];
const axis=(x,z)=>!x&&!z?'Centré':(x?'X ':'Z ')+((x||z)>0?'+':'−')+'2 mm';
const select=$('scenario'),error=$('error'),shape=$('profile'),staged=$('staged');
namesByID.forEach((v,i)=>{if(records.some(r=>r.index===i&&r.peak))select.add(new Option(v,i))});
profileNames.forEach((n,i)=>shape.add(new Option(n,i)));
let local=[],preferStaged=true;
function drawing(n){
  const [center,sections]=profiles[n],x=v=>24+3.1*v,y=v=>116-v*3.1;
  function outline(st){
    const edge=s=>st.map(([a,,z,,r])=>[x(a),y(z+s*r)].join(','));
    return edge(1).concat(edge(-1).reverse()).join(' ');
  }
  const dim=(a,b,h,label)=>'<path d="M'+x(a)+' '+h+'H'+x(b)+'M'+x(a)+' '+(h-5)+'v10M'+x(b)+' '+(h-5)+'v10" stroke="#525252"/><text x="'+x((a+b)/2)+'" y="'+(h-6)+'">'+label+'</text>';
  const vertical=(v,a,b)=>'<path d="M'+x(v)+' '+a+'V'+b+'" stroke="#b6b6b6"/>';
  $('hand').innerHTML='<g font-size="13" font-family="ui-monospace,monospace" text-anchor="middle" fill="#343434">'+
    '<path d="M24 116H555" stroke="#979797" stroke-dasharray="8 3 2 3"/>'+
    vertical(0,29,116)+vertical(pivot[0],y(pivot[2]),217)+vertical(center,29,218)+
    '<circle cx="24" cy="116" r="6"/><text x="24" y="141">J5</text>'+
    dim(0,center,29,center+' mm')+dim(pivot[0],center,217,fmt(center-pivot[0])+' mm')+
    sections.map(st=>'<polygon points="'+outline(st)+'" stroke="#171717" stroke-width="1.7" fill="#dedede"/>').join('')+
    (n===0?'':profiles[0][1].map(st=>'<polygon points="'+outline(st)+'" stroke="#666" stroke-dasharray="4 4" fill="none"/>').join(''))+
    '<circle cx="'+x(pivot[0])+'" cy="'+y(pivot[2])+'" r="7" stroke="#111" fill="white"/>'+
    '<path d="M'+x(pivot[0])+' '+y(pivot[2])+'l-55 -13h-26" fill="none" stroke="#111"/><text x="'+(x(pivot[0])-98)+'" y="60">J7</text>'+
    '<path d="M'+x(center)+' 43V189" stroke="#007263" stroke-width="2"/>'+
    '<circle cx="'+x(center)+'" cy="116" r="4" fill="#007263"/></g>';
}
function graph(r){
  const peak=r.peak[4],max=Math.max(peak,limit[4])*1.21;
  const x=t=>14+t*550/6600,y=v=>127-117*Math.abs(v)/max;
  const t=r.peakTime;
  const step=t<2000?'entrée':t<4000?'serrage':t<4600?'levée':t<5000?'stabilisation':t<6000?'transport':'maintien';
  $('phase').textContent='Pic à '+fmt(t/1000)+' s · '+step;
  $('chart').innerHTML='<path d="M14 127H564" stroke="#ccc"/>'+
    [0,1,2,3,4,5,6].map(s=>'<text x="'+x(1000*s)+'" y="149" font-size="13" text-anchor="middle">'+s+' s</text>').join('')+
    '<path d="M14 '+y(limit[4])+'H564" stroke="#a44417" stroke-dasharray="5 4"/><text x="14" y="'+(y(limit[4])-6)+'" fill="#a44417" font-size="14">Nominal · '+fmt(limit[4],3)+' N·m</text>'+
    '<polyline points="'+r.j5.map(([ms,v])=>[x(ms),y(v)].join(',')).join(' ')+'" fill="none" stroke="#007263" stroke-width="2"/>'+
    '<circle cx="'+x(t)+'" cy="'+y(peak)+'" r="4" fill="#111"/>';
}
function render(){
  const n=+shape.value,k=+error.value;
  const r=local[k][n];
  drawing(n);graph(r);
  $('shape').textContent=descriptions[n];
  $('verdict').textContent=pass(r)?'Transport validé':r.status==='held'?'Limite moteur dépassée':({lost:'Levée insuffisante',stop:'Arrêt en trajet',doubt:'Départ refusé',collision:'Contact avant fermeture',fall:'Hors tolérance',drag:'Objet trop bas',tilt:'Objet trop incliné'})[r.status];
  $('verdict').className=pass(r)?'':'warn';
  let reason=r.hit?(r.hit[0].startsWith('palm')?'Le doigt fixe':'Le doigt mobile')+' touche '+(r.hit[1]==='table'?'la table.':'l’objet.'):
   r.status==='held'?'L’objet parcourt 100 mm dans les tolérances.':r.status==='lost'?'Il faut garder les deux contacts et lever l’objet de 27 mm.':
   r.alert==='lag'?'V01 détecte deux écarts successifs de 4 mm ou plus.':({no_load:'V03 ne confirme pas le serrage.',drift:'Le repère de V02 dérive.',blind:'V01 ne confirme pas la profondeur.',unknown:'V02 ne trouve pas de repère stable.'})[r.decision]||'Les contrôles de transport échouent.';
  if(r.bad.length)reason+=' Dépassement sur J'+r.bad.join(', J')+'.';
  $('reason').textContent=reason;
  $('metrics').innerHTML=[['Levée à 5 s',r.height,'mm'],['J5 à 5 s',r.at5,'N·m'],['Déplacement final',r.move,'mm']].map(([key,v,u])=>'<div><dt>'+key+'</dt><dd>'+(v==null?'—':fmt(v,3)+' '+u)+'</dd></div>').join('');
  $('axes').innerHTML=limit.map((l,i)=>'<tr class="'+(r.bad.includes(i+1)?'warn':'')+'"><td>J'+(i+1)+'</td><td>'+fmt(r.peak[i],3)+'</td><td>'+fmt(l,3)+'</td><td>'+fmt(100*r.peak[i]/l,1)+' %</td></tr>').join('');
  $('detailText').textContent=namesByID[r.index]+' · Serrage '+(r.staged?'progressif':'standard')+'. '+(local.length===1?'Seule la pose centrée est testée pour cet objet.':'Sélectionner un résultat pour afficher le geste correspondant.');
  $('poses').innerHTML=local.map((row,j)=>'<tr><td>'+axis(row[0].dx,row[0].dz)+'</td>'+row.map((v,i)=>'<td class="'+(pass(v)?'ok':'')+'"><button data-profile="'+i+'" data-error="'+j+'" aria-pressed="'+(i===n&&j===k)+'">'+result(v)+'</button></td>').join('')+'</tr>').join('');
  [...$('scores').children].forEach((el,i)=>i===n?el.setAttribute('aria-current','true'):el.removeAttribute('aria-current'));
}
function choose(index,keep=false){
  select.value=index;
  const possible=records.filter(r=>r.index===index);
  staged.disabled=!possible.some(r=>r.staged);
  staged.checked=preferStaged&&!staged.disabled;
  const runs=possible.filter(r=>r.staged===(!staged.disabled&&staged.checked));
  local=runs.filter(r=>!r.profile).map(a=>runs.filter(r=>r.dx===a.dx&&r.dz===a.dz));
  const k=keep?+error.value:0;
  error.replaceChildren(...local.map(([r],i)=>new Option(axis(r.dx,r.dz),i)));
  error.value=k;error.disabled=local.length===1;
  for(const b of $('links').children)b.setAttribute('aria-pressed',String(+b.dataset.id===index));
  render();
}
$('head').innerHTML='<th>Pose</th>'+profileNames.map(n=>'<th>'+n+'</th>').join('');
$('scores').innerHTML=profileNames.map((name,i)=>{
  const all=records.filter(r=>r.profile===i&&r.peak);
  const normal=all.filter(r=>!r.staged),special=all.filter(r=>r.staged),handles=new Set(special.map(r=>r.index));
  const sets=[normal.filter(r=>!r.dx&&!r.dz),normal.filter(r=>r.dx||r.dz),normal.filter(r=>handles.has(r.index)),special];
  return '<tr><td><button data-profile="'+i+'">'+name+'</button></td>'+sets.map(s=>'<td>'+s.filter(pass).length+' / '+s.length+'</td>').join('')+'</tr>';
}).join('');
$('report').onclick=e=>{
  const data=e.target.dataset;
  if(data.profile==null)return;
  shape.value=data.profile;
  if(data.error!=null)error.value=data.error;
  render();document.querySelector('.intro').scrollIntoView();
};
$('links').onclick=e=>{if(e.target.dataset.id!=null)choose(+e.target.dataset.id)};
select.onchange=()=>choose(+select.value);
shape.onchange=error.onchange=render;
staged.onchange=()=>{preferStaged=staged.checked;choose(+select.value,true)};
for(const n of [2,4])for(const mass of [400,525,650]){
  const tests=cross.filter(r=>r.profile===n&&r.mass===mass);
  $('cross').insertAdjacentHTML('beforeend','<tr><td>'+profileNames[n]+'<small>'+mass+' g</small></td>'+
    tests.map(r=>'<td class="'+(pass(r)?'ok':'')+'">'+result(r)+'<small>'+fmt(r.peak[4],3)+'</small></td>').join('')+'</tr>');
}
$('csv').onclick=()=>{
  const header='serie;cas;objet;profil;segment;obstacle;instant_choc_ms;progressif;X_mm;Z_mm;statut;valide;axes_hors_limites;levee_mm;translation_mm;J5_5s_Nm;pic_J5_ms;J1_Nm;J2_Nm;J3_Nm;J4_Nm;J5_Nm;J6_Nm';
  const lines=[...records,...cross].map(r=>[r.mass?'controle':'comparaison',r.index,r.mass?'Mug · '+r.mass+' g':namesByID[r.index],profileNames[r.profile],r.hit?.[0],r.hit?.[1],r.hit?r.hit[2]+2000:null,r.staged,r.dx,r.dz,r.status,pass(r),r.bad.join(','),r.height,r.move,r.at5,r.peakTime,...(r.peak||Array(6))].join(';'));
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([[header,...lines].join('\n')],{type:'text/csv'}));
  a.download='nano-profils.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
shape.value=4;choose(4);
