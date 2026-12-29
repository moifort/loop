// Is anything of the 3D behind or in front of the words? Scrolls the whole presentation, step by step, and reads the picture itself around every text in sight (the shadows on the floor do not count).
// node textes.mjs WxH fr|en [steps=400] [from,to]     (the site must be served on localhost:8766; needs puppeteer-core)
import p from 'puppeteer-core'
const [, , size = '1440x900', lang = 'fr', pas = 400, bornes] = process.argv, [w, h] = size.split('x').map(Number), marge = w < 600 ? 16 : 24
setTimeout(() => { console.log('timeout'); process.exit(1) }, 150000)
const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage()
g.on('pageerror', e => console.log('!', e.message)); g.on('console', m => /warn|error/.test(m.type()) && console.log('>', m.text().slice(0, 300)))
await g.setViewport({ width: w, height: h, deviceScaleFactor: 1, isMobile: w < 600, hasTouch: w < 600 }); await g.goto('http://localhost:8766/one/presentation/?lang=' + lang); await g.waitForFunction('window.DUO', { timeout: 20000 })
await g.evaluate(async () => { await DUO.prets; await document.fonts.ready; await new Promise(r => setTimeout(r, 4600)) })
const res = await g.evaluate(async (pas, marge, bornes) => {
  const toile = document.querySelector('#toile'), W = innerWidth, H = document.querySelector('#ecran').clientHeight, c = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true }), out = {}
  const style = document.createElement('style'); style.textContent = '*{transition:none!important;animation:none!important}'; document.head.append(style)
  const vis = e => { let o = 1; for (; e && e.nodeType === 1; e = e.parentElement) { const s = getComputedStyle(e); if (s.visibility === 'hidden' && o === 1) return 0; o *= +s.opacity } return o }
  const els = [...document.querySelectorAll('#ecran .bloc h2, #ecran .bloc p, #ecran .bloc li, #ecran .dit:not(.vide) :is(h2, p), .signe span, .signe svg, .logo svg, #pilote svg, #axes')]
  const acte = S => { let n = 'mot'; for (const a of Object.values(DUO.A)) if (S >= a.a) n = a.n; return n }
  const boites = e => { if (e.tagName === 'svg' || e.id === 'axes') return [e.getBoundingClientRect()]; const r = document.createRange(); r.selectNodeContents(e); return [...r.getClientRects()].filter(r => r.width > 1) }
  const note = (cle, S, m) => { const k = acte(S) + ' | ' + cle, u = (S - DUO.A[acte(S)].a) / (DUO.A[acte(S)].b - DUO.A[acte(S)].a), o = out[k] ??= { de: u, a: u, n: 0, m: 0, ou: '' }; o.a = u; o.n++; if (m[0] > o.m) { o.m = m[0]; o.ou = 'u ' + u.toFixed(2) + ' ' + m[1] } }
  const [d, f] = bornes || [0, DUO.FIN]
  for (let i = 0; i <= pas; i++) {
    const S = d + (f - d) * i / pas; scrollTo(0, S * DUO.uniteP()); DUO.va(S); c.clearRect(0, 0, W, H); c.drawImage(toile, 0, 0, W, H); const px = c.getImageData(0, 0, W, H).data, foule = S >= DUO.A.foule.a && S < DUO.A.foule.b + .05
    const L = els.map(e => ({ e, o: vis(e) })).filter(x => x.o > .1).map(x => ({ ...x, r: boites(x.e), nom: (x.e.id || x.e.textContent.trim() || x.e.parentElement.className).slice(0, 22) }))
    const cotes = [...document.querySelectorAll('#cotes g, #reperes g')].filter(g => vis(g) > .1).flatMap(g => [...g.children].map(x => x.getBoundingClientRect())).filter(r => r.width + r.height > 2)
      .map(r => { const z = /(90deg)?[^(]*?transparent ([\d.]+)%/.exec(document.querySelector('#reperes').style.maskImage); return !z || S < DUO.A.foule.b || S > DUO.A.vision.b ? r : { left: z[1] ? Math.max(r.left, z[2] / 100 * W) : r.left, top: !z[1] ? Math.max(r.top, z[2] / 100 * H) : r.top, right: r.right, bottom: r.bottom } })
    for (const t of L) {
      let n = 0, x0 = 1e9, x1 = 0, y0 = 1e9, y1 = 0
      for (const r of t.r) {
        for (let y = Math.max(0, Math.floor(r.top - marge)); y < Math.min(H, r.bottom + marge); y += 2) for (let x = Math.max(0, Math.floor(r.left - marge)); x < Math.min(W, r.right + marge); x += 2) {
          const k = (y * W + x) * 4, A = px[k + 3], m = Math.max(px[k], px[k + 1], px[k + 2]); if (foule ? A > 20 && Math.min(px[k], px[k + 1], px[k + 2]) < 205 : A > 190 || (A > 38 && m > 40)) { n++; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y) }
        }
        for (const q of cotes) if (q.left < r.right + marge && q.right > r.left - marge && q.top < r.bottom + marge && q.bottom > r.top - marge) note('COTE × ' + t.nom, S, [1, `${q.left | 0},${q.top | 0}–${q.right | 0},${q.bottom | 0}`])
      }
      if (n > 3) { const R = t.r; note(t.nom, S, [n, `3D x ${x0}–${x1} y ${y0}–${y1}, text x ${Math.min(...R.map(r => r.left)) | 0}–${Math.max(...R.map(r => r.right)) | 0} y ${Math.min(...R.map(r => r.top)) | 0}–${Math.max(...R.map(r => r.bottom)) | 0}`]) }
      for (const v of L) if (v.e !== t.e && els.indexOf(v.e) > els.indexOf(t.e)) for (const r of t.r) for (const q of v.r) if (q.left < r.right && q.right > r.left && q.top < r.bottom - 6 && q.bottom - 6 > r.top) note('TEXTES ' + t.nom + ' × ' + v.nom, S, [1, ''])
      for (const r of t.r) if (r.left < 0 || r.right > W || r.top < 0 || r.bottom > H) note('DEHORS ' + t.nom, S, [1, ''])
    }
    if (foule) await new Promise(r => setTimeout(r, (f - d) / pas / .36 * 1000)); else if (i % 20 === 0) await new Promise(r => setTimeout(r))      // the crowd has its own clock: it is given the time the pilot gives it
  }
  return out
}, +pas, marge, bornes?.split(',').map(Number))
console.log(`== ${size} ${lang}: ${Object.keys(res).length} cases`); for (const [k, o] of Object.entries(res)) console.log(`${k}  [${o.de.toFixed(2)}…${o.a.toFixed(2)}] ×${o.n} ${o.m}px ${o.ou}`)
await b.close(); process.exit(0)
