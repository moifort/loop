// Run with Node and playwright-core, using the locally installed Chrome.
const {chromium} = require('playwright-core');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

function study(){
  const rows = buildSizingCases();
  const arm = {kg:.1047, lateral:13.598-35, length:32.671};
  const fixed = {kg:.1133, lateral:50.503-35, length:0};
  const model = sizingModel(.5,'standard',405);
  model.ballast=8;
  const heavy = {...model};
  for(const key of ['s2','s3','j2','j3','upper','elbow','fore','wrist','grip'])heavy[key]*=1.1;

  // Deliberately keep the original A01 and S3 masses. Use their unchanged
  // moments, then superpose the prototype parts around the shoulder.
  function extra(p, r, ratio){
    let mass=r.m, mx=r.x*mass, my=r.y*mass, mz=r.z*mass;
    const c=cos(p.tilt), s=sin(p.tilt), ct=cos(p.twist||0), st=sin(p.twist||0);
    for(const part of [arm,fixed]){
      const [x,z]=at(closed.shoulder,p.a,part.length);
      const y=part.lateral, m=part.kg*ratio;
      const side=(x-mid)*st+y*ct;
      mx+=m*(mid+(x-mid)*ct-y*st);
      my+=m*(c*side-s*(z-axis));
      mz+=m*(axis+s*side+c*(z-axis));
      mass+=m;
    }
    return {m:mass,x:mx/mass,y:my/mass,z:mz/mass};
  }
  // First moments and total mass are affine in the added mass fraction.
  // At a given reserve and deceleration the four edge inequalities are linear.
  let fraction=1, ballast=0, limiting;
  const metrics=[[Infinity,Infinity,Infinity],[Infinity,Infinity,Infinity]];
  for(const [label,id,poses] of rows){
    for(const [ms,p] of poses){
      const t=ms/duration(id);
      const n=statics(p,id,t,.5,model), h=statics(p,id,t,.5,heavy);
      const n1=extra(p,n,1), h1=extra(p,h,1.1);
      const cases=[[n,n1,0,0],[h,h1,0,20],[h,h1,braking,10]];
      cases.forEach(([base,full,acc,goal],i)=>{
        for(const [half,axis] of [[wx,'x'],[wy,'y']]){
          for(const sign of [-1,1]){
            const margin=r=>half-sign*r[axis]-acc*r.z;
            metrics[0][i]=Math.min(metrics[0][i],margin(base));
            metrics[1][i]=Math.min(metrics[1][i],margin(full));
            if(!goal)continue;
            const a=(margin(base)-goal)*base.m, b=(margin(full)-goal)*full.m;
            if(a<0) throw new Error('Reference below target');
            if(b<0 && a/(a-b)<fraction){
              fraction=a/(a-b);
              limiting={label,ms,axis,sign};
            }
            ballast=Math.max(ballast,-b/(half-goal-acc*ballastHeight));
          }
        }
      });
    }
  }
  const maxAddedGrams=fraction*1000*(arm.kg+fixed.kg);
  const angles=rows.flatMap(([, ,poses])=>poses.map(([,p])=>p.a));
  return {count:angles.length, range:[Math.min(...angles),Math.max(...angles)],metrics,maxAddedGrams,limiting,ballast};
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    const html=fs.readFileSync(path.join(__dirname,'../nano-s.html'),'utf8');
    const marker='const observer=new ResizeObserver(()=>present(time));';
    assert(html.includes(marker));
    await page.setContent(html.replace(marker,'window.studyJ3='+study.toString()+';'+marker));
    const result=await page.evaluate(()=>window.studyJ3());
    assert.equal(result.count,11227);
    assert.deepEqual(result.metrics[0].map(v=>v.toFixed(1)),['30.5','25.8','12.0']);
    console.log(JSON.stringify(result,null,2));
  } finally {await browser.close()}
})();
