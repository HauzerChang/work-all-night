# rig_v19(chunk 356)— 頭部框裁切邊點集錨 + atlas 擴色消切邊暗線(AC13f)
- 起因:rig_v18 Head_Tilt AC11c 頭部五對 Σslip 17.0(head/rest_torso 下巴 y=215 4.48、hair_main/rest_torso x=261 4.47、hair_main/rest_head 2.91、head/earrings 2.85、head/hair_main 2.28)。
- **新機制 `anchor2.pts`**(`s4_rig_build_v2.py`):anchor2 可給點集(census `--edges-out` 的硬切邊像素)取代線段,d2 = 離最近邊點距離。
  `edges_ht_v18.json` = v18 Head_Tilt 的硬切邊點集;`variants/` = 產生 cfg_r* 的腳本(cfg 本身已內嵌點,可獨立重現)。
- cfg 變更(final = r14):
  - rest_torso 轉零骨鏈 mesh(grid 8),anchor2 head pts(head|rest_torso)s20 —— 下巴下方頸部跟頭。
  - earrings 轉零骨鏈 mesh(grid 6),anchor2 head pts(head|earrings)s15。
  - hair_main anchor2:chest 線 (261,290–360) s120 st0.85 → chest pts(hair_main|rest_torso,y≥245)s160 st1.0;
    + head pts(head|hair_main ∪ hair_main|rest_head)s20;+ head pts(hair_front_left|hair_main)s30(r8 的 chest 場擴大讓 hfl/hair_main 1.43→4.25,r12 補回 0.56)。
  - `alpha_bleed: 4`:atlas α=0 texel 逐 region 擴色 4 圈 + 打包間隙 2 圈(r13 只做 region 內 → rest_sleeve_r 左上 L 框裁仍暗;r14 加間隙)。
- 新閘 **AC13f** `s4_edge_fringe.py`:非 PMA 渲染 vs PMA 真值(`PMA=1 node s4_rig_render.js`),內部像素變暗 >12 計數 ≤20。
- 一鍵:`EVAL_ARGS=... bash tools/mesh_gen/s4_data/chunk60/rig_v19/run.sh final <spine-webgl.js> <work> <anim> <N>`(run.sh 加 AC8 rest_torso/earrings、AC13f)。layers 仍 `rig_v18/layers_final`。
