// Print the same five sheets as the offline page, without workstation URLs.
const {chromium} = require('playwright-core');
const path = require('node:path');
const fs = require('node:fs');
const {pathToFileURL} = require('node:url');
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    await page.goto(pathToFileURL(path.resolve(__dirname,'../nano-feetech.html')).href);
    await page.emulateMedia({media:'print'});
    await page.evaluate(()=>{
      document.querySelectorAll('a[href^="file:"],a[href$=".html"],a[href*=".html#"]').forEach(a=>a.removeAttribute('href'));
    });
    const output=path.join(__dirname,'output/pdf');
    fs.mkdirSync(output,{recursive:true});
    await page.pdf({path:path.join(output,'nano-feetech.pdf'),preferCSSPageSize:true,printBackground:true});
  } finally {await browser.close()}
})();
