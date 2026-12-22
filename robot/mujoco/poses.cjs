// Extract the exact joint and object trajectories from the offline Nano viewer.
const {chromium}=require('playwright-core');
const fs=require('node:fs');
const path=require('node:path');
function extract(){
  const model=sizingModel(.5,'plan',360);
  model.j1=model.j2=model.j3=.36;
  model.ballast=8;
  const routes=buildSizingCases().filter(([, ,poses])=>poses.length>1);
  for(const entry of recordings){
    const poses=sampleTrajectory(entry.id,entry);
    const target=jointValues(poses.find(([ms])=>ms===duration(entry.id)/2)[1]);
    if(target.some((x,i)=>Math.abs(x-parsePose(entry.key).values[i])>1e-8))throw Error(entry.key);
    routes.push([entry.name,entry.id,poses,entry.route]);
  }
  const cases=routes.map(([label,id,poses,key])=>{
    const samples=poses.map(([ms,p])=>{
      const r=statics(p,id,ms/duration(id),.5,model);
      const az=p.azimuth||0, dx=-(p.depth||0),dy=p.y||0;
      const x=dx*cos(az)+dy*sin(az), y=dy*cos(az)-dx*sin(az);
      // Project the same fingertip as the glass scenario, in the unrotated base axes.
      const tip=id===2?paneTip(p.tool):null;
      const glass=tip?{tip:[x+p.wrist[0]+tip[0],y+tip[1],p.wrist[1]+tip[2]],plane:-pane.x}:undefined;
      return {ms,az,glass,base:[x,y],angles:[p.tilt,p.twist||0,p.a+180,p.b-p.a,p.tool-p.b,p.roll||0,p.jaw||0],
        held:r.payload>0,point:r.loadPoint,gravity:r.torques};
    });
    const first=samples[0];
    if(id===4){
      for(const [i,s] of samples.entries()){
        if(s.az!==first.az||s.base.some((v,j)=>v!==first.base[j]))throw Error('Washer chassis moved');
        if(s.held!==(s.ms>=laundry.grasp&&s.ms<laundry.drop))throw Error('Incorrect towel payload timing');
        if(!s.held)continue;
        const p=poses[i][1], [x,y,z]=p.transfer.items[0];
        // The finger centre is 0.35 mm off the fold centre with the jaw closed.
        const tip=marker(p,p,laundry.grip+153);
        if(Math.hypot(tip[0]-p.depth-x,tip[1]+p.y-y,tip[2]-z)>.351)
          throw Error('Towel detached from the gripper at '+s.ms);
      }
    }
    if(id===6){
      for(const [ms,p] of poses){
        const mug=placeState(mugJob,ms/mugJob.duration);
        const held=ms>=mugJob.close[1]&&ms<mugJob.open[0];
        const tip=marker(p,p,225);
        if(mug.held!==held||p.azimuth!==-90||p.twist!==90||p.tool!==-90)
          throw Error('Incorrect side grasp at '+ms);
        if(held&&Math.hypot(tip[0]-p.depth+mugJob.gripOffset-mug.x,tip[1]+p.y-mug.y,tip[2]-mug.cupZ)>1e-6)
          throw Error('Mug detached from gripper at '+ms);
        if(ms<=mugJob.travel[0]?mug.y!==1200:ms>=mugJob.travel[1]?mug.y!==-1200:mug.cupZ!==995)
          throw Error('Base moved during pickup or placement at '+ms);
      }
    }
    if(id===3){
      const [start,end]=rackJob.travel;
      const sweep=samples.filter(s=>s.ms>=start&&s.ms<=end);
      for(const s of samples){
        if(s.az!==first.az||s.base.some((v,i)=>v!==first.base[i]))throw Error('Dishwasher chassis moved');
      }
      for(const s of sweep){
        if(!s.held||s.angles.some((a,i)=>i!==1&&Math.abs(a-sweep[0].angles[i])>1e-8))
          throw Error('Only J2 may move while turning with the mug');
      }
    }
    const variant=id===0?Math.sign(samples.at(-1).angles[0]):first.angles[1];
    return {label,id,variant:key||variant,samples};
  });
  return {model,cases,axis,c2,mid,shoulder:closed.shoulder,upperLength,foreLength,wx,wy,wheelR};
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    const marker='const observer=new ResizeObserver(()=>present(time));';
    const html=fs.readFileSync(path.join(__dirname,'../nano-s.html'),'utf8')
      .replace('return {x,y,z,m,payload,margin,torques:', 'return {loadPoint,x,y,z,m,payload,margin,torques:')
      .replace(marker,'window.extract='+extract.toString()+';'+marker);
    await page.setContent(html);
    const data=await page.evaluate(()=>window.extract());
    fs.writeFileSync(process.argv[2],JSON.stringify(data));
  } finally {await browser.close()}
})();
