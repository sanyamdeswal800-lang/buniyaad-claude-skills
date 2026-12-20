// Watch a YouTube video in the user's Edge (normal playback page, no download) and save a frame
// every STEP seconds as JPEG. Usage:
//   node grab_frames.js <videoId> <outDir> [step=0.5] [maxSeconds=120] [startSeconds=0]
// Frames: <outDir>/f_<seconds*10 padded>.jpg  plus meta.json {duration, step, frames:[...]}
const path = require('path');
const fs = require('fs');
const { execSync } = require('child_process');
const root = execSync('npm root -g').toString().trim();
const { chromium } = require(path.join(root, '@playwright', 'cli', 'node_modules', 'playwright-core'));

(async () => {
  const [id, outDir, stepS = '0.5', maxS = '120', startS = '0'] = process.argv.slice(2);
  if (!id || !outDir) { console.error('usage: node grab_frames.js <id> <outDir> [step] [max] [start]'); process.exit(2); }
  const step = parseFloat(stepS), maxSec = parseFloat(maxS), start = parseFloat(startS);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  await page.goto(`https://www.youtube.com/watch?v=${id}`, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForSelector('video', { timeout: 30000 });
  // wait through any ad
  for (let i = 0; i < 40; i++) {
    const ad = await page.evaluate(() => !!document.querySelector('.ad-showing'));
    if (!ad) break;
    await page.evaluate(() => { const b = document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button-modern'); if (b) b.click(); });
    await page.waitForTimeout(1000);
  }
  await page.evaluate(() => { const v = document.querySelector('video'); v.muted = true; v.play(); });
  await page.waitForFunction(() => { const v = document.querySelector('video'); return v && v.readyState >= 2 && v.duration > 0; }, null, { timeout: 30000 });
  await page.evaluate(() => { document.querySelector('video').pause(); });
  // hide overlays so frames show only the video
  await page.addStyleTag({ content: '.ytp-chrome-bottom,.ytp-chrome-top,.ytp-gradient-bottom,.ytp-gradient-top,.ytp-ce-element,.ytp-pause-overlay,.ytp-paid-content-overlay,.ytp-caption-window-container,.ytp-spinner{display:none!important}' });
  const duration = await page.evaluate(() => document.querySelector('video').duration);
  const end = Math.min(duration, start + maxSec);
  const frames = [];
  const video = await page.$('video');
  for (let t = start; t < end; t += step) {
    await page.evaluate(async (tt) => {
      const v = document.querySelector('video');
      await new Promise((res) => { const done = () => { v.removeEventListener('seeked', done); res(); }; v.addEventListener('seeked', done); v.currentTime = tt; setTimeout(res, 4000); });
    }, t);
    await page.waitForTimeout(120);
    const name = `f_${String(Math.round(t * 10)).padStart(5, '0')}.jpg`;
    await video.screenshot({ path: path.join(outDir, name), type: 'jpeg', quality: 70 });
    frames.push({ t: Math.round(t * 100) / 100, file: name });
  }
  const title = await page.title();
  fs.writeFileSync(path.join(outDir, 'meta.json'), JSON.stringify({ id, title, duration, step, start, frames }, null, 1));
  console.log(`OK ${id}: ${frames.length} frames, duration ${duration.toFixed(1)}s -> ${outDir}`);
  await browser.close();
})().catch((e) => { console.error('FAILED', e.message); process.exit(1); });
