// Exercise the bench page offline, on a phone and on a desktop.
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try{
    for(const width of [390,1250]){
      const page=await browser.newPage({viewport:{width,height:900}}),errors=[];
      page.on('pageerror',e=>errors.push(e.message));
      page.on('requestfailed',r=>errors.push(r.url()));
      const url=pathToFileURL(path.join(__dirname,'../nano-banc.html')).href;
      await page.goto(url);
      const cell=(row,col)=>page.locator(`#compare tbody tr:nth-child(${row}) td:nth-child(${col})`).innerText();
      const settled=text=>page.waitForFunction(t=>document.querySelector('#verdict').textContent.includes(t),text);
      await settled('Tient ses réserves');
      assert.equal(await cell(1,2),'21,6 kg');assert.equal(await cell(2,3),'25,7 mm');assert.equal(await cell(4,3),'9,6 kg');assert.equal(await cell(5,3),'95 %');
      await page.getByRole('button',{name:'Lest −2 kg'}).click();
      await settled('trop juste');
      assert.equal(await cell(3,3),'6,6 mm');assert.match(page.url(),/#lest=8\.8$/);
      await page.getByRole('button',{name:'Charge 1 kg'}).click();
      await settled('J5 trop faible');
      await page.locator('#s-load').fill('0');
      await settled('Tient ses réserves');
      await page.getByRole('button',{name:'Nano actuel'}).click();
      await page.click('#random');
      await page.waitForFunction(()=>/robots sur 100/.test(document.querySelector('#doubt').textContent),null,{timeout:60000});
      assert.match(await page.innerText('#doubt'),/^68 robots sur 100/);
      assert.ok(await page.locator('#catalog tbody tr').count()>40);
      assert.equal(await page.locator('#targets tbody tr').count(),13);assert.match(await page.innerText('#healthsum'),/exigences sur 13 tenues/);
      assert.equal(await page.locator('#trend svg').count(),3);assert.ok(await page.locator('#measures tbody tr').count()>10);
      const box=page.locator('#review input');
      await box.first().check();await page.reload();
      assert.ok(await box.first().isChecked());assert.match(await page.innerText('#reviewed'),/^1 points? vérifié/);
      await page.click('#reset');assert.equal(await box.first().isChecked(),false);
      await page.goto('about:blank');await page.goto(url+'#voie=244&lest=6');
      await settled('Tient ses réserves');assert.equal(await cell(1,3),'16,8 kg');
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
      if(process.argv[2])await page.screenshot({path:path.join(process.argv[2],`banc-${width}.png`),fullPage:true});
      assert.deepEqual(errors,[]);
      await page.close();
    }
    console.log('Page du banc OK');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
