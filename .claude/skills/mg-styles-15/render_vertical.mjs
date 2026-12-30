// node render_vertical.mjs page.html out.mp4 seconds [fps=30] [w=1080] [h=1920] [--at t1,t2 -> stills]
// The page must expose window.renderAt(t) (pure function of t) and may set window.ready (promise). Playwright is preinstalled.
import { createRequire } from 'node:module'; import { spawn, execSync } from 'node:child_process'; import path from 'node:path'; import { once } from 'node:events'; import fs from 'node:fs';
const require = createRequire(import.meta.url); let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const a = process.argv.slice(2), k = a.indexOf('--at'), at = k >= 0 ? a.splice(k, 2)[1].split(',').map(Number) : null;
const [page_, out, sec, fps = 30, w = 1080, h = 1920] = a;
const b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
p.on('pageerror', e => { console.error('page error:', e.message); process.exitCode = 1; });
await p.goto('file://' + path.resolve(page_)); await p.evaluate(async () => { await document.fonts.ready; await window.ready; });
const shot = async t => { await p.evaluate(t => window.renderAt(t), t); return p.screenshot({ type: 'jpeg', quality: 95 }); };
if (at) for (const t of at) fs.writeFileSync(`${out}_${t.toFixed(2)}.jpg`, await shot(t));
else {
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(fps), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < Math.round(sec * fps); i++) if (!ff.stdin.write(await shot(i / fps))) await once(ff.stdin, 'drain');
  ff.stdin.end(); await once(ff, 'close');
}
await b.close();
