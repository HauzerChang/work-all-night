# rig_v12(chunk 349)— 硬切線普查 AC11c + 三條切線修正
- 新閘 **AC11c** `tools/mesh_gen/s4_cut_census.py <fr> <spine> <verts_all.json> [--json J --mask-out P]`:
  所有層對中「上層 U 的可見不透明邊、外側最上層 = L、L 在邊下也不透明」的邊像素,取**長直線段**(同向連續 ≥15px = 人工切;
  SAM/線稿輪廓不會長直)為硬切線,幾何精確量 slip = |D_U − D_L|(同 AC11v 插值法,mesh 用三角索引圖向量化)。
  `--mode color` 版(setup 色差 <40)把手/袖蓋尾巴等天然遮擋誤判成切線 → 棄為預設。
  校準:rig_v10 正對照 rest_sleeve_r/rest_torso **5.558 @ (331,446)**(= AC11v 5.54);v11 → 1.35(只剩上緣)。
- `cfg_final.json`(= k35)= rig_v11 final +
  1. `hair_main` anchor2 chest 線 x=261 y 290–360(s_scale 120、strength 0.85):長髮右緣與 rest_torso 直切。
  2. `rest_sleeve_r` anchor2 + chest 上緣線 y=218 x 330–400(s_scale 35)。
  3. `rest_sleeve_r` anchor2 + tails_r 線 y=520(s_scale 20、strength 0.35):三層角落 (330,520) 折衷。
- run.sh 尾端加 AC11c(census.json / census.png)。
- 輪次與表格見 `knowledge/s4-rig-v12-cut-census.md`、`log/s4-2026-12-03-349.md`。目視:`eval/cut_zoom_v11_vs_final.png`。
