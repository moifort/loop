// Freeze every pose of the Nano viewer, with its own static results as a cross-check.
// Needs playwright-core and Chrome. Run it again only when the page's scenarios change.
const {chromium}=require('playwright-core');
const fs=require('node:fs');
const path=require('node:path');
const zlib=require('node:zlib');
const crypto=require('node:crypto');

function extract(){
  const kg=.5, model=sizingModel(kg,'plan',300);
  model.ballast=10.8;
  const heavy={...model};
  for(const k of ['s2','s3','j2','j3','upper','elbow','fore','wrist','grip'])heavy[k]*=1.1;
  const all=buildSizingCases();
  for(const r of recordings)all.push([r.name,r.id,sampleTrajectory(r.id,r)]);
  const cases=all.map(([label,id,poses])=>{
    const rows=poses.map(([ms,p])=>{
      const t=ms/duration(id), n=statics(p,id,t,kg,model), h=statics(p,id,t,kg,heavy);
      const az=p.azimuth||0, dx=-(p.depth||0), dy=p.y||0;
      return {ms,nominal:n,heavy:h,row:[ms,dx*cos(az)+dy*sin(az),dy*cos(az)-dx*sin(az),
        p.tilt,p.twist||0,p.a+180,p.b-p.a,p.tool-p.b,n.payload>0?1:0,...n.loadPoint]};
    });
    const stress=[0,1,2,3,4].map(i=>Math.max(...rows.map(r=>r.heavy.torques[i])));
    // compareMargins adds the ballast itself, so give it the results without any.
    const bare={...model,ballast:0}, bareHeavy={...heavy,ballast:0};
    const samples=poses.map(([ms,p])=>({ms,nominal:statics(p,id,ms/duration(id),kg,bare),
      heavy:statics(p,id,ms/duration(id),kg,bareHeavy)}));
    return {label,id,rows:rows.map(r=>r.row),
      check:{stress,margins:compareMargins([{label,samples}],10.8,wx,wy)[0].minima,mass:rows[0].nominal.m}};
  });
  return {model,cases,axis,c2,mid,upperLength,foreLength,wx,wy,wheelR,ballastHeight,braking,loadReach};
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try{
    const page=await browser.newPage();
    const marker='const observer=new ResizeObserver(()=>present(time));';
    const source=fs.readFileSync(path.join(__dirname,'../nano-s.html'),'utf8');
    const html=source
      .replace('return {x,y,z,m,payload,margin,torques:','return {loadPoint,x,y,z,m,payload,margin,torques:')
      .replace(marker,'window.extract='+extract.toString()+';'+marker);
    await page.setContent(html);
    const data=await page.evaluate(()=>window.extract());
    const script=source.slice(source.indexOf('<script>\n'));
    data.source=crypto.createHash('sha256').update(script).digest('hex');
    fs.writeFileSync(path.join(__dirname,'poses.json.gz'),zlib.gzipSync(JSON.stringify(data),{level:9}));
    console.log(data.cases.length,'scénarios,',data.cases.reduce((s,c)=>s+c.rows.length,0),'poses');
  }finally{await browser.close()}
})();
