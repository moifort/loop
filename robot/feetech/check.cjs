// Run from any directory with Node, playwright-core and Chrome. No server required.
const {chromium} = require('playwright-core');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

function study(){
  const cases=buildSizingCases();
  const axes=['j1','j2','j3','elbow'];
  const ratio=[3,2,2,1,1];
  const rated=66.7*.0980665;
  const capacity=ratio.map((r,i)=>i===4 ? .980665 : rated*r*(r===1?1:.9));
  const angles=p=>[p.tilt,p.twist||0,p.a+180,p.b-p.a,p.tool-p.b,p.roll||0,p.jaw||0];
  const range=angles(closed).map((_,i)=>{
    const v=cases.flatMap(([, ,poses])=>poses.map(([,p])=>angles(p)[i]));
    return [Math.min(...v),Math.max(...v)];
  });
  const max=(rows,key)=>ratio.map((_,i)=>Math.max(...rows.map(r=>r[key][i])));
  function evaluate(grams,extra){
    const kg=grams/1000;
    const model=sizingModel(kg,'plan',360);
    if(extra!==null)for(const key of axes)model[key]=.210+extra/1000;
    const heavy={...model};
    for(const key of ['s2','s3','j2','j3','upper','elbow','fore','wrist','grip'])heavy[key]*=1.1;
    const rows=cases.map(([label,id,poses])=>{
      let prev, last, wheel=0;
      const peak=ratio.map(()=>0), stress=peak.slice(), rpm=peak.slice(), slowdown=peak.slice();
      const samples=poses.map(([ms,p])=>{
        const t=ms/duration(id);
        const n=statics(p,id,t,kg,model), h=statics(p,id,t,kg,heavy);
        const a=angles(p);
        for(let i=0;i<5;i++){
          peak[i]=Math.max(peak[i],n.torques[i]);
          stress[i]=Math.max(stress[i],h.torques[i]);
          if(!prev)continue;
          // Use the higher endpoint torque and the slope of the ST-3200 curve, p. 7.
          const speed=Math.abs(a[i]-prev.a[i])*1000/(ms-last)*ratio[i]/6;
          rpm[i]=Math.max(rpm[i],speed);
          if(i===4)continue;
          const demand=Math.max(h.torques[i],prev.torque[i])/capacity[i]*rated;
          const available=38*(1-demand/(200*.0980665));
          slowdown[i]=Math.max(slowdown[i],speed/available);
        }
        // Differentiate the four Mecanum wheel distances from the viewer.
        // Each trajectory starts at a fixed heading. Never join separate scenes.
        const theta=rad(p.azimuth||0), x=-(p.depth||0), y=p.y||0;
        const forward=x*Math.cos(theta)+y*Math.sin(theta);
        const lateral=y*Math.cos(theta)-x*Math.sin(theta);
        if(prev){
          if(theta!==prev.theta)throw Error('Variable heading requires body-frame integration');
          const mm=Math.abs(forward-prev.forward)+Math.abs(lateral-prev.lateral);
          wheel=Math.max(wheel,mm*60000/(2*Math.PI*wheelR*(ms-last)));
        }
        prev={a,torque:h.torques,theta,forward,lateral};last=ms;
        return {ms,nominal:n,heavy:h};
      });
      return {label,peak,stress,rpm,slowdown,samples,wheel};
    });
    const stability=compareMargins(rows,8,wx,wy);
    const margins=[0,1,2].map(i=>Math.min(...stability.map(r=>r.minima[i])));
    const empty=rows[0].samples[0].nominal.m-kg+8;
    return {grams,extra,empty,margins,peak:max(rows,'peak'),stress:max(rows,'stress'),
      rpm:max(rows,'rpm'),slowdown:max(rows,'slowdown'),
      cases:rows.map(({label,peak,stress,slowdown,wheel},i)=>({label,peak,stress,slowdown:slowdown[0],wheel,margin:stability[i].minima[2]}))};
  }
  const variants=[0,150,300].flatMap(extra=>[0,250,500].map(g=>evaluate(g,extra)));
  const base=evaluate(500,null);
  return {count:cases.reduce((k,row)=>k+row[2].length,0),range,ratio,capacity,variants,
    base:{empty:base.empty,peak:base.peak,margins:base.margins}};
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    const html=fs.readFileSync(path.join(__dirname,'../nano-s.html'),'utf8');
    const marker='const observer=new ResizeObserver(()=>present(time));';
    assert(html.includes(marker));
    await page.setContent(html.replace(marker,'window.studyFeetech='+study.toString()+';'+marker));
    const data=await page.evaluate(()=>window.studyFeetech());
    assert.equal(data.count,12529);
    assert.deepEqual(data.base.margins.map(v=>v.toFixed(1)),['19.8','14.9','3.5']);
    const json=JSON.stringify(data,(_,v)=>typeof v==='number'?+v.toFixed(5):v);
    assert.equal(data.variants.length,9);
    for(const v of data.variants){
      assert.equal(v.cases.length,17);
      assert(Math.abs(v.empty-(17.91+4*v.extra/1000))<1e-6);
      const kitchen=v.cases.find(c=>c.label==='Lave-vaisselle');
      assert.equal(kitchen.wheel,0);
      const mug=v.cases.find(c=>c.label==='Table de côté');
      assert(mug.wheel>42 && mug.wheel<43);
      assert(v.cases.filter(c=>c!==kitchen && c!==mug).every(c=>c.margin>10));
      // The fixed-base reach fails the reserve goals with heavy mounts.
      const overloaded=v.grams===500 && v.extra===300;
      assert(mug.margin>(overloaded?8.8:15));
      assert.equal(v.margins[2]<0,overloaded);
      assert.equal(v.margins[1]<20,overloaded||v.grams===500&&v.extra===150||v.grams===250&&v.extra===300);
      assert(v.stress.every((x,i)=>x>=v.peak[i]-1e-8 && (x>data.capacity[i])===(overloaded && i===0)));
      assert(v.slowdown[0]<1 && v.rpm[0]<38);
      assert(v.cases.every(c=>c.wheel<45));
    }
    const selected=data.variants[5];
    assert.deepEqual(selected.peak.map(x=>x.toFixed(2)),['15.33','6.69','8.44','3.59','0.83']);
    assert(Math.max(...selected.cases.map(c=>c.wheel))>43);
    // The four historical static poses still include the old -179.2° sofa code.
    assert.deepEqual(data.range.slice(0,2),[[-180,180],[-179.2,90]]);
    assert(!json.includes('null'));
    const output=path.join(__dirname,'../nano-feetech.html');
    const pageSource=fs.readFileSync(output,'utf8');
    const tag=/<script id="results" type="application\/json">.*?<\/script>/;
    assert(tag.test(pageSource));
    const updated=pageSource.replace(tag,'<script id="results" type="application/json">'+json+'</script>');
    if(process.argv.includes('--update'))fs.writeFileSync(output,updated);
    else assert(updated===pageSource,'Stale results. Review before running --update.');
    console.log(data.count,'poses ×',data.variants.length,'variants plus the reference, OK');
  } finally {await browser.close()}
})();
