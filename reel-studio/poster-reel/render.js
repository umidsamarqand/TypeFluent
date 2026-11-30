const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const dir = __dirname;
const mode = process.argv[2] || 'video';        // 'video' or 'stills'
const out = process.argv[3] || path.join(dir, 'solar-reel.mp4');
const FPS = 30;
const http = require('http');
const MIME = {'.html':'text/html','.js':'text/javascript','.png':'image/png','.jpg':'image/jpeg','.otf':'font/otf','.ttf':'font/ttf'};
function serve(){return new Promise(r=>{const sv=http.createServer((q,s)=>{const f=path.join(dir,decodeURIComponent(q.url.split('?')[0]));
  if(!f.startsWith(dir)||!fs.existsSync(f)){s.writeHead(404);return s.end()}s.writeHead(200,{'Content-Type':MIME[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(s)});
  sv.listen(0,'127.0.0.1',()=>r(sv))})}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('PAGEERR', e.message));
  page.on('console', m => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
  const sv = await serve(); await page.goto('http://127.0.0.1:' + sv.address().port + '/index.html');
  await page.evaluate(() => window.ready);
  const total = await page.evaluate(() => TL.total);

  if (mode === 'stills') {
    const times = process.argv.slice(4).map(Number);
    for (const t of times) {
      await page.evaluate(t => render(t), t);
      const b64 = await page.evaluate(() => document.getElementById('c').toDataURL('image/png').split(',')[1]);
      const f = path.join(dir, 'frames', `still_${String(t).replace('.', '_')}.png`);
      fs.writeFileSync(f, Buffer.from(b64, 'base64'));
      console.log(f);
    }
    await browser.close(); sv.close();
    return;
  }

  const ff = spawn('ffmpeg', ['-y', '-v', 'error',
    '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(dir, 'audio', 'mix.wav'),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const frames = Math.round(total * FPS);
  for (let f = 0; f < frames; f++) {
    await page.evaluate(t => render(t), f / FPS);
    const b64 = await page.evaluate(() => document.getElementById('c').toDataURL('image/jpeg', 0.92).split(',')[1]);
    if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`frame ${f}/${frames}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close(); sv.close();
  console.log('done', out);
})();
