"""把交付的 spine 檔包成單檔可播放預覽頁(內嵌 spine-webgl 3.8 + json + atlas + png,雙擊即開)。
python scripts/make_preview.py <spine_dir> <out.html> [unit=0.0891]
"""
import sys, os, json, base64

d, out = sys.argv[1], sys.argv[2]
unit = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0891
NAME = 'symbol_m4'
rt = open(os.path.join(os.path.dirname(__file__), 'spine-webgl-3.8.js'), encoding='utf-8').read()
sk = open(os.path.join(d, NAME + '.json'), encoding='utf-8').read()
at = open(os.path.join(d, NAME + '.atlas'), encoding='utf-8').read()
png = base64.b64encode(open(os.path.join(d, NAME + '.png'), 'rb').read()).decode()
HALF = 786 * unit   # 140 格半寬(世界單位)

html = r'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Symbol_M4 win 預覽</title>
<style>
  :root{--bg:#12151a;--panel:#1b2028;--line:#2c3441;--txt:#e6ebf2;--dim:#8d99ab;--accent:#4fd1c5}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--txt);font:13px/1.5 "Segoe UI","Noto Sans TC",sans-serif;display:flex;flex-direction:column;align-items:center;min-height:100vh;padding:16px}
  h1{font-size:15px;font-weight:600;margin:4px 0 2px}
  .sub{color:var(--dim);font-size:12px;margin-bottom:12px;text-align:center}
  #stage{display:flex;align-items:center;justify-content:center;width:min(600px,100%);height:600px;max-height:70vh;background:#0b0d11;border:1px solid var(--line);border-radius:8px;overflow:hidden}
  canvas{image-rendering:auto}
  .bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;margin-top:12px;width:min(600px,100%)}
  button,select{background:var(--panel);color:var(--txt);border:1px solid var(--line);border-radius:6px;padding:5px 10px;font:inherit;cursor:pointer}
  button:hover{border-color:var(--accent);color:var(--accent)}
  button.on{border-color:var(--accent);color:var(--accent)}
  input[type=range]{flex:1;min-width:200px;accent-color:var(--accent)}
  #t{font-variant-numeric:tabular-nums;color:var(--dim);min-width:120px;text-align:right}
  #ev{min-width:70px;color:#f6ad55;font-weight:600;opacity:0;transition:opacity .25s}
  label{color:var(--dim);display:flex;align-items:center;gap:5px}
  .note{color:var(--dim);font-size:11px;margin-top:10px;max-width:600px;text-align:center}
</style>
</head>
<body>
<h1>Symbol_M4 · win</h1>
<div class="sub">Spine 3.8 · 0.80 秒 · 前後各停 0.5 秒(模擬盤面)· 事件 clack @ 0.34s</div>
<div id="stage"><canvas id="cv"></canvas></div>
<div class="bar">
  <button id="play">⏸ 暫停</button>
  <button id="prev">◀ 前一幀</button>
  <button id="next">後一幀 ▶</button>
  <input id="scrub" type="range" min="0" max="800" value="0">
  <span id="t">0.000 / 0.800 s</span>
</div>
<div class="bar">
  <label>大小 <select id="size"><option value="1">盤面 1x(141)</option><option value="2" selected>盤面 2x(282)</option><option value="3">3x</option><option value="4">4x</option></select></label>
  <label>速度 <select id="speed"><option value="1" selected>1x</option><option value="0.5">0.5x</option><option value="0.25">0.25x</option></select></label>
  <label><input id="hold" type="checkbox" checked> 前後停頓</label>
  <label><input id="tile" type="checkbox" checked> 底板示意</label>
  <label><input id="cell" type="checkbox"> 140 格框</label>
  <span id="ev">clack!</span>
</div>
<div class="note">底板為單色示意(正式底板沿用靜態圖)。貼圖以原圖 0.2 倍打包:盤面 1x/2x 是實際觀感,3x/4x 只用來看動作,會偏軟。</div>
<script>__RUNTIME__</script>
<script>
const SKEL = __SKEL__;
const ATLAS = __ATLAS__;
const PNG = "data:image/png;base64,__PNG__";
const HALF = __HALF__, HOLD = 0.5;
const canvas = document.getElementById('cv');
const gl = canvas.getContext('webgl', {alpha:false, premultipliedAlpha:false, antialias:true});
const renderer = new spine.webgl.SceneRenderer(canvas, gl);
let skeleton, anim, dur, t = 0, playing = true, last = performance.now(), lastAnimT = 0, evTimer = 0;
const $ = id => document.getElementById(id);
function sizeCanvas(){
  const css = 141 * (+$('size').value), dpr = window.devicePixelRatio || 1;
  canvas.style.width = canvas.style.height = css + 'px';
  canvas.width = canvas.height = Math.round(css * dpr);
}
function cycle(){ return dur + ($('hold').checked ? 2 * HOLD : 0); }
function animTime(){ const h = $('hold').checked ? HOLD : 0; return Math.min(dur, Math.max(0, t - h)); }
function pose(){
  const at = animTime();
  skeleton.setToSetupPose();
  const evs = [];
  anim.apply(skeleton, lastAnimT, at, false, evs, 1, spine.MixBlend.setup, spine.MixDirection.mixIn);
  if (playing && at >= lastAnimT && evs.some(e => e.data.name === 'clack')) { $('ev').style.opacity = 1; evTimer = 0.3; }
  lastAnimT = at;
  skeleton.updateWorldTransform();
  $('t').textContent = at.toFixed(3) + ' / ' + dur.toFixed(3) + ' s';
  $('scrub').value = Math.round(at * 1000);
}
function draw(){
  const c = renderer.camera;
  c.position.x = 0; c.position.y = 0;
  c.viewportWidth = 2 * HALF; c.viewportHeight = 2 * HALF;
  gl.viewport(0, 0, canvas.width, canvas.height);
  gl.clearColor(0.043, 0.051, 0.067, 1); gl.clear(gl.COLOR_BUFFER_BIT);
  renderer.begin();
  if ($('tile').checked) {
    renderer.rect(true, -HALF, -HALF, 2 * HALF, 2 * HALF, new spine.Color(0.376, 0.471, 0.478, 1));
    renderer.rect(true, -HALF + 1.5, -HALF + 1.5, 2 * HALF - 3, 2 * HALF - 3, new spine.Color(0.329, 0.42, 0.427, 1));
  }
  renderer.drawSkeleton(skeleton, false);
  if ($('cell').checked) renderer.rect(false, -HALF, -HALF, 2 * HALF, 2 * HALF, new spine.Color(1, 0.8, 0.2, 1));
  renderer.end();
}
function loop(now){
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  if (playing) {
    t += dt * (+$('speed').value);
    if (t >= cycle()) { t = 0; lastAnimT = 0; }
  }
  if (evTimer > 0) { evTimer -= dt; if (evTimer <= 0) $('ev').style.opacity = 0; }
  pose(); draw(); requestAnimationFrame(loop);
}
function seekAnim(at){ const h = $('hold').checked ? HOLD : 0; t = h + at; lastAnimT = at; }
(async () => {
  const img = new Image(); img.src = PNG; await img.decode();
  const tex = new spine.webgl.GLTexture(gl, img);
  const atlas = new spine.TextureAtlas(ATLAS, () => tex);
  const data = new spine.SkeletonJson(new spine.AtlasAttachmentLoader(atlas)).readSkeletonData(SKEL);
  skeleton = new spine.Skeleton(data); anim = data.findAnimation('win'); dur = anim.duration;
  $('scrub').max = Math.round(dur * 1000);
  sizeCanvas(); requestAnimationFrame(loop);
})();
$('play').onclick = () => { playing = !playing; $('play').textContent = playing ? '⏸ 暫停' : '▶ 播放'; };
const step = s => { playing = false; $('play').textContent = '▶ 播放'; seekAnim(Math.min(dur, Math.max(0, animTime() + s / 30))); };
$('prev').onclick = () => step(-1); $('next').onclick = () => step(1);
$('scrub').oninput = e => { playing = false; $('play').textContent = '▶ 播放'; seekAnim(+e.target.value / 1000); };
$('size').onchange = sizeCanvas;
window.addEventListener('keydown', e => { if (e.code === 'Space') { e.preventDefault(); $('play').click(); } if (e.code === 'ArrowLeft') step(-1); if (e.code === 'ArrowRight') step(1); });
</script>
</body>
</html>
'''
html = (html.replace('__RUNTIME__', rt).replace('__SKEL__', sk).replace('__ATLAS__', json.dumps(at))
        .replace('__PNG__', png).replace('__HALF__', repr(round(HALF, 4))))
open(out, 'w', encoding='utf-8').write(html)
print(out, round(len(html) / 1024), 'KB')
