// Renders scene frames to PNG: node render.cjs <panel|hook> <fromFrame> <toFrame> <outDir>  (30 fps)
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const root = __dirname;
const [mode, from, to, out] = process.argv.slice(2);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.otf': 'font/otf' };

const srv = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(root + path.sep) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(r);
}).listen(0, '127.0.0.1', async () => {
  const full = mode === 'hook' || mode === 'cut';
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: full ? { width: 1080, height: 1920 } : { width: 1080, height: 740 } });
  page.on('pageerror', (e) => { console.error(e); process.exit(1); });
  page.on('console', (m) => m.type() === 'error' && console.error(m.text()));
  await page.goto(`http://127.0.0.1:${srv.address().port}/index.html?style=${process.env.STYLE || 'base'}${full ? '#' + mode : ''}`);
  await page.waitForFunction(() => window.renderAt);
  await page.evaluate(() => document.fonts.ready);
  fs.mkdirSync(out, { recursive: true });
  for (let n = +from; n <= +to; n++) {
    await page.evaluate((t) => window.renderAt(t), n / 30);
    await page.screenshot({ path: `${out}/${String(n).padStart(5, '0')}.png` });
    if (n % 60 === 0) console.log('frame', n);
  }
  await browser.close(); srv.close();
});
