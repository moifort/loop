// the still pictures of the cards: where each scene of cartes.js starts, or its moment `image`, drawn by the page itself, with nothing behind
//   node images.mjs ../../images [name,name] [u]        node images.mjs ../../images/tel [name,name] [u]: the same in the shape of a phone card (tel in cartes.js)
//   needs puppeteer-core, Chrome and the page served on port 8766. u: another moment, up to 1, the end
import p from 'puppeteer-core'; import fs from 'fs'
const page = new URL('../../index.html', import.meta.url)      // the measures over a still picture (.cotes) are written there
setTimeout(() => { console.log('timeout'); process.exit(1) }, 100000)
const [, , dst, seul, u] = process.argv, tel = /tel\/?$/.test(dst), b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage()
g.on('pageerror', e => console.log('!', e.message)); g.on('console', m => m.type() !== 'warn' && console.log('>', m.text().slice(0, 600)))
await g.setViewport({ width: 1500, height: 900, deviceScaleFactor: 3 }); await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE', { timeout: 25000 })
await g.evaluate(async () => { ONE.va(ONE.FIN); ONE.rendu.setPixelRatio(3); window.V = await ONE.cartes() })
for (const n of seul ? seul.split(',') : await g.evaluate(tel => Object.keys(V.CARTES).filter(n => !tel || V.CARTES[n].tel), tel)) {
  const [d, t] = await g.evaluate(async (n, u, tel) => { const c = V.forme(await V.monte(n), tel), [L, H] = c.t, o = V.feuille(L, H); V.dessine(c, u ?? c.image ?? c.de ?? 0, o.getContext('2d'), L, H, 2); return [o.toDataURL('image/webp', .86), c.traits] }, n, u === undefined ? null : +u, tel), o = Buffer.from(d.split(',')[1], 'base64')
  fs.writeFileSync(`${dst}/${n}.webp`, o); console.log(n, o.length >> 10, 'KB')
  // the battery card is drawn again and again by autonomie.js: One without any green, then the green of the battery alone, cut where it is
  if (n === 'autonomie') {
    const [nu, pile, z] = await g.evaluate(async () => {
      const c = await V.monte('autonomie'), [L, H] = c.t, k = 1.5, sol = ONE.borne.children.filter(m => m.material.isMeshBasicMaterial), vert = []; ONE.borne.parent.traverse(m => { if (m.material?.uniforms?.uBat) vert.push(m) })
      const tire = (l, cache) => { cache.forEach(m => m.layers.set(31)); const o = V.feuille(L * k, H * k); V.dessine(c, 1, o.getContext('2d'), L * k, H * k, 2); cache.forEach(m => m.layers.set(1)); return o }, a = tire(L, [...sol, ...vert]), b = tire(L, sol), x = a.getContext('2d').getImageData(0, 0, L * k, H * k).data, y = b.getContext('2d').getImageData(0, 0, L * k, H * k), d = y.data
      let x0 = 1e9, y0 = 1e9, x1 = 0, y1 = 0; for (let i = 0; i < d.length; i += 4) { const e = Math.abs(d[i] - x[i]) + Math.abs(d[i + 1] - x[i + 1]) + Math.abs(d[i + 2] - x[i + 2]); if (e < 24) d[i + 3] = 0; else { const X = i / 4 % (L * k), Y = Math.floor(i / 4 / (L * k)); x0 = Math.min(x0, X); x1 = Math.max(x1, X + 1); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y + 1) } }
      const o = V.feuille(x1 - x0, y1 - y0), z = o.getContext('2d'); z.putImageData(y, -x0, -y0); return [a.toDataURL('image/webp', .86), o.toDataURL('image/webp', .9), [x0, y0, x1 - x0, y1 - y0].map(v => +(v / k).toFixed(1))]
    })
    for (const [f, d] of [['autonomie-nu', nu], ['autonomie-pile', pile]]) { const o = Buffer.from(d.split(',')[1], 'base64'); fs.writeFileSync(`${dst}/${f}.webp`, o); console.log(f, o.length >> 10, 'KB') } console.log('PILE in autonomie.js:', z)
  }
  if (t?.length && u === undefined) {
    const s = t.map(k => `<g${k.o < 1 ? ` style="opacity:${k.o}"` : ''}><path d="${k.d}"/><text x="${k.x}" y="${k.y}" dy="${k.dy}" text-anchor="${{ g: 'end', d: 'start', b: 'middle' }[k.ou]}"${/ m$/.test(k.texte) ? ` data-en="${k.texte.replace(',', '.')}"` : k.en && k.en !== k.texte ? ` data-en="${k.en}"` : ''}>${k.texte}</text></g>`).join('')
    fs.writeFileSync(page, fs.readFileSync(page, 'utf8').replace(new RegExp(`(<img src="images/${n}\\.webp"[^>]*></picture>${tel ? '<svg class="cotes".*?</svg><svg class="cotes mini"' : '<svg class="cotes"'}[^>]*>).*?(</svg>)`), (_, a, z) => a + s + z))
  }
}
await b.close(); process.exit(0)
