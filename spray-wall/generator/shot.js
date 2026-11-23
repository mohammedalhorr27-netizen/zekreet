// usage: node shot.js input.(svg|html) out.png [width]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [inp, out, w] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +(w || 1200), height: 800 }, deviceScaleFactor: 1.5 });
  if (inp.endsWith('.svg')) {
    const svg = fs.readFileSync(inp, 'utf8');
    await p.setContent(`<html><body style="margin:0;background:#fff"><div style="width:${w||1200}px">${svg.replace('<svg ', '<svg width="100%" ')}</div></body></html>`);
  } else await p.goto('file://' + path.resolve(inp));
  await p.waitForTimeout(500);
  await p.screenshot({ path: out, fullPage: true, timeout: 120000 });
  await b.close();
})();
