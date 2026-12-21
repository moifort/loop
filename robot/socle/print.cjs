// Export the same SVGs as the B1 sheet. No rasterization or page server required.
const { chromium } = require('playwright-core')
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')

async function exportPlates() {
  const page = fs.readFileSync(path.join(__dirname, '../nano-bom.html'), 'utf8')
  const template = page.split('<template id="base-design">')[1].split('</template>')[0]
  const plates = template.match(/<section class="base-plate">[\s\S]*?<\/section>/g)
  assert.equal(plates.length, 13)
  plates.sort((a,b) => a.localeCompare(b))
  const detail = page.split('<!-- V05:start -->')[1].split('<!-- V05:end -->')[0]
  plates.push(detail.match(/<section class="base-plate">[\s\S]*?<\/section>/)[0])
  plates[11] = plates[11].replace(' <a href="#v05">Détail V05</a>', '')
  const browser = await chromium.launch({ channel: 'chrome', headless: true })
  try {
    const tab = await browser.newPage()
    await tab.setContent(`<!doctype html><html lang="fr"><meta charset="utf-8">
    <title>Nano S · B1 · Ossature et traction</title><style>
    @page{size:A3 landscape;margin:0}
    *{box-sizing:border-box;margin:0}
    body{color:#111;font-family:Helvetica,Arial,sans-serif}
    section{width:420mm;height:296.8mm;padding:13mm 16mm;display:grid;grid-template-rows:11mm 1fr 21mm 10mm;break-after:page}
    section:last-child{break-after:auto}
    h4{font-size:21pt;letter-spacing:-.03em;border-bottom:1pt solid}
    h4:after{content:"NANO S    /    B1";float:right;font:14pt monospace;white-space:pre}
    figure,.viewport,svg{width:100%;height:100%;min-height:0;display:block}
    p{font-size:14pt;line-height:1.35;align-self:center;max-width:350mm}
    section:after{content:"ÉTUDE 02     /     COTES EN MM     /     IMPLANTATION À VALIDER           SOURCES     goBILDA 3213-3606-0002    ·    FEETECH ST-3215-C018    ·    SLAMTEC C1";
    white-space:pre;font:12pt monospace;border-top:1pt solid;padding-top:3mm}
    </style><body>${plates.join('')}</body></html>`)
    const errors = await tab.evaluate(() => Array.from(document.querySelectorAll('svg')).flatMap(svg => {
      const {x,y,width,height} = svg.getBBox()
      const v = svg.viewBox.baseVal
      return x < 0 || y < 0 || x + width > v.width || y + height > v.height ? [svg.ariaLabel] : []
    }))
    assert.deepEqual(errors, [])
    await tab.pdf({path:path.join(__dirname, 'ossature.pdf'), preferCSSPageSize:true,printBackground:true})
  } finally { await browser.close() }
}
exportPlates().catch(error => { console.error(error); process.exitCode = 1 })
