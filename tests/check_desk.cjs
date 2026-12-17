// Optional smoke test. Install playwright-core locally. Set RHINE_BROWSER to a Chromium binary.
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright-core');
const root = path.resolve(__dirname, '..');
// RHINE_DESK_OUT may point to a separate directory containing the CLI's prompts/all.md.
const out = process.env.RHINE_DESK_OUT ? path.resolve(process.env.RHINE_DESK_OUT) : path.join(root, 'build');
async function check() {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({
    executablePath: process.env.RHINE_BROWSER, headless: true,
    args: ['--disable-background-networking', '--disable-gpu', '--no-first-run']
  });
  try {
    const page = await browser.newPage({ offline: true, acceptDownloads: true });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.addInitScript(() => {
      Object.defineProperty(navigator, 'clipboard', {value: {
        async writeText(s) { window.testCopy = s; }
      }});
    });
    await page.goto(pathToFileURL(path.join(root, 'docs/prompt-desk.html')).href);
    assert.equal(await page.locator('#stages button').count(), 9);
    assert.equal(await page.innerText('#title'), '双庭环线 · 长廊精修版');
    assert.match(await page.innerText('#metrics'), /28,800 帧.*18 章/);
    assert.match(await page.innerText('#result'), /开头 2 秒.*透明底/);
    assert.match(await page.innerText('#result'), /南向温室长廊.*回望日光树庭/);
    assert.ok(await page.locator('.hero img').evaluate(im => im.naturalWidth > 0));
    for (const width of [375, 430, 768, 860, 1250, 1440]) {
      await page.setViewportSize({ width, height: 960 });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    }
    await page.locator('#stages button').nth(4).click();
    assert.match(await page.locator('#stage').innerText(), /04-camera/);
    assert.match(await page.innerText('#result'), /一台相机.*真实通路/);
    await page.screenshot({ path: path.join(out, 'desk.jpg'), quality: 91, type: 'jpeg' });
    const download = async (button, name) => {
      const [d] = await Promise.all([page.waitForEvent('download'), page.click(button)]);
      const dst = path.join(out, name);
      await d.saveAs(dst);
      return fs.readFileSync(dst, 'utf8').replace(/\r/g, '');
    };
    const all = await download('#all', 'test-all.md');
    assert.equal(all, fs.readFileSync(path.join(out, 'prompts/all.md'), 'utf8').replace(/\r/g, ''));
    assert.match(all, /浮雕/);
    assert.match(all, /落脚/);
    assert.doesNotMatch(all, /光庭 · 莱茵实验室|真实换景帧/);
    await page.fill('input[name="project"]', '<空间测试>');
    await page.fill('textarea[name="route"]', '主厅 → 平台 → 主厅');
    assert.match(await page.innerText('#metrics'), /3 章/);
    await page.fill('input[name="duration"]', '45');
    assert.match(await page.innerText('#metrics'), /5,400/);
    await page.click('#copy');
    await page.waitForFunction(() => window.testCopy && document.querySelector('#msg').textContent.includes('复制'));
    const current = await download('#one', 'test-camera.md');
    assert.ok(current.includes('<空间测试>'));
    assert.ok(current.includes('主厅 → 平台 → 主厅'));
    assert.ok(!current.includes('回廊 · 前厅捷径'));
    assert.equal(await page.evaluate(() => window.testCopy), current);
    const cfg = await download('#save', 'test-params.json');
    assert.equal(JSON.parse(cfg).duration, 45);
    assert.equal(Object.keys(JSON.parse(cfg)).length, 9);
    await page.fill('input[name="project"]', 'tmp');
    await page.setInputFiles('#file', path.join(out, 'test-params.json'));
    await page.waitForFunction(() => document.querySelector('#title').textContent === '<空间测试>');
    await page.fill('input[name="duration"]', '0');
    assert.match(await page.innerText('#msg'), /正整数/);
    assert.deepEqual(errors, []);
    console.log('Desk OK: 9 steps, 18 chapters, 6 viewport widths, profile roundtrip, export parity.');
  } finally { await browser.close(); }
}
check().catch(error => { console.error(error); process.exitCode = 1; });
