const assert=require('node:assert/strict');
const path=require('node:path');
const {readFile}=require('node:fs/promises');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');

(async()=>{
  const url=process.argv[2]||pathToFileURL(path.resolve(__dirname,'../nano-motion.html')).href;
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
      assert.match(await page.innerText('#summary'),/2 mm · 2 sur 33/);
      const options=await page.locator('#scenario option').evaluateAll(nodes=>nodes.map(o=>o.value));
      for(const value of options){
        await page.selectOption('#scenario',value);
        for(const button of await page.locator('#offset button').all()){
          await button.click();
          assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth &&
            !document.querySelector('main').innerHTML.match(/NaN|undefined|Infinity/) &&
            document.querySelectorAll('#hand polygon').length>=3 &&
            document.querySelectorAll('#axes tr').length===6));
        }
      }
      await page.click('[data-id="12"]');
      await page.click('#offset button:first-child');
      assert.match(await page.innerText('#verdict'),/Contact/);
      await page.click('#offset button:nth-child(2)');
      assert.match(await page.innerText('#verdict'),/réussi/);
      for(let a=0;a<6;a++){
        await page.click('[data-axis="'+a+'"]');
        assert.match(await page.innerText('#value'),new RegExp('J'+(a+1)));
      }
      await page.click('#play');
      await page.waitForFunction(()=>+document.getElementById('seek').value>1);
      await page.click('#play');
      await page.selectOption('#category','glass');
      assert.equal(await page.locator('#cases tr').count(),12);
      const [download]=await Promise.all([page.waitForEvent('download'),page.click('#csv')]);
      const trace=(await readFile(await download.path(),'utf8')).split('\n');
      assert.equal(trace.length,2+Number(await page.getAttribute('#seek','max')));
      assert(trace.every(line=>line.split(';').length===20));
    }
    assert.deepEqual(errors,[]);
    console.log('Motion OK: 36 cases, 99 replays, six axes, CSV, desktop and mobile');
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
