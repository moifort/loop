// Exercise the shared viewer, RGB-D snapshots, blocked motions and offline report.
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
    page.setDefaultTimeout(15000);
    const click=sel=>page.locator(sel).click();
    const text=sel=>page.locator(sel).innerText();
    await page.goto(pathToFileURL(path.resolve(__dirname,'../nano-ai-vision.html')).href);
    await page.waitForSelector('#fallback',{state:'hidden'});
    const frame=page.frameLocator('#robot');
    await frame.locator('#tracking:not([hidden])').waitFor();
    assert.equal(await page.locator('#pick option').count(),128);
    assert.match(await text('#metrics'),/125 \/ 128/);
    assert.match(await text('#metrics'),/84 \/ 128/);
    assert.equal(await text('#play'),'Lire');
    await click('#front');
    assert.match(await text('#verdict'),/refusé/);
    assert(await page.locator('#play').isDisabled());
    assert(await page.locator('#seek').isDisabled());
    await click('#raised');
    assert.equal(await page.inputValue('#pick'),'0');
    await click('#play');
    await page.waitForFunction(()=>+document.getElementById('seek').value>0);
    await page.locator('#seek').press('End');
    assert(parseFloat((await text('#distance')).replace(',','.'))<5);
    assert.equal(await text('#play'),'Rejouer');
    await click('#detail');
    await click('#rejected');
    assert.match(await text('#reason'),/zone apprise/);
    await click('#next');
    await click('#prev');
    assert(await page.locator('#play').isDisabled());
    await page.selectOption('#pick','0');
    for(const channel of ['rgb','depth']){
      await click('[data-photo="'+channel+'"]');
      await page.waitForFunction(()=>document.querySelector('#zoom').naturalWidth===320);
      assert(await page.locator('dialog').isVisible());
      await click('#close');
    }
    const [download]=await Promise.all([page.waitForEvent('download'),click('#csv')]);
    assert.equal((await fs.readFile(await download.path(),'utf8')).split('\r\n').length,257);
    await click('summary');
    for(const width of [320,390,690,710,840,960,1420]){
      await page.setViewportSize({width,height:820});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow at '+width);
      assert(await frame.locator('#model').isVisible());
    }
    for(const target of ['nano-ai.html','nano-ai-drive.html']){
      await click('.exercises a[href="'+target+'"]');
      await page.waitForLoadState('load');
      assert(await page.locator('.exercises a[href="nano-ai-vision.html"]').isVisible());
      await click('.exercises a[href="nano-ai-vision.html"]');
      await page.waitForSelector('#fallback',{state:'hidden'});
    }
    assert.deepEqual(errors,[]);
    console.log('RGB-D views, rejected targets, replay, CSV and cross-navigation OK');
  }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
