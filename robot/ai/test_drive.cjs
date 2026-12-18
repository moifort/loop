// Check all local rollouts against the MuJoCo report, then exercise the offline page.
const {chromium}=require('playwright-core');
const path=require('node:path');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {pathToFileURL}=require('node:url');
const vm=require('node:vm');
const source=file=>fs.readFileSync(path.join(__dirname,file),'utf8');
const {driveData,simulateDrive}=vm.runInThisContext('(()=>{'+source('drive-data.js')+'\n'+source('drive.js')+'\nreturn {driveData,simulateDrive}})()');
for(const c of driveData.cases){
  for(const key of ['before','after']){
    const run=simulateDrive(c,key),ref=c[key];
    assert.equal(run.ok,ref.ok);
    assert.equal(run.reason,ref.reason);
    for(const k of ['time','error','yaw','gap','slip','torque','rpm']){
      assert(Math.abs(run[k]-ref[k])<1e-7,k+' differs from MuJoCo');
    }
    assert(run.torque<=driveData.limit&&run.rpm<=45);
  }
}
console.log('96 browser rollouts match the MuJoCo report');
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage({viewport:{width:1250,height:940}});
    const errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    page.on('requestfailed',req=>errors.push(req.url()));
    page.setDefaultTimeout(10000);
    await page.goto(pathToFileURL(path.resolve(__dirname,'../nano-ai.html')).href);
    await page.locator('.exercises a[href="nano-ai-drive.html"]').click();
    await page.waitForSelector('#backup',{state:'hidden'});
    const frame=page.frameLocator('#robot');
    await frame.locator('#model').waitFor();
    const text=sel=>page.locator(sel).innerText();
    const click=sel=>page.locator(sel).click();
    const input=sel=>page.inputValue(sel);
    assert.equal(await input('#seek'),'0');
    assert.match(await text('#metrics'),/48 \/ 48/);
    await click('#play');
    await page.waitForFunction(()=>+document.getElementById('seek').value>0);
    await click('#play');
    assert.equal(await text('#play'),'Lire');
    await page.locator('#seek').press('End');
    assert.equal(await text('#play'),'Rejouer');
    await click('#before');
    assert.match(await text('#verdict'),/Échoué/);
    await click('#after');
    assert.match(await text('#verdict'),/Réussi/);
    await click('#next');
    assert.equal(await input('#pick'),'side');
    const slip=await text('#slip');
    await page.selectOption('#floor',{index:2});
    assert.notEqual(await text('#slip'),slip);
    await click('#reset');
    assert.equal(await input('#pick'),'side');
    await click('#next');
    assert.equal(await input('#pick'),'turn');
    await page.locator('#seek').press('End');
    assert.match(await text('#verdict'),/Réussi/);
    await click('#detail');
    await click('#start');
    await click('#room');
    await page.locator('#room').press('ArrowRight');
    assert.match(await text('#coords'),/0,05/);
    await click('#goal');
    await page.locator('#angle').press('Home');
    assert.equal(await text('#degrees'),'-180°');
    await page.selectOption('#pick','47');
    await click('#next');
    assert.equal(await input('#pick'),'demo');
    for(const [button,count] of [['#csv',97],['#save',null]]){
      const [download]=await Promise.all([page.waitForEvent('download'),click(button)]);
      const rows=fs.readFileSync(await download.path(),'utf8').split('\r\n');
      assert(count?rows.length===count:rows.length>50);
    }
    await page.locator('summary').click();
    for(const width of [320,390,730,768,960,1420]){
      await page.setViewportSize({width,height:820});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow at '+width);
      assert(await frame.locator('#model').isVisible());
    }
    assert.deepEqual(errors,[]);
    console.log('Navigation, wheel controls, custom targets, CSV and screen sizes OK');
  }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
