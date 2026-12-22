'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const number = (v,d=2)=>v.toFixed(d).replace('.',',');
  const mm = v=>v==null?'—':number(v,1)+' mm';
  const force = v=>number(v)+' N';
  const pct = v=>number(v*100,1)+' %';
  const labels = {
    medium:'35 mm · 120 g',small:'15 mm · 80 g',large:'55 mm · 180 g',
    empty:'Pince vide',jam:'Blocage à vide',decoy:'Blocage et objet en arrière-plan',
    slip:'Objet glissant · 230 g',dim:'Faible contraste',blind:'Optique masquée',blur:'Images perdues',
    flat:'Vitre plane',tilt:'Vitre inclinée',recess:'Vitre en retrait de 2 mm',
    soft:'Tampon souple · 0,6 N/mm',hard:'Tampon ferme · 1,6 N/mm',
    bias:'Inclinaison et erreur de mesure',heavy:'Vitre inclinée · 500 g',
    overload:'Vitre avancée de 3 mm · 500 g',late:'Retard de 240 ms',slower:'240 ms · gain réduit',
    missing:'Vitre hors de portée'
  };
  const decisions={confirm:'Prise confirmée',no_load:'Sans maintien',drift:'Objet décalé',unknown:'Non confirmée'};
  let grip, trials, trial, frame, last, timer, started, map;
  const saved={v03:'decoy',v04:'tilt'};
  const mode=()=>grip?'v03':'v04';
  const jitter = (a,b)=>a&&b?Math.hypot(a[0]-b[0],a[1]-b[1]):null;
  const token=(k,v)=>`<span>${k}<b>${v}</b></span>`;
  const truth=r=>r.truth?'Soulevé':r.frames[0].height===null?'Aucun objet en prise':'Resté sur table';
  function diagnosis(r){
    if(grip){
      if(r.decision==='confirm')return 'Le moteur reste en charge et la cible suit la pince pendant la levée.';
      if(r.id==='slip')return 'Le bloc glisse entre les doigts. La résistance disparaît pendant la levée.';
      if(r.id==='decoy')return 'J7 force sur la butée. La cible visible se décale pendant la levée et reste en arrière-plan.';
      if(r.id==='jam')return 'J7 force sur la butée. V02 ne retrouve aucune cible entre les doigts.';
      if(r.id==='empty')return 'La pince se ferme sans résistance durable.';
      return 'Le bloc est soulevé dans le modèle. La vue ne permet pas de confirmer la prise. Refaire une observation avant le transport.';
    }
    if(r.loop.stop!==null)return 'La correction atteint sa limite sans retrouver la vitre. La recherche cesse à '+number(r.loop.stop)+' s et la pointe recule. Le balayage simulé continue à vide.';
    if(r.loop.usage>1)return 'J5 dépasse le couple nominal au début du balayage. La trajectoire reste imposée. Écarter cette configuration.';
    if(r.id==='heavy')return 'J5 arrive presque à son couple nominal. La marge calculée est très faible.';
    if(r.id==='late')return 'Le bras corrige une mesure déjà ancienne. L’appui oscille autour de la consigne.';
    if(r.id==='slower')return 'Réduire le gain atténue les oscillations. L’appui sort encore trop souvent de la cible.';
    if(r.id==='flat')return 'Sur une vitre parfaitement alignée, la correction réagit surtout au bruit de mesure.';
    return 'Le bras ajuste la position de la pointe pour ramener l’appui entre 2,5 et 3,5 N.';
  }
  function status(r){
    if(grip)return decisions[r.decision];
    if(r.loop.stop!==null)return 'Recherche interrompue';
    if(r.loop.usage>1)return 'J5 hors nominal';
    if(r.loop.usage>.95)return 'Faible marge sur J5';
    return r.loop.duty>=.9?'Appui stable':'Appui instable';
  }
  const alert=r=>grip?r.decision!=='confirm':r.loop.usage>.95||r.loop.duty<.9;
  function report(){
    const valid=trials.filter(r=>r.truth);
    const wrong=trials.filter(r=>!r.truth);
    const confirmed=r=>r.decision==='confirm';
    $('caption').textContent=trials.length+(grip?' essais de levée':' comparaisons sur vitre');
    $('summary').textContent=grip?
      `Fausses prises sur les ${wrong.length} échecs simulés · ${wrong.filter(r=>r.motor).length} avec V03 seul, ${wrong.filter(confirmed).length} avec V02 et V03. Sur ${valid.length} objets soulevés, ${valid.filter(confirmed).length} sont confirmés.`:
      'Temps entre 2,5 et 3,5 N pendant le balayage. Le pic de couple tient aussi compte de l’approche et du retrait.';
    const headers=grip?['Scénario','Jumeau','V03 seul','V02 + V03']:['Scénario','Sans correction','Avec correction','Pic J5 régulé','Diagnostic'];
    document.querySelector('thead').innerHTML='<tr>'+headers.map((h,i)=>`<th class="${i===headers.length-2&&!grip?'extra':''}">${h}</th>`).join('')+'</tr>';
    document.querySelector('tbody').innerHTML=trials.map(r=>{
      const fields=grip?`<td>${truth(r)}</td><td>${r.motor?'Résistance':'Sans maintien'}</td>`:
        `<td>${pct(r.ref.duty)}</td><td>${pct(r.loop.duty)}</td><td class="extra">${pct(r.loop.usage)}</td>`;
      return `<tr ${r===trial?'aria-current="true"':''}><td><button data-trial="${r.id}">${labels[r.id]}</button></td>${fields}<td class="${alert(r)?'warn':''}">${status(r)}</td></tr>`;
    }).join('');
  }
  function stop(){
    cancelAnimationFrame(timer);timer=null;$('play').textContent='Lire';
  }
  function choose(id){
    stop();
    trial=trials.find(r=>r.id===id);
    saved[mode()]=id;
    $('scenario').value=id;
    started=false;
    last=grip?trial.frames.length-1:trial.loop.rows.length-1;
    frame=grip?last:last/2;
    $('seek').max=last;
    $('config').textContent=grip?'V02 · 10 images/s · levée de 30 mm':
      'Cible 3 N · '+(['heavy','overload'].includes(id)?500:338)+' g · '+(['late','slower'].includes(id)?'240 ms · tampon ferme et vitre inclinée':'40 ms de retard');
    $('verdict').textContent=status(trial);
    $('verdict').classList.toggle('warn',alert(trial));
    $('reason').textContent=diagnosis(trial);
    const r=trial.loop;
    const points=trial.frames?.map(f=>jitter(f.pixel,trial.frames[0].pixel));
    const metrics=grip?[
      ['État dans le jumeau',truth(trial)],['V03 seul',trial.motor?'Résistance':'Sans maintien'],
      ['Images avec cible',points.filter(v=>v!=null).length+' / 11'],
      ['Dérive maximale',points.every(v=>v!=null)?number(Math.max(...points),1)+' px':'—']
    ]:[
      ['Dans la cible sans correction',pct(trial.ref.duty)],['Dans la cible avec correction',pct(r.duty)],
      ['Erreur moyenne régulée',force(r.mae)],['Pic d’appui régulé',force(r.peak)],['Pic J'+r.axis+' / nominal',pct(r.usage)]
    ];
    $('metrics').innerHTML=metrics.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
    $('legend').innerHTML=(grip?(trial.frames[0].height===null?['Pince seule']:['Pince','Objet dans le jumeau']):['Sans correction','Avec correction','Cible ±0,5 N']).map(s=>'<span>'+s+'</span>').join('');
    $('display').style.display=grip?'flex':'none';
    $('display').innerHTML=grip?picture(trial.frames[0],'V02 · départ')+'<figure id="current"></figure>':'';
    report();chart();show(frame);
  }
  function init(){
    grip=location.hash!=='#v04';
    trials=grip?controlData.grabs:controlData.windows;
    $('next').href='nano-domestic.html#'+(grip?'objets':'approche');
    $('next').textContent=grip?'Tester les objets du quotidien →':'Tester l’approche du bras →';
    $('baseline').href='nano-efforts.html#'+mode();
    for(const b of document.querySelectorAll('[data-mode]'))b.setAttribute('aria-pressed',String(b.dataset.mode===mode()));
    $('scenario').replaceChildren(...trials.map(r=>new Option(labels[r.id],r.id)));
    choose(saved[mode()]);
  }
  function picture(f,title,wrap=true){
    const dot=f.pixel?`<circle cx="${f.pixel[0]}" cy="${f.pixel[1]}" r="3" fill="none" stroke="white" stroke-width="1"/>`:'';
    const img=f.png?`<image width="128" height="72" href="data:image/png;base64,${f.png}"/>${dot}`:'<text x="64" y="40" font-size="9" text-anchor="middle" fill="white">Image perdue</text>';
    const html=`<figcaption>${title}</figcaption><svg viewBox="0 0 128 72" role="img" aria-label="Image simulée de la paume">${img}</svg>`;
    return wrap?'<figure>'+html+'</figure>':html;
  }
  function show(i){
    frame=i;
    $('seek').value=i;
    $('time').textContent=number(i*(grip ? .1 : .02),2)+' / '+(grip?'1':'20')+' s';
    $('cursor').setAttribute('transform','translate('+map(i)+' 0)');
    if(grip){
      const f=trial.frames[i];
      $('current').innerHTML=picture(f,'V02 · '+number(i/10,1)+' s',false);
      $('readouts').innerHTML=token('Effort J7',force(f.force))+token('Pince',mm(f.lift))+token('Objet',mm(f.height));
    }else{
      const a=trial.loop.rows[i];
      $('readouts').innerHTML=token('Sans',force(trial.ref.rows[i][1]))+token('Avec',force(a[1]))+token('V04',force(a[2]))+token('Correction',mm(a[3]));
    }
  }
  function chart(){
    const svg=$('chart'), w=Math.max(280,svg.clientWidth), h=grip?155:w<480?235:320;
    const series=grip?[trial.frames.map(f=>f.lift),trial.frames.map(f=>f.height)]:
      [trial.ref.rows.map(r=>r[1]),trial.loop.rows.map(r=>r[1])];
    const max=grip?30:Math.max(6,Math.ceil(Math.max(...series.flat())/3)*3);
    const y=n=>h-22-n*(h-39)/max;
    map=i=>48+(w-73)*i/last;
    const lines=series.map((values,k)=>{
      if(values[0]==null)return '';
      const pts=values.map((v,i)=>map(i).toFixed(2)+','+y(v).toFixed(2)).join(' ');
      return `<polyline fill="none" stroke="${k?'#007263':'#535659'}" stroke-width="${k?2.6:2}" stroke-linejoin="round" points="${pts}" ${grip&&k?'stroke-dasharray="6 4"':''}/>`;
    });
    const text=(x,Y,s,anchor='middle')=>`<text x="${x}" y="${Y}" text-anchor="${anchor}" fill="#555">${s}</text>`;
    svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
    svg.setAttribute('aria-label',grip?'Hauteur de levée en millimètres':'Appui sur la vitre en newtons');
    svg.innerHTML=`<g font-size="12">
      ${grip?'':`<rect x="48" y="${y(3.5)}" width="${w-73}" height="${y(2.5)-y(3.5)}" fill="#d4ede7"/>`}
      ${[0,1,2,3].map(i=>`<path stroke="#d3d8d8" d="M48 ${y(max*i/3)}H${w-25}"/>${text(43,y(max*i/3)+4,max*i/3+(i===3?(grip?' mm':' N'):''),'end')}`).join('')}
      ${[0,1,2,3,4].map(i=>text(map(last*i/4),h-4,number(i*(grip ? .25 : 5),grip?2:0)+' s')).join('')}
      ${lines.join('')}<path id="cursor" transform="translate(${map(frame)} 0)" d="M0 5V${h-20}" stroke="#111"/></g>`;
  }
  $('play').onclick=()=>{
    if(timer){stop();return}
    if(!started||frame===last)show(0);
    started=true;
    const period=grip?100:20;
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
    stop();started=true;
    const x=e.clientX-$('chart').getBoundingClientRect().left;
    show(Math.round(last*Math.min(1,Math.max(0,(x-48)/($('chart').clientWidth-73)))));
  };
  $('scenario').onchange=()=>choose($('scenario').value);
  document.querySelector('tbody').onclick=e=>{
    const b=e.target.closest('button');
    if(!b)return;
    choose(b.dataset.trial);
    $('scenario').focus({preventScroll:true});
    document.querySelector('.intro').scrollIntoView();
  };
  for(const b of document.querySelectorAll('[data-mode]'))b.onclick=()=>{location.hash=b.dataset.mode};
  window.addEventListener('hashchange',()=>{if(['#v03','#v04',''].includes(location.hash))init()});
  document.querySelector('a[href="#method"]').onclick=e=>{
    e.preventDefault();$('method').open=true;$('method').scrollIntoView();
  };
  $('csv').onclick=()=>{
    const fields='actual_N,estimated_N,shift_mm,command_mm,J3_ratio,J4_ratio,J5_ratio,J3_delta_deg,J4_delta_deg,J5_delta_deg,J3_A,J4_A,J5_A'.split(',');
    const csv=grip?['time_s,lift_mm,height_mm,force_N,contact,u_px,v_px',...trial.frames.map(f=>[(f.t-2).toFixed(1),f.lift,f.height,f.force,+f.contact,...(f.pixel||[null,null])].join(','))]:
      [['time_s',...['ref','loop'].flatMap(k=>fields.map(s=>k+'_'+s))].join(','),...trial.ref.rows.map((row,i)=>[...row,...trial.loop.rows[i].slice(1)].join(','))];
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([csv.join('\r\n')],{type:'text/csv'}));
    a.download=mode()+'-'+trial.id+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  init();
  new ResizeObserver(chart).observe($('chart'));
})();
