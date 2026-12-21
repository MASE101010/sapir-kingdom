// Renders an explainer: opens explainers/engine/?id=N in headless Chromium, seeks every frame, screenshots the page
// (WebGL + the crisp DOM overlays) and pipes the frames to ffmpeg with the sound (explainers/dubs/N.mix.mp3 or N.mp3).
//   node explainers/render.mjs --id 8001 [--frames 0,5,12.5] [--from 0 --to 10] [--out site/reels/day8001.mp4] [--safe]
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { extname, join, resolve } from 'node:path';
const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/npm-tools/node_modules/playwright')); }

const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const id = arg('id'), fps = +arg('fps', 30), root = resolve('.'), out = arg('out', `site/reels/day${id}.mp4`), stills = arg('frames', null), safe = process.argv.includes('--safe');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml' };
const server = createServer(async (req, res) => {
  const path = decodeURIComponent(new URL(req.url, 'http://x').pathname); let file = join(root, path.endsWith('/') ? path + 'index.html' : path);
  if (!file.startsWith(root) || !existsSync(file)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'application/octet-stream' }); res.end(await readFile(file));
}).listen(0);
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
page.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
page.on('pageerror', e => console.error('page error:', e.message));
await page.goto(`http://localhost:${server.address().port}/explainers/engine/?id=${id}`);
await page.waitForFunction(() => document.body.dataset.ready === '1', null, { timeout: 180000 });
const duration = await page.evaluate(() => window.__x.duration);
if (safe) await page.evaluate(() => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;left:70px;top:260px;width:880px;height:1240px;border:4px dashed #0f0;z-index:9'; document.body.appendChild(d); });
await mkdir('out', { recursive: true }); await mkdir('site/reels', { recursive: true });
const overlay = arg('overlay', null);   // a finished picture (a Blender render) under the captions: the page is shot transparent and laid over it
if (overlay) await page.addStyleTag({ content: 'html, body { background: transparent !important } #gl { display: none }' });
const shot = async t => { await page.evaluate(t => window.__x.seek(t), t); return overlay ? page.screenshot({ type: 'png', omitBackground: true }) : page.screenshot({ type: 'jpeg', quality: 93 }); };
if (stills) {
  for (const t of stills.split(',').map(Number)) { await writeFile(`out/x${id}-${t}.jpg`, await shot(t)); console.log(`out/x${id}-${t}.jpg`); }
} else {
  const from = +arg('from', 0), to = Math.min(+arg('to', duration), duration), n = Math.ceil((to - from) * fps);
  const audio = [`explainers/dubs/${id}.mix.mp3`, `explainers/dubs/${id}.mp3`].find(existsSync);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', ...(overlay ? ['-ss', String(from), '-i', overlay] : []), '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', ...(audio ? ['-ss', String(from), '-i', audio] : []),
    ...(overlay ? ['-filter_complex', '[0:v]scale=1080:1920:flags=lanczos[b];[b][1:v]overlay=shortest=1[v]', '-map', '[v]', ...(audio ? ['-map', '2:a'] : [])] : []), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', ...(audio ? ['-af', 'apad', '-c:a', 'aac', '-b:a', '192k', '-shortest'] : []), '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let i = 0; i < n; i++) { const jpg = await shot(from + i / fps); if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % (fps * 5) === 0) console.log(`${(i / fps).toFixed(0)}/${(n / fps).toFixed(0)} s (${((Date.now() - t0) / 1000).toFixed(0)} s)`); }
  ff.stdin.end(); await new Promise((ok, no) => ff.on('close', c => c ? no(new Error(`ffmpeg ${c}`)) : ok())); console.log(out);
}
await browser.close(); server.close();
