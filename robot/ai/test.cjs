// Test the offline page, its shared WebGL viewer and the data download.
const {chromium}=require('playwright-core');
const path=require('node:path');
const fs=require('node:fs/promises');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage({viewport:{width:1250,height:940}});
    const errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    page.on('requestfailed',req=>errors.push(req.url()));
    page.setDefaultTimeout(10000);
    await page.goto(pathToFileURL(path.resolve(__dirname,'../nano-ai.html')).href);
    await page.waitForSelector('#fallback',{state:'hidden'});
    const frame=page.frameLocator('#robot');
    await frame.locator('#tracking:not([hidden])').waitFor();
    assert.equal(await page.locator('#pick option').count(),128);
    const text=sel=>page.locator(sel).innerText();
    const click=sel=>page.locator(sel).click();
    assert.equal(await text('#play'),'Lire');
    assert.equal(await page.inputValue('#seek'),'0');
    await click('#prev');
    assert.equal(await page.inputValue('#pick'),'127');
    await click('#next');
    await click('#worst');
    const worst=await page.inputValue('#pick');
    assert.equal(await text('#error'),'1,92 mm');
    await click('#play');
    await page.waitForFunction(()=>+document.getElementById('seek').value>0);
    await click('#play');
    await page.locator('#seek').press('End');
    assert.equal(await text('#play'),'Rejouer');
    assert(parseFloat((await text('#distance')).replace(',','.'))<2);
    await click('#before');
    assert.equal(await page.inputValue('#pick'),worst);
    assert.equal(await page.inputValue('#seek'),'2500');
    assert.match(await text('#verdict'),/Échoué/);
    await click('#after');
    assert.match(await text('#verdict'),/Réussi/);
    await click('#detail');
    assert.equal(await text('#detail'),'Voir Nano entier');
    const [download]=await Promise.all([page.waitForEvent('download'),click('#csv')]);
    assert.equal((await fs.readFile(await download.path(),'utf8')).split('\r\n').length,257);
    await page.locator('summary').click();
    for(const width of [320,390,730,960,1420]){
      await page.setViewportSize({width,height:820});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      assert(await frame.locator('#model').isVisible());
    }
    assert.deepEqual(errors,[]);
    console.log('Offline AI Lab playback, comparison, CSV and viewport checks OK');
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
