const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {readFile}=require('node:fs/promises');
const {chromium}=require('playwright-core');

(async()=>{
  const url=process.argv[2]||pathToFileURL(path.resolve(__dirname,'../nano-special.html')).href;
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('requestfailed',req=>errors.push(req.url()));
    await page.goto(url+'#linge');
    assert.equal(await page.inputValue('#scenario'),'sock');
    for(const width of [1280,375]){
      await page.setViewportSize({width,height:900});
      for(const [group,first,count] of [['handle','espresso',1],['glass','clear',3],['cloth','sock',3]]){
        await page.click('[data-group='+group+']');
        await page.waitForSelector('[data-group='+group+'][aria-pressed=true]');
        assert.equal(await page.inputValue('#scenario'),first);
        assert.equal(await page.locator('#cases button').count(),6);
        assert.equal(await page.locator('#extra tr').count(),6);
        assert.equal(await page.getByText('Transport réussi',{exact:true}).and(page.locator('#cases td')).count(),count);
        await page.click('#sweep summary');
        assert(await page.isVisible('#extra'));
        for(const entry of await page.locator('#cases button').all()){
          const id=await entry.getAttribute('data-id');
          await entry.click();
          assert.equal(await page.inputValue('#scenario'),id);
          assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
          if(['tight','wide','flat'].includes(id)){
            assert(!await page.isVisible('#trial'));
            assert(!await page.isVisible('#csv'));
            continue;
          }
          await page.locator('#shot').evaluate(img=>img.decode());
          assert.equal(await page.locator('#shot').evaluate(img=>img.naturalWidth),128);
          assert(await page.locator('#view polygon').count()>=3);
          assert.equal(await page.locator('#chart polyline').count(),3);
          await page.focus('#seek');
          await page.keyboard.press('End');
          assert.equal(await page.inputValue('#seek'),await page.getAttribute('#seek','max'));
        }
        await page.selectOption('#scenario',first);
        await page.click('#play');
        await page.waitForFunction(()=>+document.getElementById('seek').value>0);
        await page.click('#play');
        const [file]=await Promise.all([page.waitForEvent('download'),page.click('#csv')]);
        const rows=(await readFile(await file.path(),'utf8')).trim().split('\n');
        assert.equal(rows.length,group==='glass'?12:28);
        assert(rows.every(line=>line.split(';').length===14));
      }
    }
    assert.deepEqual(errors,[]);
    console.log('Special grips OK: 18 cases, 18 sensitivity rows, 2 widths, playback, CSV.');
  }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
