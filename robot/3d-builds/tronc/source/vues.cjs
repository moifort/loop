// node vues.cjs : pictures of the page in the installed Chrome, ../vues/*.png, and the small stills it falls back on without WebGL
const { chromium } = require('../../../banc/node_modules/playwright-core'), path = require('path'), d = path.resolve(__dirname, '..')
;(async () => {
  const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=metal', '--ignore-gpu-blocklist'] })
  const V = [['0', '0,0,0,1'], ['1', '1,0,0,1'], ['1-dos', '1,0,0,1,-2.2'], ['2', '2,0,0,1'], ['2-ouvert', '2,0,62,1'], ['2f', '2,0,0,0'], ['3', '3,0,0,1'], ['3-ouvert', '3,0,100,1'], ['n0', '0,1,0,1'], ['n1', '1,1,0,1'], ['n2', '2,1,0,1'], ['n3', '3,1,0,1']]
  await Promise.all([0, 1, 2].map(async t => { for (const [n, h] of V.filter((_, i) => i % 3 === t)) {
    const p = await b.newPage({ viewport: { width: 760, height: 780 }, deviceScaleFactor: 1.5, colorScheme: 'light' }); p.on('pageerror', e => console.log(n, String(e)))
    await p.goto('file://' + d + '/exemple.html#' + h); await p.waitForSelector('body[data-pret]', { timeout: 20000 }); await p.addStyleTag({ content: '#zoom{display:none!important}html,body,#vue{background:transparent!important}' }); await p.waitForTimeout(500)
    await p.locator('#vue').screenshot({ path: `${d}/vues/${n}.png`, omitBackground: true }); await p.close() } }))
  await b.close()
})()
