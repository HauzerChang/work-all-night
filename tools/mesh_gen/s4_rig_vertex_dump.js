// S4 chunk340:逐幀輸出指定 slot 的「世界座標頂點 + 本地 uv」(精確幾何,取代對暗色布料不穩的光流)。
// node tools/mesh_gen/s4_rig_vertex_dump.js <spineDir> <out.json> <spine-webgl.js> <slot,slot,...> [frames=12] [anim=Idle]
// region:4 角(BL,UL,UR,BR;uv 依此順序 (0,1),(0,0),(1,0),(1,1));mesh:regionUVs + computeWorldVertices(slot)。
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{
 const [dir,out,rt,slots,nf='12',anim='Idle']=process.argv.slice(2);
 const harness=path.join(__dirname,'s4_spine_render_harness.html');
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:460,height:898}});
 p.on('pageerror',e=>console.error('pageerror',e.message));
 await p.route('http://rig.local/**',r=>{const u=new URL(r.request().url()).pathname.slice(1);
   const f=u==='h.html'?harness:u==='spine-webgl.js'?rt:path.join(dir,u);
   r.fulfill({path:f,contentType:f.endsWith('.html')?'text/html':f.endsWith('.js')?'application/javascript':undefined});});
 await p.goto('http://rig.local/h.html');
 await p.evaluate(()=>harness.load('jiuwei.json','jiuwei.atlas',{'jiuwei.png':'jiuwei.png'},false));
 await p.evaluate(a=>harness.setAnimation(a),anim);
 const res=await p.evaluate(([names,N])=>{
   const o={dur:animDur,slots:{}};
   for(const nm of names){
     const slot=skeleton.findSlot(nm);const rec={type:null,uv:null,frames:[]};
     for(let i=0;i<=N;i++){harness.setTime(i===N?animDur:animDur*i/N);poseAtCurrentTime();
       const att=slot.getAttachment();if(!att){rec.frames.push(null);continue;}
       let wv;
       if(att instanceof spine.RegionAttachment){rec.type='region';wv=new Float32Array(8);att.computeWorldVertices(slot.bone,wv,0,2);rec.uv=[0,1,0,0,1,0,1,1];}
       else{rec.type='mesh';const n=att.worldVerticesLength;wv=new Float32Array(n);att.computeWorldVertices(slot,0,n,wv,0,2);rec.uv=Array.from(att.regionUVs);}
       rec.frames.push(Array.from(wv).map(v=>Math.round(v*100)/100));}
     o.slots[nm]=rec;}
   return o;},[slots.split(','),+nf]);
 fs.writeFileSync(out,JSON.stringify(res));console.log(JSON.stringify(Object.fromEntries(Object.entries(res.slots).map(([k,v])=>[k,[v.type,v.uv?v.uv.length/2:0]]))));
 await b.close();})();
