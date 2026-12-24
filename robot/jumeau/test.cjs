// Test the digital twin page and the main menu entry on every page. Usage: node jumeau/test.cjs [folder for captures]
const {chromium}=require('playwright-core');
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),url=f=>pathToFileURL(path.join(root,f)).href,shots=process.argv[2];

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=metal']});
  const open=async(file,width,height,hash='')=>{
    const page=await browser.newPage({viewport:{width,height}}),errors=[];
    page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>m.type()==='error'&&errors.push(m.text()));
    page.setDefaultTimeout(10000);await page.goto(url(file)+hash);await page.waitForTimeout(400);return{page,errors};
  };
  const shoot=(page,name)=>shots&&page.screenshot({path:path.join(shots,name+'.png'),fullPage:name.includes('mobile')});
  const wide=page=>page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
  try{
    const twin=async()=>{
      const{page,errors}=await open('nano-jumeau.html',1250,940,'#moteurs');
      await shoot(page,'room');
      assert.equal(await page.locator('#object option').count(),40);
      const from=await page.evaluate(()=>twin.where());
      await page.locator('#legs button').nth(2).click();await page.waitForTimeout(500);
      assert.equal(await page.innerText('#play'),'Pause');
      assert.match(await page.innerText('#figures'),/N max/);
      await page.click('#play');await shoot(page,'push');
      await page.click('.switches [data-view=top]');await page.waitForTimeout(200);await shoot(page,'top');
      await page.evaluate(()=>twin.replay(200));
      for(const v of['v01','v02','v05','fusion']){await page.click(`.switches [data-view=${v}]`);await page.waitForTimeout(250);await shoot(page,v);}
      // Cameras against the plans: V01 lens at 221 mm from the centre of S3, 45 degrees down; V02 94 mm after J5.
      const eyes=await page.evaluate(()=>({a:twin.aim('v01'),b:twin.aim('v02'),base:twin.pose('base'),wrist:twin.pose('wrist')}));
      assert.ok(Math.abs(eyes.a.at[2]-(.984+.221*Math.SQRT1_2))<.004,'V01 height '+eyes.a.at[2]);assert.ok(Math.abs(eyes.a.look[2]+Math.SQRT1_2)<.01);
      assert.ok(Math.abs(Math.hypot(eyes.a.at[0]-eyes.base[0],eyes.a.at[1]-eyes.base[1])-.1563)<.004);
      assert.ok(Math.abs(Math.hypot(...[0,1,2].map(i=>eyes.b.at[i]-eyes.wrist[i]))-Math.hypot(.094,.005,.005))<1e-3);
      await page.click('.switches [data-view=top]');
      // LiDAR: its place, the sector hidden by the frame (11.1 degrees on the sheet), and echoes within 30 mm of the walls.
      const turn=await page.evaluate(()=>{const s=twin.scan(),n=twin.pose('base');return{...s,n:n.slice(0,2)};});
      console.log('LiDAR',turn.echoes.length,'echoes',turn.silent,'silent',(turn.masked*.72).toFixed(1),'degrees masked');
      assert.equal(turn.echoes.length+turn.silent+turn.masked,500);assert.ok(turn.masked*.72<25);assert.ok(turn.echoes.every(e=>Math.abs(e.r-e.d)<=.03));
      const ahead=turn.echoes.find(e=>e.i===20);console.log('at 14 degrees',ahead&&ahead.d.toFixed(3));
      // Fusion: grows along the run, holds both sensors, and grows again when Nano is sent somewhere.
      const t0=Date.now(),sizes=await page.evaluate(()=>[20,200,471].map(f=>{twin.replay(f);const l=twin.known();return[l.length,l.filter(p=>p.sensor==='C').length];}));
      console.log('fusion points, C1 among them',JSON.stringify(sizes),Date.now()-t0,'ms');assert.ok(sizes[0][0]<sizes[1][0]&&sizes[1][0]<sizes[2][0]);assert.ok(sizes[2][1]>50&&sizes[2][0]-sizes[2][1]>200);
      // A free spot is reached, a spot under the furniture is refused.
      const goal=await page.evaluate(()=>{twin.replay(0);const f=TWIN.free,c=[];f.rows.forEach((r,i)=>[...r].forEach((v,j)=>v==='1'&&c.push([i*f.cell+f.lo[0],j*f.cell+f.lo[1]])));
        const w=twin.where();return c.filter(p=>twin.send(p)).sort((a,b)=>Math.hypot(b[0]-w[0],b[1]-w[1])-Math.hypot(a[0]-w[0],a[1]-w[1]))[0];});
      assert.ok(goal);assert.equal(await page.evaluate(()=>twin.send([9,9])),false);
      assert.equal(await page.evaluate(g=>{twin.replay(0);return twin.send(g);},goal),true);
      await page.waitForFunction(()=>twin.arrived,null,{timeout:60000});
      const at=await page.evaluate(()=>twin.where());assert.ok(Math.hypot(at[0]-goal[0],at[1]-goal[1])<.01);assert.ok(await page.evaluate(()=>twin.known().length)>sizes[0][0]);
      console.log('Nano sent from',from.map(v=>v.toFixed(2)),'to',goal.map(v=>v.toFixed(2)));
      await page.selectOption('#object',{index:3});await page.click('.switches [data-view=room]');await page.waitForTimeout(200);await shoot(page,'object');
      assert.match(await page.innerText('#about'),/cm/);
      // Clicking an object selects it and leaves Nano where it is.
      await page.click('.switches [data-view=top]');await page.waitForTimeout(200);const still=await page.evaluate(()=>twin.where());
      await page.locator('#view').click({position:{x:545,y:290}});
      assert.equal(await page.locator('#object option:checked').innerText(),'Arche rose');assert.deepEqual(await page.evaluate(()=>twin.where()),still);
      // Clicking the floor sends Nano there.
      await page.locator('#view').click({position:{x:330,y:330}});assert.match(await page.innerText('#state'),/part à|arrivé/);assert.ok(await wide(page)<=0);assert.deepEqual(errors,[]);
    };
    // First visit: steps, map that fills up, no order before the map is saved, then a trip on the saved map.
    const setup=async()=>{
      const{page,errors}=await open('nano-jumeau.html',1250,1240);
      assert.ok(await page.locator('#steps button').count()>5);assert.equal(await page.evaluate(()=>twin.send([.45,.9])),false);
      const counts=await page.evaluate(()=>[50,400,SCAN.frames-1].map(f=>{twin.replay(f);return twin.known().length;}));assert.ok(counts[0]<counts[1]&&counts[1]<counts[2]);
      await page.evaluate(()=>twin.replay(480));await page.waitForTimeout(250);await shoot(page,'setup');
      for(const v of['plan','fusion']){await page.click(`.switches [data-view=${v}]`);await page.waitForTimeout(250);await shoot(page,'setup-'+v);}
      await page.click('.switches [data-view=plan]');await page.locator('#steps button').last().click();await page.waitForTimeout(250);await shoot(page,'setup-end');
      assert.ok(await page.locator('#download').isVisible());assert.equal(await page.locator('#legend').isVisible(),false);assert.match(await page.innerText('#proof'),/0 sur/);
      assert.equal(await page.evaluate(()=>twin.send([.45,.9])),true);assert.equal(await page.evaluate(()=>twin.send([1.9,.4])),false);
      await page.click('[data-mode=motors]');assert.ok(await page.locator('#legs').isVisible());assert.equal(await page.locator('#steps').isVisible(),false);
      await page.click('[data-mode=setup]');await page.click('#play');await page.waitForTimeout(600);assert.equal(await page.innerText('#play'),'Pause');
      assert.ok(await wide(page)<=0);assert.deepEqual(errors,[]);
    };
    const phone=async()=>{const{page,errors}=await open('nano-jumeau.html',390,844);await shoot(page,'mobile');assert.ok(await wide(page)<=0,'mobile overflow');assert.deepEqual(errors,[]);};
    const menus=async()=>{
      for(const f of fs.readdirSync(root).filter(f=>f.endsWith('.html')&&fs.readFileSync(path.join(root,f),'utf8').includes('class="site-nav"')))for(const w of [390,1250]){
        const page=await browser.newPage({viewport:{width:w,height:800}});await page.goto(url(f),{waitUntil:'domcontentloaded'});
        const r=await page.evaluate(()=>{const n=document.querySelector('.site-nav'),links=[...n.querySelectorAll('a[href="nano-jumeau.html"]')];return{links:links.length,over:document.documentElement.scrollWidth-innerWidth,height:n.offsetHeight,nav:n.scrollWidth-n.clientWidth};});
        assert.equal(r.links,1,f);if(r.over>0||(w===1250&&r.nav>0))console.log('overflow',f,w,JSON.stringify(r));
        if(f==='nano-s.html')await shoot(page,'menu-'+w);
        await page.close();
      }
    };
    await Promise.all([twin(),setup(),phone(),menus()]);console.log('ok');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
