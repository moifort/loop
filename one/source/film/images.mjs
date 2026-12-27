// the pictures of the page, taken from its own film, with nothing behind: node images.mjs ../../images
// needs puppeteer-core, Chrome and the page served on port 8766
import p from 'puppeteer-core'; import fs from 'fs'
setTimeout(() => process.exit(1), 55000)
const VUES = [['jouets', 9.35, [150, -80, 640], -76, 8, 1800, 1200, 700], ['vaisselle', 20.9, [560, 60, 800], -66, 15, 1750, 1200, 700], ['entree', 12.6, [330, 200, 830], -80, 6, 2450, 1000, 767], ['linge', 15.75, [500, 200, 800], -76, 7, 2200, 1000, 767], ['livres', 17.4, [270, 200, 860], -76, 6, 2350, 1000, 767]]
const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage(); g.on('pageerror', e => console.log('!', e.message))
await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE', { timeout: 25000 })
for (const [n, t, c, az, el, h, l, H] of VUES) {
  await g.setViewport({ width: l, height: H, deviceScaleFactor: 2 }); await new Promise(r => setTimeout(r, 200))
  const u = await g.evaluate((t, c, az, el, h, l, H) => { ONE.vueFixe = { c, az, el, h }; ONE.va(t); const o = Object.assign(document.createElement('canvas'), { width: l, height: H }), x = o.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(document.querySelector('#nano'), 0, 0, l, H); return o.toDataURL('image/webp', .86) }, t, c, az, el, h, l, H)
  const o = Buffer.from(u.split(',')[1], 'base64'); fs.writeFileSync(`${process.argv[2]}/${n}.webp`, o); console.log(n, o.length >> 10, 'KB')
}
await b.close(); process.exit(0)
