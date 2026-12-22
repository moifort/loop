const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright-core');

(async () => {
  const url=process.argv[2]||pathToFileURL(path.resolve(__dirname,'../nano-domestic.html')).href;
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('requestfailed',req=>errors.push(req.url()));
    await page.goto(url+'#approche');
    for(const width of [1280,375]){
      await page.setViewportSize({width,height:900});
      for(const mode of ['approche','objets']){
        const grip=mode==='objets';
        await page.click('[data-mode='+mode+']');
        await page.waitForSelector('[data-mode='+mode+'][aria-pressed=true]');
        const buttons=page.locator('tbody button');
        assert.equal(await buttons.count(),grip?32:14);
        for (const config of grip?['reference','center','pads','edges','all']:['approach']) {
          if(grip)await page.click('[data-config='+config+']');
          for(let i=0;i<await buttons.count();i++){
            await buttons.nth(i).click();
            const state=await page.evaluate(()=>({
              id:document.querySelector('#scenario').value,
              variant:document.querySelector('#variant').value,
              status:document.querySelector('#verdict').textContent,
              overflow:document.documentElement.scrollWidth>innerWidth,
              bad:/NaN|undefined|Infinity/.test(document.querySelector('.lab').textContent+Array.from(document.querySelectorAll('.lab svg'),s=>s.outerHTML).join('')),
              disabled:document.querySelector('#play').disabled,
              shapes:document.querySelectorAll('figure polygon').length,
              lines:document.querySelectorAll('#chart polyline').length
            }));
            assert(!state.overflow&&!state.bad,state.id);
            assert.equal(state.disabled,state.id==='mug');
            if(state.disabled)continue;
            assert(state.lines>0);
            if(grip)assert.equal(state.shapes,3);
            if(state.id==='overload')assert.equal(state.status,'Charge refusée');
            if(state.id==='dropout')assert.equal(state.status,'Mesures perdues');
            if(state.id==='remote')assert.equal(state.status,['edges','all'].includes(config)?'Transport réussi':'Non confirmée');
            if(state.id==='cup'&&state.variant==='offset')assert.equal(state.status,['reference','edges'].includes(config)?'Prise perdue':'Transport réussi');
            if(state.id==='bottle'&&state.variant==='offset'&&config==='pads')assert.equal(state.status,'Chute');
            if(state.id==='bottle'&&state.variant==='slick')assert.equal(state.status,'Prise perdue');
          }
        }
        if(grip){
          await page.click('[data-example=gray]');
          assert.match(await page.textContent('#metrics'),/Contours/);
          await page.click('[data-example=offset]');
          assert.match(await page.textContent('#metrics'),/8,0 mm/);
          await page.click('[data-example=slick]');
          assert.equal(await page.textContent('#verdict'),'Prise perdue');
        }
        await page.selectOption('#scenario',grip?'bottle':'lighter');
        if(grip)await page.selectOption('#variant','dry');
        await page.click('#play');
        await page.waitForFunction(()=>+document.getElementById('seek').value>0);
        await page.click('#play');
        assert.equal(await page.textContent('#play'),'Lire');
        await page.locator('#seek').press('End');
        assert.equal(await page.textContent('#time'),grip?'2,60 / 2,6 s':'25,20 / 25,2 s');
        const [download]=await Promise.all([page.waitForEvent('download'),page.click('#csv')]);
        const csv=(await fs.readFile(await download.path(),'utf8')).trim().split(/\r?\n/);
        assert.equal(csv.length,grip?28:1262);
        assert(csv.every(row=>row.split(',').length===(grip?16:10)));
      }
    }
    assert.deepEqual(errors,[]);
    console.log('174 scenarios at two widths, playback, decisions, shapes and CSV OK');
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
