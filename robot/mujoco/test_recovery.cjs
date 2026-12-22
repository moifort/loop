const assert=require('node:assert/strict');
const path=require('node:path');
const {readFile}=require('node:fs/promises');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');

(async()=>{
  const url=process.argv[2]||pathToFileURL(path.resolve(__dirname,'../nano-recovery.html')).href;
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('requestfailed',r=>errors.push(r.url()));
    await page.goto(url);
    for(const width of [1280,375]){
      await page.setViewportSize({width,height:900});
      await page.selectOption('#category','-1');
      assert.equal(await page.locator('#cases tr').count(),56);
      assert.equal(await page.locator('#cases button').count(),37);
      assert.match(await page.innerText('#caption'),/25 transports/);
      const options=await page.locator('#scenario option').evaluateAll(nodes=>nodes.map(o=>o.value));
      for(const value of options){
        await page.selectOption('#scenario',value);
        assert.equal(await page.locator('#cases [aria-current] button').getAttribute('data-index'),value);
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        await page.focus('#seek');
        await page.keyboard.press('End');
        assert.equal(await page.inputValue('#seek'),await page.getAttribute('#seek','max'));
        assert(await page.locator('#view polygon').count()>=3);
      }
      await page.selectOption('#category','4');
      assert.equal(await page.locator('#cases tr').count(),11);
      await page.locator('#cases button').filter({hasText:'+10 mm'}).click();
      assert.match(await page.innerText('#verdict'),/récupéré/);
      await page.click('#steps button:text("Appui")');
      assert.match(await page.innerText('#readouts'),/Stable/);
      await page.click('#play');
      await page.waitForFunction(()=>document.querySelector('#phase').innerText.includes('Ouverture'));
      await page.click('#play');
      const [download]=await Promise.all([page.waitForEvent('download'),page.click('#csv')]);
      const rows=(await readFile(await download.path(),'utf8')).trim().split('\n');
      assert.equal(rows.length,Number(await page.getAttribute('#seek','max'))+2);
      assert(rows.every(line=>line.split(';').length===14));
    }
    assert.deepEqual(errors,[]);
    console.log('Recovery OK: 56 trials, 37 replays, mobile and desktop, playback and CSV');
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
