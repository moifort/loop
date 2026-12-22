const {chromium}=require('playwright-core');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const assert=require('node:assert/strict');

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('requestfailed',r=>errors.push(r.url()));
    await page.goto(process.argv[2]||pathToFileURL(path.resolve(__dirname,'../nano-a06.html')).href);
    for(const width of [1340,375]){
      await page.setViewportSize({width,height:980});
      await page.locator('#report details').evaluate(el=>el.open=false);
      await page.evaluate(()=>scrollTo(0,0));
      await page.selectOption('#case','1');
      await page.locator('#modes button').last().click();
      assert.equal(await page.locator('#photos img').count(),3);
      await page.evaluate(()=>Promise.all([...document.images].map(img=>img.decode())));
      if(process.env.A06_CAPTURE)await page.screenshot({path:process.env.A06_CAPTURE+width+'.png'});
      const total=await page.evaluate(()=>{
        let n=0;
        function verify(){
          if(document.documentElement.scrollWidth>innerWidth||/undefined|NaN|Infinity/.test(document.querySelector('main').innerText+document.getElementById('curve').innerHTML))throw Error('Invalid view '+n);
        }
        for(const opt of document.querySelectorAll('#case option')){
          opt.selected=true;
          document.getElementById('case').dispatchEvent(new Event('change'));
          const bar=document.getElementById('modes');
          for(const btn of (bar.hidden?[bar.firstElementChild]:bar.children)){
            btn.click(); verify();n++;
          }
        }
        for(const m of document.querySelectorAll('#mass option')){
          m.selected=true;
          for(const c of document.querySelectorAll('#control option')){
            c.selected=true;
            document.getElementById('control').dispatchEvent(new Event('change'));
            verify();n+=document.querySelectorAll('#grid td').length;
          }
        }
        return n;
      });
      assert.equal(total,137);
      assert.match(await page.innerText('#counts'),/26 \/ 27/);
      await page.locator('#report details').evaluate(el=>el.open=true);
      await page.click('[data-index="10"]');
      assert.equal(await page.innerText('#verdict'),'Collision');
      assert.equal(await page.locator('#photos img').count(),0);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
    }
    assert.deepEqual(errors,[]);
    console.log('A06 OK: 137 trials, desktop and mobile');
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
