const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright-core');

(async () => {
  const url = process.argv[2] || pathToFileURL(path.resolve(__dirname, '../nano-control.html')).href;
  const browser = await chromium.launch({channel:'chrome',headless:true});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('requestfailed', req => errors.push(req.url()));
    await page.goto(url+'#v04');
    await page.waitForSelector('[data-mode=v04][aria-pressed=true]');
    assert.equal(await page.inputValue('#scenario'), 'tilt');
    for (const width of [1280,375]) {
      await page.setViewportSize({width,height:900});
      for (const sensor of ['v03','v04']) {
        const grip = sensor === 'v03';
        await page.click('[data-mode='+sensor+']');
        await page.waitForSelector('[data-mode='+sensor+'][aria-pressed=true]');
        assert.equal(await page.getAttribute('#baseline','href'), 'nano-efforts.html#'+sensor);
        const ids = await page.locator('#scenario option').evaluateAll(nodes=>nodes.map(n=>n.value));
        assert.equal(ids.length,grip?10:11);
        assert.equal(await page.locator('tbody tr').count(),ids.length);
        for (const id of ids) {
          await page.selectOption('#scenario',id);
          const state = await page.evaluate(() => ({
            overflow:document.documentElement.scrollWidth>innerWidth,
            bad:/NaN|undefined|Infinity/.test(document.querySelector('.lab').innerHTML),
            lines:document.querySelectorAll('#chart polyline').length,
            images:document.querySelectorAll('figure image').length,
            status:document.querySelector('#verdict').textContent
          }));
          assert(!state.overflow && !state.bad && state.lines>0,id);
          if(grip) assert.equal(state.images,id==='blur'?1:2);
          if(id==='jam')assert.equal(state.status,'Non confirmée');
          if(id==='medium')assert.equal(state.status,'Prise confirmée');
          if(id==='decoy')assert.equal(state.status,'Objet décalé');
          if(id==='overload')assert.equal(state.status,'J5 hors nominal');
          if(id==='late')assert.equal(state.status,'Appui instable');
          if(id==='missing')assert.equal(state.status,'Recherche interrompue');
        }
        await page.click('button[data-trial='+ids[0]+']');
        assert.equal(await page.inputValue('#scenario'),ids[0]);
        await page.click('#play');
        await page.waitForFunction(()=>+document.getElementById('seek').value>0);
        await page.click('#play');
        assert.equal(await page.textContent('#play'),'Lire');
        await page.locator('#seek').press('End');
        assert.equal(await page.textContent('#time'),grip?'1,00 / 1 s':'20,00 / 20 s');
        const [download] = await Promise.all([page.waitForEvent('download'),page.click('#csv')]);
        const csv = (await fs.readFile(await download.path(),'utf8')).trim().split(/\r?\n/);
        assert.equal(csv.length,grip?12:1002);
        assert(csv.every(row=>row.split(',').length===(grip?7:27)));
      }
    }
    assert.deepEqual(errors,[]);
    console.log('21 cases, 2 viewport sizes, playback, export and diagnostics OK');
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
