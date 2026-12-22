const assert=require('node:assert/strict');
const path=require('node:path');
const {readFile}=require('node:fs/promises');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');

(async()=>{
  const url=process.argv[2]||pathToFileURL(path.resolve(__dirname,'../nano-profiles.html')).href;
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('requestfailed',r=>errors.push(r.url()));
    await page.goto(url);
    for(const width of [1280,375]){
      await page.setViewportSize({width,height:900});
      assert.equal(await page.locator('#scenario option').count(),33);
      assert.equal(await page.locator('#cross tr').count(),6);
      assert.equal(await page.locator('#scores tr').count(),5);
      await page.click('[data-id="4"]');
      await page.selectOption('#profile','4');
      await page.check('#staged');
      assert.match(await page.innerText('#verdict'),/validé/);
      assert.match(await page.innerText('#axes'),/0,936/);
      await page.uncheck('#staged');
      assert.match(await page.innerText('#verdict'),/Limite moteur/);
      await page.check('#staged');
      await page.click('#poses [data-profile="1"][data-error="2"]');
      assert.equal(await page.inputValue('#error'),'2');
      assert.equal(await page.inputValue('#profile'),'1');
      await page.click('[data-id="8"]');
      assert(await page.isDisabled('#staged'));
      assert(!await page.isChecked('#staged'));
      const count=await page.evaluate(()=>{
        let n=0;
        for(const o of select.options){
          choose(+o.value);
          for(const checked of staged.disabled?[false]:[false,true]){
            staged.checked=checked;
            staged.onchange();
            for(const btn of [...document.querySelectorAll('#poses button')].map(b=>b.dataset)){
              shape.value=btn.profile;
              error.value=btn.error;
              render();
              if(document.querySelector('main').innerHTML.match(/NaN|undefined|Infinity/)||
                document.querySelectorAll('#axes tr').length!==6||
                !document.querySelector('#chart polyline')||
                document.documentElement.scrollWidth>innerWidth)throw Error('Invalid view '+n);
              n++;
            }
          }
        }
        return n;
      });
      assert.equal(count,435);
      const [download]=await Promise.all([page.waitForEvent('download'),page.click('#csv')]);
      const rows=(await readFile(await download.path(),'utf8')).split('\n');
      assert.equal(rows.length,481);
      assert.equal(rows.filter(line=>line.startsWith('controle;')&&line.includes(';palm1;vessel;1920;')).length,6);
      assert(rows.every(line=>line.split(';').length===23));
    }
    assert.deepEqual(errors,[]);
    console.log('Profiles OK: 435 views, 480 CSV records, desktop and mobile');
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
