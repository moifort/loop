// Review after a 3D change. Ticks stay in this browser.
(()=>{
const steps=[
  ['Intention','Écrire en une phrase ce qui change et pourquoi. Noter ce qui ne doit pas bouger : axes, perçages, prises.','À l’œil',
    ['Le problème à résoudre est écrit','Les pièces voisines touchées sont listées']],
  ['Simplicité','Compter avant et après. Une modification qui ajoute des pièces doit régler un problème nommé.','À l’œil',
    ['Pas plus de vis ni de pièces, sauf raison écrite','Ossature nue, sans cache ni béquille']],
  ['Pièces imprimables','Lancer <code>uv run banc/pieces.py piece.stl</code>, puis trancher.','Automatique',
    ['Pièce fermée et d’un seul tenant','Tient sur le plateau de 256 mm','Couches orientées pour ne pas travailler en arrachement']],
  ['Montage','Rejouer l’assemblage dans l’ordre, puis le démontage de chaque pièce.','À l’œil',
    ['Passage du tournevis libre devant chaque vis, Ø 7 × 90 mm','Chaque moteur sort sans démonter le reste, prises débranchées','Aucune pièce ne se monte à l’envers']],
  ['Câblage','Lancer <code>node banc/cables.cjs</code> si le plan 3D est à jour. Suivre ensuite chaque fil du doigt.','Automatique et à l’œil',
    ['Chaque bout arrive dans une prise, un composant ou une épissure','Rayon de 5 diamètres là où le câble bouge, 3 là où il est fixe','15 mm libres de chaque côté des prises pour les doigts','Une prise par bloc moteur, faisceau préparé sur table']],
  ['Mouvement','Faire tourner chaque articulation touchée sur toute sa course, dans les deux sens.','Automatique et à l’œil',
    ['Au moins 3 mm entre les pièces mobiles','Câbles suivis pendant tout le mouvement','Repli et position haute vérifiés']],
  ['Physique','Reporter la masse du trancheur, plus 15 %, dans le banc ci-dessus.','Automatique',
    ['20 mm de marge à l’arrêt et 10 mm au freinage','Moteurs sous 80 % de leur couple, ou écart justifié','Test d’incertitude regardé']],
  ['Solidité','Charger la pièce avec l’effort maximal du moteur, puis avec un choc. Calculer la contrainte et la flèche.','Calcul à faire',
    ['Contrainte au moins 3 fois sous la limite du matériau imprimé','Flèche cumulée de 5 mm au plus à la pince','Efforts repris par les pièces, pas par les vis seules']],
  ['Non-régression','Lancer <code>python3 banc/controles.py</code>. Un résultat qui change doit être expliqué avant d’être accepté.','Automatique',
    ['Tous les contrôles passent, ou l’écart est expliqué','Champs des caméras et du LiDAR toujours dégagés']],
  ['Preuve et documentation','Imprimer d’abord le plus petit tronçon qui peut échouer. Peser, charger, comparer.','Sur la pièce',
    ['Masse pesée à 5 % du calcul, sinon calcul refait','Tronçon chargé à deux fois l’effort prévu','BOM, plans, vue 3D et suivi à jour avant le push']],
];
const list=document.querySelector('#review'),key='nano-relecture';
let ticks={};
try{ticks=JSON.parse(localStorage.getItem(key))||{}}catch{}
const save=()=>{try{localStorage.setItem(key,JSON.stringify(ticks))}catch{}};
list.innerHTML=steps.map(([name,how,who,items],i)=>`<li><b>${name}</b> <small>${who}</small><p>${how}</p>${items.map((t,j)=>
  `<label><input type="checkbox" data-id="${i}-${j}">${t}</label>`).join('')}</li>`).join('');
const boxes=[...list.querySelectorAll('input')],out=document.querySelector('#reviewed');
function show(){
  boxes.forEach(b=>{b.checked=!!ticks[b.dataset.id]});
  out.textContent=`${boxes.filter(b=>b.checked).length} points vérifiés sur ${boxes.length}.`;
}
list.onchange=e=>{ticks[e.target.dataset.id]=e.target.checked;save();show()};
document.querySelector('#reset').onclick=()=>{ticks={};save();show()};
document.querySelector('#summary').onclick=async()=>{
  const text=steps.map(([name,,,items],i)=>items.map((t,j)=>`${ticks[i+'-'+j]?'[x]':'[ ]'} ${name} : ${t}`).join('\n')).join('\n');
  try{await navigator.clipboard.writeText(text);out.textContent='Bilan copié.'}catch{out.textContent='Copie refusée par le navigateur.'}
};
show();
})();
