// Test the offline contact viewer, both controllers and all eight cases.
const {chromium}=require('playwright-core');
const path=require('node:path');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const {pathToFileURL}=require('node:url');
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage({viewport:{width:1250,height:940}});
    const errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    page.on('requestfailed',req=>errors.push(req.url()));
    page.setDefaultTimeout(12000);
    await page.goto(pathToFileURL(path.resolve(__dirname,'../nano-ai.html')).href);
    const click=sel=>page.locator(sel).click();
    const text=sel=>page.locator(sel).innerText();
    await click('.exercises a[href="nano-ai-rollers.html"]');
    await page.waitForSelector('#fallback',{state:'hidden'});
    const frame=page.frameLocator('#robot');
    await frame.locator('#model').waitFor();
    assert.equal(await page.inputValue('#seek'),'0');
    assert.equal(await page.inputValue('#pick'),'low');
    assert.equal(await text('#verdict'),'Essai réussi');
    assert.equal(await page.locator('#tests tbody tr').count(),8);
    assert.doesNotMatch(await text('#sensitivity'),/non confirmé/);
    await page.selectOption('#resolution','fine');
    assert.equal(await text('#verdict'),'Essai réussi');
    await page.selectOption('#resolution','base');
    await click('#before');
    assert.match(await text('#verdict'),/Vitesse/);
    await click('#after');
    await click('#peak');
    assert(+await page.inputValue('#seek')>0);
    for(let i=0;i<4;i++){
      await page.locator('#measure tbody button').nth(i).click();
      assert.equal(await page.inputValue('#view'),String(i));
      await page.locator('#seek').press('End');
      assert.equal(await text('#play'),'Rejouer');
    }
    await page.selectOption('#view','-1');
    await click('#next');
    assert.equal(await page.inputValue('#pick'),'high');
    assert.match(await text('#verdict'),/hors cible/);
    await click('#play');
    await page.waitForFunction(()=>+document.getElementById('seek').value>0);
    await click('#play');
    for(let i=0;i<8;i++){
      await page.locator('#tests button').nth(i).click();
      await page.locator('#seek').press('End');
      assert(!/NaN|undefined/.test(await text('#measure')));
    }
    await page.selectOption('#pick','brake');
    await page.locator('#seek').press('End');
    assert.match(await text('#reason'),/16,2 mm/);
    const [download]=await Promise.all([page.waitForEvent('download'),click('#csv')]);
    const rows=(await fs.readFile(await download.path(),'utf8')).split('\r\n');
    assert(rows.length>6000&&rows.every(row=>row.split(';').length===68));
    await page.locator('summary').click();
    for(const width of [320,390,730,768,960,1420]){
      await page.setViewportSize({width,height:820});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow at '+width);
      assert(await frame.locator('#model').isVisible());
    }
    assert.deepEqual(errors,[]);
    console.log('02.1: eight tests, roller views, replay, CSV and screen sizes OK');
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
