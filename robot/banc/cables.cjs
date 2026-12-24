// Cables of the 3D plan over the whole movement: bend radius where they move and where they are fixed, and stretch.
// The geometry comes from plan-3d.js itself, so the check follows the drawing.
const fs=require('node:fs');
const path=require('node:path');
const root=path.join(__dirname,'..');
const read=f=>fs.readFileSync(path.join(root,f),'utf8');
const code=read('plan-3d.js');
const part=(from,to)=>{
  const a=code.indexOf(from),b=code.indexOf(to,a);
  if(a<0||b<0)throw Error('plan-3d.js a changé : repère introuvable « '+(a<0?from:to)+' »');
  return code.slice(a,b);
};
const kit=new Function(read('plan-3d-data.js')+`;const D=PLAN3D;
${part('const clamp=','\n// ----')}
${part('const STOPS=','const near=')}
${part('const LOOPS=','const SIDES=')}
return {D,setPose,smooth,axisOf,bends};`)();
const {D,setPose,smooth,axisOf}=kit;
const names={P:'Alimentation',B:'Bus moteurs',V:'Capteur',U1:'USB V01',U2:'USB V02',U3:'USB cartes',U4:'USB cartes'};
const sub=(a,b)=>a.map((v,i)=>v-b[i]),size=v=>Math.hypot(...v);
// Points of the drawing with a mark for those inside a joint. The smoothed line takes the mark of its nearest one.
function points(cable){
  return cable.path.flatMap(([a,...rest])=>typeof a==='string'?
    kit.bends[a](...rest).map(p=>[p,true]):axisOf({path:[[a,...rest]]}).map(p=>[p,false]));
}
function tightest(line,source,moving){
  let best=Infinity,at=null;
  for(let i=1;i<line.length-1;i++){
    const near=source.reduce((m,s)=>{const d=size(sub(s[0],line[i]));return d<m[0]?[d,s[1]]:m},[Infinity,false]);
    if(near[1]!==moving)continue;
    const a=size(sub(line[i],line[i-1])),b=size(sub(line[i+1],line[i])),c=size(sub(line[i+1],line[i-1]));
    const s=(a+b+c)/2,area=Math.sqrt(Math.max(0,s*(s-a)*(s-b)*(s-c))),r=area?a*b*c/(4*area):Infinity;
    if(r<best){best=r;at=line[i]}
  }
  return [best,at];
}
const rows=D.cables.map((c,i)=>({name:`${names[c.n]||c.n} n° ${i+1} (Ø ${(2*c.r).toFixed(1)})`,d:2*c.r,
  crosses:c.path.some(p=>typeof p[0]==='string'),bends:[[Infinity],[Infinity]],min:Infinity,max:0}));
const steps=60;
for(let k=0;k<=steps;k++){
  setPose(3*k/steps);
  D.cables.forEach((c,i)=>{
    const row=rows[i];
    if(k&&!row.crosses)return;
    const line=smooth(axisOf(c)),source=points(c);
    for(const m of [0,1]){
      const [r,at]=tightest(line,source,!!m);
      if(r<row.bends[m][0])row.bends[m]=[r,at];
    }
    const length=line.slice(1).reduce((s,p,j)=>s+size(sub(p,line[j])),0);
    row.min=Math.min(row.min,length);row.max=Math.max(row.max,length);
  });
}
// 5 diameters where the cable moves, 3 where it is fixed. Half a millimetre covers the sampling.
const problems=[];
for(const r of rows){
  for(const m of [0,1]){
    const [radius,at]=r.bends[m],need=(m?5:3)*r.d;
    if(radius<need-.5)problems.push([radius/need,`${r.name}, partie ${m?'mobile':'fixe'} : rayon ${radius.toFixed(1)} mm au lieu de ${need.toFixed(1)}, vers X ${Math.round(at[0])}, Y ${Math.round(at[1])}, Z ${Math.round(at[2])}`]);
  }
  if(r.max-r.min>10)problems.push([2,`${r.name} : ${Math.round(r.max-r.min)} mm de longueur à absorber pendant le mouvement`]);
}
problems.sort((a,b)=>a[0]-b[0]);
console.log(`${rows.length} câbles, dont ${rows.filter(r=>r.crosses).length} traversent une articulation. ${steps+1} poses.`);
console.log(problems.length?problems.map(p=>p[1]).join('\n'):'Rayons de pliage et longueurs OK');
process.exitCode=problems.length?1:0;
