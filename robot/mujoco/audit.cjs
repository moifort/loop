// Extract motor-driven poses from the same offline viewer used by test.cjs.
// Inject the geometry capture only into the test page, never the published viewer.
const {chromium}=require('playwright-core');
const fs=require('node:fs');
const path=require('node:path');
function audit(visionOnly){
  const model=sizingModel(.5,'plan',360);
  model.j1=model.j2=model.j3=.36;
  model.ballast=8;
  const loads=visionOnly?[500]:[0,250,500,750,1000];
  const rooms={},items={},cases=[];
  function room(id){
    if(id<0)return null;
    const key=id+(id===4&&pickup===compact?'c':id===5&&pickup===sidePick?'s':'');
    if(!rooms[key]){
      const [start,count]=props.room;
      const [first,n]=props.item;
      if(n)items[id]=window.roomPts.slice(first*3,(first+n)*3);
      rooms[key]=window.roomPts.slice(start*3,(start+count+props.nearHalf[1])*3);
      if(props.glazing){
        const [glass,size]=props.glazing;
        rooms.glass=rooms[key].splice((glass-start)*3,size*3);
      }
    }
    return key;
  }
  function measure(label,id,entry){
    if(id<0)selectView('whole');
    else selectTask(id,entry);
    const key=motorKey(),poses=[],runs=[];
    for(const grams of loads){
      model.cup=model.pickup=model.load=grams/1000;
      for(const auto of visionOnly?[true]:[false,true]){
        adapted=auto;
        dynGrams=nearGrams=grams;
        loadDynamics();loadMotorRun();
        const {source,frames}=driveRun;
        const {peaks,worst,factor}=timeline;
        const limit=inspect(sampleTrajectory(id),false)||inspect(frames,true);
        const row={grams,stop:limit?.axis||0,auto,factor,peak:source.peak,limited:source.limited.some(x=>x>0),
          axis:dynNames[worst],ratio:peaks[worst].ratio,margin:Infinity};
        for(let i=0;i<frames.length;i++){
          const ms=i*20,t=ms/duration(id);
          const ref=id<0?cyclePose(ms):taskPose(id,t);
          const p=integratedPose(ref,ms);
          const score=statics(p,id,t,grams/1000,model);
          row.margin=Math.min(row.margin,score.margin);
          if(Math.abs(score.payload-(timeline.frames.find(f=>f.ms===ms).held ? grams/1000:0))>1e-6)throw Error('Payload mismatch');
          // Check every saved frame of the window stroke, mug and laundry transfers.
          if(visionOnly||auto&&grams===500&&(id===2||id===6||id===3||id===4||i%7===0)){
            if(id>=3||tasks[id]?.carry&&!entry){
              time=ms;
              const actual=motorPose(ref);
              if(tasks[id].carry){
                const job=tasks[id].carry,[x,y,z]=actual.cupShift,phase=placeState(job,t);
                p.items=[[phase.x+x,phase.y+y,actual.cupZ+z]];
                p.itemYaw=phase.yaw;
                p.held=phase.held?0:-1;
              }else{
                p.items=actual.transfer.items;
                p.itemYaw=actual.transfer.yaw||0;
                p.held=actual.transfer.held?actual.transfer.index:-1;
              }
            }
            poses.push([ms*factor,p]);
          }
        }
        runs.push(row);
      }
    }
    const angles=sampleTrajectory(id).map(([,p])=>jointValues(p).slice(1,7));
    const ranges=traces.spans.map((_,j)=>[Math.min(...angles.map(a=>a[j])),Math.max(...angles.map(a=>a[j]))]);
    cases.push({key,label,id,ranges,room:room(id),offset:tasks[id]?.offset||[0,0],runs,poses});
  }
  setDynamics(true);
  measure('Pliage et ouverture',-1);
  selectView('tasks');
  for(floor of sides)measure('Canapé · '+floor.tilt+'°',0);
  desk=deskFront;
  for(const id of [1,2,3,6])measure(tasks[id].name,id);
  for(const id of [4,5])for(pickup of [compact,sidePick,extended]){
    measure(tasks[id].name+' · '+(pickup===sidePick?'De côté':pickup===compact?'S retourné':'S déployé'),id);
  }
  for(const entry of recordings)measure(entry.name,entry.id,entry);
  if(new Set(cases.map(c=>c.key)).size!==Object.keys(motorData).length)throw Error('Missing motor route');
  if(!visionOnly)for(const trial of trials){
    const id=trial.key.includes('/desk/')?1:0;
    floor=sides[1];
    const runs=loads.map(grams=>{
      const {margin,torques}=statics(trial.pose,id,0,grams/1000,model);
      const ratios=torques.map((v,i)=>v/traces.capacity[i]);
      const ratio=Math.max(...ratios);
      return {grams,stop:violation(parsePose(trial.key).values)+1,margin,ratio,axis:dynNames[ratios.indexOf(ratio)]};
    });
    cases.push({label:trial.label,key:trial.key,id,room:String(id),offset:tasks[id].offset,runs,poses:[[0,trial.pose]]});
  }
  return {axis,mid,shoulder:closed.shoulder,groups,lidStart,lidEnd,upperStart,points,rooms,items,cases,spans:traces.spans,sweep:traces.sweep};
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try{
    const page=await browser.newPage();
    const marker='const observer=new ResizeObserver(()=>present(time));';
    const html=fs.readFileSync(path.join(__dirname,'../nano-s.html'),'utf8')
      .replace(' vertices.length=0;\n function useMesh',' const points=vertices.filter((v,i)=>i%9<3);vertices.length=0;\n function useMesh')
      // Capture the furniture buffer built by makeProps, not the earlier floor-strip buffer.
      .replace('const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);\n   gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices),gl.STATIC_DRAW);vertices.length=0;','const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);\n   gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices),gl.STATIC_DRAW);window.roomPts=vertices.filter((v,i)=>i%9<3);vertices.length=0;')
      .replace('for(const x of pickup===sidePick?[1250]:[50,1250])','for(const x of [])')
      .replace(marker,'window.audit='+audit.toString()+';'+marker);
    await page.setContent(html);
    const data=await page.evaluate(vision=>window.audit(vision),process.argv.includes('--vision'));
    fs.writeFileSync(process.argv[2],JSON.stringify(data));
  }finally{await browser.close()}
})();
