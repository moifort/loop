const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright-core');

(async () => {
  const url = process.argv[2] || pathToFileURL(path.resolve(__dirname, '../nano-efforts.html')).href;
  const browser = await chromium.launch({channel:'chrome',headless:true});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('requestfailed', req => errors.push(req.url()));
    await page.goto(url+'#v04');
    await page.waitForSelector('[data-sensor=v04][aria-pressed=true]');
    assert.equal(await page.textContent('#peak'), '75,2 %');
    for (const width of [1280,375]) {
      await page.setViewportSize({width,height:900});
      for (const sensor of ['v03','v04']) {
        const grip = sensor === 'v03';
        await page.click('[data-sensor='+sensor+']');
        await page.waitForSelector('[data-sensor='+sensor+'][aria-pressed=true]');
        assert.equal(await page.getAttribute('#plan','href'), 'nano-bom.html#'+sensor);
        for (const mode of ['ideal','bias','noise']) {
          await page.selectOption('#mode',mode);
          const count = grip ? 8 : 12;
          assert.equal(await page.locator('#trials tr').count(),count);
          for (let index=0; index<count; index++) {
            await page.selectOption('#trial',String(index));
            const state = await page.evaluate(() => ({
              overflow:document.documentElement.scrollWidth>innerWidth,
              bad:/NaN|undefined|Infinity/.test(document.querySelector('.lab').innerHTML),
              lines:document.querySelectorAll('#plot polyline').length,
              status:document.querySelector('#verdict').textContent
            }));
            assert(!state.overflow && !state.bad && state.lines===2);
            if(grip && index===1)assert.equal(state.status,'Faux contact');
            if(!grip && index===11)assert.equal(state.status,'J5 hors nominal');
            if(!grip && index===5 && mode==='noise')assert.equal(state.status,'Signal instable');
          }
        }
        await page.click('#trials button[data-index="0"]');
        assert.equal(await page.textContent('#verdict'),'Sans contact');
        await page.click('#play');
        await page.waitForFunction(()=>+document.getElementById('seek').value>0);
        await page.click('#play');
        assert.equal(await page.textContent('#play'),'Lire');
        await page.locator('#seek').press('End');
        assert.equal(await page.textContent('#time'),grip?'4,00 / 4 s':'20,00 / 20 s');
        const [download] = await Promise.all([page.waitForEvent('download'),page.click('#csv')]);
        const csv = (await fs.readFile(await download.path(),'utf8')).trim().split(/\r?\n/);
        assert.equal(csv.length,grip?402:1002);
        assert(csv.every(row=>row.split(',').length===9));
      }
    }
    assert.deepEqual(errors,[]);
    console.log('60 trials, 2 viewport sizes, playback, export and diagnostics OK');
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
