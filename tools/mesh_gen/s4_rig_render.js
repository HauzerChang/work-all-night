// S4 rig_v1 headless 渲染:用 s4_spine_render_harness.html 逐幀輸出透明底 PNG。
// node tools/mesh_gen/s4_rig_render.js <spineDir> <outDir> <spine-webgl.js 路徑> [frames=12] [anim=Idle]
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{
 const [dir,out,rt,nf='12',anim='Idle']=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
 const harness=path.join(__dirname,'s4_spine_render_harness.html');
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:900,height:900}});
 p.on('pageerror',e=>console.error('pageerror',e.message));
 await p.route('http://rig.local/**',r=>{const u=new URL(r.request().url()).pathname.slice(1);
   const f=u==='h.html'?harness:u==='spine-webgl.js'?rt:path.join(dir,u);
   r.fulfill({path:f,contentType:f.endsWith('.html')?'text/html':f.endsWith('.js')?'application/javascript':undefined});});
 await p.goto('http://rig.local/h.html');
 const info=await p.evaluate(()=>harness.load('jiuwei.json','jiuwei.atlas',{'jiuwei.png':'jiuwei.png'},false));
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
     renderer.begin();renderer.drawSkeleton(skeleton,false);renderer.end();return canvas.toDataURL('image/png');},t);
   fs.writeFileSync(path.join(out,`f${String(i).padStart(2,'0')}.png`),Buffer.from(url.split(',')[1],'base64'));
 }
 // setup pose
 const su=await p.evaluate(()=>{curAnim=null;poseAtCurrentTime();applyCamera();gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);renderer.begin();renderer.drawSkeleton(skeleton,false);renderer.end();return canvas.toDataURL('image/png');});
 fs.writeFileSync(path.join(out,'setup.png'),Buffer.from(su.split(',')[1],'base64'));
 console.log(JSON.stringify({info,dur,frames:N+1}));await b.close();})();
