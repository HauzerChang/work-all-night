// M4 headless 渲染(沿用 S4 s4_rig_render.js 作法):逐幀輸出透明底 PNG + 每幀骨骼量測
// node scripts/render.js <spineDir> <outDir> [frames=24] [anim=win] [renderScale=0.5]
// 環境變數 PER_SLOT=1 另輸出每 slot 單獨渲染(接縫閘 AC3s 用)
const fs = require('fs'), path = require('path');
// Playwright 來源順序：環境變數 PLAYWRIGHT_PATH → 專案（目前目錄）或腳本旁的 node_modules → ~/.claude 底下其他 skill／外掛附帶的
function loadPlaywright() {
  for (const t of [process.env.PLAYWRIGHT_PATH, 'playwright', 'playwright-core'].filter(Boolean)) {
    try { return require(require.resolve(t, { paths: [process.cwd(), __dirname] })); } catch (e) {}
  }
  const home = path.join(require('os').homedir(), '.claude'), stack = [path.join(home, 'plugins'), path.join(home, 'skills')];
  while (stack.length) {
    const d = stack.pop(); let ents; try { ents = fs.readdirSync(d, { withFileTypes: true }); } catch (e) { continue; }
    for (const e of ents) {
      if (!e.isDirectory() || e.name === '.git') continue;
      const p = path.join(d, e.name);
      if (e.name === 'node_modules') { const pw = path.join(p, 'playwright'); if (fs.existsSync(path.join(pw, 'package.json'))) { try { return require(pw); } catch (err) {} } continue; }
      stack.push(p);
    }
  }
  console.error('找不到 Playwright：在專案裡 `npm i -D playwright && npx playwright install chromium`，或設 PLAYWRIGHT_PATH=<.../node_modules/playwright>'); process.exit(1);
}
const { chromium } = loadPlaywright();
(async () => {
  const [dir, out, nf = '24', anim = 'win', rsArg = '0.5'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const rs = +rsArg, NAME = 'symbol_m4';
  const harness = path.join(__dirname, 'harness.html'), rt = path.join(__dirname, 'spine-webgl-3.8.js');
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 900, height: 900 } });
  p.on('pageerror', e => console.error('pageerror', e.message)); p.on('console', m => { if (m.type() === 'error') console.error('console', m.text()); });
  await p.route('http://rig.local/**', r => { const u = new URL(r.request().url()).pathname.slice(1);
    const f = u === 'h.html' ? harness : u === 'spine-webgl.js' ? rt : path.join(dir, u);
    r.fulfill({ path: f, contentType: f.endsWith('.html') ? 'text/html' : f.endsWith('.js') ? 'application/javascript' : undefined }); });
  await p.goto('http://rig.local/h.html');
  const info = await p.evaluate(n => harness.load(n + '.json', n + '.atlas', { [n + '.png']: n + '.png' }, false), NAME);
  // 視窗 = 整個 140 格(世界原點 = 格中心;半寬 785 原圖 px = 盤面 70px / 0.0891)
  const unit = +(process.env.UNIT || 1), HALF = 786 * unit;
  const sk = { x: -HALF, y: -HALF, width: 2 * HALF, height: 2 * HALF };
  const W = Math.round(1572 * rs), H = W;
  await p.setViewportSize({ width: W, height: H });
  await p.evaluate(([W, H, s]) => { canvas.width = W; canvas.height = H; canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
    harness.setCameraFit(s.x, s.y, s.width, s.height, 1.0); }, [W, H, sk]);
  const N = +nf; await p.evaluate(a => harness.setAnimation(a), anim);
  const dur = await p.evaluate(() => animDur);
  const draw = () => { applyCamera(); gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    renderer.begin(); renderer.drawSkeleton(skeleton, false); renderer.end(); return canvas.toDataURL('image/png'); };
  await p.evaluate(`window.__draw = ${draw.toString()}`);
  const meas = [];
  for (let i = 0; i <= N; i++) {
    const t = i === N ? dur : dur * i / N;
    const r = await p.evaluate(t => { harness.setTime(t); poseAtCurrentTime(); const url = __draw();
      const pts = {}; for (const bn of skeleton.bones) { const d = bn.data; const v = new spine.Vector2(d.length || 0, 0); bn.localToWorld(v); pts[d.name] = [bn.worldX, bn.worldY, v.x, v.y, bn.a, bn.b, bn.c, bn.d]; }
      const off = new spine.Vector2(), size = new spine.Vector2(); skeleton.getBounds(off, size, []);
      return { url, pts, bounds: [off.x, off.y, size.x, size.y] }; }, t);
    fs.writeFileSync(path.join(out, `f${String(i).padStart(2, '0')}.png`), Buffer.from(r.url.split(',')[1], 'base64'));
    meas.push({ t, bones: r.pts, bounds: r.bounds });
    if (process.env.PER_SLOT) { fs.mkdirSync(path.join(out, 'slots'), { recursive: true });
      const per = await p.evaluate(t => { const res = {}; const names = skeleton.slots.map(s => s.data.name);
        for (const nm of names) { harness.setTime(t); poseAtCurrentTime(); for (const s of skeleton.slots) if (s.data.name !== nm) s.setAttachment(null);
          res[nm] = __draw(); }
        harness.setTime(t); poseAtCurrentTime(); return res; }, t);
      for (const [nm, u] of Object.entries(per)) fs.writeFileSync(path.join(out, 'slots', `f${String(i).padStart(2, '0')}_${nm}.png`), Buffer.from(u.split(',')[1], 'base64')); }
  }
  const su = await p.evaluate(() => { curAnim = null; poseAtCurrentTime(); return __draw(); });
  fs.writeFileSync(path.join(out, 'setup.png'), Buffer.from(su.split(',')[1], 'base64'));
  fs.writeFileSync(path.join(out, 'measure.json'), JSON.stringify({ dur, rs, frames: meas }));
  console.log(JSON.stringify({ info, dur, frames: N + 1, size: [W, H] })); await b.close();
})();
