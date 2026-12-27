// the two cards taken from the film itself, with nothing behind (the others: ../cartes): node images.mjs ../../images
// needs puppeteer-core, Chrome and the page served on port 8766
import p from 'puppeteer-core'; import fs from 'fs'
setTimeout(() => process.exit(1), 55000)
const VUES = [['jouets', 9.35, [420, -40, 560], -80, 9, 1400, 1424, 760], ['chaussures', 11.3, [420, 200, 760], -80, 7, 1900, 1424, 760]]
const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage(); g.on('pageerror', e => console.log('!', e.message))
await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE', { timeout: 25000 })
for (const [n, t, c, az, el, h, l, H] of VUES) {
  await g.setViewport({ width: l / 2, height: H / 2, deviceScaleFactor: 4 }); await new Promise(r => setTimeout(r, 200))
  const u = await g.evaluate((t, c, az, el, h, l, H) => { ONE.vueFixe = { c, az, el, h }; ONE.va(t); const o = Object.assign(document.createElement('canvas'), { width: l, height: H }), x = o.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(document.querySelector('#nano'), 0, 0, l, H); return o.toDataURL('image/webp', .86) }, t, c, az, el, h, l, H)
  const o = Buffer.from(u.split(',')[1], 'base64'); fs.writeFileSync(`${process.argv[2]}/${n}.webp`, o); console.log(n, o.length >> 10, 'KB')
}
await b.close(); process.exit(0)
