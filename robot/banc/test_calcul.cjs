// The page's own calculation against the viewer, then against the MuJoCo bench on modified robots.
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const zlib=require('node:zlib');
const {Bench}=require('./calcul.js');
const text=fs.readFileSync(path.join(__dirname,'poses-data.js'),'utf8');
const data=JSON.parse(zlib.gunzipSync(Buffer.from(text.match(/'([^']+)'/)[1],'base64')));
const full=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(__dirname,'poses.json.gz'))));
const base=Bench.settings(data),ref=Bench.evaluate(data,base);
const near=(a,b,tol,note)=>assert(Math.abs(a-b)<=tol,`${note} : ${a} au lieu de ${b}`);
full.cases.forEach(({label,check},i)=>{
  const s=ref.scenarios[i];
  near(s.still,check.margins[1],1e-3,label);near(s.brake,check.margins[2],1e-3,label);
  s.stress.forEach((v,j)=>near(v,check.stress[j],1e-3,label+' J'+(j+1)));
});
// Changed robots: the page and banc.py must agree scenario by scenario.
const variants=[['lest-=2',{ballast:base.ballast-2}],['bras+=60, avant_bras-=40',{upperLength:440,foreLength:300}],
  ['voie=260, empattement=460, charge=1',{track:260,wheelbase:460,load:1}],['s3+=0.3, batterie=4, j1=0.8',{s3:base.s3+.3,battery:4,j1:.8}]];
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'banc-'));
try{
  const csv=path.join(dir,'b.csv');
  execFileSync('uv',['run','--no-project',path.join(__dirname,'banc.py'),...variants.map(([v],i)=>`v${i}: ${v}`),'--csv',csv]);
  const rows=fs.readFileSync(csv,'utf8').trim().split('\n').slice(1).map(l=>l.split(';').map(v=>v.replace(',','.')));
  variants.forEach(([name,change],i)=>{
    const got=Bench.evaluate(data,Bench.resize({...base,...change},data)).scenarios;
    const want=rows.filter(r=>r[0]==='v'+i);
    assert.equal(want.length,got.length);
    got.forEach((s,k)=>[s.still,s.brake,...s.stress].forEach((v,j)=>near(v,+want[k][j+3],2e-3,`${name}, ${s.label}`)));
  });
}finally{fs.rmSync(dir,{recursive:true})}
// The closed-form ballast sits exactly on the edge of the verdict.
assert.deepEqual(Bench.evaluate(data,{...base,ballast:ref.lest+.001}).problems,[]);
assert.notDeepEqual(Bench.evaluate(data,{...base,ballast:ref.lest-.001}).problems,[]);
console.log(full.cases.length,'scénarios et',variants.length,'variantes identiques au simulateur et au banc MuJoCo, OK');
