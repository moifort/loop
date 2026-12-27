// the avatar at the bottom right of the page: One waves a flag (`france` in cartes.js), drawn once and for all, so that it costs the page nothing. avatar.webp is played once, avatar-fin.webp is where it stops
//   PY=python3 node avatar.mjs ../../images        needs puppeteer-core, Chrome, the page served on port 8766, and a Python that has Pillow
import p from 'puppeteer-core'; import fs from 'fs'; import os from 'os'; import path from 'path'; import { execFileSync } from 'child_process'
setTimeout(() => { console.log('timeout'); process.exit(1) }, 100000)
const dst = path.resolve(process.argv[2]), N = 20, dir = fs.mkdtempSync(path.join(os.tmpdir(), 'avatar-'))      // N: pictures a second. It is drawn at twice what the page shows
const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu'] }), g = await b.newPage(); g.on('pageerror', e => console.log('!', e.message))
await g.setViewport({ width: 1200, height: 800, deviceScaleFactor: 2 }); await g.goto('http://localhost:8766/one/?lang=fr'); await g.waitForFunction('window.ONE', { timeout: 25000 })
const l = await g.evaluate(async N => { ONE.va(ONE.FIN); const V = await ONE.cartes(), c = await V.monte('france'), n = c.s * N, [L, H] = c.t, o = V.feuille(L, H), x = o.getContext('2d'), R = []; for (let i = 0; i <= n; i++) { V.dessine(c, i / n, x, L, H, 3); R.push(o.toDataURL().split(',')[1]) } return R }, N); await b.close()
l.forEach((d, i) => fs.writeFileSync(`${dir}/${String(i).padStart(3, 0)}.png`, Buffer.from(d, 'base64')))
console.log(execFileSync(process.env.PY || 'python3', ['-c', `
import sys, glob, os
from PIL import Image
d, dst, ms = sys.argv[1], sys.argv[2], int(sys.argv[3]); I = [Image.open(f).convert('RGBA') for f in sorted(glob.glob(d + '/*.png'))]
I[0].save(dst + '/avatar.webp', save_all=True, append_images=I[1:], duration=ms, loop=1, quality=50, alpha_quality=40, method=6, minimize_size=True, kmin=0, kmax=1000)
I[-1].save(dst + '/avatar-fin.webp', quality=80, method=6)
print(len(I), 'pictures', *[os.path.getsize(dst + n) // 1024 for n in ('/avatar.webp', '/avatar-fin.webp')], 'KB')`, dir, dst, String(1000 / N)]).toString().trim()); fs.rmSync(dir, { recursive: true }); process.exit(0)
