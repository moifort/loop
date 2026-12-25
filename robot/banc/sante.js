// Targets, history and next measurements, written by sante.py.
(()=>{
const {date,exigences,mesures,historique}=benchHealth,$=s=>document.querySelector(s);
const fr=v=>v.toLocaleString('fr-FR',{maximumFractionDigits:2}),day=d=>d.split('-').reverse().join('/');
const name=Object.fromEntries(exigences.map(e=>[e.id,e.nom.split(',')[0]]));
const held=exigences.filter(e=>e.tenu).length,real=exigences.filter(e=>e.preuve==='Mesuré').length;
$('#healthsum').textContent=`${held} exigences sur ${exigences.length} tenues. ${real?real+' mesurées':'Aucune n’est mesurée'} sur une vraie pièce. Mis à jour le ${day(date)}.`;
$('#targets tbody').innerHTML=[...exigences].sort((a,b)=>a.tenu-b.tenu).map(e=>`<tr><td>${e.nom}${e.tenu||!e.suite?'':`<small>${e.suite}</small>`}</td>
  <td class="${e.tenu?'':'warn'}">${fr(e.valeur)} ${e.unite}<small>${day(e.date)} · ${e.preuve}</small></td>
  <td>${e.sens==='min'?'au moins':'au plus'} ${fr(e.cible)} ${e.unite}</td><td class="${e.tenu?'':'warn'}">${e.tenu?'Tenue':e.pire?'Aggravée':'Écart connu'}</td></tr>`).join('');
$('#measures tbody').innerHTML=mesures.map(m=>`<tr><td>${m.nom}</td><td>${m.comment}</td><td>${
  m.mesure!=null?(m.erreur==null?'Mesuré':`Mesuré, ${m.erreur>0?'+':''}${fr(m.erreur)} % par rapport au calcul`):
  m.effets.map(e=>`${name[e.id]} : ± ${fr(e.ecart)} ${e.unite==='%'?'points':e.unite}`).join('<br>')||(m.exigences.length?'Inconnu : '+m.exigences.map(i=>name[i]).join(', '):'Hors exigences')}</td><td>${m.attend}</td></tr>`).join('');
function chart(id){
  const e=exigences.find(x=>x.id===id),pts=historique.filter(r=>r[e.cle]!=null).slice(-12);
  const v=[...pts.map(r=>r[e.cle]),e.cible],lo=Math.min(...v),hi=Math.max(...v),pad=(hi-lo||1)*.2;
  const x=i=>pts.length>1?20+i*300/(pts.length-1):170,y=n=>104-84*(n-lo+pad)/(hi-lo+2*pad);
  const ok=n=>e.sens==='min'?n>=e.cible:n<=e.cible;
  return `<figure><figcaption>${e.nom.split(',')[0]}, en ${e.unite}</figcaption><svg viewBox="0 0 390 130" role="img" aria-label="${e.nom} : ${pts.map(r=>r.version+' '+fr(r[e.cle])).join(', ')}">
  <line x1="0" x2="340" y1="${y(e.cible)}" y2="${y(e.cible)}" stroke="#888" stroke-dasharray="4 4"/><text x="345" y="${y(e.cible)+4}">cible ${fr(e.cible)}</text>
  <polyline points="${pts.map((r,i)=>x(i)+','+y(r[e.cle])).join(' ')}" fill="none" stroke="#171717" stroke-width="1.5"/>
  ${pts.map((r,i)=>`<circle cx="${x(i)}" cy="${y(r[e.cle])}" r="4" fill="${ok(r[e.cle])?'var(--accent)':'var(--warn)'}"><title>${r.version}</title></circle>
  <text x="${x(i)}" y="${y(r[e.cle])-9}" text-anchor="middle">${fr(r[e.cle])}</text><text x="${x(i)}" y="126" text-anchor="middle">${day(r.date).slice(0,5)}</text>`).join('')}</svg></figure>`;
}
$('#trend').innerHTML=['freinage','arret','j1'].map(chart).join('');
})();
