// Exports presentation.html to a PDF, one page per slide.
//
//   bun tools/export-pdf.ts [url] [out.pdf]
//
// The deck is a set of animated scenes, so each slide is opened in headless Chrome, left to play until a
// chosen moment of its scene, then captured. Needs the deck served over HTTP (launch config "deck", port 8767).
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const URL_ = process.argv[2] || 'http://localhost:8767/presentation.html';
const OUT = resolve(process.argv[3] || 'Loop-presentation.pdf');
const MODE = process.env.MODE || 'image'; // image: 2x captures (faithful) · vector: Chrome print (selectable text)
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const PORT = 9333;
const W = 1920, H = 1080;

// Capture time per scene, in ms after the scene starts: the moment that tells the slide's story best
const SHOT_AT: Record<string, number> = {
  overview: 8800, // whole building, second caption
  accueil: 7000,  // Hery has taken the call
  panic: 8000,    // alert raised, call to 17 in progress
  vigie: 4800,    // camera feed open above the marker
  kilo: 9000,     // third step of the trip
  menage: 8500,   // robot at work in app. 203
  greg: 7500,     // every tag shown
  fiab: 6500,     // degraded mode explained
};
const DEFAULT_AT = 5000; // entrance animations are over

const sleep = (ms: number) => new Promise(r => setTimeout(r, ms));
const tmp = mkdtempSync(join(tmpdir(), 'deck-pdf-'));

const chrome = Bun.spawn([
  CHROME, '--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${join(tmp, 'profile')}`,
  `--window-size=${W},${H}`, '--hide-scrollbars', '--autoplay-policy=no-user-gesture-required', 'about:blank',
], { stdout: 'ignore', stderr: 'ignore' });

async function pageSocket(): Promise<string> {
  for (let i = 0; i < 50; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json() as any[];
      const page = list.find(t => t.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(200);
  }
  throw new Error('Chrome did not start');
}

try {
  const ws = new WebSocket(await pageSocket());
  await new Promise(r => ws.addEventListener('open', r, { once: true }));
  let seq = 0;
  const pending = new Map<number, { ok: (v: any) => void; ko: (e: Error) => void }>();
  ws.addEventListener('message', e => {
    const m = JSON.parse(String(e.data));
    const p = pending.get(m.id);
    if (!p) return;
    pending.delete(m.id);
    m.error ? p.ko(new Error(m.error.message)) : p.ok(m.result);
  });
  const cdp = (method: string, params: object = {}) => new Promise<any>((ok, ko) => {
    pending.set(++seq, { ok, ko });
    ws.send(JSON.stringify({ id: seq, method, params }));
  });
  const js = async (expression: string) => {
    const r = await cdp('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };

  await cdp('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: MODE === 'image' ? 2 : 1, mobile: false });
  await cdp('Page.enable');
  await cdp('Page.navigate', { url: URL_ });
  for (let i = 0; i < 100 && !(await js(`document.readyState === 'complete' && typeof go === 'function'`).catch(() => false)); i++) await sleep(100);
  // No navigation chrome on the export, and one slide per 1920×1080 page when printing
  await js(`document.head.insertAdjacentHTML('beforeend', '<style>.hint, .ctrl { display: none !important; } @page { size: ${W}px ${H}px; margin: 0; }</style>')`);

  const count: number = await js('slides.length');
  const parts: string[] = [];
  for (let i = 0; i < count; i++) {
    const scene: string = await js(`go(${i}), slides[${i}].dataset.scene`);
    // Wait for the slide's mockups and images, then restart the scene so the capture time is exact
    for (let t = 0; t < 100; t++) {
      const ready = await js(`(() => { const s = slides[${i}];
        return [...s.querySelectorAll('iframe')].every(f => f.src && f.contentDocument?.readyState === 'complete')
          && [...s.querySelectorAll('img')].every(m => m.complete); })()`);
      if (ready) break;
      await sleep(200);
    }
    await sleep(1500);
    await js(`go(${i})`);
    await sleep(SHOT_AT[scene] ?? DEFAULT_AT);
    const file = join(tmp, `${String(i + 1).padStart(2, '0')}.${MODE === 'image' ? 'jpg' : 'pdf'}`);
    const { data } = MODE === 'image'
      ? await cdp('Page.captureScreenshot', { format: 'jpeg', quality: 90 })
      : await cdp('Page.printToPDF', { printBackground: true, preferCSSPageSize: true, pageRanges: '1' });
    writeFileSync(file, Buffer.from(data, 'base64'));
    parts.push(file);
    console.log(`${i + 1}/${count} ${scene}`);
  }

  if (MODE === 'image') {
    // Chrome lays the captures out itself: one full-bleed image per page
    const html = `<style>@page { size: ${W}px ${H}px; margin: 0; } * { margin: 0; } img { display: block; width: ${W}px; height: ${H}px; break-after: page; }</style>`
      + parts.map(p => `<img src="file://${p}">`).join('');
    writeFileSync(join(tmp, 'all.html'), html);
    await cdp('Page.navigate', { url: `file://${join(tmp, 'all.html')}` });
    for (let i = 0; i < 100 && !(await js(`document.readyState === 'complete' && [...document.images].every(m => m.complete)`).catch(() => false)); i++) await sleep(100);
    const { data } = await cdp('Page.printToPDF', { printBackground: true, preferCSSPageSize: true });
    writeFileSync(OUT, Buffer.from(data, 'base64'));
  } else {
    // One PDF per slide: PDFKit joins them
    const swift = join(tmp, 'join.swift');
    writeFileSync(swift, `import PDFKit
let args = CommandLine.arguments
let out = PDFDocument()
for path in args[2...] { if let page = PDFDocument(url: URL(fileURLWithPath: path))?.page(at: 0) { out.insert(page, at: out.pageCount) } }
out.write(to: URL(fileURLWithPath: args[1]))
`);
    const code = await Bun.spawn(['swift', swift, OUT, ...parts], { stdout: 'inherit', stderr: 'inherit' }).exited;
    if (code) throw new Error('PDF join failed');
  }
  console.log(`${OUT} · ${count} pages`);
  ws.close();
} finally {
  chrome.kill();
  await chrome.exited;
  if (!process.env.KEEP) rmSync(tmp, { recursive: true, force: true });
}
