// the four pictures at the end of the home page, taken from its own 3D: node gestes.mjs ../../maison
// needs puppeteer-core, Chrome and the page served on port 8766
import p from 'puppeteer-core'; import fs from 'fs'
setTimeout(() => process.exit(1), 55000)
const VUES = [['table', 11.6, [900, -200, 800], -62, 8, 1500], ['salon', 24.55, [-1340, -40, 480], -66, 20, 1640], ['vitres', 34.1, [-20, 1560, 1330], -58, 3, 1750], ['orange', 49, [-330, -120, 1130], -62, 4, 900]]
const L = 720, H = 900, b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage()
g.on('pageerror', e => console.log('!', e.message))
await g.setViewport({ width: L, height: H, deviceScaleFactor: 2 }); await g.goto('http://localhost:8766/nano/?lang=fr'); await g.waitForFunction('window.NANO', { timeout: 25000 }); await g.evaluate(() => NANO.pMaison)
await g.addStyleTag({ content: '#attente, #voile, main, nav, #cadran, #suite, #message { display: none !important } * { transition: none !important }' }); await g.evaluate(() => NANO.ouverture(99))
for (const [n, t, c, az, el, h] of VUES) {
  await g.evaluate((t, c, az, el, h) => { NANO.vueFixe = { c, az, el, h }; NANO.va(t); NANO.va(t) }, t, c, az, el, h); await new Promise(r => setTimeout(r, 250))
  const png = await g.screenshot({ type: 'png', encoding: 'base64' })
  const u = await g.evaluate(async s => { const i = new Image(); i.src = 'data:image/png;base64,' + s; await i.decode(); const c = Object.assign(document.createElement('canvas'), { width: 640, height: 800 }), x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, 640, 800); return c.toDataURL('image/webp', .84) }, png)
  const o = Buffer.from(u.split(',')[1], 'base64'); fs.writeFileSync(`${process.argv[2]}/geste-${n}.webp`, o); console.log(n, o.length >> 10, 'KB')
}
await b.close(); process.exit(0)
