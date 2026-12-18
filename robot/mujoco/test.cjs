// Exercise all thirteen routes in the actual offline viewer, without a robot.
const {chromium}=require('playwright-core');
const path=require('node:path');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage({viewport:{width:1360,height:940}});
    const errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    page.setDefaultTimeout(5000);
    const url=pathToFileURL(path.resolve(__dirname,'../nano-s.html')).href;
    await page.goto(url+'#mujoco');
    const text=sel=>page.locator(sel).innerText();
    const click=sel=>page.locator(sel).first().click();
    const wheel='#dynRows tr:last-child td:nth-child(3)';
    assert.equal(await text(wheel),'31,5');
    await click('[data-factor="1"]');
    assert.equal(await text(wheel),'78,7');
    assert.match(await text('#dynStatus'),/dépassé/);
    await click('#dynPeak');
    assert.match(await text('#simTime'),/5,6 \/ 28/);
    await click('#dynRows tr:nth-child(3) button');
    const loaded=await text('#dynRows tr:nth-child(3) td:nth-child(2)');
    await page.selectOption('#dynLoad','0');
    assert.notEqual(await text('#dynRows tr:nth-child(3) td:nth-child(2)'),loaded);
    await page.selectOption('#dynLoad','500');
    await click('[data-factor="auto"]');
    await click('#play');
    await page.waitForFunction(()=>+document.getElementById('seek').value>5600);
    await click('#play');
    const report=await page.evaluate(()=>{
      const press=s=>document.querySelector(s).click();
      const routes=[];
      function test(){
        for(const grams of [0,250,500]){
          const load=document.querySelector('#dynLoad');
          load.value=String(grams);load.dispatchEvent(new Event('change'));
          for(const pace of ['1','auto']){
            press('[data-factor="'+pace+'"]');
            press('#dynPeak');
            const result=document.querySelector('#dynRows').innerText;
            if(/NaN|undefined|Infinity/.test(result))throw Error(result);
            if(grams===500)routes.push([pace,document.querySelector('#dynStatus').innerText]);
          }
        }
      }
      press('[data-base="whole"]');test();
      press('[data-base="tasks"]');test();press('#otherSide');test();
      for(let id=1;id<=5;id++){
        press('[data-task="'+id+'"]');
        if(id===1){test();press('#deskFront');test()}
        else if(id>=4){for(const mode of ['#tight','#sidePick','#long']){press(mode);test()}}
        else test();
      }
      return routes;
    });
    assert.equal(report.length,26);
    console.log('Over threshold, original / adapted',...['1','auto'].map(pace=>report.filter(([p,s])=>pace===p && s.includes('dépassé')).length));
    assert(report.filter(([p])=>p==='auto').every(([,s])=>s.includes('Sous')));
    await click('#manualToggle');
    assert(!await page.locator('#dynamics').isVisible());
    await click('#dynToggle');
    await click('#balanceToggle');
    assert(!await page.locator('#dynamics').isVisible());
    await click('#dynToggle');
    await click('#zoneToggle');
    assert(!await page.locator('#dynamics').isVisible());
    await click('#dynToggle');
    await click('[data-base="open"]');
    await click('#dynToggle');
    await page.setViewportSize({width:390,height:900});
    assert(await page.locator('#dynamics').isVisible());
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.reload();
    await click('[data-task="3"]');
    for(const [ms,held] of [[7699,500],[7700,0]]){
      await page.locator('#seek').evaluate((input,value)=>{
        input.value=value;input.dispatchEvent(new Event('input'));
      },ms);
      assert((await text('#dynCaption')).endsWith(held+' g portés'));
    }
    await page.goto(url+'#simulation');await page.reload();
    assert(!await page.locator('#dynamics').isVisible());
    assert.deepEqual(errors,[]);
    console.log('13 trajectories, 3 payloads, 2 timings, transitions and release OK');
  } finally {await browser.close()}
})();
