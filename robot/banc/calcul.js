// Static bench for the browser and Node: same poses, masses and reserves as banc.py, without MuJoCo.
(root=>{
const G=9.81/1000, HEAVY=1.1, RESERVE=20, RESERVE_BRAKING=10;
const rad=a=>a*Math.PI/180;
const at=([x,z],angle,length)=>[x+length*Math.cos(rad(angle)),z+length*Math.sin(rad(angle))];

function settings(data){
  const p={...data.model,upperLength:data.upperLength,foreLength:data.foreLength,
    wheelbase:2*data.wx,track:2*data.wy,ballastHeight:data.ballastHeight};
  data.cap.forEach((c,i)=>{p['cap'+i]=c});
  return p;
}
// Printed arm tubes gain mass with their length, as in banc.py.
function resize(p,data){
  return {...p,upper:p.upper*p.upperLength/data.upperLength,fore:p.fore*p.foreLength/data.foreLength};
}
function weights(p){
  const top=['s2','s3','j2','j3','upper','elbow','fore','wrist','grip'].reduce((s,k)=>s+p[k],0);
  const fixed=['chassis','battery','boards','wheels','drive','s1','j1'].reduce((s,k)=>s+p[k],0);
  return {top,fixed};
}

// One pose: joint torques and first moments, with the ballast left out so it can be solved for.
function pose(data,p,[tilt,twist,a,b,tool,held,lx,lz],kg,heavy){
  const {axis,c2,mid}=data, s=Math.sin(rad(tilt)),c=Math.cos(rad(tilt)),st=Math.sin(rad(twist)),ct=Math.cos(rad(twist));
  const shoulder=[0,c2+mid],elbow=at(shoulder,a,p.upperLength),wrist=at(elbow,b,p.foreLength);
  const before=at(at(shoulder,a,data.upperLength),b,data.foreLength);
  let m=0,mx=0,h=0;
  const add=(w,[x,z])=>{m+=w;mx+=w*x;h+=w*(z-axis)};
  const pitch=([x,z])=>G*Math.abs((mx-m*x)*c-(h-m*(z-axis))*s*st);
  // Same joint angles: a longer link carries the payload with the wrist.
  add(held*kg,[lx+wrist[0]-before[0],lz+wrist[1]-before[1]]);
  add(p.grip*heavy,at(wrist,tool,100));
  const j5=pitch(wrist);
  add(p.wrist*heavy,wrist);
  add(p.fore*heavy,[(elbow[0]+wrist[0])/2,(elbow[1]+wrist[1])/2]);
  const j4=pitch(elbow);
  add(p.elbow*heavy,elbow);
  add(p.upper*heavy,[(shoulder[0]+elbow[0])/2,(shoulder[1]+elbow[1])/2]);
  const j3=pitch(shoulder);
  add(p.j3*heavy,shoulder);
  add(p.s3*heavy,data.model.centers[2]);
  const offset=mx-m*mid,side=offset*st,j2=G*Math.abs(offset*s*ct);
  mx+=offset*(ct-1);
  add(p.j2*heavy,[mid,c2]);
  add(p.s2*heavy,data.model.centers[1]);
  const my=c*side-s*h,j1=G*Math.abs(my);
  h=c*h+s*side;
  add(p.j1,[0,axis]);
  add(p.s1,data.model.centers[0]);
  add(p.chassis,[0,75]);
  add(p.battery,[0,69.5]);
  add(p.boards,[0,43]);
  add(p.wheels+p.drive,[0,data.wheelR]);
  return {m,x:Math.abs(mx),y:Math.abs(my),z:axis*m+h,torques:[j1,j2,j3,j4,j5]};
}
function margins(data,p,r){
  const m=r.m+p.ballast;
  const room=Math.min(p.wheelbase/2-r.x/m,p.track/2-r.y/m);
  return [room,room-data.braking*(r.z+p.ballast*p.ballastHeight)/m];
}
// Smallest centred ballast keeping both reserves for this pose. Linear in the ballast on each axis.
function ballastFor(data,p,r){
  let need=0;
  for(const [half,q] of [[p.wheelbase/2,r.x],[p.track/2,r.y]]){
    const still=half-RESERVE,brake=half-RESERVE_BRAKING-data.braking*p.ballastHeight;
    if(still<=0||brake<=0)return Infinity;
    need=Math.max(need,q/still-r.m,(q+data.braking*r.z-(half-RESERVE_BRAKING)*r.m)/brake);
  }
  return need;
}
function reach(data,p,twist,heavy){
  const x=-(data.upperLength+data.foreLength+data.loadReach);
  let best=null;
  for(let i=0;i<=500;i++){
    const r=pose(data,p,[0,twist,-180,-180,-180,1,x,data.c2+data.mid],i/100,heavy),[still,brake]=margins(data,p,r);
    if(still<RESERVE||brake<RESERVE_BRAKING||r.torques.some((t,j)=>t>p['cap'+j]))break;
    best=i/100;
  }
  return best;
}
function evaluate(data,p,heavy=HEAVY){
  const w=weights(p),cap=[0,1,2,3,4].map(i=>p['cap'+i]);
  let lest=0;
  const scenarios=data.cases.map(({label,rows})=>{
    const out={label,still:Infinity,brake:Infinity,stress:[0,0,0,0,0]};
    for(const row of rows){
      const r=pose(data,p,row,p.load,heavy),[still,brake]=margins(data,p,r);
      out.still=Math.min(out.still,still);out.brake=Math.min(out.brake,brake);
      r.torques.forEach((t,i)=>{out.stress[i]=Math.max(out.stress[i],t)});
      lest=Math.max(lest,ballastFor(data,p,r));
    }
    return out;
  });
  const least=key=>scenarios.reduce((a,b)=>b[key]<a[key]?b:a);
  const still=least('still'),brake=least('brake');
  const use=cap.map((c,i)=>Math.max(...scenarios.map(s=>s.stress[i]))/c);
  const problems=[];
  if(still.still<0||brake.brake<0)problems.push('bascule');
  else if(still.still<RESERVE||brake.brake<RESERVE_BRAKING)problems.push('équilibre trop juste');
  use.forEach((u,i)=>{if(u>1)problems.push(`J${i+1} trop faible`)});
  const sides=[reach(data,p,90,heavy),reach(data,p,-90,heavy)];
  return {empty:w.top+w.fixed+p.ballast,still:still.still,brake:brake.brake,worst:brake.label,lest:lest>40?null:lest,
    use,front:reach(data,p,0,heavy),side:sides.includes(null)?null:Math.min(...sides),problems,scenarios};
}
// Repeatable draws: every estimated mass and motor torque moves independently within ± the given share.
function* draws(data,p,count,share){
  let seed=20261224;
  const random=()=>{ // mulberry32
    seed=seed+0x6D2B79F5|0;
    let t=Math.imul(seed^seed>>>15,1|seed);
    t=t+Math.imul(t^t>>>7,61|t)^t;
    return ((t^t>>>14)>>>0)/4294967296;
  };
  const keys=['chassis','battery','wheels','drive','boards','s1','s2','s3','j1','j2','j3','upper','elbow','fore','wrist','grip',
    'cap0','cap1','cap2','cap3','cap4'];
  for(let i=0;i<count;i++){
    const q={...p};
    for(const k of keys)q[k]*=1+share*(2*random()-1);
    yield evaluate(data,q,1); // The draw replaces the fixed 10 % of the verdict.
  }
}
root.Bench={settings,resize,evaluate,draws,RESERVE,RESERVE_BRAKING};
})(typeof module==='undefined'?window:module.exports);
