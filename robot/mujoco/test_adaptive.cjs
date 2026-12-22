const assert=require('node:assert/strict');
const path=require('node:path');
const {readFile}=require('node:fs/promises');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');

(async()=>{
  const url=process.argv[2]||pathToFileURL(path.resolve(__dirname,'../nano-adaptive.html')).href;
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('requestfailed',r=>errors.push(r.url()));
    await page.goto(url);
    for(const width of [1280,375]){
      await page.setViewportSize({width,height:900});
      await page.selectOption('#category','all');
      assert.equal(await page.locator('#cases tr').count(),36);
      assert.equal(await page.locator('#cases button').count(),33);
      assert.match(await page.innerText('#caption'),/10 → 22 sur 33/);
      if(!await page.isVisible('#variants'))await page.click('#checks summary');
      assert.equal(await page.locator('#variants tr').count(),30);
      const options=await page.locator('#scenario option').evaluateAll(nodes=>nodes.map(o=>o.value));
      for(const value of options){
        await page.selectOption('#scenario',value);
        assert.equal(await page.locator('#cases [aria-current] button').getAttribute('data-id'),value);
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        await page.focus('#seek');
        await page.keyboard.press('End');
        assert.equal(await page.inputValue('#seek'),await page.getAttribute('#seek','max'));
        for(const view of ['before','after'])assert(await page.locator('#'+view+' polygon').count()>=3);
      }
      await page.selectOption('#category','cloth');
      assert.equal(await page.locator('#cases tr').count(),12);
      await page.click('#cases [data-id="15"]');
      assert.match(await page.innerText('#verdict'),/réussi/);
      await page.click('#links [data-id="16"]');
      assert.match(await page.innerText('#reason'),/V02/);
      await page.click('#links [data-id="1"]');
      await page.click('#play');
      await page.waitForFunction(()=>+document.getElementById('seek').value>0);
      await page.click('#play');
      const [download]=await Promise.all([page.waitForEvent('download'),page.click('#csv')]);
      const rows=(await readFile(await download.path(),'utf8')).trim().split('\n');
      assert.equal(rows.length,39);
      assert(rows.every(line=>line.split(';').length===13));
    }
    assert.deepEqual(errors,[]);
    console.log('Adaptive OK: 36 paired trials, 33 replays, 30 additional cases, mobile and desktop, playback and CSV');
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
