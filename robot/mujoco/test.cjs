// Exercise all sixteen routes in the actual offline viewer, without a robot.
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
    // The calculation details are hidden from readers but still drive the page: open them on every load to exercise them.
    await page.addInitScript(()=>addEventListener('DOMContentLoaded',()=>document.querySelectorAll('#dynMore,#dynInfo').forEach(d=>{d.hidden=false;d.open=true})));
    await page.goto(url+'#mujoco');
    const text=sel=>page.locator(sel).innerText();
    // The gripper load is the hand-load slider of the current scene: free load, cup or picked object.
    const setLoad=grams=>page.evaluate(g=>{
      for(const id of ['load','cup','pickup']){
        const input=document.getElementById('kg-'+id);
        input.value=g/1000;input.dispatchEvent(new Event('input'));
      }
    },grams);
    const click=sel=>page.locator(sel).first().click();
    assert.equal(await text('#motorPeak'),'Pic de 0,52 mm');
    await click('[data-factor="1"]');
    assert(await page.locator('#play').isEnabled());
    await click('#motorPeak');
    assert.equal(await text('#motorError'),'Écart · 3,34 mm');
    assert.equal(await text('#motorState'),'Sans saturation');
    assert(await page.locator('#tracking').isVisible());
    const gap=await page.locator('#targetLine').evaluate(line=>line.getTotalLength());
    assert(gap<4);
    await click('[data-factor="auto"]');
    assert(await page.locator('#targetLine').evaluate(line=>line.getTotalLength()<1));
    await click('#inverseMode');
    assert(!await page.locator('#tracking').isVisible());
    await page.locator('#seek').evaluate(input=>{input.value=5600;input.dispatchEvent(new Event('input'))});
    const wheel='#dynRows tr:last-child td:nth-child(3)';
    assert.equal(await text(wheel),'17,1');
    await click('[data-factor="1"]');
    assert.equal(await text(wheel),'42,7');
    assert.match(await text('#dynStatus'),/Sous/);
    await click('#dynPeak');
    assert.match(await text('#simTime'),/12,2 \/ 28/);
    await click('#dynRows tr:nth-child(3) button');
    // The highest wheel speed now occurs during the empty return.
    await page.locator('#seek').evaluate(input=>{input.value=5600;input.dispatchEvent(new Event('input'))});
    const loaded=await text('#dynRows tr:nth-child(3) td:nth-child(2)');
    await setLoad(0);
    assert.notEqual(await text('#dynRows tr:nth-child(3) td:nth-child(2)'),loaded);
    await setLoad(500);
    await click('[data-factor="auto"]');
    await click('#play');
    await page.waitForFunction(()=>+document.getElementById('seek').value>5600);
    await click('#play');
    const report=await page.evaluate(()=>{
      const press=s=>document.querySelector(s).click();
      const routes=[];
      function test(){
        for(const grams of [0,250,500]){
          for(const id of ['load','cup','pickup']){
            const input=document.getElementById('kg-'+id);
            input.value=grams/1000;input.dispatchEvent(new Event('input'));
          }
          for(const pace of ['1','auto']){
            press('[data-factor="'+pace+'"]');
            press('#directMode');
            press('#motorPeak');
            const error=document.querySelector('#motorError').textContent.split(' · ')[1];
            if(error!==document.querySelector('#motorPeak').textContent.slice(7))throw Error(error);
            if(!document.querySelector('#motorPanel').offsetWidth)throw Error('Missing motors');
            if(document.querySelector('#motorState').classList.contains('excess'))throw Error('Saturation');
            press('#inverseMode');
            press('#dynPeak');
            const result=document.querySelector('#dynRows').innerText;
            if(/NaN|undefined|Infinity/.test(result))throw Error(result);
            routes.push([pace,document.querySelector('#dynStatus').innerText]);
          }
        }
      }
      press('[data-base="whole"]');test();
      press('[data-base="tasks"]');test();press('#otherSide');test();
      for(const id of [2,3,4,5,6]){
        press('[data-task="'+id+'"]');
        if(id===4||id===5){for(const mode of ['#tight','#sidePick','#long']){press(mode);test()}}
        else test();
      }
      press('[data-task="0"]');test();
      return routes;
    });
    assert.equal(report.length,78);
    console.log('Over threshold, original / adapted',...['1','auto'].map(pace=>report.filter(([p,s])=>pace===p && s.includes('dépassé')).length));
    assert(report.every(([,s])=>s.includes('Sous')));
    // The MuJoCo panel always shows in the folding and scenario views, never in the others.
    await click('#manualToggle');
    assert(!await page.locator('#dynamics').isVisible());
    await click('#zoneToggle');
    assert(!await page.locator('#dynamics').isVisible());
    await click('[data-base="whole"]');
    assert(await page.locator('#dynamics').isVisible());
    await page.setViewportSize({width:390,height:900});
    assert(await page.locator('#dynamics').isVisible());
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.reload();
    await page.evaluate(()=>document.querySelectorAll('#dynMore,#dynInfo').forEach(d=>{d.hidden=false;d.open=true}));
    for(const [id,drops] of [[3,[16300]],[4,[11800]],[5,[9880,26880]],[6,[21400]]]){
      await click('[data-task="'+id+'"]');
      for(const drop of drops){
        for(const [ms,held] of [[drop-1,500],[drop,0]]){
          await page.locator('#seek').evaluate((input,value)=>{
            input.value=value;input.dispatchEvent(new Event('input'));
          },ms);
          assert.equal(await text('#motorLoad'),held?'500 g portés':'Pince libre');
          await click('#inverseMode');
          assert((await text('#dynCaption')).endsWith(held+' g portés'));
          await click('#directMode');
        }
      }
    }
    await page.goto(url+'#n2-desk');await page.reload();
    assert.equal(await text('#taskStatus'),'Mug sur la table');
    assert.equal(await text('#motorPeak'),'Pic de 0,41 mm');
    assert(await page.locator('[data-task="6"][aria-pressed=true]').isVisible());
    assert(await page.locator('#scenarioTools').isHidden());
    await page.evaluate(()=>document.getElementById('taskZoom').click());
    await click('#steps button:nth-child(3)');
    assert.match(await text('#taskStatus'),/Mug en pince · 995 mm/);
    await click('#steps button:nth-child(4)');
    assert.equal(await text('#taskStatus'),'Mug dans l’évier');
    await click('#steps button:last-child');
    assert.equal(await text('#taskStatus'),'Mug dans l’évier');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await click('#manualToggle');
    assert.equal(await page.inputValue('#posePreset'),'mug');
    assert.equal(await page.inputValue('#slider8'),'-939');
    await page.goto(url+'#linge');await page.reload();
    assert.equal(await text('#taskStatus'),'Serviette dans le tambour');
    await click('#steps button:nth-child(3)');
    assert.match(await text('#taskStatus'),/En pince/);
    await click('#steps button:last-child');
    assert.equal(await text('#taskStatus'),'Linge dans le bac');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.goto(url+'#lave-vaisselle');await page.reload();
    assert.equal(await text('#taskStatus'),'Mug dans l’évier');
    // Check both chassis positions and the fastest wheel in every saved frame.
    for(const [key,count] of [['3/-30',1001],['4/-25',701],['4/-90',701],['4/-105',701]]){
      const runs=await page.evaluate(k=>JSON.parse(document.querySelector('#forwardData').textContent)[k],key);
      assert.equal(Object.keys(runs).length,10);
      for(const run of Object.values(runs)){
        const frames=Buffer.from(run.samples,'base64');
        assert.equal(frames.length,count*54);
        for(let offset=0;offset<frames.length;offset+=54){
          assert.equal(frames.readUInt32LE(offset),frames.readUInt32LE(0));
          assert.equal(frames.readInt16LE(offset+48),0);
        }
      }
    }
    assert.equal(await text('#motorPeak'),'Pic de 0,30 mm');
    assert.deepEqual(await page.locator('#steps button').allTextContents(),['Prise','Levée','Rotation','Dépose','Retrait']);
    await click('#steps button:nth-child(4)');
    assert.equal(await text('#taskStatus'),'Mug dans le panier du bas');
    await setLoad(1000);
    assert.equal(await text('#taskStatus'),'Dépose manquée');
    await setLoad(500);
    assert.equal(await text('#taskStatus'),'Mug dans le panier du bas');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.goto(url+'#moteurs');await page.reload();
    assert.equal(await text('#motorError'),'Écart · 3,34 mm');
    await click('#play');
    await page.waitForFunction(()=>+document.getElementById('seek').value>25120);
    await click('#play');
    await click('[data-base="whole"]');
    await click('#motorPeak');
    assert.equal(await text('#motorError'),'Écart · 2,66 mm');
    // The removed Table simulation's links open the mug transfer.
    await page.goto(url+'#table-face');await page.reload();
    assert(await page.locator('[data-task="6"][aria-pressed=true]').isVisible());
    assert.equal(await page.locator('[data-task="1"]').count(),0);
    await page.goto(url+'#simulation');await page.reload();
    assert(await page.locator('#dynamics').isVisible());
    for(const [key,code] of [
      ['n2-side','N2/sofa/-180/90/-25/30.3/-21.1/-180/0/51/138/90']
    ]){
      await page.goto(url+'#'+key);await page.reload();
        assert(await page.locator('#play').isEnabled());
      assert(await page.locator('#seek').isEnabled());
      assert.equal(await page.textContent('#routeCode'),code);
      // Notes, top view and phase title were removed: the sofa poses show only the tabs.
      assert(await page.locator('#pickupMode').isHidden());
      assert(await page.locator('#motorPanel').isVisible());
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      assert.equal(await text('#motorPeak'),'Pic de 0,36 mm');
      await click('#manualToggle');
      assert.equal(await page.inputValue('#poseCode'),code);
      await click('#trialReplay');
      assert(await page.locator('[data-task="0"][aria-pressed=true]').isVisible());
      await click('#play');
      await page.waitForFunction(()=>+document.getElementById('seek').value<3500);
      await click('#play');
      if(key==='n2-side'){
        await click('#rewind');
        await click('#manualToggle');
        assert.equal(await page.inputValue('#poseCode'),'N2/sofa/-180/90/-24/31.3/-23.1/-180/0/-549/138/90');
        await click('[data-base="tasks"]');
      }
      await click('[data-task="0"]');
      assert(await page.locator('#otherSide').isHidden());
    }
    await page.goto(url+'#vitre');await page.reload();
    assert(await page.locator('#motorPanel').isVisible());
    assert.equal(await text('#motorPeak'),'Pic de 0,41 mm');
    assert.match(await text('#taskMetric'),/Fenêtre de 2,71 m/);
    assert.equal(await page.locator('#model').evaluate(canvas=>canvas.getContext('webgl2').getError()),0);
    assert.match(await text('#play'),/Simuler/);
    await click('#play');
    await page.waitForFunction(()=>+document.getElementById('seek').value<1800);
    await click('#play');
    await click('[data-task="6"]');
    // Canapé opens the side approach; the other sofa simulations were removed.
    await click('[data-task="0"]');
    assert.equal(await page.textContent('#routeCode'),'N2/sofa/-180/90/-25/30.3/-21.1/-180/0/51/138/90');
    for(const hash of ['#n2-sofa','#n2-back']){
      await page.goto(url+hash);await page.reload();
      assert.equal(await page.textContent('#routeCode'),'N2/sofa/-180/90/-25/30.3/-21.1/-180/0/51/138/90');
    }
    // Kitchen to living room: wheels only, MuJoCo replay embedded in the page.
    await page.goto(url+'#salon');await page.reload();
    assert.equal(await page.getAttribute('[data-task="7"]','aria-pressed'),'true');
    assert.match(await text('#tripPeak'),/Pic de 86 % à 22 s/);
    assert.equal(await text('#tripVerdict strong'),'Ça passe à vide, sans marge');
    assert.deepEqual(await page.locator('#tripTable tbody tr:last-child td').allInnerTexts(),['Roues','86 %','86 %']);
    assert.equal(await text('#taskMetric'),'Cuisine → salon · 3,86 m');
    await click('[data-floor="1"]');
    assert.match(await text('#tripPeak'),/Pic de 86 % à 22,05 s/);
    await click('#tripView');
    assert.equal(await text('#tripView'),'Vue d’ensemble');
    await click('#play');
    await page.waitForFunction(()=>+document.getElementById('seek').value>500);
    await click('#play');
    assert.equal(await page.locator('#model').evaluate(canvas=>canvas.getContext('webgl2').getError()),0);
    await page.goto(url+'#manuel');await page.reload();
    const field=sel=>page.inputValue(sel);
    const original=await field('#poseCode');
    const invalid='N2/sofa/-180/-179.2/-28/36.4/-24.2/-180/0/-164/425/-180';
    const bounds=[[-180,180],[-110,110],[-80,120],[-140,50],[-95,95],[-180,140],[0,60]];
    for(const [i,[low,high]] of bounds.entries()){
      for(const [attr,bound,delta] of [['min',low,-10],['max',high,10]]){
        const id='#degrees'+i;
        for(const prefix of ['#slider','#degrees'])assert.equal(await page.getAttribute(prefix+i,attr),String(bound));
        await page.fill(id,String(bound+delta));await page.press(id,'Tab');
        assert.equal(await field(id),String(bound));
        assert.equal(await field('#slider'+i),String(bound));
        assert.equal((await field('#poseCode')).split('/')[2+i],String(bound));
        assert((await text('#stopNotice')).includes('J'+(i+1)));
      }
    }
    await click('#poseReset');
    assert.equal(await field('#poseCode'),original);
    await page.fill('#poseCode',invalid);await click('#loadPose');
    assert.match(await text('#poseMessage'),/refusée.*J2/);
    assert.equal(await field('#degrees1'),'0');
    await click('#poseBank summary');
    await page.fill('#batchCodes',original+'\n'+invalid);
    await click('#importAll');
    assert.match(await text('#poseMessage'),/annulé.*2.*J2/);
    assert.equal(await page.locator('#poseList tbody tr').count(),0);
    await click('#zoneToggle');
    await page.selectOption('#zoneRoom','desk');
    await click('#zoneUse');
    assert.equal(await field('#posePreset'),'desk');
    await click('[data-base="tasks"]');
    await click('[data-task="6"]');
    assert(await page.locator('#play').isEnabled());
    assert(await page.locator('#seek').isEnabled());
    await click('[data-task="2"]');
    assert(await page.locator('#play').isEnabled());
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.goto(new URL('mujoco/validation.html',url).href);
    assert.equal(await page.locator('#cases tbody tr').count(),16);
    assert.equal(await page.locator('#fixed tbody tr').count(),5);
    assert.equal(await page.locator('#angles .risk').count(),0);
    const audit=await page.evaluate(()=>JSON.parse(document.getElementById('data').textContent));
    const collision=audit.cases.filter(c=>c.minima.room?.[0]===0);
    assert.deepEqual(collision.map(c=>c.key),[]);
    // 750 g and 1 kg are simulated to show where Nano gives way: only loads up to 500 g must pass.
    const rated=c=>c.runs.filter(r=>r.grams<=500);
    const windowRun=audit.cases.find(c=>c.id===2);
    assert.equal(windowRun.minima.tool[0],0);
    assert(windowRun.minima.frame[0]>=27.9 && windowRun.minima.room[0]>0);
    const kitchen=audit.cases.find(c=>c.key==='3/-30');
    assert.deepEqual(kitchen.ranges[0],[-90,-30]);
    assert(kitchen.minima.tool[0]>0 && kitchen.minima.transit[0]>0);
    // At 750 g, J1 reaches its limit for 0.25 s at the original pace only.
    assert(kitchen.runs.every(r=>r.limited===(r.grams===1000||r.grams===750&&!r.auto)));
    for(const key of ['1/0','6/90']){
      const c=audit.cases.find(entry=>entry.key===key);
      assert(c.ranges[3][0]>=-95 && c.ranges[3][1]<=92);
      assert(rated(c).every(r=>!r.stop && !r.limited && r.ratio<1));
    }
    const mug=audit.cases.find(c=>c.key==='6/90');
    assert.deepEqual(mug.ranges[0],[90,90]);
    assert.equal(mug.hold.frames,900);
    assert(mug.minima.tool[0]>0 && mug.minima.transit[0]>0);
    assert(mug.runs.every(r=>r.limited===(r.grams===1000&&!r.auto)));
    for(const key of ['0/n2-sofa','0/n2-back','N2/sofa/-180/-105/-28/36.4/-24.2/-180/0/29/685/-105','N2/sofa/-180/-105/-28/36.4/-24.2/-180/0/-6/685/-105']){
      const c=audit.cases.find(entry=>entry.key===key);
      assert(c.minima.room[0]>8 && c.minima.floor[0]>8);
      assert(rated(c).every(r=>!r.limited && r.ratio<1));
    }
    for(const key of ['4/-25','4/-90','4/-105']){
      const c=audit.cases.find(entry=>entry.key===key);
      assert.equal(c.hold.frames,430);
      assert(c.minima.tool[0]>0 && c.minima.room[0]>0 && c.minima.floor[0]>0);
      assert(c.runs.every(r=>!r.stop && !r.limited && r.margin>0));
    }
    for(const c of audit.cases){
      assert(c.minima.self[0]>0 && rated(c).every(r=>r.margin>0));
      if(c.ranges)assert.equal(c.runs.length,10);
      assert(rated(c).every(r=>!r.stop && !r.limited && r.ratio<1),c.key);
      if(c.hold)assert(c.minima.transit[0]>0 && c.minima.object[0]>0);
    }
    for(const grams of ['0','250','500']){
      await page.selectOption('#load',grams);
      await page.selectOption('#pace','base');
      assert.equal(await page.locator('#cases .stop').count(),0);
      assert.equal(await page.locator('#cases td:nth-child(2).risk').count(),0);
      assert.equal(await page.locator('#cases td:last-child.risk').count(),0);
      await page.selectOption('#pace','auto');
      assert.equal(await page.locator('#cases .stop').count(),0);
      assert.equal(await page.locator('#fixed .stop').count(),0);
      assert.equal(await page.locator('#cases .risk').count(),0);
    }
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    // A deliberately invalid recorded J1 sample must still stop playback.
    const fault=await browser.newPage();
    await fault.setContent(require('node:fs').readFileSync(path.resolve(__dirname,'../nano-s.html'),'utf8')
      .replaceAll('location.hash',"'#mujoco'")
      .replace('driveRun={source,frames}', 'frames[10].position[2]=-181;driveRun={source,frames}'));
    assert(await fault.locator('#play').isDisabled());
    assert.match(await fault.locator('#blockedReason').innerText(),/Position moteur.*J1/);
    await fault.close();
    assert.deepEqual(errors,[]);
    console.log('16 trajectories, 3 payloads, 2 timings, transitions and release OK');
  } finally {await browser.close()}
})();
