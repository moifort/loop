'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const fmt = (n, digits=2) => n.toFixed(digits).replace('.', ',');
  const percent = n => fmt(n*100,1)+' %';
  const force = n => fmt(n)+' N';
  const buttons = document.querySelectorAll('[data-sensor]');
  const choices = {v03:4, v04:6};
  let started, sensor, grip, runs, run, frame, animation, xScale;
  const name = r => grip ? (r.jam ? 'Pince bloquée à vide' : !r.width ? 'À vide' :
    r.width+' mm · '+(r.soft?'souple':'rigide')) :
    r.mass+' g · '+(r.pad?r.pad+' N':'sans appui');
  function verdict(r) {
    if(r.usage>1) return ['J'+r.axis+' hors nominal','Le couple demandé dépasse le nominal. La trajectoire reste imposée dans le calcul.',true];
    if(!r.expected && r.detected) return ['Faux contact','Le moteur force sur une butée. La pince est vide, malgré un signal comparable à celui d’un objet de 35 mm.',true];
    if(!r.expected) return ['Sans contact','Le témoin à vide permet de vérifier si le bruit déclenche une alerte.',false];
    if(!r.detected) return ['Signal instable','L’appui est au seuil de 1 N. Une petite erreur suffit pour perdre le signal.',true];
    return ['Signal stable',grip?'Le courant indique une résistance. Pour confirmer la prise, il faut aussi vérifier l’objet avec V02.':'Le signal persiste pendant le balayage. Comparez ce geste à l’essai avec régulation de l’appui.',false];
  }
  function stop(){
    cancelAnimationFrame(animation);
    animation=null;
    $('play').textContent='Lire';
  }
  function select(index){
    stop();
    started=false;
    choices[sensor]=index;
    $('trial').selectedIndex=index;
    run=runs[index];
    $('seek').max=run.rows.length-1;
    const [label,reason,warn]=verdict(run);
    $('verdict').textContent=label;
    $('verdict').classList.toggle('warn',warn);
    $('reason').textContent=reason;
    $('mae').textContent=force(run.mae);
    $('duty').textContent=percent(run.duty);
    $('peakLabel').textContent=grip?'Erreur maximale':'Pic de couple J'+run.axis+' / nominal';
    $('peak').textContent=grip?force(run.peak):percent(run.usage);
    $('peak').classList.toggle('warn',run.usage>1);
    $('trials').innerHTML=runs.map((r,i)=>{
      const [text,,warning]=verdict(r);
      return `<tr ${i===index?'aria-current="true"':''}><td><button data-index="${i}">${name(r)}</button></td>
        <td>${fmt(r.actual)}</td><td>${fmt(r.estimated)}</td><td class="extra">${fmt(r.mae)}</td>
        <td class="extra">${percent(r.duty)}</td><td class="${warning?'warn':''}">${text}</td></tr>`;
    }).join('');
    frame=+$('seek').max/2;
    chart();
    show(frame);
  }
  function init(){
    sensor=location.hash==='#v04'?'v04':location.hash==='#v03'?'v03':sensor||'v03';
    grip=sensor==='v03';
    for(const b of buttons)b.setAttribute('aria-pressed',String(b.dataset.sensor===sensor));
    $('control').href='nano-control.html#'+sensor;
    $('control').textContent=grip?'Tester la prise avec V02 →':'Réguler l’appui →';
    $('plan').href='nano-bom.html#'+sensor;
    $('heading').textContent=grip?'J7 · Pince':'J3 à J5 · Vitre';
    runs=effortData.runs.filter(r=>r.sensor===sensor && r.mode===$('mode').value);
    $('trial').replaceChildren(...runs.map((r,i)=>new Option(name(r),i)));
    $('caption').textContent=runs.length+' essais · '+$('mode').selectedOptions[0].textContent;
    $('interval').textContent=(grip?'Maintien de 1,95 à 2,25 s.':'Balayage de 2,8 à 17,2 s.')+' Sélectionnez une ligne pour revoir le geste.';
    select(choices[sensor]);
  }
  const link=(x,y,u,v,w)=>`<path d="M${x} ${y}L${u} ${v}" stroke-width="${w}"/><path d="M${x} ${y}L${u} ${v}" stroke="white" stroke-width="${w-4}"/>`;
  const hub=(x,y,r)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="white"/><circle cx="${x}" cy="${y}" r="${r*.4}" fill="#222"/>`;
  const note=(x,y,s,anchor='start')=>`<text x="${x}" y="${y}" text-anchor="${anchor}" stroke="none" fill="#222">${s}</text>`;
  function jaw(r){
    const a=r[6]*Math.PI/180, x=200+3*(60.5*Math.cos(a)+21.09*Math.sin(a)), y=226-3*r[5];
    const h=3*Math.min(run.width,Math.max(0,r[5]));
    return `<rect x="88" y="146" width="100" height="90" rx="8" fill="#e1e4e6"/>
      <path d="M110 158v65m10-65v65m10-65v65" stroke="#959ba1"/>
      ${link(170,238,440,238,24)}
      ${run.width?`<rect x="336" y="${226-h}" width="92" height="${h}" rx="5" fill="${run.soft?'url(#hatch)':'#dadfe2'}"/>`:''}
      ${link(200,151,x,y-12,24)}${hub(200,151,27)}${hub(x,y-12,12)}
      ${run.jam?'<path stroke="#ad481b" stroke-width="5" d="M247 155l14-28 16 28Z"/>':''}
      ${note(174,108,'J7','end')}${note(42,40,fmt(r[6],1)+'°')}
      <path d="M462 226h18m-18 -${r[5]*3}h18m-9 0V226" stroke="#85898b"/>
      ${note(488,Math.min(225,234-1.5*r[5]),fmt(r[5],1)+' mm')}
      ${r[3]?`<path d="M${x} ${y-54}v24m-7-8l7 8 7-8" stroke="#ad481b" stroke-width="4"/>`:''}
      ${note(42,282,name(run))}`;
  }
  function glass(r){
    const p=effortData.path[frame].map((n,i)=>i%2?449-.2*n:357-.2*n);
    const [a,b,c,d,e,f,x,y]=p;
    const joint=(u,v,k)=>`<circle cx="${u}" cy="${v}" r="16" fill="white"/>${note(u,v+6,'J'+k,'middle')}`;
    return `<rect x="433" y="35" width="14" height="222" fill="url(#hatch)"/>
      <path d="M${a} ${b}v90" stroke="#c3c8cb" stroke-width="17"/>
      ${link(a,b,c,d,20)}${link(c,d,e,f,16)}${link(e,f,x-6,y,11)}
      <path d="M${x-3} ${y-11}v22" stroke-width="6"/>
      ${joint(a,b,3)}${joint(c,d,4)}${joint(e,f,5)}
      ${note(42,40,run.mass+' g')}${note(42,73,'Vitre · profil')}
      ${note(466,36,'2,03 m')}${note(466,252,'1,00 m')}
      <path d="M447 ${y}h17" stroke="#777"/>${note(470,Math.max(66,Math.min(226,y+6)),fmt(r[8]/1000)+' m')}
      ${r[3]?`<path d="M550 ${y}h25m-7-7 7 7-7 7" stroke="#ad481b" stroke-width="4"/>`:''}`;
  }
  function show(i){
    frame=i;
    const r=run.rows[i];
    $('drawing').innerHTML=`<defs><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0" stroke="#999"/></pattern></defs>
      <g fill="none" stroke="#222" stroke-width="2" stroke-linecap="round" font-size="19">
      ${grip?jaw(r):glass(r)}
      <text x="600" y="282" text-anchor="end" stroke="none" fill="${r[3]?'#ad481b':'#555'}">${r[3]?'Contact estimé':'Aucun signal'}</text></g>`;
    $('seek').value=i;
    $('time').textContent=fmt(r[0])+' / '+run.rows.at(-1)[0]+' s';
    $('actual').textContent=force(r[1]);
    $('estimated').textContent=force(r[2]);
    $('currents').textContent=grip?'J7  '+fmt(r[4],3)+' A':r.slice(4,7).map((n,k)=>'J'+(k+3)+'  '+fmt(n,2)+' A').join('  ·  ');
    $('cursor').setAttribute('transform','translate('+xScale(i)+' 0)');
  }
  function chart(){
    const plot=$('plot'), w=Math.max(300,Math.round(plot.clientWidth)), h=150, n=run.rows.length-1;
    const max=grip?10:Math.max(2,run.pad+1);
    const y=v=>h-18-v*(h-33)/max;
    xScale=i=>34+(w-62)*i/n;
    const line=k=>run.rows.map((r,i)=>fmtPoint(xScale(i),y(r[k]))).join(' ');
    const fmtPoint=(x,y)=>x.toFixed(2)+','+y.toFixed(2);
    const [start,end]=grip?[195,225]:[140,860];
    plot.setAttribute('viewBox','0 0 '+w+' '+h);
    plot.innerHTML=`<g font-size="12">
      <rect x="${xScale(start)}" y="6" width="${xScale(end)-xScale(start)}" height="${h-24}" fill="#eef0f1"/>
      ${[0,max/2,max].map(v=>`<path stroke="#d7dadd" d="M34 ${y(v)}H${w-28}"/>${note(29,y(v)+4,String(v).replace('.',',')+(v===max?' N':''),'end')}`).join('')}
      ${[0,1,2,3,4].map(i=>note(xScale(n*i/4),148,i*run.rows[n][0]/4+' s','middle')).join('')}
      <g fill="none" stroke-width="2.2" stroke-linejoin="round"><polyline stroke="#202225" points="${line(1)}"/>
      <polyline stroke="#bf511b" stroke-dasharray="6 4" points="${line(2)}"/></g>
      <path id="cursor" transform="translate(${xScale(frame)} 0)" d="M0 5V${h-16}" stroke="#111"/></g>`;
  }
  $('play').onclick=()=>{
    if(animation){stop();return}
    if(frame===run.rows.length-1 || !started)show(0);
    started=true;
    const start=performance.now()-run.rows[frame][0]*1000;
    $('play').textContent='Pause';
    const tick=now=>{
      const i=Math.max(0,Math.round((now-start)/(grip?10:20)));
      if(i>=run.rows.length-1){show(run.rows.length-1);stop();return}
      if(frame!==i)show(i);
      animation=requestAnimationFrame(tick);
    };
    animation=requestAnimationFrame(tick);
  };
  $('seek').oninput=()=>{stop();started=true;show(+$('seek').value)};
  $('plot').onclick=e=>{
    stop();
    started=true;
    const x=e.clientX-$('plot').getBoundingClientRect().left;
    show(Math.round(Math.min(1,Math.max(0,(x-34)/($('plot').clientWidth-62)))*(run.rows.length-1)));
  };
  $('trials').onclick=e=>{
    const button=e.target.closest('button');
    if(!button)return;
    select(+button.dataset.index);
    $('trial').focus({preventScroll:true});
    document.querySelector('.intro').scrollIntoView();
  };
  $('trial').onchange=()=>select($('trial').selectedIndex);
  $('mode').onchange=init;
  for(const b of buttons)b.onclick=()=>{location.hash=b.dataset.sensor};
  window.addEventListener('hashchange',()=>{if(['#v03','#v04',''].includes(location.hash))init()});
  document.querySelector('a[href="#method"]').onclick=e=>{
    e.preventDefault();
    $('method').open=true;
    $('method').scrollIntoView();
  };
  $('csv').onclick=()=>{
    const fields='time_s,reference_N,estimate_N,signal,'+(grip?
      'j7_A,gap_mm,angle_deg,speed_deg_s,target_deg':'j3_A,j4_A,j5_A,peak_nominal_ratio,height_mm');
    const data=[fields,...run.rows.map(r=>r.join(','))].join('\r\n');
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([data],{type:'text/csv'}));
    a.download=[sensor,run.mode,grip?(run.jam?'jam':run.width+'mm-'+(run.soft?'soft':'hard')):run.mass+'g-'+run.pad+'N'].join('-')+'.csv';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  init();
  new ResizeObserver(chart).observe($('plot'));
})();
