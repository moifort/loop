// picture of the opening's first frame, cut to 700 x 815 mm around the ring: node attente.mjs out.webp
import p from 'puppeteer-core';import fs from 'fs'
setTimeout(()=>process.exit(1),50000)
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--enable-gpu']}),g=await b.newPage();g.on('pageerror',e=>console.log('!',e.message))
await g.setViewport({width:2000,height:1240,deviceScaleFactor:2});await g.goto('http://localhost:8766/nano/');await g.waitForFunction('window.NANO',{timeout:25000});await new Promise(r=>setTimeout(r,600))
const u=await g.evaluate(()=>{const d=innerHeight*.44,e=d/640*2,cx=innerWidth,cy=(innerHeight/2-d*.12)*2;NANO.ouverture(0);const c=document.createElement('canvas');c.width=1000;c.height=1164;const x=c.getContext('2d');x.imageSmoothingQuality='high';const n=document.querySelector('#nano');x.drawImage(n,cx-350*e,cy-330*e,700*e,815*e,0,0,1000,1000*815/700);return c.toDataURL('image/webp',.82)})
fs.writeFileSync(process.argv[2],Buffer.from(u.split(',')[1],'base64'));process.exit(0)
