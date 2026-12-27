// the still pictures of the cards: where each scene of cartes.js starts, or its moment `image`, drawn by the page itself, with nothing behind
//   node images.mjs ../../images [name,name] [u]        needs puppeteer-core, Chrome and the page served on port 8766. u: another moment, up to 1, the end
import p from 'puppeteer-core'; import fs from 'fs'
const page = new URL('../../index.html', import.meta.url)      // the measures over a still picture (.cotes) are written there
setTimeout(() => { console.log('timeout'); process.exit(1) }, 100000)
const [, , dst, seul, u] = process.argv, b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage()
g.on('pageerror', e => console.log('!', e.message)); g.on('console', m => m.type() !== 'warn' && console.log('>', m.text().slice(0, 600)))
await g.setViewport({ width: 1500, height: 900, deviceScaleFactor: 3 }); await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE', { timeout: 25000 })
await g.evaluate(async () => { ONE.va(ONE.FIN); ONE.rendu.setPixelRatio(3); window.V = await ONE.cartes() })
for (const n of seul ? seul.split(',') : await g.evaluate(() => Object.keys(V.CARTES))) {
  const [d, t] = await g.evaluate(async (n, u) => { const c = await V.monte(n), [L, H] = c.t, o = V.feuille(L, H); V.dessine(c, u ?? c.image ?? c.de ?? 0, o.getContext('2d'), L, H, 2); return [o.toDataURL('image/webp', .86), c.traits] }, n, u === undefined ? null : +u), o = Buffer.from(d.split(',')[1], 'base64')
  fs.writeFileSync(`${dst}/${n}.webp`, o); console.log(n, o.length >> 10, 'KB')
  if (t?.length && u === undefined) {
    const s = t.map(k => `<g${k.o < 1 ? ` style="opacity:${k.o}"` : ''}><path d="${k.d}"/><text x="${k.x}" y="${k.y}" dy="${k.dy}" text-anchor="${{ g: 'end', d: 'start', b: 'middle' }[k.ou]}"${/ m$/.test(k.texte) ? ` data-en="${k.texte.replace(',', '.')}"` : k.en && k.en !== k.texte ? ` data-en="${k.en}"` : ''}>${k.texte}</text></g>`).join('')
    fs.writeFileSync(page, fs.readFileSync(page, 'utf8').replace(new RegExp(`(<img src="images/${n}\\.webp"[^>]*><svg class="cotes"[^>]*>).*?(</svg>)`), (_, a, z) => a + s + z))
  }
}
await b.close(); process.exit(0)
