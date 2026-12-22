'use strict';
(() => {
  const $ = id=>document.getElementById(id);
  const fmt=(n,d=1)=>n.toFixed(d).replace('.',',');
  const pct=n=>n==null?'—':fmt(100*n)+' %';
  const force=n=>n==null?'—':fmt(n,2)+' N';
  const mm=n=>fmt(n)+' mm';
  const titles={
    flat:'Vitre plane',tilt:'Vitre inclinée',recess:'Retrait de 2 mm',soft:'Tampon souple',
    hard:'Tampon ferme',bias:'Inclinaison et erreur de mesure',heavy:'Vitre inclinée · 500 g',
    overload:'Vitre avancée de 3 mm · 500 g',lighter:'Vitre avancée de 3 mm · 338 g',
    hardNear:'Avancée de 3 mm · tampon ferme',early:'Avancée de 8 mm · tampon ferme',
    late:'Retard de 240 ms',missing:'Vitre hors de portée',dropout:'Perte de télémétrie',
    sponge:'Éponge',soap:'Savon',remote:'Télécommande',carton:'Briquette',spice:'Pot à épices',
    bottle:'Petite bouteille',cup:'Tasse à expresso',mug:'Mug sans prise par l’anse'
  };
  const labels={done:'Balayage effectué',load:'Charge refusée',delay:'Retard excessif',absent:'Vitre introuvable',
    lost:'Mesures perdues',early:'Contact prématuré',limit:'Limite dépassée',unstable:'Appui instable',
    held:'Transport réussi',slip:'Prise perdue',unknown:'Non confirmée',wide:'Trop large',fall:'Chute'};
  const variants=['dry','small','offset','slick'];
  const {items,panes}=domesticData;
  const objects=items.filter(r=>r.variant==='dry');
  const saved={objets:'bottle',approche:'lighter'};
  const ok=r=>['done','held'].includes(r.status);
  const mode=()=>grip?'objets':'approche';
  let grip,trial,frame,last,period,timer,started,map;
  function reason(r){
    const text={
      done:'Le contact est stable avant le balayage. La correction est maintenue pendant le dégagement.',
      load:'La prévision dépasse 95 % du couple nominal. Le bras ne démarre pas. Comparer avec le même geste à 338 g.',
      delay:'Le retard annoncé dépasse les 80 ms retenues pour cet essai. Aucun mouvement demandé.',
      absent:'La pointe atteint la limite de recherche sans appui mesurable.',
      lost:'La mesure de courant ne parvient plus au contrôleur.',
      early:'Le bras rencontre la vitre avant la phase de recherche.',
      held:'La prise est confirmée après 30 mm de levée. L’objet suit le trajet de 100 mm et reste entre les deux doigts.',
      slip:'La levée a échoué. Le robot ne lance pas le transport.',
      unknown:'L’objet est soulevé, mais sa couleur est trop proche du gris pour le suivi de V02. Le transport est refusé.',
      wide:'L’ouverture est insuffisante pour saisir le corps du mug. La prise par l’anse reste à étudier.'
    };
    return text[r.status]+(r.event!=null?' Retrait à '+fmt(r.event,2)+' s.':'');
  }
  function report(){
    $('caption').textContent=grip?'8 objets · 4 conditions':'14 scénarios d’approche';
    const count=(arr,test)=>arr.filter(test).length;
    $('summary').textContent=grip?
      `${count(items,ok)} transports réussis sur ${count(items,r=>r.frames.length)} prises simulées. Les 4 cas du mug sont exclus avant fermeture. Sélectionnez une case pour la revoir.`:
      `${count(panes,ok)} balayages effectués, ${count(panes,r=>r.event!=null)} retraits et ${count(panes,r=>!r.rows.length)} départs refusés. Les pics sont calculés sur toute la durée du geste.`;
    const columns=grip?['Objet','Centré','+4 mm','+8 mm','Faible adhérence']:
      ['Scénario','Ancien pic','Nouveau pic','Couple max.','Décision'];
    document.querySelector('thead').innerHTML='<tr>'+columns.map(c=>'<th>'+c+'</th>').join('')+'</tr>';
    const terms={held:'Réussi',wide:'Trop large',unknown:'Doute',slip:'Perdu',fall:'Chute'};
    document.querySelector('tbody').innerHTML=(grip?objects:panes).map(r=>{
      const active=r.id===trial.id?'aria-current="true"':'';
      if(grip)return `<tr ${active}><td>${titles[r.id]}<br><small>${r.mass} g</small></td>${variants.map(v=>{
        const item=items.find(a=>a.id===r.id&&a.variant===v);
        return `<td class="${item===trial?'selected':''}"><button data-trial="${r.id}" data-variant="${v}" class="${ok(item)?'':'warn'}">${terms[item.status]}</button></td>`;
      }).join('')}</tr>`;
      return `<tr ${active}><td><button data-trial="${r.id}">${titles[r.id]}</button></td><td>${force(r.oldPeak)}</td><td>${force(r.peak)}</td><td>${pct(r.usage)}</td><td class="${ok(r)?'':'warn'}">${labels[r.status]}</td></tr>`;
    }).join('');
  }
  function stop(){
    cancelAnimationFrame(timer);timer=null;$('play').textContent='Lire';
  }
  function choose(id){
    stop();
    started=false;
    saved[mode()]=id;
    const r=trial=grip?items.find(a=>a.id===id&&a.variant===$('variant').value):panes.find(a=>a.id===id);
    $('scenario').value=id;
    $('config').textContent=grip?r.mass+' g · '+r.size.join(' × ')+' mm · friction '+fmt(r.mu,3):
      r.mass+' g · '+(id==='late'?240:40)+' ms de retard · cible 3 N';
    $('verdict').textContent=labels[r.status];
    $('verdict').classList.toggle('warn',!ok(r));
    $('reason').textContent=reason(r);
    const f=r.frames?.at(-1);
    const metrics=grip?[
      ['Ouverture du modèle',mm(r.opening)],['Largeur de prise',mm(r.size[2])],
      ['Levée confirmée par le jumeau',f?r.lifted?'Oui':'Non':'—'],
      ['Trajet de la pince',f?mm(f.travel):'—'],['Rotation finale de l’objet',f?fmt(f.rotation)+'°':'—']
    ]:[
      ['Couple prévu au maximum',pct(r.forecast)],['Ancien pic de couple',pct(r.oldUsage)],
      ['Nouveau pic de couple',pct(r.usage)],['Pic d’appui',force(r.peak)],['Temps dans la cible',pct(r.duty)]
    ];
    $('metrics').innerHTML=metrics.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
    last=grip?r.frames.length-1:Math.max((r.old.length-1)*2,r.rows.length-1);
    period=grip?100:20;
    frame=grip?Math.max(0,last):r.event!=null?Math.round(r.event/.02):r.rows.length?390:130;
    $('display').hidden=!grip;
    $('seek').max=Math.max(0,last);
    $('seek').disabled=$('play').disabled=last<0;
    $('legend').hidden=last<0;
    $('legend').innerHTML=(grip?['Pince · hauteur','Objet · hauteur','Objet · trajet horizontal']:
      r.rows.length?['Ancien geste','Approche contrôlée']:['Ancien geste uniquement']).map(l=>'<span>'+l+'</span>').join('');
    report();chart();show(frame);
  }
  function init(){
    grip=location.hash==='#objets';
    $('baseline').href='nano-control.html#'+(grip?'v03':'v04');
    for(const b of document.querySelectorAll('[data-mode]'))b.setAttribute('aria-pressed',String(b.dataset.mode===mode()));
    $('variantLabel').hidden=!grip;
    $('scenario').replaceChildren(...(grip?objects:panes).map(r=>new Option(titles[r.id],r.id)));
    choose(saved[mode()]);
  }
  function show(i){
    const r=trial;
    frame=i;
    $('seek').value=i;
    const sec=i*period/1000;
    const token=(k,v)=>`<span>${k}<b>${v}</b></span>`;
    if(last<0){
      $('display').innerHTML='<p>Aucun mouvement · gabarit incompatible</p>';
      $('time').textContent='—';
      $('phase').textContent='Contrôle de l’ouverture';
      $('readouts').innerHTML=token('Ouverture',mm(r.opening))+token('Largeur avec jeu',mm(r.size[2]+2));
      return;
    }
    $('cursor').setAttribute('transform','translate('+map(sec)+' 0)');
    $('time').textContent=fmt(sec,2)+' / '+fmt(last*period/1000)+' s';
    if(grip){
      const f=r.frames[i],shot=r.frames.slice(0,i+1).findLast(a=>a.png);
      const photo=(f,title)=>`<figure><figcaption>${title}</figcaption><img src="data:image/png;base64,${f.png}" alt="Vue synthétique de V02"></figure>`;
      const shapes=f.outlines.map((polygon,k)=>{
        const points=polygon.map(([x,y])=>[x,-y]).join(' ');
        const fill=k===1?'rgb('+r.color.join(',')+')':'#4c5156';
        return '<polygon points="'+points+'" fill="'+fill+'" stroke="#2f3738" stroke-width="1"/>';
      });
      const floor=r.size[1]/2;
      const scene='<figure><figcaption>Jumeau · '+fmt(f.t)+' s</figcaption>'+
        '<svg style="background:white" viewBox="-98 -120 360 202.5" role="img" aria-label="Objet et patins en projection latérale">'+
        '<path d="M-98 '+floor+'h360" stroke="#969da1" stroke-width="2"/>'+
        '<path d="M-88 0H'+(f.travel*.94)+'" stroke="#4c5156" stroke-width="10" transform="translate(0 '+(-f.lift)+')"/>'+
        shapes.join('')+'</svg></figure>';
      $('display').innerHTML=scene+photo(shot,'V02 · '+fmt(shot.t)+' s');

      $('phase').textContent=sec<.6?'Levée de contrôle':i<10?'Vérification de la prise':i===last?labels[r.status]:sec<2?'Transport':'Maintien';
      $('readouts').innerHTML=token('Effort J7',force(f.force))+token('Hauteur',mm(f.height))+token('Rotation',fmt(f.rotation)+'°');
    }else{
      const a=r.rows[i],old=r.old[Math.floor(i/2)];
      $('phase').textContent=a?['Approche en retrait','Recherche lente du contact','Balayage','Dégagement','Retrait déclenché'][a[6]]:
        r.rows.length?'Retrait terminé':'Départ refusé · relecture de l’ancien geste';
      $('readouts').innerHTML=token('Ancien',force(old?.[1]))+token('Contrôlé',force(a?.[1]))+token('V04',force(a?.[2]))+token('Couple',pct(a?.[4]));
    }
  }
  function chart(){
    const r=trial,svg=$('chart'),w=Math.max(280,svg.clientWidth),h=grip?170:300;
    if(last<0){
      svg.setAttribute('viewBox','0 0 360 150');
      svg.innerHTML=[['Ouverture',r.opening],['Corps du mug',r.size[2]]].map(([label,n],i)=>
        `<text x="12" y="${28+i*67}" font-size="15">${label} · ${mm(n)}</text><rect x="12" y="${40+i*67}" width="${n*4}" height="15" rx="3" fill="${i?'#a44417':'#555'}"/>`).join('');
      return;
    }
    const series=grip?['lift','height','progress'].map(k=>r.frames.map(f=>[f.t,f[k]])):[r.old,r.rows];
    const values=series.flat().map(a=>a[1]);
    const max=grip?Math.max(40,Math.ceil(Math.max(...values)/20)*20):Math.max(4,Math.ceil(Math.max(...values)));
    const min=grip?Math.min(0,20*Math.floor((Math.min(...values)+.1)/20)):0;
    const duration=last*period/1000;
    map=t=>48+(w-73)*t/duration;
    const y=n=>h-22-(n-min)*(h-39)/(max-min);
    const text=(x,Y,s,anchor='middle')=>`<text x="${x}" y="${Y}" text-anchor="${anchor}" fill="#555">${s}</text>`;
    const line=(arr,k)=>`<polyline fill="none" stroke="${['#585858','#007263','#a44417'][k]}" stroke-width="2.3" stroke-linejoin="round" ${grip&&k===1?'stroke-dasharray="6 4"':''} points="${arr.map(a=>map(a[0]).toFixed(2)+','+y(a[1]).toFixed(2)).join(' ')}"/>`;
    svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
    svg.setAttribute('aria-label',grip?'Hauteur et translation en millimètres':'Force de contact en newtons');
    svg.innerHTML=`<g font-size="12">
      ${grip?'':`<rect x="48" y="${y(3.5)}" width="${w-73}" height="${y(2.5)-y(3.5)}" fill="#d4ede7"/>`}
      ${[0,1,2,3,4].map(i=>{
        const n=min+(max-min)*i/4;
        return `<path stroke="#d3d8d8" d="M48 ${y(n)}H${w-25}"/>${text(43,y(n)+4,String(n).replace('.',',')+(i===4?(grip?' mm':' N'):''),'end')}`;
      }).join('')}
      ${[0,1,2,3,4].map(i=>text(map(i*duration/4),h-4,fmt(i*duration/4,grip?2:1)+' s')).join('')}
      ${series.filter(arr=>arr.length).map(line).join('')}
      ${r.event!=null?`<path stroke="#a44417" stroke-dasharray="3 3" d="M${map(r.event)} 6V${h-20}"/>`:''}
      <path id="cursor" transform="translate(${map(frame*period/1000)} 0)" d="M0 5V${h-20}" stroke="#111"/></g>`;
  }
  $('play').onclick=()=>{
    if(timer){stop();return}
    if(!started||frame===last)show(0);
    started=true;
    const start=performance.now()-period*frame;
    $('play').textContent='Pause';
    const tick=now=>{
      const i=Math.max(0,Math.round((now-start)/period));
      if(i>=last){show(last);stop();return}
      if(i!==frame)show(i);
      timer=requestAnimationFrame(tick);
    };
    timer=requestAnimationFrame(tick);
  };
  $('seek').oninput=()=>{stop();started=true;show(+$('seek').value)};
  $('chart').onclick=e=>{
    if(last<0)return;
    stop();started=true;
    const x=e.clientX-$('chart').getBoundingClientRect().left;
    show(Math.round(last*Math.min(1,Math.max(0,(x-48)/($('chart').clientWidth-73)))));
  };
  $('scenario').onchange=$('variant').onchange=()=>choose($('scenario').value);
  document.querySelector('tbody').onclick=e=>{
    const b=e.target.closest('button');
    if(!b)return;
    if(grip)$('variant').value=b.dataset.variant;
    choose(b.dataset.trial);
    $('scenario').focus({preventScroll:true});
    document.querySelector('.intro').scrollIntoView();
  };
  for(const b of document.querySelectorAll('[data-mode]'))b.onclick=()=>{location.hash=b.dataset.mode};
  window.addEventListener('hashchange',()=>{if(['#approche','#objets',''].includes(location.hash))init()});
  document.querySelector('a[href="#method"]').onclick=e=>{
    e.preventDefault();$('method').open=true;$('method').scrollIntoView();
  };
  $('csv').onclick=()=>{
    const r=trial;
    const csv=grip?['status,time_s,lift_mm,height_mm,travel_mm,progress_mm,rotation_deg,effort_N,contact,both_pads,u_px,v_px',
      ...r.frames.map(f=>[r.status,f.t,f.lift,f.height,f.travel,f.progress,f.rotation,f.force,+f.contact,+f.held,...(f.pixel||[null,null])].join(','))]:
      ['status,time_s,old_N,old_peak_ratio,contact_N,v04_N,shift_mm,peak_ratio,current_ratio,phase',
      ...Array.from({length:last+1},(_,i)=>[r.status,(i*.02).toFixed(2),...(i%2===0&&r.old[i/2]?r.old[i/2].slice(1):[null,null]),...(r.rows[i]?.slice(1)||Array(6).fill(null))].join(','))];
    if(last<0)csv.push([r.status,...Array(11).fill(null)].join(','));
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([csv.join('\r\n')],{type:'text/csv'}));
    a.download=[mode(),r.id,r.variant].filter(Boolean).join('-')+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  init();
  new ResizeObserver(chart).observe($('chart'));
})();
