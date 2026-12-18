// Browser counterpart of drive.py. SI units, wheel order FL, FR, RL, RR.
function simulateDrive({start,goal,floor},mode='after'){
  const {mass,iz,inertia,dt,limit,stall,speed,command,steps,timeout,hold}=driveData;
  const [mu,stiffness]=driveData.floors[floor],weights=driveData[mode];
  const R=.048,L=.352,rad=Math.PI/180,cap=mu*mass*9.81/4/Math.SQRT2;
  const clamp=(v,n)=>Math.max(-n,Math.min(v,n));
  let [x,y,a]=start,vx=0,vy=0,w=0,still=0,k=0;
  let gap=Infinity,rpm=0,torque=0,slip=0,reason='',ok=false;
  const rot=[0,0,0,0],omega=rot.slice(),force=rot.slice(),acc=rot.slice(),frames=[];
  function error(){
    const dx=goal[0]-x,dy=goal[1]-y,d=goal[2]-a;
    return [Math.hypot(dx,dy),Math.abs(Math.atan2(Math.sin(d),Math.cos(d)))];
  }
  function clearance(){
    const c=Math.abs(Math.cos(a)),s=Math.abs(Math.sin(a));
    return Math.min(2.5-Math.abs(x)-.325*c-.135*s,2.5-Math.abs(y)-.135*c-.325*s);
  }
  function predict(){
    const c=Math.cos(a),s=Math.sin(a),dx=goal[0]-x,dy=goal[1]-y,d=goal[2]-a;
    let input=[c*dx+s*dy,c*dy-s*dx,L*Math.atan2(Math.sin(d),Math.cos(d))];
    const len=Math.hypot(...input,.15);
    input=input.map(v=>v/len);
    for(const layer of weights){
      input=layer.map(row=>{
        let v=0;
        for(let i=0;i<row.length;i++)v+=row[i]*input[i];
        return layer===weights.at(-1)?v:Math.tanh(v);
      });
    }
    const scale=Math.max(1,...input.map(Math.abs));
    return input.map(v=>command*v/scale);
  }
  function record(){
    const [distance,yaw]=error();
    frames.push({time:k*dt,x,y,a,spin:rot.slice(),rpm:omega.map(v=>v*30/Math.PI),error:distance,yaw});
  }
  gap=clearance();
  record();
  while(k*dt<timeout&&!reason&&!ok){
    const target=predict();
    for(let n=0;n<steps;n++){
      const c=Math.cos(a),s=Math.sin(a),u=c*vx+s*vy,v=c*vy-s*vx;
      let fx=0,fy=0,moment=0;
      for(let i=0;i<4;i++){
        const side=i===0||i===3?-1:1,lever=i%2?L:-L;
        const diff=R*omega[i]-(u+side*v+lever*w);
        force[i]=clamp(.5*stiffness*diff,cap);
        const ratio=omega[i]/speed;
        const t=Math.max(-Math.max(0,stall*(1+ratio)),Math.min(Math.max(0,stall*(1-ratio)),clamp(.12*(target[i]-omega[i]),limit)));
        fx+=force[i];fy+=side*force[i];moment+=lever*force[i];
        acc[i]=(t-R*force[i])/inertia;
        torque=Math.max(torque,Math.abs(t));
        slip=Math.max(slip,Math.abs(diff)/Math.SQRT2);
      }
      // Semi-implicit Euler, as in the seven-coordinate MuJoCo model.
      vx+=dt*(c*fx-s*fy-2*vx)/mass;
      vy+=dt*(s*fx+c*fy-2*vy)/mass;
      w+=dt*(moment-.08*w)/iz;
      x+=dt*vx;y+=dt*vy;a+=dt*w;
      for(let i=0;i<4;i++){
        omega[i]+=dt*acc[i];rot[i]+=dt*omega[i];
        rpm=Math.max(rpm,Math.abs(omega[i])*30/Math.PI);
      }
      k++;
      gap=Math.min(gap,clearance());
      if(gap<=0||rpm>45){reason=gap<=0?'wall':'speed';break}
      const [distance,heading]=error();
      still=distance<=.05&&heading<=3*rad&&Math.hypot(vx,vy)<=.01&&Math.abs(w)<=2*rad?still+1:0;
    }
    ok=still>=Math.round(hold/dt)&&!reason;
    record();
  }
  if(!ok&&!reason)reason='time';
  const [distance,yaw]=error();
  return {ok,reason,time:k*dt,error:distance,yaw,gap,rpm,torque,slip,frames};
}
