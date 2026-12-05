// S4 rig_v1 headless 渲染:用 s4_spine_render_harness.html 逐幀輸出透明底 PNG。
// node tools/mesh_gen/s4_rig_render.js <spineDir> <outDir> <spine-webgl.js 路徑> [frames=12] [anim=Idle]
// 環境變數 PMA=1(chunk356):貼圖 premultiply + PMA 混合(雙線性取樣在 premultiplied 空間 = 正確濾波,當切邊暗線真值參考)
// 環境變數 ALPHA_COVER=1(chunk360):α 改真覆蓋率累積(見下方註解)
// 環境變數 PER_SLOT=1:另輸出每幀每 slot 單獨渲染的 alpha 到 <outDir>/slots/fNN_<slot>.png(s4_rig_eval AC3s 接縫判定用)
//   以及 setup pose 的 slots/setup_<slot>.png(AC4 per-slot 尾巴量測用,chunk341)
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{
 const [dir,out,rt,nf='12',anim='Idle']=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
 const harness=path.join(__dirname,'s4_spine_render_harness.html');
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:900,height:900}});
 p.on('pageerror',e=>console.error('pageerror',e.message));
 await p.route('http://rig.local/**',r=>{const u=new URL(r.request().url()).pathname.slice(1);
   const f=u==='h.html'?harness:u==='spine-webgl.js'?rt:path.join(dir,u);
   r.fulfill({path:f,contentType:f.endsWith('.html')?'text/html':f.endsWith('.js')?'application/javascript':undefined});});
 // 環境變數 ALPHA_COVER=1(chunk360):α 通道改 blendFuncSeparate(…, ONE, ONE_MINUS_SRC_ALPHA) 累積真覆蓋率。
 //   預設 blendFunc 對 α 也用 SRC_ALPHA → 半透明切邊疊在不透明下層上 dst α = a²+(1−a) < 1(最低 0.75),RGB 正確但 α 假性透明,
 //   合成到亮底的預覽會在內部切邊出現「亮輪廓線」(chunk359 臂緣亮碎點即此)。預設關,以免改動既有閘的校準。
 if(process.env.ALPHA_COVER==='1') await p.addInitScript(()=>{const P=WebGLRenderingContext.prototype,bf=P.blendFunc;P.blendFunc=function(s,d){this.blendFuncSeparate(s,d,this.ONE,this.ONE_MINUS_SRC_ALPHA);};});
 await p.goto('http://rig.local/h.html');
 const info=await p.evaluate(pm=>harness.load('jiuwei.json','jiuwei.atlas',{'jiuwei.png':'jiuwei.png'},pm),process.env.PMA==='1');
 // 固定相機 = 原圖範圍(spine x -230..230, y 0..898),畫布 460x898 → 1:1 像素對齊
 await p.setViewportSize({width:460,height:898});
 await p.evaluate(()=>{canvas.width=460;canvas.height=898;canvas.style.width='460px';canvas.style.height='898px';harness.setCameraFit(-230,0,460,898,1.0);});
 const N=+nf;
 await p.evaluate(a=>harness.setAnimation(a),anim);
 const dur=await p.evaluate(()=>animDur);
 for(let i=0;i<=N;i++){
   const t=i===N?dur:dur*i/N;
   const url=await p.evaluate(t=>{harness.setTime(t);poseAtCurrentTime();applyCamera();
     gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
     renderer.begin();renderer.drawSkeleton(skeleton,pmaFlag);renderer.end();return canvas.toDataURL('image/png');},t);
   fs.writeFileSync(path.join(out,`f${String(i).padStart(2,'0')}.png`),Buffer.from(url.split(',')[1],'base64'));
   if(process.env.PER_SLOT){fs.mkdirSync(path.join(out,'slots'),{recursive:true});
     const per=await p.evaluate(t=>{const res={};const names=skeleton.slots.map(s=>s.data.name);
       for(const nm of names){harness.setTime(t);poseAtCurrentTime();for(const s of skeleton.slots) if(s.data.name!==nm) s.setAttachment(null);
         applyCamera();gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
         renderer.begin();renderer.drawSkeleton(skeleton,pmaFlag);renderer.end();res[nm]=canvas.toDataURL('image/png');}
       harness.setTime(t);poseAtCurrentTime();return res;},t);
     for(const [nm,u] of Object.entries(per)) fs.writeFileSync(path.join(out,'slots',`f${String(i).padStart(2,'0')}_${nm}.png`),Buffer.from(u.split(',')[1],'base64'));}
 }
 // setup pose
 const su=await p.evaluate(()=>{curAnim=null;poseAtCurrentTime();applyCamera();gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);renderer.begin();renderer.drawSkeleton(skeleton,pmaFlag);renderer.end();return canvas.toDataURL('image/png');});
 fs.writeFileSync(path.join(out,'setup.png'),Buffer.from(su.split(',')[1],'base64'));
 if(process.env.PER_SLOT){const per=await p.evaluate(()=>{const res={};for(const nm of skeleton.slots.map(s=>s.data.name)){curAnim=null;poseAtCurrentTime();
     for(const s of skeleton.slots) if(s.data.name!==nm) s.setAttachment(null);applyCamera();gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
     renderer.begin();renderer.drawSkeleton(skeleton,pmaFlag);renderer.end();res[nm]=canvas.toDataURL('image/png');}return res;});
   for(const [nm,u] of Object.entries(per)) fs.writeFileSync(path.join(out,'slots',`setup_${nm}.png`),Buffer.from(u.split(',')[1],'base64'));}
 console.log(JSON.stringify({info,dur,frames:N+1}));await b.close();})();
